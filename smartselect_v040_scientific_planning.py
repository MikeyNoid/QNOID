"""SmartSelect v0.4.0 scientific planning components.

Extracted from fingerprint-verified historical tests.
No IBM service connection or hardware submission.
"""

import copy
import hashlib
import json
import math
import random

import smartselect_v040_core as ss
from smartselect_v040_core import require
from smartselect_v040_plan import GROUPS, SETTINGS

from qiskit.transpiler.preset_passmanagers import (
    generate_preset_pass_manager,
)

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

def canonical(chain):
    chain = tuple(chain)

    require(
        len(chain) == 3 and len(set(chain)) == 3,
        "Invalid chain"
    )

    return min(chain, chain[::-1])

def select_groups(ranks, default, native, seed):
    keys = {
        tuple(row["chain"]): row
        for row in ranks
    }

    require(len(keys) == len(ranks),
            "Duplicate ranked chains")

    require(len(ranks) >= 9,
            "Insufficient ranked chains")

    default_key = canonical(default)
    native_key = canonical(native)

    require(default_key in keys,
            "Default chain not eligible")

    require(native_key in keys,
            "Native chain not eligible")

    groups = {
        "default": list(default),
        "best": list(ranks[0]["chain"]),
        "worst": list(ranks[-1]["chain"]),
        "native": list(native)
    }

    excluded = {
        canonical(chain)
        for chain in groups.values()
    }

    selected = ss.select_random_chains(
        ranks, excluded, 5, seed
    )

    for i, row in enumerate(selected, 1):
        groups[f"random_{i:02d}"] = list(row["chain"])

    overlaps = []

    names = list(groups)

    for i, first in enumerate(names):
        for second in names[i+1:]:
            if canonical(groups[first]) == canonical(groups[second]):
                overlaps.append([first, second])

    return groups, overlaps, excluded

def valid_physical_index(value, width):
    return (
        type(value) is int
        and 0 <= value < width
    )

def calibration_fingerprint(snapshot):
    encoded = json.dumps(
        snapshot,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False
    ).encode("utf-8")

    return digest(encoded)

def extract_calibrations(target):
    width = target.num_qubits

    require(
        type(width) is int and width >= 3,
        "Invalid target width"
    )

    require(
        "measure" in target.operation_names,
        "Measurement instruction unavailable"
    )

    require(
        "cz" in target.operation_names,
        "CZ instruction unavailable"
    )

    readout = {}
    directional = {}
    excluded = []

    for operation, arity in (
        ("measure", 1),
        ("cz", 2)
    ):
        for qargs, properties in target[operation].items():

            reason = None

            if not isinstance(qargs, tuple):
                reason = "invalid_qargs"

            elif len(qargs) != arity:
                reason = "invalid_arity"

            elif not all(
                valid_physical_index(q, width)
                for q in qargs
            ):
                reason = "invalid_physical_index"

            elif len(set(qargs)) != arity:
                reason = "duplicate_physical_index"

            elif properties is None:
                reason = "missing_properties"

            elif not hasattr(properties, "error"):
                reason = "missing_error_attribute"

            elif not ss.valid_error(properties.error):
                reason = "invalid_error"

            if reason is not None:
                excluded.append({
                    "operation": operation,
                    "qargs": repr(qargs),
                    "reason": reason
                })
                continue

            error = float(properties.error)

            if error == 0:
                error = 0.0

            if operation == "measure":
                readout[qargs[0]] = error
            else:
                directional[qargs] = error

    excluded.sort(
        key=lambda row: (
            row["operation"],
            row["qargs"],
            row["reason"]
        )
    )

    snapshot = {
        "schema": "qnoid_calibration_v010",
        "num_qubits": width,
        "readout": [
            {"qubit": q, "error": error}
            for q, error in sorted(readout.items())
        ],
        "directional_cz": [
            {"qubits": list(pair), "error": error}
            for pair, error in sorted(directional.items())
        ],
        "excluded": excluded
    }

    return {
        "readout": readout,
        "directional_cz": directional,
        "snapshot": snapshot,
        "sha256": calibration_fingerprint(snapshot)
    }

