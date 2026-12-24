"""Offline IBM SDK regression with strict activity classification.

All observed socket operations remain blocked.
Known local initialization probes are classified, not permitted.
No quantum hardware execution is authorized.
This is not an operating-system security sandbox.
"""

import hashlib
import importlib.metadata
import sys
import traceback
from pathlib import Path
from unittest.mock import patch

sys.dont_write_bytecode = True

HARDWARE_AUTHORIZED = False
SECURITY_SANDBOX = False

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def classify(event, phase, frames):

    if phase != "IBM options import":
        return "UNEXPECTED"

    if event == "socket.__new__":

        if any(
            filename.replace("\\", "/").lower().endswith(
                "/urllib3/util/connection.py"
            )
            and function == "_has_ipv6"
            for filename, function in frames
        ):
            return "LOCAL_IPV6_PROBE"

    if event == "socket.gethostname":

        platform_origin = any(
            filename.replace("\\", "/").lower().endswith(
                "/platform.py"
            )
            and function == "_node"
            for filename, function in frames
        )

        sdk_origin = any(
            filename.replace("\\", "/").lower().endswith(
                "/ibm_platform_services/common.py"
            )
            and function == "get_system_info"
            for filename, function in frames
        )

        if platform_origin and sdk_origin:
            return "LOCAL_HOSTNAME_PROBE"

    return "UNEXPECTED"

