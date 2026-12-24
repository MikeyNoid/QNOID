"""SmartSelect v0.4.0 operational entry point.

Preview is the default mode.
Submission requires explicit experiment confirmation.
Recovery never submits a new job.
"""

import argparse
import getpass
import hashlib
import json
import os
import time
from pathlib import Path

import smartselect_v040_software_inventory as inventory
import smartselect_v040_storage as storage
import smartselect_v040_presubmission as pre
import smartselect_v040_hardware_preview as preview
import smartselect_v040_hardware_evidence as evidence
import smartselect_v040_hardware_session as hardware
import smartselect_v040_hardware_descriptor as descriptor
import smartselect_v040_submission_state as state
import smartselect_v040_session as session
import smartselect_v040_final_controller as controller
import smartselect_v040_final_recovery as recovery

from smartselect_v040_core import require
from qiskit_ibm_runtime import QiskitRuntimeService


INVENTORY_HASH = (
    "a799b74098ea949f735ba9f82100699c475"
    "809ebfd27ccd56dfe48336b44e12f"
)

INVENTORY_SIDECAR_HASH = (
    "8f81459624d4fde62a5045e1677743983"
    "f8e22fb3934b0ba5216c9947d981cea"
)


def digest(payload):

    return hashlib.sha256(payload).hexdigest()


def software_inventory(root, entrypoint_hash):

    require(
        storage.valid_hash(entrypoint_hash),
        "Invalid externally supplied entry point fingerprint",
    )

    expected = inventory.verify_established_inventory(root)

    expected[
        "smartselect_v040_software_inventory.py"
    ] = INVENTORY_HASH

    expected[
        "smartselect_v040_software_inventory.sha256"
    ] = INVENTORY_SIDECAR_HASH

    filename = "smartselect_v040_cli.py"

    expected[filename] = entrypoint_hash

    sidecar_payload = (
        f"{entrypoint_hash}  {filename}\n"
    ).encode("ascii")

    expected[
        "smartselect_v040_cli.sha256"
    ] = digest(sidecar_payload)

    require(
        pre.verify_software_inventory(
            root, expected, expected
        ) == 84,
        "Complete software inventory mismatch",
    )

    inventory.verify_package_versions()

    return expected


def parse_arguments(argv=None):

    parser = argparse.ArgumentParser(
        description="QNOID SmartSelect v0.4.0 Experiment 012"
    )

    parser.add_argument(
        "mode",
        nargs="?",
        choices=("preview", "submit", "recover"),
        default="preview",
    )

    parser.add_argument(
        "--entrypoint-sha256",
        required=True,
    )

    parser.add_argument("--instance")
    parser.add_argument("--trust-sha256")
    parser.add_argument("--descriptor-sha256")
    parser.add_argument("--session-sha256")
    parser.add_argument("--session-bytes", type=int)
    parser.add_argument("--job-sha256")
    parser.add_argument("--job-bytes", type=int)

    args = parser.parse_args(argv)

    if not storage.valid_hash(args.entrypoint_sha256):

        parser.error("Invalid entry point fingerprint")

    evidence_fields = (
        args.trust_sha256,
        args.descriptor_sha256,
        args.session_sha256,
        args.session_bytes,
        args.job_sha256,
        args.job_bytes,
    )

    if args.mode == "preview":

        if any(value is not None for value in evidence_fields):

            parser.error(
                "Preview does not accept existing evidence references"
            )

    else:

        if not (
            storage.valid_hash(args.trust_sha256)
            and storage.valid_hash(args.descriptor_sha256)
        ):

            parser.error(
                "Trusted descriptor and trust fingerprints required"
            )

        if not args.instance:

            parser.error("Explicit IBM instance required")

    recovery_fields = (
        args.session_sha256,
        args.session_bytes,
        args.job_sha256,
        args.job_bytes,
    )

    if args.mode == "submit":

        if any(value is not None for value in recovery_fields):

            parser.error(
                "Submission does not accept recovery references"
            )

    if args.mode == "recover":

        if not (
            storage.valid_hash(args.session_sha256)
            and storage.valid_hash(args.job_sha256)
            and type(args.session_bytes) is int
            and 0 < args.session_bytes <= 65536
            and type(args.job_bytes) is int
            and 0 < args.job_bytes <= 16777216
        ):

            parser.error("Complete trusted recovery references required")

    return args


def connect(instance):

    token = getpass.getpass("IBM Quantum API token: ")

    require(bool(token.strip()), "Empty IBM token")

    kwargs = {
        "channel": "ibm_quantum_platform",
        "token": token,
        "plans_preference": ["open"],
        "region": "us-east",
    }

    if instance is not None:

        kwargs["instance"] = instance

    try:

        service = QiskitRuntimeService(**kwargs)

    finally:

        kwargs.pop("token", None)
        del token

    selected = instance or service.active_instance()

    require(
        type(selected) is str and bool(selected.strip()),
        "IBM instance unavailable",
    )

    backend = service.backend(
        "ibm_fez",
        instance=selected,
        use_fractional_gates=False,
    )

    hardware.validate_backend_binding(
        service, backend, selected
    )

    return service, backend, selected


