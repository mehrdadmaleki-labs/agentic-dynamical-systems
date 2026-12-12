# V04 — Controlled Dynamical Systems

## Objective
V03 diagnosed instability. V04 changes the dynamics through feedback. We model a pendulum with a directly applied pivot torque, not a cart-pole. All commands intended for users run through Docker Compose.

## 1. Physical model
For mass m, length l, viscous damping b and torque τ, Newton's rotational law gives

$$ml^2\ddot\theta=-mgl\sin\theta-b\dot\theta+\tau.$$

Divide by inertia, assume g/l=1, set c=b/(ml²), u=τ/(ml²). Then

$$\ddot\theta=-\sin\theta-c\dot\theta+u.$$

The target is θ=π, ω=0. Define e=θ−π, ω=θ̇. Since sin(π+e)=−sin(e),

$$\dot e=\omega,\qquad\dot\omega=\sin e-c\omega+u.$$

Angles are unwrapped, and the target is one specific upright orientation.

## 2. Open and closed loops

```mermaid
flowchart LR
    R[Target upright] --> C[PD controller]
    C -->|Torque u| P[Nonlinear pendulum]
    P -->|State e, omega| C
    P --> O[Trajectory and plots]
```

Open-loop simulation applies u=0. Closed-loop feedback applies u=−kp e−kd ω. Proportional feedback counters displacement; derivative feedback adds damping.

## 3. Linearisation and stability
Taylor expansion sin(e)=e+O(e³) gives ż=Az+Bu, z=(e,ω), with

$$A=\begin{pmatrix}0&1\\1&-c\end{pmatrix},\quad B=\begin{pmatrix}0\\1\end{pmatrix}.$$

With K=(kp,kd), substitute u=−Kz to obtain

$$A_{cl}=A-BK=\begin{pmatrix}0&1\\1-k_p&-c-k_d\end{pmatrix}.$$

The determinant of λI−Acl is λ(λ+c+kd)+(kp−1). Both roots lie strictly in the left half-plane iff kp>1 and c+kd>0. To see why, for real roots their sum is negative and product positive; for complex conjugates their common real part is −(c+kd)/2. This is a local stability certificate for the smooth nonlinear unsaturated model.

Example c=.5, kp=3, kd=2: open-loop poles .780776 and −1.280776; closed-loop poles −1.25±.661438i.

## 4. Controllability and pole placement
The linear controllability matrix is

$$\mathcal C=[B,AB]=\begin{pmatrix}0&1\\1&-c\end{pmatrix}.$$

Its determinant is −1, so rank=2: the linearised system is controllable. For desired real negative poles p1,p2, expand (λ−p1)(λ−p2) and match coefficients:

$$k_p=1+p_1p_2,\qquad k_d=-(p_1+p_2)-c.$$

Example poles −1,−2 with c=.5 yield kp=3, kd=2.5. The code computes these gains and verifies the resulting eigenvalues.

## 5. Nonlinear energy argument
For unsaturated feedback define

$$V(e,\omega)=\tfrac12\omega^2+\tfrac12k_pe^2+\cos e-1.$$

Since 1−cos(e)≤e²/2, kp>1 implies V≥ω²/2+(kp−1)e²/2. Along trajectories,

$$\dot V=\omega(\sin e-(c+k_d)\omega-k_pe)+(k_pe-\sin e)\omega=-(c+k_d)\omega^2.$$

When c+kd>0, V is nonincreasing and its sublevel sets are compact. The only invariant trajectory in ω=0 has kp e=sin e, which for kp>1 implies e=0. LaSalle's invariance principle therefore gives global asymptotic stability in these unwrapped coordinates for the ideal unsaturated model. This does not imply global stability with bounded torque, sensor noise or sampled feedback.

## 6. Numerical integration
The implementation integrates the original nonlinear field using RK4, not the linear approximation. For F(z)=(ω,sin(e)−cω+u(z)), compute k1=F(z), k2=F(z+h k1/2), k3=F(z+h k2/2), k4=F(z+h k3), then z_next=z+h(k1+2k2+2k3+k4)/6. Feedback is recalculated at each stage, approximating continuous-time control. The optional torque limit clips u to [−limit,limit]. The reported eigenvalues describe the local unsaturated linearisation, even when a positive limit is supplied. Numerical trajectories are not formal certificates.

## 7. Files and execution flow
- control.py: state matrices, gain design, feedback, nonlinear RK4, energy.
- main.py: CLI, comparison, eigenvalues, controllability and plotting.
- tests/test_control.py: 13 unit tests.
- Dockerfile: shared non-root Python image with NumPy and Matplotlib.
- compose.yaml: separate simulation and test services.

```mermaid
sequenceDiagram
    participant H as Host terminal
    participant D as Docker Compose
    participant M as main.py in container
    participant C as control.py
    H->>D: docker compose run --rm simulation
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
docker compose build simulation
docker compose run --rm simulation
docker compose run --rm tests
open output/control_comparison.png
```

On Linux, use your image viewer instead of `open`. The UID/GID settings let the container write to the host-owned output directory.

Experiments (all Python execution occurs inside the container):

```bash
docker compose run --rm simulation python main.py --poles -1 -2 --output /output/poles.png
docker compose run --rm simulation python main.py --kp 0.5 --kd 2 --output /output/weak.png
docker compose run --rm simulation python main.py --limit 0.1 --output /output/saturated.png
```

The weak controller violates kp>1; the saturated controller has insufficient torque to initially oppose gravity at e=.2. Compare plots rather than assuming the linear poles predict large excursions.

## 9. Verified default result
Initial state (.2,0), dt=.01, 1000 steps, c=.5, kp=3, kd=2:
- Open-loop final error 2.84777279 rad.
- Closed-loop final error 0.00000116 rad.
- Peak sampled applied torque 0.60000000.
- Controllability rank 2.
- 13 unit tests passed in the available Python runtime. Docker was unavailable for execution verification.

## 10. Next step
V05 introduces state estimation because a real sensor may measure angle but not angular velocity. V04 assumes exact access to both state variables and does not implement AI or physical hardware control.

## V04.1 — Interactive control dashboard

From this directory, launch the browser UI with Docker only:

```bash
docker compose up --build dashboard
```

Open http://localhost:8080. Stop with Ctrl+C, then `docker compose down`.
The dashboard port is published on host loopback only. No API key, cloud service,
JavaScript package manager or host Python is required. The browser sends numeric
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

Try Stable PD, Weak PD, Limited torque and No control presets. Compare angle,
velocity, torque and phase portrait. The linearised eigenvalues describe local
stability, not guaranteed recovery under torque limits. The fixed integration
step is approximately 0.02 s, with continuous state feedback evaluated at each
RK4 stage. This is a local development server, not a production or safety-critical
controller. All simulation and testing execute inside Docker on the user's machine.

```bash
docker compose run --rm tests
```
