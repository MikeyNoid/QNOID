"""QNOID unified public scientific verifier.

Authenticates two fixed evidence packages and reconstructs
their scientific analysis from raw measurements.

Does not authenticate physical hardware origin.
Does not submit quantum jobs.
"""

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from collections import Counter
from fractions import Fraction

VERSION = "0.2.0"
HARDWARE_AUTHORIZED = False
PUBLICATION_AUTHORIZED = False

TRUSTED_PACKAGES = {
    "012": {
        "filename": "EXPERIMENT_012_PUBLIC_RESULTS.json",
        "public_sha256": "66f76d3a50145aa355ca5328146261011c1db2d6490c942c2ab281583c21098a",
        "provenance_sha256": "321708ffda657bf84592b23b347c1f4b503f383ec1588657e6ce69a70e50490f",
        "science_sha256": "6b48ca88154b075d7199b5dcc3a850c3789f6fec83ddb66f4a9b61a39886fae9",
        "original_sha256": "9ec52158e9556248a0cef91a0c32646a311d6bc7fe27049a7b7d3980e8f0a51f",
        "job_id": "dcmolq4f4m3s73cjig00",
        "report_sha256": None
    },
    "012-R1": {
        "filename": "EXPERIMENT_012_R1_PUBLIC_RESULTS.json",
        "public_sha256": "6d5c1dc4133f2408aabc0542ba0dfb2273ba8b82ad81bb24bf7df504c546341c",
        "provenance_sha256": "93770536096b2d266f7c624113871ce8a7b12264f3e37f904a5568aa1f06f1c7",
        "science_sha256": "b8073747d9094b44d62beb3bcaabbda092be6eb1c6f9c1692c04f56840e9b5f5",
        "original_sha256": "c09ea203d4ddbc187f4dec02edb87d8c887aee1511ed2e2a3b922d1601771198",
        "job_id": "dcmqupsf4m3s73cjm5r0",
        "report_sha256": "4082df25f954085ac96d5cb585bf020ea7ebd3cf615807d03ca302be6d8fc1f7"
    }
}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def unique_keys(pairs):

    result = {}

    for key, value in pairs:

        require(
            key not in result,
            "Duplicate JSON key"
        )

        result[key] = value

    return result

def decode(data):

    return json.loads(
        data,
        object_pairs_hook=unique_keys
    )

def canonical(value):

    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False
    ).encode("utf-8")

def authenticate(path, expected):

    require(
        re.fullmatch(r"[0-9a-f]{64}", expected),
        "Invalid trusted fingerprint"
    )

    data = path.read_bytes()

    require(
        sha(data) == expected,
        "Authentication failed: " + path.name
    )

    return data


