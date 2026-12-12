"""Local stability of autonomous continuous-time systems."""
import numpy as np


def jacobian(field, point, h=1e-5):
    x = np.asarray(point, dtype=float)
    if x.ndim != 1 or not np.all(np.isfinite(x)) or not np.isfinite(h) or h <= 0:
        raise ValueError('Expected finite vector and positive finite step')
    columns = []
    for i in range(len(x)):
        d = np.zeros_like(x)
        d[i] = h * max(1., abs(x[i]))
        columns.append((np.asarray(field(x+d))-np.asarray(field(x-d)))/(2*d[i]))
    j = np.column_stack(columns)
    if j.shape != (len(x), len(x)) or not np.all(np.isfinite(j)):
        raise ValueError('Invalid Jacobian')
    return j


def classify(matrix, tol=1e-8):
    a = np.asarray(matrix, dtype=float)
    if a.ndim != 2 or a.shape[0] != a.shape[1] or not a.size or not np.all(np.isfinite(a)) or not np.isfinite(tol) or tol <= 0:
        raise ValueError('Expected finite square matrix and positive tolerance')
    eig = np.linalg.eigvals(a)
    real = eig.real
    if np.all(real < -tol):
        label = 'asymptotically stable'
    elif np.any(real > tol) and np.any(real < -tol):
        label = 'unstable saddle-type'
    elif np.any(real > tol):
        label = 'unstable'
    else:
        label = 'inconclusive (non-hyperbolic or near boundary)'
    return eig, label


def analyse(field, point, residual_tol=1e-8):
    x = np.asarray(point, dtype=float)
    residual = np.asarray(field(x), dtype=float)
    if residual.shape != x.shape or not np.all(np.isfinite(residual)) or np.linalg.norm(residual, ord=np.inf) > residual_tol:
        raise ValueError('Candidate is not an equilibrium within tolerance')
    j = jacobian(field, x)
    eig, label = classify(j)
    return j, eig, label


def pendulum(state, damping=0.5):
    theta, omega = state
    return np.array([omega, -np.sin(theta)-damping*omega])


def trajectory(field, initial, dt=0.02, steps=500):
    x = np.asarray(initial, dtype=float)
    if not np.isfinite(dt) or dt <= 0 or steps < 0:
        raise ValueError('Invalid integration settings')
    result = [x.copy()]
    for _ in range(steps):
        k1 = field(x); k2 = field(x+dt*k1/2)
        k3 = field(x+dt*k2/2); k4 = field(x+dt*k3)
        x = x+dt*(k1+2*k2+2*k3+k4)/6
        if not np.all(np.isfinite(x)):
            raise ValueError('Non-finite trajectory')
        result.append(x.copy())
    return np.array(result)
