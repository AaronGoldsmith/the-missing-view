# When agreement tells you where to look

[Overview](../README.md) · [Third review brief](Third-Pass.md) · [Exact checks](queries.py) · [Earlier findings](Findings.md)

Suppose two readings still leave two rules in play. Should you ask where those rules give the most different predictions? In this example, **the decisive next measurement is one where all five rules predict exactly the same height**. The reading tells you how the camera rounded the earlier answers.

## The experiment

Take the 15 measured rows and the 16 candidate addresses from the [third review](Third-Pass.md). Fit one affine baseline for Cy on root, L, R, LRL and RLR using the printed decimals as exact fractions. Keep it fixed. Subtract one of five cumulative drops. Each rule starts at zero and adds zero on switches. Before a repeat, let r count earlier repeats and k count earlier switches. Write i = r + k.

| Rule | Update on a repeat |
| --- | --- |
| G · Geometric | Add 0.32 × 0.72^i |
| L · Linear | Add 0.32 − 0.0896 × i, through turn four only |
| K · Capped | Cap the total geometric drop at 0.5504 |
| M · Modified clock | Add 0.32 × 0.72^(r + min(k,1)) |
| T · Two-switch cutoff | Add the geometric increment if k ≤ 1, otherwise zero |

All five match the 15 reported heights within 5.18 × 10⁻¹⁷. M and T were introduced after the first reveal. We assume exactly one of these laws and ask for a guarantee, with no probabilities assigned to laws or phases.

