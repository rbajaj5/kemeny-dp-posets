# Exact counting and 95% recovery for six candidates

The full-family estimate is **5.99146** in total privacy budget, compared with **5.88888** for the 340 projected cuts. The increase is about **0.10258** or **1.74%**. At the projected threshold the estimated full-family success probability is **94.737%**.

**Scope.** The unrestricted recurrence is implemented. The complete unrestricted integer count and spectrum remain open in this computation. We computed exact tails for the full family, an exact polynomial for an interior subfamily, and a separate confidence interval over the full family. The recovery estimate uses relative multiplicities, so it does not require the total number of ideals.

## Matched comparison

All four cases use the same [synthetic six-candidate histogram](../recovery.py) on 720 rankings and 26,271 ballots. There are two active components of 49 vertices each at level 65. Recovery means every component vertex set matches and the sampled cut attains minimum absolute imbalance within the specified family. All four families attain loss 1. Ties count as success.

The [original mechanism](../docs/recovery.md) uses add/remove adjacency for a single ballot, with half the total privacy budget for a Laplace histogram and half for an independent exponential draw of a nontrivial ideal. The target is conditional on the fixed histogram. Both mechanisms, including the cut family, are specified before seeing any noisy output.

| Family | Evidence | Total ε for 95% | Joint recovery at projected ε |
|---|---|---:|---:|
| 340 projected cuts | Exact spectrum | 5.88887796 | 95.0000% |
| Boundary within ranks 7 and 8 | Exact spectrum | 5.99143843 | 94.7369% |
| Same window plus all projected cuts | Exact spectrum | 5.99143843 | 94.7369% |
| All nontrivial ideals | Conditional Monte Carlo | 5.99146 | 94.7369% |

The **99.5% confidence interval** for the unrestricted threshold runs from $-2\log(0.05004)$ to $-2\log(0.04996)$, approximately **[5.989865, 5.993065]**. This separates the full and projected thresholds. It does not resolve the much smaller difference between the window and the full family. The two window rows agree at the displayed precision. Rational signs prove a strict increase from the projected family to the enlarged family containing it, without a sampling assumption.

[Comparison table](comparison.csv) · [Recovery curves](curves.csv) · [Audit checklist](AUDIT.md)

## Why the thresholds differ

The projected set has one optimum, one cut at loss 3 and no further competitor below loss 51. At the relevant budgets the histogram factor is extremely close to one. With $q=e^{-\epsilon/2}$ the projected success probability is therefore close to $1/(1+q)$. In the larger families, the multiplicities of several consecutive low losses are comparable. This makes success close to $1-q$. The respective 95% budgets $2\log 19$ and $2\log 20$ explain the observed difference. The calculations below retain the histogram factor and control the omitted losses.

## What was counted

- [Insertion chains](insertion.md) replace the 720 membership bits by 120 constrained prefix lengths. The largest dense factor in the chosen unrestricted plan has about $4.825\times10^{24}$ entries. This is a limitation of that plan. Other elimination strategies may improve it.
- [Exact enumeration](exact.md) obtains 4,098 unrestricted coefficients near the two ends of the volume range. A separate elimination over the two middle ranks counts exactly **23,468,969,265,890,061,353,640,243,777,751,640,340,900** ideals and all their volume multiplicities. A second contraction verifies the total and a modular polynomial evaluation.
- [Full-family inference](inference.md) uses 8,388,608 uniform ideal draws via coupling from the past. Given the even ranks of each draw, it counts odd-rank completions exactly near the target. A finite-sample product test accounts for both integer rounding and truncation of the spectrum. Under independent random bits the sampler has the exact uniform law. The estimates still have sampling error. Published seeds reproduce a pseudorandom implementation.
- An independent [total-count experiment](growth.csv) extends the window one vertex at a time, using 32,768 fresh uniform draws for each of 518 steps. The [result](count.csv) estimates $9.57\times10^{45}$ ideals including the two endpoints. The 99.5% interval is approximately $[7.69\times10^{45},1.19\times10^{46}]$. The count and threshold intervals for six candidates have joint coverage of at least 99% in the independent-bit model.
- As a control, the same threshold inference with 262,144 draws on the asymmetric five-candidate case gives [5.95186, 6.03187], covering the known exact-spectrum root 5.99132362.

## Reproduction

Run from this directory with Bash, Python 3.12, [the parent dependencies](../requirements.txt) and GCC with C++17 and unsigned 128-bit integer support. The stand-alone checks below read the recorded data and compile two small test executables.

```sh
python3 -m pip install -r ../requirements.txt
python3 compare.py
python3 -m unittest discover -p 'check_*.py' -v
```

To rebuild the integer spectra, sample moments, count ratios and summary tables, run `bash reproduce.sh`. This overwrites generated data in this directory and may take several minutes. Set `JOBS=1` for serial processing or use the default four workers. Seeds, the number of draws and the elimination order are fixed. The parent experiment has a separate reproduction script.

The last two columns in [curves.csv](curves.csv) enclose the effects of discarded classes and fixed-point rounding on the same sampled means, up to floating-point evaluation. Sampling uncertainty is additional. The threshold confidence calculation in [compare.py](compare.py) uses exact rational comparisons. All scripts are research diagnostics on public synthetic data. Neither the raw counts nor the deterministic seeds are a production private release.
