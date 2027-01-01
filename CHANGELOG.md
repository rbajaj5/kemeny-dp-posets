# Changelog

## Unreleased

- Added an [Echo and ErnosPlain review](echo-review/README.md) with
  reproducible archive counts, a Lean receipt comparison and a Linux
  test of UTF-8 string length.
- Audited the residual-clause trace in Lean. Proved exactly what its
  table records, why candidate verification needs additional inputs
  and how much fuel the concrete constructor charges.
  See the [proof and replay](notes/RESIDUAL_CLAUSE_AUDIT.md).
- Added exact shortest addition path and endpoint counts for unanimous
  profiles, checked against subset DP through six candidates.
- Formalized the Kemeny counterexample for every positive k in Lean
  4.35.0 with zero axiom dependencies. The proof checks the exact clause
  list and rules out a polynomial bound on the released sweep counter.
- Recovered NatPrelude.lean from three copies in the PolySatElim v0.3.0
  Zenodo trace. Added hash verification, a Lean axiom audit and five export checks.
- Characterized when a ranking needs a strict majority to win and proved
  a sharp size bound for counterexamples at a prescribed deficit and radius.
- Added subset DP and stability certificates for integer ballot counts.
- Added exact bounds for panels with limited independence and a reproducible
  simulation using multinomial counts.

## 0.18.0 - 2026-12-30

- Proved exactly two changes of order for the fair-start first-loss
  probabilities at every integer radius of at least two. The uniform
  argument applies from radius 821.
- Added reproducible interval checks and finite comparisons for radii
  31 through 820, completing the earlier certificates through 30.

## 0.17.0 - 2026-12-30

- Proved that the fair-start first-loss probabilities cross exactly
  twice for all sufficiently large radii. Derived the asymptotic
  location of the first change and proved uniqueness of the late one.
- Extended the exact certificates through radius 30. The threshold
  in the large-radius proof remains unspecified.

## 0.16.0 - 2026-12-30

- Proved that the fair-start first-loss probabilities change order at
  least twice at every radius of two or more. Radius one has no reversal.
- Added a terminating verifier for the last change at any positive
  integer radius, certified the values through 20 and proved the
  large-radius growth law including its constant term.

## 0.15.0 - 2026-12-30

- Proved that turn 320 is the final change of order for the radius-two
  first-loss game with a fair start. Added a reproducible finite
  certificate, a uniform tail estimate and exact tests of the comparison.

## 0.14.0 - 2026-12-30

- Compared the first-loss probabilities under Bajaj and Kjos-Hanssen
  switching for every fixed positive radius and each starting convention.
- Certified the finite cases by integer bounds, including both changes
  of ordering through 8,192 turns in the radius-two example. Added exact
  tests of both martingales and the finite certificate.

## 0.13.0 - 2026-12-30

- Added signed heights for a fixed ranking, shortest loss paths, exact
  path counts and a Hasse diagram of the five-ballot example.
- Added first-loss distributions under switching turns and checked the
  stopping game against backward induction.
- Compute upper-set probabilities and Möbius inversion on lower ideals
  by sweeping Hasse covers. Arbitrary state sets retain direct comparison.
- A one-candidate election has no possible loss. Both radius methods
  now raise `ValueError` there. The ranking sensitivity bound stays zero.

## 0.12.0 - 2026-12-30

- Derived parity-dependent convergence rates for Bajaj and Kjos-Hanssen
  turns, including the first logarithmic corrections and fixed-role cases.
- Compared both laws through 4,097 turns. Checked the numerical recursion
  against exact fractions for all six rule and role combinations through
  20 turns.
- Fixed GitHub math rendering in the paper and notes. The long-game gap
  probabilities and moments now appear in a Markdown table.

## 0.11.0 - 2026-12-30

- Added Bjørn Kjos-Hanssen's count-dependent turn rule and a solver for
  games where players learn control one move at a time.
- Compared both fixed bit assignments and a single fair assignment.
  Recorded exact loss probabilities and expected scores alongside
  Bajaj's rule and independent fair turns.
- Derived the long-game limit from the waiting times between ones.

## 0.10.0 - 2026-12-30

