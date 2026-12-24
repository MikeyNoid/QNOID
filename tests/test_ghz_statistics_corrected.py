import hashlib
import zipfile
import math
from pathlib import Path

import numpy as np
from scipy.stats import beta, norm

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

print("=== STEP 143A.2D - GHZ STATISTICAL VALIDATION ===")

root = Path.cwd().resolve()
archive = Path.home() / "Downloads" / "QNOID-main (20).zip"

archive_pin = "dd2c2b20fddce8cd45ee07b6fba1d9eabfd950b358d7b94cabfac3db757dd35e"

require(root == (Path.home() / "QNOID").resolve(),
        "Unexpected repository location")

require(digest(archive.read_bytes()) == archive_pin,
        "Trusted archive mismatch")

protected = {}

with zipfile.ZipFile(archive) as z:
    for entry in z.infolist():
        if entry.is_dir():
            continue

        relative = Path(*Path(entry.filename).parts[1:])
        path = (root / relative).resolve()

        require(path.is_relative_to(root), "Unsafe path")
        require(path not in protected, "Duplicate path")

        expected = digest(z.read(entry))

        require(digest(path.read_bytes()) == expected,
                f"Historical mismatch: {relative}")

        protected[path] = expected
        print("PREFLIGHT PASS:", relative.as_posix())

require(len(protected) == 159, "Unexpected file count")

settings = ("ZZZ", "XXX", "XYY", "YXY", "YYX")

def binomial_interval(k, n, alpha):
    require(type(k) is int and type(n) is int,
            "Counts must be integers")
    require(n >= 2 and 0 <= k <= n,
            "Invalid measurement counts")
    require(0 < alpha < 1,
            "Invalid significance level")

    lower = (
        0.0 if k == 0
        else float(beta.ppf(alpha / 2, k, n - k + 1))
    )

    upper = (
        1.0 if k == n
        else float(beta.ppf(
            1 - alpha / 2, k + 1, n - k
        ))
    )

    return lower, upper

def analyse(counts, alpha=0.05):
    require(set(counts) == set(settings),
            "Incorrect measurement settings")

    require(0 < alpha < 1,
            "Invalid significance level")

    score = -0.5
    lower = -0.5
    upper = -0.5
    variance = 0.0

    for setting in settings:
        k, n = counts[setting]

        lo, hi = binomial_interval(k, n, alpha / 5)

        p = k / n
        weight = 0.5 if setting == "ZZZ" else 0.25

        score += weight * p
        lower += weight * lo
        upper += weight * hi

        variance += (
            weight**2 * p * (1 - p) / (n - 1)
        )

    return {
        "fidelity": float(score),
        "ci_lower": float(lower),
        "ci_upper": float(upper),
        "sampling_variance": float(variance),
        "entanglement_certified": bool(lower > 0.5)
    }

def compare(a, b):
    difference = a["fidelity"] - b["fidelity"]

    variance = (
        a["sampling_variance"]
        + b["sampling_variance"]
    )

    require(variance > 0,
            "Degenerate normal approximation")

    se = math.sqrt(variance)
    z = difference / se
    critical = float(norm.ppf(0.975))

    return {
        "difference": difference,
        "standard_error": se,
        "z": z,
        "p": float(2 * norm.sf(abs(z))),
        "ci_lower": difference - critical * se,
        "ci_upper": difference + critical * se
    }

def holm(p_values):
    require(len(p_values) > 0, "Empty p-value family")

    require(all(
        math.isfinite(p) and 0 <= p <= 1
        for p in p_values
    ), "Invalid p-values")

    ordered = sorted(
        enumerate(p_values),
        key=lambda item: item[1]
    )

    adjusted = [0.0] * len(p_values)
    previous = 0.0
    m = len(p_values)

    for rank, (index, p) in enumerate(ordered):
        value = min(1.0, (m - rank) * p)
        previous = max(previous, value)
        adjusted[index] = previous

    return adjusted

def synthetic(z, x, xyy, yxy, yyx):
    return {
        "ZZZ": (z, 1000),
        "XXX": (x, 1000),
        "XYY": (xyy, 1000),
        "YXY": (yxy, 1000),
        "YYX": (yyx, 1000)
    }

checks = 0

def check(condition, name):
    global checks
    require(condition, name)
    checks += 1
    print(f"PASS [{checks:02d}]: {name}")

def close(a, b):
    return math.isclose(
        a, b, rel_tol=0, abs_tol=1e-10
    )

print()
print("=== SYNTHETIC GHZ STATISTICS ===")

cases = {
    "ideal": synthetic(1000, 1000, 1000, 1000, 1000),
    "best": synthetic(980, 970, 960, 950, 940),
    "default": synthetic(900, 850, 840, 830, 820),
    "native": synthetic(960, 940, 930, 920, 910),
    "classical": synthetic(1000, 500, 500, 500, 500),
    "opposite": synthetic(1000, 0, 0, 0, 0),
    "mixed": synthetic(250, 500, 500, 500, 500)
}

results = {}

for name, counts in cases.items():
    result = analyse(counts)
    results[name] = result

    print()
    print("Group:", name)

    for setting, (k, n) in counts.items():
        print(f"  {setting}: favourable={k}/{n}")

    for key, value in result.items():
        print(f"  {key}: {value}")

print()
print("=== STATISTICAL VALIDATION TESTS ===")

check(close(results["ideal"]["fidelity"], 1),
      "Ideal fidelity")

check(close(results["best"]["fidelity"], 0.945),
      "Best synthetic fidelity")

check(close(results["default"]["fidelity"], 0.785),
      "Default synthetic fidelity")

