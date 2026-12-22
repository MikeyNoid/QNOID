from pathlib import Path
import hashlib
import json
import re
import zipfile

root = Path.cwd()

archive = (
    Path.home() / "Downloads" / "QNOID-main (15).zip"
)

path = root / "qnoid_statistical_report_v010.json"

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def validate_metadata(report, root, trusted):

    expected_software = {
        "software": "QNOID Statistical Analysis Tool",
        "version": "0.1.0",
        "python_version": (
            "3.14.11 (tags/v3.14.11:28de0e3, "
            "Dec  8 2026, 12:52:58) "
            "[MSC v.1944 64 bit (AMD64)]"
        ),
        "scipy_version": "1.18.1",
        "analysis_software_sha256":
            "b3f400093169f276d5648dec54ef2475d7d8627f2241ab11ddac3a2a82b61c09",
        "verifier_sha256":
            "56ec36315bfaf0ab7691c521c636d77e5d05fed899e27563377fc8196f894aa4"
    }

    for field, expected in expected_software.items():
        require(
            report[field] == expected,
            "Software metadata mismatch: " + field
        )

    print("SOFTWARE METADATA: PASS 6/6")

    software_files = {
        "qnoid_statistics_v010.py":
            "analysis_software_sha256",
        "qnoid_science_verify_v030.py":
            "verifier_sha256"
    }

    for filename, field in software_files.items():
        local = (root / filename).read_bytes()

        require(
            digest(local) == report[field]
            and local == trusted[filename],
            "Software fingerprint mismatch: " + filename
        )

    print("SOFTWARE FILE FINGERPRINTS: PASS 2/2")

    methodology = {
        "alpha": 0.05,
        "analysis_type": "retrospective",
        "confidence_intervals": "unadjusted",
        "confidence_level": 0.95,
        "correction_families": "default and random separately",
        "multiple_comparisons": "Holm",
        "test": "two-sided approximate normal test"
    }

    require(
        report["methodology"] == methodology,
        "Methodology metadata mismatch"
    )

    print("METHODOLOGY METADATA: PASS 7/7")

    limitations = [
        "Assumes independent measurement sampling.",
        "Normal approximation may be imperfect near boundaries.",
        "Hardware drift and measurement dependence are not modelled.",
        "Repeated calibration conditions limit generalisability.",
        "Random mean applies only to the sampled control pairs.",
        "Analysis choices were retrospective, not preregistered.",
        "Local verification does not authenticate IBM provenance.",
        "No correction jointly across both comparison families."
    ]

    require(
        report["limitations"] == limitations,
        "Scientific limitations mismatch"
    )

    print("SCIENTIFIC LIMITATIONS: PASS 8/8")

    timestamps = {
        "005": "20261221T163244584214Z",
        "006": "20261221T171624254685Z",
        "007": "20261221T174218577103Z",
        "008": "20261221T205516013159Z",
        "009": "20261221T212325500377Z"
    }

    jobs = {
        "005": "dckl9bm3bgfs73dqj2qg",
        "006": "dckltqhkg2os73emj2qg",
        "007": "dckm9ve3bgfs73dqki90",
        "008": "dckp4dhkg2os73emn4h0",
        "009": "dckphjss3rfc73bcl510"
    }

    evidence_map = {
        entry["experiment"]: entry
        for entry in report["evidence"]
    }

    experiment_map = {
        entry["experiment"]: entry
        for entry in report["experiments"]
    }

    require(
        len(report["evidence"]) == len(evidence_map) == 5
        and set(evidence_map) == set(timestamps),
        "Evidence identity mismatch"
    )

    require(
        len(report["experiments"]) == len(experiment_map) == 5
        and set(experiment_map) == set(timestamps),
        "Experiment identity mismatch"
    )

    verified = 0
    seen = set()

    for exp, timestamp in timestamps.items():

        prefix = f"experiment_{exp}"

        plan_name = f"{prefix}_plan_{timestamp}.json"
        job_name = f"{prefix}_job_{timestamp}.json"

        results_name = (
            f"{prefix}_reconstructed_results.json"
            if exp == "005"
            else f"{prefix}_results_{timestamp}.json"
        )

        expected_files = {
            plan_name,
            job_name,
            results_name
        }

        if exp == "005":
            expected_files.add(
                "experiment_005_recovered_raw.json"
            )

        evidence = evidence_map[exp]
        experiment = experiment_map[exp]

        require(
            set(evidence) == {
                "experiment",
                "scientific_verification",
                "sha256"
            },
            "Unexpected evidence fields: " + exp
        )

        require(
            evidence["scientific_verification"] is True,
            "Invalid scientific verification status: " + exp
        )

        require(
            isinstance(evidence["sha256"], dict)
            and set(evidence["sha256"]) == expected_files,
            "Evidence membership mismatch: " + exp
        )

        for filename, fingerprint in evidence["sha256"].items():

            require(
                filename not in seen,
                "Duplicate evidence filename"
            )

            seen.add(filename)

            require(
                isinstance(fingerprint, str)
                and re.fullmatch(r"[0-9a-f]{64}", fingerprint)
                is not None,
                "Invalid evidence fingerprint format"
            )

            require(
                filename in trusted,
                "Evidence missing from trusted checkpoint"
            )

            local = (root / filename).read_bytes()

            require(
                local == trusted[filename]
                and digest(local) == fingerprint,
                "Evidence fingerprint mismatch: " + filename
            )

            verified += 1

        plan = json.loads(trusted[plan_name])
        job = json.loads(trusted[job_name])
        results = json.loads(trusted[results_name])

        backend = (
            "ibm_fez" if exp in ("005", "006")
            else "ibm_kingston"
        )

        require(
            experiment["backend"] == backend
            and plan["backend"] == backend,
            "Backend identity mismatch: " + exp
        )

        require(
            plan["experiment"] == exp,
            "Plan experiment identity mismatch: " + exp
        )

        require(
            experiment["job_id"] == jobs[exp]
            and job["job_id"] == jobs[exp]
            and results["job_id"] == jobs[exp],
            "Hardware job identity mismatch: " + exp
        )

        require(
            job["plan"] == plan_name,
            "Job plan reference mismatch: " + exp
        )

        print(
            "EXP", exp,
            "| EVIDENCE:", len(expected_files),
            "| METADATA: PASS"
        )

    require(
        verified == 16 and len(seen) == 16,
        "Unexpected evidence total"
    )

    print("EXACT EVIDENCE MEMBERSHIP: PASS 16/16")
    print("HARDWARE JOB IDENTITIES: PASS 5/5")
    print("PROCESSOR IDENTITIES: PASS 5/5")
    print("SCIENTIFIC VERIFICATION FLAGS: PASS 5/5")

