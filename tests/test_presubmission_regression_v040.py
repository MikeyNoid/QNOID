import ast
import hashlib
import copy
import inspect
import io
import tempfile
import contextlib
import runpy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

print("=== STEP 143A.3G.8E ===")

root = Path.cwd().resolve()

require(
    root == (Path.home() / "QNOID").resolve(),
    "Unexpected project directory",
)

test_path = root / "tests/test_planning_pathway_regression_v040.py"

test_hash = (
    "8b3de928564e47d10b8cd1b7e91bcaa168b1464cfa1ab880e5182480c635d0ee"
)

test_bytes = test_path.read_bytes()

require(
    digest(test_bytes) == test_hash,
    "Planning regression fingerprint mismatch",
)

nodes = [
    node for node in ast.parse(
        test_bytes.decode("utf-8")
    ).body
    if isinstance(node, ast.Assign)
    and len(node.targets) == 1
    and isinstance(node.targets[0], ast.Name)
    and node.targets[0].id == "pins"
]

require(len(nodes) == 1, "Historical inventory mismatch")

pins = ast.literal_eval(nodes[0].value)

require(
    type(pins) is dict and len(pins) == 19,
    "Unexpected historical inventory",
)

pins.update({
    "smartselect_v040_planning_pathway.py":
        "a2aba6f28b1eaa6479d7fbfffc67705bbf0816f2fb5d2c3b99e6a36f8e8ed49f",
    "tests/test_planning_pathway_regression_v040.py":
        test_hash,
    "smartselect_v040_evidence_authorization.py":
        "a5c26a7d6af928573ea08932c04bd732c5248273a62919f3cf6661e9ae9ca164",
    "smartselect_v040_evidence_storage.py":
        "913a0179359e52e5228142cb2378ae19ebef1f4859bff1ec72e9190857ed0927",
    "tests/test_evidence_storage_regression_v040.py":
        "de81985dcbc4281a82039e46a27e12a3e353bd05f4a0b57260225b61bbda9042",
    "smartselect_v040_hardware_preview.py":
        "acc0309b4a631470ab95aa27a1566e1407c28a448574f5c936916166ab479444",
    "smartselect_v040_hardware_descriptor.py":
        "0308f6764980a7397f06ae378f4e4b9ccedeb30c95b02353fdbf15a5a5ce18fc",
    "smartselect_v040_hardware_evidence.py":
        "dfbb98b968fc38c2c17c2ac452dee69bab010e625c14115b3c77eaa380c2c1d1",
    "smartselect_v040_submission_state.py":
        "61116ee3189edc45b7385349f6b0e5f6ca4673a613ec56214bcade2694eb4493",
    "smartselect_v040_presubmission.py":
        "7d2f351d2f3657028d8d6a8390dd88b0647e74d38d92f9dcef638a709575c8d0",
})

require(len(pins) == 29, "Expanded inventory mismatch")

protected = {}

for name, expected in pins.items():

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

    compile(payload, str(path), "exec")

    protected[path] = payload
    protected[sidecar] = sidecar_payload

require(len(protected) == 58, "Protected inventory mismatch")

print("Permanent dependencies: 58/58 MATCH")
print("Permanent source compilation: 29/29 PASS")

import smartselect_v040_storage as storage
import smartselect_v040_presubmission as pre
import smartselect_v040_hardware_evidence as evidence
import smartselect_v040_hardware_descriptor as descriptor
import smartselect_v040_submission_state as state
import smartselect_v040_scientific_planning as science
import smartselect_v040_plan as planner

from qiskit.providers.fake_provider import GenericBackendV2
from qiskit_ibm_runtime.ibm_backend import IBMBackend

canonical = storage.canonical_json

software = {
    path.relative_to(root).as_posix(): digest(payload)
    for path, payload in protected.items()
}

rejected = []

def reject(label, action):

    try:

        action()

    except RuntimeError:

        rejected.append(label)
        print("REJECTED:", label)

    else:

        raise RuntimeError(
            f"Unexpected acceptance: {label}"
        )

