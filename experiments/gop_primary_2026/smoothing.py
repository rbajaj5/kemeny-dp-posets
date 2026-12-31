"""Two-wave privacy simulation. Public seeds are for synthetic data only."""
from simulate import np, design, B, rng, races, data, complete, tx_probs, writecsv, ROOT, json, kemeny

def smoother(m,weight):
    """Unnormalized graph Laplacian. Residual responses are isolated."""
    orders=design(m)[0]
    index={o:i for i,o in enumerate(orders)}
    L=np.zeros((len(orders)+1,)*2)
    for i,o in enumerate(orders):
        for j in range(m-1):
            adj=list(o)
            adj[j],adj[j+1]=adj[j+1],adj[j]
            L[i,i]+=1
            L[i,index[tuple(adj)]]-=1
    assert np.array_equal(L,L.T)
    S=np.linalg.inv(np.eye(len(L))+weight*L)
    assert np.allclose(S.sum(axis=1),1) and S.min()>-1e-12
    return S

def project(x,n):
    """Euclidean projection onto the public total-n simplex."""
    u=np.sort(x,axis=1)[:,::-1]
    t=(np.cumsum(u,axis=1)-n)/np.arange(1,x.shape[1]+1)
    k=(u>t).sum(1)-1
    y=np.maximum(0,x-t[np.arange(len(x)),k,None])
    assert np.allclose(y.sum(1),n)
    return y

def head(x,m):
    s=design(m)[2]
    scores=(x[:,:-1]@s)@s.T
    top=scores.reshape(len(x),m,-1).max(axis=2)
    hits=top>=top.max(axis=1,keepdims=True)-1.e-8
    return np.where(hits.sum(1)==1,hits.argmax(axis=1),-1)

def paired(score,reference,valid):
    d=(score.astype(float)-reference)[valid]
    diff=d.mean();err=1.96*d.std(ddof=1)/np.sqrt(len(d))
    return [round(100*z,5) for z in [diff,diff-err,diff+err]]

def run():
    # Same starting Texas panel and second-wave draws as simulate.py.
    n=data['waves'][1]['n'];m=3
    fp=np.array(races['TX']['first'][:3])/races['TX']['total']
    f=rng(1,1).multinomial(n,[*fp,1-fp.sum()],size=B)[:,:m]
    x=complete(f,m,'survey',rng(2,1,0))
    a=np.column_stack((x,n-x.sum(1)))
    p=(tx_probs('survey')*fp[:,None]).ravel()
    p=np.append(p,1-p.sum())
    logs=[];sm=smoother(m,0.5)
    base=json.loads((ROOT/'results.json').read_text())['panel']
    for j,row in enumerate(base):
        rho=row['copy'];g=rng(3,j)
        keep=g.binomial(a,rho)
        b=keep+g.multinomial(n-keep.sum(axis=1),p)
        truth=head(b,m);valid=truth>=0
        assert np.array_equal(kemeny(b[:,:-1],3)[0],truth)
        assert (truth==1).sum()==row['second_wave_P']
        assert ((truth!=head(a,m))&valid&(head(a,m)>=0)).sum()==row['flips']
        # Same noise within a comparison, independent between waves.
        gen=rng(10,j)
        e1,e2=gen.laplace(size=(2,*a.shape))
        for eps in (0.1,0.25,0.5,1.,2.,4.):
            y1=a+(4/eps)*e1;y2=b+(4/eps)*e2
            # Solve (I + L_time)^-1 on a two-node graph, then take wave 2.
            time=(y1+2*y2)/3
            # Current only uses the entire budget for wave 2. Other methods split it equally.
            estimates={'current_only':b+(2/eps)*e2,'split':y2,'ranking':y2@sm,
                       'time':time,'both':time@sm}
            ok={k:head(project(z,n),m)==truth for k,z in estimates.items()}
            for key,v in ok.items():
                d,lo,hi=paired(v,ok['split'],valid)
                dc,lc,hc=paired(v,ok['current_only'],valid)
                logs.append(dict(rho=rho,epsilon=eps,method=key,eligible=int(valid.sum()),correct=int(v[valid].sum()),
                    recovery_pct=round(100*v[valid].mean(),5),vs_split_pp=d,lo95=lo,hi95=hi,
                    vs_current_only_pp=dc,lo95_current=lc,hi95_current=hc))
    writecsv('smoothing.csv',logs)
    for r in logs:
        if r['epsilon']==1 and r['rho'] in (0,.9,1):
            print(r['rho'],r['method'],r['recovery_pct'],r['vs_split_pp'],r['lo95'],r['hi95'])
if __name__=='__main__':run()
