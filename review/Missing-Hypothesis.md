# The Missing Hypothesis

[Overview](../README.md) · [Five supplied laws](Queries.md) · [Run the comparison](hypothesis.py) · [All results](hypothesis.csv)

**Would you spend a fourth reading if three had already given you an answer?**

The original strategy identifies any of five laws in at most three readings. Here we let the simulator use a sixth. It follows geometric decay but skips a repeat if the earlier path already contains both a repeat and a switch. All 15 initial data points still fit.

At 30 pixels per unit with a hidden grid offset of 0.33 pixel, the observer sees this sequence.

| Address | Geometric prediction at this offset | Sixth law | What still fits if the offset is unknown? |
| --- | ---: | ---: | --- |
| LLLL | −18 | −18 | Four laws |
| LRLL | 7 | 7 | Geometric and linear |
| LRRL | 7 | 7 | Geometric only |
| **LLRR** | **−3** | **2** | **None of the five** |

At LLRR the first pair repeats, the second switches and the last repeats. The sixth law skips that last drop. The difference is 0.165888 drawing units, nearly five pixels. With no earlier observations, geometric decay allows −4 or −3 there. After the first three readings, every surviving offset predicts **−3**. A reading of 2 rules it out.

The fourth reading exposes a bad assumption. It doesn't tell us which replacement to invent. A changed sensor could also break the model. We hold the camera fixed throughout this test.

## What if we choose the fourth reading differently?

We gave each policy up to four readings. Every policy knows the same five laws and keeps every law and grid offset consistent with its observations. A rejection requires an empty set of explanations. A single surviving law is a conditional answer. Two or more leave the question open.

![Detection rates with four readings. The skeptic catches 94.7% of changes to repeats and 36.4% of changes to switches. Random exploration catches 59.5% and 76.1%.](../media/hypothesis.svg)

| Policy | Identifies a supplied law when true | Detects changed repeats | Detects changed switches |
| --- | ---: | ---: | ---: |
| Explorer | 47.2% | 59.5% | **76.1%** |
| All repeats | 79.3% | **100%** | 0% |
| Random follow-up | 100% | 57.5% | 66.5% |
| Investigator | 100% | 53.9% | 66.9% |
| Skeptic | 100% | 94.7% | 36.4% |

The skeptic checks places where the original explanations disagreed. All five laws agree on paths ending in a switch, so this policy tends to overlook them. Its detection rate for changed switches stays at 36.4% from three readings to four. Even the random follow-up does better there. We added the switch tests after noticing that the repeat tests favored the skeptic.

There is also a cost in prediction. When a supplied law is true, the investigator can predict **93.8%** of the unread pixels exactly after four readings. The skeptic can predict **60.6%**. Neither makes a wrong prediction in those runs. They abstain when compatible offsets still give different pixels.

These are hand-written policies on one synthetic tree. The comparison measures how their assumptions affect what they miss. It offers no evidence of a learned strategy or autonomous discovery.

## How to reproduce it

Run these commands from the repository root with Python 3.10 or later.

```sh
python3 review/hypothesis.py
python3 review/hypothesis.py --csv
```

The first command checks the example and compares all 30 rows with the saved results. The second prints freshly computed percentages. The [CSV](hypothesis.csv) includes budgets of three and four, with separate columns for rejection, one survivor and multiple survivors. Its last two columns give the probability of a correct or incorrect forecast for a uniformly selected unread path. Rejection and disagreement both count as abstentions. The denominator includes all runs.

### Which worlds are hidden?

Treat each path and its left-right reflection as one choice. This leaves eight distinct addresses. Start with geometric decay and change only turn four, applying the same change to each reflected partner.

- **Repeats.** Remove the last drop on any nonempty subset of LLLL, LLRR, LRLL and LRRR. Two of the 15 subsets reproduce familiar laws exactly. Removing only LLLL gives the capped law and removing only LRLL gives the two-switch cutoff. We check both equalities and exclude these two cases, leaving 13. The opening example removes LLRR and LRRR.
- **Switches.** Add the same drop on any nonempty subset of LLLR, LLRL, LRLR and LRRL. This gives 15 variants.

Every hidden variant is distinguishable from the five supplied laws for every phase if all eight choices are read. The code checks this before scoring. Each column averages uniformly over its own laws or variants and over a shared offset in [0, 1). We enumerate all phase intervals and random choices with exact fractions. No sampling is needed. The policies never receive the variant list.

### Which paths get measured?

The **explorer** draws uniformly without replacement. **All repeats** reads the four repeat addresses in the order above. It is a direct control for where we placed the changes.

The other three policies start with LLLL and LRLL, unless the first reading already rules out all five laws. They follow the [original tie rule](Queries.md#try-the-three-query-strategy) when needed. With their remaining budget they use one of three strategies.

- **Random follow-up** chooses uniformly among unused addresses.
- **Investigator** chooses the address where two independent draws from the remaining possibilities are least likely to return the same pixel. Each surviving law and phase interval carries its original probability, renormalized over the survivors. This often refines the phase estimate.
- **Skeptic** chooses the address with the most distinct unrounded heights across the original five laws, including eliminated ones.

All ties are uniform. A contradiction persists under further measurements. The policies can therefore stop at rejection without changing the scores.
