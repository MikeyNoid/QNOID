from pathlib import Path
from copy import deepcopy
from contextlib import redirect_stdout
import hashlib
import zipfile
import json
import ast
import os
import io

root = Path.cwd()

path = root / "qnoid_statistical_report_v010.json"

archive = (
    Path.home() / "Downloads" / "QNOID-main (15).zip"
)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

original = path.read_bytes()
archive_bytes = archive.read_bytes()

require(
    digest(original) ==
    "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904",
    "Original report fingerprint mismatch"
)

require(
    digest(archive_bytes) ==
    "3eafcc6266df37f33d333822286b67f65e1d07ab508b75e1d297f717539dfd4d",
    "Trusted archive fingerprint mismatch"
)

print("ORIGINAL REPORT FINGERPRINT: PASS")
print("TRUSTED ARCHIVE FINGERPRINT: PASS")

command = os.environ["QNOID_AGGREGATE_PROTOTYPE"]
lines = command.splitlines()

require(
    lines[0].strip() == "@'"
    and lines[-1].strip().startswith("'@ |"),
    "Unexpected prototype boundaries"
)

source = "\n".join(lines[1:-1])

require(
    digest(source.encode("utf-8")) ==
    "8e6e16e123c9bf87a0f0898fb292e3344f85322073d2ab5b9718408807858d18",
    "Recovered prototype fingerprint mismatch"
)

print("RECOVERED PROTOTYPE FINGERPRINT: PASS")

tree = ast.parse(source)

def assigned_name(node, name):
    return (
        isinstance(node, ast.Assign)
        and any(
            isinstance(target, ast.Name)
            and target.id == name
            for target in node.targets
        )
    )

report_nodes = [
    node for node in tree.body
    if assigned_name(node, "report")
]

require(
    len(report_nodes) == 1,
    "Unexpected report assignment count"
)

report_nodes[0].value = ast.Name(
    id="candidate_report",
    ctx=ast.Load()
)

ast.fix_missing_locations(tree)

compiled = compile(
    tree,
    "<aggregate-adversarial-test>",
    "exec"
)

print("IN-MEMORY REPORT INJECTION: PASS")

trusted = {}

with zipfile.ZipFile(io.BytesIO(archive_bytes)) as z:
    for entry in z.infolist():
        if entry.is_dir():
            continue

        require(
            entry.filename.startswith("QNOID-main/"),
            "Unexpected archive structure"
        )

        name = entry.filename.removeprefix("QNOID-main/")

        require(
            name not in trusted,
            "Duplicate archive entry"
        )

        trusted[name] = z.read(entry)

require(
    len(trusted) == 89,
    "Unexpected archive inventory"
)

for name, data in trusted.items():
    require(
        (root / name).read_bytes() == data,
        "Repository mismatch: " + name
    )

print("PROTECTED REPOSITORY FILES: 89/89")

report = json.loads(original)

def change_relative(r, index, value):
    r["experiments"][index][
        "relative_default_improvement_percent"
    ] = value

def change_summary(r, field, value):
    r["summary"][field] = value

