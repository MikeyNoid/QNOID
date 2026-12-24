"""Authenticated offline historical test launcher.

Only explicitly supported historical tests may be executed.
Hardware execution is not authorized.
Python audit hooks are not an OS security sandbox.
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

VERSION = "0.1.0"

HARDWARE_AUTHORIZED = False
SECURITY_SANDBOX = False

RUNNER_SHA256 = (
    "866efc77b9220a0e44c072f2f448b8a54"
    "4b9ba1cb0d4beaa3cab44d4b55bb9d6"
)

GUARD_SHA256 = (
    "cc3052c18461555a9dc306811f42a513"
    "a90f0c3ad96799fa5c3e4211b5a1ddf0"
)

PATHS_SHA256 = (
    "c873ed68834738e62a4e2a1ad1d2adc"
    "774a933163a2fad04fb6255112385c1b0"
)

STAGING_MANIFEST_SHA256 = (
    "4f10e5902f0fef6ebf8e0c29e6acf99f0"
    "7aebeace82b3e138128b842ebfb66f8"
)

PROFILE_MANIFEST_SHA256 = (
    "2930b2db300faf8577bd21e154596b133"
    "5a840a62df85d809b85f90112a4f332"
)

SUPPORTED_TESTS = {
    "ghz_methodology": {
        "profile": "zip20",
        "path": "tests/test_ghz_methodology_original.py",
        "sha256": (
            "79a1f633f9db9582e8b07173e817772c6"
            "2394b9925f8c2d0b4228054ed9d5813"
        )
    }
}

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def inventory(root):
    return {
        p.relative_to(root).as_posix(): fingerprint(p)
        for p in root.rglob("*")
        if p.is_file()
    }

def verified_json(path, expected):
    raw = path.read_bytes()
    require(
        hashlib.sha256(raw).hexdigest() == expected,
        "Manifest fingerprint mismatch"
    )
    return json.loads(raw)

def select_test(name, *, authorize_offline=False):

    if authorize_offline is not True:
        raise ValueError("Explicit offline authorization required")

    if type(name) is not str or name not in SUPPORTED_TESTS:
        raise ValueError("Unsupported historical test")

    return dict(SUPPORTED_TESTS[name])

CHILD = r"""
import hashlib
import importlib.util
import runpy
import sys
from pathlib import Path

sys.dont_write_bytecode = True

boundary = Path(sys.argv[1]).resolve()
root = Path(sys.argv[2]).resolve()
temporary = Path(sys.argv[3]).resolve()
guard_path = Path(sys.argv[4]).resolve()
guard_hash = sys.argv[5]
test = root / sys.argv[6]
test_hash = sys.argv[7]

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

require(
    fingerprint(guard_path) == guard_hash,
    "Guard fingerprint mismatch"
)

require(
    fingerprint(test) == test_hash,
    "Historical test fingerprint mismatch"
)

spec = importlib.util.spec_from_file_location(
    "qnoid_execution_guard",
    guard_path
)

guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

require(
    guard.HARDWARE_AUTHORIZED is False,
    "Unexpected hardware authorization"
)

guard.install_read_only_guard(
    boundary,
    root,
    temporary,
    confirm_disposable_child=True
)

require(
    guard._installed is True,
    "Execution guard inactive"
)

sys.path.insert(0, str(root))

import dill
import numpy
import scipy
import qiskit

print("Authenticated execution guard: ACTIVE")
print("Scientific dependencies: 4/4 IMPORTED")
print("Historical test fingerprint: MATCH")
print("HARDWARE AUTHORIZATION: FALSE")
print("=== ORIGINAL HISTORICAL OUTPUT ===", flush=True)

sys.argv = [str(test)]

try:
    runpy.run_path(str(test), run_name="__main__")
except SystemExit as error:
    if error.code not in (None, 0):
        raise

require(
    fingerprint(test) == test_hash,
    "Historical test changed"
)

require(
    fingerprint(guard_path) == guard_hash,
    "Guard changed"
)

