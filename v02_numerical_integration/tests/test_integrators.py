import unittest
from math import exp
from integrators import euler, rk4, integrate


class TestIntegrators(unittest.TestCase):
    def test_euler_one_step(self):
        self.assertAlmostEqual(euler(lambda t,x: -0.5*x, 0, 20, 0.5), 15)

    def test_rk4_one_step(self):
        self.assertAlmostEqual(rk4(lambda t,x: -0.5*x, 0, 20, 0.5), 15.576171875)

    def test_time_dependent_rhs(self):
        self.assertAlmostEqual(integrate(lambda t,x: t, 0, 0.1, 10, rk4)[-1][1], 0.5)

    def test_constant_rhs(self):
        for method in (euler, rk4):
            self.assertAlmostEqual(integrate(lambda t,x: 2, 1, 0.1, 10, method)[-1][1], 3)

    def test_trajectory(self):
        self.assertEqual(integrate(lambda t,x: 0, 3, 0.5, 2, euler, t0=1), [(1,3),(1.5,3),(2,3)])

    def test_convergence(self):
        for method, low, high in ((euler, 1.8, 2.2), (rk4, 14, 18)):
            errors = [abs(integrate(lambda t,x: -x, 1, h, n, method)[-1][1]-exp(-1)) for h,n in ((0.1,10),(0.05,20))]
            self.assertTrue(low < errors[0]/errors[1] < high)

    def test_invalid_inputs(self):
        for h, n in ((0,1),(-1,1),(float('nan'),1),(1,-1),(1,1.5)):
            with self.assertRaises(ValueError):
                integrate(lambda t,x: x, 1, h, n, euler)

    def test_nonfinite_state(self):
        with self.assertRaises(ArithmeticError):
            integrate(lambda t,x: float('inf'), 1, 1, 1, euler)
