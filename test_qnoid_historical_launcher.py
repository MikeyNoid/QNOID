"""Permanent authenticated historical launcher regression.

Validates execution authorization and GHZ scientific output.
No hardware execution is authorized.
"""

import contextlib
import hashlib
import importlib.util
import io
import sys
from pathlib import Path

LAUNCHER_SHA256 = (
    "53be2d3e13bc2182fbaf04c5c4dd8ca7"
    "38b3f13346f2fe938b906aa2c4cacaed"
)

REQUIRED_LINES = (
    "Historical repository preflight: PASS",
    "Ideal GHZ preparation: PASS",
    "Measurement settings validated: 5/5",
    "Ideal GHZ fidelity: 1.0",
    "Reference state cross-checks: 9/9",
    "Random state cross-checks: 20/20",
    "Independent fidelity calculations: PASS",
    "Protected repository files unchanged: 159/159",
    "Historical archive unchanged: PASS",
    "Files created: 0",
    "Files modified: 0",
    "New hardware jobs submitted: 0",
    "GHZ METHODOLOGY VALIDATION: PASS"
)

HEADER = "=== STEP 143A.2B FINAL SUMMARY ==="
COMPLETION = "AUTHENTICATED HISTORICAL EXECUTION COMPLETED"

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def validate_scientific_output(output):

    require(type(output) is str, "Expected text output")

    lines = [
        line.strip()
        for line in output.splitlines()
        if line.strip()
    ]

    require(
        lines.count(HEADER) == 1,
        "Missing or duplicate scientific summary"
    )

    require(
        lines.count(COMPLETION) == 1,
        "Missing or duplicate execution completion"
    )

    start = lines.index(HEADER)
    end = lines.index(COMPLETION)

    require(end > start, "Invalid completion order")

    require(
        tuple(lines[start + 1:end]) == REQUIRED_LINES,
        "Scientific summary incomplete or inconsistent"
    )

    require(
        not any(
            line.startswith(("FAIL:", "Traceback", "STDERR:"))
            for line in lines
        ),
        "Failure output detected"
    )

    return True

def run_regression(staging):

    staging = Path(staging).resolve(strict=True)

    path = (
        staging / "project"
        / "qnoid_historical_launcher.py"
    )

    require(
        fingerprint(path) == LAUNCHER_SHA256,
        "Launcher fingerprint mismatch"
    )

    spec = importlib.util.spec_from_file_location(
        "qnoid_historical_launcher", path
    )

    launcher = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(launcher)

    checks = []

    def check(name, condition):
        require(condition, name)
        checks.append(name)
        print("PASS:", name)

    def reject(name, operation, error_type):

        try:
            operation()
        except error_type:
            check(name, True)
        else:
            raise RuntimeError("Unexpected acceptance: " + name)

    check("Launcher version", launcher.VERSION == "0.1.0")

    check(
        "Hardware disabled",
        launcher.HARDWARE_AUTHORIZED is False
    )

    check(
        "Sandbox disclaimer",
        launcher.SECURITY_SANDBOX is False
    )

    before = {p.name for p in staging.iterdir()}

    for name, test, authorization in (
        ("Default authorization", "ghz_methodology", False),
        ("Integer authorization", "ghz_methodology", 1),
        ("Unknown test", "unknown", True),
        ("Arbitrary path", "../test.py", True),
        ("Invalid test type", None, True)
    ):

        reject(
            name + " rejected",
            lambda: launcher.launch(
                staging,
                test,
                authorize_offline=authorization
            ),
            ValueError
        )

    check(
        "Rejected launches created no workspaces",
        {p.name for p in staging.iterdir()} == before
    )

    good = "\n".join(
        (HEADER,) + REQUIRED_LINES + (COMPLETION,)
    )

    check(
        "Valid scientific summary",
        validate_scientific_output(good)
    )

    for index, line in enumerate(REQUIRED_LINES):

        damaged = good.replace(line + "\n", "", 1)

        reject(
            "Missing scientific field " + str(index + 1),
            lambda: validate_scientific_output(damaged),
            RuntimeError
        )

    invalid = {
        "Execution marker alone": COMPLETION,
        "Missing completion": good.replace(COMPLETION, ""),
        "Duplicate completion": good + "\n" + COMPLETION,
        "Duplicate summary": HEADER + "\n" + good,
        "Incorrect fidelity": good.replace(
            "Ideal GHZ fidelity: 1.0",
            "Ideal GHZ fidelity: 0.9"
        ),
        "Incomplete reference checks": good.replace(
            "Reference state cross-checks: 9/9",
            "Reference state cross-checks: 8/9"
        ),
        "Failure output": "FAIL: scientific error\n" + good,
        "Unexpected hardware execution": good.replace(
            "New hardware jobs submitted: 0",
            "New hardware jobs submitted: 1"
        )
    }

    for name, output in invalid.items():

        reject(
            name + " rejected",
            lambda: validate_scientific_output(output),
            RuntimeError
        )

    captured = io.StringIO()

    try:

        with contextlib.redirect_stdout(captured):

            result = launcher.launch(
                staging,
                "ghz_methodology",
                authorize_offline=True
            )

    finally:

        print(captured.getvalue())

    check(
        "Actual launcher result",
        result == {
            "test": "ghz_methodology",
            "profile": "zip20",
            "execution_completed": True,
            "scientific_output_review_required": True,
            "hardware_authorized": False,
            "security_sandbox": False
        }
    )

    check(
        "Actual scientific output validated",
        validate_scientific_output(captured.getvalue())
    )

    check(
        "Disposable workspace cleanup",
        {p.name for p in staging.iterdir()} == before
    )

    check(
        "Launcher fingerprint unchanged",
        fingerprint(path) == LAUNCHER_SHA256
    )

    require(
        len(checks) == len(set(checks)) == 35,
        "Unexpected regression count: " + str(len(checks))
    )

    print("HISTORICAL LAUNCHER REGRESSION: 35/35 PASS")

if __name__ == "__main__":

    sys.dont_write_bytecode = True

    require(len(sys.argv) == 2, "Expected staging root")

    run_regression(sys.argv[1])
