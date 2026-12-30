"""Versioned F11 mathematical candidate catalogue. Original adder unchanged."""
def build_f11_adder_candidates():
    """Return clean logical candidates with identical six-pass SDK cleanup.

    Historical native circuits must be loaded from their exact preserved QPY,
    not recreated via this catalogue.
    """
    from qiskit.transpiler import PassManager
    from qiskit.transpiler.passes import InverseCancellation, CommutativeCancellation
    from .modular_addition_11 import build_modular_addition_11
    from .modular_addition_11_copy import build_full_clean_modadd_11
    from .modular_addition_11_inplace import build_inplace_modadd_11
    result={}
    for name,builder in (("baseline",build_modular_addition_11),
                         ("copy_candidate",build_full_clean_modadd_11),
                         ("inplace_candidate",build_inplace_modadd_11)):
        qc=builder()
        pm=PassManager([InverseCancellation(),CommutativeCancellation()])
        for _ in range(6):qc=pm.run(qc)
        result[name]=qc
    return result
