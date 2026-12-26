from qiskit_ibm_runtime.fake_provider import FakeFez, FakeKingston


def load_fake_backends():
    return {
        "FakeFez": FakeFez(),
        "FakeKingston": FakeKingston(),
    }
