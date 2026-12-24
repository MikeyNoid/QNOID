import hashlib
import math
import zipfile
from pathlib import Path
from scipy.stats import beta, binom

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

root = Path.cwd().resolve()
archive = Path.home() / "Downloads" / "QNOID-main (20).zip"
archive_pin = "dd2c2b20fddce8cd45ee07b6fba1d9eabfd950b358d7b94cabfac3db757dd35e"

print("=== STEP 143A.2G.1 - BOUNDARY STATISTICAL VALIDATION ===")

require(root == (Path.home() / "QNOID").resolve(),
        "Unexpected repository location")

require(digest(archive.read_bytes()) == archive_pin,
        "Historical archive mismatch")

protected = {}

print()
print("=== HISTORICAL PREFLIGHT ===")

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

require(len(protected) == 159,
        "Historical inventory mismatch")

pins = {
    "test_ghz_methodology_original.py":
        "79a1f633f9db9582e8b07173e817772c62394b9925f8c2d0b4228054ed9d5813",
    "test_three_qubit_ranking_original.py":
        "5447d15dba0f82b63ca91886e22a3b49633910fb711136611312ffb11929b586",
    "test_ghz_statistics_original.py":
        "011cd9b6efc342e2f6247edb5e774b46a55fe376ab2da5e616fcb5e026dfe875",
    "test_ghz_statistics_corrected.py":
        "404c501fd3ea198b22b78c9218fda4f0c60f0ad59d610c42555e3bd9820d5c18",
    "test_native_optimisation_original.py":
        "62849fe3b71bfda37e9449f6560b3dcd3cc62ec0bd2ec82da63d6dcc326a2a87",
    "test_preparation_consistency_extension.py":
        "bf3db0ad6c50bb3c1e56e35304280b621b6a0fb983a93591600b5a88c5b9bfd3",
    "test_preparation_consistency_combined.py":
        "88266c593794632096d6f105ffb4d3755a8e280af5aa5867d9a362f986e1878f"
}

for name, expected in pins.items():
    path = root / "tests" / name
    sidecar = path.with_suffix(".sha256")

    require(digest(path.read_bytes()) == expected,
            f"Source mismatch: {name}")

    require(
        sidecar.read_bytes() ==
        f"{expected}  {name}\n".encode("ascii"),
        f"Sidecar mismatch: {name}"
    )

    require(path not in protected, "Source overlap")
    require(sidecar not in protected, "Sidecar overlap")

    protected[path] = expected
    protected[sidecar] = digest(sidecar.read_bytes())

    print("SOURCE AND SIDECAR PASS:", name)

require(len(protected) == 173,
        "Protected inventory mismatch")

ALPHA = 0.05
FAMILY_SIZE = 45
LOCAL_ALPHA = ALPHA / FAMILY_SIZE

WEIGHTS = {
    "ZZZ": 0.5,
    "XXX": 0.25,
    "XYY": 0.25,
    "YXY": 0.25,
    "YYX": 0.25
}

def interval(k, n):
    require(type(k) is int and type(n) is int,
            "Counts must be integers")

    require(n >= 2 and 0 <= k <= n,
            "Invalid binomial counts")

    lower = (
        0.0 if k == 0 else
        float(beta.ppf(LOCAL_ALPHA / 2, k, n-k+1))
    )

    upper = (
        1.0 if k == n else
        float(beta.ppf(1-LOCAL_ALPHA / 2, k+1, n-k))
    )

    require(
        math.isfinite(lower) and math.isfinite(upper),
        "Nonfinite confidence interval"
    )

    require(0 <= lower <= k/n <= upper <= 1,
            "Invalid confidence interval")

    return lower, upper

def analyse(counts):
    require(set(counts) == set(WEIGHTS),
            "Unexpected measurement settings")

    estimates = []
    lower_terms = []
    upper_terms = []
    variances = []

    for setting, weight in WEIGHTS.items():
        k, n = counts[setting]
        lower, upper = interval(k, n)
        p = k/n

        estimates.append(weight*p)
        lower_terms.append(weight*lower)
        upper_terms.append(weight*upper)
        variances.append(weight**2*p*(1-p)/(n-1))

    fidelity = math.fsum(estimates)-0.5
    lower = math.fsum(lower_terms)-0.5
    upper = math.fsum(upper_terms)-0.5

    return {
        "fidelity": fidelity,
        "lower": lower,
        "upper": upper,
        "variance": math.fsum(variances),
        "entanglement": lower > 0.5
    }

