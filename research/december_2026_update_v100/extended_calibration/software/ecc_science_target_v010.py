'''Independent Target scientific reconstruction v0.1.0.'''

from collections import Counter

from ecc_science_numeric_v010 import (
    decode_record,
    reconstruct_value,
    physical_assignment,
    utc_timestamp
)

from ecc_science_properties_v010 import (
    digest,
    compare_tree
)

VERSION = "0.1.0"

NUMERIC_SHA256 = (
    "bdc6610e57929117b9f14ce94c3d75ac"
    "435887534efbb5e801cfc86a8a2aad0a"
)

PROPERTIES_SHA256 = (
    "2fcb74167b6934be50c593a09ac669337"
    "2aae25b10cdf1874289cb7de9da8e53"
)

SPECIFICATION_SHA256 = (
    "95bb45a4b231b7101c789a36ec02429b4"
    "336b42d1ec205c75d1fdc39b530c806"
)


def rebuild_field(value, unit, category, location, warnings):

    result = reconstruct_value(value, unit, category)

    if result["status"] == "invalid":
        warnings.append((location, "invalid_target_value"))

    return {
        **result,
        "timestamp_utc": None,
        "timestamp_status": "not_exposed"
    }


def reconstruct_target(encoded, width, reference):

    if type(width) is not int or width <= 0:
        raise ValueError("Invalid Target width")

    reference = utc_timestamp(reference)

    if reference is None:
        raise ValueError("Reference timestamp required")

    raw = decode_record(encoded)

    required = {
        "num_qubits",
        "description",
        "dt",
        "granularity",
        "min_length",
        "pulse_alignment",
        "acquire_alignment",
        "concurrent_measurements",
        "operation_names",
        "qubit_properties",
        "instructions"
    }

    if not isinstance(raw, dict) or set(raw) != required:
        raise ValueError("Invalid raw Target inventory")

    if (
        type(raw["num_qubits"]) is not int
        or raw["num_qubits"] != width
    ):
        raise ValueError("Raw Target width mismatch")

    warnings = []
    qubits = []

    properties = raw["qubit_properties"]

    if properties is not None and not isinstance(properties, list):
        raise ValueError("Invalid qubit properties inventory")

    if properties is not None and len(properties) != width:

        warnings.append((
            "qubits",
            "target_qubit_width_mismatch"
        ))

    else:

        for index in range(width):

            item = None if properties is None else properties[index]

            if item is not None:

                if (
                    not isinstance(item, dict)
                    or set(item) != {"t1", "t2", "frequency"}
                ):
                    raise ValueError("Invalid raw qubit properties")

            location = "qubit/" + str(index)

            fields = {}

            for name, raw_name, unit, category in [
                ("T1", "t1", "s", "coherence"),
                ("T2", "t2", "s", "coherence"),
                ("frequency", "frequency", "Hz", "frequency")
            ]:

                fields[name] = rebuild_field(
                    None if item is None else item[raw_name],
                    unit,
                    category,
                    location + "/" + name,
                    warnings
                )

            qubits.append({
                "qubit": index,
                "properties_present": item is not None,
                "parameters": fields
            })

    operations = raw["operation_names"]

    if not isinstance(operations, list):
        raise ValueError("Invalid operation inventory")

    if any(
        not isinstance(item, str) or not item.strip()
        for item in operations
    ):
        raise ValueError("Invalid operation name")

    if operations != sorted(set(operations)):
        raise ValueError("Unordered or duplicate operation names")

    records = raw["instructions"]

    if not isinstance(records, list):
        raise ValueError("Invalid instruction inventory")

    instructions = []
    global_operations = []
    seen = set()
    order = []
    represented = set()

    for record in records:

        if (
            not isinstance(record, dict)
            or set(record) != {
                "operation", "qubits", "properties_present",
                "error", "duration"
            }
        ):
            raise ValueError("Invalid raw instruction record")

        operation = record["operation"]

        if not isinstance(operation, str) or operation not in operations:
            raise ValueError("Unlisted instruction operation")

        represented.add(operation)

        present = record["properties_present"]

        if type(present) is not bool:
            raise ValueError("Invalid properties presence flag")

        if not present and (
            record["error"] is not None
            or record["duration"] is not None
        ):
            raise ValueError("Values present without properties")

        qargs = record["qubits"]

        if qargs is None:

            assignment = None
            location = "global/" + operation
            order_key = (operation, False, ())

        else:

            try:
                assignment = physical_assignment(qargs, width)

            except (ValueError, TypeError):

                warnings.append((
                    "instruction/" + operation,
                    "invalid_target_qargs"
                ))

                continue

            location = (
                "instruction/" + operation + "/"
                + ",".join(map(str, assignment))
            )

            order_key = (operation, True, assignment)

        key = (operation, assignment)

        if key in seen:
            raise ValueError("Duplicate Target instruction")

        seen.add(key)
        order.append(order_key)

        normalized = {
            "operation": operation,
            "qubits": None if assignment is None else list(assignment),
            "properties_present": present,
            "error": rebuild_field(
                record["error"],
                "1",
                "probability",
                location + "/error",
                warnings
            ),
            "duration": rebuild_field(
                record["duration"],
                "s",
                "time",
                location + "/duration",
                warnings
            )
        }

        if assignment is None:
            global_operations.append(normalized)
        else:
            instructions.append(normalized)

    if order != sorted(order):
        raise ValueError("Unexpected raw instruction ordering")

    if represented != set(operations):
        raise ValueError("Operation inventory mismatch")

    dt = rebuild_field(
        raw["dt"], "s", "time",
        "target/dt", warnings
    )

    if dt["status"] == "available" and dt["value"] == 0:

        dt["status"] = "invalid"
        dt["value"] = None

        warnings.append((
            "target/dt",
            "invalid_target_dt"
        ))

    return {
        "schema": "qnoid-ecc-target-v1",
        "source": "IBMBackend.target",
        "num_qubits": width,
        "reference_utc": reference,
        "dt": dt,
        "raw_target_records": encoded,
        "raw_target_records_sha256": digest(encoded),
        "qubits": qubits,
        "instructions": instructions,
        "global_operations": global_operations,
        "warning_inventory": warnings
    }


def verify_target(document):

    expected = reconstruct_target(
        document["raw_target_records"],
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
            or set(warning) != {"location", "code", "detail"}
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
        raise ValueError("Target warning inventory mismatch")

    compare_tree(expected, actual)

    return {
        "verified": True,
        "qubits": len(expected["qubits"]),
        "instructions": len(expected["instructions"]),
        "global_operations": len(expected["global_operations"]),
        "warnings": len(observed),
        "warning_details_independently_verified": False,
        "complete_sdk_target_reconstructed": False
    }
