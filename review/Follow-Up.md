# Second review · What can the observer identify?

Please try to falsify the strongest reading of the first experiment. This is a follow-up with prior exposure. You already know the simulator's answer at LLLL. Keep a record of any other answers, hints or source code you have seen.

For the first pass use only this brief, including the CSV below. Please keep the rest of the repository and our new analysis closed. Implement your own checks. Report the assumptions and give runnable code.

Each row is one matched point. A, B and C each report x and y. L and R in an address stand for successive left and right turns from the root. The first 15 rows include C. The last 16 omit C. Missing fields are intentional.

## 1. Check what “five” means

For the first 15 matched rows, consider a common latent point per row with fixed affine cameras. Compute the **smallest** dimension under each reading.

- Treat the printed decimals as exact rationals.
- Allow every individual coordinate to move by at most 10⁻⁹ drawing units, including coordinates at the root.

For each answer give a checkable lower bound and a construction for the upper bound. Explain which claim can be made about the ideal generator. A numerical rank threshold by itself does not settle the tolerance question.

## 2. Try to defeat the selected observation

Using the two rules you proposed and the original project's capped rule, identify all maximizers of the geometric versus linear prediction gap. Apply your original tie-break of preferring A = B. Assess how much independent evidence the shared choice of LLLL provides.

Construct a fourth, simple, causal rule that agrees through depth three and at LLLL and RRRR, yet disagrees at another depth-four point. Use a rule that treats left and right symmetrically and has no table of named paths or special depth-four exception. State which observations would expose your example. Label it as a counterexample built after the reveal.

## 3. Recompute the measurement budget

Fit a fixed affine baseline for Cy using the original printed A and B values and root, L, R, LRL, RLR. Use the printed decimals without additional rounding throughout the fit. Subtract one of these three positive drops from the baseline.

- **G** adds 0.32 × 0.72^(n−2) on a repeated turn at depth n ≥ 2.
- **L** adds 0.32 − 0.0896 × (n−2) on that same condition. We use it only through depth four.
- **K** caps G's total drop at 0.5504.

All rules start at zero, add zero on a switch, and share Cx. Each query returns C at one of the 16 four-turn addresses. Choose a fixed set of addresses before reading any answers. Define Q(t, φ) = floor(30t + φ + 1/2). There is no clipping.

Evaluate two separate goals on the same set of addresses.

1. **Distinguish the fixed laws.** Round the final Cy predictions using Q with φ = 0. Find the smallest query set for which G, L and K have pairwise different vectors of rounded predictions.
2. **Cover the camera inputs.** Start with 15 rows of [1, Q(Ax,0), Q(Ay,0), Q(Bx,0), Q(By,0)]. Each query adds its row to this design. Find the smallest set that gives column rank five.

Find the smallest set meeting **both** criteria. Give the lower bounds, examples and exhaustive counts of minimum sets. Repeat with φ = 1/2 for Cy alone. Explain exactly what this exercise would establish if the true camera weights were unknown. Check sensitivity to an alternative resolution or a new family of rival laws of your choice.

## 4. Separate the world from the instrument

Suppose the world carries a path-dependent coordinate visible only to C. Alternatively, let C compute the same displacement internally from the path. Could any adaptive protocol that only requests ordinary path readings tell those cases apart? Give a proof or counterexample. Propose a feasible intervention and state its predictions under each account. Identify the weakest assumption that would make your intervention fail.

## Stop before comparing

Return your first-pass answers, code, counterexample and proposed intervention before consulting our results. Highlight one claim you would retract or narrow, even if it was your own.

## Second pass, after locking your answers

Compare your results with the repository’s review findings and code. Audit the grid experiment separately. In particular, decide whether a rank-deficient camera fit forces an ambiguous decay estimate. Check whether the sampled failure fraction and the phase-space calculation refer to the same event. Report material discrepancies with a minimal reproducer. Distinguish mathematical results from numerical observations and any new conjecture.

