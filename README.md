# The Missing View

**Could an intelligence trapped inside a lower-dimensional view of the world learn where to look for the dimensions it’s missing?**

[![Two branching trees grow from the same five blue landmarks. At the sixth landmark, two left turns, the gold point drops by 0.32 in the right-hand tree.](media/two-worlds.gif)](media/The-Missing-View.mp4)

[Watch the 34-second film](media/The-Missing-View.mp4) · [Read the illustrated paper](media/The-Missing-View.pdf) · [Try the blind challenge](review/Blind-Review.md) · [Run the experiments](#reproduce-the-results)

Both pictures above fit every clue the observer was given. When the branches draw back, the five blue dots line up perfectly. The gold dot moves.

## Two left turns

Imagine you have two complete drawings of a tree. Every fork has an address. `LL` means left, then left again. You can find the same address in both drawings, so each point comes with two pairs of coordinates.

Someone hides a **third drawing** and shows you just five points in it. The animation shows two possibilities for that missing drawing.

| Address | Height in the left picture | Height in the right picture |
| :--- | ---: | ---: |
| Root | −0.130000 | −0.130000 |
| L, R | 0.111922 | 0.111922 |
| LRL, RLR | 0.352682 | 0.352682 |
| **LL** | **0.207202** | **−0.112798** |

Suppose each camera can mix coordinates with fixed weights and add a constant shift. Mathematicians call this an *affine* camera. These five points leave exactly one way to predict the third drawing from the first two.

On the left, it gets all **262,138** remaining points right to numerical precision. On the right, a repeated turn pulls the branch down. At `LL`, the prediction misses by **0.32**.

<details>
<summary><strong>How can one miss rule out every four-dimensional explanation?</strong></summary>

The first two drawings together span four independent directions. Any four-dimensional model that produces them must let us recover its four coordinates from those drawings. So its third camera must also be an affine function of the four numbers we see.

Five well-placed points fix that function. Once the sixth point disagrees, no different set of weights can rescue it. We can construct the right picture by adding one coordinate that counts repeated turns with fading weights. That gives both a lower and an upper bound of five.

This counts the coordinates required by a camera model. It says nothing about extra directions invisible to every camera. In fact, a single string of letters generates each point in this experiment.

[Work through the arithmetic](EXPERIMENTS.md#what-six-observations-prove) · [Check the exact determinant bounds](MissingView/certify.py)

</details>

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

## When the measuring stick moves

We changed the hidden effect to fire on **switches**. The true decay factor stayed at 0.72. Our original solver estimated **−0.14**.

Two of its five calibration points, `LRL` and `RLR`, switch twice. The solver had used the very effect it was trying to measure to calibrate its camera. [Fitting the camera and the decay together](anchor_check.py) recovered 0.72 in both cases.

| What we tested | What happened |
| :--- | :--- |
| [Fit 15 unrounded points](MissingView/forecast.json) | With the rule family supplied, every one of 262,128 deeper predictions missed by less than 10⁻¹² drawing units. |
| [Round both inputs and targets to pixels](MissingView/forecast.py) | The root mean squared error fell from 93.2 to 5.2 pixels when the model used turn history. |
| [Hide the fifth coordinate from every camera](MissingView/results.json) | The estimator saw only four directions in all 100 trials. |
| [Use perspective cameras on a 3D scene](MissingView/test.py) | The affine test reported four dimensions in all 100 trials. A separate perspective test rejected none. |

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

For an independent review, give someone [only the blind data and questions](review/Blind-Review.md). Ask for two predictions and one chosen address before sharing the matching row from the [answer key](review/answers.csv).

[Experimental notes and prior work](EXPERIMENTS.md) · [Math and rendering instructions](MissingView/README.md) · [All 700 rank trials](MissingView/trials.csv)
