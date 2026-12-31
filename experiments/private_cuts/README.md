# Private recovery of clusters and monotone cuts

How much privacy budget recovers both the connected components of a ranking histogram and a most balanced monotone cut? The answer depends strongly on which cuts are allowed and what counts as recovering a cluster.

**Main result.** For a fixed finite ballot histogram $h$, the joint probability under independent Laplace and exponential mechanisms has an exact formula. Let $t$ be a public count threshold. Let $L_I=|2h(I)-\sum_v h_v|$ be the imbalance of an order ideal $I$, $g_I=L_I-\min_J L_J$ its gap and $w$ the number of tied optima. With histogram budget $a$, cut budget $b$ and $a+b=\epsilon$,

$$
\Pr(\text{all memberships correct and any optimum selected}\mid h)
=\prod_v\left(1-\frac{e^{-a|h_v-t|}}{2}\right)
\frac{w}{w+\sum_{I:g_I>0}e^{-b g_I/2}}.
$$

[Derivation and sharpness](docs/recovery.md) covers a tight margin bound, optimal allocation on a known instance, a grid of thresholds, merge heights and a sharp two-database minimax obstruction for any pure DP algorithm. The formula above is specific to the stated mechanisms. For independent ballots sampled from a population, [the finite-sample calculation](docs/sampling.md) integrates over the shared sample. It gives exact probabilities for two competing cuts and bounds for larger families.

## What was measured

- Vertices are individual rankings in the weak order relative to a fixed reference. Covers are adjacent swaps. Rank is Kendall distance to the reference. The graph is public. A vertex here represents a ranking, distinct from the whole voting profiles used elsewhere in this repository.
- Clusters are the connected components of vertices with count at least $t$ in the undirected cover graph, including singletons. The primary event requires all component vertex sets to match. [Landmark separation](docs/landmarks.md) allows other labels to change.
- A cut is a nonempty proper down-set and its complement. Optimality means minimum absolute imbalance in a fixed public family. Computing a Kemeny consensus ranking is a different objective. Each tied minimizer counts as success.
- **Full** includes every nontrivial ideal. **Projected** includes all distinct nontrivial lower thresholds of inversion rank and of each weighted inversion sum with one weight $1+\binom{k}{2}$ and the rest one. The projected family is a restriction. For example on $S_4$ it misses the global optimum, with minimum loss 4 versus 2.
- Privacy is pure DP for adding or removing one ballot, with fixed public tuning. The primary experiment splits the total budget equally. [A separate mechanism](docs/reuse.md) spends the whole budget once on the histogram and uses that same noisy histogram to choose the cut. The product formula above does not apply to the shared noise.

## Fixed-profile results

The last column is the total budget for 95% joint recovery, obtained by inverting the exact law at a 50/50 split. The table uses the same asymmetric profile for the two $S_5$ rows. All counts and levels are synthetic.

| Case | Rankings | Ballots | Cuts | Total ε tested | Exact joint | Observed | Trials | ε for 95% |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S3 full | 6 | 1,000 | 9 | 0.1 | 69.28% | 69.465% | 20,000 | 0.2945 |
| S4 full | 24 | 1,256 | 854 | 6 | 94.42% | 94.235% | 20,000 | 6.2246 |
| S5 full, mixed | 120 | 5,217 | 29,126,211,375 | 1 | 39.35% | 39.29% | 20,000 | 5.9913 |
| S5 projected | 120 | 5,217 | 140 | 1 | 66.30% | 66.675% | 20,000 | 2.9933 |
| S6 projected | 720 | 26,271 | 340 | 6 | 95.26% | 95.30% | 20,000 | 5.8889 |
| S7 projected | 5,040 | 180,261 | 700 | 2 | 95.26% | 95.325% | 8,000 | 1.9630 |
| S8 projected | 40,320 | 1,360,488 | 1,288 | 3 | 95.26% | 95.87% | 3,000 | 2.9446 |

