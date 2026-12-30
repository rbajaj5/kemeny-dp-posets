# Result and Provenance Ledger

This ledger records what the repository claims and what it does not claim.
Version labels identify the first public repository increment containing each
item. Git history supplies the exact timestamps.

| ID | Statement or artifact | Status | First version | Closest comparison |
|---|---|---|---|---|
| P1 | Profile multiset covers equal unbounded-DP add/remove adjacency; Hasse distance is `L1`. | PROVED | 0.1.0 | Standard multiset-poset and DP adjacency definitions. |
| P2 | Exact local-sensitivity formulas for scalar optimal Kemeny cost. | PROVED | 0.1.0 | Nissim-Raskhodnikova-Smith smooth sensitivity; private rank aggregation literature. |
| P3 | Exact distance to loss of a unique Kemeny optimum is the minimum ceiling of gap divided by Kendall distance. | PROVED; NOVELTY UNCONFIRMED | 0.1.0 | Goibert et al. breakdown functions for ranking medians. |
| P4 | `D exp(-beta max(R-1,0))` is a smooth upper bound for deterministic Kemeny selection. | PROVED; MECHANISM INCOMPLETE | 0.1.0 | General smooth-bound framework of Nissim et al. |
| P5 | A unique non-unanimous `n`-record metric median has radius at most `n-2`; at three records the radius is one, while unanimity gives radius three. | PROVED; NOVELTY UNCONFIRMED | 0.3.0 | General metric-median robustness and breakdown literature. |
| P6 | Exact Kemeny composition of price, time, and size priority rankings is NP-hard. | PROVED BY ENCODING | 0.3.0 | Peters's three-voter hardness theorem. |
| P7 | For a nonconstant total binary query on a Hamming graph, exact smooth sensitivity is `exp(-beta max(R-1,0))`, where `R` is distance to the opposite output. | PROVED; GENERAL BOOLEAN-FUNCTION SPECIALIZATION | 0.3.0 | Direct specialization of Nissim-Raskhodnikova-Smith smooth sensitivity. |
| P8 | The recursive Y reduction is a monotone ternary-majority circuit of depth `n-1` and size `choose(n+1,3)`. | PROVED COROLLARY OF KNOWN REDUCTION | 0.3.0 | Karlin-Peres majority reduction. |
| P9 | The full upper-set probability hierarchy on a bounded finite profile poset uniquely determines the random-profile law. | PROVED; STANDARD SPECIALIZATION | 0.4.0 | Finite-poset zeta transform and Möbius inversion. |
| P10 | A subset DP stratified by Kendall distance computes the exact second-best score, uniqueness radius, and a constructive destabilizing competitor in `O(m D 2^m)` time. | PROVED; NOVELTY UNCONFIRMED | 0.5.0 | Exact and parameterized Kemeny dynamic programming. |
| P11 | Under standard half-`L1` TV, zero-plus Kemeny breakdown is an exact finite mass-transport problem, is at least `mu/2`, and equals `mu/2` under the sufficient condition `mu <= 2p(sigma)`; then `R=ceil(2n b_TV)`. | PROVED SPECIALIZATION; NOVELTY UNCONFIRMED | 0.6.0 | Goibert et al. Theorems 3.1-3.2, with an explicit factor-two normalization audit. |
| P12 | An input-restricted center containing a target number of metric points has optimum radius between one and two times the unrestricted optimum; the factor two is sharp in Kendall space. | PROVED; STANDARD METRIC LEMMA | 0.7.0 | Nissim-Raskhodnikova-Smith center-of-attention construction. |
| P13 | Returning either input ballot is an exact two-ballot Kemeny solution by triangle inequality. | PROVED; STANDARD METRIC FACT | 0.7.0 | Metric 1-median and Kemeny aggregation basics. |
| P14 | In the two-convention ungrounded binary protocol game, paired accuracy is one, crossed accuracy is zero, every fixed decoder averages one half, and one labeled interaction identifies the convention. | PROVED FINITE TOY MODEL; NO KEMENY/DP CLAIM | 0.8.0 | OvercookedV2 grounded communication and test-time protocol motivation. |
| P15 | Scalar smooth sensitivity equals the larger of local sensitivity and `D exp(-beta)` for unrestricted add/remove adjacency. | PROVED | 0.10.0 | Nissim et al. smooth sensitivity and the reversal identity in [Proposition 5.1](paper/PAPER.md#7-exact-scalar-smooth-sensitivity). |
| P16 | With unrestricted alternating additions, Max starts with a worst addition and can reverse each subsequent Min move to attain the score value. | PROVED, NOVELTY UNCONFIRMED | 0.10.0 | [Alternation and sequential voting](notes/LITERATURE.md#alternation-and-sequential-voting). |
| P17 | The terminal loss of a unique incumbent under optimal unrestricted play occurs exactly when Max's excess turn count reaches the initial radius. This holds for each realized schedule. | PROVED, NOVELTY UNCONFIRMED | 0.10.0 | [Game proof](notes/ADVERSARIAL_BALLOTS.md#protecting-a-unique-ranking) using P3. |
| P18 | With Kjos-Hanssen switching and all ballots legal, the terminal loss probability tends to one half for fixed positive radius, under either assignment. | PROVED, NOVELTY UNCONFIRMED | 0.11.0 | [Independent waiting times and central limit theorem](notes/ADVERSARIAL_BALLOTS.md#long-games), applied to P17. |
| P19 | With fair role assignment and fixed radius, the terminal shortfall has common leading coefficient determined by parity. The relative logarithmic coefficients are one for Bajaj and two for Kjos-Hanssen. | PROVED, NOVELTY UNCONFIRMED | 0.12.0 | [Rate comparison](notes/CONVERGENCE_RATES.md) using P17, alternating runs and gap generating functions. |
| P20 | For a fixed ranking, the signed height gives both loss and recovery distances. Shortest edits generate a lower ideal. The first-loss game reduces to the first passage of the turn balance. | PROVED, NOVELTY UNCONFIRMED | 0.13.0 | [Hasse paths](notes/HASSE_PATHS.md) extending P3 and P17. |
| P21 | Under both rules, first-loss survival with a fair start decays at the inverse square root rate. Bajaj has the smaller leading constant at radius one, Kjos-Hanssen at every larger fixed radius. | PROVED WITH FINITE COMPUTATION, NOVELTY UNCONFIRMED | 0.14.0 | [First passage](notes/FIRST_PASSAGE.md) uses P20, a fair-walk coupling, stopped martingales and C19. |
| P22 | At radius two under a fair start, the cumulative first-loss probabilities change order only at turns 14 and 320. | PROVED WITH FINITE COMPUTATION, NOVELTY UNCONFIRMED | 0.15.0 | [Uniform comparison](notes/LAST_CROSSOVER.md) using the stopped martingales from P21 and C20. |
| P23 | At every radius of at least two, the fair cumulative first-loss probabilities change order at least twice. The last change is computable at every radius. | PROVED WITH FINITE COMPUTATION, NOVELTY UNCONFIRMED | 0.16.0 | [Weighted comparison](notes/CROSSOVER_EXISTENCE.md) and [uniform tail test](notes/RADIUS_CROSSOVERS.md) using P21, P22 and C21. |
| P24 | The last crossover grows as three times the cube of the radius times its natural logarithm, with a log-log correction and an explicit constant. | PROVED, NOVELTY UNCONFIRMED | 0.16.0 | [Uniform first-hit expansion](notes/CROSSOVER_ASYMPTOTICS.md) using P19, P21 and the finite-time identity in P22. |
| P25 | For all sufficiently large radii the fair-start cumulative first-loss probabilities reverse order exactly twice. The first change is asymptotic to the radius, with a Lambert W correction. The proof does not give the threshold. | PROVED, NOVELTY UNCONFIRMED | 0.17.0 | [Early](notes/CROSSOVER_EARLY.md), [middle](notes/TWO_CROSSOVERS.md) and [late](notes/CROSSOVER_LATE.md) comparisons using P19 and P21–P24. |
| K1 | The three-cell majority reduction preserves the unique Y-game winner. | KNOWN; IMPLEMENTED | 0.3.0 | Karlin and Peres, *Game Theory, Alive*. |
| K2 | In finite Chomp, Sprague-Grundy recursion labels a winning move exactly by transition to Grundy zero. | KNOWN; IMPLEMENTED | 0.8.0 | Standard Sprague-Grundy theory; Kong-Ram-Yu oracle evaluation. |
| K3 | In Li-Xia's finite stages, `degree(H_j)=4^j`, scale `2^-j`, normalized two-dimensional Monge-Ampere mass one, and Lelong number `2^-j`. | KNOWN SOURCE FORMULAS; IMPLEMENTED | 0.8.1 | Li-Xia Proposition 3.2. |
| K4 | Binary-coin and independent-column spherical projections satisfy Li's explicit fixed-vector JL sufficient-dimension bound; a finite-family bound follows by union bound. | KNOWN SOURCE THEOREM; IMPLEMENTED | 0.9.0 | Li Propositions 8 and 24. |
| K5 | Exact zeta and Möbius transforms on profile lower ideals take one arithmetic operation per cover. | KNOWN, IMPLEMENTED | 0.13.0 | [Kaski, Kohonen and Westerbäck](https://arxiv.org/abs/1603.03889) and the [coordinate sweep](src/kemeny_dp/law_hierarchy.py). |
| C1 | Exact atlases through five candidates and three voters. | COMPUTATIONAL | 0.3.0 | Exhaustive verification of P5. |
| C2 | JL preservation, sample-and-center, and exponential-mechanism experiments. | COMPUTATIONAL | 0.3.0 | Dwork survey, NRS07, and Blocki et al. |
| C3 | Structured versus unrestricted synthetic market-priority experiments. | COMPUTATIONAL; NO ECONOMIC EQUILIBRIUM CLAIM | 0.3.0 | Carroll's multiple-proposal open direction; market-design literature. |
| C4 | Unique Y winner and majority-reduction invariance on every triangular board through side six; exact radii through side five. | COMPUTATIONAL | 0.3.0 | Finite exhaustive check of K1 and P7. |
| C5 | Repeated same-input timing comparison of direct Y connectivity and the exact majority circuit. | COMPUTATIONAL; MACHINE-DEPENDENT | 0.3.0 | Hou et al. fair-evaluation recommendations. |
| C6 | Exact rational-law reconstruction on all 84 profiles through three ballots; a pair of distinct three-voter laws with equal first moments is separated by the full hierarchy. | EXACT COMPUTATIONAL | 0.4.0 | Finite check of P9 and low-order non-identification. |
| C7 | Distance-stratified certificates match factorial enumeration on all 2,600 four-candidate, three-voter profiles; among 3,002 three-candidate profiles through size eight, 84 have a larger-gap competitor that destabilizes faster than every second-best competitor. | EXACT COMPUTATIONAL | 0.5.0 | Finite audit of P3 and P10. |
| C8 | Exact TV computations on all 2,232 uniquely optimized three-candidate profiles through size eight have zero cover-identity or half-margin-bound failures; a four-candidate profile witnesses strictness above `mu/2`. | EXACT COMPUTATIONAL | 0.6.0 | Finite audit of P11. |
| C9 | 8,581 center certificates have zero factor-two or minimizer-equivariance failures; 612 ordered two-ballot profiles have zero optimum failures; Borda's largest observed ratio on 3,002 profiles is `3/2`. | EXACT COMPUTATIONAL; NO PRIVACY CLAIM | 0.7.0 | Finite audit of P12-P13 and the known Borda approximation. |
| C10 | The ten-button grounded game has exact brittle self/cross-play accuracies one and one half; complete button coverage restores one; both binary conventions, all four fixed decoders, and all feedback cases verify P14. | EXACT COMPUTATIONAL; NO RL CLAIM | 0.8.0 | OvercookedV2 Button Game and benchmark diagnosis. |
| C11 | Exact Chomp evaluation covers 923 states in a six-by-six box, including 875 labeled winning states, plus 25 full-game starts; the oracle is exact everywhere and the largest-bite negative control matches `2/175` sampled labeled states. | EXACT COMPUTATIONAL; NO ALPHAZERO CLAIM | 0.8.0 | Kong-Ram-Yu trace and sampled-state oracle metrics. |
| C12 | Exact rational arithmetic verifies K3 through stage 20: mass remains one, Lelong numbers strictly decrease, and the mass-to-Lelong ratio reaches `2^20`. | EXACT ARITHMETIC AUDIT; NO ANALYTIC-LIMIT CLAIM | 0.8.1 | Finite-stage mechanism in Li-Xia. |
| C13 | Matched seeded trials compare binary-coin and spherical-column projections on all 7,140 five-candidate ranking pairs; the explicit 1,476 fixed-vector and 5,025 all-pair sufficient dimensions exceed ambient dimension 10. | MONTE CARLO + EXACT BOUND EVALUATION; NO PRIVACY/ARGMIN CLAIM | 0.9.0 | Li Proposition 8 and finite-family union bound. |
| C14 | All 1,045 score, 630 deterministic loss and 630 fair-turn loss comparisons match full backward induction. | EXACT COMPUTATIONAL | 0.10.0 | [Recorded game audit](results/ballot_games.json) of P16 and P17. |
| C15 | For the five-ballot example and four turns, loss probabilities are 0, 1/6 and 5/16 under strict alternation, gradual switching and independent fair turns. | EXACT COMPUTATIONAL | 0.10.0 | [2014 switching rule](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness) and [2015 motivation](https://rabajaj.wordpress.com/2015/05/05/discrete-stochastic-processes-2-potential-theory/). The voting calculation is derived here. |
| C16 | Under a fair assignment of Kjos-Hanssen's bits the four-turn loss probability on the five-ballot example is 247/1152. The three-turn expected cost starting with ABC is 33/8. | EXACT COMPUTATIONAL | 0.11.0 | [Kjos-Hanssen's switching rule](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness#191373) and [game audit](results/ballot_games.json). |
| C17 | Radius-two loss probabilities and normalized corrections at ten horizons through 4,097 turns, with 120 checks against exact fractions. | COMPUTATIONAL, BINARY64 | 0.12.0 | [Forward recursion](scripts/run_convergence.py) and [outputs](results/convergence.json) for P19. |
| C18 | The five-ballot example has seven shortest addition paths to five endpoints, or 14 paths to nine endpoints with removals. Kjos-Hanssen switching gives first loss by turn four with probability 31/128 under a fair draw. | EXACT COMPUTATIONAL | 0.13.0 | [Graph and stopping checks](results/hasse_paths.json) for P20. |
| C19 | Integer enclosures separate the survival coefficients for radii 1 through 15. The fair radius-two cumulative loss probabilities switch order on turns 14 and 320 through turn 8,192. | CERTIFIED COMPUTATIONAL | 0.14.0 | [Integer propagation and tail bounds](scripts/run_first_passage.py) and [intervals](results/first_passage.json). |
| C20 | Integer intervals certify all signs through 32,768 and bound the constants for the uniform tail estimate in P22. | CERTIFIED COMPUTATIONAL | 0.15.0 | [Verifier](scripts/prove_last_crossover.py) and [certificate](results/last_crossover.json). |
| C21 | Radius one has no crossover. Radii 2 through 20 have exactly two. Bajaj leads at an intermediate turn for each radius from 2 through 255. | CERTIFIED COMPUTATIONAL | 0.16.0 | [Verifier](scripts/radius_crossovers.py), [certificates](results/radius_crossovers.json) and [finite witnesses](scripts/crossover_witnesses.py) for P23. |
| C22 | Radii 21 through 30 each have exactly two reversals. The universal count for all radii at least two remains open. | CERTIFIED COMPUTATIONAL | 0.17.0 | [Further certificates](results/radius_crossovers.json) using P23, independently of the threshold in P25. |
| A1 | Kemeny aggregation could combine stakeholder rankings of high-level risk-mitigation priorities. | OPEN APPLICATION; NO PROBABILITY OR POLICY CLAIM | 0.3.0 | Critch-Tsimerman scenario taxonomy; social-choice caveats. |
| A2 | Language/reality/simulation ledger for every cross-domain diagram. | METHODOLOGICAL AUDIT; NO NEW DOMAIN THEOREM | 0.3.0 | Jaffe-Liu picture-language program. |
| A3 | Loop-equation proof audit separating identities, error control, and branch selection; no random-matrix theorem is transported to Kemeny or privacy. | METHODOLOGICAL AUDIT | 0.4.0 | Bourgade-Huang characterization theorems. |
| A4 | Exploratory work may precede an application. Claims require definitions, sources, evidence, and status labels. | RESEARCH POLICY | 0.4.1 | [Exploration and evidence](RESEARCH_PHILOSOPHY.md#exploration-and-evidence). |
| A5 | State coverage, convention compatibility, oracle consistency, and aggregate outcome are reported as distinct benchmark properties. | METHODOLOGICAL AUDIT | 0.8.0 | Gessler et al.; Kong, Ram, and Yu. |
| A6 | Value fit and structural residual should be measured separately, but PIKS's RKHS/PDE consistency theorem does not transfer to finite ranking transitivity. | METHODOLOGICAL AUDIT; NO TRANSPORTED THEOREM | 0.8.0 | Bona-Pellissier et al. |
| A7 | A one-sided lower bound from a coarse local invariant is not treated as reversible without additional structure; the Li-Xia theorem is recorded without transport to Kemeny or privacy. | METHODOLOGICAL AUDIT | 0.8.1 | Li-Xia zero-mass counterexample; strictness in P11. |
| A8 | Fixed-vector concentration, finite-family geometry preservation, Kemeny argmin preservation, and differential privacy are four distinct claims requiring separate assumptions. | METHODOLOGICAL AUDIT | 0.9.0 | Li; Blocki et al.; profile-level margin certificates. |

## Corrections

- Version 0.2.0 corrected the one-dimensional NRS Laplace calibration from
  `log(1/delta)` to `log(2/delta)`.
- Version 0.7.0 corrected block validation so invalid ballots cannot escape
  checking by landing in an incomplete discarded block.
- Version 0.8.0 tightened oracle-flag validation so integer `1` is not
  silently accepted as a Boolean annotation.
- Version 0.10.0 keeps radius ceilings and score differences in integer
  arithmetic before any floating-point conversion. The previous calculation
  could lose a one-vote gap above the binary64 precision limit.

## Authorship

The research note is authored by Ravi Andrew Bajaj and Alexander Burns.
OpenAI Codex supplied computational and editorial assistance and is not an
author.
