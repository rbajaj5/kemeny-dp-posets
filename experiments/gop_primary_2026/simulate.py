"""Rebuild the poll experiments and complete-field checks. Python 3.10+, NumPy."""
from pathlib import Path
from itertools import permutations, combinations
from math import factorial
from functools import lru_cache
import os, csv, json, sys
# Use the source checkout directly in this standalone experiment.
if (Path(__file__).resolve().parents[2]/'src/kemeny_dp').is_dir():
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
from kemeny_dp.subset_dp import exact_kemeny_subset_dp_counts as solve
from kemeny_dp.subset_dp import exact_kemeny_stability_subset_dp_counts as certify
ROOT=Path(__file__).resolve().parent
data=json.loads((ROOT/"inputs.json").read_text())
races={r['id']:r for r in data['races']}
B=20000
SEED=20261231
def rng(*path): return np.random.default_rng([SEED,*path])
def writecsv(path,records):
    with (ROOT/path).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n');w.writeheader();w.writerows(records)

def exact_fields():
    """Witness every possible Kemeny leader and verify maximal full-order radii."""
    records=[]; details=[]
    for r in data['races']:
        f=r['first'];n=sum(f);m=len(f)
        assert n==r['total'] and len(r['names'])==m and f==sorted(f,reverse=True)
        # Each example moves one listed candidate to the head of the plurality order.
        possible=[]
        for lead in range(m):
            order=(lead,)+tuple(i for i in range(m) if i!=lead)
            radius=n-2*max(f[i] for i in order[1:])
            if radius<=0: continue
            counts={(j,)+tuple(i for i in order if i!=j):v for j,v in enumerate(f)}
            cert=certify(counts)
            assert cert.solution.selected_ranking==order and cert.solution.optimum_count==1
            assert cert.uniqueness_radius==radius
            possible.append(lead)
            records.append(dict(race=r['id'],first=r['names'][lead],target=' > '.join(r['names'][i] for i in order),max_full_order_radius=radius,minimum_cost=cert.solution.optimum_cost))
        assert len(possible)==(1 if 2*f[0]>=n else m)
        base=dict(id=r['id'],possible=possible,orders=len(possible)*factorial(m-1),radius=n-2*f[1],alt=n-2*f[0])
        if 'runoff' in r:
            a,b=r['runoff']
            assert a+b<=n
            # Bound B support given a returning subset with fixed preferences.
            lo,hi=max(f[1],b),n-max(f[0],a)
            assert lo<=hi
            base.update(lo=lo,hi=hi)
        details.append(base)
    writecsv('order_certificates.csv',records)
    return details

@lru_cache(None)
def design(m):
    orders=list(permutations(range(m)))
    pos=np.argsort(orders,axis=1)
    signs=np.column_stack([np.where(pos[:,i]<pos[:,j],1,-1) for i,j in combinations(range(m),2)])
    return orders,pos,signs

def plurality(x):
    best=x.max(axis=1)
    return np.where((x==best[:,None]).sum(axis=1)>1,-1,x.argmax(axis=1))

def irv(x,m):
    """Remove all tied last places together. A tie among all remaining options has no winner."""
    orders,pos,_=design(m);out=np.full(len(x),-1)
    def count(ix,live):
        if len(ix)==0:return
        if len(live)==1:out[ix]=live[0];return
        top=pos[:,live].argmin(axis=1)
        votes=x[ix] @ (top[:,None]==np.arange(len(live))).astype(np.int64)
        majority=2*votes.max(axis=1)>votes.sum(axis=1)
        out[ix[majority]]=np.array(live)[votes[majority].argmax(axis=1)]
        eliminate=(votes==votes.min(axis=1)[:,None]) @ (1<<np.arange(len(live)))
        for code in np.unique(eliminate[~majority]):
            keep=[c for j,c in enumerate(live) if not code>>j&1]
            if keep:count(ix[(eliminate==code)&~majority],keep)
    count(np.arange(len(x)),list(range(m)))
    return out

