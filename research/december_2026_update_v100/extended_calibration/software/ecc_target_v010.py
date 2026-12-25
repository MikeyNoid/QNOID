"""QNOID Qiskit Target extraction v0.1.0."""

from ecc_core_v010 import (
    normalise,
    normalise_timestamp,
    validate_qargs,
    compare_values,
    encode_raw,
    canonical_json,
    sha256_bytes
)

VERSION = "0.1.0"

CORE_SHA256 = (
    "826ee1f99a32d56772cf4bca9fcf8204e"
    "6cb2573b2cd0969986e344dbf3dbb1a"
)

PROPERTIES_SHA256 = (
    "42164c9c56205ba8968802eda7b779978"
    "5a1ba35f5a7625598b11232000ae147"
)

SPECIFICATION_SHA256 = (
    "95bb45a4b231b7101c789a36ec02429b4"
    "336b42d1ec205c75d1fdc39b530c806"
)


def warning(warnings, location, code, detail):

    warnings.append({
        "location": location,
        "code": code,
        "detail": detail
    })


def field(value, unit, category, location, warnings):

    try:

        result = normalise(value, unit, category)

    except (ValueError, TypeError, OverflowError) as exc:

        result = normalise(None, unit, category)
        result["status"] = "invalid"

        warning(
            warnings,
            location,
            "invalid_target_value",
            str(exc)
        )

    return {
        **result,
        "timestamp_utc": None,
        "timestamp_status": "not_exposed"
    }


def extract_target(target, reference):

    if target is None:
        raise ValueError("Target unavailable")

    width = target.num_qubits

    if type(width) is not int or width <= 0:
        raise ValueError("Invalid Target width")

    reference = normalise_timestamp(reference)

    if reference is None:
        raise ValueError("Collection reference required")

    warnings = []

    raw = {
        "num_qubits": width,
        "description": target.description,
        "dt": target.dt,
        "granularity": target.granularity,
        "min_length": target.min_length,
        "pulse_alignment": target.pulse_alignment,
        "acquire_alignment": target.acquire_alignment,
        "concurrent_measurements":
            target.concurrent_measurements,
        "operation_names": sorted(target.operation_names),
        "qubit_properties": None,
        "instructions": []
    }

    qubit_properties = target.qubit_properties

    qubits = []

    if qubit_properties is not None:

        raw["qubit_properties"] = [
            None if item is None else {
                "t1": item.t1,
                "t2": item.t2,
                "frequency": item.frequency
            }
            for item in qubit_properties
        ]

        if len(qubit_properties) != width:

            warning(
                warnings,
                "qubits",
                "target_qubit_width_mismatch",
                "Positional qubit mapping not trusted"
            )

    trusted_qubits = (
        qubit_properties is None
        or len(qubit_properties) == width
    )

    if trusted_qubits:

        for index in range(width):

            item = (
                None if qubit_properties is None
                else qubit_properties[index]
            )

            location = "qubit/" + str(index)

            qubits.append({
                "qubit": index,
                "properties_present": item is not None,
                "parameters": {
                    "T1": field(
                        None if item is None else item.t1,
                        "s",
                        "coherence",
                        location + "/T1",
                        warnings
                    ),
                    "T2": field(
                        None if item is None else item.t2,
                        "s",
                        "coherence",
                        location + "/T2",
                        warnings
                    ),
                    "frequency": field(
                        None if item is None else item.frequency,
                        "Hz",
                        "frequency",
                        location + "/frequency",
                        warnings
                    )
                }
            })

    instructions = []
    global_operations = []

    for operation in sorted(target.operation_names):

        mapping = target[operation]

        ordered = sorted(
            mapping.items(),
            key=lambda item: (
                item[0] is not None,
                () if item[0] is None else tuple(item[0])
            )
        )

        for qargs, properties in ordered:

            error = (
                None if properties is None
                else properties.error
            )

            duration = (
                None if properties is None
                else properties.duration
            )

            raw_record = {
                "operation": operation,
                "qubits":
                    None if qargs is None else list(qargs),
                "properties_present": properties is not None,
                "error": error,
                "duration": duration
            }

            raw["instructions"].append(raw_record)

            if qargs is None:

                global_operations.append({
                    "operation": operation,
                    "qubits": None,
                    "properties_present":
                        properties is not None,
                    "error": field(
                        error,
                        "1",
                        "probability",
                        "global/" + operation + "/error",
                        warnings
                    ),
                    "duration": field(
                        duration,
                        "s",
                        "time",
                        "global/" + operation + "/duration",
                        warnings
                    )
                })

                continue

            try:

                qargs = validate_qargs(qargs, width)

            except (ValueError, TypeError) as exc:

                warning(
                    warnings,
                    "instruction/" + operation,
                    "invalid_target_qargs",
                    str(exc)
                )

                continue

            location = (
                "instruction/" + operation + "/"
                + ",".join(map(str, qargs))
            )

            instructions.append({
                "operation": operation,
                "qubits": list(qargs),
                "properties_present": properties is not None,
                "error": field(
                    error,
                    "1",
                    "probability",
                    location + "/error",
                    warnings
                ),
                "duration": field(
                    duration,
                    "s",
                    "time",
                    location + "/duration",
                    warnings
                )
            })

    dt = field(
        target.dt,
        "s",
        "time",
        "target/dt",
        warnings
    )

    if dt["status"] == "available" and dt["value"] == 0:

        dt["status"] = "invalid"
        dt["value"] = None

        warning(
            warnings,
            "target/dt",
            "invalid_target_dt",
            "dt must be positive"
        )

    raw = encode_raw(raw)

    return {
        "schema": "qnoid-ecc-target-v1",
        "source": "IBMBackend.target",
        "num_qubits": width,
        "reference_utc": reference,
        "dt": dt,
        "raw_target_records": raw,
        "raw_target_records_sha256":
            sha256_bytes(canonical_json(raw)),
        "qubits": qubits,
        "instructions": instructions,
        "global_operations": global_operations,
        "warnings": warnings
    }