def verify_public_evidence(directory, identifier):

    require(
        identifier in TRUSTED_PACKAGES,
        "Unknown evidence identifier"
    )

    pins = TRUSTED_PACKAGES[identifier]
    directory = Path(directory).resolve(strict=True)

    require(directory.is_dir(), "Invalid evidence directory")

    public_name = pins["filename"]
    provenance_name = "PUBLIC_EVIDENCE_PROVENANCE.json"

    expected = {
        public_name: pins["public_sha256"],
        provenance_name: pins["provenance_sha256"]
    }

    if pins["report_sha256"] is not None:
        expected["EXPERIMENT_012_R1_REPORT.md"] = (
            pins["report_sha256"]
        )

    expected_names = set(expected)

    expected_names.update(
        name + ".sha256" for name in expected
    )

    require(
        {p.name for p in directory.iterdir()}
        == expected_names,
        "Unexpected evidence inventory"
    )

    snapshots = {}

    for name, pin in expected.items():

        path = directory / name
        sidecar_path = directory / (name + ".sha256")

        require(
            path.is_file()
            and sidecar_path.is_file()
            and not path.is_symlink()
            and not sidecar_path.is_symlink()
            and path.resolve().parent == directory
            and sidecar_path.resolve().parent == directory,
            "Unsafe evidence path"
        )

        snapshots[name] = authenticate(path, pin)

        sidecar = (
            pin + "  " + name + "\n"
        ).encode("ascii")

        require(
            sidecar_path.read_bytes() == sidecar,
            "Fingerprint sidecar mismatch: " + name
        )

        snapshots[name + ".sha256"] = sidecar

    public = decode(snapshots[public_name])
    provenance = decode(snapshots[provenance_name])

    require(
        public["schema"]
            == "qnoid-public-scientific-results-v1"
        and provenance["schema"]
            == "qnoid-public-evidence-provenance-v1"
        and public["experiment"]
            == provenance["experiment"] == "012"
        and public["backend"]
            == provenance["backend"] == "ibm_fez",
        "Public evidence identity mismatch"
    )

    require(
        public.get("replication_identifier", "012")
            == identifier
        and provenance.get("replication_identifier", "012")
            == identifier,
        "Replication identity mismatch"
    )

    require(
        public["job_id"]
            == provenance["job_id"]
            == pins["job_id"],
        "IBM job identity mismatch"
    )

    require(
        public["original_results_sha256"]
            == provenance["original_results_sha256"]
            == pins["original_sha256"]
        and public["scientific_payload_sha256"]
            == provenance["scientific_payload_sha256"]
            == pins["science_sha256"],
        "Provenance cross-binding mismatch"
    )

    require(
        public["original_provenance_fingerprints"]
            == provenance["original_provenance_fingerprints"]
        and len(public["original_provenance_fingerprints"]) == 6,
        "Original provenance fingerprint mismatch"
    )

    require(
        all(
            isinstance(value, str)
            and re.fullmatch(r"[0-9a-f]{64}", value)
            for value in
            public["original_provenance_fingerprints"].values()
        ),
        "Invalid provenance fingerprint"
    )

    expected_payload = expected_names - {
        provenance_name,
        provenance_name + ".sha256"
    }

    require(
        set(provenance["files"]) == expected_payload,
        "Provenance inventory mismatch"
    )

    for name, record in provenance["files"].items():

        raw = snapshots[name]

        require(
            len(raw) == record["bytes"]
            and sha(raw) == record["sha256"],
            "Provenance file mismatch"
        )

    require(
        "instance" not in public
        and "instance" not in provenance
        and public["excluded_original_fields"] == ["instance"]
        and provenance["transformation"][
            "excluded_original_fields"
        ] == ["instance"]
        and provenance["publication_policy"][
            "ibm_job_id_retained"
        ] is True
        and provenance["publication_policy"][
            "ibm_instance_excluded"
        ] is True,
        "Provider identifier policy mismatch"
    )

    for raw in snapshots.values():

        require(
            b"crn:v1:" not in raw,
            "Restricted instance identifier detected"
        )

    science = public["results"]

    require(
        set(science) == {
            "circuit_count", "comparisons",
            "groups", "measurements",
            "random_mean", "total_shots"
        },
        "Unexpected scientific payload fields"
    )

    require(
        sha(canonical(science)) == pins["science_sha256"],
        "Scientific payload fingerprint mismatch"
    )

    print("Evidence identifier:", identifier)
    print("IBM backend:", public["backend"])
    print("IBM job ID:", public["job_id"])
    print("Public evidence files:",
          f"{len(snapshots)}/{len(expected_names)} MATCH")
    print("Scientific payload fingerprint: MATCH")

    return science, snapshots


