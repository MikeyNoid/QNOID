import copy
import math
import unittest
from unittest.mock import patch
from types import SimpleNamespace
from research.qsmartselect.optimization import native_synthesis as n
from research.qsmartselect.integration import workload_selection_v2_1 as s
r=s.routing

def metrics(**kw):
    return dict(native_entanglers=108,depth=328,total_error_proxy=.427626,two_qubit_error_proxy=.341399,
                duration_s_proxy=1.0752e-5,max_two_qubit_error=.007546,gate_count=560,**kw) if not kw else {**metrics(),**kw}

def record(m,layout=(0,1)):
    return dict(score=dict(native_entanglers=m["native_entanglers"],known_error_sum_proxy=m["total_error_proxy"],
                           depth=m["depth"],complete_error_coverage=True),
                initial_layout=list(layout),final_layout=list(reversed(layout)),active_physical_qubits=[0,1],
                compact_physical_qubits=[0,1])
class Policy(unittest.TestCase):
    def test_partition(self):
        src=[("cz",(0,1),"a"),("rx",(1,),"b"),("cz",(1,2),"c"),
             ("barrier",(0,1,2),"d"),("rz",(1,),"e")]
        got=n.partition(src)
        self.assertEqual([x for _,b in got for x in b],src)
        self.assertEqual([w for w,b in got],[(0,1),(1,2),(0,1,2),(1,)])
    def test_invalid_gate_and_angles(self):
        with self.assertRaises(ValueError):n.partition([("ccx",(0,1,2),None)])
        for x in (-.1,math.pi,float("nan")):self.assertFalse(n.angle_ok("rzz",[x]))
        self.assertTrue(n.angle_ok("rzz",[math.pi/2]))
    def test_admissibility(self):
        old=metrics()
        new=metrics(native_entanglers=72,depth=314,total_error_proxy=.263461,two_qubit_error_proxy=.195039,
                    duration_s_proxy=7.432e-6,max_two_qubit_error=.005492,gate_count=565)
        self.assertTrue(n.admissible(new,old))
        for k,v in [("native_entanglers",108),("depth",329),("total_error_proxy",.5),("two_qubit_error_proxy",.5),
                    ("duration_s_proxy",2e-5),("max_two_qubit_error",.02)]:
            self.assertFalse(n.admissible({**new,k:v},old))
    def test_same_mapping(self):
        a=record(metrics())
        self.assertTrue(s.same_mapping(a,a))
        self.assertFalse(s.same_mapping({**a,"final_layout":[0,1]},a))
    def run_wrapper(self,*,validator=None,drift=False,failed=False,no_incumbent=False,map_changed=False,miss=False):
        old=metrics();cz=metrics(native_entanglers=72,depth=264,total_error_proxy=.284764,two_qubit_error_proxy=.221467,
                                 duration_s_proxy=7.36e-6,max_two_qubit_error=.007546,gate_count=477)
        fr=metrics(native_entanglers=72,depth=314,total_error_proxy=.263461,two_qubit_error_proxy=.195039,
                       duration_s_proxy=7.432e-6,max_two_qubit_error=.005492,gate_count=565)
        snap={"operations":[]};base={"name":"auto_seed7","seed":7,"sha256":r.sha(b"old"),"record":record(old)}
        report=dict(recommended=None if no_incumbent else base,validation={"auto_seed7":{"status":"PASS_FULL_VALID_SUBSPACE"}},
                    calibration=snap,calibration_sha256=r.sha(r.canonical(snap)),candidates=[base],
                    ranked_eligible=["auto_seed7"],auto_seed7_control=base)
        objs={b"source":SimpleNamespace(num_qubits=2),b"old":"core",
              b"cz":SimpleNamespace(num_qubits=2,tag="cz"),b"fr":SimpleNamespace(num_qubits=2,tag="fr")}
        variants={"cz_kak":{"circuit":b"cz","metrics":cz,"choices":{},"eligible":True},
                  "fractional_kak":{"circuit":b"fr","metrics":fr,"choices":{},"eligible":True}}
        def rec(obj,*_):
            out=record(cz if obj.tag=="cz" else fr)
            if map_changed:out["final_layout"]=[0,1]
            return out
        def fresh(_):
            return {"operations":[1]} if drift else snap
        import sys
        from types import ModuleType
        mod=ModuleType("research.qsmartselect.integration.workload_selection_v1")
        mod.calibration_snapshot=fresh
        with patch.dict(sys.modules,{mod.__name__:mod}),patch.object(r,"select_workload",return_value=(report,{"auto_seed7":b"old"})),              patch.object(r,"_load",side_effect=lambda x:objs[x]),patch.object(r,"_qpy_bytes",side_effect=lambda x:x),              patch.object(r,"native_record",side_effect=rec),patch.object(n,"build_candidates",side_effect=ValueError("missing") if failed else None,return_value=(old,variants,[])),              patch.object(n,"native_metrics",side_effect=lambda obj,*_:cz if obj.tag=="cz" else fr):
            res,payloads=s.select_workload(b"source",object(),validator or (lambda *_:{"status":"PASS_FULL_VALID_SUBSPACE"}))
        self.assertEqual(res["hardware_jobs_submitted"],0);self.assertFalse(res["execution_authorized"])
        self.assertEqual(report["recommended"],None if no_incumbent else base)
        return res,payloads
    def test_select_best(self):
        report,payloads=self.run_wrapper()
        self.assertEqual(report["recommended"]["method"],"fractional_kak")
        self.assertEqual(report["recommended"]["sha256"],r.sha(payloads[report["recommended"]["name"]]))
        self.assertIn("auto_seed7",payloads)
    def test_partial_rejected(self):
        report,_=self.run_wrapper(validator=lambda *_:{"status":"PASS_COHERENT_PROBES_ONLY"})
        self.assertEqual(report["recommended"]["name"],"auto_seed7")
    def test_fractional_failure_uses_cz(self):
        report,_=self.run_wrapper(validator=lambda _,p,*a:{"status":"REJECTED" if p==b"fr" else "PASS_FULL_VALID_SUBSPACE"})
        self.assertEqual(report["recommended"]["method"],"cz_kak")
    def test_no_incumbent(self):
        report,_=self.run_wrapper(no_incumbent=True)
        self.assertIsNone(report["recommended"])
    def test_failure_retains_incumbent(self):
        for kwargs in ({"failed":True},{"map_changed":True}):
            report,_=self.run_wrapper(**kwargs)
            self.assertEqual(report["recommended"]["name"],"auto_seed7")
    def test_calibration_drift_rejected(self):
        with self.assertRaisesRegex(ValueError,"Calibration changed"):self.run_wrapper(drift=True)
if __name__=="__main__":unittest.main()