check(close(results["native"]["fidelity"], 0.905),
      "Native synthetic fidelity")

check(close(results["classical"]["fidelity"], 0.5),
      "Classical mixture fidelity")

check(close(results["opposite"]["fidelity"], 0),
      "Opposite phase fidelity")

check(close(results["mixed"]["fidelity"], 0.125),
      "Maximally mixed fidelity")

check(results["ideal"]["entanglement_certified"],
      "Ideal entanglement certified")

check(results["best"]["entanglement_certified"],
      "High-fidelity entanglement certified")

check(not results["classical"]["entanglement_certified"],
      "Classical mixture not certified")

check(not results["opposite"]["entanglement_certified"],
      "Opposite phase not certified by target witness")

check(not results["mixed"]["entanglement_certified"],
      "Mixed state not certified")

check(all(
    row["ci_lower"] <= row["fidelity"] <= row["ci_upper"]
    for row in results.values()
), "All estimates inside confidence intervals")

check(all(
    row["sampling_variance"] >= 0
    for row in results.values()
), "Non-negative sampling variances")

check(close(results["ideal"]["sampling_variance"], 0),
      "Ideal boundary variance")

check(results["ideal"]["ci_lower"] < 1,
      "Finite-shot uncertainty at ideal boundary")

check(results["opposite"]["ci_upper"] > 0,
      "Finite-shot uncertainty at opposite boundary")

lo, hi = binomial_interval(0, 1000, 0.01)

check(lo == 0 and 0 < hi < 1,
      "Zero-success binomial boundary")

lo, hi = binomial_interval(1000, 1000, 0.01)

check(0 < lo < 1 and hi == 1,
      "All-success binomial boundary")

print()
print("=== SYNTHETIC RANDOM CONTROLS ===")

random_counts = [
    synthetic(920, 880, 870, 860, 850),
    synthetic(940, 900, 890, 880, 870),
    synthetic(880, 840, 830, 820, 810),
    synthetic(960, 930, 920, 910, 900),
    synthetic(900, 860, 850, 840, 830)
]

random_results = [
    analyse(counts) for counts in random_counts
]

for index, result in enumerate(random_results, 1):
    print(f"random_{index:02d}: {result}")

random_mean = {
    "fidelity": math.fsum(
        r["fidelity"] for r in random_results
    ) / 5,
    "sampling_variance": math.fsum(
        r["sampling_variance"] for r in random_results
    ) / 25
}

print("Random mean:", random_mean)

check(close(random_mean["fidelity"], 0.827),
      "Random mean fidelity")

comparisons = [
    compare(results["best"], results["default"]),
    compare(results["best"], random_mean),
    compare(results["best"], results["native"])
]

adjusted = holm([row["p"] for row in comparisons])

print()
print("=== PLANNED COMPARISONS ===")

for name, row, p_adjusted in zip(
    ["best-default", "best-random-mean", "best-native"],
    comparisons,
    adjusted
):
    print()
    print("Comparison:", name)

    for key, value in row.items():
        print(f"  {key}: {value}")

    print("  Holm adjusted p:", p_adjusted)
    print(
        "  Statistical support:",
        row["difference"] > 0 and p_adjusted < 0.05
    )

check(close(comparisons[0]["difference"], 0.16),
      "Primary difference")

check(close(comparisons[1]["difference"], 0.118),
      "Secondary difference")

check(close(comparisons[2]["difference"], 0.04),
      "Native comparison difference")

check(all(
    row["standard_error"] > 0
    for row in comparisons
), "Positive comparison standard errors")

check(all(
    p >= row["p"]
    for p, row in zip(adjusted, comparisons)
), "Holm adjustment never reduces p-values")

known = holm([0.01, 0.04, 0.03])

check(np.allclose(
    known, [0.03, 0.06, 0.06],
    rtol=0, atol=1e-12
), "Independent known Holm example")

reverse = compare(
    results["default"], results["best"]
)

check(close(
    reverse["difference"],
    -comparisons[0]["difference"]
), "Reversed comparison direction")

check(close(reverse["p"], comparisons[0]["p"]),
      "Two-sided comparison symmetry")

try:
    analyse(synthetic(1001, 900, 900, 900, 900))
except RuntimeError:
    rejected = True
else:
    rejected = False

check(rejected, "Invalid counts rejected")

try:
    compare(results["ideal"], results["ideal"])
except RuntimeError:
    rejected = True
else:
    rejected = False

check(rejected, "Degenerate comparison rejected")

print()
print("=== POST-VALIDATION VERIFICATION ===")

for path, expected in protected.items():
    require(digest(path.read_bytes()) == expected,
            f"Protected file changed: {path}")

    print("UNCHANGED:", path.relative_to(root).as_posix())

require(digest(archive.read_bytes()) == archive_pin,
        "Historical archive changed")

require(checks == 30, "Unexpected test count")

print()
print("=== STEP 143A.2D FINAL SUMMARY ===")
print("Historical repository preflight: PASS")
print("Synthetic reference groups:", len(results))
print("Measurement settings: 5")
print("Confidence interval methodology: PASS")
print("Entanglement witness threshold: PASS")
print("Random mean calculation: PASS")
print("Planned comparisons:", len(comparisons))
print("Holm correction: PASS")
print(f"Statistical validation tests: {checks}/30")
print("Protected repository files unchanged: 159/159")
print("Historical archive unchanged: PASS")
print("Files created: 0")
print("Files modified: 0")
print("New hardware jobs submitted: 0")
print("GHZ STATISTICAL VALIDATION: PASS")