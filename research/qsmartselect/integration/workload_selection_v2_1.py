"""Standard v2.1: preserved routing search followed by native synthesis.

Quantum workload owner supplies the full native semantic validator. No jobs.
"""
import copy
from . import workload_selection_v2 as routing
from ..optimization import native_synthesis as synthesis

POLICY="QSMARTSELECT-NATIVE-ROUTING-SYNTHESIS-2.1.0"

def same_mapping(a,b):
    return all(a[k]==b[k] for k in ("initial_layout","final_layout","compact_physical_qubits")) and            set(a["active_physical_qubits"])<=set(b["active_physical_qubits"])

def select_workload(workload_qpy,backend,validate_native,*,max_compact_qubits=13):
    from .workload_selection_v1 import calibration_snapshot
    # v2 remains unchanged, including its full-validator requirements.
    base_report,base_payloads=routing.select_workload(workload_qpy,backend,validate_native,
                                                      max_compact_qubits=max_compact_qubits)
    report=copy.deepcopy(base_report)
    payloads=dict(base_payloads)
    report.update(policy=POLICY,routing_policy=routing.POLICY,
                  routing_recommended=copy.deepcopy(base_report["recommended"]),
                  native_synthesis={"status":"NOT_ATTEMPTED","candidates":[],"blocks":[],
                                    "hardware_performance_claim":False},
                  hardware_jobs_submitted=0,execution_authorized=False)
    stage=report["native_synthesis"]
    incumbent=base_report["recommended"]
    if incumbent is None:
        stage["reason"]="No fully validated routing incumbent"
        return report,payloads
    routing.require(base_report["validation"][incumbent["name"]]["status"]=="PASS_FULL_VALID_SUBSPACE",
                    "Routing incumbent not fully validated")
    raw=payloads[incumbent["name"]]
    routing.require(routing.sha(raw)==incumbent["sha256"],"Incumbent fingerprint mismatch")
    snap=base_report["calibration"]
    calhash=base_report["calibration_sha256"]
    def check_calibration():
        routing.require(routing.sha(routing.canonical(calibration_snapshot(backend)))==calhash,
                        "Calibration changed during synthesis")
    check_calibration()
    try:
        core=routing._load(raw)
        base,variants,blocks=synthesis.build_candidates(core,backend,snap)
        stage.update(incumbent_metrics=base,blocks=blocks,status="INCUMBENT_RETAINED")
    except Exception as exc:
        stage.update(status="INCUMBENT_RETAINED",reason=f"{type(exc).__name__}: {exc}")
        check_calibration()
        return report,payloads
    validated=[]
    source=routing._load(workload_qpy)
    for method in synthesis.METHODS:
        entry=variants[method]
        name=incumbent["name"]+"__"+method
        row={"name":name,"method":method,"parent":incumbent["name"],"seed":incumbent["seed"],
             "metrics":entry["metrics"],"choices":entry["choices"],"eligible":False}
        stage["candidates"].append(row)
        try:
            routing.require(entry["eligible"],"No strict global compile improvement")
            payload=routing._qpy_bytes(entry["circuit"])
            reloaded=routing._load(payload)
            rec=routing.native_record(reloaded,backend,source.num_qubits,max_compact_qubits)
            routing.require(same_mapping(rec,incumbent["record"]),"Physical mapping changed")
            met=synthesis.native_metrics(reloaded,list(range(reloaded.num_qubits)),backend,
                                         synthesis.calibration_table(snap))
            routing.require(synthesis.admissible(met,base),"Reloaded native resources failed")
            routing.require(routing.resource_key(rec)[0]==met["native_entanglers"],
                            "Native scoring mismatch")
            routing.require(routing.resource_key(rec)[0]<routing.resource_key(incumbent["record"])[0]
                            and routing.resource_key(rec)[1]<=routing.resource_key(incumbent["record"])[1]+1e-12
                            and routing.resource_key(rec)[2]<=routing.resource_key(incumbent["record"])[2],
                            "Existing routing metrics regressed")
            check=validate_native(workload_qpy,payload,rec,snap)
            routing.canonical(check)
            routing.require(check.get("status")=="PASS_FULL_VALID_SUBSPACE",
                            "Full native equivalence not certified")
            row.update(eligible=True,sha256=routing.sha(payload),record=rec,metrics=met)
            payloads[name]=payload
            report["validation"][name]=check
            validated.append(row)
        except Exception as exc:
            row["reason"]=f"{type(exc).__name__}: {exc}"
            report["validation"][name]={"status":"REJECTED","reason":row["reason"]}
    check_calibration()
    if validated:
        winner=min(validated,key=lambda r:(synthesis.local_key(r["metrics"]),r["name"]))
        report["recommended"]=copy.deepcopy(winner)
        stage["status"]="SYNTHESIS_SELECTED"
    report["candidates"]+=stage["candidates"]
    report["ranked_eligible"] = [r["name"] for r in routing.eligible_rank(report["candidates"])]
    control=report["auto_seed7_control"]
    report["all_compile_metrics_improved_over_auto_seed7"]=bool(control and
        routing.improved_on(report["recommended"]["record"],control["record"]))
    return report,payloads
