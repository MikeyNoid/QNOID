import argparse
import getpass
import hashlib
import inspect
import json
import logging
import sys
import types
import warnings

from pathlib import Path
from importlib.metadata import version

DIRECTORY = (
    Path.home() / "QNOID_Replications"
    / "Extended_Calibration_Collector"
)

ASSESSMENT_NAME = "ECC_OFFLINE_REGRESSION_ASSESSMENT_v010.json"

ASSESSMENT_HASH = (
    "5ee9473ecb71074b97ca029b557f2cdb4"
    "c82d53da159b1fdfef70d8e0f0c5896"
)

UNIFIED_HASH = (
    "3207f95d867ec5aec486987484e35593a"
    "4125411e8816a0a0feefc2017082252"
)

IBM_HASH = (
    "10ed674e33159cbec43a4764e62c8cdf5"
    "f6e1385c9b05723575e1c9d72b64326"
)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def authenticate_file(name, expected):

    data = (DIRECTORY / name).read_bytes()

    require(
        sha(data) == expected,
        "Authenticated file mismatch"
    )

    require(
        (DIRECTORY / (name + ".sha256")).read_bytes()
        == (expected + "  " + name + "\n").encode("ascii"),
        "Authenticated sidecar mismatch"
    )

    return data

def load_authenticated(name, expected):

    require(
        name not in sys.modules,
        "Unexpected preloaded module"
    )

    filename = name + ".py"
    payload = authenticate_file(filename, expected)

    module = types.ModuleType(name)
    module.__file__ = str(DIRECTORY / filename)

    sys.modules[name] = module

    exec(
        compile(payload, filename, "exec"),
        module.__dict__
    )

    return module

def preflight():

    raw = authenticate_file(
        ASSESSMENT_NAME,
        ASSESSMENT_HASH
    )

    assessment = json.loads(raw)

    commitments = assessment["research_file_commitments"]

    require(
        len(commitments) == 28,
        "Commitment count mismatch"
    )

    for name, record in commitments.items():

        data = (DIRECTORY / name).read_bytes()

        require(
            len(data) == record["bytes"]
            and sha(data) == record["sha256"],
            "Historical research commitment mismatch"
        )

    print("Historical research commitments: 28/28 MATCH")

    unified = load_authenticated(
        "ecc_verify_science_v010",
        UNIFIED_HASH
    )

    authenticated = unified.authenticate_dependencies(
        DIRECTORY
    )

    require(
        len(authenticated) == 13,
        "Dependency count mismatch"
    )

    print("ECC dependencies and sidecars: 14/14 MATCH")

    ibm = load_authenticated(
        "ecc_ibm_v010",
        IBM_HASH
    )

    ibm.verify_environment()
    ibm.verify_protected_project()
    ibm.verify_dependencies(DIRECTORY)

    print("Protected project: 403/403 MATCH")

    for package, expected in {
        "qiskit": "2.6.3",
        "qiskit-ibm-runtime": "0.53.0",
        "numpy": "2.5.5",
        "scipy": "1.18.1"
    }.items():

        require(
            version(package) == expected,
            "Installed software mismatch"
        )

    print("Installed software versions: 4/4 MATCH")

    from qiskit_ibm_runtime import QiskitRuntimeService

    ibm.verify_sdk_interface(QiskitRuntimeService)

    arguments = ibm.service_arguments(
        "SYNTHETIC_TOKEN_NOT_REAL",
        "SYNTHETIC_INSTANCE_NOT_REAL"
    )

    require(
        inspect.signature(QiskitRuntimeService)
        .bind(**arguments).kwargs == arguments,
        "SDK class signature mismatch"
    )

    bound = inspect.signature(
        QiskitRuntimeService.__init__
    ).bind(None, **arguments)

    require(
        all(
            bound.arguments.get(key) == value
            for key, value in arguments.items()
        ),
        "SDK constructor mismatch"
    )

    print("Actual SDK interface: PASS")

    destination = DIRECTORY / "Live_Evidence"

    require(
        not destination.is_symlink(),
        "Unexpected evidence destination link"
    )

    require(
        destination.resolve().parent == DIRECTORY.resolve(),
        "Evidence destination escaped research directory"
    )

    if destination.exists():

        require(
            destination.is_dir(),
            "Invalid evidence destination"
        )

        require(
            not any(destination.iterdir()),
            "Existing live evidence requires review"
        )

    print("Live evidence destination: PASS")

    return ibm, destination

def private_prompt(prompt):

    with warnings.catch_warnings():

        warnings.simplefilter(
            "error",
            getpass.GetPassWarning
        )

        return getpass.getpass(prompt)

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--live",
        action="store_true"
    )

    args = parser.parse_args()

    ibm, destination = preflight()

    if not args.live:

        print("Real credentials requested: FALSE")
        print("IBM authentication performed: FALSE")
        print("Quantum jobs submitted: 0")
        print("Blockchain transactions submitted: 0")
        print("SECURE LAUNCHER PREFLIGHT: PASS")

        return 0

    if not sys.stdin.isatty() or not sys.stderr.isatty():

        print("Live mode requires an interactive terminal.")
        return 1

    print("Backend: ibm_fez")
    print("Operation: calibration retrieval only")
    print("Quantum job submission: NOT AUTHORIZED")
    print("Blockchain transactions: NOT AUTHORIZED")

    approval = input(
        "Type COLLECT to authorize calibration retrieval: "
    )

    if approval != "COLLECT":

        print("Live collection cancelled.")
        return 1

    token = None
    instance = None

    try:

        token = private_prompt("IBM API token (hidden): ")
        instance = private_prompt("IBM instance (hidden): ")

        ibm.validate_credentials(token, instance)

        destination.mkdir(exist_ok=True)

        require(
            not destination.is_symlink()
            and not any(destination.iterdir()),
            "Evidence destination unavailable"
        )

        logging.disable(logging.CRITICAL)

        receipt = ibm.run_live(
            DIRECTORY,
            destination,
            "ECC001",
            token,
            instance
        )

        ibm.screen_evidence(
            receipt,
            token,
            instance
        )

        filename = receipt["filename"]

        require(
            Path(filename).name == filename,
            "Invalid receipt filename"
        )

        path = destination / filename
        data = path.read_bytes()

        require(
            sha(data) == receipt["sha256"]
            and len(data) == receipt["bytes"],
            "Evidence receipt mismatch"
        )

        require(
            path.with_name(filename + ".sha256").read_bytes()
            == (
                receipt["sha256"] + "  " + filename + "\n"
            ).encode("ascii"),
            "Evidence sidecar mismatch"
        )

        print("Live calibration evidence: PRESERVED")
        print("Evidence filename:", filename)
        print("Evidence bytes:", receipt["bytes"])
        print("Evidence SHA256:", receipt["sha256"])
        print("Evidence sidecar: MATCH")
        print("Independent scientific verification: PENDING")
        print("Full privacy review: PENDING")
        print("Quantum jobs submitted: 0")
        print("Blockchain transactions submitted: 0")
        print("LIVE CALIBRATION COLLECTION: PASS")

        return 0

    except (Exception, KeyboardInterrupt):

        print("Live collection stopped.")
        print("Sensitive exception details suppressed.")
        print("Inspect evidence destination before retrying.")

        return 1

    finally:

        token = None
        instance = None

if __name__ == "__main__":

    try:
        sys.exit(main())

    except (Exception, KeyboardInterrupt):
        print("Launcher stopped during preparation.")
        sys.exit(1)
