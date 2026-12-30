"""Install the versioned QSmartSelect routing standard from this pinned package.
Preserve source and exact saved F11 winner locally; no compilation or IBM jobs.
"""
import datetime
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile

# Filled from the tested new source bytes when this release is assembled.
PINS = {'docs/standards/QNOID_QSMARTSELECT_ROUTING_STANDARD_v2.0.0.md': 'a79455e595d43c16afe8677d65e44f7eb57e497576f662c1845468471c7f831a',
 'research/qsmartselect/integration/workload_selection_v2.py': '3e8c533087f88643f0e6f5a39e6f07996540c9d8d015de79ff1809916ac5eeb7',
 'research/quantumshield/software/QS002/ecdlp_framework/integration/f11_routing_acceptance_v2.py': 'afc39822321947aef780e2152ca8d7933b0a3fd840a12b35bdc68b89b9f96441',
 'research/quantumshield/software/QS002/ecdlp_framework/integration/qsmartselect_workflow_v2.py': '2dbe544ba571d5e9391d25a5a99759159e90a7d94423d4575a70011728380d34',
 'tests/test_qsmartselect_routing_v2.py': 'ba83f944b0e7a1d15e744d6504937a06a49c8b815e6cf878255bffa9c5decd4e'}
ROOT = Path.home() / "QNOID"
EVIDENCE = ROOT / "development_archive/integration/F11_ROUTING_SEARCH/QNOID_F11_Routing_Search_20261230T183206870302Z.zip"
EVIDENCE_SHA = "87e10fba5bf2702681bf82127a14a3e111fffb2732a466b5907ff35c488336ce"

def sha(raw): return hashlib.sha256(raw).hexdigest()

def require(ok, message):
    if not ok: raise RuntimeError(message)

def main():
    package = Path(__file__).resolve().parents[1]
    import qiskit
    require(qiskit.__version__ == "2.6.3", "Use the established QNOID .venv interpreter")
    raw = EVIDENCE.read_bytes()
    require(sha(raw) == EVIDENCE_SHA, "Routing search archive fingerprint mismatch")
    target = ROOT / "development_archive/standard_software/QSmartSelect-Routing-v2.0.0"
    require(not target.exists(), "Standard directory already exists; refusing overwrite")
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    stage = target.with_name(target.name + ".staging-" + stamp)
    stage.mkdir(parents=True)
    def put(path, data):
        p = stage / path
        require(p.resolve().is_relative_to(stage.resolve()), "Unsafe path")
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("xb") as f: f.write(data)
    # Use precisely the archived dependencies used by the successful search.
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.testzip() is None and len(z.namelist()) == len(set(z.namelist())), "Invalid archive")
        for name in z.namelist():
            prefix = "verified_dependencies/"
            if name.startswith(prefix+"research/") and name.endswith(".py"):
                put(name[len(prefix):], z.read(name))
    for path, expected in PINS.items():
        data = (package / path).read_bytes()
        require(sha(data) == expected, "New software fingerprint mismatch: " + path)
        put(path, data)
    put("scripts/install_qsmartselect_routing_v2.py", Path(__file__).read_bytes())
    # Execute only tests for the new pure policy (with synthetic compiler/target).
    proc = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests",
                           "-p", "test_qsmartselect_routing_v2.py", "-v"], cwd=stage)
    require(proc.returncode == 0, "Policy regression failed")
    sys.path.insert(0, str(stage))
    from research.quantumshield.software.QS002.ecdlp_framework.integration.f11_routing_acceptance_v2 import accept_saved_f11
    handover, qpy = accept_saved_f11(EVIDENCE)
    put("accepted_evidence/SELECTED.qpy", qpy)
    put("accepted_evidence/HANDOVER.json", json.dumps(handover, indent=2, sort_keys=True, allow_nan=False).encode())
    put("INSTALL.json", json.dumps({"standard":"QSmartSelect-Routing-v2.0.0","installer_sha256":sha(Path(__file__).read_bytes()),"qiskit":qiskit.__version__,
         "evidence_sha256":EVIDENCE_SHA,"new_source_pins":PINS,"execution_authorized":False}, sort_keys=True, indent=2).encode())
    files = sorted(p for p in stage.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    put("SHA256SUMS.txt", "".join(sha(p.read_bytes())+"  "+p.relative_to(stage).as_posix()+"\n"
        for p in files).encode("ascii"))
    stage.rename(target)
    print("Standard installed:", target)
    print("Selected:", handover["candidate"], "| native entanglers:", handover["record"]["score"]["native_entanglers"])
    print("Exact selected QPY SHA256:", handover["compiled_sha256"])
    print("IBM automatic in-place control: 634 entanglers | prior 149/30250 joint successes")
    print("Hardware jobs submitted: 0")
    print("QSMARTSELECT ROUTING STANDARD v2.0.0: PASS (compile-only)")

if __name__ == "__main__":
    main()
