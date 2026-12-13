"""Reproduce the exploratory grid shifts and diagnose design-rank loss.

Only 15 training rows enter each fit. The two triggers share the same
visible points and grid phases. Summary statistics are conditional on
full rank. No extra noise or clipping is applied.
"""
from collections import Counter
from fractions import Fraction

import numpy as np

from anchor_check import joint_fit, joint_system
from MissingView.worlds import index, target, trees
from phase_proof import PROBES, SHARED, check_inputs

SEED = 20261213
DRAWS = 1000


def training_data():
    points = trees(3)
    switched = points.copy()
    # Every turn after the first is either a repeat or a switch.
    switched[3:7, 4] = 1 - points[3:7, 4]
    switched[7:, 4] = 1.72 - points[7:, 4]
    return points[:, :4].copy(), (target(points, True), target(switched, True))


def sample():
    x, targets = training_data()
    # Two independent phase components for A/B, two for C. Each is shared
    # by all rows. The stream continues across scales.
    rng = np.random.Generator(np.random.PCG64(SEED))
    for scale in (30, 150):
        counts = Counter()
        ratios = [[], []]
        deficient = [[], []]
        for abx, aby, cx, cy in rng.random((DRAWS, 4)):
            visible = np.rint(scale*x + [abx, aby, abx, aby])
            design = np.column_stack([visible, np.ones(len(x))])
            rank = int(np.linalg.matrix_rank(design))
            counts[rank] += 1
            for i, t in enumerate(targets):
                y = np.rint(scale*t + [cx, cy])
                system, rhs, _ = joint_system(visible, y)
                coef, _, joint_rank, _ = np.linalg.lstsq(system, rhs, rcond=None)
                # Each output contributes a copy of the visible design.
                # Compare numerical rank to the theorem in phase_proof.py.
                assert joint_rank == 2*rank + 1
                if joint_rank == 11:
                    ratios[i].append(coef[-1])
                else:
                    deficient[i].append(coef[-1])
        print(f"{scale} px/unit | rank counts {dict(sorted(counts.items()))}")
        assert counts == ({3: 28, 4: 394, 5: 578} if scale == 30 else {5: 1000})
        for name, values, partial in zip(("repeats", "switches"), ratios, deficient):
            assert len(values) == counts[5]
            print(f"  {name} | conditional p05, p50, p95",
                  np.round(np.percentile(values, [5, 50, 95]), 6))
            if partial:
                print(f"  {name} | deficient camera, diagnostic ratio p05, p50, p95",
                      np.round(np.percentile(partial, [5, 50, 95]), 6))


def controls():
    x, targets = training_data()
    # Check the theorem's premises on the actual binary64 training inputs,
    # interpreted as exact numbers before scaling and rounding.
    probes = [index(w) for w in PROBES]
    for t, trigger in zip(targets, ("LL", "LR"), strict=True):
        raw = np.column_stack([x, t])
        rows = {w: tuple(map(Fraction, raw[index(w if w != "root" else "")]))
                for w in SHARED + PROBES}
        check_inputs(rows, trigger)

        # At one pixel/unit the first three anchors remain noncollinear,
        # yet all four offsets vanish. Test the solver's actual column.
        a = np.rint(x + [.3, 0, .3, 0])
        b = np.rint(t + [.7, 0])
        system, _, effects = joint_system(a, b)
        np.testing.assert_array_equal(effects, np.zeros_like(effects))
        assert not np.any(system[:, -1])

    # Use the unchanged joint_fit path at a fixed phase.
    for scale in (30, 150):
        for t in targets:
            a, b = np.rint(scale*x), np.rint(scale*t)
            system, _, effects = joint_system(a, b)
            pattern = system[:, -1].reshape(-1, 2)
            assert not np.any(pattern[:7])
            np.testing.assert_array_equal(pattern[probes], effects)
            try:
                _, ratio = joint_fit(a, b)
            except ValueError as exc:
                assert scale == 30 and "rank 9/11" in str(exc)
            else:
                assert scale == 150 and abs(ratio-.72) < .02
    # Numerical cross-check for the exact example in review/decay.py.
    # Vary only the multiplier applied to depth-three repeated turns.
    baseline = np.rint(150*targets[0])
    for gamma in (.712, .722):
        world = trees(3)
        world[[index(w) for w in ("LLL", "LRR", "RLL", "RRR")], 4] += gamma - .72
        np.testing.assert_array_equal(np.rint(150*target(world, True)), baseline)
    _, fitted = joint_fit(np.rint(150*x), baseline)
    assert .70823193 < fitted < .70823194

    # This is a violated precondition, not a test of estimation accuracy.
    perturbed = x.copy()
    perturbed[0, 2] += 1e-5
    try:
        joint_fit(perturbed, targets[0])
    except AssertionError:
        print("A/B equality guard rejected an independent 0.00001-unit change.")
    else:
        raise AssertionError("Expected a shared-plane violation")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    sample()
    controls()
