"""Offline regression tests for fingerprint dependency auditing."""

import hashlib
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def load_module(path):

    spec = importlib.util.spec_from_file_location(
        "qnoid_fingerprint_dependencies",
        path
    )

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    return module

def run(module_path):

    module = load_module(module_path)

    passed = 0

    def check(name, condition):

        nonlocal passed

        require(condition, "Failed: " + name)

        passed += 1

        print("PASS:", name)

    def rejected(name, operation):

        try:
            operation()

        except (ValueError, OSError):
            check(name, True)

        else:
            raise RuntimeError("Unexpected acceptance: " + name)

    fingerprint = "0123456789abcdef" * 4

    refs = {fingerprint: ["source.py"]}

    direct = module.scan_source(
        "value = " + repr(fingerprint),
        "direct.py",
        refs
    )

    check(
        "Direct fingerprint",
        len(direct) == 1
        and direct[0]["targets"] == ["source.py"]
    )

    split = module.scan_source(
        "value = (" + repr(fingerprint[:32])
        + "\n" + repr(fingerprint[32:]) + ")",
        "split.py",
        refs
    )

    check(
        "Adjacent split fingerprint",
        len(split) == 1
        and split[0]["split_literal"]
    )

    check(
        "Comment ignored",
        not module.scan_source(
            "# " + fingerprint,
            "comment.py",
            refs
        )
    )

    check(
        "Invalid length ignored",
        not module.scan_source(
            repr(fingerprint[:-1]),
            "invalid.py",
            refs
        )
    )

    check(
        "Invalid hexadecimal ignored",
        not module.scan_source(
            repr("g" * 64),
            "invalid.py",
            refs
        )
    )

    unknown = module.scan_source(
        repr("a" * 64),
        "scientific.py",
        refs
    )

    check(
        "Unknown reference preserved",
        len(unknown) == 1
        and not unknown[0]["targets"]
        and unknown[0]["classification"] == "REVIEW_REQUIRED"
    )

    edges = [
        {"source": "b.py", "targets": ["a.py"]},
        {"source": "c.py", "targets": ["b.py"]},
        {"source": "historical.py", "targets": ["c.py"]}
    ]

    sidecars = [
        {"source": "a.sha256", "targets": ["a.py"]},
        {"source": "b.sha256", "targets": ["b.py"]}
    ]

    report = module.dependency_impact(
        ["a.py"],
        edges,
        sidecars,
        protected=["historical.py"]
    )

    check(
        "Transitive dependency closure",
        report["affected"] == [
            "a.sha256",
            "b.py",
            "b.sha256",
            "c.py",
            "historical.py"
        ]
    )

    check(
        "Protected reference conflict",
        report["protected_conflicts"] == ["historical.py"]
    )

    check(
        "Updates never authorized",
        report["updates_authorized"] is False
    )

    cycle = module.dependency_impact(
        ["a.py"],
        [
            {"source": "b.py", "targets": ["a.py"]},
            {"source": "a.py", "targets": ["b.py"]}
        ]
    )

    check(
        "Dependency cycle terminates",
        cycle["affected"] == ["b.py"]
        and len(cycle["relationships"]) == 2
    )

    check(
        "Multiple changed files",
        module.dependency_impact(
            ["a.py", "b.py"], edges
        )["affected"] == ["c.py", "historical.py"]
    )

    with tempfile.TemporaryDirectory() as temporary:

        base = Path(temporary)
        root = base / "project"
        root.mkdir()

        payload = b"value = 1\n"
        target = root / "source.py"
        target.write_bytes(payload)

        records = {
            "source.py": {
                "bytes": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest()
            }
        }

        manifest = base / "manifest.json"

        manifest.write_text(
            json.dumps({"files": records}),
            encoding="utf-8"
        )

        trusted = hashlib.sha256(
            manifest.read_bytes()
        ).hexdigest()

        document = module.authenticate_manifest(
            manifest, trusted
        )

        check(
            "Authenticated manifest",
            document["files"] == records
        )

        rejected(
            "Incorrect trusted manifest fingerprint",
            lambda: module.authenticate_manifest(
                manifest, "0" * 64
            )
        )

        rejected(
            "Malformed trusted fingerprint",
            lambda: module.authenticate_manifest(
                manifest, "a" * 63
            )
        )

        check(
            "Exact file inventory",
            module.verify_inventory(root, records) == 1
        )

        target.write_bytes(b"value = 2\n")

        rejected(
            "Same-size file tampering",
            lambda: module.verify_inventory(root, records)
        )

        target.write_bytes(payload)

        extra = root / "extra.txt"
        extra.write_text("unexpected", encoding="utf-8")

        rejected(
            "Unexpected file",
            lambda: module.verify_inventory(root, records)
        )

        extra.unlink()

        rejected(
            "Path traversal",
            lambda: module.safe_path(root, "../manifest.json")
        )

        rejected(
            "Windows absolute path",
            lambda: module.safe_path(root, "C:/example.py")
        )

        target.unlink()

        rejected(
            "Missing file",
            lambda: module.verify_inventory(root, records)
        )

        target.write_bytes(payload)

        duplicate = base / "duplicate.json"

        duplicate.write_bytes(
            b'{"files":{},"files":{}}'
        )

        duplicate_hash = hashlib.sha256(
            duplicate.read_bytes()
        ).hexdigest()

        rejected(
            "Duplicate manifest keys",
            lambda: module.authenticate_manifest(
                duplicate, duplicate_hash
            )
        )

        check(
            "Read-only project scan",
            module.scan_project(root, records)["python_sources"] == 1
            and target.read_bytes() == payload
        )

    require(passed == 22, "Unexpected regression count")

    print("Fingerprint mechanism regressions: 22/22 PASS")
    print("FINGERPRINT DEPENDENCY REGRESSION: PASS")

if __name__ == "__main__":
    require(len(sys.argv) == 2, "Expected module path")
    run(sys.argv[1])
