'''Independent cross-source scientific comparison v0.1.0.'''

from collections import Counter

from ecc_science_numeric_v010 import (
    comparison_status,
    physical_assignment,
    is_numeric
)

from ecc_science_properties_v010 import compare_tree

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

TOLERANCES = {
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


def instruction_field(left, right, category):

    lv = None if left is None else left["value"]
    rv = None if right is None else right["value"]

    ls = "missing" if left is None else left["status"]
    rs = "missing" if right is None else right["status"]

    status = (
        "invalid" if "invalid" in (ls, rs)
        else comparison_status(lv, rv, category)
    )

    return {
        "backend_properties_value": lv,
        "target_value": rv,
        "backend_properties_status": ls,
        "target_status": rs,
        "status": status
    }


def qubit_field(left, right, category):

    unit = TOLERANCES[category]["unit"]

    def inspect(item):

        if item is None:
            return None, "missing"

        if not isinstance(item, dict):
            return None, "invalid"

        value = item.get("value")
        status = item.get("status")

        if item.get("unit") != unit:
            return None, "invalid"

        if status == "missing" and value is None:
            return None, "missing"

        if (
            status == "available"
            and is_numeric(value)
            and value > 0
        ):
            return value, "available"

        return None, "invalid"

    lv, ls = inspect(left)
    rv, rs = inspect(right)

    result = (
        "invalid" if "invalid" in (ls, rs)
        else comparison_status(lv, rv, category)
    )

    return {
        "backend_properties_value": lv,
        "target_value": rv,
        "backend_properties_status": ls,
        "target_status": rs,
        "unit": unit,
        "status": result
    }


def index_qubits(records, width):

    indexed = {}

    for row in records:

        key = physical_assignment(
            [row["qubit"]], width
        )[0]

        if key in indexed:
            raise ValueError("Duplicate qubit record")

        indexed[key] = row["parameters"]

    return indexed


def index_instructions(records, width, properties):

    indexed = {}

    for row in records:

        operation = row["operation"]

        if not isinstance(operation, str) or not operation:
            raise ValueError("Invalid operation name")

        assignment = physical_assignment(
            row["qubits"], width
        )

        key = (operation, assignment)

        if key in indexed:
            raise ValueError("Duplicate instruction record")

        indexed[key] = (
            row["parameters"] if properties else row
        )

    return indexed


def reconstruct_comparison(properties, target):

    if properties["schema"] != "qnoid-ecc-backend-properties-v1":
        raise ValueError("Unexpected properties schema")

    if target["schema"] != "qnoid-ecc-target-v1":
        raise ValueError("Unexpected Target schema")

    width = properties["num_qubits"]
    other_width = target["num_qubits"]

    for value in (width, other_width):
        if type(value) is not int or value <= 0:
            raise ValueError("Invalid backend width")

    if width != other_width:
        return {
            "schema": "qnoid-ecc-complete-comparison-v1",
            "status": "not_comparable",
            "reason": "Backend width mismatch",
            "atomic_snapshot_assumed": False
        }

    pq = index_qubits(properties["qubits"], width)
    tq = index_qubits(target["qubits"], width)

    pg = index_instructions(
        properties["gates"], width, True
    )

    tg = index_instructions(
        target["instructions"], width, False
    )

    keys = set(pg).union(tg)

    keys.update(
        ("measure", (q,)) for q in range(width)
    )

    instructions = []

    for key in sorted(keys):

        operation, assignment = key

        left = pg.get(key, {})
        right = tg.get(key, {})

        if operation == "measure" and len(assignment) == 1:

            qubit = pq.get(assignment[0], {})

            error = qubit.get("readout_error")
            duration = qubit.get("readout_length")

        else:

            error = left.get("gate_error")
            duration = left.get("gate_length")

        instructions.append({
            "operation": operation,
            "qubits": list(assignment),
            "backend_properties_gate_record_present": key in pg,
            "target_instruction_present": key in tg,
            "error": instruction_field(
                error, right.get("error"), "probability"
            ),
            "duration": instruction_field(
                duration, right.get("duration"), "time"
            )
        })

    qubits = []

    for q in range(width):

        fields = {}

        for field, category in (
            ("T1", "coherence"),
            ("T2", "coherence"),
            ("frequency", "frequency")
        ):

            fields[field] = qubit_field(
                pq.get(q, {}).get(field),
                tq.get(q, {}).get(field),
                category
            )

        qubits.append({
            "qubit": q,
            "backend_properties_record_present": q in pq,
            "target_record_present": q in tq,
            "parameters": fields
        })

    instruction_counts = Counter(
        row[field]["status"]
        for row in instructions
        for field in ("error", "duration")
    )

    qubit_counts = Counter(
        field["status"]
        for row in qubits
        for field in row["parameters"].values()
    )

    return {
        "schema": "qnoid-ecc-complete-comparison-v1",
        "status": "compared",
        "num_qubits": width,
        "instruction_records": instructions,
        "qubit_records": qubits,
        "instruction_status_counts": dict(instruction_counts),
        "qubit_status_counts": dict(qubit_counts),
        "comparison_tolerances": {
            key: dict(value)
            for key, value in TOLERANCES.items()
        },
        "tolerances_are_provisional": True,
        "atomic_snapshot_assumed": False,
        "disagreements_automatically_resolved": False,
        "global_operations_compared": False
    }


def verify_comparison(properties, target, document):

    expected = reconstruct_comparison(properties, target)

    compare_tree(expected, document, "comparison")

    return {
        "verified": True,
        "comparison_status": expected["status"],
        "instruction_records": len(
            expected.get("instruction_records", [])
        ),
        "qubit_records": len(
            expected.get("qubit_records", [])
        ),
        "source_authenticity_established": False,
        "disagreements_resolved": False
    }
