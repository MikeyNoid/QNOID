from pathlib import Path
import ast

base = Path(r"C:\Users\Owner\QNOID_Research_Upload\research\smartselect_circuit_optimizer")

files = [
    base / "optimization/compiler.py",
    base / "benchmarking/run_experiment_001.py",
    base / "benchmarking/extract_calibration.py",
    base / "backends/fake_backends.py",
]

for path in files:
    print("\n" + "=" * 70)
    print("SOURCE:", path.relative_to(base))
    print("EXISTS:", path.exists())

    if not path.exists():
        continue

    source = path.read_text(encoding="utf-8")
    print("SIZE:", len(source))
    print("SHA256:")
    import hashlib
    print(hashlib.sha256(source.encode("utf-8")).hexdigest())

    try:
        tree = ast.parse(source)
        print("FUNCTIONS:", [
            node.name for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        ])
    except SyntaxError as exc:
        print("AST ERROR:", exc)

    print("\n--- SOURCE CONTENT ---")
    for number, line in enumerate(source.splitlines(), 1):
        print(f"{number:04}: {line}")

print("\n" + "=" * 70)
print("QS-SCO-027 SOURCE INSPECTION COMPLETE")
print("FILES MODIFIED: 0")
print("IBM JOBS SUBMITTED: 0")
