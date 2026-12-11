from dynamics import LinearSystem


def main():
    system = LinearSystem(a=-0.5)
    print("Cooling model: dx/dt = -0.5x; x(0) = 20")
    print(f"{'Time':>6} {'State':>12} {'Temperature':>14}")
    for t, x in system.trajectory(x0=20, dt=1, steps=5):
        print(f"{t:6.1f} {x:12.4f} {20+x:14.4f}")


if __name__ == "__main__":
    main()
