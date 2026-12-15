# V04 — Controlled Dynamical Systems

## Objective
V03 diagnosed instability. V04 changes the dynamics through feedback. We model a pendulum with a directly applied pivot torque, not a cart-pole. All commands intended for users run through Docker Compose.

## 1. Physical model
For mass m, length l, viscous damping b and torque τ, Newton's rotational law gives

$$
ml^2\ddot\theta=-mgl\sin\theta-b\dot\theta+\tau.
$$

Divide by inertia, assume g/l=1, set c=b/(ml²), u=τ/(ml²). Then

$$
\ddot\theta=-\sin\theta-c\dot\theta+u.
$$

The target is θ=π, ω=0. Define e=θ−π, ω=θ̇. Since sin(π+e)=−sin(e),

$$
\dot e=\omega,\qquad\dot\omega=\sin(e)-c\omega+u.
$$

Angles are unwrapped, and the target is one specific upright orientation.

## 2. Open and closed loops

```mermaid
flowchart LR
    R[Target upright] --> C[PD controller]
    C -->|Torque u| P[Nonlinear pendulum]
    P -->|State e, omega| C
    P --> O[Trajectory and plots]
```

Open-loop simulation applies $u=0$. Closed-loop feedback applies $u=-k_p e-k_d\omega$. Proportional feedback counters displacement; derivative feedback adds damping.

## 3. Linearisation and stability
The Taylor expansion $\sin(e)=e+O(e^3)$ gives $\dot{z}=Az+Bu$, where $z=(e,\omega)^T$, with

```math
A=\begin{pmatrix}0&1\\1&-c\end{pmatrix},\quad B=\begin{pmatrix}0\\1\end{pmatrix}.
```

With $K=(k_p,k_d)$ and $u=-Kz$, we obtain

```math
A_{cl}=A-BK=\begin{pmatrix}0&1\\1-k_p&-c-k_d\end{pmatrix}.
```

The characteristic polynomial is

$$
\det(\lambda I-A_{cl})=\lambda^2+(c+k_d)\lambda+(k_p-1).
$$

Both roots lie strictly in the left half-plane if and only if $k_p>1$ and $c+k_d>0$. To see why, for real roots their sum is negative and product positive; for complex conjugates their common real part is −(c+kd)/2. These conditions establish local asymptotic stability for the smooth nonlinear unsaturated model; failure of the strict conditions does not by itself establish instability in marginal cases.

Example c=.5, kp=3, kd=2: open-loop poles .780776 and −1.280776; closed-loop poles −1.25±.661438i.

## 4. Controllability and pole placement
The linear controllability matrix is

```math
\mathcal C=[B,AB]=\begin{pmatrix}0&1\\1&-c\end{pmatrix}.
```

Its determinant is −1, so rank=2: the linearised system is controllable. For desired real negative poles p1,p2, expand (λ−p1)(λ−p2) and match coefficients:

$$
k_p=1+p_1p_2,\qquad k_d=-(p_1+p_2)-c.
$$

Example poles −1,−2 with c=.5 yield kp=3, kd=2.5. The code computes these gains and verifies the resulting eigenvalues.

## 5. Nonlinear energy argument
For unsaturated feedback define

$$
V(e,\omega)=\frac{1}{2}\omega^2+\frac{1}{2}k_p e^2+\cos(e)-1.
$$

Since $1-\cos(e)\leq e^2/2$, for $k_p>1$ we have

$$
V(e,\omega)\geq \frac{1}{2}\omega^2+\frac{1}{2}(k_p-1)e^2.
$$

Along trajectories,

$$
\dot V=\omega(\sin(e)-(c+k_d)\omega-k_p e)+(k_p e-\sin(e))\omega=-(c+k_d)\omega^2.
$$

When c+kd>0, V is nonincreasing and its sublevel sets are compact. The only invariant trajectory in ω=0 has kp e=sin e, which for kp>1 implies e=0. LaSalle's invariance principle therefore gives global asymptotic stability in these unwrapped coordinates for the ideal unsaturated model. This does not imply global stability with bounded torque, sensor noise or sampled feedback.

## 6. Numerical integration
The implementation integrates the original nonlinear field using RK4, not the linear approximation. For F(z)=(ω,sin(e)−cω+u(z)), compute k1=F(z), k2=F(z+h k1/2), k3=F(z+h k2/2), k4=F(z+h k3), then z_next=z+h(k1+2k2+2k3+k4)/6. Feedback is recalculated at each stage, approximating continuous-time control. The optional torque limit clips u to [−limit,limit]. The reported eigenvalues describe the local unsaturated linearisation, even when a positive limit is supplied. Numerical trajectories are not formal certificates.

## 7. Files and execution flow
- control.py: state matrices, gain design, feedback, nonlinear RK4, energy.
- main.py: CLI, comparison, eigenvalues, controllability and plotting.
- tests/test_control.py: 13 unit tests.
- Dockerfile: shared non-root Python image with NumPy and Matplotlib.
- compose.yaml: separate simulation, test and dashboard services.
- dashboard.py: HTTP API for simulation and analysis.
- dashboard.html: interactive engineering interface (V04.3).
- tests/test_dashboard.py: 4 additional backend tests.

