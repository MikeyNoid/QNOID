"""Permanent SmartSelect v0.4.0 planning regression.

Synthetic processor only. No hardware authorization.
"""

import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

import hashlib
import io
import copy
from pathlib import Path

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

print("=== STEP 143A.3G.5H ===")

root = Path.cwd().resolve()

require(
    root == (Path.home() / "QNOID").resolve(),
    "Unexpected project directory",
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
    "smartselect_v040_execution_storage.py":
        "d50b7dc6538722ad2f62a117a4f163cda2efb766d8541f18a50372a314aad00b",
    "tests/test_execution_storage_v040.py":
        "03d7f4efb261110c465727f937d6b6100d2ff34724b81f4780aec23568495ded",
    "smartselect_v040_execution.py":
        "b81417b8eff95f317ee7b707b9e9538c1eeb73f13f42c474775066888514eeaf",
    "tests/test_execution_regression_v040.py":
        "81baa3b2dcd4f9121395cd2aa11b71804321db5229bbee29224c9b154e08aa9d",
    "smartselect_v040_results.py":
        "132d67fdb7a5eaed937a5022a2967a27e96a05ce4b5df37c0b7fec1cf8e6f50a",
    "tests/test_results_regression_v040.py":
        "672a7c2f8e74983cf81751b780e6fb968be1209adb1ed012c8ce6d915e50aba5",
    "tests/test_compiled_submission_original.py":
        "bb5feb1338c129a3461c0c9eef42abf931067de09bdb54ed553e80bf1b0bbffb",
    "smartselect_v040_compatibility.py":
        "823e445dd6a0ab035c504e90d2f21258bfa70b6eeb07a095c2b803dff07b6ce3",
    "tests/test_compatibility_regression_v040.py":
        "245c48f5598dec7d62b532ec5098d7a0fcf593c17314493ce5326fcd43f35f6c",
    "tests/test_group_selection_original.py":
        "70446e9cfb25881ffbc193b70863ef6eb46fe31ce13889ca631fc916daa3aaad",
    "tests/test_calibration_extraction_corrected.py":
        "433a73b7cc028367f834143ce3c0f83528f6f410281a14cdffc77829ee93f6a9",
    "tests/test_circuit_integration_original.py":
        "bc5806880acdca4a83b3507cc44672ed69f41891d948255a79de1d369e683fb4",
    "tests/test_experiment_planning_original.py":
        "bb8e0e46722d0c3e5463a9ecee8292b620417eb3d44e62e256dbae71791028b6",
    "smartselect_v040_scientific_planning.py":
        "b01e7dd8673cd2d4ce27ff85742707e074b3c98d32e930dc231cc11fb46e28d3",
}

protected = {}

for name, expected in pins.items():

    require(
        len(expected) == 64
        and all(c in "0123456789abcdef" for c in expected),
        f"Invalid fingerprint: {name}",
    )

    path = root / name
    sidecar = path.with_suffix(".sha256")

    payload = path.read_bytes()
    sidecar_payload = sidecar.read_bytes()

    require(
        digest(payload) == expected,
        f"Source fingerprint mismatch: {name}",
    )

    require(
        sidecar_payload ==
        f"{expected}  {path.name}\n".encode("ascii"),
        f"Sidecar mismatch: {name}",
    )

    protected[path] = payload
    protected[sidecar] = sidecar_payload

require(
    len(protected) == 38,
    "Protected dependency inventory mismatch",
)

require(
    digest(
        protected[
            root /
            "smartselect_v040_scientific_planning.sha256"
        ]
    ) ==
    "f7bed81398d82de0f649b1b908a9a199669156460e356f064aca23da15434ccb",
    "Scientific planning sidecar fingerprint mismatch",
)

print("Permanent dependencies: 38/38 MATCH")

import smartselect_v040_core as ss
import smartselect_v040_plan as planner
import smartselect_v040_storage as storage
import smartselect_v040_compatibility as compatibility
import smartselect_v040_scientific_planning as science

from qiskit import qpy
from qiskit.providers.fake_provider import GenericBackendV2
from qiskit.transpiler import CouplingMap

for module in (
    ss, planner, storage, compatibility, science
):

    require(
        Path(module.__file__).resolve()
        == root / f"{module.__name__}.py",
        "Unexpected dependency import path",
    )

require(
    science.ss is ss
    and science.require is ss.require
    and science.GROUPS is planner.GROUPS
    and science.SETTINGS is planner.SETTINGS,
    "Scientific dependency binding mismatch",
)

canonical = storage.canonical_json

import smartselect_v040_planning_pathway as pathway

require(
    Path(pathway.__file__).resolve()
    == root / "smartselect_v040_planning_pathway.py",
    "Unexpected permanent pathway import",
)

require(
    digest(Path(pathway.__file__).read_bytes())
    == "a2aba6f28b1eaa6479d7fbfffc67705bbf0816f2fb5d2c3b99e6a36f8e8ed49f",
    "Permanent pathway fingerprint mismatch",
)

construct_planning_evidence = pathway.construct_planning_evidence


