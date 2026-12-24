"""Verified historical workspace preparation.

This module prepares disposable historical projects.
It does not execute tests or authorize hardware access.
"""

import hashlib
import io
import json
import zipfile
from pathlib import Path

from qnoid_paths import (
    _unsafe_windows_component,
    resolve_project_root,
    resolve_project_file,
    resolve_verified_archive
)

VERSION = "0.1.1"

EXECUTION_AUTHORIZED = False
HARDWARE_AUTHORIZED = False

PROFILE_HASHES = {
    "zip18": (
        "685641163005342ae91663765d53270665"
        "ad9dc5b54d563299279f98a8bd4338"
    ),
    "zip20": (
        "dd2c2b20fddce8cd45ee07b6fba1d9eab"
        "fd950b358d7b94cabfac3db757dd35e"
    )
}

PROFILE_COUNTS = {
    "zip18": 143,
    "zip20": 159
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()



def authenticated_archive_inventory(archive_raw, profile):

    if profile not in PROFILE_HASHES:
        raise ValueError("Unknown historical profile")

    if digest(archive_raw) != PROFILE_HASHES[profile]:
        raise ValueError("Archive fingerprint mismatch")

    inventory = {}
    seen = set()

    with zipfile.ZipFile(io.BytesIO(archive_raw)) as archive:

        if archive.testzip() is not None:
            raise ValueError("Archive CRC failure")

        for item in archive.infolist():

            if item.is_dir():
                continue

            name = item.filename

            if not name.startswith("QNOID-main/"):
                raise ValueError("Unexpected archive root")

            relative = name.removeprefix("QNOID-main/")
            parts = relative.split("/")

            if (
                "\\" in relative
                or any(
                    part in ("", ".", "..")
                    or _unsafe_windows_component(part)
                    for part in parts
                )
            ):
                raise ValueError("Unsafe archive path")

            folded = relative.casefold()

            if folded in seen:
                raise ValueError("Duplicate archive path")

            seen.add(folded)

            mode = (item.external_attr >> 16) & 0o170000

            if mode not in (0, 0o100000):
                raise ValueError("Non-regular archive member")

            raw = archive.read(item)

            inventory[relative] = {
                "bytes": len(raw),
                "sha256": digest(raw)
            }

    if len(inventory) != PROFILE_COUNTS[profile]:
        raise ValueError("Archive inventory mismatch")

    return inventory


def verify_historical_inventory(
    archive_raw, profile, supplied
):

    expected = authenticated_archive_inventory(
        archive_raw, profile
    )

    if supplied != expected:
        raise ValueError(
            "Historical inventory does not match authenticated archive"
        )

    return expected


def verified_bytes(root, name, record):

    path = resolve_project_file(root, name)
    raw = path.read_bytes()

    if (
        len(raw) != record["bytes"]
        or digest(raw) != record["sha256"]
    ):
        raise ValueError(
            f"File fingerprint mismatch: {name}"
        )

    return raw


def prepare_workspace(
    destination,
    current_root,
    historical_root,
    archive,
    profile,
    historical_records,
    current_records
):
    """Prepare a new workspace without overwriting history."""

    if profile not in PROFILE_HASHES:
        raise ValueError("Unknown historical profile")

    if len(historical_records) != PROFILE_COUNTS[profile]:
        raise ValueError("Historical inventory mismatch")

    current_root = resolve_project_root(current_root)
    historical_root = Path(historical_root).resolve(strict=True)

    destination = Path(destination)

    if not destination.is_absolute():
        raise ValueError("Absolute destination required")

    destination = destination.resolve()

    if not destination.parent.is_dir():
        raise ValueError("Destination parent must exist")

    if destination.exists():
        raise ValueError("Destination already exists")

    if any(
        destination.is_relative_to(root)
        or root.is_relative_to(destination)
        for root in (current_root, historical_root)
    ):
        raise ValueError("Unsafe workspace destination")

    archive = resolve_verified_archive(
        archive,
        PROFILE_HASHES[profile]
    )

    archive_raw = archive.read_bytes()

    if digest(archive_raw) != PROFILE_HASHES[profile]:
        raise ValueError("Archive changed during read")

    verify_historical_inventory(
        archive_raw,
        profile,
        historical_records
    )

    # Read and validate all content before creating files.
    contents = {}
    origins = {}

    # Historical snapshots predate the current root markers.
    # Validate their files directly against the trusted inventory.
    for name, record in historical_records.items():

        parts = name.split("/")

        if (
            not name
            or any(p in ("", ".", "..") for p in parts)
            or "\\" in name
            or ":" in name
            or any(
                ord(c) < 32 or c in '<>"|?*'
                for c in name
            )
        ):
            raise ValueError("Unsafe historical path")

        path = (historical_root / name).resolve(strict=True)

        if not path.is_relative_to(historical_root):
            raise ValueError("Historical path escape")

        raw = path.read_bytes()

        if (
            len(raw) != record["bytes"]
            or digest(raw) != record["sha256"]
        ):
            raise ValueError(
                f"Historical fingerprint mismatch: {name}"
            )

        contents[name] = raw
        origins[name] = "historical"

    for name, record in current_records.items():

        raw = verified_bytes(
            current_root, name, record
        )

        if name not in contents:

            contents[name] = raw
            origins[name] = "current"

    if len({n.casefold() for n in contents}) != len(contents):
        raise ValueError("Case-insensitive path collision")

    home = destination / "home"
    root = home / "QNOID"
    downloads = home / "Downloads"

    root.mkdir(parents=True, exist_ok=False)
    downloads.mkdir()

    inventory = {}

    for name, raw in sorted(contents.items()):

        target = root / name

        if not target.resolve().is_relative_to(root.resolve()):
            raise ValueError("Workspace path escape")

        target.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with target.open("xb") as stream:
            stream.write(raw)

        if target.read_bytes() != raw:
            raise ValueError("Workspace write mismatch")

        inventory[name] = {
            "bytes": len(raw),
            "sha256": digest(raw),
            "origin": origins[name]
        }

    archive_target = downloads / (
        "QNOID-main (18).zip"
        if profile == "zip18"
        else "QNOID-main (20).zip"
    )

    with archive_target.open("xb") as stream:
        stream.write(archive_raw)

    resolve_verified_archive(
        archive_target,
        PROFILE_HASHES[profile]
    )

    manifest = {
        "schema": "qnoid-historical-workspace-v1",
        "profile": profile,
        "archive_sha256": PROFILE_HASHES[profile],
        "files": inventory,
        "execution_authorized": False,
        "hardware_authorized": False
    }

    raw = (
        json.dumps(
            manifest,
            indent=2,
            sort_keys=True,
            allow_nan=False
        ) + "\n"
    ).encode("utf-8")

    with (
        destination / "WORKSPACE_MANIFEST.json"
    ).open("xb") as stream:
        stream.write(raw)

    return manifest