def random_mean(groups):
    require(len(groups) == 5,
            "Exactly five random controls required")

    return {
        key: math.fsum(g[key] for g in groups)/5
        for key in ("fidelity", "lower", "upper")
    }

def compare(a, b):
    lower = a["lower"]-b["upper"]
    upper = a["upper"]-b["lower"]
    difference = a["fidelity"]-b["fidelity"]

    require(lower-1e-12 <= difference <= upper+1e-12,
            "Difference outside confidence interval")

    return {
        "difference": difference,
        "lower": lower,
        "upper": upper,
        "positive": lower > 0,
        "negative": upper < 0
    }

def uniform(k, n=1000):
    return {setting: (k, n) for setting in WEIGHTS}

def close(a, b):
    return math.isclose(a, b, rel_tol=0, abs_tol=1e-12)

passed = []

def check(condition, name):
    require(condition, f"FAILED: {name}")
    passed.append(name)
    print(f"PASS {len(passed):02d}: {name}")

def rejected(function):
    try:
        function()
    except RuntimeError:
        return True
    return False

try:
    print()
    print("=== BOUNDARY CONFIDENCE INTERVALS ===")
    print("Family confidence:", 1-ALPHA)
    print("Family size:", FAMILY_SIZE)
    print("Per-circuit alpha:", LOCAL_ALPHA)

    zero = interval(0, 1000)
    perfect = interval(1000, 1000)
    near_zero = interval(1, 1000)
    near_perfect = interval(999, 1000)

    print("Zero successes:", zero)
    print("Perfect successes:", perfect)
    print("Near zero:", near_zero)
    print("Near perfect:", near_perfect)

    check(zero[0] == 0, "Zero-success lower endpoint")
    check(perfect[1] == 1, "Perfect-success upper endpoint")

    check(close(zero[1],
                1-(LOCAL_ALPHA/2)**(1/1000)),
          "Independent zero-success formula")

    check(close(perfect[0],
                (LOCAL_ALPHA/2)**(1/1000)),
          "Independent perfect-success formula")

    check(0 < near_zero[0] < 0.001 < near_zero[1] < 1,
          "Near-zero interval")

    check(0 < near_perfect[0] < 0.999 < near_perfect[1] < 1,
          "Near-perfect interval")

    check(close(near_zero[0], 1-near_perfect[1]),
          "Lower boundary symmetry")

    check(close(near_zero[1], 1-near_perfect[0]),
          "Upper boundary symmetry")

    print()
    print("=== GHZ FIDELITY BOUNDARIES ===")

    ideal = analyse(uniform(1000))
    almost = analyse(uniform(999))
    weaker = analyse(uniform(900))
    zero_counts = analyse(uniform(0))

    print("Perfect:", ideal)
    print("Near perfect:", almost)
    print("Weaker:", weaker)
    print("Zero successes:", zero_counts)

    check(close(ideal["fidelity"], 1),
          "Perfect GHZ fidelity")

    check(ideal["variance"] == 0,
          "Perfect observed variance is zero")

    check(ideal["lower"] < 1,
          "Perfect observations retain uncertainty")

    check(ideal["entanglement"],
          "Perfect GHZ witness")

    check(close(almost["fidelity"], 0.9985),
          "Near-perfect GHZ fidelity")

    check(almost["variance"] > 0,
          "Near-perfect positive variance")

    check(close(zero_counts["fidelity"], -0.5),
          "Raw estimator retained without clipping")

    check(not zero_counts["entanglement"],
          "Zero-success data do not certify entanglement")

    threshold = analyse({
        "ZZZ": (1000, 1000),
        "XXX": (500, 1000),
        "XYY": (500, 1000),
        "YXY": (500, 1000),
        "YYX": (500, 1000)
    })

    check(close(threshold["fidelity"], 0.5),
          "Entanglement threshold estimate")

    check(not threshold["entanglement"],
          "Threshold alone cannot certify entanglement")

    print()
    print("=== BOUNDARY COMPARISONS ===")

    identical = compare(ideal, ideal)
    small = compare(ideal, almost)
    clear = compare(ideal, weaker)
    reverse = compare(weaker, ideal)

    print("Identical perfect groups:", identical)
    print("Perfect versus near perfect:", small)
    print("Clear improvement:", clear)
    print("Reverse comparison:", reverse)

    check(close(identical["difference"], 0),
          "Identical perfect difference")

    check(identical["lower"] < 0 < identical["upper"],
          "Zero variance comparison retains uncertainty")

    check(not identical["positive"] and not identical["negative"],
          "Identical groups are inconclusive")

    check(small["difference"] > 0 and not small["positive"],
          "Small observed improvement remains inconclusive")

    check(close(clear["difference"], 0.15),
          "Clear improvement magnitude")

    check(clear["positive"],
          "Clear improvement supported")

    check(reverse["negative"],
          "Negative result supported")

    check(close(clear["lower"], -reverse["upper"]),
          "Difference interval reversal")

    print()
    print("=== RANDOM CONTROL COMPARISONS ===")

    controls = [
        analyse(uniform(k))
        for k in (900, 920, 940, 960, 980)
    ]

    mean = random_mean(controls)
    random_comparison = compare(ideal, mean)

    print("Five-control mean:", mean)
    print("Perfect versus random mean:", random_comparison)

    check(close(mean["fidelity"], 0.91),
          "Five-control mean fidelity")

    check(close(random_comparison["difference"], 0.09),
          "Difference against random mean")

    check(random_comparison["positive"],
          "Improvement over random mean supported")

    check(not compare(ideal, random_mean([ideal]*5))["positive"],
          "Perfect random controls remain inconclusive")

    print()
    print("=== INDEPENDENT COVERAGE CHECK ===")

    for n in (10, 100, 1000):
        intervals = [interval(k, n) for k in range(n+1)]

        minimum = 1.0

        for p in (0, 0.001, 0.01, 0.05, 0.1,
                  0.25, 0.5, 0.75, 0.9, 0.95,
                  0.99, 0.999, 1):

            coverage = math.fsum(
                float(binom.pmf(k, n, p))
                for k, (lower, upper) in enumerate(intervals)
                if lower-1e-14 <= p <= upper+1e-14
            )

            minimum = min(minimum, coverage)

        print(f"n={n}: minimum grid coverage={minimum:.12f}")

        check(minimum >= 1-LOCAL_ALPHA-1e-10,
              f"Binomial coverage grid n={n}")

    check(close(FAMILY_SIZE*LOCAL_ALPHA, ALPHA),
          "Bonferroni family error budget")

    print()
    print("=== INVALID INPUT REJECTION ===")

    check(rejected(lambda: interval(-1, 1000)),
          "Negative count rejected")

    check(rejected(lambda: interval(1001, 1000)),
          "Excess count rejected")

    check(rejected(lambda: interval(0, 0)),
          "Zero shots rejected")

    check(rejected(lambda: interval(True, 1000)),
          "Boolean count rejected")

    check(rejected(lambda: interval(1.5, 1000)),
          "Fractional count rejected")

    check(rejected(lambda: analyse({"ZZZ": (1000, 1000)})),
          "Missing settings rejected")

    check(rejected(lambda: analyse({
        **uniform(1000), "INVALID": (1000, 1000)
    })), "Unexpected setting rejected")

    check(rejected(lambda: random_mean(controls[:4])),
          "Incomplete random controls rejected")

