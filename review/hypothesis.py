"""The Missing Hypothesis. Compare hand-written policies with four readings."""
import argparse
import csv
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import comb, floor
from pathlib import Path
import sys

from queries import FIRST, HALF, LAWS, REFERENCES, gated, offsets, predictions
from sweep import ALL, PATHS, transcripts, worlds

SCALE = 30
TABLE = predictions()
KNOWN = tuple(worlds(TABLE, SCALE))
POLICIES = ("Explorer", "All repeats", "Random follow-up", "Investigator", "Skeptic")
START = tuple(map(PATHS.index, FIRST))
REFERENCE = {pair: PATHS.index(w) for pair, w in REFERENCES.items()}
REPEATS = tuple(j for j, w in enumerate(PATHS) if w[-1] == w[-2])


def tests(repeat):
    """Remove a last repeat increment or add one at a last switch."""
    base = tuple(TABLE[w]["G"] for w in PATHS)
    indices = REPEATS if repeat else tuple(j for j in ALL if j not in REPEATS)
    step = Q(".32") * Q(".72")**2 * (1 if repeat else -1)
    outside = {}
    aliases = {}
    for n in range(1, len(indices) + 1):
        for mask in combinations(indices, n):
            ys = tuple(y + step if j in mask else y for j, y in enumerate(base))
            name = tuple(PATHS[j] for j in mask)
            for law in LAWS:
                if ys == tuple(TABLE[w][law] for w in PATHS):
                    aliases[name] = law
                    break
            else:
                outside[name] = ys
    if repeat:
        assert aliases == {("LLLL",): "K", ("LRLL",): "T"}
        assert outside["LLRR", "LRRR"] == tuple(
            TABLE[w]["G"] + offsets(w)[0] - gated(w) for w in PATHS)
    else:
        assert not aliases
    return outside


@lru_cache(None)
def matches(history):
    return tuple((law, row, mass) for law, row, mass in KNOWN
                 if all(row[j] == value for j, value in history))


@lru_cache(None)
def choices(policy, history):
    """Return equally likely next actions. No test rules or withheld pixels are inputs."""
    used = {j for j, _ in history}
    left = tuple(j for j in ALL if j not in used)
    if len(history) < 2:
        return (START[len(history)],)
    pair = tuple(value for _, value in history[:2])
    if len(history) == 2 and pair in REFERENCE:
        return (REFERENCE[pair],)
    if policy == "Random follow-up":
        return left

    def score(j):
        if policy == "Skeptic":
            # Stress a different prediction of the surviving law by revisiting
            # places where the original laws disagreed, even after elimination.
            return len(set(TABLE[PATHS[j]].values()))
        assert policy == "Investigator"
        # Minimize probability of matching replies from two posterior draws.
        weights = {}
        for _, row, mass in matches(history):
            weights[row[j]] = weights.get(row[j], Q(0)) + mass
        return -sum(p*p for p in weights.values())

    best = max(map(score, left))
    return tuple(j for j in left if score(j) == best)


@lru_cache(None)
def outcome(history):
    candidates = matches(history)
    laws = {law for law, _, _ in candidates}
    if not laws:
        return "reject"
    return next(iter(laws)) if len(laws) == 1 else "open"


def trials(policy, row, budget):
    if policy == "All repeats":
        yield tuple((j, row[j]) for j in REPEATS[:budget]), Q(1)
        return
    if policy == "Explorer":
        # Only the final set matters for a uniformly random order.
        for subset in combinations(ALL, budget):
            yield tuple((j, row[j]) for j in subset), Q(1, comb(len(ALL), budget))
        return

    def visit(history, probability):
        if len(history) == budget or not matches(history):
            yield history, probability
            return
        actions = choices(policy, history)
        for j in actions:
            yield from visit(history + ((j, row[j]),), probability / len(actions))

    yield from visit((), Q(1))


def evaluate(policy, cases, budget):
    """Return rejection, singleton, unresolved, correct and wrong forecast rates."""
    reject = single = unresolved = right = wrong = Q(0)
    for truth, row, mass in cases:
        for history, prob in trials(policy, row, budget):
            p = mass * prob
            answer = outcome(history)
            assert truth is None or answer in (truth, "open")
            if answer == "reject":
                reject += p
                continue
            if answer == "open":
                unresolved += p
            else:
                single += p
            # Forecast an unread pixel only if every surviving world agrees.
            for j in set(ALL) - {i for i, _ in history}:
                values = {v[j] for _, v, _ in matches(history)}
                if len(values) == 1:
                    if row[j] in values:
                        right += p / (len(ALL) - budget)
                    else:
                        wrong += p / (len(ALL) - budget)
    assert reject + single + unresolved == 1
    assert right + wrong <= 1
    return reject, single, unresolved, right, wrong


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="print a fresh CSV to stdout")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    outside = tests(True)
    possible = {row for _, row, _ in KNOWN}
    hidden = [(None, row, mass / len(outside)) for ys in outside.values()
              for row, mass in transcripts(ys, SCALE)]
    switches = tests(False)
    shifted = [(None, row, mass / len(switches)) for ys in switches.values()
               for row, mass in transcripts(ys, SCALE)]
    assert len(outside) == 13 and len(switches) == 15
    assert all(row not in possible for _, row, _ in hidden + shifted)
    probe = ("LLLL", "LRLL", "LRRL", "LLRR")
    example = tuple(floor(SCALE*y + Q(".33") + HALF) for y in outside["LLRR", "LRRR"])
    g = tuple(floor(SCALE*TABLE[w]["G"] + Q(".33") + HALF) for w in PATHS)
    history = tuple((PATHS.index(w), example[PATHS.index(w)]) for w in probe)
    assert tuple(v for _, v in history) == (-18, 7, 7, 2)
    assert tuple(g[j] for j, _ in history) == (-18, 7, 7, -3)
    assert {row[PATHS.index("LLRR")] for _, row, _ in matches(history[:3])} == {-3}
    assert outcome(history[:3]) == "G" and outcome(history) == "reject"
    rows = [["policy", "set", "budget", "reject_pct", "single_pct", "open_pct",
             "right_pct", "wrong_pct"]]
    for policy in POLICIES:
        for name, cases in (("known", KNOWN), ("repeat", hidden), ("switch", shifted)):
            for budget in (3, 4):
                result = evaluate(policy, cases, budget)
                if name == "known":
                    assert result[0] == result[4] == 0
                    if policy not in ("Explorer", "All repeats"):
                        assert result[1] == 1
                rows.append([policy, name, str(budget), *(f"{float(x*100):.3f}" for x in result)])
    if args.csv:
        csv.writer(sys.stdout, lineterminator="\n").writerows(rows)
        return
    with Path(__file__).with_name("hypothesis.csv").open(encoding="utf-8", newline="") as f:
        assert list(csv.reader(f)) == rows
    print("PASS   G survives three readings, none survive four at phase 0.33.")
    print("PASS   Five policies, two budgets, five known laws and 28 withheld variants.")
    print("       Four readings           Reject repeat   Reject switch")
    for policy in POLICIES:
        rates = [r[3] for r in rows if r[0] == policy and r[2] == "4" and r[1] != "known"]
        print(f"       {policy:20} {rates[0]:>13}% {rates[1]:>14}%")


if __name__ == "__main__":
    main()
