import matplotlib.pyplot as plt
import matplotlib
import networkx as nx
import numpy as np

from traffic_model import TrafficNetwork
from hamiltonian import build_hamiltonian, print_hamiltonian
from vqe_solver import run_vqe
from classical_solver import brute_force_solve

matplotlib.rcParams.update({
    "font.size": 12,
    "figure.dpi": 120,
    "savefig.dpi": 150,
})


def interpret_bitstring(bitstring):
    return [
        (i, b, "NS green |0>" if b == "0" else "EW green |1>")
        for i, b in enumerate(bitstring)
    ]


def emergency_route_clear(network, bitstring):
    return all(bitstring[i] == "0" for i in network.emergency_path)


def print_signal_plan(network, bitstring):
    print("\n  -- Application Output: Recommended Signal Plan " + "-" * 4)
    print(f"  Signal plan bitstring : {bitstring}")
    print(f"  Emergency route clear : {'YES' if emergency_route_clear(network, bitstring) else 'NO'}")
    print()
    for i, bit, signal in interpret_bitstring(bitstring):
        location = network.intersection_label(i)
        print(f"    {i} {location:<24} -> {signal}")


def print_results(network, vqe_result, classical_result):
    print("\n" + "=" * 58)
    print("  RESULTS")
    print("=" * 58)

    print("\n  -- VQE (Quantum) " + "-" * 30)
    print(f"  Optimal bitstring : {vqe_result.optimal_bitstring}")
    print(f"  Minimum energy    : {vqe_result.optimal_energy:.4f}")
    print(f"  Signal confidence : {vqe_result.optimal_probability:.2%}")
    print(f"  Function evals    : {vqe_result.num_evaluations}")
    print()
    for i, bit, name in interpret_bitstring(vqe_result.optimal_bitstring):
        print(f"    {i} {network.intersection_label(i):<24} -> {name}")

    print("\n  -- Classical Brute Force " + "-" * 22)
    print(f"  Optimal bitstring : {classical_result['best_bitstring']}")
    print(f"  Minimum energy    : {classical_result['best_energy']:.4f}")
    print()
    print("  Full energy landscape (sorted):")
    for bs, energy in classical_result["all_configs"]:
        tag = "  <-- optimal" if bs == classical_result["best_bitstring"] else ""
        print(f"    {bs}  ->  E = {energy:+.4f}{tag}")

    print("\n  -- Comparison " + "-" * 33)
    match = vqe_result.optimal_bitstring == classical_result["best_bitstring"]
    print(f"  VQE matches classical optimum : {'YES' if match else 'NO'}")
    gap = abs(vqe_result.optimal_energy - classical_result["best_energy"])
    print(f"  Energy gap                    : {gap:.6f}")
    print_signal_plan(network, classical_result["best_bitstring"])
    print("=" * 58)


def plot_convergence(energy_history):
    fig, ax = plt.subplots(figsize=(9, 5))
    iters = range(1, len(energy_history) + 1)
    ax.plot(iters, energy_history, color="#1976D2", lw=1.4, alpha=0.85)

    min_e = min(energy_history)
    min_i = energy_history.index(min_e) + 1
    ax.axhline(min_e, color="#D32F2F", ls="--", lw=1, alpha=0.7,
               label=f"Min energy = {min_e:.4f}")
    ax.scatter([min_i], [min_e], color="#D32F2F", s=70, zorder=5)

    ax.set_xlabel("Cost-function evaluation")
    ax.set_ylabel("Energy <H>  (congestion score)")
    ax.set_title("VQE Convergence for Traffic Signal Planning")
    ax.legend(loc="upper right")
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig("convergence_plot.png")
    print("\n  Saved -> convergence_plot.png")
    plt.show()


