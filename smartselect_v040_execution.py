# QNOID SmartSelect v0.4.0 mock execution controller
# Mock-only prototype. No live hardware authorization.

import hashlib

import json

import re

from pathlib import Path

import smartselect_v040_storage as storage

import smartselect_v040_bundle as bundle

from smartselect_v040_execution_storage import execution_write, execution_read_verified, execution_read_record

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

class Rejected(RuntimeError):
    pass

def guard(condition, message):

    if not condition:
        raise Rejected(message)

def canonical(value):
    return storage.canonical_json(value)

def valid_hash(value):

    return (
        type(value) is str
        and re.fullmatch(
            r"[0-9a-f]{64}",
            value,
        ) is not None
    )

def valid_job_id(value):

    return (
        type(value) is str
        and re.fullmatch(
            r"[A-Za-z0-9_-]{1,128}",
            value,
        ) is not None
    )

def validate_plan(plan):

    guard(
        type(plan) is dict
        and set(plan) == {
            "schema",
            "experiment",
            "execution_mode",
            "hardware_authorized",
            "backend",
            "shots_per_circuit",
            "circuit_count",
            "plan_sha256",
            "manifest_sha256",
        },
        "Invalid execution descriptor"
    )

    guard(
        plan["schema"] ==
            "qnoid-mock-execution-descriptor-v1"
        and plan["experiment"] == "012"
        and plan["execution_mode"] ==
            "mock_hardware_test"
        and plan["hardware_authorized"] is False
        and plan["backend"] == "ibm_fez",
        "Invalid mock execution mode"
    )

    guard(
        type(plan["shots_per_circuit"]) is int
        and plan["shots_per_circuit"] == 1000
        and type(plan["circuit_count"]) is int
        and plan["circuit_count"] == 45,
        "Invalid experiment dimensions"
    )

    guard(
        valid_hash(plan["plan_sha256"])
        and valid_hash(plan["manifest_sha256"]),
        "Invalid trusted references"
    )

def authorization(plan):

    validate_plan(plan)

    return (
        "MOCK RUN 012 "
        + digest(canonical(plan))
    )

def read_record(directory, filename):
    return execution_read_record(directory, filename)

def intent_record(plan):

    validate_plan(plan)

    return {
        "schema": "qnoid-mock-submission-intent-v1",
        "descriptor_sha256":
            digest(canonical(plan)),
        "experiment": plan["experiment"],
        "backend": plan["backend"],
        "plan_sha256": plan["plan_sha256"],
        "manifest_sha256": plan["manifest_sha256"],
        "shots_per_circuit":
            plan["shots_per_circuit"],
        "circuit_count": plan["circuit_count"],
        "hardware_authorized": False,
    }

def job_record(plan, job_id):

    guard(
        valid_job_id(job_id),
        "Invalid returned job ID"
    )

    return {
        "schema": "qnoid-mock-job-record-v1",
        "intent_sha256":
            digest(canonical(intent_record(plan))),
        "job_id": job_id,
        "backend": plan["backend"],
        "hardware_authorized": False,
    }

class MockBackend:

    def __init__(self, name="ibm_fez"):
        self.name = name

class MockJob:

    def __init__(
        self,
        job_id="mock-job-012",
        backend="ibm_fez",
    ):

        self.identifier = job_id
        self.backend_name = backend

    def job_id(self):
        return self.identifier

    def backend(self):
        return MockBackend(self.backend_name)

class MockSampler:

    def __init__(self, behaviour="success"):

        self.behaviour = behaviour
        self.calls = 0
        self.accepted = 0

    def run(self, pubs, *, shots, dry_run=False):

        self.calls += 1

        require(
            len(pubs) == 45
            and shots == 1000
            and dry_run is False,
            "Unexpected mock submission arguments"
        )

        if self.behaviour == "before_acceptance":

            raise ConnectionError(
                "Simulated connection failure"
            )

        self.accepted += 1

        if self.behaviour == "after_acceptance":

            raise ConnectionError(
                "Simulated lost submission response"
            )

        if self.behaviour == "invalid_job_id":

            return MockJob(job_id="")

        return MockJob()

class MockService:

    def __init__(self, job):

        self.saved_job = job
        self.calls = 0

    def job(self, job_id):

        self.calls += 1

        guard(
            job_id == "mock-job-012",
            "Unexpected recovery job ID"
        )

        return self.saved_job

def submit_mock(
    directory,
    plan,
    confirmation,
    sampler,
):

    validate_plan(plan)

    guard(
        type(sampler) is MockSampler,
        "Only mock sampler permitted"
    )

    guard(
        confirmation == authorization(plan),
        "Explicit mock authorization required"
    )

    storage.checked_directory(directory)

    guard(
        not any(directory.iterdir()),
        "Existing execution state; retry blocked"
    )

    intent = canonical(intent_record(plan))

    execution_write(
        directory,
        "SUBMISSION_INTENT.json",
        intent,
    )

    execution_read_verified(
        directory,
        "SUBMISSION_INTENT.json",
        len(intent),
        digest(intent),
    )

    job = sampler.run(
        list(range(45)),
        shots=1000,
        dry_run=False,
    )

    record = canonical(
        job_record(plan, job.job_id())
    )

    execution_write(
        directory,
        "JOB.json",
        record,
    )

    execution_read_verified(
        directory,
        "JOB.json",
        len(record),
        digest(record),
    )

    return job

def recover_mock(directory, plan, service):

    validate_plan(plan)

    guard(
        type(service) is MockService,
        "Only mock recovery service permitted"
    )

    storage.checked_directory(directory)

    guard(
        {p.name for p in directory.iterdir()}
        == {
            "SUBMISSION_INTENT.json",
            "JOB.json",
        },
        "Incomplete or unexpected execution state"
    )

    intent = read_record(
        directory,
        "SUBMISSION_INTENT.json",
    )

    guard(
        canonical(intent)
        == canonical(intent_record(plan)),
        "Submission intent mismatch"
    )

    record = read_record(
        directory,
        "JOB.json",
    )

    guard(
        type(record) is dict
        and valid_job_id(record.get("job_id")),
        "Invalid stored job record"
    )

    guard(
        canonical(record)
        == canonical(
            job_record(plan, record["job_id"])
        ),
        "Stored job binding mismatch"
    )

    job = service.job(record["job_id"])

    guard(
        job.job_id() == record["job_id"],
        "Recovered job ID mismatch"
    )

    backend = job.backend()

    guard(
        backend is not None
        and backend.name == plan["backend"],
        "Recovered backend mismatch"
    )

    return job
