"""QNOID Extended Calibration Collector core v0.1.0."""

import hashlib
import json
import math
from datetime import datetime, timezone

VERSION = "0.1.0"

SPECIFICATION_SHA256 = (
    "95bb45a4b231b7101c789a36ec02429b4"
    "336b42d1ec205c75d1fdc39b530c806"
)

TIME_UNITS = {
    "s": 1.0,
    "ms": 1e-3,
    "us": 1e-6,
    "ns": 1e-9,
    "ps": 1e-12
}

FREQUENCY_UNITS = {
    "Hz": 1.0,
    "kHz": 1e3,
    "MHz": 1e6,
    "GHz": 1e9
}

CATEGORIES = {
    "time",
    "coherence",
    "frequency",
    "probability",
    "operational"
}


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def canonical_json(value):
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False
    ).encode("utf-8")


def finite_number(value):

    if type(value) not in (int, float):
        raise ValueError("Non-numeric calibration value")

    try:
        valid = math.isfinite(value)
    except OverflowError as exc:
        raise ValueError("Numeric overflow") from exc

    if not valid:
        raise ValueError("Non-finite calibration value")

    return value


def operational_status(value):

    if value is None:
        return None

    if type(value) is bool:
        return value

    finite_number(value)

    if value == 1:
        return True

    if value == 0:
        return False

    raise ValueError("Invalid operational status")


def normalise(value, unit, category):

    if category not in CATEGORIES:
        raise ValueError("Unknown parameter category")

    output_unit = {
        "time": "s",
        "coherence": "s",
        "frequency": "Hz",
        "probability": "1",
        "operational": None
    }[category]

    if value is None:
        return {
            "value": None,
            "unit": output_unit,
            "status": "missing"
        }

    if category == "operational":

        if unit not in ("", "1", None):
            raise ValueError("Invalid operational unit")

        return {
            "value": operational_status(value),
            "unit": None,
            "status": "available"
        }

    finite_number(value)

    if category in ("time", "coherence"):

        if unit not in TIME_UNITS:
            raise ValueError("Unsupported time unit")

        result = value * TIME_UNITS[unit]

        if result < 0:
            raise ValueError("Negative duration")

        if category == "coherence" and result <= 0:
            raise ValueError("Non-positive coherence time")

    elif category == "frequency":

        if unit not in FREQUENCY_UNITS:
            raise ValueError("Unsupported frequency unit")

        result = value * FREQUENCY_UNITS[unit]

        if result <= 0:
            raise ValueError("Non-positive frequency")

    else:

        if unit not in ("", "1"):
            raise ValueError("Unsupported probability unit")

        result = float(value)

        if not 0 <= result <= 1:
            raise ValueError("Probability outside range")

    finite_number(result)

    return {
        "value": 0.0 if result == 0 else result,
        "unit": output_unit,
        "status": "available"
    }


def normalise_timestamp(value):

    if value is None:
        return None

    if isinstance(value, str):
        value = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

    if not isinstance(value, datetime):
        raise ValueError("Unsupported timestamp type")

    if value.utcoffset() is None:
        raise ValueError("Timezone information missing")

    return value.astimezone(
        timezone.utc
    ).isoformat()


def calibration_age(timestamp, reference):

    reference = normalise_timestamp(reference)

    if reference is None:
        raise ValueError("Missing reference timestamp")

    timestamp = normalise_timestamp(timestamp)

    if timestamp is None:
        return {
            "age_seconds": None,
            "status": "missing"
        }

    age = (
        datetime.fromisoformat(reference)
        - datetime.fromisoformat(timestamp)
    ).total_seconds()

    return {
        "age_seconds": age,
        "status": "future" if age < 0 else "available"
    }


def validate_qargs(qargs, width):

    if type(width) is not int or width <= 0:
        raise ValueError("Invalid backend width")

    if not isinstance(qargs, (list, tuple)) or not qargs:
        raise ValueError("Invalid qubit assignment")

    for qubit in qargs:

        if type(qubit) is not int:
            raise ValueError("Invalid qubit index type")

        if not 0 <= qubit < width:
            raise ValueError("Qubit index outside range")

    if len(set(qargs)) != len(qargs):
        raise ValueError("Repeated physical qubit")

    return tuple(qargs)


def unique_parameters(records):

    result = {}

    for record in records:

        name = record.get("name")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Invalid parameter name")

        if name in result:
            raise ValueError("Duplicate parameter: " + name)

        result[name] = record

    return result


def unique_gates(records, width):

    result = {}

    for record in records:

        operation = record.get("gate")

        if (
            not isinstance(operation, str)
            or not operation.strip()
        ):
            raise ValueError("Invalid operation name")

        qargs = validate_qargs(record["qubits"], width)
        key = (operation, qargs)

        if key in result:
            raise ValueError("Duplicate directional gate")

        result[key] = unique_parameters(
            record["parameters"]
        )

    return result


def compare_values(first, second, category):

    if category == "probability":
        rel_tol = 1e-9
        abs_tol = 1e-12

    elif category == "time":
        rel_tol = 1e-12
        abs_tol = 1e-18

    else:
        return "not_comparable"

    for value in (first, second):

        if value is None:
            continue

        try:
            finite_number(value)
        except ValueError:
            return "invalid"

        if value < 0:
            return "invalid"

        if category == "probability" and value > 1:
            return "invalid"

    if first is None and second is None:
        return "both_missing"

    if first is None or second is None:
        return "one_missing"

    if math.isclose(
        first,
        second,
        rel_tol=rel_tol,
        abs_tol=abs_tol
    ):
        return "match"

    return "different"


def encode_raw(value):
    """Loss-aware typed representation of SDK records."""

    if value is None or type(value) in (bool, int, str):
        return value

    if type(value) is float:

        if math.isnan(value):
            return {"$ecc_type": "nonfinite", "value": "NaN"}

        if math.isinf(value):
            return {
                "$ecc_type": "nonfinite",
                "value": "+Infinity" if value > 0 else "-Infinity"
            }

        return value

    if isinstance(value, datetime):
        return {
            "$ecc_type": "datetime",
            "value": value.isoformat(),
            "fold": value.fold
        }

    if isinstance(value, list):
        return [encode_raw(item) for item in value]

    if isinstance(value, tuple):
        return {
            "$ecc_type": "tuple",
            "items": [encode_raw(item) for item in value]
        }

    if isinstance(value, dict):

        if any(type(key) is not str for key in value):
            raise ValueError("Unsupported raw mapping key")

        if "$ecc_type" in value:
            raise ValueError("Reserved raw encoding key")

        return {
            key: encode_raw(item)
            for key, item in value.items()
        }

    raise ValueError(
        "Unsupported raw SDK type: "
        + type(value).__name__
    )
