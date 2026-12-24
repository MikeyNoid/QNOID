# QNOID SmartSelect v0.4.0 compatibility adapter

# Original submission evidence must remain unchanged.

# Analysis labels are adapted only after validation.

import copy

import hashlib

from smartselect_v040_core import require

from smartselect_v040_storage import canonical_json as canonical

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

GROUP_MAP = {
    "default": "default",
    "best": "best",
    "worst": "worst",
    "native": "native",
    "random_01": "random01",
    "random_02": "random02",
    "random_03": "random03",
    "random_04": "random04",
    "random_05": "random05",
}

SETTINGS = ("ZZZ", "XXX", "XYY", "YXY", "YYX")

def adapt_submission_records(records, expected_hash):

    require(
        type(expected_hash) is str
        and len(expected_hash) == 64
        and all(
            c in "0123456789abcdef"
            for c in expected_hash
        ),
        "Invalid trusted submission fingerprint",
    )

    require(
        type(records) is list
        and len(records) == 45,
        "Invalid submission inventory",
    )

    observed = set()
    adapted = []

    for index, record in enumerate(records):

        require(
            type(record) is dict,
            "Invalid submission record",
        )

        require(
            type(record.get("submission_index")) is int
            and record["submission_index"] == index,
            "Submission index mismatch",
        )

        group = record.get("group")
        setting = record.get("setting")

        require(
            type(group) is str
            and group in GROUP_MAP,
            "Unexpected planner group",
        )

        require(
            type(setting) is str
            and setting in SETTINGS,
            "Unexpected measurement setting",
        )

        pair = (group, setting)

        require(
            pair not in observed,
            "Duplicate group-setting combination",
        )

        observed.add(pair)

        # Create a separate analysis record.
        # Never modify the original submission evidence.

        item = copy.deepcopy(record)
        item["group"] = GROUP_MAP[group]
        adapted.append(item)

    require(
        observed == {
            (group, setting)
            for group in GROUP_MAP
            for setting in SETTINGS
        },
        "Incomplete group-setting inventory",
    )

    require(
        digest(canonical(records)) == expected_hash,
        "Trusted submission fingerprint mismatch",
    )

    return adapted
