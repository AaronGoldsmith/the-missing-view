# The Missing View

**Could an intelligence trapped inside a lower-dimensional view of the world learn where to look for the dimensions it’s missing?**

[![Two branching trees grow from the same five blue landmarks. At the sixth landmark, two left turns, the gold point drops by 0.32 in the right-hand tree.](media/two-worlds.gif)](media/The-Missing-View.mp4)

[Watch the 34-second film](media/The-Missing-View.mp4) · [Read the illustrated paper](media/The-Missing-View.pdf) · [Try the blind challenge](review/Blind-Review.md) · [Run the experiments](#reproduce-the-results)

Both pictures above fit every clue the observer was given. When the branches draw back, the five blue dots line up perfectly. The gold dot moves.

**What we can prove.** These synthetic observations require five coordinates under fixed affine cameras at the stated precision. We supplied the candidate rules and the strategy for choosing a measurement. Whether an observer can learn either remains open.

## Two left turns

Imagine you have two complete drawings of a tree. Every fork has an address. `LL` means left, then left again. You can find the same address in both drawings, so each point comes with two pairs of coordinates.

Someone hides a **third drawing** and shows you just five points in it. The animation shows two possibilities for that missing drawing.

| Address | Height in the left picture | Height in the right picture |
| :--- | ---: | ---: |
| Root | −0.130000 | −0.130000 |
| L, R | 0.111922 | 0.111922 |
| LRL, RLR | 0.352682 | 0.352682 |
| **LL** | **0.207202** | **−0.112798** |

Suppose each camera can mix coordinates with fixed weights and add a constant shift. Mathematicians call this an *affine* camera. If four coordinates suffice, these five points leave exactly one way to predict the third drawing from the first two.

On the left, it gets all **262,138** remaining points right to numerical precision. On the right, a repeated turn pulls the branch down. At `LL`, the prediction misses by **0.32**.

<details>
<summary><strong>How can one miss rule out every four-dimensional affine explanation?</strong></summary>

The first two drawings together span four independent directions. Any four-dimensional model that produces them must let us recover its four coordinates from those drawings. So its third camera must also be an affine function of the four numbers we see.

Five well-placed points fix that function. Once the sixth point disagrees, no different set of weights can rescue it. We can construct the right picture by adding one coordinate that counts repeated turns with fading weights. That gives both a lower and an upper bound of five.

This counts the coordinates required by a camera model. It says nothing about extra directions invisible to every camera. In fact, a single string of letters generates each point in this experiment.

[Work through the arithmetic](EXPERIMENTS.md#what-six-observations-prove) · [Check the exact determinant bounds](MissingView/certify.py)

</details>

**Where is the extra information?** A camera that remembers the turns could generate the same shift internally. Ordinary path readings cannot distinguish that camera from a world with an extra coordinate. [Why even an adaptive observer faces this limit](review/Findings.md#what-does-the-fifth-coordinate-belong-to)

The catch is that **we chose `LL`**. A uniformly random pick from all remaining addresses would also expose the difference **99.9886%** of the time. Two left turns make a short proof. To test the value of choosing carefully, we needed a harder question.

## You get one more observation

This time you’ve seen all 15 points through three turns. Two rules explain them equally well.

- **Keep adding.** A repeated turn pulls the point down. A repeat on turn two adds 0.32, on turn three it adds 0.2304, and on turn four it adds 0.165888. Switching adds zero.
- **Stop at a ceiling.** Apply exactly the same rule, but cap the total drop at 0.5504, the largest drop seen so far.

You get to measure **one** of the 16 four-turn addresses. Which would you choose?

Try any four letters from `L` and `R` with Python alone, or open the answer below.

```sh
python3 ask.py LLRR
```

<details>
<summary><strong>Reveal the two decisive observations</strong></summary>

**LLLL and RRRR.** Each repeats at every opportunity. The first two pulls reach the ceiling exactly. The third takes the continuing rule to **0.716288** while the capped rule stays at **0.550400**.

![All 16 predicted drops. Only LLLL and RRRR have two distinct markers.](media/one-measurement.png)

A uniform choice has a **1 in 8** chance of telling the rules apart. The [selection code](one_more_turn.py) compares both predictions before requesting the answer and picks the largest gap. The simulator gives the continuing value.

We supplied both candidate rules and the selection strategy. Always asking for LLLL would work here too. This example demonstrates how to choose between explanations. Whether an agent can learn that skill across unfamiliar worlds remains open.

</details>

## What changed after review?

A second AI agent proposed a different rival, a drop that shrinks by a constant amount each level. It used the calibration hint and chose `LLLL` before the reveal. That choice followed from its tie-break up to left-right symmetry. We give the agreement little weight as evidence for a general strategy.

<details>
<summary><strong>How can half a pixel change the answer?</strong></summary>

The predictions below use the same fixed rules. Only the alignment of the final height measurement changes.

| Reading at LLLL | Geometric | Linear | Capped |
| :--- | ---: | ---: | ---: |
| In drawing units | −0.612213 | −0.587125 | −0.446325 |
| At 30 pixels per unit | −18 | −18 | −13 |
| Same scale, shifted half a pixel | −18 | −17 | −13 |

In the middle row, two explanations give the same reply. At that alignment **no single four-turn query** separates all three laws. Two suffice. In the last row, one suffices. We also constructed a fourth rule that agrees at LLLL even with perfect precision.

</details>

[Review findings and counterexamples](review/Findings.md) · [Exact checks from the printed data](review/audit.py)

## When the best question has a known answer

Suppose five rules fit every height you have seen. Your camera rounds to pixels, and you don’t know where the grid starts. **Which measurement should you ask for next?**

At 30 pixels per unit, choosing all the addresses in advance requires **four** readings to guarantee the right law. Choosing as you go takes **at most three**. The trick is to measure a point where every rule agrees. Its height is known, so its rounded value tells you which grid offsets could explain your earlier readings.

<details>
<summary><strong>See the two ties and try the decision rule</strong></summary>

Read `LLLL` and `LRLL`. Only two pairs of replies leave multiple laws possible. Both leave geometric and linear decay in play. Each calls for a different reference point.

![For readings (−18, 7), LRRL separates the possible grid offsets for the two laws. For (−17, 7), use LLLR.](media/grid-references.svg)

```sh
python3 review/queries.py -18 7
python3 review/queries.py -18 7 6
```

The first command recommends measuring LRRL. The second adds a reading of 6 there and identifies the linear law.

</details>

There’s a limit. If the hidden grid offset can vary over a total span greater than about **0.00962 pixel**, two laws can produce identical answers at all 16 addresses. This is a worst-case result for the five supplied laws, the fixed baseline and this particular grid. We supplied the laws and used a search over possible replies to design the strategy.

[The proof, strategy and exact drift limit](review/Queries.md) · [One-file challenge for a returning reviewer](review/Fourth-Pass.md)

## When the measuring stick moves

We changed the hidden effect to fire on **switches**. The true decay factor stayed at 0.72. Our original solver estimated **−0.14**.

Two of its five calibration points, `LRL` and `RLR`, switch twice. The solver had used the very effect it was trying to measure to calibrate its camera. [Fitting the camera and the decay together](anchor_check.py) recovered 0.72 in both cases.

| What we tested | What happened |
| :--- | :--- |
| [Fit 15 unrounded points](MissingView/forecast.json) | With the rule family supplied, every one of 262,128 deeper predictions missed by less than 10⁻¹² drawing units. |
| [Round both inputs and targets to pixels](MissingView/forecast.py) | The root mean squared error fell from 93.2 to 5.2 pixels when the model used turn history. |
| [Hide the fifth coordinate from every camera](MissingView/results.json) | The estimator saw only four directions in all 100 trials. |
| [Use perspective cameras on a 3D scene](MissingView/test.py) | The affine test reported four dimensions in all 100 trials. A separate perspective test rejected none. |

**Can we measure the fading effect even when we can’t calibrate the camera?** In [422 of 1,000 trials](review/Findings.md#what-failed-in-the-grid-trials) at 30 pixels per unit, multiple camera settings fit equally well. Within each trial, all those settings gave the same estimate of how fast the effect faded.

[Four branches explain why](review/Findings.md#why-the-decay-coefficient-stays-unique). For both triggers, the fitted decay coefficient stays unique at every shared grid alignment from 20 pixels per unit upward.

[What can the pixels actually tell us?](review/Findings.md#can-two-different-decay-factors-produce-the-same-pixels) At 150 pixels per unit with zero grid offsets, **0.712, 0.720 and 0.722** all produce exactly the same 15 rounded observations for the repeat rule. The joint fit returns **0.70823**. It adjusts the camera to fit pixel centers. A unique best fit can leave the underlying decay ambiguous.

![The joint fit at 0.70823 falls outside the interval from about 0.71131 to 0.72279 that reproduces the pixels with the original baseline. The generator at 0.72 lies inside.](media/decay-interval.svg)

The deeper branches all belong to one synthetic tree. A better test would let an agent choose its own measurements in unfamiliar worlds, including worlds where **no available observation can settle the question**.

## Reproduce the results

Use Python 3.10 or newer. The proofs use only the standard library. The full check also needs NumPy and writes regenerated data to a temporary directory.

```sh
git clone https://github.com/AaronGoldsmith/the-missing-view.git
cd the-missing-view
python3 verify.py --proofs
python3 -m pip install -r requirements.txt
python3 verify.py
```

For a first pass, give someone [only the blind data and questions](review/Blind-Review.md). Ask for two predictions and one chosen address before sharing the matching row from the [answer key](review/answers.csv). For someone who already knows the result, use the [second review brief](review/Follow-Up.md). For the grid conjecture and five rival laws, the [third review brief](review/Third-Pass.md) contains everything in one file.

[Experimental notes and prior work](EXPERIMENTS.md) · [Math and rendering instructions](MissingView/README.md) · [All 700 rank trials](MissingView/trials.csv)
