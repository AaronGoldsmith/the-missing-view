"""Recheck the printed data and compare measurement goals with exact fractions.

Only the original challenge is read. No simulator, answer key or NumPy.
"""
import argparse
import csv
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import floor
from pathlib import Path

BASIS = ("root", "L", "R", "LRL", "RLR")
WORDS = tuple("".join(w) for w in product("LR", repeat=4))
EPS = Q(1, 10**9)
ZERO = Q(0)
HALF = Q(1, 2)


def data():
    text = Path(__file__).with_name("Blind-Review.md").read_text(encoding="utf-8")
    raw = text.split("```csv\n")[1].split("```")[0]
    for name in ("Follow-Up.md", "Third-Pass.md", "Fourth-Pass.md"):
        followup = Path(__file__).with_name(name).read_text(encoding="utf-8")
        assert followup.split("```csv\n")[1].split("```")[0] == raw
    rows = {}
    for word, *values in list(csv.reader(raw.splitlines()))[1:]:
        assert len(values) == 6
        if word in WORDS:
            assert values[4:] == ["", ""]
            values = values[:4]
        rows[word] = tuple(map(Q, values))
    assert len(rows) == 31 and all(w in rows for w in WORDS)
    return rows


def inverse_and_det(matrix):
    """Gauss-Jordan elimination over the rationals. A singular input fails."""
    n = len(matrix)
    t = [list(row) + [Q(i == j) for j in range(n)] for i, row in enumerate(matrix)]
    det = Q(1)
    for j in range(n):
        i = next((i for i in range(j, n) if t[i][j]), None)
        if i is None:
            raise ValueError("Singular matrix")
        if i != j:
            t[i], t[j] = t[j], t[i]
            det *= -1
        pivot = t[j][j]
        det *= pivot
        t[j] = [x / pivot for x in t[j]]
        for i in range(n):
            if i != j:
                t[i] = [x - t[i][j]*y for x, y in zip(t[i], t[j])]
    return [row[n:] for row in t], det


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def offsets(word):
    """Positive downward shifts in order geometric, linear, capped."""
    repeat = [i for i, (a, b) in enumerate(zip(word, word[1:])) if a == b]
    g = sum((Q("0.32") * Q("0.72")**i for i in repeat), ZERO)
    linear = sum((Q("0.32") - Q("0.0896")*i for i in repeat), ZERO)
    return g, linear, min(g, Q("0.5504"))


def rival(word):
    """Constructed after the reveal. Only the first switch advances the clock."""
    repeats = switches = 0
    amount = ZERO
    for a, b in zip(word, word[1:]):
        if a != b:
            switches += 1
        else:
            amount += Q("0.32") * Q("0.72")**(repeats + min(switches, 1))
            repeats += 1
    return amount


def switch_cutoff(word):
    """The reviewer's alternative stops adding drops after two switches."""
    switches = 0
    amount = ZERO
    for i, (a, b) in enumerate(zip(word, word[1:])):
        if a != b:
            switches += 1
        elif switches <= 1:
            amount += Q("0.32") * Q("0.72")**i
    return amount


def fit_baseline(rows, column):
    """Fit one affine output on the original five calibration addresses."""
    inv, _ = inverse_and_det([rows[w][:4] + (Q(1),) for w in BASIS])
    target = [rows[w][column] for w in BASIS]
    coefficients = [dot(row, target) for row in inv]
    return {w: dot(row[:4] + (Q(1),), coefficients) for w, row in rows.items()}


def check_rank(rows):
    def minor(names, columns):
        return [[rows[w][j] - rows["root"][j] for j in columns] for w in names]

    six = BASIS[1:] + ("LL", "RR")
    _, det6 = inverse_and_det(minor(six, range(6)))
    assert det6 != 0
    inv5, det5 = inverse_and_det(minor(six[:5], [0, 1, 2, 3, 5]))
    # Each entry moves by at most 2e because we also perturb the root.
    e = Q("0.0004")
    norm = max(sum(map(abs, row)) for row in inv5)
    assert EPS <= e and 10 * e * norm < 1
    print(f"Literal rank 6. One determinant is {float(det6):.12e}")
    print(f"Five-column determinant {float(det5):.12g}. At ±{float(e)}, "
          f"the norm bound is {float(10*e*norm):.9f} < 1.")

    cx, cy = fit_baseline(rows, 4), fit_baseline(rows, 5)
    observed = [w for w in rows if w not in WORDS]
    assert len(observed) == 15
    error = max(abs(rows[w][4] - cx[w]) for w in observed)
    assert error < Q(7, 10**17) < EPS
    print(f"Max Cx replacement {float(error):.3g}. Minimum rank at ±1e-9 is 5.")
    for w in observed:
        word = "" if w == "root" else w
        shifts = offsets(word)
        assert shifts[0] == rival(word) == switch_cutoff(word)
        assert all(abs(cy[w] - s - rows[w][5]) < EPS for s in shifts)
    return {w: tuple(cy[w] - s for s in offsets(w)) for w in WORDS}


def pixel(x, phase=ZERO):
    return floor(30*x + phase + HALF)


def difference(row):
    ax, ay, bx, by = map(pixel, row[:4])
    return bx-ax, by-ay


