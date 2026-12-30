"""Generic exact local Heron native synthesis. No backend jobs or workload maths.

Inputs are already-routed unitary native circuits. Only contiguous <=2-wire
blocks are replaced, with exact matrix verification (including global phase).
No optimisation across barriers or outside the existing physical mapping.
"""
import math
from collections import Counter

BASIS = ("rx", "rz", "sx", "x", "cz", "rzz")
METHODS = ("cz_kak", "fractional_kak")
ENTANGLERS = {"cz", "rzz"}
MAX_TWO_QUBIT_ERROR = 0.015
MAX_BLOCKS = 5000

def require(ok, message):
    if not ok:
        raise ValueError(message)

def angle_ok(name, params):
    try:
        values = [float(x) for x in params]
        return all(math.isfinite(x) for x in values) and (name != "rzz" or
               (len(values) == 1 and 0 <= values[0] <= math.pi / 2))
    except (ValueError, TypeError, OverflowError):
        return False

def partition(instructions):
    """List of (gate name, physical wire tuple, opaque instruction), ordered."""
    result, block, wires = [], [], set()
    def flush():
        if block:
            result.append((tuple(sorted(wires)), tuple(block)))
            block.clear()
            wires.clear()
    for name, qargs, item in instructions:
        if name == "barrier":
            flush()
            result.append((tuple(qargs), ((name, qargs, item),)))
            continue
        require(name in BASIS and 1 <= len(qargs) <= 2 and len(set(qargs)) == len(qargs),
                "Unsupported instruction for exact local synthesis")
        if len(wires.union(qargs)) > 2:
            flush()
        wires.update(qargs)
        block.append((name, qargs, item))
    flush()
    require(len(result) <= MAX_BLOCKS, "Local synthesis block budget exceeded")
    return result

def instruction_rows(circuit):
    require(circuit.num_clbits == 0 and not circuit.parameters, "Bound unitary core required")
    rows = []
    for item in circuit.data:
        require(not item.clbits, "Classical instruction")
        name = item.operation.name
        q = tuple(circuit.find_bit(x).index for x in item.qubits)
        require(name == "barrier" or (name in BASIS and angle_ok(name, item.operation.params)),
                "Unsupported gate or fractional angle")
        rows.append((name, q, item.operation))
    return rows

def calibration_table(snapshot):
    rows = {}
    for x in snapshot["operations"]:
        if x["qargs"] is None or x["gate"] not in BASIS:
            continue
        k = (x["gate"], tuple(x["qargs"]))
        require(k not in rows, "Duplicate calibration property")
        rows[k] = x
    return rows

def native_metrics(circuit, physical, backend, table):
    """Complete operation coverage, unscheduled earliest-start duration proxy."""
    require(len(physical) == circuit.num_qubits and len(set(physical)) == len(physical),
            "Physical wire mapping mismatch")
    end = [0.] * len(physical)
    counts = Counter()
    error = two = worst = 0.
    for name, local, op in instruction_rows(circuit):
        if name == "barrier":
            t = max((end[i] for i in local), default=0.)
            for i in local:
                end[i] = t
            continue
        q = tuple(physical[i] for i in local)
        require(backend.target.instruction_supported(operation_name=name, qargs=q,
                 parameters=list(op.params)), "Native operation unsupported on fixed physical wires")
        prop = table.get((name, q))
        require(prop is not None, "Missing gate calibration")
        err, dur = prop.get("error"), prop.get("duration_s")
        require(isinstance(err,(int,float)) and math.isfinite(err) and 0 <= err <= 1 and
                isinstance(dur,(int,float)) and math.isfinite(dur) and dur >= 0,
                "Incomplete or invalid gate error/duration")
        error += err
        counts[name] += 1
        if name in ENTANGLERS:
            require(len(local) == 2, "Bad entangler arity")
            two += err
            worst = max(worst, err)
        t = max(end[i] for i in local) + dur
        for i in local:
            end[i] = t
    return {"native_entanglers":sum(counts[n] for n in ENTANGLERS),
            "total_error_proxy":error, "two_qubit_error_proxy":two,
            "max_two_qubit_error":worst, "depth":int(circuit.depth()),
            "duration_s_proxy":max(end,default=0.),
            "gate_counts":dict(counts), "gate_count":sum(counts.values())}

def local_key(m):
    return (m["native_entanglers"],m["total_error_proxy"],m["depth"],m["gate_count"])

def admissible(new, old):
    """Strict entangler gain, no regression in other global compile proxies."""
    eps = 1e-12
    return (new["native_entanglers"] < old["native_entanglers"]
            and new["depth"] <= old["depth"]
            and new["total_error_proxy"] <= old["total_error_proxy"]+eps
            and new["two_qubit_error_proxy"] <= old["two_qubit_error_proxy"]+eps
            and new["duration_s_proxy"] <= old["duration_s_proxy"]+eps
            and new["max_two_qubit_error"] <= min(MAX_TWO_QUBIT_ERROR,old["max_two_qubit_error"])+eps)

