# V02 — Numerical Integration (Docker-first)

## Why numerical integration?

V01 used an exact solution. For a general initial-value problem
`dx/dt = f(t,x), x(0)=x0`, an analytic solution may not exist in usable form.
We instead approximate the trajectory on a time grid `t_n = t_0 + n*h`.

## 1. Euler method

Integrating the differential equation over one step gives

$$x(t+h)=x(t)+\int_t^{t+h} f(s,x(s))\,ds.$$

Approximating the integrand by its value at the left endpoint yields

$$x_{n+1}=x_n+h f(t_n,x_n).$$

Taylor expansion shows the one-step truncation error is O(h²); under standard smoothness and Lipschitz conditions, the accumulated global error over a fixed interval is O(h).

## 2. Classical fourth-order Runge–Kutta (RK4)

Euler uses one slope. RK4 samples four slopes, including two estimated midpoint states:

$$\begin{aligned}k_1 &= f(t_n,x_n)\\ k_2 &= f(t_n+h/2,x_n+hk_1/2)\\ k_3 &= f(t_n+h/2,x_n+hk_2/2)\\ k_4 &= f(t_n+h,x_n+hk_3)\\ x_{n+1}&=x_n+\frac{h}{6}(k_1+2k_2+2k_3+k_4).\end{aligned}$$

The coefficients match the Taylor expansion of the exact trajectory through fourth order (not a derivation of the general order conditions). For the linear equation x'=ax, substitution gives the amplification factor

$$R(z)=1+z+z^2/2+z^3/6+z^4/24,\qquad z=ah.$$

This matches the first five terms of exp(z), so the local error is O(h⁵). For sufficiently smooth general problems RK4 has global order four. Halving h therefore reduces asymptotic global error by approximately 16, versus 2 for Euler, at the same final time. RK4 needs four right-hand-side evaluations per step, versus one for Euler. Neither method is unconditionally stable.

## 3. Cooling example

Newton cooling: T'=-0.5(T-20), T(0)=80. Separating variables gives T(t)=20+60 exp(-0.5t).
At h=0.5, Euler gives T1=80+0.5(-30)=65.
RK4 slopes are -30, -26.25, -26.71875, -23.3203125; the weighted update gives 66.728515625. Exact: 66.72804698.

At t=5, exact=24.925100, Euler=23.378811, RK4=24.925594.

## 4. Docker architecture

```mermaid
flowchart TD
  A[Host terminal] --> B[Docker Compose]
  B --> C[Docker image ads-v02:local]
  C --> D[Simulation container]
  C --> E[Test container]
  D --> F[main.py]
  F --> G[integrators.py: Euler and RK4]
  E --> H[unittest suite]
```

The Dockerfile builds on Python 3.12 slim, copies the source into /app and uses a non-root numeric user. No third-party dependencies, paid APIs, host Python installation or exposed ports are needed. Compose runs the simulation and tests as separate short-lived containers using the same image. The test service is opt-in. The first build requires Docker to obtain the base image unless cached locally.

## 5. Run everything using Docker

From this directory, with Docker Engine or Docker Desktop and Compose v2 running:

```bash
docker compose build simulation
docker compose run --rm simulation
docker compose run --rm tests
```

Custom integration step and number of steps (same final time, 5 units):

```bash
docker compose run --rm simulation python main.py --dt 0.1 --steps 50
```

The Python interpreter in this command runs **inside** the container. `--rm` removes each finished container, not the image. After editing code, rebuild with `docker compose build simulation` before running again. The simulation exits after printing its trajectory; there is no server to keep running yet.

Inspect the image and configuration:

```bash
docker image inspect ads-v02:local
docker compose config
```

## 6. Tests and limitations

Eight unit tests cover one-step values, constant and time-dependent derivatives, trajectory construction, convergence orders, invalid arguments and nonfinite states. This version supports scalar explicit ODEs only; vector states, stiffness, adaptive steps and agent orchestration are future work. The eight tests passed using the available local Python runtime during preparation; Docker was unavailable in that environment, so actual image build and container execution remain unverified.
