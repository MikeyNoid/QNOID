import hashlib
import zipfile
from pathlib import Path
from math import isclose

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, DensityMatrix, Pauli

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def close(actual, expected):
    return isclose(float(actual), float(expected),
                   rel_tol=0, abs_tol=1e-10)

print("=== STEP 143A.2B - GHZ METHODOLOGY VALIDATION ===")
print()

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

def ghz_circuit():
    q = QuantumCircuit(3)
    q.h(0)
    q.cx(0, 1)
    q.cx(1, 2)
    return q

def measurement_circuit(setting):
    require(setting in settings, "Invalid setting")

    q = QuantumCircuit(3)

    for i, basis in enumerate(reversed(setting)):
        if basis == "X":
            q.h(i)
        elif basis == "Y":
            q.sdg(i)
            q.h(i)

    return q

def parity_expectation(probabilities):
    return sum(
        float(p) * (-1 if bits.count("1") % 2 else 1)
        for bits, p in probabilities.items()
    )

def fidelity(population, correlations):
    return (
        population / 2
        + (
            correlations["XXX"]
            - correlations["XYY"]
            - correlations["YXY"]
            - correlations["YYX"]
        ) / 8
    )

ideal = Statevector.from_instruction(ghz_circuit())

target = np.zeros(8, dtype=complex)
target[0] = 1 / np.sqrt(2)
target[7] = 1 / np.sqrt(2)

require(close(abs(np.vdot(target, ideal.data))**2, 1),
        "GHZ preparation failed")

print()
print("=== IDEAL GHZ CIRCUIT ===")
print(ghz_circuit().draw(output="text"))
print("PASS: Ideal GHZ state preparation")

expected_correlations = {
    "XXX": 1.0,
    "XYY": -1.0,
    "YXY": -1.0,
    "YYX": -1.0
}

print()
print("=== MEASUREMENT BASIS VALIDATION ===")

correlations = {}
population = None

for setting in settings:
    measured = ideal.evolve(measurement_circuit(setting))
    probabilities = measured.probabilities_dict()

    print()
    print("Setting:", setting)
    print("Probabilities:", probabilities)

    if setting == "ZZZ":
        population = (
            probabilities.get("000", 0)
            + probabilities.get("111", 0)
        )
        require(close(population, 1),
                "Incorrect GHZ population")
        print("PASS: Target population =", population)
    else:
        value = parity_expectation(probabilities)
        direct = ideal.expectation_value(Pauli(setting)).real

        require(close(value, direct),
                f"Pauli measurement mismatch: {setting}")

        require(close(value, expected_correlations[setting]),
                f"Unexpected ideal correlation: {setting}")

        correlations[setting] = value
        print("PASS: Parity expectation =", value)

ideal_fidelity = fidelity(population, correlations)

require(close(ideal_fidelity, 1),
        "Ideal fidelity calculation failed")

print()
print("Ideal GHZ fidelity:", ideal_fidelity)
print("PASS: Ideal fidelity")

print()
print("=== INDEPENDENT FIDELITY CROSS-CHECKS ===")

rho_ideal = np.outer(target, target.conj())

minus = target.copy()
minus[7] *= -1

zero = np.zeros(8, dtype=complex)
zero[0] = 1

one = np.zeros(8, dtype=complex)
one[7] = 1

plus = np.ones(8, dtype=complex) / np.sqrt(8)

bell_product = np.zeros(8, dtype=complex)
bell_product[0] = 1 / np.sqrt(2)
bell_product[3] = 1 / np.sqrt(2)

cases = [
    ("Ideal GHZ", rho_ideal, 1.0),
    ("Opposite GHZ phase",
     np.outer(minus, minus.conj()), 0.0),
    ("Product state 000",
     np.outer(zero, zero.conj()), 0.5),
    ("Product state 111",
     np.outer(one, one.conj()), 0.5),
    ("Product state +++",
     np.outer(plus, plus.conj()), 0.25),
    ("Bell pair plus separate qubit",
     np.outer(bell_product, bell_product.conj()), 0.25),
    ("Classical correlated mixture",
     0.5 * np.outer(zero, zero.conj())
     + 0.5 * np.outer(one, one.conj()), 0.5),
    ("Maximally mixed state", np.eye(8) / 8, 0.125),
    ("50 percent depolarised GHZ",
     0.5 * rho_ideal + 0.5 * np.eye(8) / 8, 0.5625)
]

passed = 0

for name, rho, expected in cases:
    state = DensityMatrix(rho)

    require(state.is_valid(),
            f"Invalid density matrix: {name}")

    pop = None
    corr = {}

    for setting in settings:
        probabilities = state.evolve(
            measurement_circuit(setting)
        ).probabilities_dict()

        if setting == "ZZZ":
            pop = (
                probabilities.get("000", 0)
                + probabilities.get("111", 0)
            )
        else:
            corr[setting] = parity_expectation(probabilities)

    calculated = fidelity(pop, corr)
    independent = float(np.vdot(target, rho @ target).real)

    require(close(calculated, independent),
            f"Independent fidelity mismatch: {name}")

    require(close(calculated, expected),
            f"Expected fidelity mismatch: {name}")

    passed += 1

    print()
    print("Case:", name)
    print("Calculated fidelity: ", round(calculated, 10))
    print("Independent fidelity:", round(independent, 10))
    print("Expected fidelity:   ", expected)
    print("PASS")

print()
print("=== RANDOM PURE STATE CROSS-CHECKS ===")

rng = np.random.default_rng(5012)
random_passed = 0

for index in range(20):
    vector = rng.normal(size=8) + 1j * rng.normal(size=8)
    vector /= np.linalg.norm(vector)
    state = Statevector(vector)

    pop = None
    corr = {}

    for setting in settings:
        probabilities = state.evolve(
            measurement_circuit(setting)
        ).probabilities_dict()

        if setting == "ZZZ":
            pop = (
                probabilities.get("000", 0)
                + probabilities.get("111", 0)
            )
        else:
            corr[setting] = parity_expectation(probabilities)

    calculated = fidelity(pop, corr)
    independent = abs(np.vdot(target, vector))**2

    require(close(calculated, independent),
            f"Random state mismatch: {index + 1}")

    random_passed += 1

    print(
        f"PASS random state {index + 1:02d}: "
        f"{calculated:.12f} == {independent:.12f}"
    )

print()
print("=== POST-VALIDATION VERIFICATION ===")

for path, expected in protected.items():
    require(digest(path.read_bytes()) == expected,
            f"Protected file changed: {path}")

    print("UNCHANGED:", path.relative_to(root).as_posix())

require(digest(archive.read_bytes()) == archive_pin,
        "Historical archive changed")

print()
print("=== STEP 143A.2B FINAL SUMMARY ===")
print("Historical repository preflight: PASS")
print("Ideal GHZ preparation: PASS")
print("Measurement settings validated: 5/5")
print("Ideal GHZ fidelity:", round(ideal_fidelity, 10))
print(f"Reference state cross-checks: {passed}/9")
print(f"Random state cross-checks: {random_passed}/20")
print("Independent fidelity calculations: PASS")
print("Protected repository files unchanged: 159/159")
print("Historical archive unchanged: PASS")
print("Files created: 0")
print("Files modified: 0")
print("New hardware jobs submitted: 0")
print("GHZ METHODOLOGY VALIDATION: PASS")