try:

    print("\n=== IBM BACKEND ATTRIBUTE INSPECTION ===")

    init_source = inspect.getsource(
        IBMBackend.__init__
    )

    mock_assignments = [
        line.strip()
        for line in init_source.splitlines()
        if "mock" in line.lower()
    ]

    for line in mock_assignments:
        print(line)

    mock_attribute_confirmed = any(
        isinstance(node, ast.Attribute)
        and isinstance(node.ctx, ast.Store)
        and node.attr == "_is_mock"
        for node in ast.walk(
            ast.parse(
                inspect.cleandoc(init_source)
                if False else
                __import__("textwrap").dedent(init_source)
            )
        )
    )

    print(
        "SDK _is_mock assignment:",
        "CONFIRMED" if mock_attribute_confirmed
        else "NOT CONFIRMED",
    )

    print("\n=== OFFLINE CALIBRATION REFRESH FIXTURE ===")

    coupling = [
        edge
        for index in range(19)
        for edge in (
            [index, index + 1],
            [index + 1, index],
        )
    ]

    generic = GenericBackendV2(
        num_qubits=20,
        basis_gates=["id", "rz", "sx", "x", "cz"],
        coupling_map=coupling,
        seed=5012,
        noise_info=True,
    )

    class OfflineBackend:

        def __init__(self):

            self.name = "ibm_fez"
            self._is_mock = False
            self.simulator = False
            self.available = True
            self.events = []

        def configuration(self):

            return SimpleNamespace(
                simulator=self.simulator
            )

        def properties(self, refresh=False):

            self.events.append(
                ("properties", refresh)
            )

            return (
                object() if self.available
                else None
            )

        def _convert_to_target(self, refresh=False):

            self.events.append(
                ("target_rebuild", refresh)
            )

        @property
        def target(self):

            self.events.append(
                ("target_access", True)
            )

            return generic.target

    require(
        pre.IBMBackend is IBMBackend,
        "Original IBM backend binding mismatch",
    )

    reject(
        "artificial backend outside test patch",
        lambda: pre.refresh_calibration(
            OfflineBackend()
        ),
    )

    with patch.object(
        pre, "IBMBackend", OfflineBackend
    ):

        artificial = OfflineBackend()

        refreshed = pre.refresh_calibration(
            artificial
        )

        expected = science.extract_calibrations(
            generic.target
        )

        require(
            refreshed["sha256"]
            == expected["sha256"],
            "Refreshed fixture fingerprint mismatch",
        )

        require(
            artificial.events == [
                ("properties", True),
                ("target_rebuild", True),
                ("target_access", True),
            ],
            "Calibration refresh sequence mismatch",
        )

        print("Calibration refresh sequence: PASS")
        print("Refreshed target fingerprint: MATCH")

        for field, value in (
            ("name", "ibm_kingston"),
            ("_is_mock", True),
            ("_is_mock", None),
            ("simulator", True),
            ("available", False),
        ):

            invalid = OfflineBackend()

            setattr(invalid, field, value)

            reject(
                "invalid refresh fixture " + field,
                lambda: pre.refresh_calibration(
                    invalid
                ),
            )

            require(
                not any(
                    event[0] == "target_rebuild"
                    for event in invalid.events
                ),
                "Invalid calibration rebuilt target",
            )

    require(
        pre.IBMBackend is IBMBackend,
        "Original IBM backend binding not restored",
    )

    print("Original IBM backend binding: RESTORED")
    print("Hardware provenance: NOT CLAIMED")

    print("\n=== GENERATE OFFLINE EVIDENCE FIXTURE ===")

    output = io.StringIO()

    with contextlib.redirect_stdout(output):

        namespace = runpy.run_path(
            str(test_path),
            run_name="__main__",
        )

    require(
        "PERMANENT PLANNING PATHWAY REGRESSION: PASS"
        in output.getvalue(),
        "Planning regression failed",
    )

    synthetic = namespace["evidence"]

    fixture = copy.deepcopy(synthetic)

    fixture.update({
        "schema": "qnoid-hardware-preview-evidence-v1",
        "execution_mode": "hardware_preview",
        "backend": "ibm_fez",
        "test_fixture": True,
    })

    print("Offline circuit fixture: 45/45")

    def create_bundle(base, item):

        base.mkdir()

        directory = base / "evidence"
        trust_path = base / "TRUST.json"

        payloads, trusted = evidence.prepare_bundle(
            item, software
        )

        desc_hash = digest(
            payloads["descriptor.json"]
        )

        reference = evidence.make_trust_reference(
            trusted, desc_hash
        )

        evidence.write_bundle(
            directory, payloads
        )

        trust_hash = evidence.write_trust_reference(
            trust_path, reference
        )

        return directory, trust_path, trust_hash

    print("\n=== INTEGRATED PREVIEW LOADER REGRESSION ===")

    with tempfile.TemporaryDirectory(
        prefix="qnoid_preview_regression_"
    ) as temporary:

        base = Path(temporary).resolve()

        directory, trust_path, trust_hash = (
            create_bundle(base / "marked", fixture)
        )

        def load(
            expected_trust=trust_hash,
            expected_software=software,
        ):

            return pre.load_verified_preview(
                directory,
                trust_path,
                expected_trust,
                root,
                expected_software,
            )

        reject(
            "marked artificial preview",
            load,
        )

        original_boundary = (
            state.validate_preview_boundary
        )

        def test_only_boundary(plan):

            require(
                plan.get("test_fixture") is True,
                "Expected artificial fixture",
            )

            checked = copy.deepcopy(plan)
            del checked["test_fixture"]

            original_boundary(checked)

        # Test the positive loader path without removing
        # the fixture marker from stored evidence.
        # This temporary patch is never used for submission.

        with patch.object(
            state,
            "validate_preview_boundary",
            test_only_boundary,
        ):

            loaded = load()

            require(
                loaded["plan"]["test_fixture"] is True
                and loaded["hardware_authorized"] is False
                and len(loaded["circuits"]) == 45
                and loaded["verified_software_files"] == 58,
                "Integrated loader result mismatch",
            )

            require(
                loaded["trust_sha256"] == trust_hash,
                "Loaded trust fingerprint mismatch",
            )

            require(
                descriptor.validate_descriptor(
                    loaded["descriptor"]
                ) == loaded["descriptor_sha256"],
                "Loaded descriptor mismatch",
            )

            for index, circuit in enumerate(
                loaded["circuits"]
            ):

                require(
                    planner.semantic_fingerprint(circuit)
                    == loaded["plan"]["semantic_inventory"][
                        index
                    ]["semantic_sha256"],
                    "Loaded circuit semantic mismatch",
                )

            print("Integrated evidence loader: PASS")
            print("Restored circuit semantics: 45/45")
            print("Actual software verification: 58/58")

            reject(
                "incorrect external trust fingerprint",
                lambda: load(expected_trust="0" * 64),
            )

            changed_software = dict(software)
            first_name = next(iter(changed_software))
            changed_software[first_name] = "0" * 64

            reject(
                "unexpected software inventory",
                lambda: load(
                    expected_software=changed_software
                ),
            )

            for filename in (
                "plan.json",
                "descriptor.json",
                "software.json",
                "circuit_000.qpy",
                "circuit_044.qpy",
            ):

                path = directory / filename
                original = path.read_bytes()

                try:

                    path.write_bytes(original + b"x")

                    reject(
                        "altered " + filename,
                        load,
                    )

                finally:

                    path.write_bytes(original)

            path = directory / "COMPLETE.json"
            original = path.read_bytes()

            try:

                path.unlink()

                reject(
                    "missing completion marker",
                    load,
                )

            finally:

                path.write_bytes(original)

            require(
                len(load()["circuits"]) == 45,
                "Restored bundle rejected",
            )

            print("Restored complete bundle: PASS")

        require(
            state.validate_preview_boundary
            is original_boundary,
            "Original preview boundary not restored",
        )

        reject(
            "artificial preview after test patch",
            load,
        )

        print("Original preview boundary: RESTORED")

    require(
        not Path(temporary).exists(),
        "Temporary fixture cleanup failed",
    )

    require(
        len(rejected) == 16,
        f"Rejection inventory mismatch: {len(rejected)}",
    )

    print("Temporary fixture cleanup: PASS")

