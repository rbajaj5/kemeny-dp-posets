# Convergence rates for adversarial ballot games

**Result.** Give each player an equal chance of moving first. For a fixed
positive uniqueness radius, the chance of losing the unique winner at the
end approaches one half. Except when both probabilities are exactly one half,
the two shortfalls have the same leading term. Bajaj's rule eventually comes
closer because its logarithmic correction is half as large.

Two different probabilities enter this comparison.

| Probability | Bajaj | Kjos-Hanssen |
|---|---|---|
| Switching players after turn $`h`$, excess over 1/2 | Exactly $`1/(2h)`$ | Asymptotic to $`1/h`$ almost surely |
| Losing a unique winner at the end, shortfall from 1/2 | Leading term $`m/\sqrt{2\pi h}`$ | Same leading term |

The first row concerns the **next turn**. The second depends on **all turns
so far**. The integer $`m`$ counts possible final balances strictly between
the two winning thresholds.

## Game and comparison

The [ballot game](ADVERSARIAL_BALLOTS.md#protecting-a-unique-ranking) allows
any complete ranking on every move. A tie or displacement of the initially
unique optimum at the end is a loss. Under optimal play a loss occurs exactly
when Max has at least $`R`$ more moves than Min, where $`R\ge1`$ is the
initial uniqueness radius. Earlier ties do not decide the game.

Start with bit 1 and assign that bit to Max or Min by a single fair draw.
Write $`K_i`$ for the number of ones through turn $`i`$. Use fresh independent
draws with the following conditional probabilities of changing the bit.

- [Bajaj's question](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness)
  gives $`q_i=(i+1)/(2i)`$.
- [Kjos-Hanssen's answer](https://mathoverflow.net/questions/191353/algorithm-interpolating-between-alternation-and-randomness#191373)
  gives $`p_k=(k+2)/(2k+2)`$ at $`k=K_i`$.

We derive the rates here. The two posts supply the switching rules.

**Parity.** Let $`S_h`$ be Max moves minus Min moves. It has the parity of
$`h`$. The fair assignment makes its law symmetric. With $`P(h)=\Pr(S_h\ge R)`$,

```math
\frac12-P(h)=\frac12\Pr(|S_h|\le R-1).
```

Let $`m=R-1`$ when $`h`$ and $`R`$ have the same parity, and $`m=R`$
otherwise. For large enough $`h`$ the central sites are
$`1-m,3-m,\ldots,m-1`$. There are $`m`$ of them and the first winning
balance is $`m+1`$. If $`R=1`$ and $`h`$ is odd, there are no central sites.
Both probabilities are then exactly one half.

**Proved.** Fix $`R`$ and take either parity subsequence with $`m>0`$.
Use natural logarithms. For $`X=B`$ (Bajaj) or $`X=K`$ (Kjos-Hanssen),

```math
\frac12-P_X(h)=\frac{m}{\sqrt{2\pi h}}
\left[1+\frac{a_X\log h+c_X-u_m}{h}+o(h^{-1})\right],
\qquad u_m=\frac14+\frac{m^2-1}{6}.
```

| Rule | $`a_X`$ | $`c_X`$ |
|---|---:|---:|
| Bajaj | 1 | $`-E_1(1)\approx-0.219384`$ |
| Kjos-Hanssen | 2 | $`2\gamma-2\log 2-3\approx-3.231863`$ |

Here $`\gamma`$ is Euler's constant and $`E_1(1)=\int_1^\infty e^{-t}/t\,dt`$.
Subtracting cancels the leading error and the common lattice correction.

```math
P_B(h)-P_K(h)=\frac{m}{\sqrt{2\pi}\,h^{3/2}}
\left(\log h+c_K-c_B+o(1)\right).
```

This difference is eventually positive. The ratio of the two shortfalls
tends to one. A factor of two in the logarithmic correction does not
halve the time needed to reach a given accuracy.

## Radius two in numbers

**Computational.** For the five-ballot example, $`m=1`$ at even horizons
and $`m=2`$ at odd horizons. The even and odd rows must be compared
separately. A move from 100 to 101 turns raises the first winning balance
from two to three.

| Turns | Bajaj loss probability | Kjos-Hanssen loss probability | Closer to 1/2 |
|---:|---:|---:|---|
| 4 | 0.16666667 | 0.21440972 | Kjos-Hanssen |
| 8 | 0.30625000 | 0.30916985 | Kjos-Hanssen |
| 10 | 0.33520448 | 0.33428717 | Bajaj |
| 100 | 0.45832384 | 0.45752224 | Bajaj |
| 101 | 0.41753467 | 0.41597539 | Bajaj |
| 1,000 | 0.48730222 | 0.48725160 | Bajaj |
| 1,001 | 0.47463010 | 0.47452915 | Bajaj |
| 4,096 | 0.49375454 | 0.49374640 | Bajaj |
| 4,097 | 0.48751215 | 0.48749587 | Bajaj |

Run `python scripts/run_convergence.py`. The [recorded results](../results/convergence.json)
use a binary64 forward recursion checked against exact fractions for both
rules and all three assignments through 20 turns. The script also records
$`h(\sqrt{2\pi h}(1/2-P_X)/m-1)-a_X\log h`$, whose target is $`c_X-u_m`$.
This removes the common leading term so the smaller correction can be checked.

## Proof for Bajaj's rule

**Step 1. A random number of independent signs.** Mark link $`i`$ between
turns $`i`$ and $`i+1`$ independently with probability $`1/i`$. On a marked
link reverse the current sign. On an unmarked link draw a fresh fair sign.
The switch probability is exactly $`1/i+(1-1/i)/2=q_i`$.

An unmarked link begins a new run. Inside a run the signs alternate.
A run of even length contributes zero. Each run of odd length contributes
one independent fair sign.
Pair consecutive signs greedily within each run. Given the marks, the
balance is a symmetric random walk of length $`N=h-2J`$, where $`J`$ is
the number of pairs.

Write $`d_i`$ for the probability of taking a pair on link $`i`$. The
previous link must be unused and the new mark is independent of that event.

```math
d_0=0,\qquad d_i=(1-d_{i-1})/i,\qquad
\mathbb{E}J=\sum_{i=1}^{h-1}d_i=\log h+c_B+O(h^{-1}).
```

For the last equality, $`d_i-1/i=O(i^{-2})`$. To identify the constant,
the generating function $`D(z)=\sum_{i\ge1}d_i z^i`$ satisfies
$`D'+D=1/(1-z)`$ and $`D(0)=0`$. Integrating gives

```math
\sum_{i\ge1}(d_i-1/i)
=\lim_{z\uparrow1}\bigl(D(z)+\log(1-z)\bigr)
=\int_0^1\frac{e^{-v}-1}{v}\,dv.
```

Adding $`\gamma`$ gives $`c_B=-E_1(1)`$ by the
[exponential integral series](https://dlmf.nist.gov/6.6.E2).

**Step 2. Central probabilities.** For a fixed attainable site $`s`$,
[Stirling's expansion](https://dlmf.nist.gov/5.11.E1) gives

```math
2^{-N}\binom{N}{(N+s)/2}
=\sqrt{\frac{2}{\pi N}}
\left[1-\frac{1/4+s^2/2}{N}+O_s(N^{-2})\right].
```

The mark count $`M`$ bounds $`J`$. Independence gives
$`\mathbb{E}M^2=O(\log^2 h)`$ and
$`\mathbb{E}2^M=\prod_{i=1}^{h-1}(1+1/i)=h`$.
Hence $`\Pr(J>h/4)\le h\,2^{-h/4}`$. Off this negligible event, expand
$`N^{-1/2}=h^{-1/2}(1+J/h+O(J^2/h^2))`$. Taking expectations contributes
$`(\log h+c_B)/h`$ inside the bracket. Half the sum over the central sites
gives the claimed formula since their mean square is $`(m^2-1)/3`$.

## Proof for Kjos-Hanssen's rule

**Step 1. How quickly does the switch probability change?** From the
[waiting-time calculation](ADVERSARIAL_BALLOTS.md#long-games), the number
of zeros $`G_j`$ after the j-th one and before the next one has mean one
and variance at most two. These gaps are independent. The arrival time
$`T_n=n+\sum_{j=1}^{n-1}G_j`$ has mean $`2n-1`$ and variance at most $`2n`$.
Chebyshev's inequality on the subsequence $`n=b^2`$ gives summable
probabilities of any fixed relative deviation. Monotonicity fills the
intervals between squares, so $`T_n/n\to2`$ almost surely. Inverting
gives $`K_h/h\to1/2`$ and

```math
p_{K_h}-\frac12=\frac{1}{2(K_h+1)}\sim\frac1h
\quad\text{almost surely}.
```

**Step 2. Reduce the tail to a coefficient.** For now let Max control
bit 1, without a random assignment. Define $`F_h(m)=\Pr(2K_h-h\ge m+1)`$.
Allow $`m`$ to be signed with the parity of $`h-1`$, so reflecting the
assignment later is straightforward. Put

```math
n=(h+m-1)/2,\qquad l=(h-m-1)/2.
```

Success means $`T_{n+1}\le h`$, or $`G_1+\cdots+G_n\le l`$. The gap
generating function is

```math
g_j(z)=\frac{j+2z}{2+j(2-z)}
=\frac{1}{2-z}\left(1-\frac{2(1-z)^2}{2+j(2-z)}\right).
```

Independence and summation of coefficients give

```math
F_h(m)=[z^l]\frac{B(z)^n}{1-z}Q_n(z),
\qquad B(z)=\frac1{2-z},\qquad
Q_n(z)=\prod_{j=1}^n\left(1-\frac{2(1-z)^2}{2+j(2-z)}\right).
```

Here $`[z^l]`$ denotes coefficient extraction. Replacing $`Q_n`$ by 1
gives the tail $`F_h^0(m)`$ for a forced first one and independent fair
bits thereafter. Its event is that a symmetric walk of length $`h-1`$
is at least $`m`$.

**Step 3. Control the coefficient error.** Write $`w=1-z`$ and set

```math
A_n=\sum_{j=1}^n\frac1{j+2},\qquad
D_n=\sum_{j=1}^n\frac1{(j+2)^2}.
```

On $`z=e^{it}`$ with $`|t|\le h^{-2/5}`$, expanding the product gives

```math
\frac{Q_n(z)-1}{w}
=-2 A_n w+2(A_n-2D_n)w^2+O(|w|^3\log^2 h).
```

Indeed, expand each denominator $`j+2+jw`$ through first order in $`w`$.
The sum of the absolute deviations of the factors from one is
$`O(|w|^2\log h)`$. Products involving at least two deviations are bounded
by a constant times the square of that sum.

The pole cancels in the difference $`F_h-F_h^0`$. For the Fourier
coefficient integral, $`|B(e^{it})|^n\le e^{-c n t^2}`$ on
$`[-\pi,\pi]`$ for some $`c>0`$. The same bound holds for
$`\prod_j g_j(e^{it})`$, since each gap has probability at least 1/4
at each of 0 and 1. Indeed, these two atoms alone give
$`1-|g_j(e^{it})|^2\ge(1-\cos t)/8`$. Off the central arc the
integral is therefore exponentially small in $`h^{1/5}`$, even after
division by $`w`$. On the arc the remainder contributes at most

```math
O\left(\log^2 h\int_{\mathbb{R}} |t|^3 e^{-cnt^2}\,dt\right)
=O(h^{-2}\log^2 h)=o(h^{-3/2}).
```

**Step 4. Evaluate the two differences.** Set
$`C_l=[z^l]B(z)^n=2^{-(h-1)}\binom{h-2}{l}`$. Then
$`C_l=(2\pi h)^{-1/2}(1+O_m(h^{-1}))`$. Taking ratios of adjacent
binomial coefficients gives

```math
\frac{[z^l]wB^n}{C_l}=\frac{m-1}{h-2},\qquad
\frac{[z^l]w^2B^n}{C_l}
=\frac{(m-1)^2-(h-2)}{(h-2)(h-3)}.
```

Substitution yields

```math
F_h(m)-F_h^0(m)=
\frac{-2mA_n+4D_n+o(1)}{\sqrt{2\pi}\,h^{3/2}}.
```

**Step 5. Average the two assignments.** With bit 1 given to Min the
tail is $`1-F_h(-m)`$ by parity. The fair average of the two baseline
tails is the ordinary symmetric walk on $`h`$ steps. In the correction
the $`D_n`$ terms cancel up to $`o(1)`$, since the two indices differ
by only $`m`$. For either index,

```math
2A_n=2\log h+2\gamma-2\log 2-3+o(1).
```

The central binomial expansion from the Bajaj proof with $`N=h`$
supplies the common $`-u_m/h`$ term. This proves the comparison.

## When one player always starts

**Corollary.** The starting player matters even in the leading term.
Write $`P_+`$ for Max first and $`P_-`$ for Min first. The table gives
the limit of $`\sqrt{2\pi h}(1/2-P)`$ along each parity subsequence.

| Who starts | Bajaj | Kjos-Hanssen |
|---|---:|---:|
| Fair draw | $`m`$ | $`m`$ |
| Max (attacker) | $`m-1/e`$ | $`m-1`$ |
| Min (defender) | $`m+1/e`$ | $`m+1`$ |

For Bajaj, let $`I`$ indicate that the first alternating run has odd
length. That run reaches turn $`j+1`$ with probability $`1/j!`$, since
all of its first $`j`$ links must be marked. Summing the alternating
tail probabilities gives

```math
\mathbb{E}I=\sum_{j=0}^{h-1}\frac{(-1)^j}{j!}=e^{-1}+O(1/h!).
```

Given the marks, the first run contributes $`\pm I`$ to the balance
and the rest contribute $`h-2J-I`$ independent fair signs. Shifting
the winning threshold by the first run replaces $`m`$ by $`m\mp I`$.
For $`m=0`$ and $`I=1`$ with Max first, the shifted threshold is zero.
Counting a tie in the remaining walk as a win then gives the signed
coefficient $`-1`$. The same central binomial estimate and bound on
$`J`$ as before give

```math
\sqrt{2\pi h}\left(\frac12-P_{\pm}(h)\right)
=m\mp e^{-1}+O_m((\log h)/h).
```

For Kjos-Hanssen the independent baseline after the first move has
signed central count $`m-1`$ for Max first and $`m+1`$ for Min first.
Apply the estimate for $`F_h(m)-F_h^0(m)`$ before averaging to obtain

```math
\sqrt{2\pi h}\left(\frac12-P_{+}(h)\right)
=m-1+\frac{2m\log h+O_m(1)}{h},
```

```math
\sqrt{2\pi h}\left(\frac12-P_{-}(h)\right)
=m+1+\frac{2m\log h+O_m(1)}{h}.
```

For radius two and even horizons, $`m=1`$. When Max starts, the leading
term vanishes and the shortfall is asymptotic to
$`2\log h/(\sqrt{2\pi}\,h^{3/2})`$ under Kjos-Hanssen's rule. Under
Bajaj's rule the leading coefficient is still $`1-1/e`$. The change in
ordering is visible at 4,096 turns.

| Who starts | Bajaj loss probability | Kjos-Hanssen loss probability | Closer to 1/2 |
|---|---:|---:|---|
| Fair draw | 0.49375454 | 0.49374640 | Bajaj |
| Max | 0.49605200 | 0.49998182 | Kjos-Hanssen |
| Min | 0.49145708 | 0.48751099 | Bajaj |

The estimates concern the terminal loss of uniqueness with unrestricted
ballot choices. They do not describe the first time a tie occurs or the
expected optimal score. For the probability of ever losing the lead,
see the [first-passage comparison](FIRST_PASSAGE.md).