print("AUTHENTICATED HISTORICAL EXECUTION COMPLETED", flush=True)
"""

def launch(staging_root, test_name, *, authorize_offline=False):

    selected = select_test(
        test_name,
        authorize_offline=authorize_offline
    )

    staging_root = Path(staging_root).resolve(strict=True)
    project = staging_root / "project"
    profiles = staging_root / "historical_profiles"

    require(
        sys.dont_write_bytecode,
        "Bytecode writing must be disabled"
    )

    for name, expected in (
        ("qnoid_paths.py", PATHS_SHA256),
        ("qnoid_historical_runner.py", RUNNER_SHA256),
        ("qnoid_execution_guard.py", GUARD_SHA256)
    ):
        require(
            fingerprint(project / name) == expected,
            "Dependency fingerprint mismatch: " + name
        )

    records = verified_json(
        staging_root / "STAGING_MANIFEST.json",
        STAGING_MANIFEST_SHA256
    )["files"]

    historical = verified_json(
        profiles / "PROFILE_MANIFEST.json",
        PROFILE_MANIFEST_SHA256
    )["profiles"]

    require(len(records) == 377, "Baseline count mismatch")

    for name, record in records.items():
        path = project / name
        require(
            path.stat().st_size == record["bytes"]
            and fingerprint(path) == record["sha256"],
            "Baseline mismatch: " + name
        )

    profile = historical[selected["profile"]]

    before = inventory(project)

    sys.path.insert(0, str(project))

    try:

        import qnoid_paths
        import qnoid_historical_runner as runner

        require(
            Path(qnoid_paths.__file__).resolve()
            == (project / "qnoid_paths.py").resolve(),
            "Unexpected path resolver import"
        )

        require(
            Path(runner.__file__).resolve()
            == (project / "qnoid_historical_runner.py").resolve(),
            "Unexpected runner import"
        )

        require(
            runner.HARDWARE_AUTHORIZED is False,
            "Unexpected runner hardware authorization"
        )

        compile(CHILD, "historical_launcher_child", "exec")

        with tempfile.TemporaryDirectory(
            prefix="qnoid-authenticated-launch-",
            dir=staging_root
        ) as disposable:

            boundary = Path(disposable).resolve()
            destination = boundary / "workspace"

            manifest = runner.prepare_workspace(
                destination=destination,
                current_root=project,
                historical_root=(
                    profiles / selected["profile"]
                    / "home" / "QNOID"
                ),
                archive=(
                    staging_root / "historical_archives"
                    / profile["archive"]
                ),
                profile=selected["profile"],
                historical_records=profile["files"],
                current_records=records
            )

            require(
                manifest["hardware_authorized"] is False
                and manifest["execution_authorized"] is False,
                "Unexpected prepared workspace authorization"
            )

            root = destination / "home" / "QNOID"

            require(
                fingerprint(root / selected["path"])
                == selected["sha256"],
                "Historical test mismatch"
            )

            expected_workspace = {
                name: record["sha256"]
                for name, record in manifest["files"].items()
            }

            require(
                len(expected_workspace) == 377
                and inventory(root) == expected_workspace,
                "Prepared workspace mismatch"
            )

            prepared_before = inventory(destination)

            temporary = boundary / "Temporary Files"
            temporary.mkdir()

            allowed = {
                "SYSTEMROOT", "WINDIR", "COMSPEC",
                "PATH", "PATHEXT", "SYSTEMDRIVE",
                "NUMBER_OF_PROCESSORS",
                "PROCESSOR_ARCHITECTURE",
                "PROCESSOR_IDENTIFIER"
            }

            env = {
                key: value
                for key, value in os.environ.items()
                if key.upper() in allowed
            }

            home = root.parent

            env.update({
                "USERPROFILE": str(home),
                "HOME": str(home),
                "HOMEDRIVE": home.drive,
                "HOMEPATH": str(home)[len(home.drive):],
                "TEMP": str(temporary),
                "TMP": str(temporary),
                "TMPDIR": str(temporary),
                "APPDATA": str(temporary),
                "LOCALAPPDATA": str(temporary),
                "QISKIT_PARALLEL": "FALSE",
                "RAYON_NUM_THREADS": "1",
                "OMP_NUM_THREADS": "1"
            })

            try:

                result = subprocess.run(
                    [
                        sys.executable,
                        "-I", "-B", "-X", "utf8",
                        "-c", CHILD,
                        str(boundary),
                        str(root),
                        str(temporary),
                        str(project / "qnoid_execution_guard.py"),
                        GUARD_SHA256,
                        selected["path"],
                        selected["sha256"]
                    ],
                    cwd=root,
                    env=env,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=180
                )

                print(result.stdout)

                if result.stderr:
                    print("STDERR:")
                    print(result.stderr)

            finally:

                require(
                    inventory(destination) == prepared_before,
                    "Prepared workspace changed"
                )

                require(
                    not any(temporary.iterdir()),
                    "Unexpected temporary files"
                )

            require(
                result.returncode == 0,
                "Historical child failed"
            )

            require(
                "AUTHENTICATED HISTORICAL EXECUTION COMPLETED"
                in result.stdout,
                "Historical completion marker missing"
            )

        require(
            not boundary.exists(),
            "Disposable workspace cleanup failed"
        )

    finally:

        sys.path.remove(str(project))

        require(
            inventory(project) == before,
            "Staged project changed"
        )

    return {
        "test": test_name,
        "profile": selected["profile"],
        "execution_completed": True,
        "scientific_output_review_required": True,
        "hardware_authorized": False,
        "security_sandbox": False
    }
