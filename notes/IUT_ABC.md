# What do five Kemeny ballots tell us about abc?

The [README example](../README.md#try-five-ballots) occurs for two different
primitive sums. Every prime casts the same ballot in the two sums, yet the
inequality with exponent 6/5 and constant 1 changes truth value. A second
encoding includes the missing size information and gives an equivalent
form of the abc conjecture.

**Scope.** The first calculation below tests a scalar model motivated by
IUT. The two integer calculations are independent of IUT. No step resolves
IUT III, Corollary 3.12, or proves the uniform bound required by abc.
The encodings are choices for this audit. No novelty claim is made.

[Reproduce the checks](#reproduce-the-checks) · [Review questions](#review-questions)
· [Exact output](../results/iut_abc.json)

## 1. The scalar comparison

**Source and assumptions.** [Mochizuki, IUT III, Corollary 3.12 and step (xi-f)](https://www.kurims.kyoto-u.ac.jp/~motizuki/Inter-universal%20Teichmuller%20Theory%20III.pdf)
compares the normalized log-volumes $`-|\log(q)|\le -|\log(\Theta)|`$.
[Scholze and Stix, Section 1.3, equations (1.4)–(1.6)](https://www.math.uni-bonn.de/people/scholze/WhyABCisStillaConjecture.pdf#page=4)
give a scalar approximation in (1.5). [Mochizuki's response, C13–C14](https://www.kurims.kyoto-u.ac.jp/~motizuki/Cmt2018-08.pdf#page=4)
disputes the simplifications and the treatment of the indeterminacies.

Take only the main terms of (1.5) after summing over places. Use free
parameters $`D,Q>0`$ in the roles of the logarithmic root discriminant
and $`\deg(q_E)/(2\ell)`$. For an odd prime $`\ell`$, set

```math
n=(\ell-1)/2,\qquad t_j=jD-j^2Q,\qquad 1\le j\le n.
```

We ask whether the rankings determine $`\overline t\ge -Q`$. Each index
ranks $`A=0`$, $`B=t_j`$ and $`C=-Q`$ in descending order. These are
synthetic numbers. We omit error terms and assume no curve realizes them.

**COMPUTATIONAL.** At $`\ell=7`$ and $`Q=12`$ the complete order
$`t_1>0>t_2>-Q>t_3`$ stays fixed through the equality case.

| D | Terms in index order | Mean | Comparison with −12 | Ballots |
|---:|---|---:|---|---|
| 21 | 9, −6, −45 | −14 | below | BAC, ABC, ACB |
| 22 | 10, −4, −42 | −12 | equal | BAC, ABC, ACB |
| 23 | 11, −2, −39 | −10 | above | BAC, ABC, ACB |

All three profiles have unique optimum ABC, cost 2 and radius 1. The loss
already occurs when passing to orders, before Kemeny aggregation.

### Large binary radii

**PROVED in the scalar model.** Drop the zero reference and compare only
$`t_j`$ with $`-Q`$. Even an arbitrarily large binary radius can occur on
both sides of the mean threshold.

Write $`u=D/Q`$ and $`f(s)=s-1/s`$. Index $`j`$ favors the term precisely
when $`u>f(j)`$. Summing the first powers and squares gives

```math
\frac{\overline t+Q}{Q}=\frac{n+1}{2}(u-T),\qquad
T=\frac{2n+1}{3}-\frac{2}{n+1}.
```

For $`n\ge3`$ let $`h=\lfloor 2n/3\rfloor`$. Since $`f`$ is increasing,

```math
f(h)\le f(2n/3) < T < f((2n+1)/3)\le f(h+1).
```

The two strict gaps, from left to right, are
$`(2n^2-n+9)/(6n(n+1))`$ and $`(n-1)/((n+1)(2n+1))`$.
Choose $`u`$ just below and just above $`T`$ inside this interval. Both
profiles have exactly the same $`h`$ favorable indices. The binary radius
is the majority margin $`2h-n`$, which grows as $`n/3`$. It is positive
for every prime $`\ell\ge7`$. The sweep over all integers $`n\ge3`$
also includes a tie at $`n=4`$, which would give composite $`\ell=9`$.

## 2. One vote per prime

Let $`a+b=c`$ with positive integers and $`\gcd(a,b)=1`$. Define
$`R=\mathrm{rad}(abc)`$, the product of the distinct prime divisors.
For each $`p\mid abc`$, rank the ratios

```math
A=a/b,\qquad B=b/c,\qquad C=c/a
```

by descending $`p`$-adic valuation with $`v_p(p)=1`$. Exactly one integer
is divisible by $`p`$. If its exponent is $`e>0`$, the score vector is
$`(e,0,-e)`$, $`(-e,e,0)`$ or $`(0,-e,e)`$ according as the integer is
$`a`$, $`b`$ or $`c`$. The order discards $`e`$.

**COMPUTATIONAL.** The prime labels as well as the multiset of votes agree.

| Term | 230 + 13 = 243 | 58,880 + 169 = 59,049 | Primes | Votes |
|---|---|---|---|---|
| a | $`2\cdot5\cdot23`$ | $`2^9\cdot5\cdot23`$ | 2, 5, 23 | 3 ABC |
| b | $`13`$ | $`13^2`$ | 13 | 1 BCA |
| c | $`3^5`$ | $`3^{10}`$ | 3 | 1 CAB |

ABC wins with cost 4 and radius 2. Adding two BCA ballots ties ABC and
BCA at cost 8. The [seven shortest addition paths](HASSE_PATHS.md) reach
five tied profiles. These are formal ballot edits. Intermediate profiles
need not correspond to primitive sums.

Both radicals are 8,970. The exact comparison is

```math
243^5 < 8970^6 < 59049^5.
```

This refutes a decision rule based solely on the prime-labeled orders for
$`c\le R^{6/5}`$. The abc conjecture allows an arbitrary uniform constant
depending on the exponent.

### Which power maps preserve the profile?

**PROVED.** For an integer $`m\ge2`$, the sum
$`(c^m-b^m)+b^m=c^m`$ retains every original prime ballot and introduces
no new ballot exactly when $`m=2`$ and $`b+c`$ is a power of two.

**Proof.** Coprimality persists. The primes of $`b,c`$ keep their votes,
and $`a=c-b`$ divides $`c^m-b^m`$. Any added prime therefore votes ABC.

* If $`m=2`$, the first entry is $`a(c+b)`$. Since
  $`\gcd(c+b,a)=\gcd(2,a)`$ and $`\gcd(c+b,bc)=1`$, exactly the odd
  prime divisors of $`c+b`$ add a ballot each. Here $`243+13=256`$, so
  $`230\cdot256=58880`$.
* If an odd prime $`r`$ divides $`m`$, the integer
  $`S=(c^r-b^r)/(c-b)`$ divides $`c^m-b^m`$. Its geometric sum has
  $`r`$ positive terms, at least one exceeding 1, so $`S>r`$.
  It is coprime to $`bc`$. Modulo $`a`$ it equals $`rb^{r-1}`$, so only
  $`r`$ can divide both $`S`$ and $`a`$. If $`r\mid a`$, expansion of
  $`(b+a)^r`$ gives $`S\equiv rb^{r-1}\pmod{r^2}`$, hence $`v_r(S)=1`$.
  There must be a prime outside $`abc`$.
* Otherwise $`4\mid m`$ and $`c^2+b^2`$ divides $`c^m-b^m`$. This factor
  exceeds 2 and is indivisible by 4, so has an odd prime divisor. Every
  such prime is coprime to $`bc`$ and cannot divide $`a`$, since
  $`c^2+b^2\equiv2b^2\pmod a`$.

**KNOWN comparison.** [Zsigmondy's primitive divisor theorem (1892)](https://doi.org/10.1007/BF01692444)
asks for a prime absent at *all* earlier exponents. Here absence at exponent
one suffices. For instance $`2^6-1=63`$ has no primitive prime at exponent
six, yet both 3 and 7 are new relative to $`2-1`$.

## 3. A prime-power-sensitive radius

**PROVED.** First allow arbitrary nonnegative integer counts $`x,y,z`$
of ABC, BCA, CAB respectively. Let $`H`$ be the [signed height](HASSE_PATHS.md#a-signed-height-for-a-fixed-ranking)
of **CAB**, even when it loses. Set $`[s]_+=\max(0,s)`$ and
$`\rho_C=[H]_+`$. This is the uniqueness radius of CAB when it wins alone
and zero otherwise, including the empty profile. The solver's global
radius may be positive when a different ranking wins.

The cost of CAB is $`2(x+y)`$. Subtracting it from each rival cost gives

| Rival | Kendall distance from CAB | Cost gap |
|---|---:|---|
| ABC | 2 | $`2(z-x)`$ |
| BCA | 2 | $`2(z-y)`$ |
| ACB | 1 | $`z+y-x`$ |
| CBA | 1 | $`z+x-y`$ |
| BAC | 3 | $`3z-x-y`$ |

Each gap divided by distance is at least $`z-\max(x,y)`$. One of ABC
and BCA attains equality, even for negative heights. This value is an
integer, so taking ceilings and minimizing gives

```math
H=z-\max(x,y),\qquad
[\rho_C-\min(x,y)]_+=[z-x-y]_+.
```

### Recovering the logarithmic excess

Switch to a second profile for the same primitive sum. These counts use
size information unavailable in Section 2. For integer precision $`k\ge1`$ take

```math
x=\lfloor k\log_2\mathrm{rad}(a)\rfloor,\quad
y=\lfloor k\log_2\mathrm{rad}(b)\rfloor,\quad
z=\lfloor k\log_2(c/\mathrm{rad}(c))\rfloor .
```

**PROVED.** Write $`L=\log_2(c/R)`$. Pairwise coprimality factors $`R`$
into the three individual radicals. Therefore $`(z-x-y)-kL`$ equals the
first two discarded fractional parts minus the third, in $`(-1,2)`$.
The positive part is 1-Lipschitz, so

```math
\left|\frac{[\rho_C-\min(x,y)]_+}{k}-[L]_+\right| < \frac{2}{k}.
```

**COMPUTATIONAL.** At $`k=16`$ the solver gives the following values.
Integer bit lengths compute the floors exactly.

| c | (x, y, z) | Signed height of CAB | Radius of CAB | Corrected radius divided by 16 |
|---:|---|---:|---:|---:|
| 243 | (125, 59, 101) | −24 | 0 | 0 |
| 59,049 | (125, 59, 228) | 103 | 103 | 44/16 |

### The uniform bound

**CONJECTURE / OPEN.** Fix $`k=1`$. For every $`\varepsilon>0`$, is
there a finite $`B_\varepsilon\ge0`$ such that all primitive positive sums satisfy

```math
\rho_C\le\min(x,y)+\varepsilon\log_2 R+B_\varepsilon\ ?
```

**PROVED equivalence.** This is exactly the quantifier structure of
[abc in logarithmic form, Ellenberg, Conjecture 1](https://people.math.wisc.edu/~ellenberg/CongruenceABC.pdf#page=1),
using positive summands here. Let $`E=[\rho_C-\min(x,y)]_+`$.

* If $`c\le K_\varepsilon R^{1+\varepsilon}`$, then
  $`E\le[L]_++2\le\varepsilon\log_2 R+\log_2\max(1,K_\varepsilon)+2`$.
  Take $`B_\varepsilon=\log_2\max(1,K_\varepsilon)+2`$.
* Conversely, the proposed bound gives $`E\le\varepsilon\log_2 R+B_\varepsilon`$.
  Then $`L\le E+2`$, so $`K_\varepsilon=2^{B_\varepsilon+2}`$ works.

The height calculation recovers the target quantity from data that already
include the repeated prime factors of $`c`$. It supplies no independent
uniform estimate. The IUT example is not an assumption in this equivalence.

## Reproduce the checks

Run from the repository root with Python 3.10 or later. No network or
external packages are needed.

```bash
python scripts/run_iut_abc_audit.py --check
python -m unittest discover -s tests -p test_iut_abc.py -v
```

The [script](../scripts/run_iut_abc_audit.py) compares a fresh calculation
with the [committed JSON](../results/iut_abc.json). Omit `--check` to
regenerate it. The [tests](../tests/test_iut_abc.py) count inversions
directly, compare signed heights with subset DP, and check the rounding
error by integer powers. They cover 2,197 cyclic count vectors (one empty),
12,231 square lifts with $`c\le200`$, and 707 power lifts with
$`c\le18`$ and $`2\le m\le8`$. These are finite checks of the proofs above.

## Review questions

1. Which information is discarded in moving from (1.5) to the synthetic
   scalar comparison, and again in replacing the terms by orders?
2. Can the two prime-labeled profiles be distinguished without reintroducing
   exponents? Check the power-map criterion separately from the example.
3. Do all five cost gaps give the stated signed height even at ties and
   negative values? What goes wrong if the global radius replaces the
   CAB-specific radius?
4. Check the correction by the smaller count, the signs of the three
   fractional parts and both constants. Identify any step that would
   actually establish the open estimate.