def reconstruct_science(science):
    print("\n=== INDEPENDENT SCIENTIFIC RECONSTRUCTION ===")

    from scipy.stats import binom
    from scipy.optimize import brentq

    weights = {
        "ZZZ": Fraction(1, 2),
        "XXX": Fraction(1, 4),
        "XYY": Fraction(1, 4),
        "YXY": Fraction(1, 4),
        "YYX": Fraction(1, 4)
    }

    groups = {
        "best", "default", "native",
        "random01", "random02", "random03",
        "random04", "random05", "worst"
    }

    require(
        set(science["groups"]) == groups
        and science["circuit_count"] == 45
        and science["total_shots"] == 45000
        and len(science["measurements"]) == 45,
        "Scientific inventory mismatch"
    )

    alpha = 0.05 / 45

    def close(actual, expected, message):

        require(
            math.isfinite(float(actual))
            and math.isclose(
                float(actual),
                float(expected),
                rel_tol=0,
                abs_tol=1e-10
            ),
            message
        )

    def exact_interval(k, n):

        lower = (
            0.0 if k == 0 else
            brentq(
                lambda p:
                    binom.sf(k - 1, n, p) - alpha / 2,
                0.0,
                1.0,
                xtol=1e-14
            )
        )

        upper = (
            1.0 if k == n else
            brentq(
                lambda p:
                    binom.cdf(k, n, p) - alpha / 2,
                0.0,
                1.0,
                xtol=1e-14
            )
        )

        return lower, upper

    def success(setting, bits):

        if setting == "ZZZ":
            return bits in {"000", "111"}

        parity = bits.count("1") % 2

        if setting == "XXX":
            return parity == 0

        require(
            setting in {"XYY", "YXY", "YYX"},
            "Unknown measurement setting"
        )

        return parity == 1

    print("\n=== INDEPENDENT REFERENCE SELF-TESTS ===")

    checks = 0

    for setting in weights:

        outcomes = [
            format(number, "03b")
            for number in range(8)
        ]

        accepted = sum(
            success(setting, bits)
            for bits in outcomes
        )

        require(
            accepted == (2 if setting == "ZZZ" else 4),
            "Reference success-rule mismatch"
        )

        checks += 1

    for k in (0, 500, 1000):

        lower, upper = exact_interval(k, 1000)

        require(
            0 <= lower <= k / 1000 <= upper <= 1,
            "Interval boundary self-test failed"
        )

        if k == 0:
            require(lower == 0, "Zero boundary failed")

        if k == 1000:
            require(upper == 1, "Full boundary failed")

        checks += 1

    print("Independent reference self-tests:", checks)

    accumulators = {
        group: {
            "fidelity": Fraction(-1, 2),
            "lower": -0.5,
            "upper": -0.5,
            "variance": Fraction(0)
        }
        for group in groups
    }

    indices = set()
    coverage = set()
    total_shots = 0
    zero_entries = 0

    for row in science["measurements"]:

        group = row["group"]
        setting = row["setting"]
        index = row["submission_index"]

        require(
            group in groups
            and setting in weights
            and (group, setting) not in coverage,
            "Invalid group-setting coverage"
        )

        require(
            type(index) is int
            and 0 <= index < 45
            and index not in indices,
            "Invalid submission index"
        )

        coverage.add((group, setting))
        indices.add(index)

        bits = row["bitstrings"]
        counts = row["counts"]
        n = row["shots"]

        require(
            type(n) is int
            and n == 1000
            and len(bits) == n,
            "Shot count mismatch"
        )

        require(
            all(
                isinstance(bit, str)
                and re.fullmatch(r"[01]{3}", bit)
                for bit in bits
            ),
            "Invalid raw bitstring"
        )

        require(
            all(
                re.fullmatch(r"[01]{3}", key)
                and type(value) is int
                and value >= 0
                for key, value in counts.items()
            ),
            "Invalid reported counts"
        )

        zero_entries += sum(
            value == 0
            for value in counts.values()
        )

        require(
            dict(Counter(bits)) == {
                key: value
                for key, value in counts.items()
                if value != 0
            },
            "Reconstructed count mismatch"
        )

        k = sum(
            success(setting, bit)
            for bit in bits
        )

        require(
            k == row["successes"],
            "Measurement success count mismatch"
        )

        probability = Fraction(k, n)

        close(
            probability,
            row["success_probability"],
            "Success probability mismatch"
        )

        lower, upper = exact_interval(k, n)

        weight = weights[setting]

        acc = accumulators[group]

        acc["fidelity"] += weight * probability
        acc["lower"] += float(weight) * lower
        acc["upper"] += float(weight) * upper

        acc["variance"] += (
            weight ** 2
            * probability
            * (1 - probability)
            / (n - 1)
        )

        total_shots += n

    require(
        indices == set(range(45))
        and coverage == {
            (group, setting)
            for group in groups
            for setting in weights
        }
        and total_shots == 45000,
        "Incomplete measurement coverage"
    )

    print("Raw measurements: 45000/45000 MATCH")
    print("Reconstructed counts: 45/45 MATCH")
    print("Measurement success counts: 45/45 MATCH")
    print("Success probabilities: 45/45 MATCH")
    print("Group-setting coverage: 45/45 MATCH")
    print("Exact binomial intervals reconstructed: 45/45")
    print("Legitimate zero-count entries:", zero_entries)

    print("\n=== GROUP FIDELITY RECONSTRUCTION ===")

    certified = 0

    for group in sorted(groups):

        calculated = accumulators[group]
        reported = science["groups"][group]

        for field in (
            "fidelity",
            "lower",
            "upper",
            "variance"
        ):

            close(
                calculated[field],
                reported[field],
                "Group statistic mismatch: "
                + group + "/" + field
            )

        entangled = calculated["lower"] > 0.5

        require(
            reported["entanglement"] is entangled,
            "Entanglement decision mismatch"
        )

        certified += int(entangled)

        print(
            group,
            "| Fidelity:",
            f"{float(calculated['fidelity']):.6f}",
            "| Lower:",
            f"{calculated['lower']:.6f}",
            "| Upper:",
            f"{calculated['upper']:.6f}",
            "| Entanglement:",
            entangled
        )

    require(
        0 <= certified <= len(groups),
        "Invalid entanglement certification count"
    )

    print("Group fidelities: 9/9 MATCH")
    print("Group variance estimates: 9/9 MATCH")
    print("Group confidence intervals: 9/9 MATCH")
    print("Entanglement decisions: 9/9 MATCH")
    print(f"Groups meeting criterion: {certified}/9")

    print("\n=== RANDOM CONTROL MEAN ===")

    random_groups = [
        accumulators[f"random{i:02d}"]
        for i in range(1, 6)
    ]

    random_mean = {
        field: sum(
            group[field]
            for group in random_groups
        ) / 5
        for field in (
            "fidelity", "lower", "upper"
        )
    }

    for field, value in random_mean.items():

        close(
            value,
            science["random_mean"][field],
            "Random mean mismatch"
        )

    print("Random mean and bounds: 3/3 MATCH")

    print("\n=== STATISTICAL COMPARISONS ===")

    controls = {
        "best_vs_default": accumulators["default"],
        "best_vs_native": accumulators["native"],
        "best_vs_random_mean": random_mean,
        "best_vs_worst": accumulators["worst"]
    }

    require(
        set(science["comparisons"]) == set(controls),
        "Comparison inventory mismatch"
    )

    best = accumulators["best"]

    positive_count = 0
    negative_count = 0

    for name, control in controls.items():

        difference = (
            best["fidelity"] - control["fidelity"]
        )

        lower = best["lower"] - control["upper"]
        upper = best["upper"] - control["lower"]

        reported = science["comparisons"][name]

        for field, value in (
            ("difference", difference),
            ("lower", lower),
            ("upper", upper)
        ):

            close(
                value,
                reported[field],
                "Comparison mismatch: "
                + name + "/" + field
            )

        positive = lower > 0
        negative = upper < 0

        require(
            reported["positive"] is positive
            and reported["negative"] is negative,
            "Comparison decision mismatch"
        )

        positive_count += int(positive)
        negative_count += int(negative)

        print(
            name,
            "| Difference:",
            f"{float(difference):.6f}",
            "| Lower:", f"{lower:.6f}",
            "| Upper:", f"{upper:.6f}",
            "| Positive:", positive
        )

    require(
        positive_count + negative_count <= len(controls),
        "Invalid comparison decision totals"
    )

    print("Statistical comparisons: 4/4 MATCH")
    print("Comparison decisions: 8/8 MATCH")

    return {
        "shots": total_shots,
        "circuits": len(indices),
        "groups": len(groups),
        "certified": certified,
        "positive": positive_count,
        "negative": negative_count,
        "comparisons": len(controls),
        "zero_count_entries": zero_entries,
        "self_tests": checks
    }