def kemeny(x,m,all_dp=False):
    """Exact integer pairwise comparisons. Retain all optimal top names on ties."""
    orders,pos,sgn=design(m)
    margins=x@sgn
    utility=margins@sgn.T
    best=utility.max(axis=1)
    costs=(x.sum(axis=1)*sgn.shape[1]-best)//2
    opt=(utility==best[:,None])
    top=opt.reshape(len(x),m,-1).any(axis=2)
    winner=np.where(top.sum(1)==1,top.argmax(1),-1)
    unique=opt.sum(axis=1)==1
    # Cross-check every Texas baseline poll and a fixed audit subset of the other scenarios.
    audit=range(len(x)) if all_dp else range(0,len(x),193)
    for i in audit:
        ans=solve({o:int(v) for o,v in zip(orders,x[i]) if v})
        assert (int(costs[i]),int(opt[i].sum()),orders[int(opt[i].argmax())])==(ans.optimum_cost,ans.optimum_count,ans.selected_ranking)
        if unique[i]:winner[i]=ans.selected_ranking[0]
    return winner,unique,margins,len(audit)

def allocation(k):
    a,b,_=data['tx_conditionals'][k];return a/(a+b)

def tx_probs(mode):
    a=allocation('C_first_P_over_H');b=allocation('P_first_C_over_H')
    p,q,u=data['tx_conditionals']['H_first_P_over_C']
    h={'survey':p/(p+q),'later':allocation('H_first_P_over_C_later'),'allC':p/100,'allP':(p+u)/100,'split':(p+u/2)/100}[mode]
    # Pairs are listed in lexicographic order, so HCP comes before HPC.
    return np.array([[a,1-a],[b,1-b],[1-h,h]])

def complete(f,m,mode,g):
    """Conditional on each first count, split the rest into ranked responses."""
    k=factorial(m-1);x=np.zeros((len(f),m,k),dtype=np.int64)
    for i in range(m):
        if mode in ('fair','shared','bloc'):
            share={'fair':0.,'shared':.25,'bloc':1.}[mode]
            tied=g.binomial(f[:,i],share)
            x[:,i]=g.multinomial(f[:,i]-tied,[1/k]*k)
            x[np.arange(len(f)),i,g.integers(k,size=len(f))]+=tied
        else:x[:,i]=g.multinomial(f[:,i],tx_probs(mode)[i])
    assert (x.sum(axis=2)==f).all()
    return x.reshape(len(f),-1)

def dist(x,m):return [int((x==a).sum()) for a in [*range(m),-1]]
def disagree(x,y):return int(((x!=y)&(x>=0)&(y>=0)).sum())
def summary(x,m,all_dp):
    f=x.reshape(len(x),m,-1).sum(axis=2)
    pl=plurality(f);iv=irv(x,m)
    kw,unique,M,num=kemeny(x,m,all_dp)
    # Every strict Condorcet winner must be the sole Kemeny leader.
    W=np.zeros_like(f)
    for j,(a,b) in enumerate(combinations(range(m),2)):
        W[:,a]+=M[:,j]>0;W[:,b]+=M[:,j]<0
    cw=W.max(1)==m-1
    assert (kw[cw]==W[cw].argmax(axis=1)).all()
    # Exact share of the whole winning ranking for unique orders only.
    sgn=design(m)[2];best=(M@sgn.T).argmax(axis=1)
    supporters=x[np.arange(len(x)),best]
    assert (x.sum(1)>0).all()
    return dict(pl=dist(pl,m),irv=dist(iv,m),km=dist(kw,m),pk=disagree(pl,kw),ik=disagree(iv,kw),
                valid_pk=int(((pl>=0)&(kw>=0)).sum()),valid_ik=int(((iv>=0)&(kw>=0)).sum()),
                unique=int(unique.sum()),minority=int((unique&(2*supporters<x.sum(1))).sum()),
                condorcet=int(cw.sum()),audits=num,mean_in=float(x.sum(1).mean()),
                margin=[float(v) for v in np.percentile(100*M[:,0]/x.sum(1),[2.5,50,97.5])])

