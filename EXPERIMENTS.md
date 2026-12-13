# Experimental notes

[Overview](README.md) · [Mathematical construction](MissingView/README.md) · [Data for independent review](review/Blind-Review.md)

The [film](media/The-Missing-View.mp4) and [short paper](media/The-Missing-View.pdf) describe the original experiment. The two follow-ups below test the limits of that result. All three use synthetic data. The candidate explanations and the rule for choosing a measurement were supplied by the experimenters. Learning either of those from experience remains an open task for this project.

[The subsequent review](review/Findings.md) separates the exact generator from rounded decimal data, tests a third rule, and examines how measurement precision changes query choice. Its additional examples were constructed after the original reveal.

## What six observations prove

An affine camera takes fixed weighted sums of the coordinates and adds a shift. The first two drawings together already span four independent directions. If four coordinates suffice, the third drawing must be an affine function of the first two. Five carefully placed matches fix that function completely.

| Third view, vertical coordinate | Four-coordinate world | World with a repeat effect |
| --- | ---: | ---: |
| Root | −0.130000 | −0.130000 |
| L and R | 0.111922 | 0.111922 |
| LRL and RLR | 0.352682 | 0.352682 |
| LL | 0.207202 | −0.112798 |

At LL the predictions differ by 0.32. The second world needs at least five coordinates under this camera model. An explicit construction using five shows that five suffice. The observations leave open how many additional coordinates every camera ignores. They also leave open other measurement models. A single turn string generates all the coordinates here.

**Try it by hand.** At the root, L, R and LL, the two visible instruments report the same pair as each other. On that plane the third height must be a weighted sum of x and y plus a constant. L and R have opposite x, equal y and equal third heights, so the x coefficient is zero. The root fixes the constant. The slope from the root to L predicts the height at LL.

```text
−0.13 + (0.1119218956 + 0.13) × 0.9855985597 / 0.7071067812 ≈ 0.207202
```

That shortcut exposes the mismatch. The other two anchors establish that the full visible data span four directions. [The original methods](MissingView/README.md) give the complete argument and describe the separate test for ordinary 3D perspective.

## How good was LL as a question?

LL is one of the shortest witnesses. The experimenter picked it. A hidden shift accumulates whenever two consecutive turns match. Alternating forever would reveal nothing. Uniform sampling gives a very different baseline.

| Allowed next measurement | Measurements separating the two worlds | Chance for one uniform draw |
| --- | ---: | ---: |
| Any remaining history through depth 17 | 262,108 of 262,138 | 99.9886% |
| A history of exactly two turns | 2 of 4 | 50% |

There are only two strictly alternating histories at each positive depth. Including the root gives 35 unaffected points, five already used. The counts assume exact observations and equal cost per eligible history. A long walk through a tree may cost more than a short one.

## Follow-up 1 · One measurement left

After observing all 15 points through depth three, consider two rules for the downward shift. Both fit the data to numerical precision.

- **Continuing.** Each repeated turn adds an amount that shrinks by a factor of 0.72 per level. The first possible addition is 0.32.
- **Capped.** Use the same rule, but stop accumulating at 0.5504, the largest shift seen so far.

The program estimates the initial effects and multiplier from the 15 observations. It asks for one of the 16 four-turn histories by maximizing the distance between the predictions. Only **LLLL** and **RRRR** put the sum above the ceiling. The predictions differ by 0.165888 drawing units, about 25 pixels at the original scale. The original simulator gives the continuing answer.

![Predicted downward shifts at all 16 four-turn histories. Only LLLL and RRRR separate the continuing rule from the capped rule.](media/one-measurement.png)

A uniform query separates these rules with probability 2/16. Either largest-gap query separates them with certainty under the exact, two-candidate setup. A fixed policy that always asks for LLLL would also succeed here. This is a retrospective illustration of experiment design. The ceiling hypothesis was supplied after inspecting the original example. Both alternatives have a fifth coordinate. This test distinguishes **how it changes**, while the six-point test addresses **whether four coordinates suffice**.

## Follow-up 2 · When the calibration hides the signal

We changed one thing. A pair now contributes when it switches direction. The true multiplier stays at 0.72. The five original anchors include LRL and RLR, both of which switch twice. Fitting a camera as if those points were unaffected absorbs some of the signal.

| Trigger | Original multiplier estimate | Revised estimate | Original RMS error | Revised RMS error |
| --- | ---: | ---: | ---: | ---: |
| Repeat | 0.72 | 0.72 | < 10⁻¹² | < 10⁻¹² |
| Switch | −0.14 | 0.72 | 2.5013 | < 10⁻¹² |

Both estimators receive the same 15 unrounded third-view positions, two visible views and the tree order. Errors are root mean squared distances over 262,128 deeper positions in drawing units. These are related branches of one tree. Treating them as independent replications would exaggerate the evidence.

The revised estimator uses a feature of this geometry. Both visible drawings coincide through depth two. Root, L and R determine the affine map on that shared plane, so we can measure the four two-turn effects directly. We then estimate the rest of the camera and the decay factor together. The code checks that the resulting 11 unknowns are identifiable numerically in both examples. The revision was designed after seeing the failure. The [grid check](grid_check.py) now tests shared pixel alignment and rounding. Generalization to new geometry, independent sensor noise or different rule families remains open.

## Reproduce the checks

Use Python 3.10 or later with assertions enabled. The reference environment used Python 3.12 and NumPy 2.3.5. From this directory run the following commands. The first two need only the standard library.

```sh
python3 MissingView/certify.py
python3 MissingView/pixel_proof.py
python3 -m pip install numpy
python3 MissingView/test.py
python3 MissingView/forecast.py
python3 one_more_turn.py
python3 anchor_check.py
python3 review/audit.py --table
python3 grid_check.py
```

The two original numerical scripts regenerate their CSV and JSON files. The two follow-ups print results and check them with assertions. Floating-point last digits may vary. To regenerate the chart, install Matplotlib and run `python3 figure.py`. The figure uses exact fractions at the stated parameter values. The original [source directory](MissingView/) also contains an optional renderer. The [verification script](verify.py) runs the numerical scripts in a temporary folder to keep the reference files intact.

## How to get an independent review

Give a fresh reviewer only [the blind task](review/Blind-Review.md). Ask them to commit to predictions before showing any other material. Use [the answer key](review/answers.csv) to reveal only the row they request. Then share the whole package for a code audit. A reviewer may propose a different pair of rules and have good reason to choose a different point.

A stronger future test would hide the trigger and observation model across fresh worlds, include cases where nothing observable can distinguish them, and compare a learned policy with uniform sampling, the best fixed query chosen on training worlds and a hand-written disagreement rule. Match costs and evaluate on unseen worlds. Score false discoveries along with the number of observations needed. A policy should be allowed to say that the available measurements cannot decide.

## Related work

- [Tomasi & Kanade, 1992](https://cs.brown.edu/courses/cs143/2011/proj5/Tomasi_Kanade_IJCV_1992.pdf) develop the rank approach to reconstructing shape under orthography.
- [Myung & Pitt, 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2743521/) discuss choosing experiments to distinguish competing models.
- [Paletta & Pinz, 2000](https://doi.org/10.1016/S0921-8890%2899%2900079-2) study learned viewpoint selection for ambiguous objects.
- [Krishnamurthy & Singh, 2013](https://proceedings.neurips.cc/paper/2013/hash/2050e03ca119580f74cca14cc6e97462-Abstract.html) study adaptive measurements for low-rank completion.

This package presents a worked example and reproducible stress tests. It makes no claim of priority for the underlying methods.
