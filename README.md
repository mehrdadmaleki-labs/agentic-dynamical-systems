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

V01, V02, V03 and V04 are implemented. V02 introduces Docker-first execution; V01 is retained as originally published. No external dependencies or paid APIs are required for V01. Python 3.10+ recommended.

```bash
cd v01_dynamical_foundations
python main.py
python -m unittest discover -s tests -v
```

## V02 — Docker execution

```bash
cd v02_numerical_integration
docker compose build simulation
docker compose run --rm simulation
docker compose run --rm tests
```

From V02 onward, Docker Compose is the intended execution interface.

## V03 — Stability analysis

```bash
cd v03_stability_analysis
mkdir -p output
export ADS_UID=$(id -u) ADS_GID=$(id -g)
docker compose build simulation
docker compose run --rm simulation
docker compose run --rm tests
```

The simulation analyses a damped pendulum and writes `output/phase_portrait.png`.

## V04 — Controlled dynamical systems

```bash
cd v04_controlled_systems
mkdir -p output
export ADS_UID=$(id -u) ADS_GID=$(id -g)
docker compose build simulation
docker compose run --rm simulation
docker compose run --rm tests
```

Compares uncontrolled and PD-controlled inverted pendulum trajectories, supports pole placement and optional torque saturation, and writes `output/control_comparison.png`.

## V04.1–V04.3 — Interactive dashboard

```bash
cd v04_controlled_systems
docker compose -f compose.yaml up -d --build dashboard
```

Open [http://127.0.0.1:8082](http://127.0.0.1:8082) for the interactive PD control laboratory. Configure the dashboard port mapping as `127.0.0.1:8082:8080` in `compose.yaml`. See the [V04 README](v04_controlled_systems/README.md) for mathematical details, experiments and troubleshooting.