def equivalent_exact(original,candidate):
    """Check matrices and explicitly align the candidate's global phase."""
    import numpy as np
    from qiskit.quantum_info import Operator
    a,b = Operator(original),Operator(candidate)
    require(a.equiv(b,atol=1e-9,rtol=1e-9),"Local unitary equivalence failed")
    overlap = np.vdot(b.data,a.data)
    require(abs(overlap)>0,"Zero operator overlap")
    candidate.global_phase += float(np.angle(overlap))
    require(np.allclose(Operator(candidate).data,a.data,rtol=1e-9,atol=1e-9),
            "Exact phase-aligned matrix check failed")
    return candidate

def synthesize_local(block,method):
    from qiskit import transpile
    from qiskit.circuit.library import CZGate,RZZGate
    from qiskit.quantum_info import Operator
    from qiskit.synthesis import TwoQubitBasisDecomposer,TwoQubitControlledUDecomposer
    from qiskit.transpiler import PassManager
    if method=="cz_kak":
        dec=TwoQubitBasisDecomposer(CZGate(),basis_fidelity=1.0,euler_basis="ZXZ",pulse_optimize=False)
        result=transpile(dec(Operator(block).data),basis_gates=[g for g in BASIS if g!="rzz"],
                         optimization_level=1,seed_transpiler=7,approximation_degree=1.0)
    elif method=="fractional_kak":
        from qiskit_ibm_runtime.transpiler.passes import FoldRzzAngle
        dec=TwoQubitControlledUDecomposer(RZZGate,euler_basis="ZXZ")
        result=transpile(dec(Operator(block).data),basis_gates=list(BASIS),
                         optimization_level=1,seed_transpiler=7,approximation_degree=1.0)
        result=PassManager([FoldRzzAngle()]).run(result)
        result=transpile(result,basis_gates=list(BASIS),optimization_level=0,
                         seed_transpiler=7,approximation_degree=1.0)
    else:
        raise ValueError("Unknown decomposition")
    require(result.num_qubits==block.num_qubits,"Synthesis width mismatch")
    instruction_rows(result)
    return equivalent_exact(block,result)

def build_candidates(compiled,backend,snapshot):
    """Return candidate circuits and diagnostics, without changing the incumbent.

    The generic standard adapts the benchmark's local synthesis to an already
    compiled native core. It does not depend on benchmark routes, input values,
    mirror cancellation, hardware credentials or experiment-specific constants.
    """
    from qiskit import QuantumCircuit
    require(compiled.num_qubits==backend.num_qubits,"Backend width mismatch")
    table=calibration_table(snapshot)
    physical=list(range(compiled.num_qubits))
    original_metrics=native_metrics(compiled,physical,backend,table)
    blocks=partition(instruction_rows(compiled))
    assembled={method:compiled.copy() for method in METHODS}
    for out in assembled.values():
        out.data.clear()
        out.global_phase=compiled.global_phase
    counts={method:Counter() for method in METHODS}
    records=[]
    for index,(wires,items) in enumerate(blocks):
        if items[0][0]=="barrier":
            for out in assembled.values():
                out.append(items[0][2],list(wires))
            continue
        local=QuantumCircuit(len(wires))
        ix={p:i for i,p in enumerate(wires)}
        for name,q,op in items:
            local.append(op,[ix[p] for p in q])
        choices={"original":local}
        ranks={"original":native_metrics(local,wires,backend,table)}
        failures={}
        if len(wires)==2 and ranks["original"]["native_entanglers"]:
            for method in METHODS:
                try:
                    qc=synthesize_local(local,method)
                    ranks[method]=native_metrics(qc,wires,backend,table)
                    choices[method]=qc
                except Exception as exc:
                    failures[method]=f"{type(exc).__name__}: {exc}"
        selected={}
        for method,out in assembled.items():
            allowed=[k for k in ("original","cz_kak","fractional_kak") if k in choices
                     and (method=="fractional_kak" or k!="fractional_kak")]
            win=min(allowed,key=lambda k:(local_key(ranks[k]),k!="original",k))
            selected[method]=win
            counts[method][win]+=1
            out.compose(choices[win],qubits=list(wires),inplace=True)
        records.append({"block":index,"wires":list(wires),"selected":selected,
                        "metrics":ranks,"failures":failures})
    result={}
    for method,out in assembled.items():
        met=native_metrics(out,physical,backend,table)
        result[method]={"circuit":out,"metrics":met,"eligible":admissible(met,original_metrics),
                        "choices":dict(counts[method])}
    return original_metrics,result,records
