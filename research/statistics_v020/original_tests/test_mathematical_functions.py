from pathlib import Path
from math import sqrt, isclose
from scipy.stats import norm
import hashlib
import ast

root = Path.cwd()

path = root / "qnoid_statistics_v010.py"

original = path.read_bytes()

expected_hash = (
    "b3f400093169f276d5648dec54ef2475d7d8627f2241ab11ddac3a2a82b61c09"
)

if hashlib.sha256(original).hexdigest() != expected_hash:
    raise SystemExit("STOP: Software fingerprint mismatch.")

print("STATISTICAL SOFTWARE FINGERPRINT: PASS")

tree = ast.parse(original.decode("utf-8"))

names = {"group_stats", "compare", "holm"}

functions = [
    node for node in tree.body
    if isinstance(node, ast.FunctionDef)
    and node.name in names
]

if {node.name for node in functions} != names:
    raise SystemExit("STOP: Required functions missing.")

namespace = {
    "sqrt": sqrt,
    "norm": norm
}

module = ast.Module(
    body=functions,
    type_ignores=[]
)

exec(
    compile(module, "<statistical-functions>", "exec"),
    namespace
)

group_stats = namespace["group_stats"]
compare = namespace["compare"]
holm = namespace["holm"]

print("MATHEMATICAL FUNCTIONS RECOVERED: 3/3")

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def close(actual, expected):
    require(
        isclose(
            actual,
            expected,
            rel_tol=1e-9,
            abs_tol=1e-12
        ),
        f"Expected {expected}, received {actual}"
    )

def make_group(x, z):
    return {
        "X": {"counts": x},
        "Z": {"counts": z}
    }

def check_group(group, expected_score, expected_variance):
    score, variance = group_stats(group)

    close(score, expected_score)
    close(variance, expected_variance)

def check_holm(values, expected):
    rows = [
        {"id": index, "p": value}
        for index, value in enumerate(values)
    ]

    result = holm(rows)

    require(
        [row["id"] for row in result]
        == list(range(len(values))),
        "Original row order changed"
    )

    require(
        len(result) == len(expected),
        "Unexpected Holm result length"
    )

    for row, target in zip(result, expected):
        close(row["holm_p"], target)

def positive_comparison():
    result = compare(
        (1.8, 0.01),
        (1.6, 0.03),
        "TEST",
        "default"
    )

    close(result["difference"], 0.2)
    close(result["se"], 0.2)
    close(result["z"], 1.0)
    close(result["p"], 0.31731050786291415)
    close(result["lower"], -0.1919927969080108)
    close(result["upper"], 0.5919927969080108)

    require(
        result["experiment"] == "TEST"
        and result["comparison"] == "default",
        "Comparison identity changed"
    )

def negative_comparison():
    result = compare(
        (1.6, 0.03),
        (1.8, 0.01),
        "TEST",
        "default"
    )

    close(result["difference"], -0.2)
    close(result["se"], 0.2)
    close(result["z"], -1.0)
    close(result["p"], 0.31731050786291415)

def equal_comparison():
    result = compare(
        (1.8, 0.02),
        (1.8, 0.02),
        "TEST",
        "default"
    )

    close(result["difference"], 0.0)
    close(result["z"], 0.0)
    close(result["p"], 1.0)

def zero_standard_error():
    try:
        compare(
            (2.0, 0.0),
            (2.0, 0.0),
            "TEST",
            "default"
        )
    except ValueError as error:
        require(
            "Zero standard error" in str(error),
            "Unexpected rejection reason"
        )
        return

    raise AssertionError("Zero standard error accepted")

tests = [
    (
        "Perfect positive correlations",
        lambda: check_group(
            make_group({"00": 100}, {"11": 100}),
            2.0, 0.0
        )
    ),
    (
        "Perfect negative correlations",
        lambda: check_group(
            make_group({"01": 100}, {"10": 100}),
            -2.0, 0.0
        )
    ),
    (
        "Opposite deterministic correlations",
        lambda: check_group(
            make_group({"00": 100}, {"01": 100}),
            0.0, 0.0
        )
    ),
    (
        "Balanced measurement outcomes",
        lambda: check_group(
            make_group(
                {"00": 50, "01": 50},
                {"11": 50, "10": 50}
            ),
            0.0, 2 / 99
        )
    ),
    (
        "Mixed correlation outcomes",
        lambda: check_group(
            make_group(
                {"00": 75, "01": 25},
                {"11": 75, "10": 25}
            ),
            1.0, 1.5 / 99
        )
    ),
    (
        "Unequal basis sample sizes",
        lambda: check_group(
            make_group(
                {"00": 75, "01": 25},
                {"11": 150, "10": 50}
            ),
            1.0, 0.75 / 99 + 0.75 / 199
        )
    ),
    (
        "Positive comparison",
        positive_comparison
    ),
    (
        "Negative comparison",
        negative_comparison
    ),
    (
        "Equal score comparison",
        equal_comparison
    ),
    (
        "Zero standard error rejection",
        zero_standard_error
    ),
    (
        "Holm known reference example",
        lambda: check_holm(
            [0.01, 0.04, 0.03, 0.002],
            [0.03, 0.06, 0.06, 0.008]
        )
    ),
    (
        "Holm tied p-values",
        lambda: check_holm(
            [0.01, 0.01, 0.04],
            [0.03, 0.03, 0.04]
        )
    ),
    (
        "Holm upper probability cap",
        lambda: check_holm(
            [0.6, 0.7, 0.9],
            [1.0, 1.0, 1.0]
        )
    ),
    (
        "Holm single comparison",
        lambda: check_holm(
            [0.04],
            [0.04]
        )
    ),
    (
        "Holm empty comparison family",
        lambda: check_holm([], [])
    ),
    (
        "Holm zero and unit probabilities",
        lambda: check_holm(
            [1.0, 0.0, 0.02],
            [1.0, 0.0, 0.04]
        )
    )
]

print("\n=== MATHEMATICAL FUNCTION TESTS ===")

passed = 0
failures = []

for index, (name, test) in enumerate(tests, start=1):
    try:
        test()
        passed += 1

        print(f"{index:02d}. {name}: PASS")

    except Exception as error:
        failures.append(name)

        print(f"{index:02d}. {name}: FAIL")
        print("    Reason:", error)

unchanged = path.read_bytes() == original

overall = (
    len(tests) == 16
    and passed == 16
    and unchanged
)

print("\n=== STEP 140E.1 FINAL SUMMARY ===")
print("MATHEMATICAL FUNCTIONS TESTED: 3/3")
print("TOTAL TEST CASES:", len(tests))
print("TEST CASES PASSED:", f"{passed}/{len(tests)}")
print("FAILED TESTS:", failures)
print("ORIGINAL SOFTWARE UNCHANGED:", unchanged)
print("FILES MODIFIED: 0")
print("IBM HARDWARE JOBS SUBMITTED: 0")
print("MATHEMATICAL FUNCTION VALIDATION:", overall)

raise SystemExit(0 if overall else 1)