archive_bytes = archive.read_bytes()

require(
    digest(archive_bytes) ==
    "3eafcc6266df37f33d333822286b67f65e1d07ab508b75e1d297f717539dfd4d",
    "Archive fingerprint mismatch"
)

original = path.read_bytes()

require(
    digest(original) ==
    "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904",
    "Report fingerprint mismatch"
)

print("ARCHIVE FINGERPRINT: PASS")
print("REPORT FINGERPRINT: PASS")

import io

trusted = {}

with zipfile.ZipFile(io.BytesIO(archive_bytes)) as z:
    for entry in z.infolist():
        if entry.is_dir():
            continue

        require(
            entry.filename.startswith("QNOID-main/"),
            "Unexpected archive structure"
        )

        filename = entry.filename.removeprefix("QNOID-main/")

        require(
            filename not in trusted,
            "Duplicate archive entry"
        )

        trusted[filename] = z.read(entry)

require(
    len(trusted) == 89,
    "Unexpected archive inventory"
)

report = json.loads(original)

print("\n=== STRICT METADATA VALIDATION ===")

validate_metadata(report, root, trusted)

require(
    path.read_bytes() == original,
    "Original report changed"
)

require(
    archive.read_bytes() == archive_bytes,
    "Trusted archive changed"
)

print("\n=== STEP 140D.2B FINAL SUMMARY ===")
print("SOFTWARE METADATA VERIFIED: 6/6")
print("SOFTWARE FINGERPRINTS VERIFIED: 2/2")
print("METHODOLOGY FIELDS VERIFIED: 7/7")
print("SCIENTIFIC LIMITATIONS VERIFIED: 8/8")
print("EXACT EVIDENCE MEMBERSHIP VERIFIED: 16/16")
print("HARDWARE JOB IDENTITIES VERIFIED: 5/5")
print("ORIGINAL REPORT UNCHANGED: True")
print("TRUSTED ARCHIVE UNCHANGED: True")
print("FILES MODIFIED: 0")
print("IBM HARDWARE JOBS SUBMITTED: 0")
print("STRICT METADATA VALIDATION: PASS")