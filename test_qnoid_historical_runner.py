"""Historical archive authentication regression tests."""

import copy
import json
import sys
import unittest
from pathlib import Path

FIXTURE_ARGUMENTS = tuple(sys.argv)
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import qnoid_historical_runner as runner


class HistoricalAuthenticationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        if len(FIXTURE_ARGUMENTS) != 2:
            raise RuntimeError(
                "Explicit historical fixture directory required"
            )

        cls.fixtures = Path(FIXTURE_ARGUMENTS[1]).resolve()

        cls.profiles = json.loads(
            (
                cls.fixtures / "PROFILE_MANIFEST.json"
            ).read_text(encoding="utf-8")
        )["profiles"]

    def archive(self, label):

        profile = self.profiles[label]

        raw = (
            self.fixtures / profile["archive"]
        ).read_bytes()

        return raw, profile["files"]

    def test_authentic_archives(self):

        for label in ("zip18", "zip20"):

            with self.subTest(profile=label):

                raw, records = self.archive(label)

                self.assertEqual(
                    runner.verify_historical_inventory(
                        raw, label, records
                    ),
                    records
                )

    def test_tampered_hash(self):

        raw, records = self.archive("zip20")

        changed = copy.deepcopy(records)

        name = next(iter(changed))
        changed[name]["sha256"] = "0" * 64

        with self.assertRaises(ValueError):

            runner.verify_historical_inventory(
                raw, "zip20", changed
            )

    def test_tampered_size(self):

        raw, records = self.archive("zip20")

        changed = copy.deepcopy(records)

        name = next(iter(changed))
        changed[name]["bytes"] += 1

        with self.assertRaises(ValueError):

            runner.verify_historical_inventory(
                raw, "zip20", changed
            )

    def test_missing_member(self):

        raw, records = self.archive("zip20")

        changed = copy.deepcopy(records)
        changed.pop(next(iter(changed)))

        with self.assertRaises(ValueError):

            runner.verify_historical_inventory(
                raw, "zip20", changed
            )

    def test_substituted_member(self):

        raw, records = self.archive("zip20")

        changed = copy.deepcopy(records)

        item = changed.pop(next(iter(changed)))
        changed["substituted.txt"] = item

        with self.assertRaises(ValueError):

            runner.verify_historical_inventory(
                raw, "zip20", changed
            )

    def test_wrong_profile(self):

        raw, records = self.archive("zip18")

        with self.assertRaises(ValueError):

            runner.verify_historical_inventory(
                raw, "zip20", records
            )

    def test_corrupted_archive(self):

        raw, records = self.archive("zip20")

        with self.assertRaises(ValueError):

            runner.verify_historical_inventory(
                raw + b"modified",
                "zip20",
                records
            )

    def test_unknown_profile(self):

        raw, records = self.archive("zip20")

        with self.assertRaises(ValueError):

            runner.verify_historical_inventory(
                raw, "unknown", records
            )

    def test_execution_disabled(self):

        self.assertIs(
            runner.EXECUTION_AUTHORIZED, False
        )

        self.assertIs(
            runner.HARDWARE_AUTHORIZED, False
        )


if __name__ == "__main__":

    unittest.main(
        argv=[sys.argv[0]],
        verbosity=2
    )