def compile_setting(backend, setting, level, selected=None):
    options = {
        "backend": backend,
        "optimization_level": level,
        "seed_transpiler": 7
    }

    if selected is not None:
        options["initial_layout"] = list(selected)

    manager = generate_preset_pass_manager(**options)

    return manager.run(ss.measured_ghz(setting))

def actual_calibration_evidence(circuit, calibration):
    readout = calibration["readout"]
    directional = calibration["directional_cz"]

    cz_records = []
    measurement_records = []

    for position, instruction in enumerate(circuit.data):
        operation = instruction.operation.name

        qargs = tuple(
            circuit.find_bit(q).index
            for q in instruction.qubits
        )

        if operation == "cz":
            require(
                qargs in directional,
                f"Missing directional CZ calibration: {qargs}"
            )

            error = directional[qargs]

            require(
                ss.valid_error(error),
                f"Invalid directional CZ calibration: {qargs}"
            )

            cz_records.append({
                "instruction_index": position,
                "physical_qubits": list(qargs),
                "error": float(error)
            })

        elif operation == "measure":
            require(
                len(qargs) == 1,
                "Unexpected measurement arity"
            )

            q = qargs[0]

            require(
                q in readout,
                f"Missing readout calibration: {q}"
            )

            error = readout[q]

            require(
                ss.valid_error(error),
                f"Invalid readout calibration: {q}"
            )

            measurement_records.append({
                "instruction_index": position,
                "physical_qubit": q,
                "error": float(error)
            })

    require(len(cz_records) >= 2,
            "Insufficient compiled CZ gates")

    require(len(measurement_records) == 3,
            "Unexpected measurement inventory")

    return {
        "directional_cz": cz_records,
        "readout": measurement_records,
        "cz_error_sum": math.fsum(
            row["error"] for row in cz_records
        ),
        "readout_error_sum": math.fsum(
            row["error"] for row in measurement_records
        )
    }

def canonical_json(record):
    return json.dumps(
        record,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False
    ).encode("utf-8")

def build_submission_order(entries, seed):
    require(
        type(seed) is int and 0 <= seed < 2**64,
        "Invalid submission seed"
    )

    require(
        isinstance(entries, list) and len(entries) == 45,
        "Expected exactly 45 circuit entries"
    )

    expected = {
        (group, setting)
        for group in GROUPS
        for setting in SETTINGS
    }

    indexed = {}

    for entry in entries:
        require(
            isinstance(entry, tuple) and len(entry) == 2,
            "Invalid circuit entry"
        )

        record, circuit = entry

        require(
            isinstance(record, dict),
            "Invalid circuit evidence record"
        )

        group = record.get("group")
        setting = record.get("setting")

        require(
            isinstance(group, str)
            and isinstance(setting, str),
            "Invalid circuit identity"
        )

        identity = (group, setting)

        require(
            identity in expected,
            "Unexpected circuit identity"
        )

        require(
            identity not in indexed,
            "Duplicate circuit identity"
        )

        require(
            "submission_index" not in record,
            "Submission index already present"
        )

        require(
            circuit is not None,
            "Missing circuit object"
        )

        indexed[identity] = (record, circuit)

    require(
        set(indexed) == expected,
        "Incomplete circuit identity inventory"
    )

    identities = sorted(indexed)
    random.Random(seed).shuffle(identities)

    ordered = []

    for index, identity in enumerate(identities):
        record, circuit = indexed[identity]
        evidence = copy.deepcopy(record)
        evidence["submission_index"] = index
        ordered.append((evidence, circuit))

    return ordered

def submission_fingerprint(ordered):
    return digest(
        canonical_json(
            [record for record, circuit in ordered]
        )
    )