def waves():
    results={};csvrows=[];base=None
    for j,w in enumerate(data['waves']):
        r=races[w['race']]
        p=np.array(w['pct'])/100 if w['pct'] else np.array(r['first'][:3])/r['total']
        m=len(p);f=rng(1,j).multinomial(w['n'],[*p,1-sum(p)],size=B)[:,:m]
        modes=['fair','shared','bloc']
        if w['race']=='TX':modes=['survey','split','allC','allP','later']+modes
        results[w['key']]={}
        for z,mode in enumerate(modes):
            x=complete(f,m,mode,rng(2,j,z))
            if w['key']=='mar' and mode=='survey':base=x.copy()
            s=summary(x,m,mode=='survey')
            results[w['key']][mode]=s
            for i,name in enumerate(r['names'][:m]+['Unresolved top']):
                csvrows.append(dict(wave=w['key'],model=mode,n=w['n'],reps=B,name=name,plurality=s['pl'][i],irv=s['irv'][i],kemeny=s['km'][i],both_pl_km_unique_heads=s['valid_pk'],pl_km_different=s['pk'],both_irv_km_unique_heads=s['valid_ik'],irv_km_different=s['ik'],unique_complete_orders=s['unique'],unique_orders_strict_minority=s['minority'],repo_checks=s['audits']))
            print(w['key'],mode,'plurality',s['pl'],'kemeny',s['km'],'irv',s['irv'],'disagree',s['pk'],s['ik'],flush=True)
    writecsv('poll_results.csv',csvrows)
    return results,base

def persistence(start):
    """Counterfactual poll panel. Same one-wave distribution at each persistence."""
    w=next(w for w in data['waves'] if w['key']=='mar');n=w['n']
    first=np.array(races['TX']['first'][:3])/races['TX']['total']
    probs=(tx_probs('survey')*first[:,None]).ravel()
    p=np.append(probs,1-probs.sum())
    a=np.column_stack([start,n-start.sum(axis=1)])
    firstwin=kemeny(start,3)[0]
    vals=[]
    for z,rho in enumerate([0,.25,.5,.75,.9,.95,1]):
        g=rng(3,z)
        keep=g.binomial(a,rho)
        b=keep+g.multinomial(n-keep.sum(axis=1),p)
        assert (b.sum(axis=1)==n).all()
        secondwin=kemeny(b[:,:-1],3)[0]
        valid=int(((firstwin>=0)&(secondwin>=0)).sum())
        flips=disagree(firstwin,secondwin)
        vals.append(dict(copy=rho,valid=valid,flips=flips,flip_rate=flips/valid,expected_changed_response=(1-rho)*(1-p@p),second_wave_P=int((secondwin==1).sum())))
    assert vals[-1]['flips']==0
    writecsv('panel.csv',vals)
    return vals

def tx():
    first=races['TX']['first'][:3];out=[]
    for mode in ('survey','split','allC','allP','later'):
        cond=tx_probs(mode);hist={};orders=design(3)[0]
        for i,n in enumerate(first):
            left=round(n*cond[i,0]);hist[orders[i*2]]=left;hist[orders[2*i+1]]=n-left
        cert=certify(hist)
        margin=first[1]-first[0]+hist[2,1,0]-hist[2,0,1]
        out.append(dict(mode=mode,H_to_P=cond[2,1],counts=list(hist.values()),P_minus_C=margin,P_share=(1+margin/sum(first))/2,order=''.join('CPH'[i] for i in cert.solution.selected_ranking),order_radius=cert.uniqueness_radius))
    writecsv('texas.csv',out);return out

def run():
    print('Running with NumPy',np.__version__)
    fields=exact_fields();texas=tx();results,base=waves();panel=persistence(base)
    payload=dict(reps=B,seed=SEED,fields=fields,texas=texas,results=results,panel=panel)
    (ROOT/'results.json').write_text(json.dumps(payload,indent=2)+'\n')
    print(texas,panel)
if __name__=='__main__':run()
