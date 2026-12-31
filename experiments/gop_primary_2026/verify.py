"""Independent checks of the vectorized calculations, witnesses and saved results."""
from simulate import data, exact_fields, ROOT, rng, design, kemeny, irv, solve, tx, B
import numpy as np
from collections import Counter
from itertools import product
import json

def slow_irv(hist,m):
    active=set(range(m))
    while active:
        count={j:0 for j in active}
        for order,n in hist.items():
            count[next(j for j in order if j in active)]+=n
        if max(count.values())*2>sum(count.values()): return max(count,key=count.get)
        active-={j for j in active if count[j]==min(count.values())}
    return -1

def check(m,X):
    orders=design(m)[0]
    I=irv(X,m);K,U,_,_=kemeny(X,m)
    for i,x in enumerate(X):
        hist={o:int(c) for o,c in zip(orders,x) if c}
        assert I[i]==slow_irv(hist,m)
        ans=solve(hist)
        assert U[i]==(ans.optimum_count==1)
        # Count all possible best heads by fixing a head and solving the suffix.
        leaders=[]
        for a in range(m):
            suffix=Counter();cost=0
            for o,n in hist.items():
                cost+=o.index(a)*n
                suffix[tuple(b-(b>a) for b in o if b!=a)]+=n
            if cost+solve(suffix).optimum_cost==ans.optimum_cost:leaders.append(a)
        assert leaders and K[i]==(leaders[0] if len(leaders)==1 else -1)
    print('Verified',len(X),'profiles with',m,'candidates')

if __name__=='__main__':
    X=np.array([x for x in product(range(6),repeat=6) if 0<sum(x)<=5])
    check(3,X)
    for m in [4,5]:
        k=len(design(m)[0])
        X=rng(100,m).multinomial(47,[1/k]*k,size=150)
        check(m,X)
    saved=json.loads((ROOT/'results.json').read_text())
    assert exact_fields()==saved['fields'] and tx()==saved['texas']
    assert B==saved['reps'] and saved['panel'][-1]['flips']==0
    for w in saved['results'].values():
        assert len({tuple(a['pl']) for a in w.values()})==1
        for a in w.values():
            assert all(sum(a[key])==B for key in ('pl','km','irv'))
            assert 0<=a['ik']<=a['valid_ik']<=B and 0<=a['pk']<=a['valid_pk']<=B
            assert 0<=a['minority']<=a['unique']<=B
    print('All source totals, full-field certificates, Texas sensitivity and comparison counts checked.')
    from smoothing import smoother,project,head
    import csv
    for m in [3,4,5]:
        S=smoother(m,0.5)
        assert np.allclose(S,S.T) and np.allclose(S[-1],np.eye(len(S))[-1])
        h=rng(8,m).multinomial(50,[1/len(S)]*len(S),size=200)
        assert np.allclose(h,project(h,50))
        assert np.array_equal(head(h,m),kemeny(h[:,:-1],m)[0])
    with (ROOT/'smoothing.csv').open() as f:
        tbl=list(csv.DictReader(f))
        assert len(tbl)==210 and len({(r['rho'],r['epsilon'],r['method']) for r in tbl})==210
        for row in tbl:
            assert abs(float(row['recovery_pct'])-100*int(row['correct'])/int(row['eligible']))<1e-5
    print('Graph, projection, tie handling and all 210 privacy cells verified.')
