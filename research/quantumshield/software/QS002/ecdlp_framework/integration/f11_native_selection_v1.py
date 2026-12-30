"""QuantumShield accepts saved exact native candidates and QSmartSelect ranking.

This new compile-only contract leaves the original strict layout handover
untouched. Hardware execution requires a separately approved plan.
"""
import hashlib
import io
import json
import re
import zipfile

PRIMARY=("baseline:ibm_auto","inplace_candidate:ibm_auto","inplace_candidate:qsmartselect")
SCHEMA="QNOID-F11-VALIDATED-NATIVE-SELECTION-001"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def require(ok,why):
    if not ok:raise ValueError(why)

def read_archive(path,expected):
    raw=path.read_bytes()
    require(sha(raw)==expected.lower(),"Archive fingerprint mismatch: "+str(path))
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist()
        require(len(names)==len(set(names)) and z.testzip() is None,"Invalid archive")
        manifest=z.read("SHA256SUMS.txt")
        entries={}
        for line in manifest.decode("ascii").splitlines():
            m=re.fullmatch(r"([0-9a-fA-F]{64})  ([^/\\]+)",line)
            require(m is not None,"Invalid manifest entry")
            digest,name=m.groups()
            require(name not in entries and name not in {"SHA256SUMS.txt",".",".."},"Invalid manifest path")
            data=z.read(name)
            require(sha(data)==digest.lower(),"Manifest byte mismatch: "+name)
            entries[name]=data
        require(set(entries)|{"SHA256SUMS.txt"}==set(names),"Manifest inventory mismatch")
    return entries

def select_saved_native(compilation_archive,compilation_sha256,validation_archive,validation_sha256):
    from research.qsmartselect.integration.native_candidate_policy_v1 import rank_native_candidates
    compiled=read_archive(compilation_archive,compilation_sha256)
    validation=read_archive(validation_archive,validation_sha256)
    summary=json.loads(compiled["SUMMARY.json"])
    report=json.loads(validation["VALIDATION_REPORT.json"])
    require(summary["status"]=="PASS_COMPILATION_ONLY" and summary["execution_authorized"] is False
            and summary["hardware_jobs_submitted"]==0,"Invalid native comparison scope")
    require(report["compilation_evidence_sha256"]==compilation_sha256.lower() and report["execution_authorized"] is False
            and report["hardware_jobs_submitted"]==0,"Validation evidence binding mismatch")
    require(sha(compiled["TARGET_CALIBRATION.json"])==summary["calibration_sha256"],"Calibration binding mismatch")
    records=[]
    for case,row in summary["cases"].items():
        for mode in ("ibm_auto","qsmartselect"):
            key=case+":"+mode
            record=row.get(mode)
            check=report["checks"].get(key,{})
            status=check.get("status")
            suffix="IBM_AUTO" if mode=="ibm_auto" else "QSMARTSELECT"
            payload_name=case+"_"+suffix+".qpy"
            if record is not None:
                require(check.get("compiled_sha256")==sha(compiled[payload_name]),"Compiled validation binding mismatch: "+key)
                require(check.get("workload_sha256")==sha(compiled[case+"_WORKLOAD.qpy"]),"Workload validation binding mismatch: "+key)
                require(check.get("initial_layout")==record["initial_layout"] and check.get("final_layout")==record["final_layout"],
                        "Layout validation binding mismatch: "+key)
                if status=="PASS_FULL_VALID_SUBSPACE":
                    require(check.get("basis_cases")==121 and check.get("coherent_probes")==3,
                            "Incomplete native full-domain validation: "+key)
                    require(check.get("max_basis_residual",1)<=1e-7 and check.get("max_probe_residual",1)<=1e-7,
                            "Native residual threshold failed: "+key)
            records.append({"candidate":key,"score":record["score"] if record else None,
                "native_math_status":status,"logical_qubits":row["logical"]["qubits"],
                "compiled_sha256":check.get("compiled_sha256")})
    ranking=rank_native_candidates(records)
    ready=all(report["checks"].get(key,{}).get("status")=="PASS_FULL_VALID_SUBSPACE" for key in PRIMARY)
    if not ready:ranking["recommended"]=None
    chosen=ranking["recommended"]
    response=None
    if chosen is not None:
        case,mode=chosen["candidate"].split(":")
        row=summary["cases"][case][mode]
        response={"schema":SCHEMA,"producer":"QSmartSelect","consumer":"QuantumShield",
             "candidate":chosen["candidate"],"backend":summary["backend"],
             "compiled_sha256":chosen["compiled_sha256"],
             "workload_sha256":sha(compiled[case+"_WORKLOAD.qpy"]),
             "initial_layout":row["initial_layout"],"final_layout":row["final_layout"],
             "active_physical_qubits":row["active_physical_qubits"],
             "calibration_sha256":summary["calibration_sha256"],
             "compilation_evidence_sha256":compilation_sha256.lower(),
             "validation_evidence_sha256":validation_sha256.lower(),
             "execution_authorized":False}
    return {"primary_candidates_fully_validated":ready,"ranking":ranking,"handover":response,
            "execution_authorized":False,"hardware_jobs_submitted":0}
