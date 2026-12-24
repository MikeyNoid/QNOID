"""SmartSelect v0.4.0 controlled submission pathway.

Requires verified evidence, explicit confirmation,
fresh calibration and durable submission intent.
Never automatically retries an uncertain submission.
"""

from qiskit_ibm_runtime.executor_sampler import Sampler

import smartselect_v040_storage as storage
import smartselect_v040_submission_state as state
import smartselect_v040_bound_storage as bound
import smartselect_v040_hardware_session as hardware
import smartselect_v040_presubmission as pre
import smartselect_v040_plan as planner
import smartselect_v040_session_record as records
import os

from smartselect_v040_core import require
from smartselect_v040_execution import valid_job_id


def submit_verified_experiment(
    root,
    service,
    backend,
    instance,
    expected_software,
    expected_trust_hash,
    expected_descriptor_hash,
    confirmation,
):

    storage.checked_directory(root)

    workspace = root / "experiment_012_hardware"

    storage.checked_directory(workspace)

    directory = workspace / "evidence"
    trust_path = workspace / "TRUST.json"
    execution = workspace / "execution"

    storage.checked_directory(execution)

    require(
        not os.path.lexists(workspace / "SESSION.json"),
        "Existing session evidence; retry blocked",
    )

    require(
        not any(execution.iterdir()),
        "Existing execution state; retry blocked",
    )

    hardware.validate_backend_binding(
        service, backend, instance
    )

    loaded = pre.load_verified_preview(
        directory,
        trust_path,
        expected_trust_hash,
        root,
        expected_software,
    )

    descriptor = loaded["descriptor"]
    plan = loaded["plan"]
    circuits = loaded["circuits"]

    require(
        loaded["descriptor_sha256"]
        == expected_descriptor_hash,
        "Unexpected descriptor fingerprint",
    )

    require(
        loaded["trust_sha256"] == expected_trust_hash,
        "Unexpected trust fingerprint",
    )

    state.verify_submission_confirmation(
        descriptor,
        expected_descriptor_hash,
        expected_trust_hash,
        confirmation,
    )

    require(
        type(circuits) is list
        and len(circuits) == 45,
        "Unexpected circuit inventory",
    )

    options = records.build_sampler_options(
        expected_descriptor_hash
    )

    sampler = Sampler(
        mode=backend,
        options=options,
    )

    config = records.sampler_configuration(
        expected_descriptor_hash
    )

    require(
        sampler.options.default_shots == 1000
        and sampler.options.dynamical_decoupling.enable is False
        and sampler.options.twirling.enable_gates is False
        and sampler.options.twirling.enable_measure is False
        and list(sampler.options.environment.job_tags)
            == config["environment"]["job_tags"],
        "Effective sampler configuration mismatch",
    )

    require(
        type(sampler) is Sampler
        and sampler._service is service
        and sampler._backend is backend,
        "Sampler session binding mismatch",
    )

    capture = hardware.capture_calibration(
        service, backend, instance
    )

    metadata, binding = hardware.bind_verified_preview(
        service,
        backend,
        instance,
        loaded,
        capture,
    )

    for index, circuit in enumerate(circuits):

        require(
            planner.semantic_fingerprint(circuit)
            == plan["semantic_inventory"][index][
                "semantic_sha256"
            ],
            "Final circuit semantic mismatch",
        )

    binding.verify(
        service, backend, metadata
    )

    session_reference = records.persist_session_record(
        workspace,
        descriptor,
        expected_trust_hash,
        metadata,
    )

    restored_session = records.read_session_record(
        workspace,
        session_reference["sha256"],
        descriptor,
        expected_trust_hash,
    )

    require(
        restored_session["session_metadata"] == metadata,
        "Persisted session metadata mismatch",
    )

    print(
        "SESSION RECORD SHA256:",
        session_reference["sha256"],
        flush=True,
    )

    binding.verify(
        service, backend, metadata
    )

    intent_reference = bound.persist_bound_intent(
        workspace,
        descriptor,
        expected_descriptor_hash,
        expected_trust_hash,
        confirmation,
        plan,
        session_reference,
    )

    # From this point onward, any interruption must
    # be reconciled manually. Never retry automatically.

    binding.verify(
        service, backend, metadata
    )

    try:

        job = sampler.run(
            circuits,
            shots=1000,
            dry_run=False,
        )

        job_id = job.job_id()

        require(
            valid_job_id(job_id),
            "Invalid returned job identifier",
        )

        print(
            "RETURNED IBM JOB ID:",
            job_id,
            flush=True,
        )

        job_reference = bound.persist_bound_job(
            workspace,
            descriptor,
            expected_trust_hash,
            session_reference,
            job_id,
        )

        recovered = bound.recover_bound_job(
            workspace,
            descriptor,
            expected_trust_hash,
            session_reference,
            job_reference,
        )

        require(
            recovered["job_id"] == job_id
            and recovered["instance"] == instance
            and recovered["intent_sha256"]
                == intent_reference["sha256"]
            and recovered["session_sha256"]
                == session_reference["sha256"]
            and recovered["job_sha256"]
                == job_reference["sha256"],
            "Persisted execution chain mismatch",
        )

        print(
            "JOB RECORD REFERENCE:",
            job_reference,
            flush=True,
        )

        print(
            "SESSION RECORD REFERENCE:",
            session_reference,
            flush=True,
        )

    except Exception as error:

        raise RuntimeError(
            "Submission outcome requires reconciliation. "
            "Do not resubmit. Inspect execution state "
            "and IBM job history."
        ) from error

    return {
        "job_id": job_id,
        "job_reference": job_reference,
        "intent_reference": intent_reference,
        "session_metadata": metadata,
        "session_reference": session_reference,
        "descriptor_sha256": expected_descriptor_hash,
        "trust_sha256": expected_trust_hash,
        "circuit_count": 45,
        "shots_per_circuit": 1000,
        "total_shots": 45000,
    }
