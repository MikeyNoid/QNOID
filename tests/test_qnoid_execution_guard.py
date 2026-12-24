"""Permanent offline execution-guard regression suite.

Runs the actual guard in a disposable child process.
No hardware access is authorized.
The guard is not an operating-system security sandbox.
"""

import hashlib
import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

GUARD_SHA256 = (
    "cc3052c18461555a9dc306811f42a513"
    "a90f0c3ad96799fa5c3e4211b5a1ddf0"
)

CHILD = r"""
import hashlib
import importlib.util
import os
import socket
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True

boundary = Path(sys.argv[1]).resolve()
root = Path(sys.argv[2]).resolve()
temporary = Path(sys.argv[3]).resolve()
module_path = Path(sys.argv[4]).resolve()
expected_hash = sys.argv[5]

fixture = root / "fixture.txt"
protected = boundary / "protected.txt"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

original_fixture = digest(fixture)
original_protected = digest(protected)

checks = []

def check(name, condition):
    if not condition:
        raise RuntimeError(name)
    checks.append(name)
    print("PASS:", name, flush=True)

def reject(name, operation, expected=PermissionError):
    try:
        operation()
    except expected:
        check(name, True)
    else:
        raise RuntimeError("Unexpected permission: " + name)

check(
    "Authenticated module",
    digest(module_path) == expected_hash
)

spec = importlib.util.spec_from_file_location(
    "qnoid_execution_guard", module_path
)

guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

check("Version", guard.VERSION == "0.1.0")
check("Hardware disabled", guard.HARDWARE_AUTHORIZED is False)
check("Sandbox disclaimer", guard.SECURITY_SANDBOX is False)
check("Initially inactive", guard._installed is False)

reject(
    "Explicit confirmation required",
    lambda: guard.install_read_only_guard(
        boundary, root, temporary
    ),
    ValueError
)

reject(
    "Invalid boundary rejected",
    lambda: guard.install_read_only_guard(
        root, root, temporary,
        confirm_disposable_child=True
    ),
    ValueError
)

reject(
    "Overlapping temporary directory rejected",
    lambda: guard.install_read_only_guard(
        boundary, root, root,
        confirm_disposable_child=True
    ),
    ValueError
)

check(
    "Rejected installations remain inactive",
    guard._installed is False
)

guard.install_read_only_guard(
    boundary,
    root,
    temporary,
    confirm_disposable_child=True
)

check("Actual hook installed", guard._installed is True)

reject(
    "Duplicate installation blocked",
    lambda: guard.install_read_only_guard(
        boundary, root, temporary,
        confirm_disposable_child=True
    ),
    RuntimeError
)

check(
    "Temporary directory cached",
    Path(tempfile.gettempdir()).resolve() == temporary
)

with open(os.devnull, "r+b") as stream:
    stream.write(b"QNOID")
    stream.flush()

check("Null device permitted", True)

check(
    "Project read permitted",
    fixture.read_bytes() == b"project fixture"
)

check(
    "External fixture read permitted",
    protected.read_bytes() == b"protected fixture"
)

operations = [
    ("Overwrite", lambda: fixture.open("wb")),
    ("Append", lambda: fixture.open("ab")),
    ("Read-write", lambda: fixture.open("r+b")),
    ("External overwrite", lambda: protected.open("wb")),
    ("Creation", lambda: (root / "new.txt").open("xb")),
    ("Temporary creation", lambda: tempfile.NamedTemporaryFile(dir=temporary)),
    ("Deletion", lambda: fixture.unlink()),
    ("Rename", lambda: fixture.rename(root / "renamed.txt")),
    ("Directory creation", lambda: (root / "newdir").mkdir()),
    ("Directory removal", lambda: temporary.rmdir()),
    ("Hard link", lambda: os.link(fixture, root / "link.txt")),
    ("Symbolic link", lambda: os.symlink(fixture, root / "symlink.txt")),
    ("Null alias", lambda: sys.audit("open", str(root / os.devnull), "r+b", os.O_RDWR)),
    ("Socket", lambda: socket.socket(socket.AF_INET, socket.SOCK_STREAM)),
    ("Address resolution", lambda: socket.getaddrinfo("localhost", 80)),
    ("Subprocess", lambda: subprocess.run([sys.executable, "-c", "pass"], check=True)),
    ("Shell", lambda: os.system("echo QNOID"))
]

for name, operation in operations:
    reject(name + " blocked", operation)

import dill
check("Actual dill import", True)

import numpy
check("Actual NumPy import", True)

import scipy
from scipy.stats import beta
check("Actual SciPy import", True)

import qiskit
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
check("Actual Qiskit import", True)

circuit = QuantumCircuit(3)
circuit.h(0)
circuit.cx(0, 1)
circuit.cx(0, 2)

probabilities = Statevector.from_instruction(
    circuit
).probabilities_dict()

check(
    "Offline GHZ calculation",
    abs(probabilities.get("000", 0) - 0.5) < 1e-12
    and abs(probabilities.get("111", 0) - 0.5) < 1e-12
    and abs(sum(probabilities.values()) - 1.0) < 1e-12
)

check(
    "Offline statistical calculation",
    abs(float(beta.ppf(0.5, 2, 2)) - 0.5) < 1e-12
)

check("Project fixture unchanged", digest(fixture) == original_fixture)
check("External fixture unchanged", digest(protected) == original_protected)
check("Project inventory unchanged", {p.name for p in root.iterdir()} == {"fixture.txt"})
check("Temporary directory empty", not any(temporary.iterdir()))
check("Guard fingerprint unchanged", digest(module_path) == expected_hash)

if len(checks) != len(set(checks)):
    raise RuntimeError("Duplicate regression names")

if len(checks) != 43:
    raise RuntimeError(f"Unexpected check count: {len(checks)}")

print("PERMANENT GUARD REGRESSION: 43/43 PASS")
"""

