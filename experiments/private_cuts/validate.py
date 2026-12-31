"""Check posted snapshots and report pointwise Monte Carlo interval misses."""
import csv
from pathlib import Path
from math import log,sqrt
from scipy.stats import binomtest

ROOT = Path(__file__).parent / 'results'


def rows(file):
    with (ROOT / (file+'.csv')).open() as f:
        return list(csv.DictReader(f))


def validate():
    cases = rows('instances')
    assert len(cases)==9
    assert len(rows('curves'))==len(cases)*15
    for r in cases:
        assert float(r['eps95_oracle']) <= float(r['eps95_half'])
    for r in rows('curves'):
        x = float(r['joint'])
        assert float(r['gap_bound']) <= x+2e-11 <= float(r['oracle_joint'])+4e-11
        assert abs(x - float(r['cluster'])*float(r['cut'])) < 2e-11
        assert float(r['three_levels']) <= float(r['cluster'])+1e-11
    # For the primary and reuse trials, flag each pointwise CI miss.
    for file in ['checks','reuse']:
        data = rows(file)
        print(file, 'rows',len(data),'trials',sum(int(r['trials']) for r in data))
        for r in data:
            lo = float(r['joint_exact'] if file=='checks' else r['joint_lo'])
            hi = float(r['joint_exact'] if file=='checks' else r['joint_hi'])
            ci = binomtest(int(r['joint_hits']),int(r['trials'])).proportion_ci()
            assert abs(ci.low-float(r['ci95_lo'])) < 2e-10
            assert abs(ci.high-float(r['ci95_hi'])) < 2e-10
            if lo > ci.high or hi < ci.low:
                print('  outside pointwise 95% CI',r['instance'],r['epsilon'],lo,hi,r['joint_mc'])
    for file in ['sampling','larger_sampling','landmarks']:
        data = rows(file)
        print(file, 'rows',len(data),'trials',sum(int(r['trials']) for r in data))
        names = ['joint','cut','cluster'] if file!='landmarks' else ['separate']
        for r in data:
            for label in names:
                exact = r.get(label+'_exact', r.get(label))
                lo = float(r.get(label+'_lo', r.get(label+'_lower',exact)))
                hi = float(r.get(label+'_hi', r.get(label+'_upper',exact)))
                obs = float(r[label+'_mc'])
                assert 0 <= lo <= hi <= 1
                # Simultaneous 95% Hoeffding check within each file.
                tol = sqrt(log(40*len(data)*len(names))/(2*int(r['trials'])))
                assert lo-tol <= obs <= hi+tol, (file,r,label)
    r, = rows('recheck_split')
    assert float(r['ci95_lo']) <= float(r['joint_exact']) <= float(r['ci95_hi'])
    r, = rows('recheck')
    assert float(r['ci95_lo']) <= float(r['cut_lo']) <= float(r['cut_hi']) <= float(r['ci95_hi'])
    assert float(r['pair_lo']) <= float(r['cut_hi']) <= float(r['pair_hi'])
    print('Recheck consistent. See README for the original outliers.')


if __name__ == '__main__':
    validate()