finally:

    for path, original in protected.items():

        require(
            path.read_bytes() == original,
            f"Protected dependency changed: {path.name}",
        )

print("\n=== STEP 143A.3G.8E FINAL SUMMARY ===")
print("Permanent source fingerprints: 29/29 MATCH")
print("Permanent sidecars: 29/29 MATCH")
print("Permanent source compilation: 29/29 PASS")
print(
    "SDK _is_mock assignment:",
    "CONFIRMED" if mock_attribute_confirmed
    else "NOT CONFIRMED",
)
print("Offline calibration refresh sequence: PASS")
print("Refreshed target fingerprint: MATCH")
print("Integrated preview loader regression: PASS")
print("Restored circuit semantics: 45/45")
print("Actual software verification: 58/58")
print("Combined rejection tests: 16/16 PASS")
print("Original backend binding: RESTORED")
print("Original preview boundary: RESTORED")
print("Artificial fixture rejection: PASS")
print("Temporary fixture cleanup: PASS")
print("Protected dependencies: 58/58 UNCHANGED")
print("PowerShell history dependency: NONE")
print("Prepared PowerShell variable dependency: NONE")
print("Permanent files created: 0")
print("Live calibration refresh: NOT EXERCISED")
print("Hardware provenance: NOT CLAIMED")
print("Hardware authorization: NOT GRANTED")
print("IBM service instances created: 0")
print("Credentials requested: 0")
print("Hardware jobs submitted: 0")
print("\nINTEGRATED PRE-SUBMISSION REGRESSION: PASS")
