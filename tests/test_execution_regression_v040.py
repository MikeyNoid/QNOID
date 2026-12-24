# QNOID SmartSelect v0.4.0 mock execution regression
# Derived from fingerprint-verified historical tests.
# Mock-only. No live hardware authorization.
# Run from the QNOID project root.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import smartselect_v040_execution as extracted_execution

import hashlib
import json
import re
import tempfile
from pathlib import Path

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

print("=== STEP 143A.3G.2 ===")

root = Path.cwd().resolve()

require(
    root == (Path.home() / "QNOID").resolve(),
    "Unexpected repository location"
)

pins = {
    "smartselect_v040_core.py":
        "cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b",
    "smartselect_v040_plan.py":
        "d0afad8bd8432bd64fc5dd41f4f4b53d7cded91653997f381d7ea677cc66b7db",
    "smartselect_v040_storage.py":
        "bbe29b91a5710b709c1e8ab29380f6804a6fbac08519f18e37ea72156ddd6c9a",
    "smartselect_v040_bundle.py":
        "7f3752cf1bf9675f742d7a46a1d854a1177218e083bc07884d5c8da118c31873",
    "tests/test_bundle_regression_v040.py":
        "30b6ce1b5ab68ae4893f843d5faf1374e427e6396bfd371d14f4885c5379532e",
}

protected = {}

for name, expected in pins.items():

    require(
        re.fullmatch(r"[0-9a-f]{64}", expected)
        is not None,
        f"Invalid fingerprint length: {name}"
    )

    path = root / name
    sidecar = path.with_suffix(".sha256")

    for item in (path, sidecar):

        require(
            item.is_file()
            and not item.is_symlink()
            and not item.is_junction()
            and item.stat().st_nlink == 1,
            f"Unsafe dependency: {item}"
        )

    require(
        digest(path.read_bytes()) == expected,
        f"Dependency mismatch: {name}"
    )

    require(
        sidecar.read_bytes() ==
        f"{expected}  {path.name}\n".encode("ascii"),
        f"Sidecar mismatch: {name}"
    )

    protected[path] = expected
    protected[sidecar] = digest(sidecar.read_bytes())

print("Permanent dependencies: 10/10 MATCH")

import smartselect_v040_storage as storage
import smartselect_v040_bundle as bundle

require(
    Path(storage.__file__).resolve()
    == root / "smartselect_v040_storage.py",
    "Storage dependency location mismatch"
)

require(
    Path(bundle.__file__).resolve()
    == root / "smartselect_v040_bundle.py",
    "Bundle dependency location mismatch"
)

Rejected = extracted_execution.Rejected

guard = extracted_execution.guard

canonical = extracted_execution.canonical

valid_hash = extracted_execution.valid_hash

valid_job_id = extracted_execution.valid_job_id

validate_plan = extracted_execution.validate_plan

authorization = extracted_execution.authorization

read_record = extracted_execution.read_record

intent_record = extracted_execution.intent_record

job_record = extracted_execution.job_record

MockBackend = extracted_execution.MockBackend

MockJob = extracted_execution.MockJob

MockSampler = extracted_execution.MockSampler

MockService = extracted_execution.MockService

submit_mock = extracted_execution.submit_mock

recover_mock = extracted_execution.recover_mock

plan = {
    "schema": "qnoid-mock-execution-descriptor-v1",
    "experiment": "012",
    "execution_mode": "mock_hardware_test",
    "hardware_authorized": False,
    "backend": "ibm_fez",
    "shots_per_circuit": 1000,
    "circuit_count": 45,
    "plan_sha256": digest(b"mock plan"),
    "manifest_sha256": digest(b"mock manifest"),
}

confirmation = authorization(plan)

rejections = []
positive = []

def expect_rejection(label, action):

    try:
        action()

    except Rejected as error:

        rejections.append(label)

        print(f"REJECTED: {label}: {error}")

    else:

        raise AssertionError(
            f"Unexpected acceptance: {label}"
        )

temp_parent = Path(
    tempfile.gettempdir()
).resolve()

require(
    not temp_parent.is_relative_to(root),
    "Temporary workspace inside repository"
)

storage.checked_directory(temp_parent)

