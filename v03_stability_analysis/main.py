import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from stability import analyse, pendulum, trajectory


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--damping', type=float, default=0.5)
    parser.add_argument('--output', type=Path, default=Path('/output/phase_portrait.png'))
    args = parser.parse_args()
    if not np.isfinite(args.damping) or args.damping < 0:
        parser.error('damping must be finite and nonnegative')
    field = lambda x: pendulum(x, args.damping)
    for p in ([0., 0.], [np.pi, 0.]):
        j, eig, label = analyse(field, p)
        print(f'Equilibrium {p}\nJacobian:\n{j}\nEigenvalues: {eig}\nClassification: {label}\n')
    fig, ax = plt.subplots(figsize=(10, 6), layout='constrained')
    theta = np.linspace(-4, 4, 35); omega = np.linspace(-3, 3, 30)
    X, Y = np.meshgrid(theta, omega)
    ax.streamplot(X, Y, Y, -np.sin(X)-args.damping*Y, density=1.1, color='0.7')
    for p in ([1.5, 0.], [-2., 1.], [3.05, 0.], [3.23, 0.], [0., 2.5]):
        tr = trajectory(field, p)
        ax.plot(tr[:,0], tr[:,1], label=f'Initial {p}')
        ax.scatter(*p, s=18)
    ax.scatter([0], [0], marker='o', color='black', label='Downward equilibrium')
    ax.scatter([-np.pi, np.pi], [0,0], marker='x', color='black', label='Upright equilibria')
    ax.set(xlim=(-4,4), ylim=(-3,3), xlabel='Angle θ (rad)', ylabel='Angular velocity ω', title=f'Pendulum phase portrait (damping={args.damping:g})')
    ax.legend(fontsize=8, loc='upper right')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=150)
    plt.close(fig)
    print(f'Saved {args.output}')

if __name__ == '__main__':
    main()
