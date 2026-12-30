"""QSmartSelect standard: bounded Heron native routing search.

No mathematical workload definition or hardware job submission. The caller
(QuantumShield) supplies an exact workload and a native semantic validator.
The historical v1 APIs remain byte-identical.
"""
from collections import Counter, deque
import hashlib
import io
import itertools
import json
import math
import random

POLICY = "QSMARTSELECT-NATIVE-ROUTING-2.0.0"
SEEDS = (7, 13, 23, 41, 67, 97)
MAX_CANDIDATES = 22
MAX_VALIDATIONS = 2

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def resource_key(record):
    """The routing experiment's objective: entanglers, error proxy, depth."""
    s = record["score"]
    require(s.get("complete_error_coverage") is True, "Incomplete calibration coverage")
    for name in ("native_entanglers", "depth"):
        require(type(s[name]) is int and s[name] >= 0, "Invalid " + name)
    error = s["known_error_sum_proxy"]
    require(type(error) in (float, int) and math.isfinite(error) and error >= 0,
            "Invalid calibration error proxy")
    return (s["native_entanglers"], error, s["depth"])

def eligible_rank(rows):
    """Exclude invalid/incomplete records; deterministically rank actual resources."""
    result = []
    for row in rows:
        try:
            key = resource_key(row["record"])
        except (KeyError, TypeError, ValueError):
            continue
        result.append((key, row["name"], row))
    return [row for _, _, row in sorted(result, key=lambda item: item[:2])]

def improved_on(candidate, incumbent):
    """A strict improvement on all three compilation metrics, not fidelity."""
    return all(a < b for a, b in zip(resource_key(candidate), resource_key(incumbent)))

def interaction_weights(circuit):
    counts = Counter()
    for item in circuit.data:
        if item.operation.name == "barrier":
            continue
        qubits = sorted(circuit.find_bit(q).index for q in item.qubits)
        for a, b in itertools.combinations(qubits, 2):
            counts[a, b] += 1
    return counts

def layout_variants(layout, links, weights, exclude=(), n_best=2):
    """Previously tested deterministic weighted-distance layout heuristic."""
    region = sorted(layout)
    edges = {q: [] for q in region}
    for a, b in sorted(links):
        if a in edges and b in edges:
            edges[a].append(b)
            edges[b].append(a)
    dist = {}
    for a in region:
        d, queue = {a: 0}, deque([a])
        while queue:
            q = queue.popleft()
            for w in edges[q]:
                if w not in d:
                    d[w] = d[q] + 1
                    queue.append(w)
        if len(d) != len(region):
            return []
        dist[a] = d
    def cost(layout):
        return sum(w * dist[layout[a]][layout[b]] for (a, b), w in weights.items())
    rng, found = random.Random(1107634), {}
    for i in range(24):
        x = list(layout) if i == 0 else rng.sample(region, len(region))
        for _ in range(30):
            best, move = cost(x), None
            for j, k in itertools.combinations(range(len(x)), 2):
                x[j], x[k] = x[k], x[j]
                value = cost(x)
                x[j], x[k] = x[k], x[j]
                if value < best:
                    best, move = value, (j, k)
            if move is None:
                break
            j, k = move
            x[j], x[k] = x[k], x[j]
        found[tuple(x)] = cost(x)
    forbidden = {tuple(x) for x in exclude} | {tuple(layout)}
    return [(list(x), v) for x, v in sorted(found.items(), key=lambda y: (y[1], y[0]))
            if x not in forbidden][:n_best]

def _qpy_bytes(circuit):
    from qiskit import qpy
    buf = io.BytesIO()
    qpy.dump(circuit, buf)
    return buf.getvalue()

def _load(payload):
    from qiskit import qpy
    values = qpy.load(io.BytesIO(payload))
    require(len(values) == 1, "Expected one QPY circuit")
    return values[0]

def native_record(compiled, backend, logical_width, max_compact_qubits):
    from .workload_selection_v1 import score_compiled
    require(compiled.num_qubits == backend.num_qubits and compiled.num_clbits == 0
            and not compiled.parameters, "Unexpected compiled width or classical parameters")
    active = set()
    for item in compiled.data:
        name = item.operation.name
        require(not item.clbits and name not in {"if_else", "while_loop", "for_loop", "switch_case", "box"},
                "Classical/control-flow instruction")
        require(name not in {"reset", "measure", "delay", "initialize"}, "Non-unitary core")
        if name == "barrier":
            continue
        indices = tuple(compiled.find_bit(q).index for q in item.qubits)
        require(backend.target.instruction_supported(operation_name=name, qargs=indices),
                "Unsupported native instruction")
        active.update(indices)
    require(compiled.layout is not None, "Missing native layout")
    initial = list(map(int, compiled.layout.initial_index_layout(filter_ancillas=True)))
    final = list(map(int, compiled.layout.final_index_layout(filter_ancillas=True)))
    for layout in (initial, final):
        require(len(layout) == logical_width == len(set(layout))
                and all(0 <= q < backend.num_qubits for q in layout), "Invalid layout")
    compact = sorted(active | set(initial) | set(final))
    require(len(compact) <= max_compact_qubits, "Compact width exceeds validation budget")
    return {"score": score_compiled(compiled, backend),
            "initial_layout": initial, "final_layout": final,
            "active_physical_qubits": sorted(active), "compact_physical_qubits": compact,
            "gate_breakdown": {str(k): int(v) for k, v in compiled.count_ops().items()}}

