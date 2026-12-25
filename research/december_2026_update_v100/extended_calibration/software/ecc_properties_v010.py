"""QNOID BackendProperties extraction v0.1.0."""

from ecc_core_v010 import (
    normalise,
    normalise_timestamp,
    calibration_age,
    validate_qargs,
    encode_raw,
    canonical_json,
    sha256_bytes
)

VERSION = "0.1.0"

CORE_SHA256 = (
    "826ee1f99a32d56772cf4bca9fcf8204e"
    "6cb2573b2cd0969986e344dbf3dbb1a"
)

SPECIFICATION_SHA256 = (
    "95bb45a4b231b7101c789a36ec02429b4"
    "336b42d1ec205c75d1fdc39b530c806"
)

QUBIT_PARAMETERS = {
    "T1": "coherence",
    "T2": "coherence",
    "frequency": "frequency",
    "readout_error": "probability",
    "readout_length": "time",
    "prob_meas0_prep1": "probability",
    "prob_meas1_prep0": "probability",
    "operational": "operational"
}

GATE_PARAMETERS = {
    "gate_error": "probability",
    "gate_length": "time",
    "operational": "operational"
}


def warning(warnings, location, code, detail):

    warnings.append({
        "location": location,
        "code": code,
        "detail": detail
    })


def invalid_parameter(category):

    result = normalise(None, "", category)
    result["status"] = "invalid"

    return {
        **result,
        "timestamp_utc": None,
        "timestamp_status": "unknown",
        "age_seconds": None
    }


def extract_parameters(
    records,
    expected,
    reference,
    location,
    warnings
):

    if not isinstance(records, list):

        warning(
            warnings,
            location,
            "invalid_parameter_inventory",
            "Expected a list"
        )

        return {
            name: invalid_parameter(category)
            for name, category in expected.items()
        }

    grouped = {}

    for record in records:

        if not isinstance(record, dict):

            warning(
                warnings,
                location,
                "invalid_parameter_record",
                "Expected a mapping"
            )

            continue

        name = record.get("name")

        if not isinstance(name, str) or not name.strip():

            warning(
                warnings,
                location,
                "invalid_parameter_name",
                "Missing or invalid name"
            )

            continue

        grouped.setdefault(name, []).append(record)

    result = {}

    for name, entries in grouped.items():

        if len(entries) > 1:

            warning(
                warnings,
                location + "/" + name,
                "duplicate_parameter",
                str(len(entries)) + " records"
            )

    for name, category in expected.items():

        entries = grouped.get(name, [])
        field_location = location + "/" + name

        if not entries:

            result[name] = {
                **normalise(None, "", category),
                "timestamp_utc": None,
                "timestamp_status": "missing",
                "age_seconds": None
            }

            continue

        if len(entries) != 1:

            result[name] = invalid_parameter(category)
            continue

        record = entries[0]

        try:

            value = normalise(
                record.get("value"),
                record.get("unit"),
                category
            )

        except (ValueError, TypeError, OverflowError) as exc:

            value = normalise(None, "", category)
            value["status"] = "invalid"

            warning(
                warnings,
                field_location,
                "invalid_parameter_value",
                str(exc)
            )

        try:

            timestamp = normalise_timestamp(
                record.get("date")
            )

            age = calibration_age(timestamp, reference)

            if age["status"] == "future":

                warning(
                    warnings,
                    field_location,
                    "future_timestamp",
                    "Parameter timestamp after reference"
                )

        except (ValueError, TypeError, OverflowError) as exc:

            timestamp = None

            age = {
                "age_seconds": None,
                "status": "invalid"
            }

            warning(
                warnings,
                field_location,
                "invalid_timestamp",
                str(exc)
            )

        result[name] = {
            **value,
            "timestamp_utc": timestamp,
            "timestamp_status": age["status"],
            "age_seconds": age["age_seconds"]
        }

    return result


