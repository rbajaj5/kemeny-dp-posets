import csv
from itertools import product
from math import exp
from pathlib import Path
from collections import Counter
import unittest

import numpy as np
from scipy.stats import laplace

from recovery import (fixture, components, projected, all_small, error_spectrum, cut_logp,
                      grid_logp, histogram_logp, success, gap_lower, budget_for)
from polynomial import volume_polynomial
from landmarks import separation, observed


class RecoveryTests(unittest.TestCase):
    def test_brute_support_and_landmarks(self):
        h,t,inv,g = fixture(3)
        a=.02
        p=laplace.sf(t-h,scale=1/a)
        target=components(g,h>=t)
        self.assertEqual(target,((3,),(4,)))
        all_ok=separate=0.
        for z in product([False,True], repeat=6):
            prob=np.prod(np.where(z,p,1-p))
            parts=components(g,z)
            all_ok+=prob*(parts==target)
            sep=z[3] and z[4] and all(3 not in c or 4 not in c for c in parts)
            self.assertEqual(sep,observed(g,z,3,4))
            separate+=prob*sep
        self.assertAlmostEqual(all_ok,exp(histogram_logp(h,t,a)))
        lo,hi=separation(h,t,inv,a)
        self.assertEqual(lo,hi)
        self.assertAlmostEqual(lo,separate)

    def test_projection_and_cover_order(self):
        for k in (3,4,5,6):
            h,t,inv,g=fixture(k)
            cuts=projected(inv)
            self.assertEqual(len(cuts),len(np.unique(cuts,axis=0)))
            self.assertTrue(cuts[:,0].all())
            self.assertFalse(cuts[:,-1].any())
            for i,nbr in enumerate(g):
                self.assertEqual(len(nbr),k-1)
                for j in nbr:
                    self.assertEqual(int(np.count_nonzero(inv[i]^inv[j])),1)
                    if inv[j].sum()>inv[i].sum():
                        self.assertFalse((cuts[:,j]&~cuts[:,i]).any())

    def test_s3_full(self):
        h,t,inv,g=fixture(3)
        x=all_small(inv,g)
        self.assertEqual({tuple(row) for row in x},{tuple(row) for row in projected(inv)})
        law=error_spectrum(h,x)
        self.assertEqual(law,Counter([0,40,160,200,400,560,640,760,800]))
        self.assertAlmostEqual(exp(cut_logp(law,.1)),.8805017009643442)
        self.assertAlmostEqual(exp(cut_logp(law,0)),1/9)

    def test_grid(self):
        h=[-1.,0.,.5,1.,2.,3.]
        eps=.3
        levels=[0,1,2]
        want=1.
        for x in h:
            a=max([l for l in levels if l<=x]+[-np.inf])
            b=min([l for l in levels if l>x]+[np.inf])
            want*=laplace.cdf((b-x)*eps)-laplace.cdf((a-x)*eps)
        self.assertAlmostEqual(exp(grid_logp(h,levels,eps)),want)
        self.assertAlmostEqual(histogram_logp(h,0,eps),grid_logp(h,[0],eps))
        self.assertEqual(exp(histogram_logp([4],4,42)),.5)

    def test_bound_and_oracle(self):
        h,t,inv,g=fixture(4)
        law=error_spectrum(h,all_small(inv,g))
        self.assertEqual(law[min(law)],7)
        for total in (.001,.1,.5,1,5,8):
            best=success(h,t,law,total,None)
            for frac in np.linspace(0.,1.,101):
                p=success(h,t,law,total,frac)
                self.assertLessEqual(p,best+1e-12)
                self.assertGreaterEqual(p+1e-12,gap_lower(h,t,law,total*frac,total*(1-frac)))
        for frac in (.5,None):
            tol=budget_for(h,t,law,fraction=frac)
            self.assertAlmostEqual(success(h,t,law,tol,frac),.95)
        # Uniform absolute margins and a single nonzero gap achieve equality.
        self.assertAlmostEqual(success([1,5],3,{0:2,2:4},1.),
                               gap_lower([1,5],3,{0:2,2:4},.5,.5))

    def test_integer_packing(self):
        for k in (3,4):
            h,_,inv,g=fixture(k)
            masks=all_small(inv,g)
            vol=np.bincount(masks@h,minlength=h.sum()+1)
            vol[0]=vol[-1]=1
            self.assertEqual(volume_polynomial(inv,h),vol.tolist())

    def test_s5_mixed(self):
        with (Path(__file__).resolve().parents[1]/'results/all_ideals_s5_mixed.csv').open() as f:
            v={int(r['volume']):int(r['multiplicity']) for r in csv.DictReader(f)}
        self.assertEqual(sum(v.values()),29_126_211_377)
        self.assertEqual(v[2608]+v[2609],86_985_337)
        self.assertEqual(v[0],1)
        self.assertEqual(v[5217],1)

    def test_independent_s5_transfer_coefficients(self):
        # Independent deletion recurrence, including the center coefficients.
        h,_,inv,_=fixture(5)
        r=inv.sum(1)
        for mode,w in [('uniform',np.ones_like(h)),
                       ('weighted',1+5*(np.minimum(r,10-r)<=2))]:
            path=Path(__file__).resolve().parents[1]/f'results/all_ideals_s5_{mode}.csv'
            with path.open() as f:
                poly=[int(row['multiplicity']) for row in csv.DictReader(f)]
            self.assertEqual(poly,volume_polynomial(inv,w))
