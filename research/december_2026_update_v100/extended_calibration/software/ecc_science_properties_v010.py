'''Independent BackendProperties reconstruction v0.1.0.'''

import math
import json
import hashlib
from collections import Counter, defaultdict

from ecc_science_numeric_v010 import (
    decode_record,
    reconstruct_value,
    reconstruct_age,
    physical_assignment,
    utc_timestamp
)

VERSION = "0.1.0"

NUMERIC_SHA256 = (
    "bdc6610e57929117b9f14ce94c3d75ac"
    "435887534efbb5e801cfc86a8a2aad0a"
)

SPECIFICATION_SHA256 = (
    "95bb45a4b231b7101c789a36ec02429b4"
    "336b42d1ec205c75d1fdc39b530c806"
)

QUBIT_FIELDS = {
    "T1": "coherence",
    "T2": "coherence",
    "frequency": "frequency",
    "readout_error": "probability",
    "readout_length": "time",
    "prob_meas0_prep1": "probability",
    "prob_meas1_prep0": "probability",
    "operational": "operational"
}

GATE_FIELDS = {
    "gate_error": "probability",
    "gate_length": "time",
    "operational": "operational"
}


def digest(value):
    payload = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False
    ).encode("utf-8")

    return hashlib.sha256(payload).hexdigest()


def warning_entry(warnings, location, code):
    warnings.append((location, code))


def invalid_field(category):
    result = reconstruct_value(None, None, category)
    result["status"] = "invalid"

    return {
        **result,
        "timestamp_utc": None,
        "timestamp_status": "unknown",
        "age_seconds": None
    }


def rebuild_parameters(records, categories, reference,
                       location, warnings):

    if not isinstance(records, list):
        warning_entry(
            warnings, location,
            "invalid_parameter_inventory"
        )

        return {
            key: invalid_field(category)
            for key, category in categories.items()
        }

    groups = defaultdict(list)

    for record in records:

        if not isinstance(record, dict):
            warning_entry(
                warnings, location,
                "invalid_parameter_record"
            )
            continue

        key = record.get("name")

        if not isinstance(key, str) or not key.strip():
            warning_entry(
                warnings, location,
                "invalid_parameter_name"
            )
            continue

        groups[key].append(record)

    for key, entries in groups.items():
        if len(entries) > 1:
            warning_entry(
                warnings, location + "/" + key,
                "duplicate_parameter"
            )

    result = {}

    for key, category in categories.items():

        entries = groups.get(key, [])
        field_location = location + "/" + key

        if len(entries) > 1:
            result[key] = invalid_field(category)
            continue

        record = entries[0] if entries else {}

        field = reconstruct_value(
            record.get("value"),
            record.get("unit"),
            category
        )

        timestamp = reconstruct_age(
            record.get("date"),
            reference
        )

        if field["status"] == "invalid":
            warning_entry(
                warnings, field_location,
                "invalid_parameter_value"
            )

        if timestamp["timestamp_status"] == "future":
            warning_entry(
                warnings, field_location,
                "future_timestamp"
            )

        elif timestamp["timestamp_status"] == "invalid":
            warning_entry(
                warnings, field_location,
                "invalid_timestamp"
            )

        result[key] = {**field, **timestamp}

    return result


