# Independent audit checklist

The unit of review is the directory containing this file. Record the commit SHA, compiler and package versions. Read [the model and proof](docs/recovery.md) before comparing any numbers. All inputs are synthetic.

## Reproduction

Run from this directory in a clean checkout with the [listed dependencies](requirements.txt) and GCC installed. Inspect the scripts first.

```sh
git rev-parse HEAD
python3 --version
g++ --version
python3 -m pip show numpy scipy
python3 validate.py
bash reproduce.sh
git diff -- results/
```

The 26 tests include small exhaustive cases and LP checks. Investigate any changed integer coefficients or counts. Compare floating-point values with tolerances and record platform differences. The two reported pointwise interval misses are preserved in the original CSVs, with separate reruns.

## Try to falsify these claims

1. **Privacy and sharpness.** Check sensitivity against insertions and deletions including total changes. Test an exact threshold tie, an all-tied family, and a designated optimum versus any optimum. Recompute the two-database minimax error by LP for odd and even distances. Look for invalid generalizations from two databases to a whole domain.
2. **Graph.** Verify covers by inversion-set inclusion. Enumerate every active set on the hexagon and check [landmark separation](docs/landmarks.md). Look for paths that leave and re-enter the low region or use repeated vertices. Test the role of the diagonal in merge-height equality.
3. **Counting.** Compare the [rank transfer](all_ideals.cpp) with [deletion](polynomial.py) on every uniform and 6-to-1 coefficient. Check the packing base and the use of induced order rather than induced cover edges. Verify 29,126,211,377 ideals before deleting endpoints. Independently recompute mixed volumes 2,608 and 2,609. The mixed coefficient calculation has only one full implementation here.
4. **Target changes.** Confirm the S4 projected family misses all global optima. Check 1,288 distinct projected ideals on S8. Reconstruct the S5 mixed loss spectrum and evaluate joint success at total budgets 1 and 6. Check grouped Gumbel logits for multiplicity. Do not infer a sampler for individual S5 ideals from the grouped simulation.
5. **Dependence.** For [reuse](docs/reuse.md) derive the signed sum and difference distributions without assuming independence of the original scores. For [sampling](docs/sampling.md) compare small multinomial enumerations to the convolution, including ties and zero cell probabilities. Check that the joint event is integrated before averaging. Stress-test underflow and the large-family bracket.
6. **Statistics.** Recompute pointwise Clopper–Pearson intervals from counts and distinguish them from simultaneous checks. Repeat outliers with new seeds. Distinguish proved probability identities, approximate numerical evaluations, Monte Carlo evidence and any empirical extrapolation.

For each issue provide a file and line, a minimal counterexample or independent calculation, the affected claims and a suggested correction. State which code actually ran. Flag unsupported claims of generality or novelty separately.
