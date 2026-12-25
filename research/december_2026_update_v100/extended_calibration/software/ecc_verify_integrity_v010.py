"""Independent QNOID ECC integrity verifier v0.1.0."""

import argparse
import hashlib
import json
import math
import re
from pathlib import Path
from datetime import datetime, timedelta

VERSION = "0.1.0"

DEPENDENCY_SHA256 = {'ECC_SPECIFICATION_v010.json': '95bb45a4b231b7101c789a36ec02429b4336b42d1ec205c75d1fdc39b530c806', 'AM13_ENGINEERING_AMENDMENT.json': 'd565ce121bda99cb521f5aa6712f761b22c4d2f12e585e6c82d194731dbf4f86', 'ecc_core_v010.py': '826ee1f99a32d56772cf4bca9fcf8204e6cb2573b2cd0969986e344dbf3dbb1a', 'ecc_properties_v010.py': '42164c9c56205ba8968802eda7b7799785a1ba35f5a7625598b11232000ae147', 'ecc_target_v010.py': 'aa24ee18160ab498c17a99330e71338a0ddf897b2c558cc5bbabfd2aa25f9a46', 'ecc_compare_v010.py': 'cb14cdec9c3febdc1b0312d3eeccd8654a8e7d9a8106917bd6871c04bcf698ac', 'ecc_collect_v010.py': '2a947954dca69f98398eb8e6a9cafb6b269cd974bd8031064b32da9e9bb564aa', 'ecc_ibm_v010.py': '10ed674e33159cbec43a4764e62c8cdf5f6e1385c9b05723575e1c9d72b64326'}

COLLECTION_DEPENDENCIES = {
    name: fingerprint
    for name, fingerprint in DEPENDENCY_SHA256.items()
    if name not in (
        "ecc_collect_v010.py",
        "ecc_ibm_v010.py"
    )
}

INVENTORY_SHA256 = (
    "644cff5742d45eff70d2ccb549dba4e4bf"
    "1d16c2f301d9ac3c41964b56852a74"
)

ASSESSMENT_SHA256 = (
    "7a18b9fc246bb3657396a53821780e676"
    "d5cb110eab087026469bebe9651ad66"
)


def require(condition, message):

    if not condition:
        raise ValueError(message)


def digest(data):

    return hashlib.sha256(data).hexdigest()


def canonical(value):

    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False
    ).encode("utf-8")


def unique_object(pairs):

    result = {}

    for key, value in pairs:

        require(
            key not in result,
            "Duplicate JSON key"
        )

        result[key] = value

    return result


def reject_constant(value):

    raise ValueError("Nonstandard JSON constant")


def decode(payload):

    result = json.loads(
        payload.decode("utf-8"),
        object_pairs_hook=unique_object,
        parse_constant=reject_constant
    )

    require(
        canonical(result) == payload,
        "Noncanonical evidence"
    )

    return result


def valid_hash(value):

    return (
        isinstance(value, str)
        and re.fullmatch(r"[0-9a-f]{64}", value)
        is not None
    )


def timestamp(value):

    require(
        isinstance(value, str),
        "Timestamp must be a string"
    )

    parsed = datetime.fromisoformat(value)

    require(
        parsed.utcoffset() == timedelta(0),
        "Timestamp must be UTC"
    )

    return parsed


def verify_window(window):

    require(
        isinstance(window, dict),
        "Invalid retrieval window"
    )

    start = timestamp(window["start_utc"])
    end = timestamp(window["end_utc"])

    elapsed = window["elapsed_seconds_monotonic"]

    require(
        type(elapsed) in (int, float)
        and math.isfinite(elapsed)
        and elapsed >= 0,
        "Invalid monotonic duration"
    )

    require(start <= end, "Reversed retrieval window")

    return start, end


def verify_privacy_structure(value):

    forbidden = {
        "token", "api_token", "api_key", "apikey",
        "authorization", "password", "credentials",
        "instance", "instance_crn", "crn"
    }

    if isinstance(value, dict):

        for key, item in value.items():

            require(
                key.lower() not in forbidden,
                "Restricted evidence field"
            )

            verify_privacy_structure(key)
            verify_privacy_structure(item)

    elif isinstance(value, list):

        for item in value:
            verify_privacy_structure(item)

    elif isinstance(value, str):

        require(
            "crn:v1:" not in value.lower(),
            "Cloud resource identifier detected"
        )

        require(
            re.search(r"(?i)\bbearer\s+\S+", value)
            is None,
            "Authorization value detected"
        )


