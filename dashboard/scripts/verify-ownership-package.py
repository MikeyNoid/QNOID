"""Read-only integrity gate for the published QNOID-LEAN-001 package."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
import json, io

root = Path(__file__).resolve().parent.parent
registry = json.loads((root / 'src/research/components/evidence-packages.json').read_text())
entry = next(p for p in registry if p['publication_id'] == 'parano1d-ownership-proofs')
metadata = json.loads((root / 'src/research/parano1d/publication-evidence.json').read_text())
p = root / 'public' / entry['download_url'].lstrip('/')
hash_bytes = lambda b: sha256(b).hexdigest()
assert p.stat().st_size == entry['bytes'] and hash_bytes(p.read_bytes()) == entry['sha256'] == metadata['archive']['sha256']
assert (root / 'public' / entry['fingerprint_url'].lstrip('/')).read_text().split()[0] == entry['sha256']
with ZipFile(p) as z:
    members = {m['path']: m for m in entry['verification_members']}
    assert len(members) == entry['archive_members'] == len(z.namelist()) and set(members) == set(z.namelist()) and z.testzip() is None
    for name, m in members.items():
        data = z.read(name)
        assert len(data) == m['bytes'] and hash_bytes(data) == m['sha256'], name
    manifest = json.loads(z.read(metadata['index']['name']))
    assert hash_bytes(z.read(metadata['index']['name'])) == entry['manifest_sha256']
    for m in manifest['files']:
        assert m == members[m['path']]
    for role in ('paper', 'index', 'audit'):
        f = metadata[role]
        assert (root / 'public' / f['url'].lstrip('/')).read_bytes() == z.read(f['name'])
    original = z.read('original_workstation/' + metadata['original_archive']['name'])
    assert hash_bytes(original) == metadata['original_archive']['sha256']
    with ZipFile(io.BytesIO(original)) as old:
        assert len(old.namelist()) == metadata['original_archive']['members']
        for n in old.namelist():
            assert old.read(n) == z.read('workstation/' + n.replace('\\', '/'))
    for line in z.read('SHA256SUMS.txt').decode().splitlines():
        digest, name = line.split('  ', 1)
        assert digest == members[name]['sha256']
    for f in json.loads((root / 'src/research/parano1d/ownership.json').read_text())['sourceFingerprints']:
        assert f['sha256'] in {m['sha256'] for m in members.values()}
    unique = len({m['sha256'] for m in members.values()} | {entry['sha256']})
    assert unique == metadata['unique_fingerprints']
print(f'QNOID-LEAN-001: package integrity PASS, {len(members)}/{len(members)} members, {unique} registered unique fingerprints.')
