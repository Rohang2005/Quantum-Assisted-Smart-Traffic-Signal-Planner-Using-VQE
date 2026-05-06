import matplotlib.pyplot as plt
import networkx as nx
import streamlit as st

from classical_solver import brute_force_solve
from hamiltonian import build_hamiltonian
from traffic_model import TrafficNetwork
from vqe_solver import run_vqe


ROUTE_OPTIONS = {
    "Fire Station Road -> City Hospital Junction": [2, 0],
    "City Hospital Junction -> Market Square": [0, 1],
    "Market Square -> School Crossing": [1, 3],
    "Fire Station Road -> School Crossing": [2, 3],
}


def signal_text(bit):
    return "NS green" if bit == "0" else "EW green"


def emergency_route_clear(network, bitstring):
    return all(bitstring[i] == "0" for i in network.emergency_path)


def signal_rows(network, bitstring):
    rows = []
    for i, bit in enumerate(bitstring):
        counts = network.vehicle_counts[i]
        rows.append(
            {
                "ID": i,
                "Intersection": network.intersection_label(i),
                "NS vehicles": counts["ns"],
                "EW vehicles": counts["ew"],
                "Recommended signal": signal_text(bit),
                "Bit": bit,
            }
        )
    return rows


def plot_network(network, bitstring):
    graph = network.graph
    pos = nx.get_node_attributes(graph, "pos")

    fig, ax = plt.subplots(figsize=(6, 6))
    node_colours = ["#43A047" if bit == "0" else "#FB8C00" for bit in bitstring]
    node_labels = {
        i: f"{i}\n{signal_text(bitstring[i]).replace(' green', '')}"
        for i in range(network.num_intersections)
    }
    edge_labels = {
        (i, j): f"J={weight:.2f}"
        for (i, j), weight in network.interaction_weights.items()
    }

    nx.draw_networkx_edges(
        graph,
        pos,
        ax=ax,
        width=2.5,
        alpha=0.45,
        edge_color="#757575",
    )
    nx.draw_networkx_edge_labels(
        graph,
        pos,
        edge_labels=edge_labels,
        ax=ax,
        font_size=8,
    )
    nx.draw_networkx_nodes(
        graph,
        pos,
        ax=ax,
        node_size=1800,
        node_color=node_colours,
        edgecolors="#333333",
        linewidths=2,
    )
    nx.draw_networkx_labels(graph, pos, node_labels, ax=ax, font_weight="bold")

    if network.emergency_path:
        route_edges = [
            (network.emergency_path[i], network.emergency_path[i + 1])
            for i in range(len(network.emergency_path) - 1)
        ]
        nx.draw_networkx_nodes(
            graph,
            pos,
            nodelist=network.emergency_path,
            ax=ax,
            node_size=2100,
            node_color="none",
            edgecolors="#D32F2F",
            linewidths=3,
        )
        if route_edges:
            nx.draw_networkx_edges(
                graph,
                pos,
                edgelist=route_edges,
                ax=ax,
                width=4,
                edge_color="#D32F2F",
                style="dashed",
            )

    ax.set_title(f"Recommended Signal Plan: {bitstring}", fontweight="bold")
    ax.set_xlim(-0.45, 1.45)
    ax.set_ylim(-0.45, 1.45)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    return fig


def plot_energy_landscape(classical_result):
    configs = classical_result["all_configs"]
    labels = [config[0] for config in configs]
    energies = [config[1] for config in configs]
    best = classical_result["best_bitstring"]

    fig, ax = plt.subplots(figsize=(9, 4.5))
    colours = ["#D32F2F" if label == best else "#90CAF9" for label in labels]
    ax.bar(range(len(labels)), energies, color=colours)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45, ha="right")
    ax.set_xlabel("Signal plan bitstring")
    ax.set_ylabel("Energy score")
    ax.set_title("Energy Landscape for All Signal Plans")
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    return fig


def plot_convergence(energy_history):
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(range(1, len(energy_history) + 1), energy_history, color="#1976D2")
    ax.set_xlabel("VQE cost-function evaluation")
    ax.set_ylabel("Energy score")
    ax.set_title("VQE Convergence")
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    return fig