finally:
    print()
    print("=== FINAL PROTECTED FILE VERIFICATION ===")

    unchanged = 0

    for path, expected in protected.items():
        require(digest(path.read_bytes()) == expected,
                f"Protected file changed: {path}")

        unchanged += 1
        print("UNCHANGED:", path.relative_to(root).as_posix())

    require(unchanged == 173, "Final inventory mismatch")

    require(digest(archive.read_bytes()) == archive_pin,
            "Historical archive changed")

    print("Protected files unchanged:", f"{unchanged}/173")
    print("Historical archive unchanged: PASS")

require(len(passed) == 42, "Incomplete validation tests")

print()
print("=== STEP 143A.2G.1 FINAL SUMMARY ===")
print("Historical preflight: 159/159")
print("Preserved sources and sidecars: 14/14")
print("Boundary statistical tests:", f"{len(passed)}/42")
print("Family confidence target: 95 percent")
print("Planned measurement circuits: 45")
print("Zero variance handling: PASS")
print("Near-boundary comparisons: PASS")
print("Random control comparisons: PASS")
print("Independent coverage grid: PASS")
print("Invalid input rejection: PASS")
print("Protected files unchanged: 173/173")
print("Historical archive unchanged: PASS")
print("Files created: 0")
print("Files modified: 0")
print("New hardware jobs submitted: 0")
print("BOUNDARY STATISTICAL VALIDATION: PASS")