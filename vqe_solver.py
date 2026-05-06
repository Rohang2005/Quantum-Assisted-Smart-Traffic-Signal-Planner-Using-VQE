import numpy as np
from scipy.optimize import minimize

from qiskit.circuit.library import EfficientSU2
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import Statevector

class VQEResult:

    def __init__(self):
        self.optimal_energy = None
        self.optimal_params = None
        self.optimal_bitstring = None
        self.optimal_probability = None
        self.energy_history = []
        self.num_evaluations = 0


def run_vqe(hamiltonian, num_qubits, max_iterations=300, seed=42):
    rng = np.random.default_rng(seed)

    ansatz = EfficientSU2(
        num_qubits=num_qubits,
        su2_gates=["ry", "rz"],
        entanglement="circular",
        reps=2,
    )
    num_params = ansatz.num_parameters
    initial_params = rng.uniform(-np.pi, np.pi, size=num_params)

    estimator = StatevectorEstimator()
    result = VQEResult()

    def cost_function(params):
        bound_circuit = ansatz.assign_parameters(params)
        job = estimator.run([(bound_circuit, hamiltonian)])
        energy = float(np.real(job.result()[0].data.evs))
        result.energy_history.append(energy)
        return energy

    print("\n  Running VQE optimisation ...")
    print(f"    Qubits          : {num_qubits}")
    print(f"    Ansatz          : EfficientSU2  (reps=2, circular)")
    print(f"    Parameters      : {num_params}")
    print(f"    Optimiser       : COBYLA  (max iter {max_iterations})")

    opt = minimize(
        cost_function,
        x0=initial_params,
        method="COBYLA",
        options={"maxiter": max_iterations, "rhobeg": 0.5},
    )

    result.optimal_energy = opt.fun
    result.optimal_params = opt.x
    result.num_evaluations = len(result.energy_history)

    final_circuit = ansatz.assign_parameters(opt.x)
    sv = Statevector(final_circuit)
    probs = sv.probabilities_dict()

    qiskit_bitstring = max(probs, key=probs.get)
    result.optimal_bitstring = qiskit_bitstring[::-1]
    result.optimal_probability = float(probs[qiskit_bitstring])

    print(f"    Evaluations     : {result.num_evaluations}")
    print(f"    Final energy    : {result.optimal_energy:.6f}")
    print(f"    Best signal prob: {result.optimal_probability:.2%}")

    return result
