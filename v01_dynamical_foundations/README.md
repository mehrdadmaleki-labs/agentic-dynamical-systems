# V01 — Dynamical foundations

## 1. State and evolution

A state describes the information needed to evolve a model. A scalar autonomous continuous-time system has the form

$$\dot{x}(t)=f(x(t)),\qquad x(0)=x_0.$$

The derivative is the instantaneous rate of change, not the next state. A trajectory is the function mapping time to state. Here we restrict attention to the linear case $f(x)=ax$.

## 2. Deriving the exact solution

Multiply the differential equation by the integrating factor $e^{-at}$:

$$\frac{d}{dt}(e^{-at}x(t))=e^{-at}(\dot{x}-ax)=0.$$

Therefore $e^{-at}x(t)=x_0$, and

$$x(t)=e^{at}x_0.$$

This also covers the equilibrium $x_0=0$ without division by zero.

- $a<0$: exponential decay towards zero.
- $a=0$: constant state.
- $a>0$: nonzero states grow in magnitude.

## 3. A tangible example: cooling

Let $T$ denote temperature in degrees Celsius and the room temperature be 20. Newton's cooling model is $\dot T=-0.5(T-20)$, with time in minutes. Define $x=T-20$. Then $\dot x=-0.5x$. If the initial temperature is 40, the initial state is 20 and

$$T(t)=20+20e^{-0.5t}.$$

At two minutes, the excess temperature is $20/e\approx7.3576$, so the temperature is approximately 27.36 degrees. The coefficient is illustrative, not calibrated against real measurements.

## 4. Flow property

Define $\Phi_t(x)=e^{at}x$. Then

$$\Phi_s(\Phi_t(x))=e^{as}e^{at}x=\Phi_{s+t}(x).$$

Evolving for two minutes and then three minutes is equivalent to evolving for five minutes. This property motivates a reusable evolution interface.

```mermaid
flowchart LR
    A[Initial state] --> B[Mathematical model]
    B --> C[Exact evolution]
    C --> D[Sampled trajectory]
```

## 5. Implementation

`LinearSystem.derivative(x)` evaluates the vector field; `evolve(x0,t)` returns the exact state at a requested time; `trajectory(x0,dt,steps)` samples the exact solution on a uniform grid including the initial point. Sampling is not numerical integration: `dt` controls observation spacing, not discretization error in the mathematical solution. Floating-point rounding still applies.

```bash
python main.py
python -m unittest discover -s tests -v
```

The tests check the initial condition, growth, decay, constant states, the flow property, sampling and invalid inputs. Extreme values may overflow floating-point arithmetic; this first version does not attempt arbitrary precision.

## 6. Why this matters for agents

A future agent must distinguish instantaneous rate, state and trajectory, and should call a computational tool rather than invent a prediction. This version establishes the mathematical tool; it does not yet contain an AI agent. V02 will replace dependence on a closed-form solution with numerical integration for more general vector fields.