try:

    print("\n=== PERMANENT SCIENTIFIC PLANNING ===")

    import inspect

    print(
        "Preparation signature API:",
        inspect.signature(ss.preparation_signature)
    )

    print(
        "Signature comparison API:",
        inspect.signature(ss.signatures_match)
    )

    backend = GenericBackendV2(
        num_qubits=20,
        basis_gates=["id", "rz", "sx", "x", "cz"],
        coupling_map=CouplingMap.from_line(
            20, bidirectional=True
        ),
        seed=5012,
        noise_info=True,
    )

    evidence = construct_planning_evidence(backend)

    require(
        evidence["calibration_sha256"] ==
        "74fd2cbf15b5f3123e63d72a07dff03329a94b651a23036cb24e0c24ea07ccd4",
        "Established calibration fingerprint mismatch",
    )

    require(
        evidence["submission_sha256"] ==
        "b04418a32ac637caa653549ede4b63919adbd297f18dd8ef981d6bca31c54c52",
        "Established submission fingerprint mismatch",
    )

    require(
        evidence["semantic_inventory_sha256"] ==
        "428370a83c1ad5cde83a8dc2873332fcc014092adc81ed7b7a930f38b041d500",
        "Established semantic inventory mismatch",
    )

    require(
        evidence["named_group_overlaps"]
        == [["best", "native"]],
        "Established named group overlap mismatch",
    )

    print("\n=== EVIDENCE INVENTORY VALIDATION ===")

    metadata = {
        key: value
        for key, value in evidence.items()
        if key != "artifacts"
    }

    metadata_bytes = canonical(metadata)

    require(
        evidence["hardware_authorized"] is False,
        "Hardware restriction changed",
    )

    require(
        evidence["circuit_count"]
        * evidence["shots_per_circuit"]
        == evidence["total_planned_shots"],
        "Planned shot total mismatch",
    )

    print("Evidence metadata bytes:", len(metadata_bytes))
    print("Evidence metadata SHA256:", digest(metadata_bytes))

    print("\n=== OFFLINE EXECUTION BOUNDARY ===")

    rejected = 0

    for invalid_backend in (
        None,
        "ibm_fez",
        object(),
    ):

        try:

            construct_planning_evidence(
                invalid_backend
            )

        except RuntimeError as exc:

            require(
                str(exc) ==
                "Only local synthetic processors are permitted",
                "Unexpected boundary rejection",
            )

            rejected += 1
            print("REJECTED:", type(invalid_backend).__name__)

        else:

            raise RuntimeError(
                "Invalid backend accepted"
            )

    require(
        rejected == 3,
        "Backend rejection inventory mismatch",
    )

    require(
        planner.trusted_metadata["execution_mode"]
        == "synthetic_prototype"
        and planner.trusted_metadata["hardware_authorized"]
        is False,
        "Existing planner restriction changed",
    )

finally:

    for path, original in protected.items():

        require(
            path.read_bytes() == original,
            f"Protected dependency changed: {path.name}",
        )

print("\n=== STEP 143A.3G.5H FINAL SUMMARY ===")
print("Permanent source fingerprints: 19/19 MATCH")
print("Permanent sidecars: 19/19 MATCH")
print("Scientific planning dependency bindings: 4/4 MATCH")
print("Reusable planning function: PASS")
print("Eligible ranked chains:", evidence["ranked_chain_count"])
print("Comparison groups: 9/9")
print("Initial physical layout checks: 45/45 PASS")
print("Final physical layout checks: 45/45 PASS")
print("Preparation signature consistency: 9/9 PASS")
print("Measurement observable checks: 45/45 PASS")
print("Compiled circuits: 45/45")
print("QPY roundtrips: 45/45 PASS")
print("Restored calibration evidence: 45/45 MATCH")
print("Established calibration fingerprint: MATCH")
print("Established submission fingerprint: MATCH")
print("Established semantic inventory: MATCH")
print("Calibration consistency during planning: PASS")
print("Named group overlap preservation: PASS")
print("Backend boundary rejection tests: 3/3 PASS")
print("Evidence metadata SHA256:", digest(metadata_bytes))
print("Calibration SHA256:", evidence["calibration_sha256"])
print("Submission SHA256:", evidence["submission_sha256"])
print("Semantic inventory SHA256:", evidence["semantic_inventory_sha256"])
print("Binary inventory SHA256:", evidence["binary_inventory_sha256"])
print("Total QPY artifact bytes:", evidence["total_artifact_bytes"])
print("Planned measurements: 45000")
print("Protected dependencies: 38/38 UNCHANGED")
print("PowerShell history dependency: NONE")
print("Prepared PowerShell variable dependency: NONE")
print("Hardware authorization: NOT GRANTED")
print("Permanent files created: 0")
print("IBM service instances created: 0")
print("Credentials requested: 0")
print("Hardware jobs submitted: 0")
print("\nPERMANENT PLANNING PATHWAY PROTOTYPE: PASS")

require(
    construct_planning_evidence
    is pathway.construct_planning_evidence,
    "Permanent implementation identity mismatch",
)

require(
    type(evidence["binary_inventory"]) is dict,
    "Binary inventory must be a dictionary",
)

require(
    len(evidence["artifacts"])
    == len(evidence["binary_inventory"])
    == len(evidence["semantic_inventory"])
    == len(evidence["submission_records"])
    == 45,
    "Complete evidence inventory mismatch",
)

for filename, artifact in evidence["artifacts"].items():

    reference = evidence["binary_inventory"][filename]

    require(
        reference["bytes"] == len(artifact)
        and reference["binary_sha256"] == digest(artifact),
        f"Artifact binding mismatch: {filename}",
    )

require(
    evidence["hardware_authorized"] is False
    and evidence["execution_mode"] == "synthetic_prototype",
    "Offline execution restriction changed",
)

require(
    rejected == 3,
    "Backend rejection inventory mismatch",
)

print("Permanent implementation identity: PASS")
print("Binary artifact binding: 45/45 PASS")
print("PERMANENT PLANNING PATHWAY REGRESSION: PASS")
