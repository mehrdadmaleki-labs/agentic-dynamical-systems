# Agentic Dynamical Systems (ADS)

An incremental research and engineering project for agents that model, simulate, analyse, verify and eventually control dynamical systems.

## Versions

- V01: state, evolution, trajectories and exact solutions.
- V02: numerical integration (Euler and RK4).
- V03: equilibria and stability.
- V04: controlled systems and feedback.
- V05: state estimation.
- V06: system identification.
- V07: mathematical tool registry.
- V08: deterministic mathematical agent.
- V09: natural language modelling.
- V10: verification agent.
- V11: multi-agent orchestration.
- V12: real-time simulation.
- V13: autonomous control.
- V14: interactive dashboard.
- V15: optional physical sensor integration.

Only V01 is implemented. No external dependencies or paid APIs are required for V01. Python 3.10+ recommended.

```bash
cd v01_dynamical_foundations
python main.py
python -m unittest discover -s tests -v
```
