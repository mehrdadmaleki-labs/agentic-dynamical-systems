# V03 — Stability analysis

## Motivation
V02 predicts trajectories with numerical integration. V03 asks whether small perturbations grow or decay, without requiring long simulations. It provides a future agent with a deterministic local stability tool, not a global proof or an AI model.

## 1. From scalar to vector state
For an autonomous system $\dot{x}=f(x)$ with $x\in\mathbb R^n$, a state is a vector. An equilibrium $x^*$ satisfies $f(x^*)=0$. Stability means sufficiently small initial disturbances stay small; asymptotic stability additionally means they tend to zero. An equilibrium can be unstable even if a trajectory starting exactly there never moves.

## 2. Linearisation from first principles
Write $x=x^*+\delta$. Since $x^*$ is constant, $\dot{x}=\dot{\delta}$. Taylor's theorem for a sufficiently smooth field gives

$$f(x^*+\delta)=f(x^*)+J(x^*)\delta+O(\|\delta\|^2).$$

The first term vanishes by the equilibrium condition. Dropping quadratic and higher terms yields $\dot{\delta}=J\delta$, where $J_{ij}=\partial f_i/\partial x_j$. Each column measures the response of the entire derivative vector to a perturbation of one coordinate.

The code estimates column $j$ by central differences:

$$J_{:j}\approx\frac{f(x+h_j e_j)-f(x-h_j e_j)}{2h_j},\qquad h_j=10^{-5}\max(1,|x_j|).$$

Taylor expanding both evaluations cancels even-order terms, giving second-order truncation error for sufficiently smooth functions. Very small steps can amplify floating-point cancellation; this is an approximation, not interval-certified differentiation.

## 3. Eigenvalues
The linearised solution is $\delta(t)=e^{tJ}\delta(0)$. For an eigenvector $v$, the power series for the exponential implies $e^{tJ}v=e^{t\lambda}v$. If $\lambda=\alpha+i\beta$, the factor $e^{\alpha t}$ controls growth/decay, and $\beta$ controls oscillation. Generalised eigenvectors may also introduce polynomial factors, but strictly negative real parts still imply decay.

For a continuously differentiable nonlinear field:
- All eigenvalues strictly in the left half-plane imply local asymptotic stability.
- Any eigenvalue strictly in the right half-plane implies instability.
- Mixed positive and negative real parts are saddle-type instability.
- If no positive real parts exist and some are zero, linearisation alone is inconclusive. For example, $\dot{x}=-x^3$ is asymptotically stable, whereas $\dot{x}=x^3$ is unstable, despite both having zero Jacobian at zero.

The implementation uses a numerical tolerance of 1e-8 on real parts and a candidate equilibrium residual tolerance of 1e-8. These are heuristic numerical thresholds, not formal certificates.

## 4. Worked example: damped pendulum
A pendulum with inertia $ml^2$ and viscous damping torque $-b\dot\theta$ obeys

$$ml^2\ddot\theta=-mgl\sin\theta-b\dot\theta.$$

Divide by $ml^2$ and choose normalised units with $g/l=1$, and $c=b/(ml^2)$:

$$\ddot\theta+c\dot\theta+\sin\theta=0.$$

Set $x_1=\theta$ and $x_2=\omega=\dot\theta$. Then

$$\dot\theta=\omega,\qquad \dot\omega=-\sin\theta-c\omega.$$

Equilibrium requires $\omega=0$ and $\sin\theta=0$, so $\theta=k\pi$ for integer $k$. The Jacobian is

$$J(\theta,\omega)=\begin{pmatrix}0&1\\-\cos\theta&-c\end{pmatrix}.$$

The characteristic equation is obtained from $\det(\lambda I-J)=0$:

$$\lambda^2+c\lambda+\cos\theta=0.$$

For $c=0.5$:

| State | Characteristic equation | Eigenvalues | Conclusion |
|---|---|---|---|
| $(0,0)$ | $\lambda^2+0.5\lambda+1=0$ | $-0.25\pm0.968246i$ | Locally asymptotically stable spiral |
| $(\pi,0)$ | $\lambda^2+0.5\lambda-1=0$ | $0.780776,-1.280776$ | Unstable saddle |

An independent energy argument: $E=\omega^2/2+1-\cos\theta$ has derivative $\dot E=\omega\dot\omega+\sin\theta\dot\theta=-c\omega^2$. Damping removes energy. When $c=0$, energy is conserved, and the downward equilibrium is stable but not asymptotically stable; the eigenvalue-only tool correctly reports inconclusive in this case.

## 5. Phase portrait
The horizontal coordinate is angle; the vertical coordinate is angular velocity. Each arrow follows the vector field $(\omega,-\sin\theta-c\omega)$. A point traces a trajectory through state space using vector RK4 (the extension of V02's scalar method). The plot shows selected initial conditions, not every possible trajectory. Angle is unwrapped and the plotted range is limited; equilibria repeat every $2\pi$.

## 6. Architecture
```mermaid
flowchart TD
  A[Docker Compose] --> B[Simulation container]
  A --> C[Test container]
  B --> D[Pendulum vector field]
  D --> E[Equilibrium residual check]
  E --> F[Finite difference Jacobian]
  F --> G[Eigenvalues and classification]
  D --> H[Vector RK4 trajectories]
  H --> I[Matplotlib phase portrait]
  I --> J[Host output directory]
  C --> K[Unit tests of mathematical engine]
```

`stability.py` contains pure numerical operations; `main.py` orchestrates analysis and plots; `tests/` checks correctness. NumPy handles eigenvalue computation; Matplotlib uses its headless Agg backend. No network service or paid API is needed at runtime.

## 7. Run with Docker only
From this directory, with Docker Desktop running:

```bash
mkdir -p output
export ADS_UID=$(id -u) ADS_GID=$(id -g)
docker compose build simulation
docker compose run --rm simulation
docker compose run --rm tests
open output/phase_portrait.png  # macOS
```

The UID/GID override lets the non-root simulation process write to the host-owned bind mount. The image default is UID 10001. The image build downloads Python dependencies; subsequent execution needs no internet. Test service uses the same image. To experiment:

```bash
docker compose run --rm simulation python main.py --damping 0 --output /output/undamped.png
docker compose run --rm simulation python main.py --damping 3 --output /output/overdamped.png
```

For zero damping the downward equilibrium is inconclusive by linearisation; for damping 3 its two eigenvalues are negative and real. The upright equilibrium remains unstable in both cases. The CLI rejects negative damping for this demo; the mathematical classification function itself accepts general square Jacobians.

## 8. Verification and limitations
11 unit tests cover analytical Jacobians, stable/unstable/saddle/inconclusive classifications, a positive eigenvalue combined with zero, equilibrium rejection, RK4 accuracy and invalid matrix shape. Tests and plot generation were executed with the available Python runtime; Docker was unavailable in the authoring environment and the image build/container run remain unverified there. The engine analyses supplied equilibrium candidates; it does not yet discover all roots or certify global stability. Fixed-step RK4 is for demonstration, not a stiff-system solver.

## 9. Next step
V04 introduces control inputs $u$, controlled systems $\dot x=f(x,u)$, and feedback. The stability engine will help evaluate whether a controller stabilises a previously unstable equilibrium.
