"""Offline policy regressions; no IBM connection or Qiskit installation required."""
import io
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch
import zipfile

from research.qsmartselect.integration import workload_selection_v2 as s
from research.quantumshield.software.QS002.ecdlp_framework.integration import f11_routing_acceptance_v2 as a

def record(entanglers, error, depth, complete=True):
    return {"score": {"native_entanglers": entanglers, "known_error_sum_proxy": error,
                      "depth": depth, "complete_error_coverage": complete},
            "initial_layout": [0, 1], "final_layout": [1, 0],
            "active_physical_qubits": [0, 1]}

class PolicyTests(unittest.TestCase):
    def test_reported_ranking(self):
        rows = [{"name": n, "record": record(e, p, d)}
                for n, e, p, d in [("ibm",634,1.562813,1442),
                                    ("selected",728,1.881029,1416),
                                    ("seed41",584,1.431742,1347)]]
        self.assertEqual(s.eligible_rank(rows)[0]["name"], "seed41")
        self.assertTrue(s.improved_on(rows[-1]["record"], rows[0]["record"]))
        self.assertTrue(s.improved_on(rows[-1]["record"], rows[1]["record"]))
        self.assertFalse(s.improved_on(rows[0]["record"], rows[-1]["record"]))
    def test_reject_missing_calibration(self):
        self.assertEqual(s.eligible_rank([{"name":"invalid","record":record(1,0,1,False)},
                                          {"name":"nan","record":record(2,float("nan"),1)},
                                          {"name":"failed","error":"test"}]), [])
    def test_layout_heuristic(self):
        links = {(0,1),(1,2),(2,3)}
        weights = {(0,1):10,(1,2):8,(2,3):4}
        x = s.layout_variants([3,1,0,2], links, weights)
        self.assertEqual(x, s.layout_variants([3,1,0,2], links, weights))
        self.assertTrue(all(set(layout) == {0,1,2,3} for layout, _ in x))
        self.assertEqual(s.layout_variants([0,1,2,3], {(0,1)}, weights), [])

    def run_search(self, validator, *, drift=False):
        modules = {}
        calls = []
        workload = b"workload"
        source = types.SimpleNamespace(num_qubits=2, num_clbits=0, parameters=[], data=[])
        backend = types.SimpleNamespace(name="fixture", target=types.SimpleNamespace(operation_names=["cz","rzz","rx"]))
        stamps = [0]
        def snap(_):
            stamps[0] += 1
            return {"backend":"fixture","operations":[{"gate":"cz","qargs":[0,1],"error":.01 if not drift or stamps[0] == 1 else .02},
                                                       {"gate":"cz","qargs":[2,3],"error":.01}]}
        def compile_(_c, _b, seed, initial_layout):
            calls.append((seed, initial_layout))
            return json.dumps([seed, initial_layout]).encode()
        profile = lambda *args, **kw: {"candidate_configurations": [{"physical_qubits":[2,3]}]}
        def native(payload, *_):
            seed, layout = json.loads(payload)
            e = 584 if layout is None and seed == 41 else 634 if layout is None and seed == 7 else 700
            r = record(e, 1.431742 if e == 584 else 1.562813, 1347 if e == 584 else 1442)
            if layout is not None:
                r["initial_layout"] = layout
                r["final_layout"] = list(reversed(layout))
            return r
        for name, attrs in [
            ("research.qsmartselect.integration.workload_selection_v1", {"calibration_snapshot":snap}),
            ("research.qsmartselect.hardware.independent_optimizer", {"select_hardware_profile":profile}),
            ("research.qsmartselect.optimization.compiler", {"compile_candidate":compile_}),
        ]:
            module = types.ModuleType(name)
            module.__dict__.update(attrs)
            modules[name] = module
            # Needed only in the clean test fixture: no historical packages installed.
            parent = name.rsplit(".",1)[0]
            if parent not in sys.modules:
                package = types.ModuleType(parent); package.__path__ = []
                modules[parent] = package
        with patch.dict(sys.modules, modules), patch.object(s, "_load", side_effect=lambda raw: source if raw == workload else raw), \
             patch.object(s, "_qpy_bytes", side_effect=lambda r: r), patch.object(s, "native_record", side_effect=native):
            report, payloads = s.select_workload(workload, backend, validator, max_compact_qubits=4)
        self.assertLessEqual(len(calls), s.MAX_CANDIDATES)
        self.assertEqual([seed for seed, layout in calls if layout is None], list(s.SEEDS))
        self.assertTrue(any(layout == [2,3] for _, layout in calls))
        self.assertEqual(report["hardware_jobs_submitted"], 0)
        self.assertFalse(report["execution_authorized"])
        return report, payloads
    def test_search_and_preserve_exact_winner(self):
        report, payloads = self.run_search(lambda *args: {"status":"PASS_FULL_VALID_SUBSPACE"})
        r = report["recommended"]
        self.assertEqual(r["name"], "auto_seed41")
        self.assertEqual(r["sha256"], s.sha(payloads[r["name"]]))
        self.assertTrue(report["all_compile_metrics_improved_over_auto_seed7"])
    def test_partial_validation_never_recommended(self):
        report, _ = self.run_search(lambda *args: {"status":"PASS_COHERENT_PROBES_ONLY"})
        self.assertIsNone(report["recommended"])
    def test_validator_failure_falls_back(self):
        def validate(_workload, payload, *_):
            if json.loads(payload)[0] == 41:
                raise ValueError("bad candidate")
            return {"status":"PASS_FULL_VALID_SUBSPACE"}
        report, _ = self.run_search(validate)
        self.assertNotEqual(report["recommended"]["name"], "auto_seed41")
        self.assertEqual(report["validation"]["auto_seed41"]["status"], "REJECTED")
    def test_calibration_drift_blocks(self):
        with self.assertRaisesRegex(ValueError, "Calibration changed"):
            self.run_search(lambda *args: {"status":"PASS_FULL_VALID_SUBSPACE"}, drift=True)
    def test_archive_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)/"evidence.zip"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("candidates/a.qpy", b"qpy")
                z.writestr("SHA256SUMS.txt", s.sha(b"qpy")+"  candidates/a.qpy\n")
            self.assertEqual(a.read_archive(p, s.sha(p.read_bytes())), {"candidates/a.qpy":b"qpy"})
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                a.read_archive(p, "0"*64)
    def test_accept_complete_preserved_report(self):
        workload = b"synthetic workload"
        calibration = b"synthetic calibration"
        files = {"WORKLOAD.qpy":workload,"CALIBRATION.json":calibration}
        def doc(name, value):
            files[name] = s.canonical(value)
        logic = {"gates":76,"qubits":11,"clean_forward":121,"clean_inverse":121,"inverse_roundtrip":121}
        doc("WORKLOAD_VALIDATION.json", logic)
        check = {"status":"PASS_FULL_VALID_SUBSPACE","basis_cases":121,"coherent_probes":3,
                 "max_basis_residual":1e-10,"max_probe_residual":1e-10,"compact_qubits":11}
        rows, checks = [], {}
        for name,e,d,p,seed in [(a.WINNER,584,1347,1.431742,41),("01_auto_seed13",597,1372,1.463286,13)]:
            r=record(e,p,d)
            r.update(initial_layout=list(range(11)),final_layout=list(reversed(range(11))),
                     active_physical_qubits=list(range(11)))
            payload=name.encode()
            row={"name":name,"seed":seed,"record":r,"sha256":s.sha(payload)}
            rows.append(row);checks[name]=check
            files["candidates/"+name+".qpy"]=payload
            doc("candidates/"+name+".json",row)
            doc("candidates/"+name+"_VALIDATION.json",check)
        rows.extend({"name":"other"+str(i),"error":"fixture"} for i in range(17))
        doc("SEARCH_PLAN.json",{"calibration_matches_original":True,"execution_authorized":False,
                               "hardware_jobs_submitted":0,"candidates":[None]*19})
        doc("RESULTS.json",{"calibration_matches_original":True,"execution_authorized":False,
                            "hardware_jobs_submitted":0,"records":rows,"full_checks":checks,
                            "best_validated_gate_candidate":a.WINNER,"all_compile_targets_improved":[a.WINNER],
                            "references":{"ibm_auto":{"record":record(634,1.562813,1442)},
                                          "qsmartselect":{"record":record(728,1.881029,1416)}}})
        with patch.object(a,"read_archive",return_value=files), patch.object(a,"WORKLOAD_SHA",s.sha(workload)):
            handover, payload=a.accept_saved_f11("fixture")
            self.assertEqual(handover["record"]["score"]["native_entanglers"],584)
            self.assertEqual(handover["compiled_sha256"],s.sha(payload))
            self.assertFalse(handover["execution_authorized"])
            files["candidates/"+a.WINNER+".qpy"]=b"tampered"
            with self.assertRaisesRegex(ValueError, "Candidate QPY mismatch"):
                a.accept_saved_f11("fixture")

    def test_full_validation_thresholds(self):
        check = {"status":"PASS_FULL_VALID_SUBSPACE","basis_cases":121,"coherent_probes":3,
                 "max_basis_residual":1e-10,"max_probe_residual":1e-10}
        a.validate_report(check)
        for mod in ({"basis_cases":120},{"max_basis_residual":1e-2},{"status":"PASS_COHERENT_PROBES_ONLY"}):
            with self.assertRaises(ValueError):
                a.validate_report({**check, **mod})

if __name__ == "__main__":
    unittest.main()
