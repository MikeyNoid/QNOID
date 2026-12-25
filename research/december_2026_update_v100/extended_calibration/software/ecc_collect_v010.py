"""QNOID calibration collection orchestration v0.1.0."""

import json
import re
import time
from pathlib import Path
from datetime import datetime, timezone
from importlib.metadata import version

from ecc_core_v010 import (
    canonical_json,
    sha256_bytes,
    normalise_timestamp
)

from ecc_properties_v010 import extract_backend_properties
from ecc_target_v010 import extract_target
from ecc_compare_v010 import compare_complete

VERSION = "0.1.0"

DEPENDENCY_SHA256 = {
    "ECC_SPECIFICATION_v010.json":
        "95bb45a4b231b7101c789a36ec02429b4336b42d1ec205c75d1fdc39b530c806",
    "AM13_ENGINEERING_AMENDMENT.json":
        "d565ce121bda99cb521f5aa6712f761b22c4d2f12e585e6c82d194731dbf4f86",
    "ecc_core_v010.py":
        "826ee1f99a32d56772cf4bca9fcf8204e6cb2573b2cd0969986e344dbf3dbb1a",
    "ecc_properties_v010.py":
        "42164c9c56205ba8968802eda7b7799785a1ba35f5a7625598b11232000ae147",
    "ecc_target_v010.py":
        "aa24ee18160ab498c17a99330e71338a0ddf897b2c558cc5bbabfd2aa25f9a46",
    "ecc_compare_v010.py":
        "cb14cdec9c3febdc1b0312d3eeccd8654a8e7d9a8106917bd6871c04bcf698ac"
}

PROTECTED_INVENTORY_SHA256 = (
    "644cff5742d45eff70d2ccb549dba4e4bf"
    "1d16c2f301d9ac3c41964b56852a74"
)

ASSESSMENT_SHA256 = (
    "7a18b9fc246bb3657396a53821780e676"
    "d5cb110eab087026469bebe9651ad66"
)


def utc_now():

    return datetime.now(timezone.utc).isoformat()


def validate_label(label):

    if (
        not isinstance(label, str)
        or re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}",
            label
        ) is None
    ):
        raise ValueError("Invalid collection label")

    return label


def retrieval_window(start, end, elapsed):

    start = normalise_timestamp(start)
    end = normalise_timestamp(end)

    if start is None or end is None:
        raise ValueError("Missing retrieval timestamp")

    if (
        datetime.fromisoformat(end)
        < datetime.fromisoformat(start)
    ):
        raise ValueError("Retrieval clock moved backwards")

    if elapsed < 0:
        raise ValueError("Invalid retrieval duration")

    return {
        "start_utc": start,
        "end_utc": end,
        "elapsed_seconds_monotonic": elapsed
    }


