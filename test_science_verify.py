"""QNOID Scientific Verifier automated tests v0.1.0."""

import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERIFIER = ROOT / "qnoid_science_verify.py"

EXP005 = ROOT / "experiment_005_reconstructed_results.json"
EXP006 = ROOT / "experiment_006_results_20261221T171624254685Z.json"
EXP007 = ROOT / "experiment_007_results_20261221T174218577103Z.json"


class ScientificVerifierTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.original = json.loads(
            EXP007.read_text(encoding="utf-8-sig")
        )
        cls.original_hash = (
            EXP007.with_suffix(".sha256")
            .read_text().split()[0]
        )

    def run_verifier(self, path):
        return subprocess.run(
            [sys.executable, str(VERIFIER), str(path)],
            capture_output=True,
            text=True,
            timeout=60
        )

    def assert_valid(self, path):
        result = self.run_verifier(path)
        self.assertEqual(
            result.returncode, 0,
            result.stdout + result.stderr
        )
        self.assertIn(
            "ALL SCIENTIFIC CHECKS PASSED",
            result.stdout
        )

    def assert_rejected(self, result, message):
        self.assertEqual(
            result.returncode, 1,
            result.stdout + result.stderr
        )
        self.assertIn(
            "VERIFICATION FAILED:",
            result.stdout
        )
        self.assertIn(message, result.stdout)

    def assert_tampered(self, mutate, message,
                        regenerate_hash=True):

        with tempfile.TemporaryDirectory(
            prefix="qnoid-test-"
        ) as directory:

            path = Path(directory) / "test_results.json"
            data = copy.deepcopy(self.original)

            mutate(data)

            path.write_text(
                json.dumps(data, indent=2),
                encoding="utf-8"
            )

            digest = (
                hashlib.sha256(path.read_bytes()).hexdigest()
                if regenerate_hash
                else self.original_hash
            )

            path.with_suffix(".sha256").write_text(
                digest + "\n", encoding="ascii"
            )

            self.assert_rejected(
                self.run_verifier(path), message
            )

    def test_01_valid_experiment_005(self):
        self.assert_valid(EXP005)

    def test_02_valid_experiment_006(self):
        self.assert_valid(EXP006)

    def test_03_valid_experiment_007(self):
        self.assert_valid(EXP007)

    def test_04_original_hash_tampering(self):
        self.assert_tampered(
            lambda d: d["summary"]["best"].update(
                score=1.990
            ),
            "SHA-256 mismatch",
            regenerate_hash=False
        )

    def test_05_regenerated_hash_score_tampering(self):
        self.assert_tampered(
            lambda d: d["summary"]["best"].update(
                score=1.990
            ),
            "Score mismatch"
        )

    def test_06_lower_confidence_bound(self):
        self.assert_tampered(
            lambda d: d["summary"]["best"].update(
                lower_bound=1.500
            ),
            "Lower confidence bound mismatch"
        )

    def test_07_upper_confidence_bound(self):
        self.assert_tampered(
            lambda d: d["summary"]["best"].update(
                upper_bound=1.999
            ),
            "Upper confidence bound mismatch"
        )

    def test_08_witness_classification(self):
        self.assert_tampered(
            lambda d: d["summary"]["best"].update(
                witness_positive=False
            ),
            "Witness classification mismatch"
        )

    def test_09_modified_counts(self):
        def mutate(d):
            counts = d["measurements"]["best"]["X"]["counts"]
            counts["00"] = counts.get("00", 0) + 1

        self.assert_tampered(
            mutate, "Bitstring/count mismatch"
        )

    def test_10_modified_bitstrings(self):
        def mutate(d):
            bits = d["measurements"]["best"]["X"]["bitstrings"]
            bits[0] = "01" if bits[0] == "00" else "00"

        self.assert_tampered(
            mutate, "Bitstring/count mismatch"
        )

    def test_11_incorrect_shot_count(self):
        def mutate(d):
            d["plan"]["shots_per_circuit"] += 1

        self.assert_tampered(
            mutate, "Incorrect shot count"
        )

    def test_12_invalid_measurement_outcome(self):
        def mutate(d):
            d["measurements"]["best"]["X"]["counts"]["22"] = 1

        self.assert_tampered(
            mutate, "Invalid measurement outcomes"
        )

    def test_13_missing_measurement_group(self):
        def mutate(d):
            del d["measurements"]["worst"]

        self.assert_tampered(
            mutate, "Unexpected measurement groups"
        )

    def test_14_missing_measurement_basis(self):
        def mutate(d):
            del d["measurements"]["best"]["Z"]

        self.assert_tampered(
            mutate, "Unexpected measurement bases"
        )

    def test_15_missing_fingerprint(self):
        with tempfile.TemporaryDirectory(
            prefix="qnoid-test-"
        ) as directory:

            path = Path(directory) / "test_results.json"
            path.write_bytes(EXP007.read_bytes())

            self.assert_rejected(
                self.run_verifier(path),
                "test_results.sha256"
            )

    def test_16_missing_experiment(self):
        with tempfile.TemporaryDirectory(
            prefix="qnoid-test-"
        ) as directory:

            path = Path(directory) / "missing_results.json"

            path.with_suffix(".sha256").write_text(
                self.original_hash,
                encoding="ascii"
            )

            self.assert_rejected(
                self.run_verifier(path),
                "missing_results.json"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