- Derived the exact smooth sensitivity of the scalar Kemeny score from one
  maximizing neighbor. Replaced the search over profiles with this formula.
- Added an adjacent-swap algorithm for one-ballot changes and their witnesses
  that avoids the all-pairs ranking distance table.
- Added replayable adversarial ballot games with restricted menus, fair
  random turns and exact rational payoffs. Proved the alternating score
  formula and a turn-count criterion for loss of a unique ranking.
- Matched backward induction in 1,045 score checks and 1,260 checks of
  deterministic and fair-turn uniqueness. Compared three turn laws on a
  five-ballot example.
- Exported the stability certificate and solver. Reused pair counts across
  both subset passes and rejected ballots with no candidates.
- Fixed rounding of large integer radii and exponential weights, checked
  for finite privacy parameters and avoided overflow for tiny positive delta.
  Documented the exact score in simulation records.
- Reorganized the introduction around runnable examples and consolidated
  the research policy in RESEARCH_PHILOSOPHY.md.

## 0.9.0 - 2026-07-30

- Implemented independent columns uniform on the sphere via normalized
  Gaussian vectors, beside the existing binary-coin JL construction.
- Added Li's explicit fixed-vector and finite-family sufficient-dimension
  calculator with input validation and unit tests.
- Compared both constructions on all 7,140 unordered pairs of the 120
  five-candidate rankings at nine output dimensions with fixed seeds.
- Recorded that the explicit dimensions 1,476 and 5,025 exceed the exact
  ambient dimension 10 at `epsilon=0.4` and `delta=0.05`.
- Kept fixed-vector concentration, finite-family preservation, Kemeny argmin
  preservation, and differential privacy as separate claims.

## 0.8.1 - 2026-07-30

- Added a scoped assessment of Li and Xia's counterexample to the zero-mass
  conjecture, including an explicit distinction from the Bieberbach
  conjecture.
- Implemented the exact finite-stage identities `degree(H_j)=4^j`,
  `nu(q_j,0)=2^-j`, and normalized mass `(2^-j)^2 4^j=1`.
- Audited stages one through 20 with exact rational arithmetic; the
  mass-to-Lelong ratio reaches `2^20`.
- Kept the decreasing truncation, Monge-Ampere convergence, limiting Lelong
  number, and higher-dimensional construction labeled as source results, not
  computational verification.
- Connected only the proof discipline of nonreversible one-sided bounds to the
  existing strict Kemeny breakdown inequality.

## 0.8.0 - 2026-07-30

- Added exact grounded Button Game and ungrounded binary-protocol audits that
  separate state coverage from convention incompatibility.
- Proved and exhausted the two-convention fixed-decoder one-half bound and
  one-labeled-feedback recovery result.
- Added generic exact oracle trace metrics with explicit handling of unlabeled
  states, raw first-failure plies, and non-vacuous perfection.
- Added a memoized exact Chomp Grundy oracle, full-game simulation, and an
  exhaustive 923-state audit inside a six-by-six box.
- Verified the oracle policy on all 875 labeled winning states; recorded the
  largest-bite negative control's exact `2/175` sampled-state match rate.
- Added scoped source assessments for OvercookedV2, AlphaZero auxiliary
  supervision, and PIKS, without claiming RL reproduction or transporting an
  RKHS/PDE theorem.
- Tightened oracle-flag validation to reject integer lookalikes for booleans.

## 0.7.0 - 2026-07-30

- Added exact center-of-attention certificates, including the full minimizing
  input-center set and an unrestricted small-instance oracle.
- Proved and exhaustively checked the sharp factor-two input-center
  approximation in Kendall space.
- Added a linear-time exact two-ballot Kemeny shortcut and a polynomial-time
  Borda block estimator.
- Checked 8,581 center certificates, 612 ordered two-ballot profiles, and
  3,002 Borda profiles; recorded deterministic lexicographic non-neutrality
  instead of hiding it.
- Fixed validation so an invalid ballot in a discarded incomplete block is
  rejected before shuffling.
- Regenerated the sample-and-center experiment under the explicit new
  two-ballot selector.

## 0.6.0 - 2026-07-30

