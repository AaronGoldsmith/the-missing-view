# The Missing View · What can the pixels tell us?

This is a follow-up for someone who has seen the earlier review. Everything needed for an independent calculation is here. Please record what you have already seen. Work from this file alone until you have written down your answers and code. Keep a clear distinction between calculations you reproduce and source files you personally audit.

A row names a path in a binary tree. L and R mean left and right. Each of three instruments A, B and C reports an (x, y) pair at that same address. Use the decimal strings in the CSV as exact fractions. The 15 addresses through depth three include C. The 16 four-turn addresses omit C. The exercises below ask different questions about these same data.

## 1. Try to break the rank conjecture

Use the first 15 rows. In the **repeat** world take the table as printed. In the **switch** world replace each Cy by Cy + repeat drop − switch drop. Each drop sums 0.32 × 0.72^(n−2) over turns n from 2 through the length of the address where the last two letters match (repeat) or differ (switch). The root has no turns. No other coordinate changes.

Multiply coordinates by s pixels per unit, add the corresponding phase and round to nearest integer with ties to even. A and B share phases u and v for x and y. C uses w and z. The four phases are arbitrary in [0,1), fixed across rows. There is no other noise or clipping.

Use the following procedure in exact arithmetic on the rounded readings.

1. Form D with one row [Ax, Ay, Bx, By, 1] per address. Fit the affine map from (Ax, Ay) to (Cx, Cy) that interpolates root, L and R. Check when it exists uniquely.
2. For each two-turn address t, define the vector e(t) as measured C minus the map's prediction at t.
3. Build 15 two-component rows for p. Use zero through depth two and e(last two letters) at depth three. Flatten in row order, x then y. Form the 30 by 11 matrix S by appending p to the Kronecker product of D with the 2 by 2 identity.
4. For the right-hand side, start with the rounded C readings and subtract e(first two letters) at depths two and three only. Flatten the same way. The last least-squares coefficient is the fitted decay factor.

**Conjecture.** For both triggers at s = 30 and s = 150, every phase choice satisfies rank(S) = 2 rank(D) + 1. Prove it or give an explicit counterexample. Include boundaries. Explain what it tells us about the probability of a rank-deficient fit under independent uniform phases. Identify a condition under which the implication fails. A numerical sweep alone cannot settle a universal claim.

## 2. Could another decay factor give identical pixels?

For repeats at s = 150 with all phases zero, fix the unrounded baseline and initial 0.32 drop. Vary only the physical multiplier g. Relative to the printed table at g = 0.72, subtract 0.32 × (g − 0.72) from Cy on three-turn addresses ending in a repeat. All other coordinates stay fixed.

Find the full interval of g values giving exactly the original 15 rounded rows, including endpoint conventions. Separately compute the last least-squares coefficient from section 1 on those pixels. How do these answers compare? Specify which quantities each calculation holds fixed and which it estimates.

## 3. Design an experiment for five rival laws

Start fresh with the original printed inputs. Fit Cy as an affine function of (Ax, Ay, Bx, By) on root, L, R, LRL and RLR only. Freeze this high-precision baseline. For each path subtract one of five positive cumulative drops. All start at zero. Switches add zero. A repeat at turn n ≥ 2 has i = n−2 earlier adjacent pairs. Among those earlier pairs let r count repeats and k count switches.

| Law | Update |
| --- | --- |
| G | Add 0.32 × 0.72^i. |
| L | Add 0.32 − 0.0896 × i. Use through turn four only. |
| K | Use G with total drop capped at 0.5504. |
| M | Add 0.32 × 0.72^(r + min(k,1)). |
| T | Add 0.32 × 0.72^i when k ≤ 1. Otherwise add zero. |

M and T are two different counterexamples proposed after the LLLL reveal. Check which laws agree on the initial 15 rows within 10⁻⁹. Compare their four-turn disagreements. Does causality plus left-right symmetry force the two counterexamples to disagree with G on the same set of paths? Give a proof or a counterexample with no lookup table of named paths.

Choose an **unordered set of distinct four-turn addresses in advance**. Each costs one query and returns only Cy. There are no previous grid readings to constrain the phase. This part uses Q(y, f) = floor(30y + f + 1/2) with f in [0,1), including its specified rule at ties. No additional rounding enters the baseline. For each setting find the minimum size and number of minimum sets that guarantee identification of all five laws, or prove impossibility.

- Exact heights without rounding.
- One common phase, reported to the observer with the readings. The same chosen set must work at every phase.
- One common phase, unknown to the observer. For each law form the set of possible reply vectors as its shared phase varies. Require these sets to be pairwise disjoint. Two rival explanations may use different phases.
- An unknown phase that may vary freely from one measurement to the next. Require disjoint sets of possible replies again.

Report examples and lower bounds. If the phase is unknown, consider whether a query with identical predictions under all laws can still be informative. Include phase boundaries in any exhaustive argument.

## What to return

Please give your conclusions, exact checks or runnable code, and the strongest public claim you would defend. Identify one way the result could be overstated. Keep any further literature search separate from the first calculation and cite only references you can verify. Stop before reading the project’s new findings so the two calculations can be compared.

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
