
print()
print("=== STEP 143A.2E.2 - PREPARATION CONSISTENCY TEST ===")

def preparation_signature(circuit):
    signature = []
    barriers = 0

    for instruction in circuit.data:
        name = instruction.operation.name

        if name == "barrier":
            barriers += 1
            break

        require(name != "measure",
                "Measurement before preparation barrier")

        qubits = tuple(
            circuit.find_bit(q).index
            for q in instruction.qubits
        )

        params = tuple(
            float(p)
            for p in instruction.operation.params
        )

        signature.append((name, qubits, params))

    require(barriers == 1,
            "Preparation barrier missing")

    require(len(signature) > 0,
            "Empty preparation signature")

    return signature

def signatures_match(a, b):
    if len(a) != len(b):
        return False

    for first, second in zip(a, b):
        if first[:2] != second[:2]:
            return False

        if len(first[2]) != len(second[2]):
            return False

        if not all(
            math.isclose(x, y, rel_tol=0, abs_tol=1e-12)
            for x, y in zip(first[2], second[2])
        ):
            return False

    return True

consistent = 0

for level in (1, 3):
    selected = layouts[level]
    baseline = None

    print()
    print("Optimisation level:", level)
    print("Frozen layout:", selected)

    for setting in settings:
        compiled = transpile(
            measured_ghz(setting),
            backend=backend,
            initial_layout=selected,
            optimization_level=level,
            seed_transpiler=seed
        )

        signature = preparation_signature(compiled)

        print()
        print("Setting:", setting)
        print("Preparation gates:", len(signature))

        for gate in signature:
            print(" ", gate)

        if baseline is None:
            baseline = signature

        require(
            signatures_match(signature, baseline),
            f"Preparation mismatch: level {level}, {setting}"
        )

        require(
            sum(g[0] == "cz" for g in signature) == 2,
            "Unexpected preparation CZ count"
        )

        consistent += 1
        print("Preparation consistency: PASS")

print()
print("=== FINAL REPOSITORY VERIFICATION ===")

for path, expected in protected.items():
    require(
        digest(path.read_bytes()) == expected,
        f"Protected file changed: {path}"
    )

    print("UNCHANGED:", path.relative_to(root).as_posix())

require(
    digest(archive.read_bytes()) == archive_pin,
    "Historical archive changed"
)

require(consistent == 10,
        "Unexpected consistency test count")

print()
print("=== STEP 143A.2E.2 FINAL SUMMARY ===")
print("Original validation tests: 52/52")
print("Preparation consistency:", f"{consistent}/10")
print("Optimisation levels validated: 2/2")
print("Preparation CZ count per circuit: 2")
print("Protected repository files unchanged: 159/159")
print("Historical archive unchanged: PASS")
print("Files created: 0")
print("Files modified: 0")
print("New hardware jobs submitted: 0")
print("STATE PREPARATION CONSISTENCY: PASS")