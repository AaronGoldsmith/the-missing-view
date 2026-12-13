# One more observation

You are reviewing a numerical experiment. Work only from this file for your first pass. Do not search for the source or use an answer key. State assumptions, show the calculation and give runnable code if possible. A counterexample is a useful result.

## The data

Each row names a path through a branching tree. L and R are turns. Two instruments report the coordinate pairs (Ax, Ay) and (Bx, By). A third reports (Cx, Cy). The row matches are exact. We have 15 measurements of C. The next 16 are hidden, and you may request **one** by name. All queries in this round cost the same. Numbers are in drawing units. Treat differences below 1e-9 as numerical noise for this exercise.

The claim to examine is that the observations require an extra coordinate under a fixed affine camera model. In this model each instrument sees the same underlying point through its own fixed weighted sums of coordinates plus a constant shift. You may assume one underlying point per row. The problem does not promise that this is the only sensible measurement model.

## Before requesting a point

1. Find the smallest dimension compatible with the measured rows under that model. Give a lower bound and a construction that achieves it, or explain where the evidence runs out. What changes if the instruments can apply nonlinear functions?
2. Give two simple, different rules for C that fit the measured rows. State what you supplied and what the data determined. Try rules you could justify before seeing any hidden values.
3. Choose a single four-turn history. Write down both numerical predictions, the selection criterion, the result that would eliminate each rule and the chance that a uniformly random choice would be equally informative by your criterion. If the models agree everywhere at this depth, say so.
4. Stop and request the point. Keep your original predictions unchanged when you receive the answer.

If you get stuck, try fitting an affine prediction of C from A and B using root, L, R, LRL and RLR. Study the change in the prediction errors along each edge. Record whether you used this hint. The five calibration histories were selected by the experimenter.

## After receiving the point and the code

Audit the code separately. Trace which quantities the solver could access before each prediction. Independently reimplement one calculation, check at least one baseline and try to break the most ambitious interpretation. Identify the minimum assumptions behind each claim. Distinguish mathematical deductions, numerical checks and hypotheses. Describe any prior work you can verify, with references. End with the strongest sentence you would defend publicly and one sentence you would reject.

## Observations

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