def select_workload(workload_qpy, backend, validate_native, *, max_compact_qubits=13):
    """Return (report, candidate QPY bytes) without submitting or recompiling a winner.

    validate_native(workload_qpy, candidate_qpy, record, calibration) belongs
    to the mathematical workload owner. It must certify the entire intended
    subspace; partial-probe success is never eligible. Every returned candidate
    is bound by hash, but only fully validated ones are recommended.
    """
    from .workload_selection_v1 import calibration_snapshot
    from ..hardware.independent_optimizer import select_hardware_profile
    from ..optimization.compiler import compile_candidate
    source = _load(workload_qpy)
    require(source.num_clbits == 0 and not source.parameters and source.num_qubits >= 2,
            "Invalid unitary workload")
    require(all(not item.clbits and item.operation.name not in {"measure", "reset", "initialize", "delay", "if_else", "while_loop", "for_loop", "switch_case", "box"}
                for item in source.data), "Non-unitary workload")
    require(callable(validate_native), "QuantumShield native validator required")
    require(type(max_compact_qubits) is int and source.num_qubits <= max_compact_qubits,
            "Workload wider than validation budget")
    require({"cz", "rzz", "rx"} <= set(backend.target.operation_names), "Heron fractional target required")
    snapshot = calibration_snapshot(backend)
    calibration_sha = sha(canonical(snapshot))
    rows, payloads, attempted = [], {}, set()
    def trial(label, seed, layout):
        key = (seed, None if layout is None else tuple(layout))
        if key in attempted:
            return
        require(len(attempted) < MAX_CANDIDATES, "Search budget exceeded")
        attempted.add(key)
        name = label + "_seed" + str(seed)
        row = {"name": name, "seed": seed, "requested_layout": layout}
        try:
            # Fresh copy of the saved source each time prevents in-place compiler mutation.
            compiled = compile_candidate(_load(workload_qpy), backend, seed=seed, initial_layout=layout)
            payload = _qpy_bytes(compiled)
            record = native_record(_load(payload), backend, source.num_qubits, max_compact_qubits)
            if layout is not None:
                require(record["initial_layout"] == layout, "Requested initial layout not preserved")
            row.update(record=record, sha256=sha(payload))
            resource_key(record)
            payloads[name] = payload
        except Exception as exc:
            row["error"] = str(exc)
            row.pop("record", None)
        rows.append(row)
    for seed in SEEDS:
        trial("auto", seed, None)
    auto = eligible_rank(rows)
    incumbent = next((r for r in auto if r["name"] == "auto_seed7"), None)
    layouts = []
    if auto:
        layouts.append(("auto_region", (incumbent or auto[0])["record"]["initial_layout"]))
    profile_error = None
    try:
        profile = select_hardware_profile(backend, target_qubits=source.num_qubits, top_k=3)
        options = [c["physical_qubits"] for c in profile["candidate_configurations"]]
        chosen = next((list(x) for x in options if not any(set(x) == set(y) for _, y in layouts)),
                      list(options[0]))
        layouts.append(("calibration_region", chosen))
    except (RuntimeError, ValueError, KeyError, IndexError) as exc:
        profile_error = str(exc)
    for label, layout in layouts:
        for seed in SEEDS:
            trial(label, seed, layout)
    links = {tuple(sorted(r["qargs"])) for r in snapshot["operations"]
             if r["gate"] in {"cz", "rzz"} and r["qargs"] and len(r["qargs"]) == 2}
    weights = interaction_weights(source)
    variants = [x for _, x in layouts]
    for label, layout in layouts:
        for i, (new, _) in enumerate(layout_variants(layout, links, weights, variants), 1):
            trial(label + "_weighted" + str(i), 7, new)
            variants.append(new)
    require(sha(canonical(calibration_snapshot(backend))) == calibration_sha,
            "Calibration changed during routing search")
    checks, verified, seen = {}, [], set()
    ranked = eligible_rank(rows)
    for row in ranked:
        if row["sha256"] in seen:
            continue
        if len(seen) == MAX_VALIDATIONS:
            break
        seen.add(row["sha256"])
        try:
            # Validator sees reloaded exact bytes and recorded physical permutations.
            check = validate_native(workload_qpy, payloads[row["name"]], row["record"], snapshot)
            canonical(check)
            require(check.get("status") == "PASS_FULL_VALID_SUBSPACE", "Full native equivalence not certified")
            verified.append(row)
        except Exception as exc:
            check = {"status": "REJECTED", "reason": str(exc)}
        checks[row["name"]] = check
    require(sha(canonical(calibration_snapshot(backend))) == calibration_sha,
            "Calibration changed before recommendation")
    chosen = verified[0] if verified else None
    report = {"policy": POLICY, "producer": "QSmartSelect", "consumer": "QuantumShield",
              "workload_sha256": sha(workload_qpy), "backend": str(backend.name),
              "calibration": snapshot, "calibration_sha256": calibration_sha,
              "candidates": rows, "ranked_eligible": [r["name"] for r in ranked],
              "validation": checks, "recommended": chosen, "auto_seed7_control": incumbent,
              "all_compile_metrics_improved_over_auto_seed7": bool(chosen and incumbent and
                      improved_on(chosen["record"], incumbent["record"])),
              "profile_error": profile_error, "hardware_jobs_submitted": 0,
              "execution_authorized": False}
    return report, payloads
