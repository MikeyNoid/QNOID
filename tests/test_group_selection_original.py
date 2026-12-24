import hashlib
from pathlib import Path
import smartselect_v040_core as ss

print("=== STEP 143A.3F.2A - GROUP SELECTION VALIDATION ===")

core = Path("smartselect_v040_core.py")
sidecar = core.with_suffix(".sha256")
archive = Path.home() / "Downloads" / "QNOID-main (20).zip"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

core_pin = "cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b"

archive_pin = "dd2c2b20fddce8cd45ee07b6fba1d9eabfd950b358d7b94cabfac3db757dd35e"

require(digest(core) == core_pin,
        "Core fingerprint mismatch")

require(digest(archive) == archive_pin,
        "Archive fingerprint mismatch")

require(
    sidecar.read_bytes() ==
    f"{core_pin}  {core.name}\n".encode("ascii"),
    "Core sidecar mismatch"
)

protected = {
    path: digest(path)
    for path in (core, sidecar, archive)
}

checks = []

def check(condition, label):
    require(condition, label)
    checks.append(label)
    print(f"PASS {len(checks):02d}: {label}")

def canonical(chain):
    chain = tuple(chain)

    require(
        len(chain) == 3 and len(set(chain)) == 3,
        "Invalid chain"
    )

    return min(chain, chain[::-1])

def select_groups(ranks, default, native, seed):
    keys = {
        tuple(row["chain"]): row
        for row in ranks
    }

    require(len(keys) == len(ranks),
            "Duplicate ranked chains")

    require(len(ranks) >= 9,
            "Insufficient ranked chains")

    default_key = canonical(default)
    native_key = canonical(native)

    require(default_key in keys,
            "Default chain not eligible")

    require(native_key in keys,
            "Native chain not eligible")

    groups = {
        "default": list(default),
        "best": list(ranks[0]["chain"]),
        "worst": list(ranks[-1]["chain"]),
        "native": list(native)
    }

    excluded = {
        canonical(chain)
        for chain in groups.values()
    }

    selected = ss.select_random_chains(
        ranks, excluded, 5, seed
    )

    for i, row in enumerate(selected, 1):
        groups[f"random_{i:02d}"] = list(row["chain"])

    overlaps = []

    names = list(groups)

    for i, first in enumerate(names):
        for second in names[i+1:]:
            if canonical(groups[first]) == canonical(groups[second]):
                overlaps.append([first, second])

    return groups, overlaps, excluded

try:
    print()
    print("=== SYNTHETIC CALIBRATION ===")

    readout = {
        q: 0.001 * (q + 1)
        for q in range(20)
    }

    cz_errors = {
        (q, q+1): 0.002 * (q+1)
        for q in range(19)
    }

    ranks = ss.rank_chains(readout, cz_errors)

    check(len(ranks) == 18,
          "Expected 18 eligible chains")

    check(ranks[0]["chain"] == [0, 1, 2],
          "Correct best chain")

    check(ranks[-1]["chain"] == [17, 18, 19],
          "Correct worst chain")

    check(canonical([7, 6, 5]) == (5, 6, 7),
          "Reversed chain canonicalisation")

    print()
    print("=== DISTINCT GROUP SCENARIO ===")

    groups, overlaps, excluded = select_groups(
        ranks, [4, 3, 2], [7, 8, 9], 5012
    )

    check(len(groups) == 9,
          "Nine experimental groups")

    check(groups["default"] == [4, 3, 2],
          "Default orientation preserved")

    check(groups["native"] == [7, 8, 9],
          "Native orientation preserved")

    random_keys = [
        canonical(chain)
        for name, chain in groups.items()
        if name.startswith("random_")
    ]

    check(len(random_keys) == 5,
          "Five random controls")

    check(len(set(random_keys)) == 5,
          "Random controls distinct")

    check(not set(random_keys).intersection(excluded),
          "Named strategy exclusions respected")

    check(not overlaps,
          "No unexpected overlaps")

    check(
        select_groups(
            ranks, [4, 3, 2], [7, 8, 9], 5012
        ) == (groups, overlaps, excluded),
        "Deterministic selection"
    )

    for name, chain in groups.items():
        print("GROUP:", name, chain)

    print()
    print("=== OVERLAPPING STRATEGY SCENARIO ===")

    duplicate_groups, duplicate_overlaps, duplicate_excluded = (
        select_groups(
            ranks, [2, 1, 0], [0, 1, 2], 5012
        )
    )

    check(len(duplicate_groups) == 9,
          "Overlapping strategies retained")

    check(
        duplicate_groups["default"] == [2, 1, 0],
        "Overlapping default not substituted"
    )

    check(
        {frozenset(pair) for pair in duplicate_overlaps}
        == {
            frozenset(("default", "best")),
            frozenset(("default", "native")),
            frozenset(("best", "native"))
        },
        "All strategy overlaps explicitly recorded"
    )

    check(
        all(
            canonical(chain) not in duplicate_excluded
            for name, chain in duplicate_groups.items()
            if name.startswith("random_")
        ),
        "Random exclusions valid despite overlap"
    )

    print("RECORDED OVERLAPS:", duplicate_overlaps)

    print()
    print("=== INVALID SELECTION SCENARIOS ===")

    def rejected(action, expected):
        try:
            action()
        except (RuntimeError, ValueError) as error:
            require(expected in str(error),
                    f"Unexpected rejection: {error}")
            check(True, f"Rejected: {expected}")
        else:
            raise RuntimeError(
                f"Invalid selection accepted: {expected}"
            )

    rejected(
        lambda: canonical([1, 1, 2]),
        "Invalid chain"
    )

    rejected(
        lambda: select_groups(
            ranks, [0, 5, 9], [7, 8, 9], 5012
        ),
        "Default chain not eligible"
    )

    rejected(
        lambda: select_groups(
            ranks, [0, 1, 2], [0, 5, 9], 5012
        ),
        "Native chain not eligible"
    )

    rejected(
        lambda: select_groups(
            ranks[:4], [0, 1, 2], [1, 2, 3], 5012
        ),
        "Insufficient ranked chains"
    )

    print()
    print("=== EXPERIMENT DIMENSIONS ===")

    check(len(ss.SETTINGS) == 5,
          "Five measurement settings")

    check(len(groups) * len(ss.SETTINGS) == 45,
          "45 planned circuits")

    check(len(groups) * len(ss.SETTINGS) * 1000 == 45000,
          "45000 planned measurements")

    check(ss.FAMILY_SIZE == 45,
          "Statistical family size consistent")

finally:
    print()
    print("=== FINAL INTEGRITY ===")

    for path, expected in protected.items():
        require(digest(path) == expected,
                f"Protected file changed: {path.name}")

        print("UNCHANGED:", path.name)

require(len(checks) == 24,
        "Unexpected test inventory")

print()
print("=== STEP 143A.3F.2A FINAL SUMMARY ===")
print(f"Group selection checks: {len(checks)}/24")
print("Protected files unchanged: 3/3")
print("Permanent scientific core unchanged: PASS")
print("Files created: 0")
print("Hardware jobs submitted: 0")
print("GROUP SELECTION VALIDATION: PASS")
