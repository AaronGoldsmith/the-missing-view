# What survived the review?

[Overview](../README.md) · [Original experiment](../EXPERIMENTS.md) · [Reproduce the audit](#reproduce-the-audit)

**The five-coordinate result survives under the stated tolerance and camera model.** The location of the extra signal remains ambiguous. A single observation can separate three particular rules at high precision, and that advantage can disappear on a coarser grid.

## What evidence do we have?

A second AI agent received the [challenge](Blind-Review.md), used its five-anchor hint and reported two numerical predictions before the LLLL row was revealed in the exchange. The answer key and our geometric versus capped comparison were already public. We have no independent record of the agent's entire information access. This is a reported blind pass with a hint, followed by a code review. One agent’s choice cannot establish how often a learned policy succeeds.

The [original revision](https://github.com/AaronGoldsmith/the-missing-view/tree/4ab3e60bc17c9486bcc04db8527c46570ed747ae) preserves the starting point. The three-way comparison, alternative clock, precision certificate and grid experiments below came **after** the reveal. The original animation and paper illustrate the ideal construction.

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

We varied the alignment of a **single tree** with a pixel grid. A and B share the same horizontal and vertical offsets, preserving equality through depth two. C gets a separate pair. Each offset is uniform over one pixel and fixed across all rows. We rounded the 15 training rows and refit the [joint estimator](../anchor_check.py). This test has no independent per-point sensor noise.

| Pixels per unit | Visible design ranks 3 / 4 / 5 | Full 11-parameter fits per trigger | Median decay on full fits, repeat / switch |
| ---: | ---: | ---: | ---: |
| 30 | 28 / 394 / 578 | 578 of 1,000 | 0.6932 / 0.7164 |
| 150 | 0 / 0 / 1,000 | 1,000 of 1,000 | 0.7180 / 0.7219 |

The target is 0.72. Repeats and switches share the same grid draws. The two camera outputs each contribute a copy of the visible design. In every sampled case the column for decay adds one further direction, conditional on the fitted two-turn offsets. Thus the 422 deficient fits lack unique camera weights, while the least-squares decay coefficient remains unique. The original solver declines to return an entire model in those cases. The diagnostic script also prints the decay estimates for that subset. Uniqueness does not establish accuracy.

**An exact cross-check for the visible design.** Using the 15 printed A and B pairs, partition each phase axis at the positions where any coordinate rounds to a new integer. Each rectangle has constant rounded input rows, apart from boundaries of zero area. Weight its rank by its area. At 30 pixels per unit the fraction below rank five is **43.6246624%**. At 150 it is zero. The 42.2% above is a finite-sample estimate. The phase calculation concerns the input design only and makes no assertion about every possible C phase.

Independent perturbations can violate the solver's shared-plane prerequisite. A 0.00001-unit change to Bx alone at the root triggers its equality guard. That is a limitation of this estimator. It does not show that all estimators fail.

## Reproduce the audit

Run from the repository root with Python 3.10 or later. The first command uses only the standard library. The other two require NumPy.

```sh
python3 review/audit.py --table
python3 grid_check.py
python3 verify.py
```

[Exact checks](audit.py) use only [the original observations](Blind-Review.md) and check that the second brief reproduces them exactly. [The sampling script](../grid_check.py) uses NumPy PCG64 with seed 20261213, in order A/B x, A/B y, C x, C y for each trial, 30 pixels per unit first, then 150 without reseeding. The numerical run uses the generated floating-point coordinates. The area calculation uses the decimal strings as rationals.
