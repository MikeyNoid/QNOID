
class ReversibleArithmeticOracle:
    """Reserved interface for scalable reversible arithmetic."""

    def __init__(self, curve):
        self.curve = curve

    def build(self):
        raise NotImplementedError(
            "Scalable reversible point arithmetic is a future stage."
        )
