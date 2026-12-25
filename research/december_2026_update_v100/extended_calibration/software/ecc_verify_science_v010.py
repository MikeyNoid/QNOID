'''Unified independent QNOID ECC scientific verifier v0.1.0.'''

import argparse
import hashlib
import json
import sys
import types
from pathlib import Path

VERSION = "0.1.0"

DEPENDENCY_SHA256 = {'ECC_SPECIFICATION_v010.json': '95bb45a4b231b7101c789a36ec02429b4336b42d1ec205c75d1fdc39b530c806', 'AM13_ENGINEERING_AMENDMENT.json': 'd565ce121bda99cb521f5aa6712f761b22c4d2f12e585e6c82d194731dbf4f86', 'ecc_core_v010.py': '826ee1f99a32d56772cf4bca9fcf8204e6cb2573b2cd0969986e344dbf3dbb1a', 'ecc_properties_v010.py': '42164c9c56205ba8968802eda7b7799785a1ba35f5a7625598b11232000ae147', 'ecc_target_v010.py': 'aa24ee18160ab498c17a99330e71338a0ddf897b2c558cc5bbabfd2aa25f9a46', 'ecc_compare_v010.py': 'cb14cdec9c3febdc1b0312d3eeccd8654a8e7d9a8106917bd6871c04bcf698ac', 'ecc_collect_v010.py': '2a947954dca69f98398eb8e6a9cafb6b269cd974bd8031064b32da9e9bb564aa', 'ecc_ibm_v010.py': '10ed674e33159cbec43a4764e62c8cdf5f6e1385c9b05723575e1c9d72b64326', 'ecc_verify_integrity_v010.py': '469f844a9605cd373b703b3cdaffe839e072d4cee348d12cbf4531ea9aaa2bfc', 'ecc_science_numeric_v010.py': 'bdc6610e57929117b9f14ce94c3d75ac435887534efbb5e801cfc86a8a2aad0a', 'ecc_science_properties_v010.py': '2fcb74167b6934be50c593a09ac6693372aae25b10cdf1874289cb7de9da8e53', 'ecc_science_target_v010.py': 'fb7032b149e184113b785699ed23ec7e390a269a483dc75b24288087da1b2c5f', 'ecc_science_compare_v010.py': 'd378c8168a97fe44d7f9224555fbf5f4ee1dcc91af9453dfdce370efeaaddf67'}

