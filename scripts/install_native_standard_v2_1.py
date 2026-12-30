"""Promote a new immutable, compile-only standard after local tests pass."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

ROOT=Path.home()/"QNOID"
OLD="QSmartSelect-Routing-v2.0.0"
NEW="QSmartSelect-Routing-v2.1.0"
EVIDENCE_REL="development_archive/integration/QSMARTSELECT_NATIVE_SYNTHESIS_11Q_v1.0.0/QNOID_11Q_Native_Synthesis_run-20261230T213140096497Z_20261230T213750662802Z.zip"
EVIDENCE_SHA="1376e8c8a855268e43618545fab847bbba52657153e49bddde247ae178530b10"
def sha(x):return hashlib.sha256(x).hexdigest()
def require(ok,message):
    if not ok:raise RuntimeError(message)
def read_manifest(directory):
    obj={}
    for line in (directory/"SHA256SUMS.txt").read_text("ascii").splitlines():
        digest,name=line.split("  ",1)
        require(name not in obj and len(digest)==64,"Invalid manifest entry")
        path=directory/name
        require(path.resolve().is_relative_to(directory.resolve()) and path.is_file(),"Manifest path missing/unsafe")
        require(sha(path.read_bytes())==digest,"Fingerprint mismatch: "+name)
        obj[name]=digest
    return obj
def put(stage,name,data):
    p=stage/name
    require(p.resolve().is_relative_to(stage.resolve()),"Unsafe installation path")
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(data)
def main():
    import qiskit
    import qiskit_ibm_runtime
    require(qiskit.__version__=="2.6.3","Use the established QNOID .venv Python with Qiskit 2.6.3")
    package=Path(__file__).resolve().parents[1]
    files=read_manifest(package)
    require("scripts/install_native_standard_v2_1.py" in files,"Installer not pinned")
    root=ROOT/"development_archive/standard_software"
    old,target=root/OLD,root/NEW
    require(old.is_dir(),"Installed routing v2.0.0 directory missing")
    require(not target.exists(),"Version 2.1.0 exists; refusing overwrite")
    ev=ROOT/EVIDENCE_REL
    require(sha(ev.read_bytes())==EVIDENCE_SHA,"Original evidence fingerprint differs")
    with zipfile.ZipFile(ev) as z:
        require(z.testzip() is None and len(z.namelist())==len(set(z.namelist())),"Evidence archive corrupted")
        entries=dict(reversed(x.split("  ",1)) for x in z.read("SHA256SUMS.txt").decode().splitlines())
        require(set(entries)|{"SHA256SUMS.txt"}==set(z.namelist()) and all(sha(z.read(n))==h for n,h in entries.items()),"Evidence inventory differs")
    prior=json.loads((package/"PRIOR_SOURCE_PINS.json").read_bytes())
    old_manifest=read_manifest(old)
    for name,h in prior.items():
        require(old_manifest.get(name)==h and sha((old/name).read_bytes())==h,"Previous version source mismatch: "+name)
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    stage=target.with_name(NEW+".staging-"+stamp);stage.mkdir()
    for name in prior:put(stage,name,(old/name).read_bytes())
    for name in files:put(stage,name,(package/name).read_bytes())
    env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(stage),str(stage/"research")]),PYTHONDONTWRITEBYTECODE="1")
    logs=[]
    for test in ("test_qsmartselect_routing_v2.py","test_native_policy_v2_1.py","test_native_sdk_v2_1.py"):
        p=subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-p",test,"-v"],
                         cwd=stage,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        print(p.stdout,flush=True);logs.append(test+"\n"+p.stdout)
        require(p.returncode==0,"Regression or SDK test failed; previous standard unchanged. Staging folder: "+str(stage))
    put(stage,"INSTALL_TESTS.txt","\n".join(logs).encode())
    record={"standard":NEW,"previous_standard":OLD,"status":"PASS","qiskit":qiskit.__version__,
            "qiskit_ibm_runtime":qiskit_ibm_runtime.__version__,"evidence_sha256":EVIDENCE_SHA,
            "timestamp_utc":stamp,"generic_sdk_tests":"PASS","routing_regressions":"PASS",
            "native_policy_tests":"PASS","hardware_jobs_submitted":0,"execution_authorized":False,
            "selection_entrypoint":"research.qsmartselect.integration.workload_selection_v2_1.select_workload",
            "workflow_entrypoint":"research.quantumshield.software.QS002.ecdlp_framework.integration.qsmartselect_workflow_v2_1.optimise"}
    put(stage,"INSTALL.json",json.dumps(record,indent=2,sort_keys=True).encode())
    names=sorted(p for p in stage.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    put(stage,"SHA256SUMS.txt","".join(sha(p.read_bytes())+"  "+p.relative_to(stage).as_posix()+"\n" for p in names).encode("ascii"))
    read_manifest(stage)
    require(not target.exists(),"Destination appeared; refusing overwrite")
    stage.rename(target)
    print("Standard installed:",target)
    print("Previous standard preserved:",old)
    print("Original native synthesis archive fingerprint: MATCH")
    print("Hardware jobs submitted: 0")
    print("QSMARTSELECT NATIVE STANDARD v2.1.0: PASS (compile-only)")
if __name__=="__main__":main()
