"""Read exact spectra and fixed-point sufficient statistics. No simulation here."""
import csv
from collections import Counter
from fractions import Fraction as F
from math import exp, log, log1p, sqrt, factorial, fsum
from pathlib import Path
import sys

from scipy.optimize import brentq
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from recovery import (fixture, projected, error_spectrum, budget_for, success,
                      histogram_logp, from_volumes)


def volumes(file):
    with file.open() as f:
        return {int(row['volume']):int(row['multiplicity']) for row in csv.DictReader(f)}


def window_spectrum():
    values = volumes(ROOT/'window_coefficients.csv')
    assert list(values) == list(range(10519, 15840))
    spec = Counter()
    for v,c in values.items():
        if c:
            spec[abs(26271-2*v)] += c
    return spec


def chain_check(k):
    h,t,inv,g = fixture(k)
    r = inv.sum(1).astype(int)
    assert np.bincount(r%2).tolist() == [len(h)//2]*2
    i,j = zip(*[(v,u) for v,edges in enumerate(g) for u in edges if r[v]<r[u]])
    assert all(r[u]==r[v]+1 for v,u in zip(i,j))
    pairs = maximum_bipartite_matching(csr_matrix(
        (np.ones(len(i)),(i,j)),shape=(len(h),len(h))),perm_type='column')
    used = [(v,u) for v,u in enumerate(pairs) if u>=0]
    assert all(u in g[v] and r[v]<r[u] for v,u in used)
    assert len(set(u for v,u in used))==len(used)
    assert len(h)-len(used)==np.bincount(r).max()<128
    return len(h)-len(used)


def moments(k):
    width = chain_check(k)
    h,t,_,_ = fixture(k)
    seeds = []
    n = 0
    sums = [0]*9
    square = [[0]*9 for _ in sums]
    horizons, free = Counter(),Counter()
    for line in (ROOT/f'moments{k}.txt').read_text().splitlines():
        tag,*fields = line.split()
        values = list(map(int,fields))
        if tag=='run':
            seed,size,scale,J,d,total = values
            assert [scale,J,d,total] == [43,8,len(h),sum(h)]
            seeds.append(seed)
            n += size
            next_row=0
        elif tag=='row':
            i,value,*xs = values
            assert i==next_row and len(xs)==9-i
            next_row+=1
            sums[i]+=value
            for j,x in enumerate(xs,i):
                square[i][j]+=x
                if i!=j:
                    square[j][i]+=x
        elif tag in ('horizon','free'):
            (horizons if tag=='horizon' else free)[values[0]]+=values[1]
        else:
            raise ValueError(tag)
    assert next_row==9 and 64*sum(horizons.values())==n==sum(free.values())
    assert max(free)<=width and max(horizons)<=65536
    assert seeds==([560005] if k==5 else list(range(560101,560109)))
    assert n==(1<<18 if k==5 else 1<<23)
    assert sum(sums)<=n<<43
    return n,sums,square


def log_lower(data,d,q,side):
    """Rational lower bound for log of the unrounded test product at q."""
    assert F(0)<q<F(6,100) and side in ('lower','upper')
    n,sums,square=data
    # X = (20H-19)*C0 - 19 sum_{j>=1} Cj q^j.
    # Replace H by 1 and bound the resulting error separately.
    mult = F(99,100)*(-1 if side=='lower' else 1/(19*q))
    coef = [mult]+[-19*mult*q**j for j in range(1,9)]
    scale=1<<43
    delta = sum(map(abs,coef))/scale + abs(mult)*(10*d*q**25 + 19*q**9)
    linear = sum(b*s for b,s in zip(coef,sums))/scale
    quadratic = sum(a*b*v for a,row in zip(coef,square) for b,v in zip(coef,row))/scale**2
    return linear-4*quadratic-n*delta*(1+8*max(map(abs,coef))+4*delta)


def root_bracket(k, data):
    # endpoints in exp(-epsilon/2), listed in increasing epsilon order
    q = [F(5004,100000), F(4996,100000)] if k==6 else [F(51,1000), F(49,1000)]
    d = factorial(k)
    low,high = (log_lower(data,d,x,direction) for x,direction in zip(q,['lower','upper']))
    # exp(6)>400 by a finite Taylor sum, 2/400 = 0.005.
    assert sum(F(6**j, factorial(j)) for j in range(17))>400
    assert low>6 and high>6, (float(low),float(high))
    return [-2*log(x) for x in q], [float(low),float(high)]


def estimated(k,proj_eps):
    h,t,_,_=fixture(k)
    assert min(abs(h-t))>=25
    data=moments(k)
    n,sums,_=data
    def joint(e):
        q=exp(-e/2)
        return exp(histogram_logp(h,t,e/2))*sums[0]/fsum(s*q**j for j,s in enumerate(sums))
    root=brentq(lambda e: joint(e)-.95,4,7)
    interval, evidence=root_bracket(k,data)
    print(f'S{k} observations {n}, log product lower bounds {evidence}')
    print('normalized loss-1 mass',sums[0]/(n<<43),'loss-3/loss-1',sums[1]/sums[0])
    print('central estimate',root,'joint at projected budget',joint(proj_eps),'interval',interval)
    return root, joint(proj_eps), interval


def exact_sign(spec,h,t,q):
    """Exact root sign via rational bounds, with the high-loss tail enclosed."""
    assert min(spec)==1 and all(v%2 for v in spec)
    assert min(abs(h-t))>=25 and F(0)<q<F(6,100)
    total=sum(spec.values())
    nonzero=sum(c*q**((v-1)//2) for v,c in spec.items() if 1<v<=41)
    high=spec[1]-19*nonzero
    low=high-10*len(h)*q**25*spec[1]-19*total*q**21
    return 1 if low>0 else -1 if high<0 else 0


def growth():
    with (ROOT/'growth.csv').open() as f:
        rows=list(csv.DictReader(f))
    h,_,inv,_=fixture(6)
    rank=inv.sum(1)
    expected=[v for r in range(6,-1,-1) for v in range(len(h)) if rank[v] in (r,15-r)]
    assert len(rows)==len(expected)==518
    base=sum(window_spectrum().values())
    proportions=[]
    for i,(v,row) in enumerate(zip(expected,rows)):
        j,u,r,n,hits,m=map(int,row.values())
        assert (i,v,rank[v],32768)==(j,u,r,n) and 0<=hits<=n and m<=65536
        proportions.append(hits/n)
    # Bounded differences on the log ratio, with Jensen bias included.
    s=len(rows)/32768
    z=fsum(map(log1p,proportions))
    radius=sqrt(3*s)
    return tuple(base*exp(z+y) for y in (0,-radius,radius+s/8))


def extended_spectrum():
    """Union of the exact window and the same 340 projected cuts."""
    h,_,inv,_=fixture(6)
    r=inv.sum(1)
    masks=projected(inv)
    inside=masks[:,r<7].all(axis=1)&~masks[:,r>8].any(axis=1)
    assert error_spectrum(h,masks[inside])==Counter({5233:1,109:1,5407:1})
    return window_spectrum()+error_spectrum(h,masks[~inside])


def curves():
    h,t,inv,_=fixture(6)
    proj=error_spectrum(h,projected(inv))
    window=window_spectrum()
    n,sums,_=moments(6)
    means=[s/(n<<43) for s in sums]
    with (ROOT/'curves.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['epsilon','projected','window','full_estimate','full_numerical_lower','full_numerical_upper'])
        for eps in (4,4.5,5,5.5,budget_for(h,t,proj),5.95,5.99,6,6.25,6.5,7,8):
            q=exp(-eps/2)
            ph=exp(histogram_logp(h,t,eps/2))
            tail=fsum(means[j]*q**j for j in range(1,len(means)))
            def ratio(c,other):
                return ph*c/(c+other)
            # Envelope for rounding and truncation of the same sample.
            # These two columns exclude statistical sampling uncertainty.
            err=2.**-43
            low=ratio(means[0],tail+q**9+err*q/(1-q))
            high=ratio(means[0]+err,tail)
            w.writerow([eps,success(h,t,proj,eps),success(h,t,window,eps),
                        ratio(means[0],tail),low,high])


def main():
    rows=[]
    for k in (5,6):
        h,t,inv,g=fixture(k)
        projected_spec=error_spectrum(h,projected(inv))
        ref=budget_for(h,t,projected_spec)
        def record(name,spec):
            root=budget_for(h,t,spec)
            rows.append((name,'exact spectrum',sum(spec.values()),spec[1],spec[3],
                         root,success(h,t,spec,ref),'',''))
            print(name, 'epsilon',root, 'joint at projected budget', rows[-1][6])
            return root
        record(f'S{k} projected',projected_spec)
        if k==5:
            known=record('S5 full',from_volumes(volumes(ROOT.parent/'results/all_ideals_s5_mixed.csv')))
        else:
            middle=window_spectrum()
            record('S6 ranks 7 and 8',middle)
            union=extended_spectrum()
            record('S6 ranks 7 and 8 plus projected',union)
            assert exact_sign(union,h,t,F(50001,10**6))==-1
            assert exact_sign(union,h,t,F(50000,10**6))==1
            assert exact_sign(projected_spec,h,t,F(526316,10**7))==-1
            assert exact_sign(projected_spec,h,t,F(526315,10**7))==1
            assert exact_sign(middle,h,t,F(50001,10**6))==-1
            assert exact_sign(middle,h,t,F(50000,10**6))==1
        root,p,(lo,hi)=estimated(k,ref)
        if k==5:
            assert lo<known<hi
        else:
            assert lo>ref and min(projected_spec)==1
        rows.append((f'S{k} full','conditional Monte Carlo','','','',root,p,lo,hi))
    with (ROOT/'comparison.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('family,method,cuts,loss_1,loss_3,epsilon95,joint_at_projected,lo995,hi995'.split(','))
        w.writerows(rows)
    curves()
    count=growth()
    print('Full S6 ideal count estimate and 99.5% confidence interval',count)
    with (ROOT/'count.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['deterministic_lower','estimate','lo995','hi995','deterministic_upper'])
        lower=sum(window_spectrum().values())+sum(sum(volumes(ROOT/(side+".csv")).values()) for side in ("lower","upper"))
        w.writerow([lower,*count,29126211377**6])
    print('Full tail counts including endpoints', [sum(volumes(ROOT/(s+'.csv')).values())
                                                  for s in ('lower','upper')])


if __name__=='__main__':
    main()