def main():

    parser = argparse.ArgumentParser(
        description="QNOID unified public scientific verifier"
    )

    parser.add_argument(
        "evidence_directory",
        type=Path
    )

    parser.add_argument(
        "--experiment",
        required=True,
        choices=sorted(TRUSTED_PACKAGES)
    )

    parser.add_argument(
        "--version",
        action="version",
        version=VERSION
    )

    args = parser.parse_args()

    try:

        print("QNOID PUBLIC SCIENTIFIC VERIFIER", VERSION)

        science, snapshots = verify_public_evidence(
            args.evidence_directory,
            args.experiment
        )

        summary = reconstruct_science(science)

        directory = args.evidence_directory.resolve()

        require(
            {p.name for p in directory.iterdir()}
                == set(snapshots),
            "Evidence inventory changed during verification"
        )

        for name, raw in snapshots.items():

            require(
                (directory / name).read_bytes() == raw,
                "Evidence changed during verification"
            )

        print("\n=== PUBLIC VERIFICATION FINAL SUMMARY ===")
        print("Experiment:", args.experiment)
        print("Public evidence files:", len(snapshots))
        print("Raw measurements:", summary["shots"])
        print("Reconstructed circuits:", summary["circuits"])
        print("Verified groups:", summary["groups"])
        print("Groups meeting entanglement criterion:",
              f"{summary['certified']}/{summary['groups']}")
        print("Positive comparison intervals:",
              f"{summary['positive']}/{summary['comparisons']}")
        print("Negative comparison intervals:",
              summary["negative"])
        print("Hardware origin independently authenticated: NO")
        print("Hardware submission calls requested: 0")
        print("PUBLIC SCIENTIFIC VERIFICATION: PASS")

        return 0

    except Exception as exc:

        print(
            "PUBLIC SCIENTIFIC VERIFICATION: FAIL",
            file=sys.stderr
        )

        print(
            type(exc).__name__ + ": " + str(exc),
            file=sys.stderr
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())