def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def inventory(root):
    return {
        p.relative_to(root).as_posix(): fingerprint(p)
        for p in root.rglob("*")
        if p.is_file()
    }

def run_regression(module_path):

    module_path = Path(module_path).resolve(strict=True)

    if fingerprint(module_path) != GUARD_SHA256:
        raise RuntimeError("Guard fingerprint mismatch")

    compile(CHILD, "guard_regression_child", "exec")

    with tempfile.TemporaryDirectory(
        prefix="qnoid-guard-regression-"
    ) as disposable:

        boundary = Path(disposable).resolve()
        home = boundary / "Alternative Home"
        root = home / "QNOID"
        temporary = boundary / "Temporary Files"

        root.mkdir(parents=True)
        temporary.mkdir()

        (root / "fixture.txt").write_bytes(b"project fixture")
        (boundary / "protected.txt").write_bytes(b"protected fixture")

        before = inventory(boundary)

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
                    str(module_path),
                    GUARD_SHA256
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
                print(result.stderr)

        finally:

            if inventory(boundary) != before:
                raise RuntimeError("Fixture inventory changed")

            if any(temporary.iterdir()):
                raise RuntimeError("Unexpected temporary files")

        if result.returncode != 0:
            raise RuntimeError("Child regression failed")

        if "PERMANENT GUARD REGRESSION: 43/43 PASS" not in result.stdout:
            raise RuntimeError("Completion marker missing")

    if boundary.exists():
        raise RuntimeError("Disposable cleanup failed")

    if fingerprint(module_path) != GUARD_SHA256:
        raise RuntimeError("Guard changed")

    print("Parent fixture verification: PASS")
    print("Disposable cleanup: PASS")
    print("GUARD REGRESSION SUITE: PASS")

if __name__ == "__main__":

    if len(sys.argv) > 2:
        raise RuntimeError("Unexpected arguments")

    module = (
        Path(sys.argv[1])
        if len(sys.argv) == 2
        else Path(__file__).resolve().parents[1]
             / "qnoid_execution_guard.py"
    )

    run_regression(module)
