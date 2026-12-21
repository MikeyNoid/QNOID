"""QNOID Scientific Verifier v0.2.2 automated tests."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "qnoid_science_verify_v022.py"

BUNDLES = {
    "005": {
        "plan": "experiment_005_plan_20261221T163244584214Z.json",
        "job": "experiment_005_job_20261221T163244584214Z.json",
        "results": "experiment_005_reconstructed_results.json",
        "raw": "experiment_005_recovered_raw.json"
    },
    "006": {
        "plan": "experiment_006_plan_20261221T171624254685Z.json",
        "job": "experiment_006_job_20261221T171624254685Z.json",
        "results": "experiment_006_results_20261221T171624254685Z.json"
    },
    "007": {
        "plan": "experiment_007_plan_20261221T174218577103Z.json",
        "job": "experiment_007_job_20261221T174218577103Z.json",
        "results": "experiment_007_results_20261221T174218577103Z.json"
    }
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(
        path.read_text(encoding="utf-8-sig")
    )


def save(path, data, rehash=True):
    path.write_text(
        json.dumps(data, indent=2),
        encoding="utf-8"
    )

    if rehash:
        path.with_suffix(".sha256").write_text(
            digest(path) + "\n",
            encoding="ascii"
        )


class EvidenceBundleTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.original_hashes = {}

        for bundle in BUNDLES.values():
            for filename in bundle.values():
                path = ROOT / filename

                for item in [
                    path, path.with_suffix(".sha256")
                ]:
                    cls.original_hashes[item] = digest(item)

        cls.original_hashes[VERIFIER] = digest(VERIFIER)

    @classmethod
    def tearDownClass(cls):
        for path, expected in cls.original_hashes.items():
            if digest(path) != expected:
                raise AssertionError(
                    f"Original file changed: {path.name}"
                )

        print("\nOriginal evidence and verifier preserved: PASS")

    def run_verifier(self, paths, omit_raw=False):

        command = [
            sys.executable, str(VERIFIER),
            "--plan", str(paths["plan"]),
            "--job", str(paths["job"]),
            "--results", str(paths["results"])
        ]

        if "raw" in paths and not omit_raw:
            command += ["--raw", str(paths["raw"])]

        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=60
        )

    def assert_valid(self, experiment):
        paths = {
            key: ROOT / name
            for key, name in BUNDLES[experiment].items()
        }

        result = self.run_verifier(paths)

        self.assertEqual(
            result.returncode, 0,
            result.stdout + result.stderr
        )

        self.assertIn(
            "ALL EVIDENCE BUNDLE CHECKS PASSED",
            result.stdout
        )

    def assert_rejected(self, result, message):

        output = result.stdout + result.stderr

        self.assertEqual(result.returncode, 1, output)

        self.assertIn("VERIFICATION FAILED:", output)
        self.assertIn(message.lower(), output.lower())

        self.assertNotIn(
            "ALL EVIDENCE BUNDLE CHECKS PASSED",
            output
        )

    def tamper(
        self, experiment, target, mutate, message,
        rehash=True, sync_plan=False,
        sync_sources=False
    ):

        with tempfile.TemporaryDirectory(
            prefix="qnoid-v022-test-"
        ) as directory:

            folder = Path(directory)
            paths = {}

            for key, name in BUNDLES[experiment].items():

                original = ROOT / name
                copied = folder / name

                shutil.copy2(original, copied)

                shutil.copy2(
                    original.with_suffix(".sha256"),
                    copied.with_suffix(".sha256")
                )

                paths[key] = copied

            data = load(paths[target])
            mutate(data)

            save(paths[target], data, rehash)

            if sync_plan:
                results = load(paths["results"])
                results["plan"] = load(paths["plan"])
                save(paths["results"], results)

            if sync_sources:
                results = load(paths["results"])

                results["source_fingerprints"] = {
                    paths[key].name: digest(paths[key])
                    for key in ["plan", "job", "raw"]
                }

                save(paths["results"], results)

            self.assert_rejected(
                self.run_verifier(paths), message
            )

    # Genuine evidence

    def test_01_valid_005(self):
        self.assert_valid("005")

    def test_02_valid_006(self):
        self.assert_valid("006")

    def test_03_valid_007(self):
        self.assert_valid("007")

    # Cryptographic integrity

    def test_04_plan_hash(self):
        self.tamper(
            "007", "plan",
            lambda d: d.update(seed=999),
            "SHA-256 mismatch", rehash=False
        )

    def test_05_job_hash(self):
        self.tamper(
            "007", "job",
            lambda d: d.update(job_id="modified"),
            "SHA-256 mismatch", rehash=False
        )

    def test_06_results_hash(self):
        self.tamper(
            "007", "results",
            lambda d: d.update(job_id="modified"),
            "SHA-256 mismatch", rehash=False
        )

    def test_07_raw_hash(self):
        self.tamper(
            "005", "raw",
            lambda d: d.update(job_id="modified"),
            "SHA-256 mismatch", rehash=False
        )

    # Cross-file consistency

    def test_08_job_id(self):
        self.tamper(
            "007", "job",
            lambda d: d.update(job_id="modified"),
            "Job ID mismatch"
        )

    def test_09_embedded_plan(self):
        self.tamper(
            "007", "results",
            lambda d: d["plan"].update(seed=999),
            "Embedded plan mismatch"
        )

    def test_10_plan_filename(self):
        self.tamper(
            "007", "job",
            lambda d: d.update(plan="incorrect.json"),
            "Job plan filename mismatch"
        )

    # Calibration and selection methodology

    def test_11_calibration_score(self):

        def mutate(d):
            d["eligible_calibrations"][0]["score"] += 0.1

        self.tamper(
            "007", "plan", mutate,
            "score", sync_plan=True
        )

    def test_12_best_selection(self):

        def mutate(d):
            g = d["groups"]
            g["best"], g["random"] = g["random"], g["best"]

        self.tamper(
            "007", "plan", mutate,
            "Selection replay mismatch",
            sync_plan=True
        )

    def test_13_worst_selection(self):

        def mutate(d):
            g = d["groups"]
            g["worst"], g["random"] = g["random"], g["worst"]

        self.tamper(
            "007", "plan", mutate,
            "Selection replay mismatch",
            sync_plan=True
        )

    def test_14_random_selection(self):

        def mutate(d):
            g = d["groups"]
            excluded = {
                tuple(sorted(r["pair"]))
                for r in g.values()
            }

            ranked = {}

            for row in sorted(
                d["eligible_calibrations"],
                key=lambda r: (r["score"], r["pair"])
            ):
                ranked.setdefault(
                    tuple(sorted(row["pair"])), row
                )

            g["random"] = next(
                row for key, row in ranked.items()
                if key not in excluded
            )

        self.tamper(
            "007", "plan", mutate,
            "Selection replay mismatch: random",
            sync_plan=True
        )

    # Circuit methodology

    def test_15_invalid_layout(self):

        def mutate(d):
            d["submission_order"][0]["layout"] = [999, 998]

        self.tamper(
            "007", "plan", mutate,
            "layout", sync_plan=True
        )

    def test_16_invalid_gate(self):

        def mutate(d):
            gate = d["submission_order"][0]["gates"][0]
            gate["gate"] = "invalid_gate"

        self.tamper(
            "007", "plan", mutate,
            "gate", sync_plan=True
        )

    def test_17_duplicate_assignment(self):

        def mutate(d):
            d["submission_order"][1] = (
                d["submission_order"][0]
            )

        self.tamper(
            "007", "plan", mutate,
            "Duplicate", sync_plan=True
        )

    # Scientific consistency

    def test_18_counts(self):

        def mutate(d):
            d["measurements"]["best"]["X"]["counts"]["00"] += 1

        self.tamper(
            "007", "results", mutate,
            "count"
        )

    def test_19_bitstrings(self):

        def mutate(d):
            bits = d["measurements"]["best"]["X"]["bitstrings"]
            bits[0] = "22"

        self.tamper(
            "007", "results", mutate,
            "bitstring"
        )

    def test_20_witness_score(self):

        def mutate(d):
            d["summary"]["best"]["score"] = 1.999

        self.tamper(
            "007", "results", mutate,
            "score"
        )

    def test_21_confidence_interval(self):

        def mutate(d):
            d["summary"]["best"]["lower_bound"] = 1.5

        self.tamper(
            "007", "results", mutate,
            "lower"
        )

    # Reconstruction consistency

    def test_22_source_fingerprint(self):

        def mutate(d):
            key = next(iter(d["source_fingerprints"]))
            d["source_fingerprints"][key] = "0" * 64

        self.tamper(
            "005", "results", mutate,
            "Reconstruction source fingerprints mismatch"
        )

    def test_23_reconstruction_job_id(self):
        self.tamper(
            "005", "raw",
            lambda d: d.update(job_id="modified"),
            "Reconstruction job ID mismatch",
            sync_sources=True
        )

    def test_24_circuit_index(self):

        def mutate(d):
            d["circuits"][0]["index"] = 99

        self.tamper(
            "005", "raw", mutate,
            "Reconstruction circuit index mismatch",
            sync_sources=True
        )

    def test_25_raw_counts(self):

        def mutate(d):
            d["circuits"][0]["counts"]["00"] += 1

        self.tamper(
            "005", "raw", mutate,
            "Reconstruction counts mismatch",
            sync_sources=True
        )

    def test_26_raw_bitstrings(self):

        def mutate(d):
            bits = d["circuits"][0]["bitstrings"]

            index = next(
                i for i, bit in enumerate(bits)
                if bit != bits[0]
            )

            bits[0], bits[index] = bits[index], bits[0]

        self.tamper(
            "005", "raw", mutate,
            "Reconstruction bitstring mismatch",
            sync_sources=True
        )

    def test_27_reconstruction_layout(self):

        def mutate(d):
            d["measurements"]["best"]["X"]["layout"] = [999, 998]

        self.tamper(
            "005", "results", mutate,
            "Reconstruction layout mismatch"
        )

    # Verification modes

    def test_28_missing_raw(self):

        paths = {
            key: ROOT / name
            for key, name in BUNDLES["005"].items()
        }

        self.assert_rejected(
            self.run_verifier(paths, omit_raw=True),
            "Unsupported standard version or missing --raw"
        )

    def test_29_inappropriate_raw(self):

        paths = {
            key: ROOT / name
            for key, name in BUNDLES["007"].items()
        }

        paths["raw"] = ROOT / BUNDLES["005"]["raw"]

        self.assert_rejected(
            self.run_verifier(paths),
            "Unsupported reconstructed execution version"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
