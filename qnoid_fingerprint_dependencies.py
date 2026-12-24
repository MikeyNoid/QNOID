"""Read-only fingerprint dependency auditing for QNOID.

Discovers exact SHA-256 literals, including adjacent Python strings.
Produces candidate dependency impact reports, never rewrites files.
Historical and scientific references require explicit human review.
"""

import ast
import hashlib
import json
import re
from collections import defaultdict, deque
from pathlib import Path, PurePosixPath

VERSION = "0.1.0"
HARDWARE_AUTHORIZED = False
FINGERPRINT_UPDATES_AUTHORIZED = False

def require(condition, message):
    if not condition:
        raise ValueError(message)

def valid_hash(value):

    return (
        type(value) is str
        and re.fullmatch(r"[0-9a-f]{64}", value) is not None
    )

def digest(data):
    return hashlib.sha256(data).hexdigest()

def safe_path(root, name):

    require(
        type(name) is str and bool(name),
        "Invalid relative path"
    )

    require(
        not any(c in name for c in ("\\", ":", "\x00")),
        "Unsafe relative path"
    )

    parts = name.split("/")

    require(
        all(
            part not in ("", ".", "..")
            and not part.endswith((" ", "."))
            for part in parts
        ),
        "Unsafe path component"
    )

    require(
        not PurePosixPath(name).is_absolute(),
        "Absolute path rejected"
    )

    root = Path(root).resolve(strict=True)
    path = (root / name).resolve(strict=True)

    require(
        path.is_relative_to(root) and path.is_file(),
        "Path outside project or not a file"
    )

    return path

def authenticate_manifest(path, expected_sha256):

    require(
        valid_hash(expected_sha256),
        "Invalid trusted manifest fingerprint"
    )

    raw = Path(path).read_bytes()

    require(
        digest(raw) == expected_sha256,
        "Manifest fingerprint mismatch"
    )

    def unique_object(pairs):

        result = {}

        for key, value in pairs:

            require(
                key not in result,
                "Duplicate manifest key"
            )

            result[key] = value

        return result

    document = json.loads(
        raw,
        object_pairs_hook=unique_object
    )

    require(
        isinstance(document, dict)
        and isinstance(document.get("files"), dict),
        "Invalid manifest structure"
    )

    for name, record in document["files"].items():

        require(
            isinstance(record, dict)
            and valid_hash(record.get("sha256"))
            and type(record.get("bytes")) is int
            and record["bytes"] >= 0,
            "Invalid manifest file record: " + name
        )

    return document

def verify_inventory(root, records, *, exact=True):

    root = Path(root).resolve(strict=True)

    require(
        isinstance(records, dict),
        "Invalid file inventory"
    )

    for name, record in records.items():

        require(
            valid_hash(record["sha256"]),
            "Invalid file fingerprint: " + name
        )

        path = safe_path(root, name)
        raw = path.read_bytes()

        require(
            len(raw) == record["bytes"],
            "File size mismatch: " + name
        )

        require(
            digest(raw) == record["sha256"],
            "File fingerprint mismatch: " + name
        )

    if exact:

        actual = {
            p.relative_to(root).as_posix()
            for p in root.rglob("*")
            if p.is_file()
        }

        require(
            actual == set(records),
            "Unexpected or missing project files"
        )

    return len(records)

def scan_source(source, name, references):

    tree = ast.parse(source, filename=name)

    found = []

    for node in ast.walk(tree):

        if not (
            isinstance(node, ast.Constant)
            and valid_hash(node.value)
        ):
            continue

        segment = ast.get_source_segment(
            source, node
        ) or ""

        targets = sorted(
            set(references.get(node.value, ()))
        )

        found.append({
            "source": name,
            "line": node.lineno,
            "end_line": node.end_lineno,
            "fingerprint": node.value,
            "split_literal": node.value not in segment,
            "targets": targets,
            "classification": "REVIEW_REQUIRED"
        })

    return sorted(
        found,
        key=lambda record: (
            record["line"],
            record["fingerprint"]
        )
    )

def scan_project(root, records, external=None):

    verify_inventory(root, records)

    references = defaultdict(list)

    for name, record in records.items():
        references[record["sha256"]].append(name)

    for name, fingerprint in (external or {}).items():

        require(
            valid_hash(fingerprint),
            "Invalid external fingerprint"
        )

        references[fingerprint].append(
            "EXTERNAL:" + name
        )

    occurrences = []
    sidecars = []
    parsed = 0

    for name in sorted(records):

        if not name.endswith(".py"):
            continue

        source = safe_path(root, name).read_text(
            encoding="utf-8-sig"
        )

        occurrences.extend(
            scan_source(source, name, references)
        )

        parsed += 1

        sidecar = name[:-3] + ".sha256"

        if sidecar in records:

            raw = safe_path(root, sidecar).read_bytes()

            canonical = (
                records[name]["sha256"]
                + "  "
                + Path(name).name
                + "\n"
            ).encode("ascii")

            sidecars.append({
                "source": sidecar,
                "targets": [name],
                "canonical": raw == canonical,
                "classification": "REVIEW_REQUIRED"
            })

    return {
        "python_sources": parsed,
        "occurrences": occurrences,
        "sidecars": sidecars,
        "known": sum(
            bool(item["targets"])
            for item in occurrences
        ),
        "unresolved": sum(
            not item["targets"]
            for item in occurrences
        ),
        "split_literals": sum(
            item["split_literal"]
            for item in occurrences
        ),
        "updates_authorized": False
    }

def dependency_impact(
    changed,
    occurrences,
    sidecars=(),
    protected=()
):

    require(
        not isinstance(changed, str),
        "Expected collection of changed paths"
    )

    changed = set(changed)
    protected = set(protected)

    require(
        bool(changed)
        and all(type(name) is str for name in changed),
        "Invalid changed paths"
    )

    reverse = defaultdict(set)

    for item in list(occurrences) + list(sidecars):

        for target in item["targets"]:
            reverse[target].add(item["source"])

    visited = set(changed)
    queue = deque(sorted(changed))
    relationships = set()

    while queue:

        target = queue.popleft()

        for dependent in sorted(reverse[target]):

            relationships.add((target, dependent))

            if dependent not in visited:

                visited.add(dependent)
                queue.append(dependent)

    return {
        "changed": sorted(changed),
        "affected": sorted(visited - changed),
        "protected_conflicts": sorted(
            visited.intersection(protected)
        ),
        "relationships": [
            list(pair)
            for pair in sorted(relationships)
        ],
        "updates_authorized": False
    }