- Added an exact rational mass-transport computation of zero-plus Kemeny
  breakdown under standard half-`L1` total variation.
- Proved `b_TV >= mu/2`, the sufficient equality condition
  `mu <= 2p(sigma)`, and the conditional bridge
  `R=ceil(2n b_TV)`.
- Audited Goibert et al. (ICML 2023) and documented the factor-two mismatch
  between Equation (4) and Appendix C.2 without extending the correction claim
  beyond the strict-ranking zero-plus setting.
- Checked all 2,232 uniquely optimized three-candidate profiles through eight
  ballots and added a four-candidate example where `b_TV > mu/2`.
- Corrected the ICML paper's author names in the literature map.

## 0.5.0 - 2026-07-30

- Added an exact subset DP stratified by Kendall distance from the selected
  optimum.
- Added second-best score, exact uniqueness-radius, and constructive
  repeated-ballot witnesses without factorial enumeration.
- Proved the distance-stratified recurrence and its `O(m D 2^m)` running-time
  bound, with novelty explicitly unconfirmed.
- Matched the certificates against factorial enumeration on every one of the
  2,600 four-candidate, three-voter profiles.
- Exhausted 3,002 three-candidate profiles through size eight and recorded 84
  strict examples where a larger-gap, more distant competitor destabilizes
  faster than every second-best competitor.

## 0.4.1 - 2026-07-30

- Distinguished non-instrumental exploration from claim certification and
  added five concrete criteria for useful automated research increments.
- Updated the quiet-public-program core to include the exact Boolean, Y-circuit,
  and finite-poset hierarchy results.

## 0.4.0 - 2026-07-30

- Audited Bourgade and Huang's random-matrix characterization theorem using
  the full manuscript and supplied excerpts on Gronwall control, resolvent
  cancellation, exceptional events, and asymptotic branch selection.
- Added the exact upper-set probability hierarchy and finite-poset Möbius
  inversion for bounded random profiles.
- Reconstructed an exact rational law on all 84 profiles through three ballots
  with zero error.
- Added a three-voter example showing that first moments do not identify a
  profile law, while the full hierarchy separates the two laws.
- Kept the random-matrix beta parameter distinct from the smooth-sensitivity
  beta parameter and made no cross-domain theorem claim.

## 0.3.0 - 2026-07-30

- Proved the `n-2` radius bound for unique non-unanimous metric medians and
  the exact three-voter radius dichotomy.
- Exhausted all three-voter profiles through five candidates.
- Added exact exponential-mechanism distributions and exhaustive DP audits.
- Added pairwise sign embeddings and JL preservation experiments.
- Added an exact subset-DP Kemeny solver using `2^m` states.
- Added the price/time/size market-priority hardness encoding.
- Added structured single-peaked and unrestricted market experiments.
- Added finite-sample Bernoulli summaries and the public research policy.
- Added a triangular Hex/Y engine, the known majority reduction, and exhaustive
  certification through all 2,097,152 side-six colorings.
- Proved and tested the exact binary-winner smooth-sensitivity formula on the
  coloring Boolean lattice; added pivotality and biased-color simulations.
- Added a source-assessment boundary that uses the supplied TUFT manuscript
  only as a local-to-global heuristic.
- Derived the exact `choose(n+1,3)` majority-circuit size and added repeated
  same-input benchmarks against direct connectivity.
- Added a KAN/Hex assessment: no spline-model claim is made for a discrete
  combinatorial target without resource-controlled baselines.
- Added an AI-risk governance note separating scenario taxonomy, priority
  aggregation, empirical probability, and real-world deployment.
- Added a Jaffe-Liu picture-language transport audit for the Hasse, Hex, JL,
  market, topology, and governance simulations.

## 0.2.0 - 2026-07-29

- Added the co-authored formal research note.
- Added the center-of-attention sample-and-aggregate utility prototype.
- Corrected smooth-sensitivity calibration to
  `beta = epsilon / (2 log(2/delta))`.

## 0.1.0 - 2026-07-29

- Published the profile-poset implementation, exact sensitivity calculations,
  uniqueness-radius theorem, finite experiments, tests, and Hasse diagram.
