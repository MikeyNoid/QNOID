"""Permanent offline regression for empty IBM API tokens."""

import ast
import hashlib
import inspect
import sys
import traceback
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True

CLI_SHA256 = (
    "0a9873cdb2dcc8c7f5780e4152a9d822"
    "a68cb6a9e3a8af6eac8b66b5317eef93"
)

HARDWARE_AUTHORIZED = False
SECURITY_SANDBOX = False

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def run_regression(root):

    root = Path(root).resolve(strict=True)
    cli_path = root / "smartselect_v040_cli.py"

    require(
        hashlib.sha256(cli_path.read_bytes()).hexdigest()
        == CLI_SHA256,
        "CLI fingerprint mismatch"
    )

    print("Authenticated operational CLI: PASS")

    sys.path.insert(0, str(root))

    activity = []
    phase = "SDK imports"

    def audit(event, args):

        if event.startswith("socket."):

            frames = [
                (
                    f.filename.replace("\\", "/").lower(),
                    f.name
                )
                for f in traceback.extract_stack()
            ]

            category = "UNEXPECTED"

            if phase == "SDK imports":

                if event == "socket.__new__" and any(
                    name.endswith("/urllib3/util/connection.py")
                    and function == "_has_ipv6"
                    for name, function in frames
                ):
                    category = "LOCAL_IPV6_PROBE"

                elif event == "socket.gethostname":

                    platform_origin = any(
                        name.endswith("/platform.py")
                        and function == "_node"
                        for name, function in frames
                    )

                    sdk_origin = any(
                        name.endswith("/ibm_platform_services/common.py")
                        and function == "get_system_info"
                        for name, function in frames
                    )

                    if platform_origin and sdk_origin:
                        category = "LOCAL_HOSTNAME_PROBE"

            activity.append((phase, event, category))

            print(
                "BLOCKED:", phase, event, category,
                flush=True
            )

            if category == "UNEXPECTED":
                print(
                    "".join(traceback.format_stack(limit=18)),
                    flush=True
                )

            raise PermissionError(
                "Socket operation forbidden: " + event
            )

    sys.addaudithook(audit)

    try:
        sys.audit("socket.connect", None, None)
    except PermissionError:
        require(
            len(activity) == 1
            and activity[0][2] == "UNEXPECTED",
            "Network guard self-test failed"
        )
    else:
        raise RuntimeError("Network guard inactive")

    activity.clear()

    print("Network guard self-test: PASS")

    from qiskit.providers.fake_provider import GenericBackendV2

    from qiskit_ibm_runtime.options_models.sampler import (
        SamplerOptions
    )

    import smartselect_v040_cli as cli

    require(
        Path(cli.__file__).resolve() == cli_path,
        "Unexpected CLI import location"
    )

    expected_activity = [
        ("SDK imports", "socket.__new__", "LOCAL_IPV6_PROBE"),
        ("SDK imports", "socket.gethostname", "LOCAL_HOSTNAME_PROBE")
    ]

    require(
        activity == expected_activity,
        "Unexpected SDK initialization pattern"
    )

    print("Expected initialization probes: 2/2 BLOCKED")

    phase = "Empty token regression"

    tree = ast.parse(cli_path.read_bytes())

    candidates = []

    for node in tree.body:

        if not isinstance(node, ast.FunctionDef):
            continue

        messages = [
            item.value
            for item in ast.walk(node)
            if isinstance(item, ast.Constant)
            and isinstance(item.value, str)
        ]

        if "Empty IBM token" in messages:
            candidates.append(node.name)

    require(
        len(candidates) == 1,
        "Could not uniquely identify token validation function"
    )

    function = getattr(cli, candidates[0])

    require(
        inspect.isfunction(function)
        and function.__module__ == cli.__name__,
        "Unexpected token validation function"
    )

    signature = inspect.signature(function)

    print("Actual CLI function:", candidates[0])
    print("Actual function signature:", signature)

    args = []
    kwargs = {}

    for parameter in signature.parameters.values():

        if parameter.default is not inspect.Parameter.empty:
            continue

        require(
            parameter.name == "instance",
            "Unexpected required parameter: " + parameter.name
        )

        if parameter.kind == inspect.Parameter.POSITIONAL_ONLY:
            args.append(None)
        else:
            kwargs[parameter.name] = None

    signature.bind(*args, **kwargs)

    calls = []

    def forbidden_service(*args, **kwargs):

        calls.append("service construction")

        raise RuntimeError(
            "IBM service construction forbidden"
        )

    tokens = (
        "",
        " ",
        "\t",
        "\r\n",
        " \t\r\n "
    )

    require(
        hasattr(cli, "QiskitRuntimeService"),
        "Unexpected IBM service binding"
    )

    require(
        hasattr(cli, "getpass"),
        "Unexpected token input binding"
    )

    for index, token in enumerate(tokens, 1):

        with (
            patch.object(
                cli.getpass,
                "getpass",
                return_value=token
            ) as prompt,
            patch.object(
                cli,
                "QiskitRuntimeService",
                side_effect=forbidden_service
            ) as service
        ):

            try:
                function(*args, **kwargs)

            except RuntimeError as error:

                require(
                    str(error) == "Empty IBM token",
                    "Unexpected validation error: " + str(error)
                )

            else:
                raise RuntimeError(
                    "Empty token unexpectedly accepted"
                )

            require(
                prompt.call_count == 1,
                "Unexpected token prompt count"
            )

            require(
                service.call_count == 0,
                "IBM service constructor reached"
            )

        print("PASS: Empty token case", index)

    require(calls == [], "Unexpected service construction")

    require(
        activity == expected_activity,
        "Unexpected socket activity during token validation"
    )

    require(
        hashlib.sha256(cli_path.read_bytes()).hexdigest()
        == CLI_SHA256,
        "Operational CLI changed"
    )

    print("Empty token cases: 5/5 PASS")
    print("IBM service construction attempts: 0")
    print("Unexpected socket activity: 0")
    print("Operational CLI fingerprint: MATCH")
    print("EMPTY TOKEN REGRESSION: PASS")

if __name__ == "__main__":

    require(len(sys.argv) == 2, "Expected project root")

    run_regression(sys.argv[1])
