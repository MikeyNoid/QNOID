import hashlib
import zipfile
import random
import math
from pathlib import Path
from itertools import permutations

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

print("=== STEP 143A.2C - THREE-QUBIT RANKING VALIDATION ===")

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

def valid_error(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and 0 <= value <= 1
    )

def normalise_edges(cz_errors):
    edges = {}

    for pair, error in cz_errors.items():
        if len(pair) != 2 or pair[0] == pair[1]:
            continue

        if not valid_error(error):
            continue

        key = tuple(sorted(pair))
        value = float(error)

        if key not in edges or value < edges[key]:
            edges[key] = value

    return edges

def rank_chains(readout, cz_errors):
    edges = normalise_edges(cz_errors)
    adjacency = {}

    for a, b in edges:
        adjacency.setdefault(a, set()).add(b)
        adjacency.setdefault(b, set()).add(a)

    rows = []

    for b in sorted(adjacency):
        neighbours = sorted(adjacency[b])

        for i, a in enumerate(neighbours):
            for c in neighbours[i + 1:]:

                chain = (a, b, c)

                if not all(
                    valid_error(readout.get(q))
                    for q in chain
                ):
                    continue

                gate_errors = [
                    edges[tuple(sorted((a, b)))],
                    edges[tuple(sorted((b, c)))]
                ]

                readout_errors = [
                    float(readout[q]) for q in chain
                ]

                score = math.fsum(
                    gate_errors + readout_errors
                )

                rows.append({
                    "chain": list(chain),
                    "cz_errors": gate_errors,
                    "readout_errors": readout_errors,
                    "score": score
                })

    return sorted(
        rows,
        key=lambda row: (
            row["score"],
            row["chain"]
        )
    )

def select_random_chains(ranks, excluded, count, seed):
    candidates = [
        row for row in ranks
        if tuple(row["chain"]) not in excluded
    ]

    if not 1 <= count <= len(candidates):
        raise ValueError("Insufficient eligible chains")

    return random.Random(seed).sample(candidates, count)

print()
print("=== SYNTHETIC CALIBRATION DATA ===")

readout = {
    0: 0.01,
    1: 0.01,
    2: 0.01,
    3: 0.10,
    4: 0.10,
    5: 0.10,
    6: 0.02,
    7: 0.02
}

cz = {
    (0, 1): 0.005,
    (1, 2): 0.005,
    (2, 3): 0.04,
    (3, 4): 0.20,
    (4, 5): 0.20,
    (1, 6): 0.01,
    (6, 7): 0.01,
    (2, 7): 0.03
}

ranks = rank_chains(readout, cz)

for index, row in enumerate(ranks, 1):
    print(
        f"Rank {index:02d}:",
        row["chain"],
        "score:",
        round(row["score"], 10)
    )

print()
print("=== RANKING VALIDATION TESTS ===")

checks = 0

def check(condition, name):
    global checks
    require(condition, name)
    checks += 1
    print(f"PASS [{checks:02d}]: {name}")

check(ranks[0]["chain"] == [0, 1, 2],
      "Expected best chain")

check(math.isclose(ranks[0]["score"], 0.04),
      "Expected best score")

check(ranks[-1]["chain"] == [3, 4, 5],
      "Expected worst chain")

check(math.isclose(ranks[-1]["score"], 0.70),
      "Expected worst score")

check(all(
    len(set(row["chain"])) == 3
    for row in ranks
), "Three distinct qubits per chain")

check(len({
    tuple(row["chain"]) for row in ranks
}) == len(ranks), "No duplicate chains")

edges = normalise_edges(cz)

check(all(
    tuple(sorted((a, b))) in edges
    and tuple(sorted((b, c))) in edges
    for a, b, c in (
        row["chain"] for row in ranks
    )
), "All chains physically connected")

check(all(
    ranks[i]["score"] <= ranks[i + 1]["score"]
    for i in range(len(ranks) - 1)
), "Ascending calibration ranking")

expected_chains = set()

