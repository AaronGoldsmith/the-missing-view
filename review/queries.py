"""Exact five-law experiment design for the printed table, using Python alone.

Run with no arguments to check the proofs. Pass the readings at LLLL and
LRLL, then optionally a third reading, to use the adaptive decision rule.
"""
import argparse
from fractions import Fraction as Q
from itertools import combinations, product

from audit import (HALF, WORDS, ZERO, data, fit_baseline, offsets, pixel, rival,
                   switch_cutoff)

LAWS = "GLKMT"
FIRST = ("LLLL", "LRLL")
REFERENCES = {(-18, 7): "LRRL", (-17, 7): "LLLR"}
GROUPS = (("LLLL", "RRRR"), ("LRLL", "RLRR"),
          ("LRRL", "RLLR"), ("LLLR", "RRRL"))


def gated(word):
    """A sixth law, excluded from the five-law identification problem."""
    repeated = switched = False
    drop = ZERO
    for i, (a, b) in enumerate(zip(word, word[1:])):
        if a != b:
            switched = True
        else:
            if not (switched and repeated):
                drop += Q(".32") * Q(".72")**i
            repeated = True
    return drop


def predictions():
    rows = data()
    baseline = fit_baseline(rows, 5)
    heights = {}
    errors = []
    for name, row in rows.items():
        word = "" if name == "root" else name
        drops = offsets(word) + (rival(word), switch_cutoff(word))
        values = {k: baseline[name] - d for k, d in zip(LAWS, drops, strict=True)}
        if name in WORDS:
            heights[name] = values
        else:
            assert gated(word) == drops[0]
            errors.extend(abs(y - row[5]) for y in values.values())
    assert len(errors) == 75 and max(errors) < Q("5.18e-17")
    assert all(heights[w] == heights[w.translate(str.maketrans("LR", "RL"))]
               for w in WORDS)
    assert {w for w in WORDS if gated(w) != offsets(w)[0]} == {
        "LLRR", "RRLL", "LRRR", "RLLL"}
    return heights


def cut(y):
    """At this phase the floor quantizer switches to its upper integer."""
    return (HALF - 30*y) % 1


def readings(heights, law, phase):
    return {w: pixel(row[law], phase) for w, row in heights.items()}


def minimum(test):
    for n in range(1, len(WORDS)+1):
        sets = {q for q in combinations(WORDS, n) if test(q)}
        if sets:
            return sets
    return set()


def fixed_sets(heights):
    # Every interval includes its left endpoint. No midpoints or epsilon
    # offsets are needed for this floor rule, including at phase zero.
    phases = sorted({ZERO} | {cut(y) for row in heights.values() for y in row.values()})
    assert len(phases) == 16
    by_phase = [{w: tuple(pixel(row[k], f) for k in LAWS)
                 for w, row in heights.items()} for f in phases]
    exact = {w: tuple(row[k] for k in LAWS) for w, row in heights.items()}

    def separates(table, query):
        return len(set(zip(*(table[w] for w in query)))) == len(LAWS)

    def hidden(query):
        owner = {}
        for table in by_phase:
            for k, replies in zip(LAWS, zip(*(table[w] for w in query)), strict=True):
                if owner.setdefault(replies, k) != k:
                    return False
        return True

    pairs = minimum(lambda q: separates(exact, q))
    known = minimum(lambda q: all(separates(t, q) for t in by_phase))
    unknown = minimum(hidden)
    assert pairs == known == {tuple(sorted(q)) for q in product(*GROUPS[:2])}
    assert unknown == {tuple(sorted(q)) for q in product(*GROUPS)}
    assert all(len(set(heights[w].values())) == 1 for g in GROUPS[2:] for w in g)
    print(f"Exact or reported shared phase: 2 queries ({len(pairs)} sets).")
    print(f"Hidden shared phase: 4 fixed queries ({len(unknown)} sets).")
    assert max(30*abs(row['G']-row['L']) for row in heights.values()) == Q(".75264")
    for w in WORDS:
        g, l = ({t[w][i] for t in by_phase} for i in (0, 1))
        assert g & l
    print("Unrestricted phase per reading: G and L overlap at every address.")


