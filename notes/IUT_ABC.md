# What do five Kemeny ballots tell us about abc?

The [README example](../README.md#try-five-ballots) occurs for two primitive
sums. Even the **prime labels** agree, yet the inequality with exponent
6/5 and constant 1 changes truth value. With a different encoding we can
read off the logarithmic excess to within two votes.

| Claim under audit | Verdict and limit |
|---|---|
| Scalar comparison | The entire labeled order can stay fixed as the mean crosses the threshold. This is a statement about free scalar inputs only. |
| Two sums | The six costs, shortest paths and opposite inequalities reproduce exactly. |
| Power maps | The criterion holds for positive primitive sums and integer powers at least two. Restricting abc to any one such lift family still implies full abc. |
| Signed height | The identity holds for cyclic counts. A third term is needed for arbitrary ballots. |
| Uniform bound | Both implications hold. Section 4 derives a bound at every precision using an external arithmetic theorem. |

The uniform inequality was previously labeled open here. The December 2026
[Lean result and independent verification](https://math.mit.edu/~drew/abc/)
supply the required number theory. The Kemeny calculation alone gives an
equivalence. The scalar example has no role in that deduction and gives no
verdict on IUT III, Corollary 3.12. No priority claim is made.

[Reproduce the checks](#reproduce-the-checks) · [Exact output](../results/iut_abc.json)
· [Independent verifier](../scripts/independent_iut_abc.py)

## 1. The scalar comparison

**Source and assumptions.** [Mochizuki, IUT III, Corollary 3.12 and step (xi-f)](https://www.kurims.kyoto-u.ac.jp/~motizuki/Inter-universal%20Teichmuller%20Theory%20III.pdf)
compares the normalized log-volumes $`-|\log(q)|\le -|\log(\Theta)|`$.
[Scholze and Stix, Section 1.3, equations (1.4)–(1.6)](https://www.math.uni-bonn.de/people/scholze/WhyABCisStillaConjecture.pdf#page=4)
give a scalar approximation in (1.5). [Mochizuki's response, C13–C14](https://www.kurims.kyoto-u.ac.jp/~motizuki/Cmt2018-08.pdf#page=4)
objects in particular to the simplifications in their Section 2.2. Our
calculation only models part of (1.5). It does not model the
indeterminacies or compare arithmetic log-volumes across theaters.

Take only the main terms of (1.5) after summing over places. Use free
parameters $`D,Q>0`$ in the roles of the logarithmic root discriminant
and $`\deg(q_E)/(2\ell)`$. For an odd prime $`\ell`$, set

```math
n=(\ell-1)/2,\qquad t_j=jD-j^2Q,\qquad 1\le j\le n.
```

We ask whether the rankings determine $`\overline t\ge -Q`$. Each index
ranks $`A=0`$, $`B=t_j`$ and $`C=-Q`$ in descending order. These are
synthetic numbers. We omit error terms. No arithmetic realization is asserted.

**COMPUTATIONAL.** At $`\ell=7`$ and $`Q=12`$ the complete order
$`t_1>0>t_2>-Q>t_3`$ stays fixed through the equality case.

| D | Terms in index order | Mean | Comparison with −12 | Ballots |
|---:|---|---:|---|---|
| 21 | 9, −6, −45 | −14 | below | BAC, ABC, ACB |
| 22 | 10, −4, −42 | −12 | equal | BAC, ABC, ACB |
| 23 | 11, −2, −39 | −10 | above | BAC, ABC, ACB |

All three profiles have unique optimum ABC, cost 2 and radius 1. The loss
already occurs when passing to orders, before Kemeny aggregation.

### A fixed full order at every prime from seven onward

**PROVED in the scalar model.** Let $`u=D/Q`$ and $`f(s)=s-1/s`$.
Summing the first powers and squares gives

```math
\frac{\overline t+Q}{Q}=\frac{n+1}{2}(u-T),\qquad
T=\frac{2n+1}{3}-\frac{2}{n+1}.
```

For every prime $`\ell\ge7`$, take $`u=T-1/24,T,T+1/24`$. The
normalized mean displacements are $`-(n+1)/48,0,(n+1)/48`$, respectively.
**All** comparisons among the labeled terms and both references are
strict and unchanged, even though the displacement grows without bound.

**Proof.** Possible crossings occur at $`u=j`$ for zero, $`u=f(j)`$
for $`-Q`$, and $`u=i+j`$ for two different terms because
$`t_i-t_j=Q(i-j)(u-i-j)`$. Put $`h=\lfloor 2n/3\rfloor`$.
For $`n=3`$ the open interval around
$`T=11/6`$ is $`(3/2,2)`$, as in the table. For primes $`\ell\ge11`$,
we have $`n\ge5`$ and $`n`$ is 0 or 2
modulo 3. The interval is exactly $`(h,f(h+1))`$. Indeed, the endpoints
are crossings, and there are none between them since $`f`$ increases and
the other crossings are integers. To see the clearance, compute

```math
T-h=\begin{cases}
1/3-2/(n+1)&n\equiv0\pmod3,\\
2/3-2/(n+1)&n\equiv2\pmod3 .
\end{cases}
```

This lies in $`[1/21,2/3)`$ (the lower endpoint occurs at $`n=6`$).
Since $`h\ge3`$, the right gap exceeds $`3/4-2/3=1/12`$.

For these larger primes the ballots are $`h`$ BAC and $`n-h`$ ACB.
The pairwise margins along BAC are $`2h-n`$ for B over A and B over C,
and $`n`$ for A over C. All are positive. Each rival's cost gap is the
sum of margins for the pairs it reverses. Thus BAC wins at cost
$`2(n-h)`$ with radius $`2h-n`$. Swapping B and A attains the smallest
margin. At seven the winner is ABC with the same cost and radius formulas.
Dropping zero gives the same binary radius in both cases. It grows as
$`n/3`$.

The prime restriction matters to this statement. At $`\ell=5`$, $`T=1`$
is a zero crossing, and at $`\ell=3`$ the normalized displacement is
positive for every $`u>0`$. At composite $`\ell=9`$ the binary vote ties.
At $`\ell=21`$ the full order changes because $`n=10`$ and
$`f(7)-T=3/77 < 1/24`$, so the upper sample crosses $`-Q`$ at index 7.
None of these observations imposes arithmetic relations on $`D,Q`$.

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

In the order ABC, ACB, BAC, BCA, CAB, CBA the costs are 4, 7, 7, 8, 8, 11.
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

### Does restricting to powers help?

**PROVED.** Fix any one integer $`m\ge2`$. Suppose the abc inequality with
a uniform multiplier holds for every positive exponent increment on just
the triples $`(c^m-b^m,b^m,c^m)`$ coming from primitive sums. It follows
for every primitive sum. Indeed, writing $`R_m`$ for the lifted radical,

```math
\frac{R_m}{R}\le\frac{c^m-b^m}{c-b}\le m c^{m-1}.
```

Each new prime divides the geometric sum on the right. Applying the
hypothesis with increment $`\delta`$ yields

```math
c^{1-(m-1)\delta}\le K_\delta m^{1+\delta}R^{1+\delta}.
```

Take $`\delta=\varepsilon/(m+(m-1)\varepsilon)`$. The exponent on the
left is positive, and dividing exponents by it gives $`1+\varepsilon`$
on $`R`$. The converse is restriction. This reduction uses **all** lifts,
including those introducing primes. Rigidity alone gives no growing lower
bound on the size of a new prime. For instance, when $`b=1`$ and
$`c=3\cdot2^r-1`$ with $`r\ge1`$, the square lift adds only 3.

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

### Extension to all six orders

**PROVED.** For a general profile use signed differences
$`x=\#ABC-\#CBA`$, $`y=\#BCA-\#ACB`$, $`z=\#CAB-\#BAC`$.
A ballot and its reverse contribute total cost 3 to every ranking, so
the table of **gaps** still holds. The five ceilings are

```math
z-x,\quad z-y,\quad z-(x-y),\quad z-(y-x),\quad
z-\lfloor(x+y)/3\rfloor.
```

The last subtracted term is at most $`\max(x,y,|x-y|)`$, separating
the cases $`x+y\ge0`$ and $`x+y < 0`$. Hence

```math
H_{CAB}=z-\max\{x,y,|x-y|\}.
```

For a single CBA vote the signed differences are $`(-1,0,0)`$. The
two-term maximum would give 0, whereas CAB loses with height $`-1`$.
All size counts below use the original nonnegative cyclic profile.

### Recovering the logarithmic excess

Switch to a second profile for the same primitive sum. These counts use
size information unavailable in Section 2. For integer precision $`k\ge1`$ take

```math
x=\lfloor k\log_2\mathrm{rad}(a)\rfloor,\quad
y=\lfloor k\log_2\mathrm{rad}(b)\rfloor,\quad
z=\lfloor k\log_2(c/\mathrm{rad}(c))\rfloor .
```

**PROVED.** Let $`L=\log_2(c/R)`$, $`M=\log_2 R`$ and
$`E_k=[\rho_C-\min(x,y)]_+`$. Write $`\alpha,\beta,\chi`$ for the
fractional parts discarded in $`x,y,z`$. Pairwise coprimality gives
$`R=\mathrm{rad}(a)\mathrm{rad}(b)\mathrm{rad}(c)`$. Thus

```math
(z-x-y)-kL=\alpha+\beta-\chi\in(-1,2),\qquad
-1 < E_k-k[L]_+ < 2.
```

The second assertion follows because taking positive parts preserves
order and cannot enlarge a difference. For these profiles $`E_k`$ is
also the positive part of the pairwise majority margin of C over B.
The Kemeny optimum is unnecessary for extracting it. The count $`z`$
already contains the excess prime powers of $`c`$.

**Sharp rounding.** Both endpoints can be approached on the second
triple alone. Its three logarithms are those of $`230,13,19683`$ in
base two. Together with 1 they are rationally independent. Clear
denominators, exponentiate, and compare exponents at 5, 13, 3 and
finally 2. Thus the fractional triples are equidistributed in the unit
cube by Weyl's criterion. For each nonzero integer frequency the
exponential average tends to zero by the finite geometric sum formula.
Here $`L>0`$, so clipping eventually has no effect. Neighborhoods of
$`(0,0,1)`$ and $`(1,1,0)`$ give the two extremes. This sharpness is
about the rounding error as $`k`$ varies.

**COMPUTATIONAL.** At $`k=16`$ the solver gives the following values.
Integer bit lengths compute the floors exactly.

| c | (x, y, z) | Signed height of CAB | Radius of CAB | Corrected radius divided by 16 |
|---:|---|---:|---:|---:|
| 243 | (125, 59, 101) | −24 | 0 | 0 |
| 59,049 | (125, 59, 228) | 103 | 103 | 44/16 |

### Three ways a stronger claim fails

1. **Global radius.** At $`(5,1,6)`$ and $`k=1`$ the counts are
   $`(2,0,0)`$. ABC has radius 2 and CAB has radius zero.
2. **Exact decisions from rounded counts.** At $`k=1`$ both $`(1,8,9)`$
   and $`(1,27,28)`$ give $`(0,1,1)`$, but $`9^5>6^6`$ and
   $`28^5 < 42^6`$. Precision one is enough for a bound with an additive
   constant, even though individual decisions can disagree.
3. **A smaller correction.** At $`k=1`$ take
   $`a=(2^m-1)^2,\ b=2^{m+1}-1,\ c=2^{2m}`$ for $`m\ge2`$.
   Both summands are odd and their sum is a power of two, hence they are
   coprime. Then $`x\le m-1,\ y\le m,\ z=2m-1`$ and
   $`R\le2(2^m-1)(2^{m+1}-1) < 2^{2m+2}`$.
   Consequently $`\rho_C\ge m-1`$ and $`\min(x,y)\le m-1`$.
   Replacing the coefficient of the minimum by $`0\le\lambda < 1`$
   in the uniform bound below fails for $`0 < \varepsilon < (1-\lambda)/2`$.
   The remaining linear growth exceeds any additive constant.

### Unbounded separation with identical prime labels

**PROVED.** Put $`n=3^j`$ for $`j\ge0`$ and $`C=4^n-1`$. Compare
$`(C-1,1,C)`$ with $`(C^2-1,1,C^2)`$. The square criterion applies since
$`C+1`$ is a power of two. In particular, both have the same $`R`$.
Moreover $`3n\mid C`$ by induction, since cubing a number congruent to
1 modulo 3 adds a factor of 3 to its difference from 1. Therefore
$`\mathrm{rad}(C)\le C/n`$ and $`R\le(C-1)C/n`$. The lifted logarithmic
excess exceeds $`\log_2 n`$.

At precision one, $`x`$ is unchanged, $`y=0`$, and $`z`$ increases by
at least $`\lfloor\log_2 C\rfloor=2n-1`$. If the base corrected radius is
positive, the difference is at least this large. If it vanishes, the
lifted radius exceeds $`\log_2 n-1`$ by the rounding inequality. Thus no
function of the prime-labeled orders can approximate $`E_1`$ to uniformly
bounded additive error. This argument gives no violation for fixed
positive $`\varepsilon`$ and arbitrary multiplier.

## 4. The uniform bound

For every $`\varepsilon>0`$ seek a finite $`B_\varepsilon\ge0`$
such that for **all** primitive positive sums, at $`k=1`$,

```math
\rho_C\le\min(x,y)+\varepsilon M+B_\varepsilon .
```

**PROVED equivalence.** The right side after subtracting the minimum
is nonnegative, so this is exactly $`E_1\le\varepsilon M+B_\varepsilon`$.
Compare the [logarithmic form of abc, Ellenberg, Conjecture 1](https://people.math.wisc.edu/~ellenberg/CongruenceABC.pdf#page=1).

* **From abc.** If $`c\le K_\varepsilon R^{1+\varepsilon}`$ uniformly,
  then $`[L]_+\le\varepsilon M+\log_2\max(1,K_\varepsilon)`$.
  The upper rounding inequality yields
  $`B_\varepsilon=\log_2\max(1,K_\varepsilon)+2`$.
* **To abc.** The lower rounding inequality gives
  $`L\le[L]_+ < E_1+1\le\varepsilon M+B_\varepsilon+1`$.
  Exponentiating gives $`K_\varepsilon=2^{B_\varepsilon+1}`$.
  There is no need to let the precision grow.

For any fixed $`k`$ the same argument bounds $`E_k/k`$ with rounding
allowances $`2/k`$ and $`1/k`$, respectively. A single constant for all
precisions follows from the forward direction with allowance 2.
Using either direction to justify its own premise would be circular.
In particular, arbitrary counts can have $`x=y=0`$ and unbounded $`z`$.
The relation $`a+b=c`$ must enter through an arithmetic estimate.

### An external arithmetic input and an effective cutoff

**KNOWN input.** Use
[OpenAI's solution, `log_radical_bound`](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/OAI/NumberTheory/ABC/Effective/Main.lean)
and its [definitions](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/lean/OAI/NumberTheory/ABC/Effective/Statement.lean).
[Andrew Sutherland's verification report](https://math.mit.edu/~drew/abc/)
records independent kernel and statement checks for the solution at
`d8a83e95f278`. The challenge files specify the statements. The proofs
are in the solution modules. The Python verifier below does not replay
Lean.

For $`0 < \eta < 1/2`$ set

```math
w=2^{\lceil64000/\eta\rceil},\qquad d=2^{w^{50}},\qquad T_\eta=2^{d^3}.
```

For positive natural $`a,b`$, $`a+b=c`$ and $`\gcd(a,b)=1`$, the
arithmetic input says

```math
\ln c\ge T_\eta\quad\Longrightarrow\quad
\ln R>(1-\eta)\ln c .
```

The logarithms here are natural and the radical counts each prime once.

**PROVED corollary of the external theorem.** Take $`\eta=\varepsilon/(1+2\varepsilon)`$,
$`\gamma=\varepsilon-(1+\varepsilon)\eta=\varepsilon^2/(1+2\varepsilon)>0`$
and $`X=\log_2 c`$. Above the threshold,
$`M>(1-\eta)X`$, whence $`[L]_+ < \eta X`$ since $`X>0`$. Thus

```math
E_k/k-\varepsilon M < 2/k-\gamma X .
```

Below the threshold $`[L]_+\le X < T_\eta/\ln 2`$.
Combining gives a single explicit bound for every $`k\ge1`$,

```math
\boxed{\rho_C\le\min(x,y)+k\varepsilon\log_2 R
                      +k T_\eta/\ln 2+2 .}
```

The arithmetic input does the substantive work. This derives the radius
bound independently of the scalar model. It gives no new proof of abc.

**Optimal constants for the rounded profiles.** For
$`c\ge C_\varepsilon=\max(3^{T_\eta},2^{\lceil2/\gamma\rceil})`$,
both $`\ln c\ge T_\eta`$ and $`\gamma X\ge2`$ hold. The excess over
$`\varepsilon M`$ is then negative at every precision. Therefore the
least nonnegative constant for $`E_k/k`$ is

```math
B^*_{\varepsilon,k}
=\max\left(0,\max_{c < C_\varepsilon}\{E_k/k-\varepsilon M\}\right)
```

over the same primitive triples below a **precision-independent** cutoff.
For positive integers $`p,q`$ and $`\varepsilon=p/q`$, compare 1 and
the rational numbers $`2^{qE_k}/R^{pk}`$ by cross multiplication. Their
maximum equals $`2^{qk B^*_{\varepsilon,k}}`$. This is a finite
specification. The cutoff is far too large for practical enumeration.

If $`K^*_\varepsilon`$ is the least abc multiplier, taking suprema in
the two rounding bounds gives

```math
-1/k\le B^*_{\varepsilon,k}-\max(0,\log_2 K^*_\varepsilon)\le 2/k .
```

Indeed $`\max(0,[L]_+-\varepsilon M)=\max(0,L-\varepsilon M)`$.
This last clipping matters if the optimal multiplier is below one.

### How small could the additive constant be?

**PROVED.** The following elementary lower bound is independent of the external theorem.
We use a box of exponents in the Stewart–Tijdeman construction described by
[Martin and Miao, Section 5.1](https://personal.math.ubc.ca/~gerg/papers/downloads/AT.pdf#page=24).

Let $`Y\ge4`$ be even, let $`P`$ be the product of the $`s=\pi(Y)-1`$
odd primes up to $`Y`$, and take their products with exponents from 0
through $`2Y-1`$. These $`N=(2Y)^s`$ distinct odd integers occupy at most
$`2^{r-1} < N`$ odd residue classes modulo $`2^r`$, where
$`r=\lceil\log_2 N\rceil`$. Divide a colliding pair by its odd gcd.
The resulting coprime $`u < v`$ still satisfy $`2^r\mid v-u`$.
For $`(u,v-u,v)`$,

```math
R\le P(v-u)/2^{r-1} < 2Pv/N\le 2^{1-s}v,\qquad v\le P^{2Y-1}.
```

Hence $`L>s-1`$ and $`M < 2Ys\log_2 Y`$. If
$`2\varepsilon Y\log_2 Y\le1/2`$, the lower rounding bound gives
$`B^*_{\varepsilon,k}>s/2-1-1/k`$. As $`\varepsilon`$ tends to zero,
take the largest even $`Y\le1/(4\varepsilon\log_2(1/\varepsilon))`$.
Then uniformly in $`k`$,

```math
B^*_{\varepsilon,k}\gg\frac{1}{\varepsilon\log_2^2(1/\varepsilon)} .
```

For the prime count it suffices that
$`2^{Y/2}\le\binom{Y}{Y/2}\le Y^{\pi(Y)}`$. The lower estimate follows
from the product formula. Each prime power up to $`Y`$ contributes at
most one to its prime's valuation in the binomial coefficient by the
factorial valuation formula. The challenge for sharper bounds is to
control how close such products can be after the common factors are
removed. Counting ranking paths alone loses that information.

## Reproduce the checks

Run from the repository root with Python 3.10 or later. No network or
third-party packages are needed.

```bash
python scripts/run_iut_abc_audit.py --check
python -I -S scripts/independent_iut_abc.py
python -m unittest discover -s tests -p test_iut_abc.py -v
```

The [generator](../scripts/run_iut_abc_audit.py) checks exact reproducibility
against [committed JSON](../results/iut_abc.json). Omit `--check` to regenerate.
The [second verifier](../scripts/independent_iut_abc.py) imports neither
the generator nor the package. It sieves primes, computes valuations by
prime powers, counts pair disagreements with bit masks, enumerates all
shortest addition paths and uses repeated doubling for logarithmic floors.
It accepts any valid witness. The generator checks the particular choice.

| Independent sweep | Cases | Result |
|---|---:|---|
| Three rational inputs per prime from 7 to 2,001 | 900 | Same full order and predicted displacement, winner, cost and radius |
| Primitive lifts, $`c\le250`$, $`2\le m\le16`$ | 285,345 | 124 unchanged, exactly as predicted by the square criterion |
| All six counts from 0 through 4 | 15,625 | Signed formula locates the tie and the next unique CAB win |

For lifts the verifier repeatedly divides out the gcd with the original
product until the remainder is coprime to it. A remainder of 1 means no
new prime. For height $`H`$ it checks shifts $`-H`$ and $`1-H`$.
A negative shift adds the reverse ballot BAC, which has the same effect
on gaps as subtracting CAB. The [tests](../tests/test_iut_abc.py) also
compare with subset DP on 2,197 cyclic profiles, test corrupted reports,
and exercise the counterexamples above. The empty profile has height
zero by convention. All sweeps are finite checks.

**Verifier correction.** The original generator requested shortest paths
even when the starting optimum was tied. Both $`1+2=3`$ and $`2+3=5`$
triggered this error. It now reports radius zero and null witness, path
count and endpoint count for those ties. The two committed sums and their
certificates are unchanged.
