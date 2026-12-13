"""Swap repeats for switches, keeping the original estimator unchanged as a baseline.

A second estimator exploits equality of both views through depth two.
It assumes zero correction at the root and depth one, a constant vector
per pair at depth two and geometric decay thereafter. It uses 15 targets.
"""
import numpy as np

from MissingView.worlds import trees, target
from MissingView.infer import infer_pair_effect, predict
from one_more_turn import ANCHORS, index


def joint_system(x, y):
    """Build the 30 by 11 linear system conditional on the first seven rows."""
    if y.shape != (15, 2):
        raise ValueError("Expected target rows through depth three")
    np.testing.assert_allclose(x[:7, :2], x[:7, 2:], rtol=0, atol=1e-12)
    # On the shared plane, the affine map is fixed by the first three rows.
    shared = np.column_stack([x[:7, :2], np.ones(7)])
    on_plane = np.linalg.solve(shared[:3], y[:3])
    effects = y[3:7] - shared[3:7] @ on_plane

    # Remaining unknowns: 4 weights and a bias per output, plus a common ratio.
    # A depth-three node inherits its parent's level-two offset and adds
    # the offset of the newest pair multiplied by the unknown ratio.
    inherited = np.zeros_like(y)
    inherited[3:7] = effects
    inherited[7:15] = np.repeat(effects, 2, axis=0)
    pattern = np.zeros_like(y)
    pattern[7:15] = np.tile(effects, (2, 1))
    design = np.column_stack([x[:15], np.ones(15)])
    system = np.column_stack([np.kron(design, np.eye(2)), pattern.ravel()])
    return system, (y - inherited).ravel(), effects


def joint_fit(x, y):
    system, rhs, effects = joint_system(x, y)
    coeff, _, rank, _ = np.linalg.lstsq(system, rhs, rcond=None)
    if rank != 11:
        raise ValueError(f"Parameters underdetermined, design rank {rank}/11")
    camera = coeff[:-1].reshape(5, 2)
    ratio = float(coeff[-1])
    offsets = np.zeros((len(x), 2))
    for d in range(2, len(x).bit_length()):
        start, stop = 2**d - 1, 2**(d+1) - 1
        parents = np.repeat(offsets[2**(d-1)-1:start], 2, axis=0)
        offsets[start:stop] = parents + np.tile(effects, (2**(d-2), 1)) * ratio**(d-2)
    return x @ camera[:4] + camera[4] + offsets, ratio


def run():
    p = trees(17)
    x = p[:, :4].copy()
    # At each level, every pair either repeats or switches. Subtract the
    # repeat sum from the total possible weight to obtain the switch sum.
    switch = p.copy()
    for d in range(2, 18):
        rows = slice(2**d - 1, 2**(d+1) - 1)
        switch[rows, 4] = sum(0.72**k for k in range(d-1)) - p[rows, 4]
    for label, world in [("repeats", p), ("switches", switch)]:
        train = target(world[:15], True)
        anchors = np.array([index(w) for w in ANCHORS])
        base, _ = predict(x, anchors, train[anchors])
        original, _, old_ratio = infer_pair_effect(base, train)
        joint, new_ratio = joint_fit(x, train)
        truth = target(world[15:], True)
        for name, pred, ratio in [("original", original, old_ratio), ("joint", joint, new_ratio)]:
            delta = pred[15:] - truth
            rms = np.sqrt(np.mean(np.sum(delta**2, axis=1)))
            print(f"{label:8}  {name:8}  multiplier {ratio: .6f}  held-out RMS {rms:.8g}")
            if name == "joint" or label == "repeats":
                assert abs(ratio - .72) < 1e-9 and rms < 1e-9
            else:
                assert abs(ratio + .14) < 1e-9 and rms > 2


if __name__ == "__main__":
    run()