def plot_energy_landscape(classical_result):
    configs = classical_result["all_configs"]
    labels = [c[0] for c in configs]
    energies = [c[1] for c in configs]
    best = classical_result["best_bitstring"]

    fig, ax = plt.subplots(figsize=(10, 5))
    colours = ["#D32F2F" if b == best else "#90CAF9" for b in labels]
    ax.bar(range(len(labels)), energies, color=colours, edgecolor="white")
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45, ha="right", fontsize=9)
    ax.set_xlabel("Configuration (bitstring)")
    ax.set_ylabel("Energy  (congestion score)")
    ax.set_title("Signal Plan Energy Landscape")
    ax.grid(axis="y", alpha=0.25)

    from matplotlib.patches import Patch
    ax.legend(handles=[
        Patch(facecolor="#D32F2F", label="Optimal"),
        Patch(facecolor="#90CAF9", label="Other"),
    ])
    fig.tight_layout()
    fig.savefig("energy_landscape.png")
    print("  Saved -> energy_landscape.png")
    plt.show()


def plot_traffic_network(network, optimal_bitstring):
    G = network.graph
    pos = nx.get_node_attributes(G, "pos")

    fig, ax = plt.subplots(figsize=(7, 7))

    node_colours, node_labels = [], {}
    for i in range(network.num_intersections):
        if optimal_bitstring[i] == "0":
            node_colours.append("#43A047")
            node_labels[i] = f"{i}\nNS"
        else:
            node_colours.append("#FB8C00")
            node_labels[i] = f"{i}\nEW"

    edge_labels = {
        (i, j): f"J={w:.1f}"
        for (i, j), w in network.interaction_weights.items()
    }
    nx.draw_networkx_edges(G, pos, ax=ax, width=2.5, alpha=0.5,
                           edge_color="#757575")
    nx.draw_networkx_edge_labels(G, pos, edge_labels, ax=ax,
                                  font_size=9, font_color="#424242")

    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=2000,
                           node_color=node_colours,
                           edgecolors="#333333", linewidths=2)
    nx.draw_networkx_labels(G, pos, node_labels, ax=ax,
                            font_size=11, font_weight="bold")

    if network.emergency_path:
        path = network.emergency_path
        emerg_edges = [(path[k], path[k + 1]) for k in range(len(path) - 1)]
        if emerg_edges:
            nx.draw_networkx_edges(G, pos, edgelist=emerg_edges, ax=ax,
                                   width=4, alpha=0.8,
                                   edge_color="#D32F2F", style="dashed")
        nx.draw_networkx_nodes(G, pos, nodelist=path, ax=ax,
                               node_size=2300, node_color="none",
                               edgecolors="#D32F2F", linewidths=3)

    ax.set_title(f"Recommended Signal Plan: {optimal_bitstring}",
                 fontsize=14, fontweight="bold")

    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    ax.legend(handles=[
        Patch(facecolor="#43A047", edgecolor="#333", label="NS green |0>"),
        Patch(facecolor="#FB8C00", edgecolor="#333", label="EW green |1>"),
        Line2D([0], [0], color="#D32F2F", lw=3, ls="--",
               label="Emergency path"),
    ], loc="upper right", fontsize=10)

    ax.set_xlim(-0.5, 1.5)
    ax.set_ylim(-0.5, 1.5)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig("traffic_network.png")
    print("  Saved -> traffic_network.png")
    plt.show()


def main():
    print("\n" + "=" * 58)
    print("  QUANTUM-ASSISTED SMART TRAFFIC SIGNAL PLANNER")
    print("=" * 58)

    network = TrafficNetwork.default_network()
    network.describe()

    print("\n  Building Ising Hamiltonian ...")
    hamiltonian = build_hamiltonian(network, include_emergency=True)
    print_hamiltonian(hamiltonian)

    vqe_result = run_vqe(
        hamiltonian,
        num_qubits=network.num_intersections,
        max_iterations=500,
        seed=42,
    )

    print("\n  Running classical brute-force search ...")
    classical_result = brute_force_solve(network, include_emergency=True)

    print_results(network, vqe_result, classical_result)

    print("\n  Generating visualisations ...")
    plot_convergence(vqe_result.energy_history)
    plot_energy_landscape(classical_result)
    plot_traffic_network(network, classical_result["best_bitstring"])

    print("\n  Done.\n")


if __name__ == "__main__":
    main()