On $S_5$ the full family has 86,985,337 winners of loss 1 and a next gap of 2. Projection retains one winner at loss 1 and increases the next gap to 4. At total $\epsilon=6$ the full-family probability reaches 95.02%, with 94.93% observed. The [integer volume algorithms](docs/all-ideals.md) aggregate all losses without listing billions of masks. The full $S_5$ simulations sample the **loss class** by adding Gumbels to logits adjusted for log multiplicity. This tests the recovery event and does not produce an individual ideal. Other cases use one Gumbel per cut.

Two changes to the target have large effects.

- On $S_8$, at histogram budget 0.1 the two designated peaks remain active and disconnected with probability about **95.75%**, even though exact membership has probability $2.32\times10^{-235}$. See [bounds and graph search](results/landmarks.csv).
- On $S_3$, at $n=1000$ and total $\epsilon=0.1$, independent sampling from the normalized profile gives **52.23% to 57.29%** probability of recovering both population targets. In 50,000 trials the estimate was **55.07%**. Holding the input fixed gives 69.28%. The [larger sampling checks](results/larger_sampling.csv) use rank-prefix cuts only on $S_4$ and $S_5$.

## Reproduce

Run in this directory with Python 3.12, Bash and GCC with C++17 and unsigned 128-bit support. The script overwrites the generated CSV files. A full run on one Linux machine took about three minutes.

```sh
python3 -m venv /tmp/kemeny-cuts-env
source /tmp/kemeny-cuts-env/bin/activate
python3 -m pip install -r requirements.txt
bash reproduce.sh
```

For quick checks with dependencies installed, run `python3 validate.py` on the snapshots, or `python3 -m unittest discover -s tests -v` for the 26 tests. See [the audit checklist](AUDIT.md) for independent checks and failure cases.

- [Instances](results/instances.csv) gives levels, component sizes, gaps, ties and budget inversions. [Curves](results/curves.csv) has 15 budgets per case, including log probabilities for underflow, the minimum-gap bound, a synthetic oracle split and simultaneous membership at three thresholds using the same histogram. The latter column excludes the cut.
- [Independent mechanism checks](results/checks.csv) cover 713,000 trials. [Shared histogram checks](results/reuse.csv) cover 600,000 trials. [Population checks](results/sampling.csv) cover 900,000 trials on $S_3$. Seeds, sizes and additional cases appear in the CSVs. The probability identities are mathematical. Decimal evaluations use floating point, without directed interval rounding.
- Two original estimates missed their pointwise 95% binomial intervals when compared with theory. At total budget 0.3 on S3 the split estimate was 95.605% against 95.256%. At budget 10 on S6 the shared estimate was 59.110% against 57.917%. Fresh 500,000-trial runs gave [95.269%](results/recheck_split.csv) and [57.911%](results/recheck.csv). Both original rows remain. These pointwise intervals have no simultaneous coverage claim.

## Scope and background

The fixtures in [recovery.py](recovery.py) use lexicographic order. S3 uses counts (100, 120, 80, 300, 280, 120) at level 200. For larger cases, with $D=\binom{k}{2}$ and inversion rank $r$, add 80 to an integer sampled uniformly from 10 through 40 when $\min(r,D-r)\le\lfloor D/4\rfloor$. Use level 65. The additional symmetric `S5_full` control uses counts 120 and 20 at level 70. `S5_mixed_full` denotes the asymmetric instance.

This is a reproducible synthetic study. Fixed pseudorandom seeds, raw loss spectra and instance-dependent oracle allocations are analysis tools. Do not treat this benchmark as a secure production release. The privacy proof assumes ideal randomness and fixed public parameters. Releasing multiple independent draws on confidential data would incur composition costs.

Background on the mechanisms and related ranking problems includes [Dwork and Roth](https://www.cis.upenn.edu/~aaroth/Papers/privacybook.pdf), [Kang et al.](https://jmlr.org/papers/v25/23-0585.html) and [Alabi et al.](https://arxiv.org/abs/2112.14652). The calculations here concern the explicitly defined cluster and imbalance targets. No priority claim is made.
