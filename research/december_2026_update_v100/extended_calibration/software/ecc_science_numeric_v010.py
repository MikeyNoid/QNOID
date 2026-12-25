'''Independent ECC scientific reconstruction primitives v0.1.0.'''

import math
from datetime import datetime, timezone

VERSION = "0.1.0"

SPECIFICATION_SHA256 = (
    "95bb45a4b231b7101c789a36ec02429b4"
    "336b42d1ec205c75d1fdc39b530c806"
)

UNITS = {
    "time": "s",
    "coherence": "s",
    "frequency": "Hz",
    "probability": "1",
    "operational": None
}

TIME_EXPONENTS = {
    "s": 0,
    "ms": -3,
    "us": -6,
    "ns": -9,
    "ps": -12
}

FREQUENCY_EXPONENTS = {
    "Hz": 0,
    "kHz": 3,
    "MHz": 6,
    "GHz": 9
}

TOLERANCES = {
    "probability": (1e-9, 1e-12),
    "time": (1e-12, 1e-18),
    "coherence": (1e-12, 1e-18),
    "frequency": (1e-12, 1e-6)
}


def decode_record(item):

    if isinstance(item, list):
        return [decode_record(value) for value in item]

    if not isinstance(item, dict):
        return item

    if "$ecc_type" not in item:
        return {
            key: decode_record(value)
            for key, value in item.items()
        }

    kind = item["$ecc_type"]

    if kind == "nonfinite":

        if set(item) != {"$ecc_type", "value"}:
            raise ValueError("Invalid nonfinite tag")

        values = {
            "NaN": float("nan"),
            "+Infinity": float("inf"),
            "-Infinity": float("-inf")
        }

        if item["value"] not in values:
            raise ValueError("Unknown nonfinite representation")

        return values[item["value"]]

    if kind == "datetime":

        if set(item) != {"$ecc_type", "value", "fold"}:
            raise ValueError("Invalid datetime tag")

        if type(item["fold"]) is not int:
            raise ValueError("Invalid datetime fold")

        if item["fold"] not in (0, 1):
            raise ValueError("Invalid datetime fold")

        return datetime.fromisoformat(
            item["value"]
        ).replace(fold=item["fold"])

    if kind == "tuple":

        if set(item) != {"$ecc_type", "items"}:
            raise ValueError("Invalid tuple tag")

        if not isinstance(item["items"], list):
            raise ValueError("Invalid tuple inventory")

        return tuple(
            decode_record(value)
            for value in item["items"]
        )

    raise ValueError("Unknown typed raw representation")


def is_numeric(value):

    if type(value) not in (int, float):
        return False

    try:
        return math.isfinite(value)
    except (OverflowError, TypeError):
        return False


def reconstruct_value(value, unit, category):

    if category not in UNITS:
        raise ValueError("Unknown scientific category")

    result = {
        "value": None,
        "unit": UNITS[category],
        "status": "missing"
    }

    if value is None:
        return result

    result["status"] = "invalid"

    if category == "operational":

        if unit not in (None, "", "1"):
            return result

        if type(value) is bool:
            converted = value

        elif is_numeric(value) and value in (0, 1):
            converted = bool(value)

        else:
            return result

    else:

        if not is_numeric(value):
            return result

        try:

            if category == "probability":

                if unit not in ("", "1"):
                    return result

                converted = float(value)

                if not 0 <= converted <= 1:
                    return result

            else:

                exponents = (
                    FREQUENCY_EXPONENTS
                    if category == "frequency"
                    else TIME_EXPONENTS
                )

                if unit not in exponents:
                    return result

                converted = value * (
                    10.0 ** exponents[unit]
                )

                if converted < 0:
                    return result

                if (
                    category in ("frequency", "coherence")
                    and converted <= 0
                ):
                    return result

            if not is_numeric(converted):
                return result

            if converted == 0:
                converted = 0.0

        except (TypeError, ValueError, OverflowError):
            return result

    result["value"] = converted
    result["status"] = "available"

    return result


def utc_timestamp(value):

    if value is None:
        return None

    if isinstance(value, str):
        value = datetime.fromisoformat(value)

    if not isinstance(value, datetime):
        raise ValueError("Invalid timestamp")

    if value.utcoffset() is None:
        raise ValueError("Timestamp lacks timezone")

    return value.astimezone(timezone.utc).isoformat()


def reconstruct_age(timestamp, reference):

    reference = utc_timestamp(reference)

    if reference is None:
        raise ValueError("Reference timestamp required")

    try:

        timestamp = utc_timestamp(timestamp)

        if timestamp is None:
            return {
                "timestamp_utc": None,
                "timestamp_status": "missing",
                "age_seconds": None
            }

        difference = (
            datetime.fromisoformat(reference)
            - datetime.fromisoformat(timestamp)
        )

        seconds = (
            difference.days * 86400
            + difference.seconds
            + difference.microseconds / 1000000
        )

        return {
            "timestamp_utc": timestamp,
            "timestamp_status":
                "future" if seconds < 0 else "available",
            "age_seconds": seconds
        }

    except (ValueError, TypeError, OverflowError):

        return {
            "timestamp_utc": None,
            "timestamp_status": "invalid",
            "age_seconds": None
        }


def physical_assignment(qargs, width):

    if type(width) is not int or width < 1:
        raise ValueError("Invalid width")

    if not isinstance(qargs, (tuple, list)) or not qargs:
        raise ValueError("Invalid assignment")

    seen = set()

    for index in qargs:

        if type(index) is not int:
            raise ValueError("Invalid physical index")

        if index < 0 or index >= width:
            raise ValueError("Physical index outside backend")

        if index in seen:
            raise ValueError("Repeated physical index")

        seen.add(index)

    return tuple(qargs)


def comparison_status(first, second, category):

    if category not in TOLERANCES:
        return "not_comparable"

    for value in (first, second):

        if value is None:
            continue

        if not is_numeric(value) or value < 0:
            return "invalid"

        if category == "probability" and value > 1:
            return "invalid"

        if category in ("coherence", "frequency") and value == 0:
            return "invalid"

    if first is None and second is None:
        return "both_missing"

    if first is None or second is None:
        return "one_missing"

    relative, absolute = TOLERANCES[category]

    difference = abs(first - second)

    threshold = max(
        absolute,
        relative * max(abs(first), abs(second))
    )

    return "match" if difference <= threshold else "different"
