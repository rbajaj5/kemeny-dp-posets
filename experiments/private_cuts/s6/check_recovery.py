"""Small exact oracles for sampling targets, cumulative counts and root inversion."""
import csv
from pathlib import Path
import subprocess
import tempfile
import unittest

import numpy as np

from compare import (ROOT, chain_check, exact_sign, growth, moments, root_bracket,
                     volumes, window_spectrum, extended_spectrum)
from fractions import Fraction as F
from graph import rows
from recovery import (all_small, budget_for, error_spectrum, fixture, from_volumes,
                      projected, success)


def masks(k):
    h,_,inv,g=fixture(k)
    z=np.zeros(len(h),bool)
    return np.vstack([z,all_small(inv,g),~z])


class CountingTests(unittest.TestCase):
    def test_full_tails(self):
        with tempfile.TemporaryDirectory() as d:
            exe=Path(d)/'tails'
            subprocess.run(['g++','-std=c++17','-O3',str(ROOT/'tails.cpp'),'-o',str(exe)],check=True)
            for k in (3,4,5):
                h,_,_,_=fixture(k)
                data=''.join(' '.join(map(str,row))+'\n' for row in rows(k))
                if k<5:
                    truth=np.bincount(masks(k)@h)
                    cap=int(h.sum())
                else:
                    truth=volumes(ROOT.parent/'results/all_ideals_s5_mixed.csv')
                    cap=900
                for side in ('lower','upper'):
                    result=subprocess.check_output([exe,str(cap),side],input=data,text=True)
                    out={int(r['volume']):int(r['multiplicity'])
                         for r in csv.DictReader(result.splitlines())}
                    self.assertEqual(len(out),cap+1)
                    for v,x in out.items():
                        self.assertEqual(truth[v],x)
        for side,expected in [('lower',530253870),('upper',637471713)]:
            data=volumes(ROOT/(side+'.csv'))
            self.assertEqual(sum(data.values()),expected)
            self.assertEqual(len(data),2049)
            self.assertEqual(data[0 if side=='lower' else 26271],1)

    def test_condition_on_even_ranks(self):
        # Group all S4 ideals by the even coordinates, then independently derive
        # the free odd sites from covers and compare the resulting polynomials.
        h,_,inv,g=fixture(4)
        even=(inv.sum(1)%2==0)
        rank=inv.sum(1)
        groups={}
        for m in masks(4):
            groups.setdefault(tuple(m[even]),[]).append(m)
        total=0
        for bits,group in groups.items():
            fixed=np.zeros(len(h),bool)
            fixed[even]=bits
            free=[]
            for i in np.flatnonzero(~even):
                must=any(fixed[j] for j in g[i] if rank[j]>rank[i])
                can=all(fixed[j] for j in g[i] if rank[j]<rank[i])
                self.assertFalse(must and not can)
                fixed[i]=must
                if can and not must:
                    free.append(i)
            vol=int(h@fixed)
            poly=[0]*vol+[1]
            for i in free:
                w=int(h[i])
                poly=[x+y for x,y in zip(poly+[0]*w,[0]*w+poly)]
            self.assertEqual(np.bincount(np.array(group)@h).tolist(),poly)
            total+=sum(poly)
        self.assertEqual(total,856)
        self.assertEqual(chain_check(5),22)
        self.assertEqual(chain_check(6),101)

    def test_growth_identity(self):
        h,_,inv,g=fixture(4)
        rank=inv.sum(1)
        active=set(np.flatnonzero(rank==3))
        full=masks(4)
        count=2**len(active)
        for r in range(2,-1,-1):
            for x in np.flatnonzero((rank==r)|(rank==6-r)):
                old={tuple(m[sorted(active)]) for m in full}
                self.assertEqual(len(old),count)
                extension=0
                for state in old:
                    present=dict(zip(sorted(active),state))
                    if rank[x]<3:
                        extension+=int(all(not present[y] for y in g[x] if rank[y]>r))
                    else:
                        extension+=int(all(present[y] for y in g[x] if rank[y]<6-r))
                active.add(x)
                count+=extension
        self.assertEqual(count,856)

    def test_s6_count_interval(self):
        point,lo,hi=growth()
        self.assertLess(sum(window_spectrum().values()),lo)
        self.assertLess(lo,point)
        self.assertLess(point,hi)
        self.assertLess(hi,29126211377**6)

    def test_s6_targets(self):
        h,t,inv,g=fixture(6)
        spec=error_spectrum(h,projected(inv))
        self.assertEqual((len(h),sum(h),t,min(abs(h-t))),(720,26271,65,25))
        self.assertEqual((sum(spec.values()),spec[1],spec[3]),(340,1,1))
        self.assertEqual(exact_sign(spec,h,t,F(526315,10**7)),1)
        self.assertEqual(exact_sign(spec,h,t,F(526316,10**7)),-1)
        middle=window_spectrum()
        self.assertEqual(middle[1],66330530502479489626728931968149845709)
        self.assertEqual(middle[3],66329707601352966093729991112982135212)
        self.assertAlmostEqual(budget_for(h,t,middle),5.991438428915,10)
        self.assertLess(success(h,t,middle,budget_for(h,t,spec)),.95)
        (lo,hi),evidence=root_bracket(6,moments(6))
        self.assertGreater(lo,budget_for(h,t,spec))
        self.assertLess(hi-lo,.0033)
        self.assertGreater(min(evidence),6)

    def test_nested_expansion(self):
        spec=extended_spectrum()
        middle=window_spectrum()
        self.assertEqual(sum(spec.values())-sum(middle.values()),337)
        self.assertEqual(spec[1]-middle[1],1)
        self.assertEqual(spec[3]-middle[3],1)
        h,t,_,_=fixture(6)
        self.assertEqual(exact_sign(spec,h,t,F(50001,10**6)),-1)
        self.assertEqual(exact_sign(spec,h,t,F(50000,10**6)),1)

    def test_root_against_exact_s5(self):
        h,t,_,_=fixture(5)
        spectrum=from_volumes(volumes(ROOT.parent/'results/all_ideals_s5_mixed.csv'))
        (lo,hi),_=root_bracket(5,moments(5))
        self.assertLess(lo,budget_for(h,t,spectrum))
        self.assertLess(budget_for(h,t,spectrum),hi)


if __name__=='__main__':
    unittest.main()
