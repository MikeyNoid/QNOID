import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
os.chdir(PROJECT_ROOT)
sys.path.insert(0, str(PROJECT_ROOT))

import copy
import json
import hashlib
import tempfile
import subprocess
import sys
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit("Usage: test_adversarial_v030.py SYNTHETIC_FOLDER")

source = Path(sys.argv[1]).resolve()

if not source.is_dir():
    sys.exit("Synthetic evidence directory not found.")

synthetic_plan = json.loads(
    (source / "synthetic_plan.json").read_text(encoding="utf-8-sig")
)

if synthetic_plan.get("backend") != "SYNTHETIC_TEST_ONLY":
    sys.exit("STOP: Only synthetic evidence is permitted.")

names = [
    "synthetic_plan.json",
    "synthetic_job.json",
    "synthetic_results.json"
]

original_hashes = {
    p.name: hashlib.sha256(p.read_bytes()).hexdigest()
    for p in source.iterdir()
    if p.is_file()
}

original = [
    json.loads((source / name).read_text(encoding="utf-8-sig"))
    for name in names
]

def write(path, record):
    data = (json.dumps(record, indent=2, sort_keys=True) + "\n").encode()
    path.write_bytes(data)
    path.with_suffix(".sha256").write_text(
        hashlib.sha256(data).hexdigest() + "  " + path.name + "\n",
        encoding="ascii"
    )

def swap_random(p, j, r):
    p["groups"]["random_01"], p["groups"]["random_02"] = (
        p["groups"]["random_02"], p["groups"]["random_01"]
    )

def duplicate_pair(p, j, r):
    p["groups"]["random_02"] = copy.deepcopy(
        p["groups"]["random_01"]
    )

def change_order(p, j, r):
    order = p["submission_order"]
    order[0], order[1] = order[1], order[0]

def remove_circuit(p, j, r):
    p["submission_order"].pop()

def change_count(p, j, r):
    p["random_pair_count"] = 4

def change_seed(p, j, r):
    p["seed"] = 5006

def change_algorithm(p, j, r):
    p["random_selection_algorithm"] = "unsupported"

def change_measurement(p, j, r):
    bits = r["measurements"]["random_01"]["X"]["bitstrings"]
    bits[0] = "01" if bits[0] != "01" else "00"

def change_score(p, j, r):
    r["summary"]["random_01"]["score"] += 0.01

def statistic(key, value):
    def mutate(p, j, r):
        r["random_comparison"][key] = value
    return mutate

def remove_statistic(p, j, r):
    del r["random_comparison"]["median"]

def change_job(p, j, r):
    j["job_id"] = "ALTERED-JOB-ID"

tests = [
    ("Valid control", None, None),
    ("Fingerprint tampering", None, "SHA-256 mismatch"),
    ("Random selection swap", swap_random, "Selection replay mismatch"),
    ("Duplicate random pair", duplicate_pair, "Selection groups are not distinct"),
    ("Submission order alteration", change_order, "Submission order replay mismatch"),
    ("Missing circuit", remove_circuit, "Invalid circuit count"),
    ("Random group count alteration", change_count, "Invalid plan groups"),
    ("Random seed alteration", change_seed, "Selection replay mismatch"),
    ("Unsupported sampling algorithm", change_algorithm, "Unsupported random selection algorithm"),
    ("Raw measurement alteration", change_measurement, "Bitstring/count mismatch"),
    ("Random witness score alteration", change_score, "Score mismatch"),
    ("Random mean alteration", statistic("mean", 1.99), "mean mismatch"),
    ("Random median alteration", statistic("median", 1.99), "median mismatch"),
    ("Standard deviation alteration", statistic("sample_stddev", 0.01), "sample_stddev mismatch"),
    ("Win count alteration", statistic("random_pairs_outperformed", 5), "random_pairs_outperformed mismatch"),
    ("Tie count alteration", statistic("random_pairs_tied", 0), "random_pairs_tied mismatch"),
    ("Loss count alteration", statistic("random_pairs_outperforming_best", 0), "random_pairs_outperforming_best mismatch"),
    ("Missing statistic", remove_statistic, "Invalid random comparison fields"),
    ("Job ID alteration", change_job, "Job ID mismatch")
]

passed = 0

for index, (name, mutate, expected) in enumerate(tests):
    p, j, r = copy.deepcopy(original)

    if mutate:
        mutate(p, j, r)

    r["plan"] = copy.deepcopy(p)

    with tempfile.TemporaryDirectory(
        prefix="QNOID-v030-adversarial-"
    ) as folder:

        paths = [Path(folder) / n for n in names]

        for path, record in zip(paths, (p, j, r)):
            write(path, record)

        if name == "Fingerprint tampering":
            with paths[2].open("ab") as f:
                f.write(b" ")

        result = subprocess.run(
            [
                sys.executable,
                "qnoid_science_verify_v030.py",
                "--plan", str(paths[0]),
                "--job", str(paths[1]),
                "--results", str(paths[2])
            ],
            capture_output=True,
            text=True,
            timeout=60
        )

        output = result.stdout + result.stderr

        if expected is None:
            ok = (
                result.returncode == 0
                and "ALL EVIDENCE BUNDLE CHECKS PASSED" in output
            )
        else:
            ok = (
                result.returncode == 1
                and expected in output
            )

        passed += int(ok)

        print(
            f"{index+1:02d}. "
            f"{'PASS' if ok else 'FAIL'} - {name}",
            flush=True
        )

        if not ok:
            print(output)

current_hashes = {
    p.name: hashlib.sha256(p.read_bytes()).hexdigest()
    for p in source.iterdir()
    if p.is_file()
}

unchanged = current_hashes == original_hashes

print()
print(f"TESTS PASSED: {passed}/{len(tests)}")
print("ORIGINAL SYNTHETIC EVIDENCE UNCHANGED:", unchanged)

success = passed == len(tests) and unchanged

print("ADVERSARIAL TESTING PASS:", success)

sys.exit(0 if success else 1)
