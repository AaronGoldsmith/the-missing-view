"""Two observation budgets for The Missing View. Python 3.10+, NumPy.

This is a retrospective example of selecting an experiment by disagreement.
Both candidate laws and the selection criterion are supplied by the author.
"""
from itertools import product

import numpy as np

from MissingView.infer import infer_pair_effect, predict
from MissingView.worlds import index, target, trees


ANCHORS = ("", "L", "R", "LRL", "RLR")
TOL = 1e-10


def level(n):
    return ["".join(turns) for turns in product("LR", repeat=n)]


def check_original():
    """An audit of the original two worlds, before fitting a history model."""
    p = trees(17)
    gap = np.abs(target(p)[:, 1] - target(p, True)[:, 1])
    unused = np.ones(len(p), dtype=bool)
    unused[[index(w) for w in ANCHORS]] = False
    hits = int(np.count_nonzero(gap[unused] > TOL))
    candidates = int(unused.sum())
    # Every repeated pair adds a strictly positive amount to the shift.
    # Only the root and two alternating words per level escape it.
    alternating = 1 + 2 * 17
    assert hits == len(p) - alternating and candidates == len(p) - 5
    shortest = [index(w) for w in level(2)]
    assert np.count_nonzero(gap[shortest] > TOL) == 2
    print(f"All remaining histories: {hits}/{candidates} ({hits/candidates:.6%})")
    print("Two-turn histories only: 2/4 (50%)")


def plan(x, y):
    """Receive 31 visible rows but only 15 target rows. No hidden coordinates."""
    if x.shape != (31, 4) or y.shape != (15, 2):
        raise ValueError("Expected 31 visible rows and 15 calibration rows")
    anchors = np.array([index(w) for w in ANCHORS])
    base, _ = predict(x, anchors, y[anchors])
    continuing, effects, ratio = infer_pair_effect(base, y)
    cap = float(np.max(base[:15, 1] - y[:, 1]))
    capped = continuing.copy()
    capped[:, 1] = np.maximum(continuing[:, 1], base[:, 1] - cap)
    for model in (continuing, capped):
        np.testing.assert_allclose(model[:15], y, rtol=0, atol=TOL)
    # Deterministic tie break for roundoff-equivalent maxima.
    gap = np.linalg.norm(continuing[15:] - capped[15:], axis=1)
    choices = level(4)
    best = [w for w, g in zip(choices, gap) if g >= max(gap) - TOL]
    selected = best[0]
    i = index(selected)
    print(f"Estimated repeat shift: {-effects[0,1]:.6f}, multiplier: {ratio:.6f}")
    print(f"Ceiling learned from observed offsets: {cap:.6f}")
    print(f"Different predictions: {np.count_nonzero(gap > TOL)}/{len(gap)}")
    print(f"Largest gap: {max(gap):.6f} at {', '.join(best)}")
    print(f"Query: {selected}. Predicted vertical coordinates:")
    print(f"  continuing {continuing[i,1]:+.9f}, capped {capped[i,1]:+.9f}")
    return selected, continuing[i], capped[i], gap


def check_followup():
    """Check the single selected prediction, then verify the analytic counts."""
    p = trees(4)
    x = p[:, :4].copy()
    y = target(p[:15], True)
    word, a, b, gap = plan(x, y)
    measured = target(p[[index(word)]], True)[0]
    print(f"Original generator at {word}: {measured[1]:+.9f}")
    np.testing.assert_allclose(a, measured, rtol=0, atol=TOL)
    assert abs(b[1] - measured[1]) > TOL
    assert [w for w, g in zip(level(4), gap) if g > TOL] == ["LLLL", "RRRR"]
    assert abs(max(gap) - 0.32 * 0.72**2) < TOL


if __name__ == "__main__":
    check_followup()
    print()
    check_original()