LOAD_ORDER = (
    "ecc_verify_integrity_v010",
    "ecc_science_numeric_v010",
    "ecc_science_properties_v010",
    "ecc_science_target_v010",
    "ecc_science_compare_v010"
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def authenticate_dependencies(directory):

    directory = Path(directory).resolve()
    authenticated = {}

    for filename, expected in DEPENDENCY_SHA256.items():

        payload = (directory / filename).read_bytes()

        require(
            digest(payload) == expected,
            "Dependency fingerprint mismatch: " + filename
        )

        require(
            (directory / (filename + ".sha256")).read_bytes()
            == (expected + "  " + filename + "\n").encode("ascii"),
            "Dependency sidecar mismatch: " + filename
        )

        authenticated[filename] = payload

    return authenticated


def load_verified(directory):

    authenticated = authenticate_dependencies(directory)

    require(
        all(name not in sys.modules for name in LOAD_ORDER),
        "Unexpected preloaded verification dependency"
    )

    modules = {}

    try:

        for name in LOAD_ORDER:

            filename = name + ".py"
            module = types.ModuleType(name)

            module.__file__ = str(
                Path(directory).resolve() / filename
            )

            sys.modules[name] = module
            modules[name] = module

            exec(
                compile(
                    authenticated[filename],
                    filename,
                    "exec"
                ),
                module.__dict__
            )

    except BaseException:

        for name in modules:
            sys.modules.pop(name, None)

        raise

    return modules


def verify_reference_binding(evidence, integrity):

    sources = evidence["sources"]
    windows = evidence["retrieval_windows"]

    for name in ("backend_properties", "target"):

        reference = sources[name]["reference_utc"]
        retrieval_end = windows[name]["end_utc"]

        require(
            integrity.timestamp(reference)
            == integrity.timestamp(retrieval_end),
            "Source reference timestamp mismatch: " + name
        )

    return True


def verify_document(evidence, modules):

    integrity = modules["ecc_verify_integrity_v010"]

    properties = modules["ecc_science_properties_v010"]
    target = modules["ecc_science_target_v010"]
    comparison = modules["ecc_science_compare_v010"]

    report = integrity.verify_document(evidence)

    require(
        report["integrity_verified"] is True
        and report["provenance_structure_verified"] is True,
        "Integrity verification incomplete"
    )

    verify_reference_binding(evidence, integrity)

    sources = evidence["sources"]

    properties_report = properties.verify_properties(
        sources["backend_properties"]
    )

    require(
        properties_report["verified"] is True,
        "Properties reconstruction incomplete"
    )

    target_report = target.verify_target(
        sources["target"]
    )

    require(
        target_report["verified"] is True,
        "Target reconstruction incomplete"
    )

    comparison_report = comparison.verify_comparison(
        sources["backend_properties"],
        sources["target"],
        sources["comparison"]
    )

    require(
        comparison_report["verified"] is True
        and comparison_report["comparison_status"] == "compared",
        "Comparison reconstruction incomplete"
    )

    report.update({
        "verifier_version": VERSION,
        "source_reference_timestamps_verified": True,
        "scientific_reconstruction_verified": True,
        "backend_properties_reconstruction": properties_report,
        "target_reconstruction": target_report,
        "comparison_reconstruction": comparison_report,
        "warning_details_independently_verified": False,
        "complete_sdk_target_reconstructed": False,
        "hardware_origin_independently_authenticated": False,
        "full_privacy_review_completed": False,
        "publication_authorized": False,
        "atomic_snapshot_established": False,
        "collector_execution_independently_authenticated": False
    })

    return report


def verify_file(path, expected_sha256=None):

    directory = Path(__file__).resolve().parent
    modules = load_verified(directory)

    try:

        integrity = modules["ecc_verify_integrity_v010"]

        path = Path(path)
        payload = path.read_bytes()

        fingerprint = digest(payload)

        # Bind both verification layers to the same evidence bytes.
        file_report = integrity.verify_file(
            path,
            fingerprint
        )

        if expected_sha256 is not None:

            require(
                integrity.valid_hash(expected_sha256)
                and fingerprint == expected_sha256,
                "Trusted evidence fingerprint mismatch"
            )

        evidence = integrity.decode(payload)

        report = verify_document(evidence, modules)

        require(
            path.read_bytes() == payload,
            "Evidence changed during verification"
        )

        require(
            path.with_name(path.name + ".sha256").read_bytes()
            == (fingerprint + "  " + path.name + "\n").encode("ascii"),
            "Evidence sidecar changed during verification"
        )

        authenticate_dependencies(directory)

        report.update({
            "filename": file_report["filename"],
            "bytes": len(payload),
            "sha256": fingerprint,
            "external_fingerprint_supplied":
                expected_sha256 is not None,
            "authenticated_dependencies":
                len(DEPENDENCY_SHA256),
            "independent_verification_modules":
                len(LOAD_ORDER)
        })

        return report

    finally:

        for name, module in modules.items():

            if sys.modules.get(name) is module:
                sys.modules.pop(name)


def main():

    parser = argparse.ArgumentParser(
        description="Unified independent QNOID ECC verification"
    )

    parser.add_argument("evidence")
    parser.add_argument("--expected-sha256")

    args = parser.parse_args()

    try:

        result = verify_file(
            args.evidence,
            args.expected_sha256
        )

    except (
        ValueError, TypeError, KeyError,
        OSError, OverflowError, ImportError,
        RuntimeError
    ):

        print("ECC UNIFIED SCIENTIFIC VERIFICATION: FAIL")
        return 1

    print(json.dumps(result, indent=2, sort_keys=True))
    print("ECC UNIFIED SCIENTIFIC VERIFICATION: PASS")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
