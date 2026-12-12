import argparse
from math import exp
from integrators import euler, rk4, integrate


def main():
    parser = argparse.ArgumentParser(description='Compare Euler and RK4 on Newton cooling')
    parser.add_argument('--dt', type=float, default=0.5)
    parser.add_argument('--steps', type=int, default=10)
    args = parser.parse_args()
    ambient, initial, rate = 20.0, 80.0, 0.5
    def f(t, x):
        return -rate * (x - ambient)
    eu = integrate(f, initial, args.dt, args.steps, euler)
    rk = integrate(f, initial, args.dt, args.steps, rk4)
    print('Newton cooling: T\' = -0.5(T - 20), T(0) = 80')
    print(f'{"Time":>7} {"Exact":>12} {"Euler":>12} {"RK4":>12} {"Euler error":>13} {"RK4 error":>13}')
    for (t, a), (_, b) in zip(eu, rk):
        exact = ambient + (initial-ambient)*exp(-rate*t)
        print(f'{t:7.2f} {exact:12.6f} {a:12.6f} {b:12.6f} {abs(a-exact):13.6g} {abs(b-exact):13.6g}')


if __name__ == '__main__':
    main()
