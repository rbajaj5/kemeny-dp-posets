"""Check the exact two-point privacy obstruction and small graph bounds."""
import math
import unittest
import numpy as np
from scipy.optimize import linprog
from recovery import fixture, all_small
from landmarks import separation, observed


class LimitTests(unittest.TestCase):
    def test_two_endpoints(self):
        h, _, inv, graph = fixture(3)
        m = all_small(inv, graph)
        found = []
        for i in range(41):
            x = h.copy()
            x[0] += i
            loss = abs(2*(m@x)-x.sum())
            winners = set(np.flatnonzero(loss == min(loss)))
            found.append(winners)
        self.assertEqual(len(found[0]),1)
        self.assertEqual(len(found[40]),1)
        self.assertFalse(found[0]&found[40])
        self.assertTrue(all(s == found[0] for s in found[:20]))
        self.assertTrue(all(s == found[40] for s in found[21:]))
        self.assertEqual(found[20],found[0]|found[40])

    def test_optimal_binary_dp_by_lp(self):
        for eps in (.1, .5):
            e = math.exp(eps)
            for r in list(range(1,10))+[39,40]:
                # Variables p_0,...,p_r (probability of right answer), worst error.
                v = np.eye(r+2)
                lhs = [v[0]-v[-1], -v[r]-v[-1]]
                rhs = [0.,-1.]
                for i in range(r):
                    for u,w in [(v[i],v[i+1]),(v[i+1],v[i])]:
                        lhs += [u-e*w,e*w-u]
                        rhs += [0,e-1]
                fit = linprog(v[-1], A_ub=lhs,b_ub=rhs,bounds=(0,1),method='highs')
                self.assertTrue(fit.success)
                want=math.exp(-eps*(r//2))/((1+e) if r%2 else 2)
                self.assertAlmostEqual(fit.fun,want,places=8)

    def test_path_bound(self):
        # Verify every assignment on the S4 gap, integrating out cap endpoints
        # and using the conservative upper event of crossing the gap alone.
        h,t,inv,g=fixture(4)
        r=inv.sum(1)
        gap=np.flatnonzero((r>1)&(r<5))
        for eps in (.05,.2):
            p=.5*np.exp(-eps*abs(h-t))
            lo,hi=separation(h,t,inv,eps,np.array(g))
            self.assertAlmostEqual(hi,(1-p[0])*(1-p[-1]))
            # Independent exact sum over gap configurations with every cap on.
            total=0.
            for mask in range(1<<len(gap)):
                active=np.ones(len(h),bool)
                active[gap]=np.bitwise_and(mask,1<<np.arange(len(gap)))!=0
                if observed(g,active,0,len(h)-1):
                    total+=np.prod(np.where(active[gap],p[gap],1-p[gap]))
            self.assertLessEqual(lo,hi*total+1e-11)
