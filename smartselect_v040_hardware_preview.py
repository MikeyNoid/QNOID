"""SmartSelect v0.4.0 hardware planning preview.

Planning only. No hardware submission or authorization.
"""

import hashlib
import io

from qiskit import qpy
from qiskit_ibm_runtime.ibm_backend import IBMBackend

import smartselect_v040_core as ss
import smartselect_v040_storage as storage
import smartselect_v040_plan as planner
import smartselect_v040_scientific_planning as science
import smartselect_v040_compatibility as compatibility

from smartselect_v040_core import require

canonical = storage.canonical_json

def digest(payload):
    return hashlib.sha256(payload).hexdigest()

def construct_hardware_preview(backend):

    require(
        type(backend) is IBMBackend,
        "Only an exact IBMBackend is permitted",
    )

    require(
        type(backend.name) is str
        and backend.name == "ibm_fez",
        "Unexpected hardware backend",
    )

    calibration = science.extract_calibrations(
        backend.target
    )

    require(
        digest(canonical(calibration["snapshot"]))
        == calibration["sha256"],
        "Calibration fingerprint mismatch",
    )

    ranks = ss.rank_chains(
        calibration["readout"],
        calibration["directional_cz"],
    )

    require(
        len(ranks) >= 9,
        "Insufficient eligible chains",
    )

    default_discovery = science.compile_setting(
        backend, "ZZZ", 1
    )

    native_discovery = science.compile_setting(
        backend, "ZZZ", 3
    )

    default = list(
        ss.initial_mapping(default_discovery)
    )

    native = list(
        ss.initial_mapping(native_discovery)
    )

    groups, overlaps, excluded = science.select_groups(
        ranks, default, native, 5012
    )

    require(
        set(groups) == set(science.GROUPS),
        "Comparison group inventory mismatch",
    )

    random_keys = {
        science.canonical(
            groups[f"random_{i:02d}"]
        )
        for i in range(1, 6)
    }

    require(
        len(random_keys) == 5
        and not random_keys.intersection(excluded),
        "Random comparison selection mismatch",
    )

    entries = []
    preparation_signatures = {}

    for group in science.GROUPS:

        selected = list(groups[group])
        level = 3 if group == "native" else 1

        for setting in science.SETTINGS:

            circuit = science.compile_setting(
                backend,
                setting,
                level,
                selected=selected,
            )

            require(
                list(ss.initial_mapping(circuit))
                == selected,
                f"Initial layout mismatch: {group}/{setting}",
            )

            require(
                list(ss.final_mapping(circuit))
                == selected,
                f"Final layout mismatch: {group}/{setting}",
            )

            ss.validate_preparation_and_locality(
                circuit,
                backend.target,
                selected,
            )

            ss.validate_guarded_circuit(
                circuit,
                backend.target,
                selected,
                setting,
            )

            ss.validate_measurement_observables(
                circuit,
                backend.target,
                selected,
                setting,
            )

            signature = ss.preparation_signature(
                circuit
            )

            if group not in preparation_signatures:

                preparation_signatures[group] = signature

            else:

                require(
                    ss.signatures_match(
                        preparation_signatures[group],
                        signature,
                    ),
                    f"Preparation signature mismatch: {group}/{setting}",
                )

            evidence = science.actual_calibration_evidence(
                circuit, calibration
            )

            record = {
                "group": group,
                "setting": setting,
                "selected": selected,
                "optimization_level": level,
                "calibration_sha256":
                    calibration["sha256"],
                "actual_calibrations": evidence,
            }

            entries.append((record, circuit))

            print(f"COMPILED: {group}/{setting}")

    require(
        len(entries) == 45,
        "Compiled circuit inventory mismatch",
    )

    ordered = science.build_submission_order(
        entries, 15012
    )

    records = [
        record for record, circuit in ordered
    ]

    submission_hash = science.submission_fingerprint(
        ordered
    )

    require(
        digest(canonical(records)) == submission_hash,
        "Submission fingerprint mismatch",
    )

    artifacts = {}
    semantic_inventory = []
    binary_inventory = {}

    for index, (record, circuit) in enumerate(ordered):

        require(
            record["submission_index"] == index,
            "Submission index mismatch",
        )

        filename = f"circuit_{index:03d}.qpy"

        semantic_hash = planner.semantic_fingerprint(
            circuit
        )

        payload = planner.serialize(circuit)

        require(
            type(payload) is bytes
            and 0 < len(payload) <= 16 * 1024 * 1024,
            "Invalid artifact size",
        )

        binary_hash = digest(payload)

        restored = qpy.load(io.BytesIO(payload))

        require(
            len(restored) == 1,
            "Restored circuit inventory mismatch",
        )

        restored = restored[0]

        require(
            planner.semantic_fingerprint(restored)
            == semantic_hash,
            f"Restored semantic mismatch: {index}",
        )

        require(
            list(ss.initial_mapping(restored))
            == record["selected"]
            and list(ss.final_mapping(restored))
            == record["selected"],
            f"Restored layout mismatch: {index}",
        )

        ss.validate_guarded_circuit(
            restored,
            backend.target,
            record["selected"],
            record["setting"],
        )

        ss.validate_measurement_observables(
            restored,
            backend.target,
            record["selected"],
            record["setting"],
        )

        require(
            science.actual_calibration_evidence(
                restored, calibration
            ) == record["actual_calibrations"],
            f"Restored calibration mismatch: {index}",
        )

        artifacts[filename] = payload

        semantic_inventory.append({
            "index": index,
            "group": record["group"],
            "setting": record["setting"],
            "submission_record_sha256":
                digest(canonical(record)),
            "semantic_sha256": semantic_hash,
        })

        binary_inventory[filename] = {
            "bytes": len(payload),
            "binary_sha256": binary_hash,
        }

        print(f"ROUNDTRIP PASS: {filename}")

    require(
        len(artifacts)
        == len(semantic_inventory)
        == len(binary_inventory)
        == 45,
        "Artifact inventory mismatch",
    )

    total_bytes = sum(
        len(payload)
        for payload in artifacts.values()
    )

    require(
        total_bytes <= 64 * 1024 * 1024,
        "Artifact inventory exceeds storage boundary",
    )

    original_records = canonical(records)

    adapted = compatibility.adapt_submission_records(
        records, submission_hash
    )

    require(
        len(adapted) == 45
        and canonical(records) == original_records,
        "Submission compatibility mismatch",
    )

    final_calibration = science.extract_calibrations(
        backend.target
    )

    require(
        final_calibration["sha256"]
        == calibration["sha256"],
        "Calibration changed during planning",
    )

    return {
        "schema":
            "qnoid-hardware-preview-evidence-v1",
        "experiment": "012",
        "execution_mode": "hardware_preview",
        "backend": backend.name,
        "hardware_authorized": False,
        "calibration_snapshot":
            calibration["snapshot"],
        "calibration_sha256":
            calibration["sha256"],
        "ranked_chain_count": len(ranks),
        "groups": groups,
        "named_group_overlaps": overlaps,
        "submission_records": records,
        "submission_sha256": submission_hash,
        "semantic_inventory": semantic_inventory,
        "semantic_inventory_sha256":
            digest(canonical(semantic_inventory)),
        "binary_inventory": binary_inventory,
        "binary_inventory_sha256":
            digest(canonical(binary_inventory)),
        "artifacts": artifacts,
        "total_artifact_bytes": total_bytes,
        "circuit_count": 45,
        "shots_per_circuit": 1000,
        "total_planned_shots": 45000,
    }
