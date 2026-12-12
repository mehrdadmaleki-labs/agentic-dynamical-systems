import unittest
import numpy as np
from stability import jacobian, classify, analyse, pendulum, trajectory

class StabilityTests(unittest.TestCase):
    def test_linear_jacobian(self):
        a = np.array([[1.,2.],[3.,4.]])
        np.testing.assert_allclose(jacobian(lambda x:a@x,[2.,3.]),a,atol=1e-8)
    def test_stable(self):
        self.assertEqual(classify([[-1,0],[0,-2]])[1],'asymptotically stable')
    def test_unstable(self):
        self.assertEqual(classify([[1,0],[0,2]])[1],'unstable')
    def test_saddle(self):
        self.assertEqual(classify([[1,0],[0,-2]])[1],'unstable saddle-type')
    def test_center_inconclusive(self):
        self.assertIn('inconclusive',classify([[0,1],[-1,0]])[1])
    def test_positive_and_zero(self):
        self.assertEqual(classify([[1,0],[0,0]])[1],'unstable')
    def test_downward(self):
        j,e,label=analyse(pendulum,[0,0])
        np.testing.assert_allclose(j,[[0,1],[-1,-.5]],atol=1e-8)
        self.assertEqual(label,'asymptotically stable')
    def test_upright(self):
        self.assertEqual(analyse(pendulum,[np.pi,0])[2],'unstable saddle-type')
    def test_reject_non_equilibrium(self):
        with self.assertRaises(ValueError): analyse(pendulum,[1,0])
    def test_trajectory(self):
        tr=trajectory(lambda x:-x,[1.],dt=.1,steps=10)
        self.assertEqual(tr.shape,(11,1))
        np.testing.assert_allclose(tr[-1],[np.exp(-1)],atol=1e-6)
    def test_invalid_matrix(self):
        with self.assertRaises(ValueError): classify([[1,2]])

if __name__ == '__main__': unittest.main()
