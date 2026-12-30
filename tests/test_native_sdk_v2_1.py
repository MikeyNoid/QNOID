"""Actual installed Qiskit and IBM Runtime SDK; synthetic generic circuits only."""
import math
import unittest
from types import SimpleNamespace
import numpy as np
from qiskit import QuantumCircuit,transpile
from qiskit.circuit import Parameter
from qiskit.circuit.library import RXGate,RZGate,SXGate,XGate,CZGate,RZZGate
from qiskit.quantum_info import Operator,Statevector
from qiskit.transpiler import Target,InstructionProperties,CouplingMap
from research.qsmartselect.optimization import native_synthesis as n
from research.qsmartselect.integration import workload_selection_v2 as r
from research.qsmartselect.integration.workload_selection_v1 import calibration_snapshot

def target_fixture(width):
    t=Target(num_qubits=width)
    p=Parameter("theta")
    for gate in [RXGate(p),RZGate(p),SXGate(),XGate(),CZGate(),RZZGate(p)]:
        one=gate.num_qubits==1
        qargs=[(i,) for i in range(width)] if one else [(a,b) for a in range(width) for b in range(width) if abs(a-b)==1]
        e,d=(0.,0.) if gate.name=="rz" else (.00005,1e-8) if one else (.0035,7e-8) if gate.name=="cz" else (.001,3e-8)
        t.add_instruction(gate,{q:InstructionProperties(error=e,duration=d) for q in qargs})
    return SimpleNamespace(name="generic_offline_fixture",num_qubits=width,target=t)
def forward(width):
    q=QuantumCircuit(width)
    for i in range(width-1):
        q.cx(i,i+1);q.rx(.31,i);q.swap(i,i+1)
    return q
class SDK(unittest.TestCase):
    def test_both_exact_decomposers(self):
        a=transpile(forward(2),basis_gates=["rx","rz","sx","x","cz"],optimization_level=0,seed_transpiler=7)
        for method in n.METHODS:
            with self.subTest(method=method):
                b=n.synthesize_local(a,method)
                self.assertTrue(np.allclose(Operator(a).data,Operator(b).data,atol=1e-9,rtol=1e-9))
                self.assertLess(sum(b.count_ops().get(x,0) for x in n.ENTANGLERS),a.count_ops()["cz"])
    def test_widths_and_qpy(self):
        for width in (2,5,7,11):
            with self.subTest(width=width):
                backend=target_fixture(width);source=forward(width)
                base=transpile(source,basis_gates=["rx","rz","sx","x","cz"],
                               coupling_map=CouplingMap.from_line(width),initial_layout=list(range(width)),
                               optimization_level=0,seed_transpiler=7)
                snap=calibration_snapshot(backend)
                old,cs,blocks=n.build_candidates(base,backend,snap)
                self.assertTrue(blocks)
                self.assertTrue(any(x["eligible"] for x in cs.values()), "No eligible alternative in positive fixture")
                prior=r.native_record(base,backend,width,width)
                rng=np.random.default_rng(271828)
                for method,row in cs.items():
                    circuit=r._load(r._qpy_bytes(row["circuit"]))
                    after=r.native_record(circuit,backend,width,width)
                    self.assertEqual(prior["initial_layout"],after["initial_layout"])
                    self.assertEqual(prior["final_layout"],after["final_layout"])
                    for i in range(3):
                        state=rng.normal(size=2**width)+1j*rng.normal(size=2**width)
                        v=Statevector(state/np.linalg.norm(state))
                        self.assertTrue(np.allclose(v.evolve(base).data,v.evolve(circuit).data,atol=1e-8,rtol=1e-8))
    def test_missing_calibration(self):
        b=target_fixture(2)
        a=transpile(forward(2),basis_gates=["rx","rz","sx","x","cz"],coupling_map=CouplingMap.from_line(2),initial_layout=[0,1],optimization_level=0,seed_transpiler=7)
        with self.assertRaisesRegex(ValueError,"Missing gate calibration"):
            n.build_candidates(a,b,{"operations":[]})
if __name__=="__main__":unittest.main()