def collect_calibration(
    backend,
    expected_backend,
    label,
    collection_mode
):

    validate_label(label)
    validate_label(expected_backend)

    if collection_mode not in (
        "offline_fixture",
        "live_calibration"
    ):
        raise ValueError("Invalid collection mode")

    if backend.name != expected_backend:
        raise ValueError("Backend identity mismatch")

    width = backend.num_qubits

    if type(width) is not int or width <= 0:
        raise ValueError("Invalid backend width")

    collection_start = utc_now()
    collection_clock = time.monotonic()

    properties_start = utc_now()
    properties_clock = time.monotonic()

    properties = backend.properties(refresh=True)

    properties_end = utc_now()

    properties_window = retrieval_window(
        properties_start,
        properties_end,
        time.monotonic() - properties_clock
    )

    if properties is None:
        raise ValueError("BackendProperties unavailable")

    first = extract_backend_properties(
        properties,
        width,
        properties_end
    )

    if first["backend_name"] != expected_backend:
        raise ValueError("Properties backend mismatch")

    target_start = utc_now()
    target_clock = time.monotonic()

    target = backend.target

    target_end = utc_now()

    target_window = retrieval_window(
        target_start,
        target_end,
        time.monotonic() - target_clock
    )

    if target is None:
        raise ValueError("Target unavailable")

    if target.num_qubits != width:
        raise ValueError("Target width mismatch")

    second = extract_target(
        target,
        target_end
    )

    if (
        backend.name != expected_backend
        or backend.num_qubits != width
    ):
        raise ValueError("Backend identity changed")

    comparison = compare_complete(first, second)

    if comparison["status"] != "compared":
        raise ValueError("Calibration sources not comparable")

    collection_end = utc_now()

    collection_window = retrieval_window(
        collection_start,
        collection_end,
        time.monotonic() - collection_clock
    )

    sources = {
        "backend_properties": first,
        "target": second,
        "comparison": comparison
    }

    fingerprints = {
        name: sha256_bytes(canonical_json(value))
        for name, value in sources.items()
    }

    return {
        "schema": "qnoid-ecc-collection-v1",
        "collector_version": VERSION,
        "collection_label": label,
        "collection_mode": collection_mode,
        "backend_name": expected_backend,
        "num_qubits": width,
        "backend_version": first["backend_version"],
        "collection_window": collection_window,
        "retrieval_windows": {
            "backend_properties": properties_window,
            "target": target_window
        },
        "retrieval_methods": {
            "backend_properties": {
                "method": "properties(refresh=True)",
                "refresh_requested": True,
                "server_freshness_independently_verified": False
            },
            "target": {
                "method": "backend.target",
                "refresh_requested": False,
                "cache_state": "unknown"
            }
        },
        "software": {
            "qiskit": version("qiskit"),
            "qiskit_ibm_runtime":
                version("qiskit-ibm-runtime"),
            "numpy": version("numpy"),
            "scipy": version("scipy")
        },
        "dependency_sha256": DEPENDENCY_SHA256.copy(),
        "protected_inventory_sha256":
            PROTECTED_INVENTORY_SHA256,
        "research_assessment_sha256":
            ASSESSMENT_SHA256,
        "sources": sources,
        "source_sha256": fingerprints,
        "atomic_snapshot_assumed": False,
        "source_disagreements_resolved": False,
        "smartselect_selection_influenced": False,
        "collector_submits_quantum_jobs": False,
        "collector_submits_blockchain_transactions": False,
        "credentials_intentionally_recorded": False,
        "privacy_review_status": "pending",
        "publication_authorized": False
    }


def preserve_evidence(evidence, output_directory):

    if evidence.get("schema") != "qnoid-ecc-collection-v1":
        raise ValueError("Unexpected evidence schema")

    label = validate_label(
        evidence["collection_label"]
    )

    backend = validate_label(
        evidence["backend_name"]
    )

    output_directory = Path(output_directory).resolve()

    if not output_directory.is_dir():
        raise ValueError("Output directory unavailable")

    payload = canonical_json(evidence)

    if canonical_json(json.loads(payload)) != payload:
        raise ValueError("Canonical round-trip failed")

    fingerprint = sha256_bytes(payload)

    filename = (
        "ECC_" + label + "_" + backend
        + "_" + fingerprint[:16] + ".json"
    )

    path = output_directory / filename
    sidecar = output_directory / (filename + ".sha256")

    if path.exists() or sidecar.exists():
        raise FileExistsError("Evidence output already exists")

    sidecar_raw = (
        fingerprint + "  " + filename + "\n"
    ).encode("ascii")

    with path.open("xb") as handle:
        handle.write(payload)

    with sidecar.open("xb") as handle:
        handle.write(sidecar_raw)

    if path.read_bytes() != payload:
        raise RuntimeError("Evidence read-back mismatch")

    if sidecar.read_bytes() != sidecar_raw:
        raise RuntimeError("Evidence sidecar mismatch")

    return {
        "filename": filename,
        "bytes": len(payload),
        "sha256": fingerprint,
        "sidecar": sidecar.name
    }