## Original observations

```csv
history,Ax,Ay,Bx,By,Cx,Cy
root,0.0,0.0,0.0,0.0,0.22,-0.13
L,-0.2928932188134524,0.7071067811865475,-0.2928932188134524,0.7071067811865475,0.09889567464970064,0.1119218955996677
R,0.2928932188134524,0.7071067811865475,0.2928932188134524,0.7071067811865475,0.34110432535029933,0.1119218955996677
LL,-0.8308980212742372,0.9855985596534887,-0.8308980212742372,0.9855985596534887,-0.12355641523201258,-0.1127979278439844
LR,-0.432139108046923,1.1452111611427025,-0.432139108046923,1.1452111611427025,0.04132083716545551,0.2618102079301767
RL,0.432139108046923,1.1452111611427025,0.432139108046923,1.1452111611427025,0.3986791628345445,0.2618102079301767
RR,0.8308980212742372,0.9855985596534887,0.8308980212742372,0.9855985596534887,0.5635564152320126,-0.1127979278439844
LLL,-1.3463526704200182,0.938104379956155,-1.3463526704200182,0.938104379956155,-0.33668455724349977,-0.359447074773462
LLR,-1.0872321550177013,1.1986805227313122,-1.0872321550177013,1.1986805227313122,-0.22954443522447074,-0.039896360785916685
LRL,-0.4897429661537946,1.4759428664726597,-0.5011747017757722,1.4499490152670673,0.007409399148911061,0.352682110946852
LRR,-0.2677267321404774,1.3789741160473634,-0.2654724413802563,1.4095089007471866,0.11129183425046968,0.13756076568923964
RLL,0.2677267321404774,1.3789741160473634,0.2654724413802563,1.4095089007471866,0.3287081657495303,0.13756076568923964
RLR,0.4897429661537946,1.4759428664726597,0.5011747017757722,1.4499490152670673,0.4325906008510889,0.352682110946852
RRL,1.0872321550177013,1.1986805227313122,1.0872321550177013,1.1986805227313122,0.6695444352244707,-0.039896360785916685
RRR,1.3463526704200182,0.938104379956155,1.3463526704200182,0.938104379956155,0.7766845572434997,-0.359447074773462
LLLL,-1.7293202788135473,0.6841724423793533,-1.7293202788135473,0.6841724423793533,,
LLLR,-1.603983948619861,0.990300405241807,-1.603983948619861,0.990300405241807,,
LLRL,-1.2394384857081833,1.3808454633411036,-1.2372487512669297,1.360885816475705,,
LLRR,-1.069198233226984,1.3999590657589454,-1.078613444365039,1.419454738380682,,
LRLL,-0.6708149724149919,1.6032961452318713,-0.6773179229545565,1.5490037468614861,,
LRLR,-0.5343627227788363,1.7321265438338003,-0.5652058098045187,1.6785334633256352,,
LRRL,-0.13367195637611443,1.5384097666763417,-0.16641770978583756,1.585652121925971,,
LRRR,-0.08258279768935628,1.3949852517085608,-0.036887993321688406,1.4735400087759332,,
RLLL,0.08258279768935628,1.3949852517085608,0.036887993321688406,1.4735400087759332,,
RLLR,0.13367195637611443,1.5384097666763417,0.16641770978583756,1.585652121925971,,
RLRL,0.5343627227788363,1.7321265438338003,0.5652058098045187,1.6785334633256352,,
RLRR,0.6708149724149919,1.6032961452318713,0.6773179229545565,1.5490037468614861,,
RRLL,1.069198233226984,1.3999590657589454,1.078613444365039,1.419454738380682,,
RRLR,1.2394384857081833,1.3808454633411036,1.2372487512669297,1.360885816475705,,
RRRL,1.603983948619861,0.990300405241807,1.603983948619861,0.990300405241807,,
RRRR,1.7293202788135473,0.6841724423793533,1.7293202788135473,0.6841724423793533,,
```
