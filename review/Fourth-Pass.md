# The Missing View · Can an observer know when to stop?

This file contains the comparison with the third review and a new challenge. All data needed for a fresh calculation are included below. Please record prior exposure. Work from this file alone until you have saved your answers. Supply complete runnable code for any exhaustive result. If code is unavailable, give a short checkable proof and identify any calculation that still needs verification.

## Comparison with the third review

The project reproduced the reported ranks, the 20 × 11 × 16 × 9 rounded states per scale and trigger, and the four fixed query budgets. The rank and budget sections in the supplied code excerpt contained comments in place of the algorithms, so the project checked them with its own implementations.

- The grid rank identity has a short proof for every scale at least 20, with the shared grid from the third review. On the plane A = B, root, L and R determine the affine map. The decay column vanishes there at those three anchors. Four other points on the plane, LLL, LLR, RRL and RRR, carry the four two-turn effects. A nonzero effect forces the column out of the camera span. The vertical effect at LL for repeats or LR for switches is strictly below −0.31s + 6 pixels at scale s ≥ 20. Thus accidental absorption of a nonzero effect cannot happen while these equalities and anchor independence hold.
- In the repeat world at 150 pixels per unit and zero phases the pixel-compatible interval is approximately [0.7113112247, 0.7227940594). The joint estimate is approximately 0.7082319399. The estimator first derives the four two-turn offsets from seven rounded points. It then holds those offsets fixed while fitting ten camera parameters and the multiplier.
- For the five laws below, the minimum number of addresses chosen in advance is 2 for exact heights, 2 with the common phase reported and 4 with a hidden common phase. The counts of minimum unordered sets are 4, 4 and 16. With an unrestricted hidden phase per reading, guaranteed identification is impossible.
- A qualification about rival laws. The condition r = k = 1 forces the current depth to be four. One way to avoid a special depth is to suppress geometric steps whenever both r and k are positive. This gives the same counterexample at depth four.

## Common setup for the new challenge

Each row matches the same L/R path in three drawings A, B and C. Treat printed decimals as exact fractions. Fit an affine baseline for Cy from [Ax, Ay, Bx, By, 1] on root, L, R, LRL and RLR. Freeze the baseline and subtract a cumulative drop. All drops start at zero. A switch adds zero. Before the current adjacent pair, let r count earlier repeated pairs and k count earlier switched pairs. Set i = r + k.

| Law | Update on a repeated pair |
| --- | --- |
| G | Add 0.32 × 0.72^i |
| L | Add 0.32 − 0.0896 × i through depth four |
| K | Use G with total drop capped at 0.5504 |
| M | Add 0.32 × 0.72^(r + min(k,1)) |
| T | Add 0.32 × 0.72^i if k ≤ 1, else zero |

Exactly one of the five rules applies throughout a run. Each query costs one unit, chooses a previously unread four-turn address and returns only floor(30 Cy + f + 1/2). This floor convention applies even on ties. Phases belong to [0,1). There are no earlier readings on this grid. The observer knows the table, baseline and laws. It does not see the true law or phase. We want a worst-case guarantee of correct identification for every allowed run.

## 1. Can choosing the next measurement help?

First hold f fixed and hidden throughout a run. Allow the observer to choose each next address after seeing previous replies, and to stop as soon as the law is determined. Find the smallest possible worst-case number of queries. Give an explicit strategy and a matching lower bound valid for every adaptive strategy. A count of unordered sets alone cannot bound decision trees.

Can a strategy succeed if it refuses all addresses where the five laws predict the same unrounded height? Give a concrete pair of explanations for any claimed ambiguity. Explain whether any measurement must be used on every run, on some run, or only in a fixed design.

## 2. How much can the grid move?

Let f vary by measurement. In each run require max(f) − min(f) ≤ d across all the replies. This is ordinary distance on [0,1), with no wraparound and no per-step bound. Rival explanations may use different sequences of phases. No phase is reported. Use the same quantizer and laws.

Find the sharp boundary between guaranteed identification and possible indistinguishability as d increases from 0 toward 1. What happens at equality? Give query budgets on the identifiable side and a constructive certificate on the other side. Verify any threshold exactly. Distinguish failure in the worst case from an empirical failure frequency.

## 3. Test what the observer can claim

For each conclusion distinguish these possibilities.

- The observer can name the true law within the five candidates.
- Additional allowed observations could settle its current uncertainty.
- Some distinct explanations remain compatible with every available answer on a possible run.

Suggest how to score an agent that can either name a law, request another observation, or present a certificate of ambiguity. Include a control that catches an agent that always says “unknowable.” State what would change if the observer had to invent the candidate laws.

Please return a proof, executable checks, one claim you would defend and one you would narrow. Stop before consulting the project's answers.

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