def reconstruct_properties(encoded, width, reference):

    if type(width) is not int or width <= 0:
        raise ValueError("Invalid backend width")

    reference = utc_timestamp(reference)

    if reference is None:
        raise ValueError("Reference timestamp required")

    raw = decode_record(encoded)

    if not isinstance(raw, dict):
        raise ValueError("Invalid raw properties")

    warnings = []

    calibration = reconstruct_age(
        raw.get("last_update_date"),
        reference
    )

    if calibration["timestamp_status"] == "future":
        warning_entry(
            warnings, "backend",
            "future_calibration_timestamp"
        )

    elif calibration["timestamp_status"] == "invalid":
        warning_entry(
            warnings, "backend",
            "invalid_calibration_timestamp"
        )

    qubits = []
    qubit_records = raw.get("qubits")

    if not isinstance(qubit_records, list):
        raise ValueError("Invalid qubit inventory")

    if len(qubit_records) != width:
        warning_entry(
            warnings, "qubits",
            "qubit_inventory_width_mismatch"
        )

    else:
        for index, records in enumerate(qubit_records):

            qubits.append({
                "qubit": index,
                "parameters": rebuild_parameters(
                    records, QUBIT_FIELDS, reference,
                    "qubit/" + str(index), warnings
                )
            })

    gate_records = raw.get("gates")

    if not isinstance(gate_records, list):
        raise ValueError("Invalid gate inventory")

    groups = defaultdict(list)

    for index, record in enumerate(gate_records):

        try:
            if not isinstance(record, dict):
                raise ValueError("Invalid gate record")

            operation = record.get("gate")

            if (
                not isinstance(operation, str)
                or not operation.strip()
            ):
                raise ValueError("Invalid operation")

            assignment = physical_assignment(
                record.get("qubits"), width
            )

        except (ValueError, TypeError):
            warning_entry(
                warnings,
                "gate_record/" + str(index),
                "invalid_gate_record"
            )
            continue

        groups[(operation, assignment)].append(record)

    gates = []

    for operation, assignment in sorted(groups):

        records = groups[(operation, assignment)]

        location = (
            "gate/" + operation + "/"
            + ",".join(map(str, assignment))
        )

        if len(records) > 1:

            warning_entry(
                warnings, location,
                "duplicate_directional_gate"
            )

            parameters = {
                key: invalid_field(category)
                for key, category in GATE_FIELDS.items()
            }

        else:
            parameters = rebuild_parameters(
                records[0].get("parameters"),
                GATE_FIELDS, reference,
                location, warnings
            )

        gates.append({
            "operation": operation,
            "qubits": list(assignment),
            "parameters": parameters
        })

    return {
        "schema": "qnoid-ecc-backend-properties-v1",
        "source": "BackendProperties.to_dict",
        "backend_name": raw.get("backend_name"),
        "backend_version": raw.get("backend_version"),
        "num_qubits": width,
        "reference_utc": reference,
        "calibration_utc": calibration["timestamp_utc"],
        "calibration_timestamp_status":
            calibration["timestamp_status"],
        "calibration_age_seconds":
            calibration["age_seconds"],
        "raw_sdk_records": encoded,
        "raw_sdk_records_sha256": digest(encoded),
        "qubits": qubits,
        "gates": gates,
        "warning_inventory": warnings
    }


def compare_tree(expected, actual, path="source"):

    if isinstance(expected, dict):

        if (
            not isinstance(actual, dict)
            or set(expected) != set(actual)
        ):
            raise ValueError("Mapping mismatch: " + path)

        for key in expected:
            compare_tree(
                expected[key], actual[key],
                path + "/" + key
            )

    elif isinstance(expected, list):

        if (
            not isinstance(actual, list)
            or len(expected) != len(actual)
        ):
            raise ValueError("Inventory mismatch: " + path)

        for index, (left, right) in enumerate(
            zip(expected, actual)
        ):
            compare_tree(
                left, right,
                path + "/" + str(index)
            )

    elif type(expected) is float:

        if (
            type(actual) not in (float, int)
            or not math.isfinite(actual)
            or not math.isclose(
                expected, actual,
                rel_tol=1e-14,
                abs_tol=0.0
            )
        ):
            raise ValueError("Numeric mismatch: " + path)

    elif (
        type(expected) is not type(actual)
        or expected != actual
    ):
        raise ValueError("Value mismatch: " + path)


def verify_properties(document):

    expected = reconstruct_properties(
        document["raw_sdk_records"],
        document["num_qubits"],
        document["reference_utc"]
    )

    expected_warnings = Counter(
        expected.pop("warning_inventory")
    )

    actual = dict(document)
    warnings = actual.pop("warnings")

    if not isinstance(warnings, list):
        raise ValueError("Invalid warning inventory")

    observed = []

    for warning in warnings:

        if (
            not isinstance(warning, dict)
            or set(warning) != {
                "location", "code", "detail"
            }
            or any(
                not isinstance(value, str)
                for value in warning.values()
            )
            or not warning["detail"].strip()
        ):
            raise ValueError("Invalid warning record")

        observed.append((
            warning["location"],
            warning["code"]
        ))

    if Counter(observed) != expected_warnings:
        raise ValueError("Warning inventory mismatch")

    compare_tree(expected, actual)

    return {
        "verified": True,
        "qubits": len(expected["qubits"]),
        "gates": len(expected["gates"]),
        "warnings": len(observed),
        "warning_details_independently_verified": False
    }