try:

    with tempfile.TemporaryDirectory(
        prefix="qnoid_mock_execution_",
        dir=temp_parent,
    ) as temporary:

        workspace = Path(temporary)

        def new_directory(name):

            directory = workspace / name
            directory.mkdir(exist_ok=False)

            return directory

        print("\n=== AUTHORIZATION SAFEGUARDS ===")

        directory = new_directory("authorization")

        sampler = MockSampler()

        expect_rejection(
            "Missing authorization",
            lambda: submit_mock(
                directory, plan, "", sampler
            ),
        )

        expect_rejection(
            "Incorrect authorization",
            lambda: submit_mock(
                directory, plan, "RUN", sampler
            ),
        )

        altered = dict(plan)
        altered["backend"] = "ibm_kingston"

        expect_rejection(
            "Unexpected backend",
            lambda: submit_mock(
                directory, altered,
                confirmation, sampler
            ),
        )

        altered = dict(plan)
        altered["execution_mode"] = (
            "synthetic_prototype"
        )

        expect_rejection(
            "Synthetic execution descriptor",
            lambda: submit_mock(
                directory, altered,
                confirmation, sampler
            ),
        )

        altered = dict(plan)
        altered["hardware_authorized"] = True

        expect_rejection(
            "Real hardware authorization forbidden",
            lambda: submit_mock(
                directory, altered,
                confirmation, sampler
            ),
        )

        altered = dict(plan)
        altered["shots_per_circuit"] = 2000

        expect_rejection(
            "Incorrect shot count",
            lambda: submit_mock(
                directory, altered,
                confirmation, sampler
            ),
        )

        altered = dict(plan)
        altered["circuit_count"] = 44

        expect_rejection(
            "Incorrect circuit count",
            lambda: submit_mock(
                directory, altered,
                confirmation, sampler
            ),
        )

        altered = dict(plan)
        altered["plan_sha256"] = "invalid"

        expect_rejection(
            "Invalid trusted plan hash",
            lambda: submit_mock(
                directory, altered,
                confirmation, sampler
            ),
        )

        altered = dict(plan)
        altered["manifest_sha256"] = digest(
            b"different manifest"
        )

        expect_rejection(
            "Authorization bound to another descriptor",
            lambda: submit_mock(
                directory, altered,
                confirmation, sampler
            ),
        )

        expect_rejection(
            "Non-mock sampler",
            lambda: submit_mock(
                directory, plan,
                confirmation, object()
            ),
        )

        require(
            sampler.calls == 0
            and not any(directory.iterdir()),
            "Unauthorized submission side effect"
        )

        print("Unauthorized mock submissions: 0")

        print("\n=== SUCCESSFUL MOCK SUBMISSION ===")

        directory = new_directory("success")
        sampler = MockSampler()

        job = submit_mock(
            directory,
            plan,
            confirmation,
            sampler,
        )

        require(
            sampler.calls == 1
            and sampler.accepted == 1,
            "Mock submission count mismatch"
        )

        require(
            job.job_id() == "mock-job-012",
            "Mock job ID mismatch"
        )

        positive.append("Successful submission")

        print("Submission intent persisted: PASS")
        print("Mock job ID persisted: PASS")

        expect_rejection(
            "Duplicate completed submission",
            lambda: submit_mock(
                directory, plan,
                confirmation, sampler
            ),
        )

        require(
            sampler.calls == 1,
            "Duplicate submission reached sampler"
        )

        service = MockService(job)

        recovered = recover_mock(
            directory,
            plan,
            service,
        )

        require(
            recovered is job
            and service.calls == 1
            and sampler.calls == 1,
            "Mock recovery mismatch"
        )

        positive.append("Recovery without resubmission")

        print("Recovery without resubmission: PASS")

        print("\n=== UNCERTAIN SUBMISSION TESTS ===")

        uncertain_cases = (
            ("before_acceptance", 0),
            ("after_acceptance", 1),
            ("invalid_job_id", 1),
        )

        for behaviour, accepted in uncertain_cases:

            uncertain = new_directory(behaviour)

            mock = MockSampler(behaviour)

            try:

                submit_mock(
                    uncertain,
                    plan,
                    confirmation,
                    mock,
                )

            except (ConnectionError, Rejected):

                pass

            else:

                raise AssertionError(
                    "Expected uncertain submission"
                )

            require(
                mock.calls == 1
                and mock.accepted == accepted,
                "Uncertain submission count mismatch"
            )

            require(
                {
                    p.name for p in
                    uncertain.iterdir()
                }
                == {"SUBMISSION_INTENT.json"},
                "Uncertain submission state mismatch"
            )

            expect_rejection(
                f"Retry after {behaviour}",
                lambda: submit_mock(
                    uncertain,
                    plan,
                    confirmation,
                    mock,
                ),
            )

            require(
                mock.calls == 1,
                "Uncertain submission retried"
            )

            recovery = MockService(MockJob())

            expect_rejection(
                f"Recovery without ID: {behaviour}",
                lambda: recover_mock(
                    uncertain,
                    plan,
                    recovery,
                ),
            )

            require(
                recovery.calls == 0,
                "Recovery attempted without job ID"
            )

        print("Uncertain submission scenarios: 3/3")

        print("\n=== RECOVERY BINDING SAFEGUARDS ===")

        expect_rejection(
            "Recovered job ID mismatch",
            lambda: recover_mock(
                directory,
                plan,
                MockService(
                    MockJob(job_id="different-job")
                ),
            ),
        )

        expect_rejection(
            "Recovered backend mismatch",
            lambda: recover_mock(
                directory,
                plan,
                MockService(
                    MockJob(backend="ibm_kingston")
                ),
            ),
        )

        expect_rejection(
            "Non-mock recovery service",
            lambda: recover_mock(
                directory,
                plan,
                object(),
            ),
        )

        changed_plan = dict(plan)

        changed_plan["plan_sha256"] = digest(
            b"another plan"
        )

        service = MockService(job)

        expect_rejection(
            "Recovery against different plan",
            lambda: recover_mock(
                directory,
                changed_plan,
                service,
            ),
        )

        require(
            service.calls == 0,
            "Invalid plan reached recovery service"
        )

        print("\n=== PERSISTENCE FAILURE SAFEGUARD ===")

        failure_directory = new_directory(
            "job_persistence_failure"
        )

        sampler = MockSampler()

        original_writer = extracted_execution.execution_write

        def failing_writer(
            directory,
            filename,
            payload,
        ):

            if filename == "JOB.json":

                raise OSError(
                    "Simulated job record write failure"
                )

            return original_writer(
                directory,
                filename,
                payload,
            )

        extracted_execution.execution_write = failing_writer

        try:

            try:

                submit_mock(
                    failure_directory,
                    plan,
                    confirmation,
                    sampler,
                )

            except OSError:

                pass

            else:

                raise AssertionError(
                    "Expected persistence failure"
                )

        finally:

            extracted_execution.execution_write = original_writer

        require(
            sampler.calls == 1
            and sampler.accepted == 1
            and {
                p.name for p in
                failure_directory.iterdir()
            }
            == {"SUBMISSION_INTENT.json"},
            "Persistence failure state mismatch"
        )

        expect_rejection(
            "Retry after job record write failure",
            lambda: submit_mock(
                failure_directory,
                plan,
                confirmation,
                sampler,
            ),
        )

        require(
            sampler.calls == 1,
            "Persistence failure caused resubmission"
        )

        print("Job persistence failure safeguard: PASS")

        print("\n=== FINAL REGRESSION INVENTORY ===")

        require(
            len(rejections) == 22,
            f"Rejection inventory mismatch: "
            f"{len(rejections)}"
        )

        require(
            len(positive) == 2,
            "Positive test inventory mismatch"
        )

        require(
            extracted_execution.execution_write is original_writer,
            "Original storage writer not restored"
        )

    require(
        not workspace.exists(),
        "Temporary workspace cleanup failed"
    )

finally:

    for path, expected in protected.items():

        require(
            digest(path.read_bytes()) == expected,
            f"Protected dependency changed: {path}"
        )

    print("Protected dependencies unchanged: 10/10")

print("\n=== STEP 143A.3G.2 FINAL SUMMARY ===")
print("Permanent dependencies: 10/10 MATCH")
print("Authorization rejection tests: 10/10")
print("Duplicate submission rejection: PASS")
print("Uncertain submission scenarios: 3/3")
print("Uncertain submission rejection tests: 6/6")
print("Recovery binding rejection tests: 4/4")
print("Job persistence failure rejection: PASS")
print("Total rejection tests: 22/22")
print("Positive execution and recovery tests: 2/2")
print("Unauthorized mock submissions: 0")
print("Automatic duplicate submissions: 0")
print("Original storage writer restored: PASS")
print("Temporary workspace cleanup: PASS")
print("Protected dependencies unchanged: 10/10")
print("IBM service instances created: 0")
print("Credentials requested: 0")
print("Hardware jobs submitted: 0")
print("Permanent files intentionally created: 0")

print("\nMOCK EXECUTION AND RECOVERY SAFEGUARDS: PASS")