def run_regression(root):

    root = Path(root).resolve(strict=True)

    pins = {
        "smartselect_v040_session_record.py":
            "b4c22ada4993a4c915e7311f7f1f6104c1e068e027e56235b551d7956cd28e98",
        "smartselect_v040_final_controller.py":
            "ddc157c80aee96428e71d45cd9042db569e08a39fbd3b4b5ebe530289d3a8625"
    }

    for name, expected in pins.items():
        require(
            hashlib.sha256(
                (root / name).read_bytes()
            ).hexdigest() == expected,
            "Operational fingerprint mismatch: " + name
        )

    sys.path.insert(0, str(root))

    checks = []

    def check(name, condition):
        require(condition, name)
        checks.append(name)
        print("PASS:", name, flush=True)

    ipv6 = [
        ("site-packages/urllib3/util/connection.py", "_has_ipv6")
    ]

    hostname = [
        ("site-packages/ibm_platform_services/common.py", "get_system_info"),
        ("Lib/platform.py", "_node")
    ]

    cases = [
        ("socket.__new__", "IBM options import", ipv6, "LOCAL_IPV6_PROBE"),
        ("socket.gethostname", "IBM options import", hostname, "LOCAL_HOSTNAME_PROBE"),
        ("socket.connect", "IBM options import", ipv6, "UNEXPECTED"),
        ("socket.getaddrinfo", "IBM options import", hostname, "UNEXPECTED"),
        ("socket.__new__", "Executor construction", ipv6, "UNEXPECTED"),
        ("socket.gethostname", "Executor construction", hostname, "UNEXPECTED"),
        ("socket.__new__", "IBM options import", [], "UNEXPECTED"),
        ("socket.gethostname", "IBM options import", hostname[:1], "UNEXPECTED"),
        ("socket.gethostname", "IBM options import", hostname[1:], "UNEXPECTED"),
        ("execution", "IBM options import", ipv6, "UNEXPECTED")
    ]

    for index, (event, phase, frames, expected) in enumerate(cases, 1):

        check(
            "Classification case " + str(index),
            classify(event, phase, frames) == expected
        )

    activity = []
    phase = "Guard self-test"

    def audit(event, args):

        if event.startswith("socket."):

            stack = traceback.extract_stack()[:-1]

            frames = [
                (frame.filename, frame.name)
                for frame in stack
            ]

            category = classify(event, phase, frames)

            activity.append((phase, event, category))

            print(
                "BLOCKED:", phase,
                "|", event,
                "|", category,
                flush=True
            )

            print(
                "".join(traceback.format_list(stack[-18:])),
                flush=True
            )

            raise PermissionError(
                "Network operation forbidden: " + event
            )

    sys.addaudithook(audit)

    try:
        sys.audit("socket.connect", None, None)
    except PermissionError:

        check(
            "Network guard self-test",
            activity == [
                ("Guard self-test", "socket.connect", "UNEXPECTED")
            ]
        )

    else:
        raise RuntimeError("Network guard inactive")

    activity.clear()

    phase = "Qiskit import"

    from qiskit.providers.fake_provider import GenericBackendV2

    phase = "IBM options import"

    from qiskit_ibm_runtime.options_models.sampler import SamplerOptions

    phase = "IBM Executor import"

    from qiskit_ibm_runtime.executor_sampler import Sampler

    from qiskit_ibm_runtime.fake_provider.local_service import (
        QiskitRuntimeLocalService
    )

    phase = "Operational imports"

    import smartselect_v040_session_record as records
    import smartselect_v040_final_controller as controller

    check(
        "Operational SamplerOptions binding",
        records.SamplerOptions is SamplerOptions
    )

    check(
        "Operational Executor binding",
        controller.Sampler is Sampler
    )

    check(
        "Authenticated session record import",
        Path(records.__file__).resolve()
        == root / "smartselect_v040_session_record.py"
    )

    check(
        "Authenticated controller import",
        Path(controller.__file__).resolve()
        == root / "smartselect_v040_final_controller.py"
    )

    descriptor = "a" * 64

    phase = "Options construction"

    options = records.build_sampler_options(descriptor)

    check(
        "Actual SDK options model",
        type(options) is SamplerOptions
    )

    def forbidden(*args, **kwargs):

        activity.append(
            (phase, "execution", "UNEXPECTED")
        )

        print(
            "BLOCKED EXECUTION:",
            phase,
            "".join(traceback.format_stack(limit=18)),
            flush=True
        )

        raise RuntimeError("Execution forbidden")

    with (
        patch.object(Sampler, "run", forbidden),
        patch.object(GenericBackendV2, "run", forbidden)
    ):

        phase = "Backend construction"

        backend = GenericBackendV2(
            num_qubits=3,
            seed=12345
        )

        phase = "Executor construction"

        sampler = Sampler(
            mode=backend,
            options=options
        )

        check(
            "Actual Executor constructor",
            type(sampler) is Sampler
        )

        check(
            "Effective options model",
            type(sampler.options) is SamplerOptions
        )

        check(
            "Backend identity",
            sampler._backend is backend
        )

        check(
            "Offline mode semantics",
            sampler._mode is None
        )

        check(
            "Local runtime service",
            isinstance(
                sampler._service,
                QiskitRuntimeLocalService
            )
        )

        effective = sampler.options

        check(
            "Default shots",
            effective.default_shots == 1000
        )

        check(
            "Dynamical decoupling disabled",
            effective.dynamical_decoupling.enable is False
        )

        check(
            "Gate twirling disabled",
            effective.twirling.enable_gates is False
        )

        check(
            "Measurement twirling disabled",
            effective.twirling.enable_measure is False
        )

        check(
            "Exact job tags",
            list(effective.environment.job_tags)
            == [
                "qnoid",
                "smartselect-v040",
                "experiment-012",
                "qnoid-" + descriptor
            ]
        )

    phase = "Invalid descriptor validation"

    for index, invalid in enumerate(
        (None, True, 123, "", "a" * 63,
         "a" * 65, "g" * 64, "A" * 64),
        1
    ):

        try:
            records.build_sampler_options(invalid)
        except RuntimeError:
            check(
                "Invalid descriptor rejected " + str(index),
                True
            )
        else:
            raise RuntimeError("Invalid descriptor accepted")

    expected_activity = [
        (
            "IBM options import",
            "socket.__new__",
            "LOCAL_IPV6_PROBE"
        ),
        (
            "IBM options import",
            "socket.gethostname",
            "LOCAL_HOSTNAME_PROBE"
        )
    ]

    print("\n=== FINAL SDK ACTIVITY ===")

    for record in activity:
        print(record)

    check(
        "Exact blocked initialization pattern",
        activity == expected_activity
    )

    check(
        "Zero unexpected activity",
        not any(
            category == "UNEXPECTED"
            for _, _, category in activity
        )
    )

    check(
        "Zero observed connection or DNS attempts",
        not any(
            event in (
                "socket.connect",
                "socket.connect_ex",
                "socket.getaddrinfo",
                "socket.gethostbyname",
                "socket.gethostbyname_ex",
                "socket.gethostbyaddr"
            )
            for _, event, _ in activity
        )
    )

    check(
        "Zero observed execution attempts",
        not any(
            event == "execution"
            for _, event, _ in activity
        )
    )

    require(
        len(checks) == len(set(checks)) == 38,
        "Unexpected regression count: " + str(len(checks))
    )

    print("Qiskit:", importlib.metadata.version("qiskit"))
    print("IBM Runtime:", importlib.metadata.version("qiskit-ibm-runtime"))

    print("ACTUAL IBM SDK REGRESSION: 38/38 PASS")

if __name__ == "__main__":

    require(len(sys.argv) == 2, "Expected project root")

    run_regression(sys.argv[1])
