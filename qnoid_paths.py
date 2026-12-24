"""Portable QNOID filesystem resolution.

No network access, hardware execution or implicit
historical archive discovery.
"""

import hashlib
import re
from pathlib import Path, PurePosixPath, PureWindowsPath

VERSION = "0.1.1"

def _unsafe_windows_component(part):
    """Reject unsafe Windows filename components portably."""

    if not part or part.endswith((" ", ".")):
        return True

    if any(c in part for c in '<>:"|?*'):
        return True

    if any(ord(c) < 32 for c in part):
        return True

    device = part.split(".")[0].rstrip().upper()

    reserved = {
        "CON", "PRN", "AUX", "NUL",
        "CONIN$", "CONOUT$"
    }

    reserved.update(
        prefix + number
        for prefix in ("COM", "LPT")
        for number in "123456789\u00b9\u00b2\u00b3"
    )

    return device in reserved


def resolve_project_root(explicit=None):
    """Resolve an explicit root or this module's directory."""
    candidate = (
        Path(explicit)
        if explicit is not None
        else Path(__file__).resolve().parent
    )

    root = candidate.resolve(strict=True)

    if not root.is_dir():
        raise ValueError("Project root must be a directory")

    for name in ("README.md", "smartselect_v040_core.py"):
        marker = root / name

        if (
            not marker.is_file()
            or not marker.resolve().is_relative_to(root)
        ):
            raise ValueError("Invalid QNOID project root")

    return root


def resolve_project_file(root, relative):
    """Resolve an existing regular file inside the project."""
    root = resolve_project_root(root)

    if not isinstance(relative, str) or not relative:
        raise ValueError("Invalid relative path")

    if any(c in relative for c in ("\\", ":", "\x00")):
        raise ValueError("Unsafe relative path")

    if any(
        part in ("", ".", "..")
        for part in relative.split("/")
    ):
        raise ValueError("Unsafe relative path")

    posix = PurePosixPath(relative)
    windows = PureWindowsPath(relative)

    if (
        posix.is_absolute()
        or windows.is_absolute()
        or windows.drive
        or any(
            _unsafe_windows_component(part)
            for part in posix.parts
        )
    ):
        raise ValueError("Unsafe relative path")

    target = (root / relative).resolve(strict=True)

    if not target.is_relative_to(root):
        raise ValueError("Path escapes project root")

    if not target.is_file():
        raise ValueError("Expected a regular file")

    return target


def resolve_verified_archive(path, expected_sha256):
    """Require an explicit archive path and trusted SHA256."""
    if (
        type(expected_sha256) is not str
        or re.fullmatch(
            r"[0-9a-f]{64}", expected_sha256
        ) is None
    ):
        raise ValueError("Invalid archive fingerprint")

    archive = Path(path).resolve(strict=True)

    if not archive.is_file():
        raise ValueError("Expected an archive file")

    with archive.open("rb") as stream:
        actual = hashlib.file_digest(
            stream, "sha256"
        ).hexdigest()

    if actual != expected_sha256:
        raise ValueError("Historical archive fingerprint mismatch")

    return archive
