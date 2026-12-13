# What survived the review?

[Overview](../README.md) · [Original experiment](../EXPERIMENTS.md) · [Reproduce the audit](#reproduce-the-audit)

**The five-coordinate result survives under the stated tolerance and camera model.** The location of the extra signal remains ambiguous. A single observation can separate three particular rules at high precision, and that advantage can disappear on a coarser grid.

## What evidence do we have?

A second AI agent received the [challenge](Blind-Review.md), used its five-anchor hint and reported two numerical predictions before the LLLL row was revealed in the exchange. The answer key and our geometric versus capped comparison were already public. We have no independent record of the agent's entire information access. This is a reported blind pass with a hint, followed by a code review. One agent’s choice cannot establish how often a learned policy succeeds.

The [original revision](https://github.com/AaronGoldsmith/the-missing-view/tree/4ab3e60bc17c9486bcc04db8527c46570ed747ae) preserves the starting point. The three-way comparison, alternative clock, precision certificate and grid experiments below came **after** the reveal. The original animation and paper illustrate the ideal construction.

The reviewer later reported reproducing the grid results from the findings and sampling script. The [all-phase proof](#why-the-decay-coefficient-stays-unique) and [fixed-baseline interval](#can-two-different-decay-factors-produce-the-same-pixels) were developed after that report. The [third review brief](Third-Pass.md) contains the questions and data without the answers.

**Update after the third review.** The reviewer reported the same grid ranks and decay estimate. The pasted code included the interval calculation and summarized two other checks in comments. We reproduced the 20 × 11 × 16 × 9 distinct axis states for each scale and trigger, including ties to even, and checked the vertical witness on that partition in [phase_proof.py](../phase_proof.py). The offsets are calculated first and then held fixed in the 11-parameter solve. The [five-law experiment](Queries.md) now includes the fixed-design results, an adaptive strategy and a limit on grid drift.

## Three meanings of dimension

| Object under fixed affine cameras | Minimum dimension | Evidence |
| --- | ---: | --- |
| Ideal three-view generator with the repeat effect | 5 | [Exact construction and interval proof](../MissingView/README.md#why-one-extra-point-works) |
| Fifteen measured rows, treating every printed decimal as exact | 6 | A nonzero six-column minor |
| Same printed rows, allowing each entry to change by at most 10⁻⁹ | 5 | A robust lower bound and a feasible five-coordinate fit |

For fixed affine cameras, subtracting the root removes translations. The rank of the resulting table is the minimum dimension. Every such model factors the table through its latent coordinates. Conversely, a rank factorization supplies coordinates and camera weights, and the root supplies the translation.

**Literal decimals.** Subtract the root and take the six rows L, R, LRL, RLR, LL, RR in column order Ax, Ay, Bx, By, Cx, Cy. Their determinant, computed as a rational number, is about −3.22607 × 10⁻²¹. Six coordinates suffice by taking the row itself. The tiny sixth direction is consistent with finite-precision arithmetic and decimal representation.

**Tolerance lower bound.** Drop RR and Cx from that minor to form M. Its determinant is about 7.87748 × 10⁻⁵. Moving each coordinate by at most ε changes a root difference by at most 2ε. The resulting perturbation E has maximum absolute row sum at most 10ε. At ε = 0.0004 the product 10ε ‖M⁻¹‖∞ is less than 0.949. Thus I + M⁻¹E stays invertible, so every allowed table still requires at least five coordinates. This is a sufficient bound, with no claim of sharpness.

**Tolerance upper bound.** Keep Ax, Ay, Bx, By and Cy exactly. Replace Cx by the affine prediction obtained from the five anchors. Across the 15 rows the largest change is below 7 × 10⁻¹⁷. The five retained columns now supply an explicit feasible model. Both bounds use exact fractions in [audit.py](audit.py).

The separate [±3-pixel certificate](../MissingView/pixel_proof.py) concerns nine other matched pairs and a necessary condition for ideal static 3D pinhole cameras. That error budget does not apply to the three-view affine result.

## What does the fifth coordinate belong to?

Write X(h) for the four visible numbers and d(h) for the downward shift at history h. Two accounts predict the same C height.

| Account | What supplies the shift? | Reported height |
| --- | --- | --- |
| World coordinate | The state carries d(h). C reads it with coefficient −1. | w·X(h) + b − d(h) |
| Instrument memory | C receives the path and computes d(h) internally. | w·X(h) + b − d(h) |

A and B ignore the shift. For any adaptive observer, fix the same random choices in both accounts. Identical past readings imply the same next query, which yields the same reply. Induction gives identical transcripts at every length. Choosing more ordinary paths cannot locate the effect.

The second account allows a stateful C with path access, outside the fixed affine model on X alone. If arbitrary nonlinear cameras are allowed, even a scalar index per row suffices for any finite table by polynomial interpolation. That construction has no automatic predictive power on new rows.

**A possible intervention.** At LL, hold the world fixed, erase only C's accumulated memory and read it immediately without replaying the path. The world account keeps the 0.32 drop. The memory account loses it. This test relies on an isolated reset and no access to the history during the reread. A camera that reconstructs its memory on demand defeats the test. The repository has no physical reset experiment.

## The tie-break explains the agreement

The reviewer compared a geometric drop G with a linear drop L. Our original alternative K caps the total geometric drop at 0.5504. The shared affine baseline is fitted on root, L, R, LRL and RLR. A repeated turn at depth n contributes 0.32 × 0.72^(n−2) to G and 0.32 − 0.0896 × (n−2) to L. Switches add zero. We use L only through depth four.

| LLLL | Predicted height | Timing |
| --- | ---: | --- |
| G · geometric | −0.6122126120 | Reviewer before reveal |
| L · linear | −0.5871246120 | Reviewer before reveal |
| K · capped | −0.4463246120 | Original project alternative |
| [Simulator](answers.csv) | −0.6122126119804905 | Revealed to the reviewer |

Eight of the 16 histories maximize the G versus L gap of 0.025088. Among those eight, **only LLLL and RRRR also have A = B**. That was the reviewer's stated preference. Those same two histories are the only ones separating all three predictions. Under that tie-break, landing in this pair is guaranteed. It would be misleading to count the overlap as a surprising independent success.

**A counterexample constructed after the reveal.** Let every earlier repeat advance the decay clock, but count only the first earlier switch. With clock value k the next repeat adds `0.32 × (0.72^k)`. This matches G on all 15 training points, LLLL and RRRR. At depth four the only disagreements are LRLL and RLRR. For LRLL the two early switches count once, so the drop is 0.2304 instead of 0.165888. This is a witness to non-uniqueness. We have no evidence the simulator follows this rival.

The reviewer's counterexample stops adding drops after a second switch. It singles out the same two paths for disagreement with G, but its prediction at LRLL goes the other way. The three drops are 0 for the reviewer's cutoff, 0.165888 for G and 0.2304 for our clock. Agreement on where to look still leaves different predictions about what we will see.

## What changes when you round?

We tested two goals for the same set of four-turn queries. The second is a design diagnostic. It makes no claim that unknown camera weights and an unknown rule can be jointly identified from those observations.

1. **Tell three fixed rules apart.** Keep the original high-precision baseline and rules fixed, then round the final C heights. Require a different vector of replies for each of G, L and K. Cx agrees throughout.
2. **Cover the camera inputs.** Round A and B. On rows where C has been requested, require full column rank of [1, Ax, Ay, Bx, By]. This would allow a unique ordinary least-squares camera fit once offsets were specified. Full rank alone gives no accuracy guarantee.

In this fixed-law comparison we use the high-precision decimal values of A and B for all candidates. The integer input design is a separate calculation. At 30 pixels per unit the integer reading is floor(30t + φ + 1/2). Start at φ = 0 for all coordinates. No clipping. For the 15 initial rows, Ax and Bx coincide. The root, L and R span the shared plane, and some Ay and By values differ. The input design has rank four. Any additional row with unequal Ax and Bx brings it to five.

| Query | G | L | K | Adds an input direction? |
| --- | ---: | ---: | ---: | :--- |
| LLLL | −18 | −18 | −13 | No |
| LRLL | 6 | 7 | 6 | No |
| LRRL | 6 | 6 | 6 | Yes |

Of 16 queries, six separate at least two rules and six increase input rank. **These sets are disjoint at this alignment.** No single reply separates all three. The first two rows above distinguish the rules together. The third adds the missing direction, even though all laws agree on its reading.

| Grid phase of C height only | Minimum for three laws | Minimum for input coverage | Minimum meeting both |
| --- | ---: | ---: | ---: |
| 0 | 2 (8 sets) | 1 (6 sets) | 3 (48 sets) |
| ½ pixel | 1 (2 sets) | 1 (6 sets) | 2 (12 sets) |

The counts cover unordered sets chosen in advance. At half a pixel, LLLL gives −18, −17 and −13. Even with infinite precision, LLLL cannot split G from the post-reveal counterexample. Every statement about the best query needs a specified set of explanations, objective and precision.

## What failed in the grid trials?

We varied the alignment of a **single tree** with a pixel grid. A and B share the same horizontal and vertical offsets, preserving equality through depth two. C gets a separate pair. Each offset is uniform over one pixel and fixed across all rows. We scaled the coordinates, added the offsets, rounded to the nearest integer with ties to even on the 15 training rows and refit the [joint estimator](../anchor_check.py). This test has no independent per-point sensor noise.

| Pixels per unit | Visible design ranks 3 / 4 / 5 | Full 11-parameter fits per trigger | Median decay on full fits, repeat / switch |
| ---: | ---: | ---: | ---: |
| 30 | 28 / 394 / 578 | 578 of 1,000 | 0.6932 / 0.7164 |
| 150 | 0 / 0 / 1,000 | 1,000 of 1,000 | 0.7180 / 0.7219 |

The target is 0.72. Repeats and switches share the same grid draws. The script counts visible design ranks directly and checks the joint rank on every draw. A follow-up reviewer reproduced those counts and asked whether a different alignment of C could ever make the decay term redundant. The answer for these two experiments follows from four particular branches.

## Why the decay coefficient stays unique

**Result.** At every scale of at least 20 pixels per unit, for every alignment of the four grid offsets, both triggers satisfy

$$
\operatorname{rank}(S)=2\operatorname{rank}(D)+1.
$$

Here $D$ has the 15 rounded rows $[A_x,A_y,B_x,B_y,1]$. The [joint system](../anchor_check.py) is $S=[D\otimes I_2\mid p]$. The first ten columns fit two camera outputs. The last column $p$ multiplies the decay coefficient. Everything here is conditional on the two-turn effects estimated from the first seven rows.

Adding $p$ raises the rank exactly when a camera adjustment cannot reproduce it. In that case, two least-squares solutions must give the same decay coefficient. Otherwise their difference would express $p$ as a combination of the camera columns. Conversely, if the camera can reproduce $p$, any change in the coefficient can be cancelled by adjusting the camera.

### Four branches settle the rank question

The root, L and R have A = B. They stay noncollinear after rounding because L and R share a height, their horizontal separation exceeds 0.58 drawing units and their height above the root exceeds 0.70. The shared grid preserves equality and rounding can shrink either separation by at most one pixel.

Fit the affine map from A to C on these three rows. Write $e_t$ for the two-component error at a two-turn address $t$, measured minus predicted. The estimator sets $p$ to zero through depth two. At depth three it puts the error for the **last two letters** in the corresponding pair of rows of $S$.

| Three-turn address with A = B | LLL | LLR | RRL | RRR |
| --- | --- | --- | --- | --- |
| Entry of the decay column | $e_{LL}$ | $e_{LR}$ | $e_{RL}$ | $e_{RR}$ |

Any affine function of A and B that vanishes at the root, L and R vanishes **everywhere on the plane A = B**. All four addresses above lie on that plane. Thus a single nonzero two-turn effect puts $p$ outside the camera columns. If all four effects vanish, $p$ is zero. This gives an exact criterion whenever the three anchors span the plane and the four equalities persist.

### Why rounding cannot erase every effect here

Use $t=LL$ for the repeat trigger and $t=LR$ for the switch trigger. Write $a_i,c_i$ for the original A and C heights relative to the root. Let $\beta=c_L/a_L$. In each case

$$
a_L>0.70,\quad 0<a_t<1.15,\quad |\beta|\le1,\quad c_t-\beta a_t<-0.31.
$$

[The certificate](../phase_proof.py) checks the inequalities on the printed table with exact fractions. For switches, undo the 0.32 drop on LL and RR and apply it to LR and RL instead. Deeper C values never enter $p$. For the ideal generator the two arc recipes have identical scores along the required branches and siblings. On their common plane $\beta=\cos(121^\circ)+\sin(121^\circ)$ lies between −1 and 1, and the triggered error is exactly −0.32.

Write $Y_i,H_i$ for the A and C height differences **after** rounding at scale $s$. Every difference incurs at most one pixel of error, including on ties. L and R have equal A heights and equal C heights, so the fitted vertical prediction on the plane depends only on height. With $r=Y_t/Y_L$ the measured error is

$$
e_{t,y}=H_t-r H_L,\qquad |r|\le\frac{1.15s+1}{0.70s-1}<2\quad(s\ge20).
$$

Each $H_i-\beta Y_i$ differs from $s(c_i-\beta a_i)$ by at most two pixels. Subtract $r$ times this expression at L from the expression at $t$. The $Y$ terms cancel, and $c_L-\beta a_L=0$. Hence

$$
e_{t,y}\le s(c_t-\beta a_t)+2(1+|r|)<-0.31s+6<0.
$$

That is enough. Even the worst alignment leaves a vertical effect of magnitude greater than 3.3 pixels at scale 30 and 40.5 pixels at 150. The bound of 20 is sufficient. We have not determined the smallest possible scale.

**A case where the result breaks.** At one pixel per unit use phases $(0.3,0,0.7,0)$ in order A/B x, A/B y, C x, C y. The rounded A anchors are $(0,0),(0,1),(1,1)$. All seven initial C readings are $(1,0)$ for both triggers. The plane is still determined, but every effect vanishes and the decay column disappears.

### What the percentages measure

For the 15 printed A and B pairs, split each phase axis wherever a coordinate changes pixel. Each rectangle has constant rounded rows except on boundaries of zero area. [Summing the areas with exact fractions](audit.py) gives the following percentages, rounded for display. The rank identity holds even at boundaries with consistent nearest-integer rounding.

| Visible rank | Joint rank | At 30 px/unit | At 150 px/unit |
| ---: | ---: | ---: | ---: |
| 3 | 7 | 3.2287805% | 0% |
| 4 | 9 | 40.3958819% | 0% |
| 5 | 11 | 56.3753376% | 100% |

Since the identity holds for every C phase, the same area gives the probability of a rank-deficient joint system under independent uniform offsets in all four coordinates. It is **43.6246624%** at 30 pixels per unit and **0%** at 150. The 422 of 1,000 draws (42.2%) estimate the coarse-grid probability numerically. The exact area uses the printed decimals, while the simulation uses generated floating-point inputs. This is a statement about mathematical rank under the rounding model. A numerical solver's rank cutoff is a separate implementation choice.

**Unique can still be wrong.** In the 422 deficient trials, the median fitted factor was 0.6804 for repeats and 0.7270 for switches. The true factor was 0.72 in both. The full solver declines to return an underdetermined camera. The diagnostic script extracts the decay coefficient separately. A unique least-squares answer does not imply that only one physical decay law could produce those pixels.

Independent perturbations can violate the solver's shared-plane prerequisite. A 0.00001-unit change to Bx alone at the root triggers its equality guard. That is a limitation of this estimator. It does not show that all estimators fail.

## Can two different decay factors produce the same pixels?

**Yes, even at full rank.** Use the repeat trigger, 150 pixels per unit, zero phases and nearest-integer rounding with ties to even. For the printed data consider changing just the generating multiplier $g$. Keep each unrounded baseline and the 0.32 initial drop fixed. Of the 15 rows, only four heights change.

| Three-turn address | Change from the printed height | Original rounded height |
| --- | --- | ---: |
| LLL and RRR | $-0.32(g-0.72)$ | −54 |
| LRR and RLL | $-0.32(g-0.72)$ | 21 |

For an original height $c$ and pixel $k$, require $150(c-0.32(g-0.72))$ to lie within half a pixel of $k$. Include equality for an even $k$ and exclude it for an odd $k$. Intersecting the four resulting intervals gives the entire set of compatible multipliers.

| Calculation on the same pixels | Result, rounded for display |
| --- | --- |
| Multipliers that reproduce all 15 rows with the original baseline | $[0.7113112247,\,0.7227940594)$ |
| Joint least-squares estimate with the camera refitted | $0.7082319399$ |

For example, **0.712, 0.720 and 0.722 give identical pixels**. The estimate lies outside the interval. The first calculation asks which inputs to a fixed generator would land anywhere inside the observed bins. The second estimates the two-turn effects from rounded data, fits the camera again and minimizes squared distances to pixel centers. These are different questions. Rank 11 guarantees a unique optimizer for the second. It cannot recover the information lost to rounding in the first.

[The exact calculation](decay.py) solves the bin inequalities and the full normal equations using fractions. [The numerical check](../grid_check.py) also runs the two alternative multipliers through the floating-point generator. The interval refers to this specific fixed-baseline perturbation of the printed repeat data. Allowing the baseline or the phase to change gives a different inference problem.

## Reproduce the audit

Run from the repository root with Python 3.10 or later. The first three commands use only the standard library. The last two require NumPy.

```sh
python3 review/audit.py --table
python3 phase_proof.py
python3 review/decay.py
python3 grid_check.py
python3 verify.py
```

[Exact checks](audit.py) use only [the original observations](Blind-Review.md) and check that all follow-up briefs reproduce them exactly. [The sampling script](../grid_check.py) uses NumPy PCG64 with seed 20261213, in order A/B x, A/B y, C x, C y for each trial, 30 pixels per unit first, then 150 without reseeding. The numerical run uses the generated floating-point coordinates. The area calculation uses the decimal strings as rationals.
