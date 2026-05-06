from qiskit.quantum_info import SparsePauliOp


def build_hamiltonian(network, include_emergency=True):
    n = network.num_intersections
    terms = []

    for i, h_i in network.local_weights.items():
        if h_i == 0.0:
            continue
        terms.append((_z_label(i, n), h_i))

    for (i, j), J_ij in network.interaction_weights.items():
        if J_ij == 0.0:
            continue
        terms.append((_zz_label(i, j, n), J_ij))

    if include_emergency and network.emergency_path:
        lam = network.emergency_penalty
        for k in network.emergency_path:
            terms.append(("I" * n, lam))
            terms.append((_z_label(k, n), -lam))

    hamiltonian = SparsePauliOp.from_list(terms).simplify()
    return hamiltonian


def _z_label(qubit, num_qubits):
    chars = ["I"] * num_qubits
    chars[qubit] = "Z"
    return "".join(reversed(chars))


def _zz_label(qubit_i, qubit_j, num_qubits):
    chars = ["I"] * num_qubits
    chars[qubit_i] = "Z"
    chars[qubit_j] = "Z"
    return "".join(reversed(chars))


def print_hamiltonian(hamiltonian):
    print("\n  Hamiltonian terms")
    print("  " + "-" * 21)
    for pauli, coeff in zip(hamiltonian.paulis, hamiltonian.coeffs):
        print(f"    ({coeff.real:+.2f})  {pauli}")
    print()
