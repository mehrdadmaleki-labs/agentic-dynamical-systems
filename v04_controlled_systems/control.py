"""Continuous feedback for a directly actuated inverted pendulum."""
import numpy as np


def matrices(c):
    return np.array([[0., 1.], [1., -c]]), np.array([[0.], [1.]])


def gains_for_poles(p1, p2, c):
    if not all(np.isfinite([p1, p2, c])) or p1 >= 0 or p2 >= 0:
        raise ValueError('Specify two finite, negative real poles')
    return 1 + p1*p2, -(p1+p2)-c


def torque(z, kp, kd, limit=None):
    u = -kp*z[0] - kd*z[1]
    return float(u if limit is None else np.clip(u, -limit, limit))


def field(z, c, kp=0., kd=0., limit=None):
    e, w = z
    return np.array([w, np.sin(e)-c*w+torque(z,kp,kd,limit)])


def simulate(initial, c=.5, kp=0., kd=0., dt=.01, steps=1000, limit=None):
    z = np.asarray(initial, dtype=float)
    if z.shape != (2,) or not np.isfinite(z).all():
        raise ValueError('Expected two finite state components')
    if not np.isfinite([c,kp,kd,dt]).all() or c < 0 or dt <= 0 or not isinstance(steps,int) or steps < 1:
        raise ValueError('Invalid simulation parameters')
    if limit is not None and (not np.isfinite(limit) or limit <= 0):
        raise ValueError('Torque limit must be positive and finite')
    states = np.empty((steps+1,2)); states[0] = z
    f = lambda q: field(q,c,kp,kd,limit)
    for i in range(steps):
        k1=f(z); k2=f(z+dt*k1/2); k3=f(z+dt*k2/2); k4=f(z+dt*k3)
        z=z+dt*(k1+2*k2+2*k3+k4)/6
        if not np.isfinite(z).all(): raise FloatingPointError('Non-finite trajectory')
        states[i+1]=z
    return np.arange(steps+1)*dt, states, np.array([torque(q,kp,kd,limit) for q in states])


def energy(z,kp):
    e,w=z
    return .5*w*w+.5*kp*e*e+np.cos(e)-1
