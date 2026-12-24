"""Permanent portable path regression tests."""

import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location(
    "qnoid_paths",
    ROOT / "qnoid_paths.py"
)

paths = importlib.util.module_from_spec(spec)
spec.loader.exec_module(paths)


class PortablePathTests(unittest.TestCase):

    def setUp(self):

        self.temporary = tempfile.TemporaryDirectory(
            prefix="qnoid-path-regression-"
        )

        self.addCleanup(self.temporary.cleanup)

        self.base = Path(self.temporary.name)
        self.root = self.base / "Alternative Project Location"
        self.root.mkdir()

        (self.root / "README.md").write_text(
            "fixture", encoding="utf-8"
        )

        (self.root / "smartselect_v040_core.py").write_text(
            "# fixture", encoding="utf-8"
        )

        self.outside = self.base / "outside.txt"

        self.outside.write_text(
            "protected", encoding="utf-8"
        )

    def test_explicit_project_root(self):

        self.assertEqual(
            paths.resolve_project_root(self.root),
            self.root.resolve()
        )

    def test_module_relative_root(self):

        self.assertEqual(
            paths.resolve_project_root(),
            ROOT.resolve()
        )

    def test_existing_file(self):

        self.assertEqual(
            paths.resolve_project_file(
                self.root, "README.md"
            ),
            (self.root / "README.md").resolve()
        )

    def test_invalid_root(self):

        with self.assertRaises(ValueError):
            paths.resolve_project_root(self.base)

    def test_unsafe_paths(self):

        invalid = [
            "",
            "../outside.txt",
            "/README.md",
            "C:/README.md",
            "C:README.md",
            r"..\outside.txt",
            r"\\server\share\file",
            "./README.md",
            "docs//file.txt",
            "README.md:stream",
            "README.md\x00",
            "README.md.",
            "README.md ",
            "CON",
            "con.txt",
            "NUL.txt",
            "COM1.txt",
            "LPT9",
            "COM\u00b9.txt",
            "CONIN$",
            "CONOUT$",
            "bad<name",
            "bad>name",
            'bad"name',
            "bad|name",
            "bad?name",
            "bad*name",
            "bad\tname",
            "bad\nname"
        ]

        for value in invalid:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    paths.resolve_project_file(
                        self.root, value
                    )

    def test_missing_file(self):

        with self.assertRaises(FileNotFoundError):

            paths.resolve_project_file(
                self.root, "missing.txt"
            )

    def test_directory_rejected(self):

        (self.root / "docs").mkdir()

        with self.assertRaises(ValueError):

            paths.resolve_project_file(
                self.root, "docs"
            )

    def test_verified_archive(self):

        archive = self.base / "archive.zip"
        archive.write_bytes(b"archive fixture")

        expected = hashlib.sha256(
            archive.read_bytes()
        ).hexdigest()

        self.assertEqual(
            paths.resolve_verified_archive(
                archive, expected
            ),
            archive.resolve()
        )

    def test_wrong_archive_fingerprint(self):

        with self.assertRaises(ValueError):

            paths.resolve_verified_archive(
                self.outside, "0" * 64
            )

    def test_invalid_archive_fingerprint(self):

        with self.assertRaises(ValueError):

            paths.resolve_verified_archive(
                self.outside, "invalid"
            )

    def test_symlink_escape(self):

        link = self.root / "escape.txt"

        try:
            link.symlink_to(self.outside)

        except OSError as error:

            if getattr(error, "winerror", None) == 1314:
                self.skipTest(
                    "Windows symlink privilege unavailable"
                )

            raise

        with self.assertRaises(ValueError):

            paths.resolve_project_file(
                self.root, "escape.txt"
            )

        self.assertEqual(
            self.outside.read_text(encoding="utf-8"),
            "protected"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
