# Quantum-Assisted Smart Traffic Signal Planner

A small proof-of-concept that uses the **Variational Quantum Eigensolver
(VQE)** to recommend traffic-light settings for an emergency corridor in a
city.

The road network is modelled as four intersections connected by roads. Each
signal can be **north–south green** or **east–west green**. The goal is to
pick the combination of signal states that minimises overall congestion while
keeping a chosen emergency route clear.

The optimisation problem is encoded as an **Ising Hamiltonian** and solved
two ways:

1. **Quantum** – VQE on a Qiskit circuit with the `EfficientSU2` ansatz,
   `StatevectorEstimator`, and the COBYLA optimiser.
2. **Classical** – brute-force search over all `2^n` bitstrings, used as a
   ground-truth check.

A Streamlit dashboard is included so you can change the network state
(vehicle counts, emergency route, zone type) and re-run the optimiser
interactively.

---

## Features

- Hybrid quantum-classical optimisation with Qiskit 1.x.
- Emergency-vehicle routing constraint via a tunable penalty term.
- Classical brute-force verification for the ground-truth energy.
- Three matplotlib visualisations: VQE convergence, full energy landscape,
  and the recommended signal plan drawn on the road graph.
- Interactive Streamlit UI for ad-hoc scenarios.

---

## Installation

Clone the repo and create a virtual environment:

```bash
git clone https://github.com/<your-username>/quantum-traffic-planner.git
cd quantum-traffic-planner

python -m venv .venv
```

Activate the environment and install dependencies:

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux / macOS:**

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Usage

### 1. Command-line run

Runs the full pipeline on the default network and saves three plots to the
project root.

```bash
python main.py
```

Outputs:

| File | Description |
|---|---|
| `convergence_plot.png` | VQE energy vs. cost-function evaluations |
| `energy_landscape.png` | Energy of every possible signal plan |
| `traffic_network.png` | Recommended plan drawn on the road graph |

The console also prints the Hamiltonian terms, the VQE result, the classical
optimum, and a comparison of the two.

### 2. Streamlit dashboard

```bash
streamlit run streamlit_app.py
```

The UI lets you adjust:

- zone type (Hospital Corridor, Market Zone, School Zone, Residential Zone)
- north–south and east–west vehicle counts at each intersection
- whether an emergency vehicle is active and which route it takes
- the maximum number of VQE iterations

Each run displays the VQE plan, the classical optimum, confidence and energy
gap, the signal-plan table, the network graph, and both plots.

---

## How It Works

The traffic problem is mapped to an Ising model:

| Traffic concept | Ising representation |
|---|---|
| Intersection | Qubit |
| NS green | Bit `0`, spin `+1`, Z eigenvalue `+1` |
| EW green | Bit `1`, spin `−1`, Z eigenvalue `−1` |
| Local traffic demand | Local field `h_i Z_i` |
| Road relationship | Coupling `J_ij Z_i Z_j` |
| Emergency priority | Penalty rewarding NS green on the route |

The full Hamiltonian is:

```text
H = Σ h_i Z_i  +  Σ J_ij Z_i Z_j  +  emergency-priority terms
```

VQE searches for the parameter vector that minimises `⟨ψ(θ)|H|ψ(θ)⟩`. The
most-probable bitstring of the optimised state is the recommended signal
plan. The classical solver evaluates `H` on all `2^n` bitstrings and is used
to verify the quantum result.

A bitstring such as `0001` reads left-to-right as intersections 0, 1, 2, 3.
For `0001`:

| Intersection | Signal |
|---|---|
| 0 City Hospital Junction | NS green |
| 1 Market Square | NS green |
| 2 Fire Station Road | NS green |
| 3 School Crossing | EW green |

---

## Project Structure

```text
.
├── traffic_model.py      # Intersections, roads, demand, emergency route
├── hamiltonian.py        # Builds the SparsePauliOp Hamiltonian
├── vqe_solver.py         # VQE with EfficientSU2 + StatevectorEstimator + COBYLA
├── classical_solver.py   # Brute-force search over all 2^n configurations
├── main.py               # CLI entry point + plot generation
├── streamlit_app.py      # Interactive dashboard
├── requirements.txt
├── LICENSE
└── README.md
```

---

## Requirements

- Python 3.9+
- qiskit ≥ 1.0
- numpy, scipy, matplotlib, networkx, streamlit

All pinned in `requirements.txt`.

---

## License

Released under the [MIT License](LICENSE).