def verify_document(evidence):

    require(
        isinstance(evidence, dict),
        "Evidence must be an object"
    )

    require(
        evidence["schema"] == "qnoid-ecc-collection-v1",
        "Unexpected collection schema"
    )

    require(
        evidence["collector_version"] == VERSION,
        "Unexpected collector version"
    )

    mode = evidence["collection_mode"]

    require(
        mode in ("offline_fixture", "live_calibration"),
        "Invalid collection mode"
    )

    backend = evidence["backend_name"]
    label = evidence["collection_label"]

    for value in (backend, label):

        require(
            isinstance(value, str)
            and re.fullmatch(
                r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}",
                value
            ) is not None,
            "Invalid evidence identifier"
        )

    if mode == "live_calibration":

        require(
            backend == "ibm_fez",
            "Unexpected live backend"
        )

        screening = evidence["credential_screening"]

        for name in (
            "exact_credential_value_check",
            "restricted_field_check",
            "resource_identifier_check"
        ):

            require(
                screening[name] == "pass",
                "Missing credential screening declaration"
            )

        require(
            screening["full_privacy_review"] == "pending",
            "Unexpected privacy review declaration"
        )

    width = evidence["num_qubits"]

    require(
        type(width) is int and width > 0,
        "Invalid backend width"
    )

    require(
        evidence["dependency_sha256"]
        == COLLECTION_DEPENDENCIES,
        "Collection dependency commitment mismatch"
    )

    require(
        evidence["protected_inventory_sha256"]
        == INVENTORY_SHA256,
        "Inventory commitment mismatch"
    )

    require(
        evidence["research_assessment_sha256"]
        == ASSESSMENT_SHA256,
        "Assessment commitment mismatch"
    )

    software = evidence["software"]

    require(
        software["qiskit"] == "2.6.3",
        "Unexpected Qiskit version"
    )

    require(
        software["qiskit_ibm_runtime"] == "0.53.0",
        "Unexpected Runtime version"
    )

    for name in ("numpy", "scipy"):

        require(
            isinstance(software[name], str)
            and bool(software[name]),
            "Missing software version"
        )

    for name in (
        "atomic_snapshot_assumed",
        "source_disagreements_resolved",
        "smartselect_selection_influenced",
        "collector_submits_quantum_jobs",
        "collector_submits_blockchain_transactions",
        "credentials_intentionally_recorded",
        "publication_authorized"
    ):

        require(
            evidence[name] is False,
            "Invalid provenance declaration: " + name
        )

    require(
        evidence["privacy_review_status"] == "pending",
        "Unexpected privacy status"
    )

    windows = evidence["retrieval_windows"]

    require(
        set(windows) == {"backend_properties", "target"},
        "Unexpected retrieval window inventory"
    )

    cs, ce = verify_window(
        evidence["collection_window"]
    )

    ps, pe = verify_window(
        windows["backend_properties"]
    )

    ts, te = verify_window(windows["target"])

    require(
        cs <= ps <= pe <= ts <= te <= ce,
        "Invalid collection chronology"
    )

    methods = evidence["retrieval_methods"]

    require(
        methods["backend_properties"] == {
            "method": "properties(refresh=True)",
            "refresh_requested": True,
            "server_freshness_independently_verified": False
        },
        "Invalid properties retrieval declaration"
    )

    require(
        methods["target"] == {
            "method": "backend.target",
            "refresh_requested": False,
            "cache_state": "unknown"
        },
        "Invalid Target retrieval declaration"
    )

    schemas = {
        "backend_properties":
            "qnoid-ecc-backend-properties-v1",
        "target":
            "qnoid-ecc-target-v1",
        "comparison":
            "qnoid-ecc-complete-comparison-v1"
    }

    sources = evidence["sources"]
    fingerprints = evidence["source_sha256"]

    require(
        set(sources) == set(schemas)
        and set(fingerprints) == set(schemas),
        "Unexpected source inventory"
    )

    for name, schema in schemas.items():

        record = sources[name]

        require(
            record["schema"] == schema,
            "Source schema mismatch"
        )

        require(
            type(record["num_qubits"]) is int
            and record["num_qubits"] == width,
            "Source width mismatch"
        )

        require(
            valid_hash(fingerprints[name])
            and digest(canonical(record))
            == fingerprints[name],
            "Source fingerprint mismatch"
        )

    properties = sources["backend_properties"]

    require(
        properties["backend_name"] == backend,
        "Source backend identity mismatch"
    )

    require(
        properties["backend_version"]
        == evidence["backend_version"],
        "Backend version mismatch"
    )

    comparison = sources["comparison"]

    require(
        comparison["status"] == "compared",
        "Source comparison incomplete"
    )

    for name in (
        "atomic_snapshot_assumed",
        "disagreements_automatically_resolved",
        "global_operations_compared"
    ):

        require(
            comparison[name] is False,
            "Invalid comparison declaration"
        )

    require(
        comparison["tolerances_are_provisional"] is True,
        "Comparison tolerance qualification missing"
    )

    verify_privacy_structure(evidence)

    return {
        "collection_mode": mode,
        "backend_name": backend,
        "num_qubits": width,
        "source_fingerprints_verified": 3,
        "integrity_verified": True,
        "provenance_structure_verified": True,
        "scientific_reconstruction_verified": False,
        "hardware_origin_independently_authenticated": False,
        "full_privacy_review_completed": False
    }


def verify_file(path, expected_sha256=None):

    path = Path(path)

    payload = path.read_bytes()

    fingerprint = digest(payload)

    if expected_sha256 is not None:

        require(
            valid_hash(expected_sha256)
            and fingerprint == expected_sha256,
            "Trusted evidence fingerprint mismatch"
        )

    evidence = decode(payload)

    expected_name = (
        "ECC_" + evidence["collection_label"]
        + "_" + evidence["backend_name"]
        + "_" + fingerprint[:16] + ".json"
    )

    require(
        path.name == expected_name,
        "Evidence filename mismatch"
    )

    sidecar = path.with_name(path.name + ".sha256")

    require(
        sidecar.read_bytes()
        == (fingerprint + "  " + path.name + "\n").encode("ascii"),
        "Evidence sidecar mismatch"
    )

    result = verify_document(evidence)

    result.update({
        "filename": path.name,
        "bytes": len(payload),
        "sha256": fingerprint,
        "external_fingerprint_supplied":
            expected_sha256 is not None
    })

    return result


def main():

    parser = argparse.ArgumentParser(
        description="Independent QNOID ECC integrity verification"
    )

    parser.add_argument("evidence")
    parser.add_argument("--expected-sha256")

    args = parser.parse_args()

    try:

        result = verify_file(
            args.evidence,
            args.expected_sha256
        )

    except (ValueError, TypeError, KeyError, OSError, OverflowError):

        print("ECC INTEGRITY VERIFICATION: FAIL")
        return 1

    print(json.dumps(result, indent=2, sort_keys=True))
    print("ECC INTEGRITY VERIFICATION: PASS")

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
