# How often does the same poll tell two voting stories?

This retrospective experiment uses 2026 Republican primaries to compare three aggregation rules. **The first-choice counts in each simulated poll stay fixed when the assumptions about lower choices change.** The ballots are synthetic. The experiment cannot recover individual votes or establish why a candidate won.

## South Carolina governor

Using the June Trafalgar topline for five candidates, I simulated 20,000 samples of 1,200 responses. For each first-choice group in each poll, draw one uniform random ordering of the remaining candidates. Each member copies it with probability q. Otherwise that member independently draws a uniform ordering. Each individual's marginal distribution is the same across these models. Only the dependence changes.

| Copy probability q | Plurality and Kemeny disagree | Instant runoff and Kemeny disagree |
|---|---:|---:|
| 0 | 4,736 / 19,411 (24.4%) | 475 / 19,701 (2.4%) |
| 0.25 | 10,941 / 19,509 (56.1%) | 5,455 / 19,798 (27.6%) |
| 1 | 14,575 / 19,647 (74.2%) | 8,681 / 19,970 (43.5%) |

Each denominator counts polls in which both rules identify one leader. The 25% and 100% settings are hypothetical stress tests. No observed data here identify q. A group's shared order is redrawn for each replicate, so the simulations mix uncertainty about lower preferences with polling variation.

## Texas Senate

