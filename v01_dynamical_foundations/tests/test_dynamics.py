import math
import unittest
from dynamics import LinearSystem


class TestLinearSystem(unittest.TestCase):
    def test_initial_condition(self):
        self.assertEqual(LinearSystem(-0.5).evolve(20, 0), 20)

    def test_decay(self):
        self.assertAlmostEqual(LinearSystem(-0.5).evolve(20, 2), 20/math.e)

    def test_growth(self):
        self.assertAlmostEqual(LinearSystem(1).evolve(2, 1), 2*math.e)

    def test_constant(self):
        self.assertEqual(LinearSystem(0).evolve(7, 10), 7)

    def test_flow_property(self):
        s = LinearSystem(-0.5)
        self.assertAlmostEqual(s.evolve(s.evolve(20, 2), 3), s.evolve(20, 5))

    def test_trajectory(self):
        points = LinearSystem(-0.5).trajectory(20, 1, 5)
        self.assertEqual(len(points), 6)
        self.assertEqual(points[0], (0, 20))
        self.assertEqual(points[-1][0], 5)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            LinearSystem(float('nan'))
        with self.assertRaises(ValueError):
            LinearSystem(1).evolve(2, -1)
        with self.assertRaises(ValueError):
            LinearSystem(1).trajectory(2, 0, 3)


if __name__ == '__main__':
    unittest.main()
