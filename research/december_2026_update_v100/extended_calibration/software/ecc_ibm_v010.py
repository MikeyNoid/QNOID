"""QNOID authenticated calibration entrypoint v0.1.0."""

import hashlib
import inspect
import json
import sys
import types
import re
from pathlib import Path
from importlib.metadata import version

VERSION = "0.1.0"

DEPENDENCY_SHA256 = {'ECC_SPECIFICATION_v010.json': '95bb45a4b231b7101c789a36ec02429b4336b42d1ec205c75d1fdc39b530c806', 'AM13_ENGINEERING_AMENDMENT.json': 'd565ce121bda99cb521f5aa6712f761b22c4d2f12e585e6c82d194731dbf4f86', 'ecc_core_v010.py': '826ee1f99a32d56772cf4bca9fcf8204e6cb2573b2cd0969986e344dbf3dbb1a', 'ecc_properties_v010.py': '42164c9c56205ba8968802eda7b7799785a1ba35f5a7625598b11232000ae147', 'ecc_target_v010.py': 'aa24ee18160ab498c17a99330e71338a0ddf897b2c558cc5bbabfd2aa25f9a46', 'ecc_compare_v010.py': 'cb14cdec9c3febdc1b0312d3eeccd8654a8e7d9a8106917bd6871c04bcf698ac', 'ecc_collect_v010.py': '2a947954dca69f98398eb8e6a9cafb6b269cd974bd8031064b32da9e9bb564aa'}

PROTECTED_INVENTORY_SHA256 = (
    "644cff5742d45eff70d2ccb549dba4e4bf"
    "1d16c2f301d9ac3c41964b56852a74"
)

