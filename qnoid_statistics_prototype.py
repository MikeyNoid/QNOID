from pathlib import Path
from math import sqrt
from statistics import mean
from scipy.stats import norm
import json

def group_stats(group):
    score = 0.0
    variance = 0.0

    for basis in ("X", "Z"):
        counts = group[basis]["counts"]
        n = sum(counts.values())
        p = (counts.get("00", 0) + counts.get("11", 0)) / n

        score += 2 * p - 1
        variance += 4 * p * (1 - p) / (n - 1)

    return score, variance

def compare(best, control, exp, label):
    difference = best[0] - control[0]
    se = sqrt(best[1] + control[1])

    if se <= 0:
        raise ValueError("Zero standard error")

    z = difference / se
    p = float(2 * norm.sf(abs(z)))
    critical = float(norm.ppf(0.975))

    return {
        "experiment": exp,
        "comparison": label,
        "difference": difference,
        "se": se,
        "z": z,
        "p": p,
        "lower": difference - critical * se,
        "upper": difference + critical * se
    }

def holm(rows):
    ordered = sorted(rows, key=lambda row: row["p"])
    m = len(ordered)
    previous = 0.0

    for i, row in enumerate(ordered):
        adjusted = min(1.0, (m - i) * row["p"])
        previous = max(previous, adjusted)
        row["holm_p"] = previous

    return rows

primary = []
secondary = []

for number in range(5, 10):
    exp = f"{number:03d}"

    files = list(
        Path.cwd().glob(f"experiment_{exp}_*results*.json")
    )

    if len(files) != 1:
        raise RuntimeError(f"Missing or ambiguous experiment {exp}")

    data = json.loads(files[0].read_text(encoding="utf-8"))

    groups = {
        name: group_stats(group)
        for name, group in data["measurements"].items()
    }

    best = groups["best"]

    primary.append(
        compare(best, groups["default"], exp, "default")
    )

    random_names = sorted(
        name for name in groups
        if name == "random" or name.startswith("random_")
    )

    if not random_names:
        raise RuntimeError("Missing random controls")

    for name in random_names:
        secondary.append(
            compare(best, groups[name], exp, name)
        )

    if len(random_names) > 1:
        k = len(random_names)

        random_mean = (
            mean(groups[name][0] for name in random_names),
            sum(groups[name][1] for name in random_names) / k**2
        )

        secondary.append(
            compare(best, random_mean, exp, "random_mean")
        )

def report(title, rows):
    holm(rows)

    print(f"\n=== {title} ===")

    for row in rows:
        significant = row["holm_p"] < 0.05

        print(
            f"EXP {row['experiment']} | "
            f"{row['comparison']:12s} | "
            f"diff={row['difference']:+.6f} | "
            f"p={row['p']:.6g} | "
            f"Holm p={row['holm_p']:.6g}"
        )

        print(
            f"  Unadjusted 95% CI: "
            f"[{row['lower']:.6f}, {row['upper']:.6f}]"
        )

        print("  ADJUSTED SIGNIFICANCE:", significant)

    positive = sum(
        row["holm_p"] < 0.05 and row["difference"] > 0
        for row in rows
    )

    print("TOTAL COMPARISONS:", len(rows))
    print("SIGNIFICANT POSITIVE DIFFERENCES:", positive)

report("PRIMARY FAMILY - DEFAULT COMPARISONS", primary)
report("EXPLORATORY FAMILY - RANDOM COMPARISONS", secondary)

print("\n=== MULTIPLE COMPARISON PROTOTYPE ===")
print("PRIMARY COMPARISONS:", len(primary))
print("EXPLORATORY COMPARISONS:", len(secondary))
print("TOTAL COMPARISONS:", len(primary) + len(secondary))
print(
    "STATISTICAL PROTOTYPE PASS:",
    len(primary) == 5 and len(secondary) == 10
)