def design_check(rows, models, phase, table):
    predicted = {w: tuple(pixel(y, phase) for y in yy) for w, yy in models.items()}
    measured = [w for w in rows if w not in WORDS]
    # The first 15 rows have Ax=Bx. Root, L, R span the shared plane.
    # A nonzero By-Ay then gives rank 4 with the intercept.
    plane = [[Q(pixel(rows[w][j])) for j in (0, 1)] + [Q(1)] for w in BASIS[:3]]
    assert inverse_and_det(plane)[1] != 0
    assert all(difference(rows[w]) == (0, 0) for w in BASIS[:3])
    assert all(difference(rows[w])[0] == 0 for w in measured)
    assert any(difference(rows[w])[1] != 0 for w in measured)
    gain = {w for w in WORDS if difference(rows[w])[0] != 0}
    splits = {w for w in WORDS if len(set(predicted[w])) > 1}

    def separates(query):
        return len(set(zip(*(predicted[w] for w in query)))) == 3

    def minimum(test):
        for n in range(1, 4):
            candidates = [q for q in combinations(WORDS, n) if test(q)]
            if candidates:
                return n, len(candidates), candidates[0]
        raise AssertionError("No solution within budget")

    law = minimum(separates)
    coverage = minimum(lambda q: bool(gain.intersection(q)))
    assert coverage[:2] == (1, 6)
    both = minimum(lambda q: separates(q) and bool(gain.intersection(q)))
    print(f"C phase {phase}. (Minimum size, count, example)")
    print(f"  Laws {law} | Coverage {coverage} | Both {both}")
    if phase == 0:
        assert len(splits) == len(gain) == 6 and not splits.intersection(gain)
        assert (law[:2], both[:2]) == ((2, 8), (3, 48))
        assert separates(("LLLL", "LRLL")) and "LRRL" in gain
    else:
        assert phase == HALF and (law[:2], both[:2]) == ((1, 2), (2, 12))
    if table:
        print("Path    G    L    K    Bx-Ax")
        for w, (g, l, k) in predicted.items():
            print(f"{w} {g:4} {l:4} {k:4} {difference(rows[w])[0]:8}")


def bins(rows, axis, scale):
    """Intervals of constant rounding for one phase shared by A and B."""
    inputs = [(scale*r[axis], scale*r[axis+2]) for r in rows]
    cuts = sorted({ZERO, Q(1)} | {(HALF-v) % 1 for pair in inputs for v in pair})
    for left, right in zip(cuts, cuts[1:]):
        q = (left + right) / 2 + HALF
        yield right-left, [(floor(a+q), floor(b+q)) for a, b in inputs]


def phase_areas(rows, scale):
    """Integrate the *visible* design rank over independent x/y phases."""
    measured = [rows[w] for w in ("root", "L", "R")]
    measured += [r for w, r in rows.items() if w not in WORDS and w not in BASIS[:3]]
    areas = Counter()
    for (dx, xx), (dy, yy) in product(bins(measured, 0, scale), bins(measured, 1, scale)):
        # Rank of [1, Ax, Ay, Bx-Ax, By-Ay] is 3 + rank of the differences.
        # The first three rows already span the first three columns there.
        pts = [(a, c) for (a, _), (c, _) in zip(xx, yy)]
        (a, b), (c, d), (e, f) = pts[:3]
        assert (c-a)*(f-b) != (d-b)*(e-a)
        diff = [(b-a, d-c) for (a, b), (c, d) in zip(xx, yy)]
        assert diff[:3] == [(0, 0)]*3
        nonzero = [(x, y) for x, y in diff if x or y]
        rank = 3
        if nonzero:
            u, v = nonzero[0]
            rank += 1 + int(any(u*y != v*x for x, y in nonzero))
        areas[rank] += dx*dy
    assert sum(areas.values()) == 1
    print(f"Visible rank areas at {scale} pixels/unit:",
          {k: f"{float(p):.9%}" for k, p in sorted(areas.items())})
    return areas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", action="store_true", help="print all 16 choices per phase")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Assertions must be enabled")
    rows = data()
    models = check_rank(rows)
    counts = Counter(len(set(values)) for values in models.values())
    assert counts == {1: 8, 2: 6, 3: 2}
    assert {w for w, v in models.items() if len(set(v)) == 3} == {"LLLL", "RRRR"}
    gaps = {w: abs(v[0]-v[1]) for w, v in models.items()}
    best = [w for w in WORDS if gaps[w] == max(gaps.values())]
    assert len(best) == 8 and max(gaps.values()) == Q("0.025088")
    assert [w for w in best if rows[w][:2] == rows[w][2:4]] == ["LLLL", "RRRR"]
    print("Unrounded LLLL heights (geometric, linear, capped):",
          *(f"{float(x):+.10f}" for x in models["LLLL"]))
    disagreement = [w for w in WORDS if offsets(w)[0] != rival(w)]
    assert disagreement == ["LRLL", "RLRR"]
    assert [w for w in WORDS if offsets(w)[0] != switch_cutoff(w)] == disagreement
    assert switch_cutoff("LRLL") == 0 and offsets("LRLL")[0] == Q("0.165888")
    assert rival("LRLL") == Q("0.2304")
    print("Geometric vs the post-reveal rival disagree only at", disagreement)
    for phase in (ZERO, HALF):
        design_check(rows, models, phase, args.table)
    coarse = phase_areas(rows, 30)
    assert set(coarse) == {3, 4, 5}
    assert Q("0.0322878045") < coarse[3] < Q("0.0322878046")
    assert Q("0.4039588192") < coarse[4] < Q("0.4039588193")
    assert Q("0.4362466237") < 1 - coarse[5] < Q("0.4362466238")
    assert phase_areas(rows, 150) == {5: Q(1)}


if __name__ == "__main__":
    main()
