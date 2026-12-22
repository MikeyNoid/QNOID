from pathlib import Path
from copy import deepcopy
from contextlib import redirect_stdout
import hashlib
import io
import os
import ast
import json
import math

root = Path.cwd()
path = root / "qnoid_statistical_report_v010.json"

expected_hash = (
    "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904"
)

original = path.read_bytes()

if hashlib.sha256(original).hexdigest() != expected_hash:
    raise SystemExit("STOP: Original report fingerprint mismatch.")

command = os.environ["QNOID_STRUCTURE_PROTOTYPE"]

source = command.split("@'", 1)[1].rsplit("'@", 1)[0]
source = source.strip()

tree = ast.parse(source)

functions = [
    node for node in tree.body
    if isinstance(node, ast.FunctionDef)
]

expected_functions = {
    "require",
    "unique_object",
    "reject_constant",
    "strict_load",
    "exact_keys",
    "finite_number",
    "exact_identities",
    "validate_structure"
}

if {node.name for node in functions} != expected_functions:
    raise SystemExit("STOP: Unexpected prototype functions.")

from collections import Counter

namespace = {
    "Counter": Counter,
    "json": json,
    "math": math
}

module = ast.Module(body=functions, type_ignores=[])

exec(
    compile(module, "<verified-prototype>", "exec"),
    namespace
)

strict_load = namespace["strict_load"]
validate_structure = namespace["validate_structure"]

genuine = strict_load(original)

print("PROTOTYPE RECOVERY: PASS")
print("FUNCTIONS RECOVERED:", len(functions))
print("ORIGINAL REPORT FINGERPRINT: PASS")

tests = []

def add_test(name, mutation, expected_error):
    tests.append((name, mutation, expected_error))

add_test(
    "Genuine report",
    lambda r: None,
    None
)

add_test(
    "Missing experiment",
    lambda r: r["experiments"].pop(),
    "Missing or unexpected identities"
)

add_test(
    "Duplicate experiment",
    lambda r: r["experiments"].append(
        deepcopy(r["experiments"][0])
    ),
    "Duplicate identities"
)

add_test(
    "Duplicate evidence identity",
    lambda r: r["evidence"].append(
        deepcopy(r["evidence"][0])
    ),
    "Duplicate identities"
)

add_test(
    "Incorrect processor identity",
    lambda r: r["experiments"][0].update(
        backend="incorrect_backend"
    ),
    "Backend mismatch"
)

add_test(
    "Missing measurement group",
    lambda r: r["experiments"][0]["groups"].pop("best"),
    "Unexpected or missing fields"
)

add_test(
    "Unexpected measurement group",
    lambda r: r["experiments"][0]["groups"].update(
        unexpected={"score": 1.0, "sampling_variance": 0.1}
    ),
    "Unexpected or missing fields"
)

add_test(
    "Missing default comparison",
    lambda r: r["default_comparisons"].pop(),
    "Missing or unexpected identities"
)

add_test(
    "Duplicate default comparison",
    lambda r: r["default_comparisons"].__setitem__(
        1, deepcopy(r["default_comparisons"][0])
    ),
    "Duplicate identities"
)

add_test(
    "Missing random comparison",
    lambda r: r["exploratory_random_comparisons"].pop(),
    "Missing or unexpected identities"
)

add_test(
    "Duplicate random comparison",
    lambda r: r["exploratory_random_comparisons"].__setitem__(
        1, deepcopy(r["exploratory_random_comparisons"][0])
    ),
    "Duplicate identities"
)

add_test(
    "Incorrect comparison identity",
    lambda r: r["default_comparisons"][0].update(
        comparison="random"
    ),
    "Missing or unexpected identities"
)

add_test(
    "Duplicate JSON key",
    lambda r: b'{"version":"0.1.0","version":"fake"}',
    "Duplicate JSON key"
)

add_test(
    "NaN numerical value",
    lambda r: r["default_comparisons"][0].update(
        difference=float("nan")
    ),
    "Invalid JSON constant"
)

add_test(
    "Infinite numerical value",
    lambda r: r["default_comparisons"][0].update(
        difference=float("inf")
    ),
    "Invalid JSON constant"
)

add_test(
    "Boolean substituted for number",
    lambda r: r["default_comparisons"][0].update(
        difference=True
    ),
    "Invalid numeric value"
)

add_test(
    "Negative sampling variance",
    lambda r: r["experiments"][0]["groups"]["best"].update(
        sampling_variance=-0.1
    ),
    "Negative sampling variance"
)

add_test(
    "Invalid p-value",
    lambda r: r["default_comparisons"][0].update(
        p=1.5
    ),
    "Invalid p-value"
)

add_test(
    "Invalid confidence interval",
    lambda r: r["default_comparisons"][0].update(
        lower=10.0
    ),
    "Invalid confidence interval"
)

add_test(
    "Missing comparison field",
    lambda r: r["default_comparisons"][0].pop("se"),
    "Unexpected or missing fields"
)

print("\n=== STRUCTURAL ADVERSARIAL TESTS ===")

passed = 0
failures = []

for index, (name, mutation, expected_error) in enumerate(
    tests, start=1
):
    candidate = deepcopy(genuine)
    replacement = mutation(candidate)

    payload = (
        replacement
        if isinstance(replacement, bytes)
        else json.dumps(candidate).encode("utf-8")
    )

    actual_error = None

    try:
        with redirect_stdout(io.StringIO()):
            parsed = strict_load(payload)
            validate_structure(parsed)

    except Exception as error:
        actual_error = str(error)

    success = (
        actual_error is None
        if expected_error is None
        else (
            actual_error is not None
            and expected_error in actual_error
        )
    )

    print(
        f"{index:02d}. {name}:",
        "PASS" if success else "FAIL"
    )

    if actual_error is not None:
        print("    Rejection:", actual_error)

    if success:
        passed += 1
    else:
        failures.append(name)

unchanged = path.read_bytes() == original

overall = (
    len(tests) == 20
    and passed == 20
    and unchanged
)

print("\n=== STEP 140C.2B FINAL SUMMARY ===")
print("TOTAL TEST CASES:", len(tests))
print("TEST CASES PASSED:", f"{passed}/{len(tests)}")
print("FAILED TESTS:", failures)
print("ORIGINAL REPORT UNCHANGED:", unchanged)
print("FILES MODIFIED: 0")
print("IBM HARDWARE JOBS SUBMITTED: 0")
print("STRUCTURAL ADVERSARIAL VALIDATION:", overall)

raise SystemExit(0 if overall else 1)