tests = [
    (
        "Genuine report control",
        lambda r: None,
        None
    ),
    (
        "Inflated experiment 005 improvement",
        lambda r: change_relative(r, 0, 99.0),
        "Relative improvement mismatch: 005"
    ),
    (
        "Inflated experiment 006 improvement",
        lambda r: change_relative(r, 1, 99.0),
        "Relative improvement mismatch: 006"
    ),
    (
        "Inflated experiment 007 improvement",
        lambda r: change_relative(r, 2, 99.0),
        "Relative improvement mismatch: 007"
    ),
    (
        "Inflated experiment 008 improvement",
        lambda r: change_relative(r, 3, 99.0),
        "Relative improvement mismatch: 008"
    ),
    (
        "Inflated experiment 009 improvement",
        lambda r: change_relative(r, 4, 99.0),
        "Relative improvement mismatch: 009"
    ),
    (
        "Boolean relative improvement",
        lambda r: change_relative(r, 0, True),
        "Relative improvement mismatch: 005"
    ),
    (
        "NaN relative improvement",
        lambda r: change_relative(r, 0, float("nan")),
        "Relative improvement mismatch: 005"
    ),
    (
        "Infinite relative improvement",
        lambda r: change_relative(r, 0, float("inf")),
        "Relative improvement mismatch: 005"
    ),
    (
        "Inflated verified experiment count",
        lambda r: change_summary(
            r, "verified_experiments", 6
        ),
        "Summary mismatch: verified_experiments"
    ),
    (
        "Incorrect default comparison count",
        lambda r: change_summary(
            r, "default_comparisons", 6
        ),
        "Summary mismatch: default_comparisons"
    ),
    (
        "Incorrect random comparison count",
        lambda r: change_summary(
            r, "random_comparisons", 11
        ),
        "Summary mismatch: random_comparisons"
    ),
    (
        "Inflated significant default results",
        lambda r: change_summary(
            r, "significant_positive_default", 5
        ),
        "Summary mismatch: significant_positive_default"
    ),
    (
        "Inflated significant random results",
        lambda r: change_summary(
            r, "significant_positive_random", 10
        ),
        "Summary mismatch: significant_positive_random"
    ),
    (
        "Inflated aggregate improvement",
        lambda r: change_summary(
            r,
            "mean_relative_default_improvement_percent",
            50.0
        ),
        "Summary mismatch: mean_relative_default_improvement_percent"
    ),
    (
        "Float substituted for integer count",
        lambda r: change_summary(
            r, "verified_experiments", 5.0
        ),
        "Summary mismatch: verified_experiments"
    ),
    (
        "Boolean substituted for integer count",
        lambda r: change_summary(
            r, "verified_experiments", True
        ),
        "Summary mismatch: verified_experiments"
    ),
    (
        "NaN aggregate improvement",
        lambda r: change_summary(
            r,
            "mean_relative_default_improvement_percent",
            float("nan")
        ),
        "Summary mismatch: mean_relative_default_improvement_percent"
    ),
    (
        "Infinite aggregate improvement",
        lambda r: change_summary(
            r,
            "mean_relative_default_improvement_percent",
            float("inf")
        ),
        "Summary mismatch: mean_relative_default_improvement_percent"
    ),
    (
        "Missing aggregate summary field",
        lambda r: r["summary"].pop(
            "significant_positive_random"
        ),
        "Summary field mismatch"
    ),
    (
        "Unexpected aggregate summary field",
        lambda r: r["summary"].update(
            fabricated_claim=True
        ),
        "Summary field mismatch"
    )
]

print("\n=== AGGREGATE ADVERSARIAL TESTS ===")

passed = 0
failures = []

for index, (name, mutate, expected) in enumerate(
    tests, start=1
):

    candidate = deepcopy(report)
    mutate(candidate)

    error = None
    captured = io.StringIO()

    try:
        with redirect_stdout(captured):
            exec(
                compiled,
                {"candidate_report": candidate}
            )

    except Exception as exc:
        error = exc

    if expected is None:
        success = (
            error is None
            and "AGGREGATE VALIDATION: PASS"
            in captured.getvalue()
        )
    else:
        success = (
            isinstance(error, ValueError)
            and expected in str(error)
        )

    if success:
        passed += 1
        print(f"{index:02d}. {name}: PASS")

        if error is not None:
            print("    Rejected:", error)

    else:
        failures.append(name)
        print(f"{index:02d}. {name}: FAIL")
        print("    Expected:", expected)
        print("    Received:", repr(error))

unchanged = sum(
    (root / name).is_file()
    and (root / name).read_bytes() == data
    for name, data in trusted.items()
)

overall = (
    passed == len(tests) == 21
    and unchanged == 89
    and path.read_bytes() == original
    and archive.read_bytes() == archive_bytes
)

print("\n=== STEP 140F.2C.2 FINAL SUMMARY ===")
print("TOTAL TEST CASES:", len(tests))
print("TEST CASES PASSED:", f"{passed}/{len(tests)}")
print("FAILED TESTS:", failures)
print("ORIGINAL REPOSITORY UNCHANGED:", f"{unchanged}/89")
print("ORIGINAL REPORT UNCHANGED:", path.read_bytes() == original)
print("TRUSTED ARCHIVE UNCHANGED:", archive.read_bytes() == archive_bytes)
print("FILES MODIFIED: 0")
print("IBM HARDWARE JOBS SUBMITTED: 0")
print("AGGREGATE ADVERSARIAL VALIDATION:", overall)

raise SystemExit(0 if overall else 1)