def witnesses(heights):
    # Each pair of worlds differs on just one group. Three pairs share
    # the very same first world, giving a lower bound even for adaptive trees.
    cases = [("G", ".33", "K", ".33"), ("G", ".33", "T", ".33"),
             ("G", ".33", "L", ".05"), ("G", ".97", "L", ".35")]
    for (k, f, j, h), group in zip(cases, GROUPS, strict=True):
        x, y = readings(heights, k, Q(f)), readings(heights, j, Q(h))
        assert {w for w in WORDS if x[w] != y[w]} == set(group)


def bins(y):
    """List (reading, inclusive left, exclusive right) for one unknown phase."""
    split = cut(y)
    return [(pixel(y, lo), lo, hi) for lo, hi in ((ZERO, split), (split, Q(1)))
            if lo < hi]


def candidates(heights, query, span):
    """Exact replies when all phases lie within an unknown interval of width span."""
    answers = {}
    for k in LAWS:
        for cells in product(*(bins(heights[w][k]) for w in query)):
            values, left, right = zip(*cells)
            # Let m be the largest lower endpoint. Each cell must intersect
            # [m-span, m]. Equality at an open right endpoint is excluded.
            if max(left) - min(right) < span:
                answers.setdefault(values, set()).add(k)
    return answers


def check_policy(heights, span):
    answers = candidates(heights, FIRST, span)
    uncertain = {q: v for q, v in answers.items() if len(v) > 1}
    assert uncertain == {pair: {"G", "L"} for pair in REFERENCES}
    for pair, reference in REFERENCES.items():
        resolved = candidates(heights, FIRST + (reference,), span)
        branch = {key[-1]: v for key, v in resolved.items() if key[:2] == pair}
        expected = {7: {"G"}, 6: {"L"}} if reference == "LRRL" else {-9: {"G"}, -10: {"L"}}
        assert branch == expected


def check_drift(heights):
    # Phases in [0,1) with max(f)-min(f) <= span. No circular wrap.
    a = cut(heights["LRLL"]["G"])
    b = cut(heights["LRRL"]["G"])
    limit = a - b
    assert Q(".00962232684") < limit < Q(".00962232685")
    for span in (ZERO, limit):
        check_policy(heights, span)
        assert all(len(v) == 1 for v in candidates(heights, FIRST+("LRRL", "LLLR"), span).values())
    # For ANY larger bound, G at a can move the two reference readings
    # to a phase b-epsilon. They then equal L at .05, as do all other replies.
    g, l = readings(heights, "G", a), readings(heights, "L", Q(".05"))
    assert {w for w in WORDS if g[w] != l[w]} == set(GROUPS[2])
    for w in GROUPS[2]:
        assert bins(heights[w]["G"])[0] == (l[w], ZERO, b)
    print("Hidden shared phase: 3 adaptive queries in the worst case.")
    print(f"Largest guaranteed phase span: {limit} pixel (about {float(limit):.12f}).")


def advise(heights, values):
    pair = values[:2]
    ref = REFERENCES.get(pair)
    if len(values) == 3 and ref is None:
        return "No third reading is prescribed for that pair."
    query = FIRST if len(values) == 2 else FIRST + (ref,)
    choices = candidates(heights, query, ZERO).get(values, set())
    if not choices:
        return "No law matches. Check the measurements or reconsider the model."
    if len(choices) == 1:
        return f"Only {next(iter(choices))} matches among the five laws."
    return f"G and L both match. Read {ref} next."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pixels", nargs="*", type=int)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run with assertions enabled.")
    heights = predictions()
    if args.pixels:
        if len(args.pixels) not in (2, 3):
            parser.error("Enter readings at LLLL and LRLL, then optionally the requested reference.")
        print(advise(heights, tuple(args.pixels)))
        return
    fixed_sets(heights)
    witnesses(heights)
    check_drift(heights)


if __name__ == "__main__":
    main()