```mermaid
sequenceDiagram
    participant H as Host terminal
    participant D as Docker Compose
    participant M as main.py in container
    participant C as control.py
    H->>D: docker compose -f compose.yaml run --rm simulation
    D->>M: Start container
    M->>C: Build matrices and choose gains
    M->>C: Simulate uncontrolled and controlled states
    loop Every RK4 step
        C->>C: Evaluate feedback and nonlinear derivatives
    end
    C-->>M: Trajectories and torque
    M-->>H: Print diagnostics and save plot via bind mount
```

## 8. Docker commands
From the repository root:

```bash
cd v04_controlled_systems
mkdir -p output
export ADS_UID=$(id -u) ADS_GID=$(id -g)
docker compose -f compose.yaml build simulation
docker compose -f compose.yaml run --rm simulation
docker compose -f compose.yaml run --rm tests
open output/control_comparison.png
```

On Linux, use your image viewer instead of `open`. The UID/GID settings let the container write to the host-owned output directory.

Experiments (all Python execution occurs inside the container):

```bash
docker compose -f compose.yaml run --rm simulation python main.py --poles -1 -2 --output /output/poles.png
docker compose -f compose.yaml run --rm simulation python main.py --kp 0.5 --kd 2 --output /output/weak.png
docker compose -f compose.yaml run --rm simulation python main.py --limit 0.1 --output /output/saturated.png
```

The weak controller violates kp>1; the saturated controller has insufficient torque to initially oppose gravity at e=.2. Compare plots rather than assuming the linear poles predict large excursions.

## 9. Verified default result
Initial state (.2,0), dt=.01, 1000 steps, c=.5, kp=3, kd=2:
- Open-loop final error 2.84777279 rad.
- Closed-loop final error 0.00000116 rad.
- Peak sampled applied torque 0.60000000.
- Controllability rank 2.
- The original 13 control tests and 4 dashboard backend tests passed during development in the available Python runtime. Run the Docker test command above to verify your current checkout.

## 10. Next step
V05 introduces state estimation because a real sensor may measure angle but not angular velocity. V04 assumes exact access to both state variables and does not implement AI or physical hardware control.

## 11. V04.1–V04.3 — Interactive control dashboard

V04.3 retains the charcoal engineering shell, light plotting surfaces and aligned sliders with numerical inputs. No API key, cloud service, JavaScript package manager or host Python is required.

### Start the dashboard

In `compose.yaml`, ensure the dashboard service publishes host port **8082** (container port 8080):

```yaml
  dashboard:
    build: .
    image: ads-v04:local
    command: ["python", "-u", "dashboard.py"]
    ports:
      - "127.0.0.1:8082:8080"
    profiles: [dashboard]
```

This avoids a conflict with Deepaxis Dynamics on host port 8080. From this directory:

```bash
docker compose -f compose.yaml up -d --build dashboard
open http://127.0.0.1:8082
```

The dashboard is available at [http://127.0.0.1:8082](http://127.0.0.1:8082). Stop it with `docker compose -f compose.yaml stop dashboard`.

The browser sends numeric
parameters as JSON to `POST /api/simulate`. The Python HTTP service validates them,
then calls the existing `control.simulate` function twice (controlled and free).
The browser plots the returned trajectories and animates the two pendulums.
Parameter changes automatically trigger a new simulation. Play/Pause and the time
slider display samples of the computed trajectory, not real-time physical control.

```mermaid
sequenceDiagram
    participant B as Browser
    participant H as Docker HTTP service
    participant C as control.py
    B->>H: POST /api/simulate (gains, damping, initial state, limit)
    H->>C: RK4 controlled and uncontrolled simulations
    C-->>H: trajectories and applied torque
    H-->>B: JSON trajectories and closed-loop eigenvalues
    B->>B: Draw charts and animate pendulums
```

### Experiments

Adjust the numerical inputs or sliders directly. With physical damping $c=0.5$, initial angle error $0.2$ rad and zero initial angular velocity, try:

| Experiment | Proportional gain | Derivative gain | Torque limit |
| --- | ---: | ---: | --- |
| No control | 0 | 0 | Disabled |
| Weak control | 0.5 | 2 | Disabled |
| Stable PD | 3 | 2 | Disabled |
| High damping | 3 | 6 | Disabled |
| Limited torque | 3 | 2 | 0.1 |

Compare angle, velocity, torque and phase portrait. The linearised eigenvalues describe local
stability, not guaranteed recovery under torque limits. The fixed integration
step is approximately 0.02 s, with continuous state feedback evaluated at each
RK4 stage. This is a local development server, not a production or safety-critical
controller. All simulation and testing execute inside Docker on the user's machine.

```bash
docker compose -f compose.yaml run --rm tests
```

### Troubleshooting Docker networking

If the browser refuses the connection, verify the resolved configuration and actual published port:

```bash
docker compose -f compose.yaml --profile dashboard config
docker compose -f compose.yaml ps dashboard
docker port v04_controlled_systems-dashboard-1
curl -v http://127.0.0.1:8082/
```

The expected port mapping is `8080/tcp -> 127.0.0.1:8082`. If the mapping is wrong, save the Compose file and recreate the dashboard:

```bash
docker compose -f compose.yaml up -d --force-recreate dashboard
```

If Compose still fails, stop its dashboard and isolate the problem using the same image directly:

```bash
docker compose -f compose.yaml stop dashboard
docker run --rm --name ads-dashboard-debug -p 127.0.0.1:8082:8080 ads-v04:local python -u dashboard.py
```

Open the same URL. Stop the debug container before restarting Compose. The direct Docker run and subsequent Compose launch were confirmed working on the development Mac. The dashboard server must listen on `0.0.0.0:8080` inside the container.