ASSESSMENT_SHA256 = (
    "7a18b9fc246bb3657396a53821780e676"
    "d5cb110eab087026469bebe9651ad66"
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_environment():

    if version("qiskit") != "2.6.3":
        raise RuntimeError("Unexpected Qiskit version")

    if version("qiskit-ibm-runtime") != "0.53.0":
        raise RuntimeError("Unexpected IBM Runtime version")


def verify_protected_project():

    home = Path.home()
    root = home / "QNOID"

    inventory_path = (
        home / "QNOID_Amendment_Staging"
        / "Experiment_012_20261224T215046452860Z"
        / "documentation_update"
        / "UPDATED_LIVE_INVENTORY.json"
    )

    raw = inventory_path.read_bytes()

    if sha(raw) != PROTECTED_INVENTORY_SHA256:
        raise RuntimeError("Protected inventory mismatch")

    records = json.loads(raw)["files"]

    if len(records) != 403:
        raise RuntimeError("Protected inventory count mismatch")

    for name, record in records.items():

        data = (root / name).read_bytes()

        if (
            len(data) != record["bytes"]
            or sha(data) != record["sha256"]
        ):
            raise RuntimeError("Protected project mismatch")

    assessment = (
        home / "QNOID_Replications"
        / "Native_Selection_Audit"
        / "NSA_RESEARCH_ASSESSMENT_DRAFT.json"
    )

    if sha(assessment.read_bytes()) != ASSESSMENT_SHA256:
        raise RuntimeError("Research assessment mismatch")


def verify_dependencies(directory):

    directory = Path(directory).resolve()

    for name, expected in DEPENDENCY_SHA256.items():

        if sha((directory / name).read_bytes()) != expected:
            raise RuntimeError("Dependency mismatch: " + name)

        expected_sidecar = (
            expected + "  " + name + "\n"
        ).encode("ascii")

        if (
            (directory / (name + ".sha256")).read_bytes()
            != expected_sidecar
        ):
            raise RuntimeError("Sidecar mismatch: " + name)


def load_modules(directory):

    directory = Path(directory).resolve()

    verify_dependencies(directory)

    modules = {}

    for name in (
        "ecc_core_v010",
        "ecc_properties_v010",
        "ecc_target_v010",
        "ecc_compare_v010",
        "ecc_collect_v010"
    ):

        if name in sys.modules:
            raise RuntimeError("Unexpected preloaded ECC module")

        path = directory / (name + ".py")
        payload = path.read_bytes()

        if sha(payload) != DEPENDENCY_SHA256[path.name]:
            raise RuntimeError("Module fingerprint mismatch")

        module = types.ModuleType(name)
        module.__file__ = str(path)

        sys.modules[name] = module

        exec(
            compile(payload, str(path), "exec"),
            module.__dict__
        )

        modules[name] = module

    return modules


def validate_credentials(token, instance):

    if not isinstance(token, str) or not token.strip():
        raise ValueError("IBM token is required")

    if not isinstance(instance, str) or not instance.strip():
        raise ValueError("IBM instance is required")

    if any(character.isspace() for character in token):
        raise ValueError("Invalid token whitespace")

    if any(character.isspace() for character in instance):
        raise ValueError("Invalid instance whitespace")

    return token, instance


def service_arguments(token, instance):

    token, instance = validate_credentials(
        token, instance
    )

    return {
        "channel": "ibm_quantum_platform",
        "token": token,
        "instance": instance
    }


def verify_sdk_interface(service_class):

    signature = inspect.signature(service_class)

    signature.bind(
        **service_arguments(
            "SYNTHETIC_TOKEN_NOT_REAL",
            "SYNTHETIC_INSTANCE_NOT_REAL"
        )
    )

    inspect.signature(service_class.backend).bind(
        None,
        "ibm_fez"
    )


def screen_evidence(evidence, token, instance):

    token, instance = validate_credentials(
        token, instance
    )

    forbidden_keys = {
        "token",
        "api_token",
        "api_key",
        "apikey",
        "authorization",
        "password",
        "credentials",
        "instance",
        "instance_crn",
        "crn"
    }

    def walk(value):

        if isinstance(value, dict):

            for key, item in value.items():

                if str(key).lower() in forbidden_keys:
                    raise ValueError(
                        "Sensitive evidence field detected"
                    )

                walk(str(key))
                walk(item)

        elif isinstance(value, list):

            for item in value:
                walk(item)

        elif isinstance(value, str):

            if token in value or instance in value:
                raise ValueError(
                    "Credential value detected in evidence"
                )

            if "crn:v1:" in value.lower():
                raise ValueError(
                    "Cloud resource identifier detected"
                )

            if re.search(
                r"(?i)\bbearer\s+\S+",
                value
            ):
                raise ValueError(
                    "Authorization value detected"
                )

    walk(evidence)

    return True


def connect_backend(service_class, token, instance):

    verify_sdk_interface(service_class)

    service = service_class(
        **service_arguments(token, instance)
    )

    backend = service.backend("ibm_fez")

    if backend.name != "ibm_fez":
        raise RuntimeError("Unexpected backend identity")

    return backend


def run_live(directory, output_directory, label, token, instance):

    verify_environment()
    verify_protected_project()

    modules = load_modules(directory)

    collector = modules["ecc_collect_v010"]

    collector.validate_label(label)
    validate_credentials(token, instance)

    output_directory = Path(output_directory).resolve()

    if not output_directory.is_dir():
        raise ValueError("Output directory unavailable")

    if output_directory != (
        Path(directory).resolve() / "Live_Evidence"
    ):
        raise ValueError("Unexpected evidence destination")

    from qiskit_ibm_runtime import QiskitRuntimeService

    backend = connect_backend(
        QiskitRuntimeService,
        token,
        instance
    )

    evidence = collector.collect_calibration(
        backend,
        "ibm_fez",
        label,
        "live_calibration"
    )

    screen_evidence(evidence, token, instance)

    evidence["credential_screening"] = {
        "exact_credential_value_check": "pass",
        "restricted_field_check": "pass",
        "resource_identifier_check": "pass",
        "full_privacy_review": "pending"
    }

    screen_evidence(evidence, token, instance)

    verify_protected_project()
    verify_dependencies(directory)

    receipt = collector.preserve_evidence(
        evidence,
        output_directory
    )

    verify_protected_project()
    verify_dependencies(directory)

    return receipt