def build_sidebar_inputs():
    default_network = TrafficNetwork.default_network()

    with st.sidebar.form("traffic_constraints"):
        st.subheader("Dummy Traffic Constraints")
        zone_type = st.selectbox(
            "City zone",
            ["Hospital Corridor", "Market Zone", "School Zone", "Residential Zone"],
        )

        vehicle_counts = {}
        for i in range(default_network.num_intersections):
            st.markdown(f"**{i}. {default_network.intersection_label(i)}**")
            col_ns, col_ew = st.columns(2)
            with col_ns:
                ns_count = st.number_input(
                    "NS vehicles",
                    min_value=0,
                    max_value=200,
                    value=default_network.vehicle_counts[i]["ns"],
                    step=5,
                    key=f"ns_{i}",
                )
            with col_ew:
                ew_count = st.number_input(
                    "EW vehicles",
                    min_value=0,
                    max_value=200,
                    value=default_network.vehicle_counts[i]["ew"],
                    step=5,
                    key=f"ew_{i}",
                )
            vehicle_counts[i] = {"ns": int(ns_count), "ew": int(ew_count)}

        st.subheader("Emergency Priority")
        emergency_active = st.checkbox("Emergency vehicle active", value=True)
        selected_route = st.selectbox("Priority route", list(ROUTE_OPTIONS))

        st.subheader("Quantum Settings")
        max_iterations = st.slider("VQE iterations", 50, 500, 250, step=50)
        seed = st.number_input("Random seed", min_value=1, max_value=999, value=42)

        submitted = st.form_submit_button("Run Quantum Optimizer")

    emergency_path = ROUTE_OPTIONS[selected_route] if emergency_active else []
    return submitted, {
        "zone_type": zone_type,
        "vehicle_counts": vehicle_counts,
        "emergency_active": emergency_active,
        "emergency_path": emergency_path,
        "route_label": selected_route,
        "max_iterations": max_iterations,
        "seed": int(seed),
    }


def main():
    st.set_page_config(
        page_title="Quantum Smart Traffic Planner",
        layout="wide",
    )

    st.title("Quantum-Assisted Smart Traffic Signal Planner")
    st.caption(
        "A QCC mini project that maps traffic-light planning to an Ising "
        "Hamiltonian and solves it with VQE."
    )

    submitted, inputs = build_sidebar_inputs()

    st.markdown(
        """
        Use the sidebar to enter dummy constraints such as the city zone,
        vehicle count in each direction, and whether an emergency vehicle needs
        signal priority. The app converts those values into an Ising
        Hamiltonian and runs VQE to recommend a traffic-light bitstring.
        """
    )

    if not submitted:
        st.info("Enter constraints in the sidebar and click Run Quantum Optimizer.")
        return

    network = TrafficNetwork.from_constraints(
        zone_type=inputs["zone_type"],
        vehicle_counts=inputs["vehicle_counts"],
        emergency_path=inputs["emergency_path"],
    )
    hamiltonian = build_hamiltonian(
        network,
        include_emergency=inputs["emergency_active"],
    )

    with st.spinner("Running VQE and classical verification..."):
        vqe_result = run_vqe(
            hamiltonian,
            num_qubits=network.num_intersections,
            max_iterations=inputs["max_iterations"],
            seed=inputs["seed"],
        )
        classical_result = brute_force_solve(
            network,
            include_emergency=inputs["emergency_active"],
        )

    verified_bitstring = classical_result["best_bitstring"]
    match = vqe_result.optimal_bitstring == verified_bitstring
    energy_gap = abs(vqe_result.optimal_energy - classical_result["best_energy"])

    col_a, col_b, col_c, col_d = st.columns(4)
    col_a.metric("VQE signal plan", vqe_result.optimal_bitstring)
    col_b.metric("Verified best plan", verified_bitstring)
    col_c.metric("VQE confidence", f"{vqe_result.optimal_probability:.1%}")
    col_d.metric("Energy gap", f"{energy_gap:.4f}")

    if match:
        st.success("VQE matched the classically verified optimum.")
    else:
        st.warning(
            "VQE found a close candidate, but the classical verifier found a "
            "lower-energy plan for this small demo network."
        )

    tabs = st.tabs(["Signal Plan", "Network View", "Energy", "Explain"])

    with tabs[0]:
        st.subheader("Recommended Signal Plan")
        st.write(
            "For this class demo, the final recommendation uses the classically "
            "verified best bitstring after comparing it with the VQE result."
        )
        st.table(signal_rows(network, verified_bitstring))
        if network.emergency_path:
            clear = emergency_route_clear(network, verified_bitstring)
            route_names = " -> ".join(
                network.intersection_label(i) for i in network.emergency_path
            )
            st.write(f"Emergency route: **{route_names}**")
            st.write(f"Emergency route clear: **{'YES' if clear else 'NO'}**")

    with tabs[1]:
        st.subheader("Traffic Network")
        st.pyplot(plot_network(network, verified_bitstring))

    with tabs[2]:
        st.subheader("Optimization Evidence")
        left, right = st.columns(2)
        with left:
            st.pyplot(plot_convergence(vqe_result.energy_history))
        with right:
            st.pyplot(plot_energy_landscape(classical_result))

    with tabs[3]:
        st.subheader("How to Explain This")
        st.markdown(
            f"""
            - Zone selected: **{inputs["zone_type"]}**
            - Each intersection is represented as one qubit.
            - Bit `0` means north-south green, and bit `1` means east-west green.
            - Vehicle counts are converted into local demand weights.
            - Connected roads become coupling terms in the Hamiltonian.
            - The emergency route adds a penalty if its intersections are not
              north-south green.
            - VQE searches for a low-energy bitstring, and the classical solver
              verifies the best answer for this small 4-intersection demo.
            """
        )


if __name__ == "__main__":
    main()