Each query returns only the height at one distinct four-turn address. The pixel reading is $Q(y,f)=\lfloor30y+f+1/2\rfloor$ with $0\le f<1$. This floor rule rounds half-integers up, including negative ones. The earlier 15 measurements supply no information about the new grid offset f. This is a different experiment from [fitting a camera to 15 rounded points](Findings.md#what-failed-in-the-grid-trials).

| What the observer knows | Minimum fixed queries | Number of minimum sets | Minimum adaptive queries, worst case |
| --- | ---: | ---: | ---: |
| Exact heights | 2 | 4 | 2 |
| Same phase throughout, reported with the readings | 2 | 4 | 2 |
| Same phase throughout, hidden | **4** | **16** | **3** |
| Hidden phase free to vary per reading | Impossible | 0 | Impossible |

A fixed design commits to the entire set in advance. An adaptive design can choose the next address after seeing a reply. With a hidden phase, two rival explanations may assign different phases to the same transcript. With a reported phase they must use the same one.

## Try the three-query strategy

Read **LLLL** and **LRLL**, in that order. The following table lists all possible pairs, grouping rows that need the same action. K can be identified from the first reading alone.

| LLLL | LRLL | Decision |
| --- | --- | --- |
| −13 or −12 | Any feasible value | K |
| −18 or −17 | 4 or 5 | M |
| −18 or −17 | 11 or 12 | T |
| −18 | 6 | G |
| −17 | 8 | L |
| **−18** | **7** | Read **LRRL**. A 7 means G, a 6 means L. |
| **−17** | **7** | Read **LLLR**. A −9 means G, a −10 means L. |

Try the two tied cases from the repository root. The script checks feasibility before naming a law.

```sh
python3 review/queries.py -18 7
python3 review/queries.py -18 7 6
python3 review/queries.py -17 7
python3 review/queries.py -17 7 -9
```

![The possible phase intervals for G and L are separated by the pixel boundary of LRRL for the first tie and LLLR for the second.](../media/grid-references.svg)

For example, after (−18, 7), G requires a phase from about 0.316736 to 0.866378. L requires one from 0 to about 0.113738. At LRRL all five laws give the same height, about 0.206430. Its pixel changes from 6 to 7 at about 0.307114. The two possible phase intervals fall on opposite sides. This single bit of calibration settles which law survived. It leaves a range of phases possible.

For the other tie, (−17, 7), both laws allow a 7 at LRRL. The boundary at LLLR instead separates the ranges. With a reported phase, the ranges already separate the two laws in both cases.

## Why fewer queries cannot work

Here is a short certificate. Each row compares two possible worlds, each specified by a law and a single hidden phase. The phases in this table are exact decimals. The two worlds give identical pixels at **all 14 addresses outside the listed pair**.

| First world | Second world | Only addresses that disagree | Respective readings there |
| --- | --- | --- | --- |
| G at 0.33 | K at 0.33 | LLLL or RRRR | −18 and −13 |
| G at 0.33 | T at 0.33 | LRLL or RLRR | 7 and 11 |
| G at 0.33 | L at 0.05 | LRRL or RLLR | 7 and 6 |
| G at 0.97 | L at 0.35 | LLLR or RRRL | −9 and −10 |

**Fixed designs.** A guaranteed design must touch each of these four disjoint pairs. Taking one from each works by the strategy above and reflection symmetry. There are exactly $2^4=16$ minimum sets. Every successful fixed design, even a larger one, must contain at least two addresses where all laws predict the same height.

**Adaptive designs.** The first three comparisons have the very same first world. Follow any strategy on G at phase 0.33. If it stops without touching one of those first three groups, the corresponding rival produces the same replies at every step. The observer would follow the same path to the same verdict in both worlds. Thus some run needs three queries. The strategy above attains that bound, using only one reference on either ambiguous branch.

**Exact heights or a reported phase.** The first two groups are necessary even on a single G trajectory. G and K differ only on the first group and G and T only on the second. One address from each suffices. The two-query table and disjoint phase ranges prove sufficiency for a reported phase. Exact heights also suffice, since one could round them at any known phase.

**Freely varying hidden phase.** At every address the G and L heights differ by at most 0.75264 pixel. Their possible integer readings overlap individually. If the offset is free to change, we can select a common reply independently at every address and obtain identical complete transcripts. This rules out a guarantee even for adaptive strategies. It says nothing about average success under a specified random noise model.

## How stable does the grid need to be?

Allow an unknown phase per reading. Require the **total span** $\max f_i-\min f_i$ of the phases in a run to be at most $d$. Use the ordinary interval $[0,1)$ without wraparound. Each candidate explanation must obey that bound. There is no bound on the absolute starting phase beyond membership in this interval.

Let $a$ be the phase where G at LRLL changes from 6 to 7. Let $b$ be the corresponding threshold at LRRL, the same for all five laws. With the fixed baseline of this experiment the sharp limit is

$$
d_* = a-b = 30\big(y_G(\mathrm{LRRL})-y_G(\mathrm{LRLL})\big)
\approx 0.00962232684804\ \text{pixel}.
$$

**For every span up to and including this limit**, the same adaptive and fixed designs still work. In the first tie, a 7 at LRLL under G forces its phase to be at least $a$. Thus the LRRL phase is at least $a-d_* = b$, which rounds to 7. Under L the −18 at LLLL forces its phase below 0.114. Even after the allowed drift the LRRL phase stays below $b$, giving 6.

In the second tie, G's −17 requires a phase above 0.866, while L's 7 at LRLL requires one below 0.565. The allowed drift cannot cross the LLLR boundary near 0.748 from either side. The other decisions separate K by the first value and M or T by the second. The exact check enumerates all feasible pairs and triples at the limit. Smaller spans only remove possibilities, and the constant-phase lower bounds still apply.

**For every larger allowed span**, even all 16 addresses can fail. Compare L at constant phase 0.05 with G at phase $a$. They differ only on LRRL and RLLR. Set G's phase at those two addresses to $b-\varepsilon$ for any $0<\varepsilon<\min(b,d-d_*)$. Their readings now agree everywhere. The span is $d_*+\varepsilon$ and is allowed. These two fixed tables of replies defeat every query order. Equality at $d_*$ matters because the reading at $b$ is already 7.

This cutoff is specific to the printed coordinates, five laws, scale, phase convention and allowed measurements. It measures a worst-case loss of guaranteed discrimination.

## What the review did and did not establish

The reviewer reported the four fixed-design results and the usefulness of reference measurements. The supplied excerpt contained comments in place of the rank and query enumeration implementations. The project checks those results directly. The adaptive strategy, four witness pairs and drift threshold were developed after the report. The observer here receives its candidate laws and a strategy. It has yet to learn them.

The set of rivals matters. For example, suppress a geometric step whenever the history before that step has already contained both a repeat and a switch. This causal, left-right symmetric extension of the reviewer's example agrees with G through depth three and at LLLL and RRRR. At depth four it differs on LLRR, RRLL, LRRR and RLLL. It escapes the strategy above, which was designed for the five listed laws.

## Reproduce

Run `python3 review/queries.py` with Python 3.10 or later. [The script](queries.py) uses fractions, the original data, and no simulator answers. It enumerates all minimum fixed sets using the 16 intervals of constant replies. Each interval includes its left boundary under the stated floor rule. The adaptive check uses exact phase intervals instead. A collection of half-open intervals $[l_i,r_i)$ can supply one phase each within total span $d$ precisely when $\max l_i-\min r_i<d$. To see sufficiency, put $m=\max l_i$ and choose each phase in its interval intersected with $[m-d,m]$. Necessity follows because some phase must be at least $m$ and every phase must be strictly below its own upper endpoint.
