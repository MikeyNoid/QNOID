"""Restricted Python execution policy for trusted historical tests.

This is a Python audit-hook precaution, not an OS security sandbox.
Install only inside a dedicated disposable child process.
"""

import os
import sys
import tempfile
from pathlib import Path

VERSION = "0.1.0"

HARDWARE_AUTHORIZED = False
SECURITY_SANDBOX = False

_installed = False

_MUTATION_EVENTS = frozenset({
    "os.remove", "os.rename", "os.mkdir",
    "os.rmdir", "os.link", "os.symlink",
    "os.chmod", "os.chown", "os.truncate",
    "os.utime"
})

_PROCESS_EVENTS = frozenset({
    "os.system", "os.startfile", "os.exec",
    "os.spawn", "os.posix_spawn", "os.fork",
    "os.forkpty"
})

def guard(event, args):

    if event.startswith("socket."):

        raise PermissionError(
            "Network operation blocked: " + event
        )

    if (
        event.startswith("subprocess.")
        or event in _PROCESS_EVENTS
        or event.startswith("os.startfile/")
    ):

        raise PermissionError(
            "Process creation blocked: " + event
        )

    if event == "open":

        path, mode, flags = args

        write_mode = (
            isinstance(mode, str)
            and any(c in mode for c in "wax+")
        )

        write_flags = (
            isinstance(flags, int)
            and bool(flags & (
                os.O_WRONLY | os.O_RDWR | os.O_CREAT
                | os.O_TRUNC | os.O_APPEND
            ))
        )

        if write_mode or write_flags:

            # Required by dill's file-type discovery.
            # Do not permit aliases or arbitrary device paths.
            if type(path) is str and path == os.devnull:
                return

            raise PermissionError(
                "Filesystem write blocked: " + str(path)
            )

    if event in _MUTATION_EVENTS:

        raise PermissionError(
            "Filesystem mutation blocked: " + event
        )

def install_read_only_guard(
    workspace,
    project_root,
    temporary,
    *,
    confirm_disposable_child=False
):
    """Initialise a disposable environment and install the guard."""

    global _installed

    if confirm_disposable_child is not True:
        raise ValueError("Explicit child-process confirmation required")

    if _installed:
        raise RuntimeError("Execution guard already installed")

    workspace = Path(workspace).resolve(strict=True)
    project_root = Path(project_root).resolve(strict=True)
    temporary = Path(temporary).resolve(strict=True)

    if not all(
        p.is_dir()
        for p in (workspace, project_root, temporary)
    ):
        raise ValueError("Expected existing directories")

    if not (
        project_root.is_relative_to(workspace)
        and temporary.is_relative_to(workspace)
        and project_root != workspace
        and temporary != workspace
    ):
        raise ValueError("Invalid disposable boundary")

    if (
        temporary.is_relative_to(project_root)
        or project_root.is_relative_to(temporary)
    ):
        raise ValueError("Temporary directory overlaps project")

    if Path.cwd().resolve() != project_root:
        raise ValueError("Unexpected working directory")

    if Path.home().resolve() != project_root.parent:
        raise ValueError("Unexpected home directory")

    if not sys.dont_write_bytecode:
        raise ValueError("Bytecode writing must be disabled")

    for name in ("TEMP", "TMP", "TMPDIR"):

        value = os.environ.get(name)

        if (
            not value
            or Path(value).resolve() != temporary
        ):
            raise ValueError("Unexpected temporary environment")

    if any(temporary.iterdir()):
        raise ValueError("Temporary directory must be empty")

    # Initialise tempfile before restricting filesystem writes.
    tempfile.tempdir = str(temporary)

    with tempfile.NamedTemporaryFile(
        dir=temporary,
        prefix="qnoid-initialisation-"
    ) as stream:

        stream.write(b"QNOID")
        stream.flush()

    if any(temporary.iterdir()):
        raise RuntimeError("Temporary initialisation left files")

    sys.addaudithook(guard)

    # Confirm that the audit hook is actually active.
    try:
        sys.audit("socket.__new__")
    except PermissionError:
        pass
    else:
        raise RuntimeError("Execution guard installation failed")

    _installed = True
