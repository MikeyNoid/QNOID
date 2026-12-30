"""Read-only acceptance of the preserved F11 routing-search evidence.

No Qiskit import or compilation. Whole ZIP pin is from the reported local run.
The existing archived complete valid-subspace checks are reused, not repeated.
"""
import hashlib
import io
import json
import math
from pathlib import Path, PurePosixPath
import re
import zipfile

from research.qsmartselect.integration.workload_selection_v2 import (
    POLICY, eligible_rank, improved_on, require, sha,
)

EVIDENCE_SHA = "87e10fba5bf2702681bf82127a14a3e111fffb2732a466b5907ff35c488336ce"
WORKLOAD_SHA = "1a9e0abb571b8a5bf1a3a36f1d5f14ee11a4092d671a1be2b36c8692d87209bc"
WINNER = "03_auto_seed41"
SCHEMA = "QNOID-QS-F11-ROUTING-ACCEPTANCE-002"

def read_archive(path, expected):
    raw = Path(path).read_bytes()
    require(sha(raw) == expected, "Preserved archive SHA-256 mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = z.namelist()
        require(len(set(names)) == len(names) and z.testzip() is None, "ZIP integrity failed")
        contents = {}
        for line in z.read("SHA256SUMS.txt").decode("ascii").splitlines():
            m = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
            require(m is not None, "Invalid manifest line")
            digest, name = m.groups()
            components = name.split("/")
            require(name != "SHA256SUMS.txt" and name not in contents and "\\" not in name
                    and not any(x in ("", ".", "..") for x in components)
                    and not PurePosixPath(name).is_absolute(), "Invalid member path")
            data = z.read(name)
            require(sha(data) == digest, "Manifest mismatch: " + name)
            contents[name] = data
        require(set(names) == set(contents) | {"SHA256SUMS.txt"}, "ZIP inventory mismatch")
        return contents

def validate_report(check):
    require(check.get("status") == "PASS_FULL_VALID_SUBSPACE" and check.get("basis_cases") == 121
            and check.get("coherent_probes") == 3, "Full F11 basis/coherence check missing")
    for field in ("max_basis_residual", "max_probe_residual"):
        v = check.get(field)
        require(type(v) in (int, float) and math.isfinite(v) and 0 <= v <= 1e-7,
                "Native residual failed")

def accept_saved_f11(archive):
    files = read_archive(archive, EVIDENCE_SHA)
    report = json.loads(files["RESULTS.json"])
    plan = json.loads(files["SEARCH_PLAN.json"])
    require(sha(files["WORKLOAD.qpy"]) == WORKLOAD_SHA, "Wrong workload")
    logic = json.loads(files["WORKLOAD_VALIDATION.json"])
    require(logic["gates"] == 76 and logic["qubits"] == 11, "Wrong logical design")
    for field in ("clean_forward", "clean_inverse", "inverse_roundtrip"):
        require(logic[field] == 121, "Logical arithmetic check missing")
    require(report["calibration_matches_original"] is True and plan["calibration_matches_original"] is True,
            "Calibration mismatch")
    for value in (report, plan):
        require(value["execution_authorized"] is False and value["hardware_jobs_submitted"] == 0,
                "Not a compile-only experiment")
    require(len(report["records"]) == 19 and len(plan["candidates"]) == 19, "Incomplete search")
    rows = []
    for row in report["records"]:
        name = row["name"]
        require(re.fullmatch(r"[a-zA-Z0-9_]+", name) is not None, "Invalid candidate name")
        check = report["full_checks"].get(name)
        if not check or check.get("status") != "PASS_FULL_VALID_SUBSPACE":
            continue
        validate_report(check)
        require(json.loads(files[f"candidates/{name}.json"]) == row, "Candidate evidence mismatch")
        require(json.loads(files[f"candidates/{name}_VALIDATION.json"]) == check, "Validation evidence mismatch")
        require(sha(files[f"candidates/{name}.qpy"]) == row["sha256"], "Candidate QPY mismatch")
        record = row["record"]
        for field in ("initial_layout", "final_layout"):
            layout = record[field]
            require(len(layout) == len(set(layout)) == 11 and all(type(q) is int and q >= 0 for q in layout),
                    "Invalid layout")
        require(check.get("compact_qubits") == len(set(record["initial_layout"]) |
                set(record["final_layout"]) | set(record["active_physical_qubits"])), "Compact width mismatch")
        rows.append(row)
    ranked = eligible_rank(rows)
    require(len(ranked) == 2 and ranked[0]["name"] == WINNER, "Unexpected validated recommendation")
    best = ranked[0]
    require(report["best_validated_gate_candidate"] == WINNER and WINNER in report["all_compile_targets_improved"],
            "Winner not reported")
    incumbent = report["references"]["ibm_auto"]["record"]
    former_selected = report["references"]["qsmartselect"]["record"]
    require(incumbent["score"]["native_entanglers"] == 634 and former_selected["score"]["native_entanglers"] == 728,
            "Unexpected baseline")
    require(best["record"]["score"]["native_entanglers"] == 584 and improved_on(best["record"], incumbent)
            and improved_on(best["record"], former_selected), "Compilation targets not improved")
    handover = {"schema": SCHEMA, "policy": POLICY, "producer": "QSmartSelect", "consumer": "QuantumShield",
                "candidate": WINNER, "candidate_source": "IBM automatic multi-seed compilation",
                "seed": best["seed"], "workload_sha256": WORKLOAD_SHA, "compiled_sha256": best["sha256"],
                "archive_sha256": EVIDENCE_SHA, "calibration_sha256": sha(files["CALIBRATION.json"]),
                "record": best["record"], "validation": report["full_checks"][WINNER],
                "ibm_auto_inplace_control": incumbent, "previous_qsmartselect": former_selected,
                "hardware_joint_success_of_control": {"successes": 149, "shots": 30250},
                "hardware_performance_of_candidate": "NOT_TESTED", "execution_authorized": False,
                "hardware_jobs_submitted": 0}
    return handover, files[f"candidates/{WINNER}.qpy"]
