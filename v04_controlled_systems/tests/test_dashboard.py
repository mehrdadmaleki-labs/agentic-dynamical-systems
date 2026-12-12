import unittest
from dashboard import calculate

class DashboardTests(unittest.TestCase):
    def test_default(self):
        d=calculate({})
        self.assertLess(abs(d['controlled'][-1][0]), .001)
        self.assertGreater(abs(d['free'][-1][0]), 1)
        self.assertEqual(len(d['t']),len(d['torque']))
    def test_limit(self):
        self.assertLessEqual(calculate({'limit':.1})['peak'], .1)
    def test_invalid(self):
        for p in ({'kp':99},{'duration':0},{'c':float('nan')}, {'limit':True}):
            with self.assertRaises(ValueError): calculate(p)
    def test_free(self):
        d=calculate({'kp':0,'kd':0})
        self.assertEqual(d['controlled'],d['free'])
        self.assertEqual(d['stability'],'Unstable')