The [January Hobby School survey](https://www.uh.edu/hobby/primary2026/senate.pdf#page=10) asked about hypothetical runoffs. Among Hunt supporters, 48% chose Paxton, 35% Cornyn and 17% were undecided. Among Cornyn supporters the Paxton–Hunt split was 44–43. Among Paxton supporters the Cornyn–Hunt split was 39–46. I used ratios among decided respondents as proxies for second choices.

- January first choices in the poll were 31% Cornyn, 38% Paxton and 17% Hunt. The March first round put Cornyn ahead.
- Holding the March counts of those three fixed and using January's conditional splits gives **Paxton > Cornyn > Hunt**. Paxton beats Cornyn by 14,112 out of 2,082,196 modeled ballots (50.34%). The other five candidates' 84,714 votes are excluded from this comparison. They could reverse it.
- With all the undecided Hunt supporters assigned to Cornyn, Cornyn leads by 43,548. With all assigned to Paxton, Paxton leads by 56,156. Counts use nearest-integer rounding of the lexicographically first order within each group. The May variant uses 53–34 for Hunt supporters from the [later survey](https://www.uh.edu/news-events/stories/2026/may/05042026-texas-republican-runoff-hobby-survey.php) as a retrospective sensitivity check.
- In 20,000 March-based mock polls of 550, Cornyn led by plurality in 12,867. Paxton led by Kemeny in 10,982. The two rules disagreed in 4,055 of 19,334 polls with a sole leader under both.
- The actual runoff had 1,391,634 votes, down from 2,166,910. Paxton's 63.82% runoff share exceeds the 57.99% ceiling if all primary voters returned, Cornyn kept every first-choice supporter and no one new voted. The two rounds cannot identify individual transfers.

## How persistence changes the effect of smoothing

The mock March poll has seven response categories (six strict rankings plus one residual). On wave two, each of 550 respondents keeps their entire response with probability ρ and otherwise redraws from the same law. The marginal response distribution stays fixed. Over 20,000 paired polls per ρ, the unperturbed Kemeny leader changed in 49.48% of resolved pairs at ρ = 0 and 12.74% at ρ = 0.9. A redraw can return the same response.

The table measures recovery of the **unperturbed second sample's Kemeny leader** at total ε = 1. Only samples with a single true leader are eligible. A noisy tie counts as a miss.

| Treatment | ρ = 0 | ρ = 0.9 | ρ = 1 |
|---|---:|---:|---:|
| Release the second poll only | 91.67% | 91.59% | 92.04% |
| Release both, read the second | 83.92% | 83.77% | 84.14% |
| Smooth across rankings | 83.48% | 83.81% | 84.16% |
| Smooth across time | 78.52% | 86.64% | 87.70% |
| Smooth across both | 78.33% | 86.37% | 87.06% |

Compared with reading the second of two releases, time smoothing changes recovery by −5.40 percentage points at ρ = 0 (paired 95% Monte Carlo interval −5.93 to −4.87) and +2.87 at ρ = 0.9 (+2.47 to +3.27). If only the latest result matters, concentrating the budget on it did better at these settings. Intervals describe simulation error only, with no correction across the grid.

### Privacy model

One person contributes one category per wave. Replacing one person's whole record changes each wave's histogram by at most 2 in L1. Under ideal independent randomness, Laplace noise with scale 4/ε per bin gives ε/2 per wave, hence ε for the pair by sequential composition. The single-release comparator uses scale 2/ε on wave two. Each method is a separate counterfactual. Sharing noise draws across alternatives reduces simulation variance. **The fixed seeds, truth scores and joint comparisons here are for public synthetic experiments only. Never deploy these scripts on private records.**

On the six ranking nodes, adjacent transpositions form an undirected graph with unnormalized Laplacian L. The residual category is isolated. The ranking filter is (I + 0.5 L)⁻¹. The two-node time filter (I + L_time)⁻¹ gives (y₁ + 2y₂)/3 for wave two. All estimates are projected onto the nonnegative simplex of public mass 550, then the residual is excluded from ranking. These are post-processing operations on noisy counts. [Wang et al.](https://proceedings.mlr.press/v107/wang20a.html) motivated the smoothing experiment. Their work concerns gradient optimization. This experiment applies the idea to poll histograms.

## What can first-choice counts alone prove?

Let fᵢ count first choices among N complete ballots. Choose any target order π. Give each voter their reported favorite first, then follow π with that name omitted. For any pair i above j in π, exactly fⱼ voters reverse the pair. Thus all margins are N − 2fⱼ. If every name except the target leader has fewer than half the first choices, π wins uniquely. Conversely if j has at least half and is below someone, swapping j with its immediate predecessor cannot increase cost, ruling out a unique optimum at π.

For each attainable π the largest possible full-order add/remove uniqueness radius over completions is N − 2 max fⱼ over nonleaders. Every adjacent swap bounds the radius from above by the corresponding margin, and the construction simultaneously attains the bounds. Each edit moves a pair margin by at most one. This measures full-order stability, not the cost of changing the leader. The proof is elementary and makes no novelty claim.

All ballot labels are retained for these bounds, including withdrawals or disqualifications still listed in returns. All 5,040 South Carolina governor orders and all 40,320 Texas Senate orders are attainable. The North Carolina and Kentucky Senate majorities force Whatley and Barr to lead, respectively. The CSV checks one order per attainable leader, not every permutation. Where a runoff exists, results.json also gives the possible counts preferring the original runner-up B over A under a returning subset with fixed preferences. The interval runs from max(f_B, runoff_B) to N − max(f_A, runoff_A). Arbitrary abstention makes each integer in the interval attainable. The order certificates use first choices alone.

## Reproduction and scope

Run from the repository root with Python 3.12 and NumPy 2.3.5. The experiment imports the repository's existing subset solver. No network, credentials, external data or changes to the core package are needed.

```sh
python -m pip install numpy==2.3.5
cd experiments/gop_primary_2026
python simulate.py
python smoothing.py
python verify.py
```

- [Inputs and source links](inputs.json) contain seven complete primary tallies and six poll questions plus one March benchmark. These are selected races, not a representative sample. Counts follow the order of names. Runoff counts correspond to the first two names in that same order.
- [Poll results](poll_results.csv) cover 31 scenarios with 20,000 samples each. Poll percentages apply to the first listed names in each race. The residual covers other candidates and undecided responses. Each sample uses the published nominal size and independent multinomial draws. This omits weighting, cross-question dependence, turnout selection, measurement error, pollster effects and uncertainty in the inputs. Georgia questions are simulated separately. The estimates describe model behavior, not election probabilities.
- Plurality counts first choices. Instant runoff removes all tied last names together, declaring a tie if all remaining counts are equal, following [Ravi Charan's separate notebook](https://github.com/rcharan/ranked-choice-voting/blob/79afd1471b0e103e749464aed659fb0b538dee38/ranked-choice-voting.ipynb). This is a counterfactual voting rule. Kemeny minimizes total pairwise disagreement. Multiple minimizing orders with the same first name have a single leader. The minority column counts unique optimal orders with fewer than half the modeled ballots exactly matching them.
- [Results](results.json) store counts by name, with unresolved tops last. The margin array gives percentiles 2.5, 50 and 97.5 for the first listed name against the second, in percentage points. In poll_results.csv, joint rates and audit counts repeat across candidate rows. Count each wave/model once. fair, shared and bloc mean q = 0, 0.25 and 1. survey, split, allC, allP and later refer to the Texas proxy variants. [Texas counts](texas.csv) follow CPH, CHP, PCH, PHC, HCP, HPC.
- [Order certificates](order_certificates.csv), [panel transitions](panel.csv) and [smoothing results](smoothing.csv) give the full numerical checks. Differences are in percentage points. Paired intervals use the sample standard error of the difference of success indicators times 1.96.
- Fast enumeration uses pairwise signed margins and all orders for up to five candidates. The subset solver checks 43,016 polls, including every Texas survey-model replicate in January and March. The verifier checks all 461 three-name profiles with one to five ballots and 300 additional four- and five-name profiles. The simulations use seed 20261231. All public data URLs and the pinned solver version appear in inputs.json.
