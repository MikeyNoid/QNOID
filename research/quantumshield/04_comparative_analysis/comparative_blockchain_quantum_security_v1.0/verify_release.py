"""Read-only verification of QNOID comparative research release."""
from pathlib import Path
import hashlib
import zipfile

root = Path(__file__).resolve().parent
expected = {}
for line in (root / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
    if line.strip():
        digest, name = line.split(maxsplit=1)
        name = name.strip()
        if Path(name).name != name or name in expected:
            raise ValueError(f"Invalid checksum entry: {name}")
        expected[name] = digest
for name, digest in expected.items():
    p = root / name
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError(f"FAIL: {name}")
    if p.suffix == ".zip":
        with zipfile.ZipFile(p) as z:
            if z.testzip() is not None:
                raise ValueError(f"ZIP FAIL: {name}")
    print(f"PASS {name}")
if len([n for n in expected if n.endswith('.zip')]) != 8:
    raise ValueError("Archive count mismatch")
print(f"PASS: {len(expected)}/{len(expected)} checksums, eight archives verified")
