from qiskit import QuantumCircuit
from research.quantumshield.heron_math.arithmetic.ripple_adder import majority, unmajority_add
from research.quantumshield.heron_math.prime_field.modular_addition import increment_at

def build_full_clean_modadd_11():
    """
    Specialised F11 modular adder.
    110 logical gates, depth 80, 16 qubits.
    |a, b, 0...> -> |a, (a+b) mod 11, 0...>
    121/121 fully clean.
    """
    qc = QuantumCircuit(16, name="FULL_CLEAN_MODADD_11")
    a = [0, 1, 2, 3]
    b = [4, 5, 6, 7]
    c_in = 8
    high = 9
    flag = 10
    temp = [11, 12, 13, 14]
    t_high = 15

    # Forward sum (majority network)
    majority(qc, a[0], b[0], c_in)
    majority(qc, a[1], b[1], a[0])
    majority(qc, a[2], b[2], a[1])
    majority(qc, a[3], b[3], a[2])
    qc.cx(a[3], high)
    unmajority_add(qc, a[3], b[3], a[2])
    unmajority_add(qc, a[2], b[2], a[1])
    unmajority_add(qc, a[1], b[1], a[0])
    unmajority_add(qc, a[0], b[0], c_in)

    # Constant reduction (subtract 11, controlled restore)
    sum_reg = b + [high]
    const = QuantumCircuit(5)
    for bit in (0, 1, 3):
        increment_at(const, list(range(5)), bit)
    qc.compose(const.inverse(), sum_reg, inplace=True)
    qc.cx(high, flag)

    const_c = QuantumCircuit(6)
    for bit in (0, 1, 3):
        increment_at(const_c, list(range(5)), bit, 5)
    qc.compose(const_c, sum_reg + [flag], inplace=True)

    # Non-destructive copy of reduced register
    for i in range(4):
        qc.cx(b[i], temp[i])
    qc.cx(high, t_high)

    # Exact inverse of the sum on the temporary (Qiskit inverse)
    sum_qc = QuantumCircuit(10)
    aa = [0, 1, 2, 3]
    bb = [4, 5, 6, 7]
    cin = 8
    hh = 9
    majority(sum_qc, aa[0], bb[0], cin)
    majority(sum_qc, aa[1], bb[1], aa[0])
    majority(sum_qc, aa[2], bb[2], aa[1])
    majority(sum_qc, aa[3], bb[3], aa[2])
    sum_qc.cx(aa[3], hh)
    unmajority_add(sum_qc, aa[3], bb[3], aa[2])
    unmajority_add(sum_qc, aa[2], bb[2], aa[1])
    unmajority_add(sum_qc, aa[1], bb[1], aa[0])
    unmajority_add(sum_qc, aa[0], bb[0], cin)

    mapping = a + temp + [c_in, t_high]
    qc.compose(sum_qc.inverse(), mapping, inplace=True)

    # Flag clear
    qc.cx(t_high, flag)
    qc.x(flag)

    # Restore temporary
    qc.compose(sum_qc, mapping, inplace=True)

    # Uncompute copy
    for i in range(4):
        qc.cx(b[i], temp[i])
    qc.cx(high, t_high)

    return qc