def compare_fields(first, second, category):

    first_status = (
        "missing" if first is None else first["status"]
    )

    second_status = (
        "missing" if second is None else second["status"]
    )

    first_value = (
        None if first is None else first["value"]
    )

    second_value = (
        None if second is None else second["value"]
    )

    if "invalid" in (first_status, second_status):

        status = "invalid"

    else:

        status = compare_values(
            first_value,
            second_value,
            category
        )

    return {
        "backend_properties_value": first_value,
        "target_value": second_value,
        "backend_properties_status": first_status,
        "target_status": second_status,
        "status": status
    }


def compare_sources(properties, target):

    if properties["num_qubits"] != target["num_qubits"]:

        return {
            "schema": "qnoid-ecc-source-comparison-v1",
            "status": "not_comparable",
            "reason": "Backend width mismatch",
            "records": [],
            "status_counts": {},
            "atomic_snapshot_assumed": False
        }

    property_gates = {
        (item["operation"], tuple(item["qubits"])):
            item["parameters"]
        for item in properties["gates"]
    }

    target_gates = {
        (item["operation"], tuple(item["qubits"])): item
        for item in target["instructions"]
    }

    property_qubits = {
        item["qubit"]: item["parameters"]
        for item in properties["qubits"]
    }

    records = []

    keys = set(property_gates) | set(target_gates)

    for operation, qargs in sorted(keys):

        first = property_gates.get(
            (operation, qargs), {}
        )

        second = target_gates.get(
            (operation, qargs), {}
        )

        if operation == "measure" and len(qargs) == 1:

            qubit = property_qubits.get(qargs[0], {})

            first_error = qubit.get("readout_error")
            first_duration = qubit.get("readout_length")

        else:

            first_error = first.get("gate_error")
            first_duration = first.get("gate_length")

        records.append({
            "operation": operation,
            "qubits": list(qargs),
            "backend_properties_gate_record_present":
                (operation, qargs) in property_gates,
            "target_instruction_present":
                (operation, qargs) in target_gates,
            "error": compare_fields(
                first_error,
                second.get("error"),
                "probability"
            ),
            "duration": compare_fields(
                first_duration,
                second.get("duration"),
                "time"
            )
        })

    counts = {}

    for record in records:

        for name in ("error", "duration"):

            status = record[name]["status"]

            counts[status] = counts.get(status, 0) + 1

    return {
        "schema": "qnoid-ecc-source-comparison-v1",
        "status": "compared",
        "records": records,
        "status_counts": counts,
        "atomic_snapshot_assumed": False,
        "disagreements_automatically_resolved": False,
        "global_operations_compared": False
    }
