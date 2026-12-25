"""QNOID extended source comparison v0.1.0."""

import math

from ecc_core_v010 import finite_number, validate_qargs
from ecc_target_v010 import compare_sources, compare_fields

VERSION = "0.1.0"

CORE_SHA256 = (
    "826ee1f99a32d56772cf4bca9fcf8204e"
    "6cb2573b2cd0969986e344dbf3dbb1a"
)

PROPERTIES_SHA256 = (
    "42164c9c56205ba8968802eda7b779978"
    "5a1ba35f5a7625598b11232000ae147"
)

TARGET_SHA256 = (
    "aa24ee18160ab498c17a99330e71338a0"
    "ddf897b2c558cc5bbabfd2aa25f9a46"
)

SPECIFICATION_SHA256 = (
    "95bb45a4b231b7101c789a36ec02429b4"
    "336b42d1ec205c75d1fdc39b530c806"
)

COMPARISON_TOLERANCES = {
    "coherence": {
        "relative": 1e-12,
        "absolute": 1e-18,
        "unit": "s"
    },
    "frequency": {
        "relative": 1e-12,
        "absolute": 1e-6,
        "unit": "Hz"
    }
}


def compare_qubit_field(first, second, category):

    tolerance = COMPARISON_TOLERANCES[category]

    def inspect_field(field):

        if field is None:
            return None, "missing"

        if not isinstance(field, dict):
            return None, "invalid"

        status = field.get("status")
        value = field.get("value")

        if field.get("unit") != tolerance["unit"]:
            return value, "invalid"

        if status == "invalid":
            return value, "invalid"

        if status == "missing":

            if value is not None:
                return value, "invalid"

            return None, "missing"

        if status != "available":
            return value, "invalid"

        try:

            finite_number(value)

            if value <= 0:
                raise ValueError("Non-positive value")

        except (ValueError, TypeError, OverflowError):

            return value, "invalid"

        return value, "available"

    first_value, first_status = inspect_field(first)
    second_value, second_status = inspect_field(second)

    if "invalid" in (first_status, second_status):

        status = "invalid"

    elif first_status == second_status == "missing":

        status = "both_missing"

    elif "missing" in (first_status, second_status):

        status = "one_missing"

    elif math.isclose(
        first_value,
        second_value,
        rel_tol=tolerance["relative"],
        abs_tol=tolerance["absolute"]
    ):

        status = "match"

    else:

        status = "different"

    return {
        "backend_properties_value":
            first_value if first_status != "invalid" else None,
        "target_value":
            second_value if second_status != "invalid" else None,
        "backend_properties_status": first_status,
        "target_status": second_status,
        "unit": tolerance["unit"],
        "status": status
    }


def qubit_index(records, width):

    result = {}

    for item in records:

        qubit = validate_qargs(
            [item["qubit"]],
            width
        )[0]

        if qubit in result:
            raise ValueError("Duplicate qubit record")

        result[qubit] = item["parameters"]

    return result


def instruction_keys(records, width):

    result = set()

    for item in records:

        operation = item["operation"]

        if not isinstance(operation, str) or not operation:
            raise ValueError("Invalid operation name")

        qargs = validate_qargs(item["qubits"], width)

        key = (operation, qargs)

        if key in result:
            raise ValueError("Duplicate instruction record")

        result.add(key)

    return result


def compare_complete(properties, target):

    if (
        properties["schema"]
        != "qnoid-ecc-backend-properties-v1"
    ):
        raise ValueError("Unexpected properties schema")

    if target["schema"] != "qnoid-ecc-target-v1":
        raise ValueError("Unexpected Target schema")

    width = properties["num_qubits"]

    if type(width) is not int or width <= 0:
        raise ValueError("Invalid backend width")

    target_width = target["num_qubits"]

    if type(target_width) is not int or target_width <= 0:
        raise ValueError("Invalid Target width")

    if width != target_width:

        return {
            "schema": "qnoid-ecc-complete-comparison-v1",
            "status": "not_comparable",
            "reason": "Backend width mismatch",
            "atomic_snapshot_assumed": False
        }

    first_qubits = qubit_index(
        properties["qubits"],
        width
    )

    second_qubits = qubit_index(
        target["qubits"],
        width
    )

    property_gate_keys = instruction_keys(
        properties["gates"],
        width
    )

    target_gate_keys = instruction_keys(
        target["instructions"],
        width
    )

    base = compare_sources(properties, target)

    gate_records = list(base["records"])

    existing_keys = {
        (item["operation"], tuple(item["qubits"]))
        for item in gate_records
    }

    # Preserve readout comparisons even if neither
    # instruction inventory contains a measurement.

    for qubit in range(width):

        key = ("measure", (qubit,))

        if key in existing_keys:
            continue

        first = first_qubits.get(qubit, {})

        gate_records.append({
            "operation": "measure",
            "qubits": [qubit],
            "backend_properties_gate_record_present":
                key in property_gate_keys,
            "target_instruction_present":
                key in target_gate_keys,
            "error": compare_fields(
                first.get("readout_error"),
                None,
                "probability"
            ),
            "duration": compare_fields(
                first.get("readout_length"),
                None,
                "time"
            )
        })

    gate_records.sort(
        key=lambda item: (
            item["operation"],
            tuple(item["qubits"])
        )
    )

    qubit_records = []

    for qubit in range(width):

        first = first_qubits.get(qubit, {})
        second = second_qubits.get(qubit, {})

        fields = {}

        for name, category in (
            ("T1", "coherence"),
            ("T2", "coherence"),
            ("frequency", "frequency")
        ):

            fields[name] = compare_qubit_field(
                first.get(name),
                second.get(name),
                category
            )

        qubit_records.append({
            "qubit": qubit,
            "backend_properties_record_present":
                qubit in first_qubits,
            "target_record_present":
                qubit in second_qubits,
            "parameters": fields
        })

    gate_counts = {}
    qubit_counts = {}

    for record in gate_records:

        for name in ("error", "duration"):

            status = record[name]["status"]

            gate_counts[status] = (
                gate_counts.get(status, 0) + 1
            )

    for record in qubit_records:

        for field in record["parameters"].values():

            status = field["status"]

            qubit_counts[status] = (
                qubit_counts.get(status, 0) + 1
            )

    return {
        "schema": "qnoid-ecc-complete-comparison-v1",
        "status": "compared",
        "num_qubits": width,
        "instruction_records": gate_records,
        "qubit_records": qubit_records,
        "instruction_status_counts": gate_counts,
        "qubit_status_counts": qubit_counts,
        "comparison_tolerances": COMPARISON_TOLERANCES,
        "tolerances_are_provisional": True,
        "atomic_snapshot_assumed": False,
        "disagreements_automatically_resolved": False,
        "global_operations_compared": False
    }
