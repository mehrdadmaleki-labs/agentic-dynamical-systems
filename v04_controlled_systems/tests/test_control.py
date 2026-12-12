import unittest
import numpy as np
from control import matrices, gains_for_poles, torque, field, simulate, energy

class ControlTests(unittest.TestCase):
    def test_open_loop_unstable(self):
        A,_=matrices(.5); self.assertGreater(max(np.linalg.eigvals(A).real),0)
    def test_closed_loop_stable(self):
        A,B=matrices(.5); self.assertLess(max(np.linalg.eigvals(A-B@np.array([[3,2]])).real),0)
    def test_controllable(self):
        A,B=matrices(.5); self.assertEqual(np.linalg.matrix_rank(np.column_stack([B,A@B])),2)
    def test_pole_placement(self):
        A,B=matrices(.5); k=gains_for_poles(-1,-2,.5)
        np.testing.assert_allclose(np.sort(np.linalg.eigvals(A-B@np.array([k]))),[-2,-1])
    def test_invalid_poles(self):
        with self.assertRaises(ValueError): gains_for_poles(1,-2,.5)
    def test_equilibrium(self):
        np.testing.assert_array_equal(field([0,0],.5,3,2),[0,0])
    def test_torque_sign(self): self.assertAlmostEqual(torque([.2,.1],3,2),-.8)
    def test_saturation(self): self.assertEqual(torque([1,1],3,2,.4),-.4)
    def test_nonlinear_convergence(self):
        _,x,_=simulate([.2,0],kp=3,kd=2); self.assertLess(np.linalg.norm(x[-1]),1e-5)
    def test_uncontrolled_departure(self):
        _,x,_=simulate([.2,0]); self.assertGreater(abs(x[-1,0]),1)
    def test_energy_decay(self):
        _,x,_=simulate([.8,.1],kp=3,kd=2); E=np.array([energy(q,3) for q in x]); self.assertTrue(np.all(np.diff(E)<1e-10))
    def test_invalid_parameters(self):
        with self.assertRaises(ValueError): simulate([0,0],dt=0)
        with self.assertRaises(ValueError): simulate([0,0],limit=-1)
    def test_saturated_trajectory(self):
        _,_,u=simulate([.2,0],kp=3,kd=2,limit=.1); self.assertLessEqual(max(abs(u)),.1)
