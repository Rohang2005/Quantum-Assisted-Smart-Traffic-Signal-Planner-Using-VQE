# Quantum-Assisted Smart Traffic Signal Planner

This is a small application-based QCC project that uses the **Variational
Quantum Eigensolver (VQE)** to recommend traffic-light settings for a smart
city emergency corridor.

The project is intentionally compact for a class review: it has four
intersections, one emergency vehicle route, a quantum optimization step, a
classical verification step, three visual outputs, and a Streamlit UI where
dummy traffic constraints can be entered.

---

## Final Review Pitch

In this project, I model a small city traffic network where an emergency
vehicle needs a clear route from **Fire Station Road** to **City Hospital
Junction**. Each traffic signal can choose one of two states: north-south green
or east-west green. The aim is to find the signal pattern that reduces overall
congestion while keeping the emergency route open.

To solve this, I convert the traffic problem into an **Ising Hamiltonian** and
use VQE in Qiskit to search for the lowest-energy configuration. Lower energy
means a better traffic signal plan. I also run a classical brute-force solver
to verify the quantum result because the demo network is small enough to check
all possible signal combinations.

---

## Real-World Application

The project represents a simplified **smart traffic control system**.

Example use case:

1. A city detects an ambulance or fire truck.
2. The road network around the route is converted into an optimization problem.
3. The quantum optimizer recommends which intersections should give green
   priority.
4. The final signal plan is shown in a dashboard-style Streamlit interface.

This is not a full production traffic system. It is a proof-of-concept showing
how quantum optimization can support decision making in smart-city routing.

---

## Scenario Used

The demo network has four intersections:

| ID | Intersection | Signal state |
|---|---|---|
| 0 | City Hospital Junction | `0` = NS green, `1` = EW green |
| 1 | Market Square | `0` = NS green, `1` = EW green |
| 2 | Fire Station Road | `0` = NS green, `1` = EW green |
| 3 | School Crossing | `0` = NS green, `1` = EW green |

Emergency vehicle route:

```text
Fire Station Road -> City Hospital Junction
```

The emergency penalty encourages the optimizer to keep this route on
**north-south green**.

---

## Quantum Mapping

The traffic problem is mapped to an Ising model:

| Traffic concept | Quantum/Ising representation |
|---|---|
| Intersection | Qubit |
| NS green | Bit `0`, spin `+1`, Z eigenvalue `+1` |
| EW green | Bit `1`, spin `-1`, Z eigenvalue `-1` |
| Local traffic demand | Local field `h_i Z_i` |
| Road relationship | Coupling term `J_ij Z_i Z_j` |
| Emergency priority | Penalty term that rewards NS green on the route |

Hamiltonian:

```text
H = sum h_i Z_i + sum J_ij Z_i Z_j + emergency priority terms
```

The optimizer tries to minimize `H`. The minimum-energy bitstring is the
recommended signal plan.

---

## How VQE Is Used

1. `EfficientSU2` creates a parameterized quantum circuit.
2. `StatevectorEstimator` estimates the Hamiltonian energy for that circuit.
3. `COBYLA` changes the circuit parameters to reduce the energy.
4. After optimization, the most likely bitstring is selected as the VQE signal
   plan.
5. A classical brute-force solver checks all `2^4 = 16` signal plans to verify
   the result.

---

## Project Structure

| File | Purpose |
|---|---|
| `traffic_model.py` | Defines the city intersections, roads, traffic demand, and emergency route |
| `hamiltonian.py` | Converts the traffic model into a Qiskit `SparsePauliOp` Hamiltonian |
| `vqe_solver.py` | Runs VQE using `EfficientSU2`, `StatevectorEstimator`, and `COBYLA` |
| `classical_solver.py` | Checks all possible signal plans as a baseline |
| `main.py` | Runs the full application and creates the output plots |
| `streamlit_app.py` | Interactive UI for entering dummy constraints and running the optimizer |

---

## How To Run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

On Linux or macOS, activate the environment with:

```bash
source .venv/bin/activate
```

To run the interactive Streamlit UI:

```bash
streamlit run streamlit_app.py
```

The Streamlit app lets you choose:

- the zone type, such as Hospital Corridor, Market Zone, School Zone, or
  Residential Zone,
- north-south and east-west vehicle counts at each intersection,
- whether an emergency vehicle is active,
- which road should receive emergency priority,
- the number of VQE optimization iterations.

These inputs are converted into local traffic weights, road coupling weights,
and emergency penalty terms before VQE is executed.

---

## Outputs

The command-line program prints:

- the traffic scenario,
- the Hamiltonian terms,
- the VQE result,
- the classical verification result,
- the final recommended signal plan.

It also saves three images:

| Output file | Meaning |
|---|---|
| `convergence_plot.png` | Shows how VQE energy improves during optimization |
| `energy_landscape.png` | Shows all 16 possible signal-plan energies |
| `traffic_network.png` | Shows the recommended traffic-light plan on the road network |

The Streamlit UI shows:

- VQE signal plan,
- classically verified best plan,
- VQE confidence,
- energy gap,
- recommended traffic-light table,
- network graph,
- VQE convergence plot,
- energy landscape plot.

---

## How To Explain The Result

The final answer is a bitstring such as:

```text
0001
```

Read it from left to right as intersections `0, 1, 2, 3`.

For `0001`:

| Intersection | Signal |
|---|---|
| 0 City Hospital Junction | NS green |
| 1 Market Square | NS green |
| 2 Fire Station Road | NS green |
| 3 School Crossing | EW green |

This keeps the emergency route between Fire Station Road and City Hospital
Junction clear while still considering congestion across the connected roads.

---

## Why This Fits QCC

This project demonstrates three important ideas from Quantum Communication and
Cryptography / Quantum Computing coursework:

- representing a real decision problem using qubits,
- building an Ising Hamiltonian for optimization,
- using a hybrid quantum-classical algorithm, VQE, to search for the best
  solution.

The classical solver is included only for validation. In larger networks,
checking every traffic-light combination becomes expensive because the number
of possibilities grows as `2^n`.

---

## Requirements

- Python 3.9 or newer
- Qiskit 1.0 or newer
- NumPy
- SciPy
- Matplotlib
- NetworkX
- Streamlit
