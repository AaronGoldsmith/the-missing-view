"""All-phase rank certificate for the 15-row joint estimator.

See review/Findings.md for the column-space argument. No sampling or NumPy.
"""
from fractions import Fraction as Q
from math import floor

from MissingView.certify import endpoint, palindrome, repeat
from review.audit import data

PAIRS = ("LL", "LR", "RL", "RR")
SHARED = ("root", "L", "R") + PAIRS
# Each of these depth-three points still has A = B. In this order their
# two-letter suffixes cover the entire table of fitted effects.
PROBES = ("LLL", "LLR", "RRL", "RRR")
S_MIN = 20
MIN_RISE = Q("0.70")
MAX_RISE = Q("1.15")
MIN_DROP = Q("0.31")


def check_inputs(rows, trigger):
    """Check the hypotheses on unrounded exact coordinates, before scaling."""
    assert trigger in ("LL", "LR")
    assert all(rows[w][:2] == rows[w][2:4] for w in SHARED + PROBES)
    origin, left, right, point = (rows[w] for w in ("root", "L", "R", trigger))
    assert right[0] - left[0] > Q("0.58")
    assert left[1] == right[1] and left[5] == right[5]
    rise = left[1] - origin[1]
    height = point[1] - origin[1]
    assert rise > MIN_RISE and 0 < height < MAX_RISE
    slope = (left[5] - origin[5]) / rise
    effect = point[5] - origin[5] - slope * height
    assert abs(slope) <= 1 and effect < -MIN_DROP


def check_ideal_geometry():
    """Enclose the exact arc heights and check equality of the two recipes."""
    # The listed words include all nonempty prefixes and their siblings.
    words = set(SHARED[1:] + PROBES)
    for w in words:
        assert len(w) == 1 or w[:-1] in words
        assert w[:-1] + ("L" if w[-1] == "R" else "R") in words
        assert palindrome(w) == repeat(w)
    # Reflection interchanges L and R. On the shared plane the true C height
    # slope is cos(121°) + sin(121°), of magnitude <= 1 by opposite signs.
    lx, ly = endpoint("L", palindrome)
    assert -2 * lx.hi > Q("0.58") and ly.lo > MIN_RISE
    for w in ("LL", "LR"):
        _, h = endpoint(w, palindrome)
        assert 0 < h.lo <= h.hi < MAX_RISE
    assert Q("0.32") > MIN_DROP


def check_bound():
    # Put u = 1/s. The largest possible absolute ratio of rounded rises
    # occurs in this bound at the largest u. Each difference costs <= 1 px.
    u = Q(1, S_MIN)
    assert min(MIN_RISE, Q("0.58")) > u
    ratio = (MAX_RISE + u) / (MIN_RISE - u)
    assert ratio < 2
    # Two rounding errors per difference of C minus slope * A, |slope| <= 1.
    assert 2 * (1 + ratio) < 6 < S_MIN * MIN_DROP
    print(f"Both triggers, every shared grid at scale >= {S_MIN}: "
          "joint rank = 2 * visible rank + 1.")
    for s in (30, 150):
        margin = s * MIN_DROP - 6
        print(f"  {s} px/unit | magnitude of a vertical effect > {float(margin):g} px")


def check_coarse_example(rows):
    """At 1 px/unit the plane survives but every fitted effect is zero."""
    phase = (Q(".3"), Q(0), Q(".7"), Q(0))
    points = []
    for w in SHARED:
        a, b, _, _, c, d = rows[w]
        shifted = [v + f for v, f in zip((a, b, c, d), phase, strict=True)]
        assert all(v % 1 != Q(".5") for v in shifted)
        x, y, cx, cy = (floor(v + Q(".5")) for v in shifted)
        points.append((x, y))
        assert (cx, cy) == (1, 0)
    assert points[:3] == [(0, 0), (0, 1), (1, 1)]


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    assert tuple(w[-2:] for w in PROBES) == PAIRS
    check_ideal_geometry()
    printed = data()
    # Only two-turn targets change among the seven rows defining effects.
    switched = printed.copy()
    for w in PAIRS:
        step = Q("0.32") if w[0] == w[1] else -Q("0.32")
        switched[w] = printed[w][:5] + (printed[w][5] + step,)
    for rows, trigger in ((printed, "LL"), (switched, "LR")):
        check_inputs(rows, trigger)
        check_coarse_example(rows)
    check_bound()
    print("At 1 px/unit, phases (0.3, 0, 0.7, 0) erase the decay column.")


if __name__ == "__main__":
    main()
