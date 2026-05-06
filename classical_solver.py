import itertools
import numpy as np


def brute_force_solve(network, include_emergency=True):
    n = network.num_intersections
    best_energy = np.inf
    best_bitstring = None
    all_configs = []

    for bits in itertools.product([0, 1], repeat=n):
        spins = [1 - 2 * b for b in bits]
        energy = 0.0

        for i, h_i in network.local_weights.items():
            energy += h_i * spins[i]

        for (i, j), J_ij in network.interaction_weights.items():
            energy += J_ij * spins[i] * spins[j]

        if include_emergency and network.emergency_path:
            lam = network.emergency_penalty
            for k in network.emergency_path:
                energy += lam * (1 - spins[k])

        bitstring = "".join(str(b) for b in bits)
        all_configs.append((bitstring, energy))

        if energy < best_energy:
            best_energy = energy
            best_bitstring = bitstring

    all_configs.sort(key=lambda x: x[1])

    return {
        "best_bitstring": best_bitstring,
        "best_energy": best_energy,
        "all_configs": all_configs,
    }