def create_preview(root, service, backend, instance, software):

    workspace = root / "experiment_012_hardware"

    require(
        not os.path.lexists(workspace),
        "Existing hardware workspace; preview overwrite blocked",
    )

    capture = hardware.capture_calibration(
        service, backend, instance
    )

    planned = preview.construct_hardware_preview(backend)

    require(
        planned["calibration_sha256"]
        == capture["calibration"]["sha256"],
        "Preview calibration mismatch",
    )

    session.verify_elapsed(
        capture["started"], time.monotonic()
    )

    payloads, trusted = evidence.prepare_bundle(
        planned, software
    )

    descriptor_hash = digest(
        payloads["descriptor.json"]
    )

    reference = evidence.make_trust_reference(
        trusted, descriptor_hash
    )

    storage.checked_directory(root)

    workspace.mkdir()

    (workspace / "execution").mkdir()

    evidence.write_bundle(
        workspace / "evidence",
        payloads,
    )

    trust_hash = evidence.write_trust_reference(
        workspace / "TRUST.json",
        reference,
    )

    loaded = pre.load_verified_preview(
        workspace / "evidence",
        workspace / "TRUST.json",
        trust_hash,
        root,
        software,
    )

    require(
        loaded["descriptor_sha256"] == descriptor_hash,
        "Persisted preview descriptor mismatch",
    )

    return {
        "experiment": "012",
        "backend": "ibm_fez",
        "instance": instance,
        "descriptor_sha256": descriptor_hash,
        "trust_sha256": trust_hash,
        "calibration_sha256": planned["calibration_sha256"],
        "calibration_timestamp_utc": session.utc_timestamp(
            capture["calibration_timestamp"]
        ),
        "retrieved_timestamp_utc": session.utc_timestamp(
            capture["retrieved_timestamp"]
        ),
        "groups": planned["groups"],
        "circuit_count": 45,
        "shots_per_circuit": 1000,
        "total_planned_shots": 45000,
        "hardware_authorized": False,
        "confirmation_challenge": state.submission_challenge(
            loaded["descriptor"], trust_hash
        ),
    }


def main(argv=None):

    args = parse_arguments(argv)

    root = Path(__file__).resolve().parent

    storage.checked_directory(root)

    software = software_inventory(
        root, args.entrypoint_sha256
    )

    workspace = root / "experiment_012_hardware"

    if args.mode == "preview":

        require(
            not os.path.lexists(workspace),
            "Existing hardware workspace; preview blocked",
        )

    else:

        loaded = pre.load_verified_preview(
            workspace / "evidence",
            workspace / "TRUST.json",
            args.trust_sha256,
            root,
            software,
        )

        require(
            loaded["descriptor_sha256"]
            == args.descriptor_sha256,
            "Trusted descriptor mismatch",
        )

    confirmation = None

    if args.mode == "submit":

        require(
            not os.path.lexists(workspace / "SESSION.json")
            and not any((workspace / "execution").iterdir()),
            "Existing execution evidence; submission blocked",
        )

        print(
            "Experiment 012: 45 circuits, 1000 shots each.",
            flush=True,
        )

        print(
            "This operation submits a real IBM quantum job.",
            flush=True,
        )

        print(
            state.submission_challenge(
                loaded["descriptor"],
                args.trust_sha256,
            ),
            flush=True,
        )

        confirmation = input(
            "Enter the exact submission challenge to authorise: "
        )

        state.verify_submission_confirmation(
            loaded["descriptor"],
            args.descriptor_sha256,
            args.trust_sha256,
            confirmation,
        )

    service, backend, instance = connect(args.instance)

    if args.mode == "preview":

        output = create_preview(
            root, service, backend, instance, software
        )

    elif args.mode == "submit":

        output = controller.submit_verified_experiment(
            root,
            service,
            backend,
            instance,
            software,
            args.trust_sha256,
            args.descriptor_sha256,
            confirmation,
        )

    else:

        session_reference = {
            "filename": "SESSION.json",
            "bytes": args.session_bytes,
            "sha256": args.session_sha256,
        }

        job_reference = {
            "filename": "JOB.json",
            "bytes": args.job_bytes,
            "sha256": args.job_sha256,
        }

        output = recovery.collect_existing_results(
            root,
            service,
            backend,
            instance,
            software,
            args.trust_sha256,
            args.descriptor_sha256,
            session_reference,
            job_reference,
        )

    print(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=True,
            allow_nan=False,
        ),
        flush=True,
    )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