def extract_serialized_properties(
    serialized,
    width,
    reference
):

    if type(width) is not int or width <= 0:
        raise ValueError("Invalid backend width")

    reference = normalise_timestamp(reference)

    if reference is None:
        raise ValueError("Collection reference required")

    if not isinstance(serialized, dict):
        raise ValueError("Invalid SDK serialization")

    raw = encode_raw(serialized)
    raw_hash = sha256_bytes(canonical_json(raw))

    warnings = []

    try:

        calibration_utc = normalise_timestamp(
            serialized.get("last_update_date")
        )

        calibration_time = calibration_age(
            calibration_utc,
            reference
        )

        if calibration_time["status"] == "future":

            warning(
                warnings,
                "backend",
                "future_calibration_timestamp",
                "Calibration timestamp after reference"
            )

    except (ValueError, TypeError, OverflowError) as exc:

        calibration_utc = None

        calibration_time = {
            "age_seconds": None,
            "status": "invalid"
        }

        warning(
            warnings,
            "backend",
            "invalid_calibration_timestamp",
            str(exc)
        )

    qubit_records = serialized.get("qubits")

    if not isinstance(qubit_records, list):
        raise ValueError("Invalid qubit inventory")

    if len(qubit_records) != width:

        warning(
            warnings,
            "qubits",
            "qubit_inventory_width_mismatch",
            "Positional qubit mapping not trusted"
        )

        qubits = []

    else:

        qubits = []

        for index, records in enumerate(qubit_records):

            qubits.append({
                "qubit": index,
                "parameters": extract_parameters(
                    records,
                    QUBIT_PARAMETERS,
                    reference,
                    "qubit/" + str(index),
                    warnings
                )
            })

    gate_records = serialized.get("gates")

    if not isinstance(gate_records, list):
        raise ValueError("Invalid gate inventory")

    grouped = {}

    for index, record in enumerate(gate_records):

        location = "gate_record/" + str(index)

        try:

            if not isinstance(record, dict):
                raise ValueError("Invalid gate record")

            operation = record.get("gate")

            if (
                not isinstance(operation, str)
                or not operation.strip()
            ):
                raise ValueError("Invalid operation name")

            qargs = validate_qargs(
                record.get("qubits"),
                width
            )

        except (ValueError, TypeError) as exc:

            warning(
                warnings,
                location,
                "invalid_gate_record",
                str(exc)
            )

            continue

        grouped.setdefault(
            (operation, qargs), []
        ).append(record)

    gates = []

    for (operation, qargs), records in sorted(
        grouped.items()
    ):

        location = (
            "gate/" + operation + "/"
            + ",".join(map(str, qargs))
        )

        if len(records) != 1:

            warning(
                warnings,
                location,
                "duplicate_directional_gate",
                str(len(records)) + " records"
            )

            parameters = {
                name: invalid_parameter(category)
                for name, category in GATE_PARAMETERS.items()
            }

        else:

            parameters = extract_parameters(
                records[0].get("parameters"),
                GATE_PARAMETERS,
                reference,
                location,
                warnings
            )

        gates.append({
            "operation": operation,
            "qubits": list(qargs),
            "parameters": parameters
        })

    return {
        "schema": "qnoid-ecc-backend-properties-v1",
        "source": "BackendProperties.to_dict",
        "backend_name": serialized.get("backend_name"),
        "backend_version": serialized.get("backend_version"),
        "num_qubits": width,
        "reference_utc": reference,
        "calibration_utc": calibration_utc,
        "calibration_timestamp_status":
            calibration_time["status"],
        "calibration_age_seconds":
            calibration_time["age_seconds"],
        "raw_sdk_records": raw,
        "raw_sdk_records_sha256": raw_hash,
        "qubits": qubits,
        "gates": gates,
        "warnings": warnings
    }


def extract_backend_properties(
    properties,
    width,
    reference
):

    if properties is None:
        raise ValueError("BackendProperties unavailable")

    return extract_serialized_properties(
        properties.to_dict(),
        width,
        reference
    )