for a, b, c in permutations(readout, 3):
    if a >= c:
        continue

    if (
        tuple(sorted((a, b))) in edges
        and tuple(sorted((b, c))) in edges
    ):
        expected_chains.add((a, b, c))

check({
    tuple(row["chain"]) for row in ranks
} == expected_chains,
      "Independent exhaustive enumeration agrees")

reverse_cz = {
    (b, a): error
    for (a, b), error in cz.items()
}

check(rank_chains(readout, reverse_cz) == ranks,
      "Reversed CZ edge representation")

duplicate_cz = dict(cz)
duplicate_cz[(1, 0)] = 0.005

check(rank_chains(readout, duplicate_cz) == ranks,
      "Duplicate directional edge handling")

check(rank_chains(
    dict(reversed(list(readout.items()))),
    dict(reversed(list(cz.items())))
) == ranks, "Deterministic input ordering")

invalid_readout = dict(readout)
invalid_readout[1] = None

check(all(
    1 not in row["chain"]
    for row in rank_chains(invalid_readout, cz)
), "Missing readout calibration excluded")

invalid_readout[1] = float("nan")

check(all(
    1 not in row["chain"]
    for row in rank_chains(invalid_readout, cz)
), "Non-finite readout calibration excluded")

invalid_cz = dict(cz)
invalid_cz[(0, 1)] = float("inf")

check(all(
    tuple(sorted((a, b))) != (0, 1)
    and tuple(sorted((b, c))) != (0, 1)
    for a, b, c in (
        row["chain"]
        for row in rank_chains(readout, invalid_cz)
    )
), "Non-finite CZ calibration excluded")

check(rank_chains(readout, {}) == [],
      "Disconnected topology produces no chains")

check(not any(
    valid_error(value)
    for value in (
        None, True, False, -0.1, 1.1,
        float("nan"), float("inf"), "0.01"
    )
), "Invalid calibration values rejected")

excluded = {
    tuple(ranks[0]["chain"]),
    tuple(ranks[-1]["chain"])
}

selected = select_random_chains(
    ranks, excluded, 5, 5012
)

keys = [tuple(row["chain"]) for row in selected]

check(len(keys) == 5,
      "Five random controls selected")

check(len(set(keys)) == 5,
      "Distinct random controls")

check(not set(keys).intersection(excluded),
      "Excluded controls not sampled")

check(selected == select_random_chains(
    ranks, excluded, 5, 5012
), "Seeded selection reproducible")

try:
    select_random_chains(
        ranks, excluded, len(ranks) + 1, 5012
    )
except ValueError:
    rejected = True
else:
    rejected = False

check(rejected, "Insufficient candidates rejected")

print()
print("=== RANDOM CONTROL SELECTION ===")

for index, row in enumerate(selected, 1):
    print(
        f"random_{index:02d}:",
        row["chain"],
        "score:",
        round(row["score"], 10)
    )

print()
print("=== POST-VALIDATION VERIFICATION ===")

for path, expected in protected.items():
    require(digest(path.read_bytes()) == expected,
            f"Protected file changed: {path}")

    print("UNCHANGED:", path.relative_to(root).as_posix())

require(digest(archive.read_bytes()) == archive_pin,
        "Historical archive changed")

require(checks == 22, "Unexpected test count")

print()
print("=== STEP 143A.2C FINAL SUMMARY ===")
print("Historical repository preflight: PASS")
print("Eligible synthetic chains:", len(ranks))
print("Best chain:", ranks[0]["chain"])
print("Best calibration score:", round(ranks[0]["score"], 10))
print("Worst chain:", ranks[-1]["chain"])
print("Worst calibration score:", round(ranks[-1]["score"], 10))
print("Independent exhaustive enumeration: PASS")
print(f"Ranking validation tests: {checks}/22")
print("Random controls selected: 5")
print("Protected repository files unchanged: 159/159")
print("Historical archive unchanged: PASS")
print("Files created: 0")
print("Files modified: 0")
print("New hardware jobs submitted: 0")
print("THREE-QUBIT RANKING VALIDATION: PASS")