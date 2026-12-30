"""QSmartSelect: compare validated native implementations, including IBM auto.

No mathematical algorithm definition, no hardware execution. Error-sum ranking
is the existing 053B proxy, not a fidelity prediction.
"""
import math

POLICY="QSMARTSELECT-NATIVE-CANDIDATE-SELECTION-1.0.0"

def rank_native_candidates(records):
    ranked,rejected=[],[]
    for record in records:
        key=record["candidate"]
        score=record.get("score")
        if score is None:
            reason="no eligible compiled layout"
        elif record.get("native_math_status")!="PASS_FULL_VALID_SUBSPACE":
            reason="native math not fully validated"
        elif score.get("complete_error_coverage") is not True:
            reason="incomplete calibration error coverage"
        elif not math.isfinite(score["known_error_sum_proxy"]) or score["known_error_sum_proxy"]<0:
            reason="invalid calibration proxy"
        else:
            ranked.append({"candidate":key,"native_entanglers":score["native_entanglers"],
                "depth":score["depth"],"known_error_sum_proxy":score["known_error_sum_proxy"],
                "logical_qubits":record["logical_qubits"],"compiled_sha256":record["compiled_sha256"]})
            continue
        rejected.append({"candidate":key,"reason":reason})
    ranked.sort(key=lambda c:(c["known_error_sum_proxy"],c["native_entanglers"],c["depth"],c["candidate"]))
    return {"policy":POLICY,"ranked_eligible":ranked,"ineligible":rejected,
            "recommended":ranked[0] if ranked else None,"execution_authorized":False,
            "hardware_jobs_submitted":0}

