"""Compare a unique least-squares answer to a set of generating parameters.

Uses the 15 printed rows, the repeat trigger, 150 pixels/unit, zero phases
and rounding to nearest with ties to even. All calculations are rational.
"""
from fractions import Fraction as Q

from audit import WORDS, data, dot, inverse_and_det

SCALE = 150
REFERENCE = Q("0.72")
STEP = Q("0.32")
PAIR = ("LL", "LR", "RL", "RR")


def responds(w):
    return len(w) == 3 and w[-1] == w[-2]


def observe(rows, gamma):
    pixels = {}
    for w, row in rows.items():
        shift = STEP * (gamma - REFERENCE) if responds(w) else 0
        pixels[w] = tuple(Q(round(SCALE * v)) for v in row[:5] + (row[5] - shift,))
    return pixels


def compatible(rows, pixels):
    """Intersect the four bins after solving for the multiplier."""
    lower, upper = [], []
    for w, row in rows.items():
        if responds(w):
            pixel = pixels[w][5]
            center = REFERENCE + (SCALE*row[5] - pixel) / (SCALE*STEP)
            radius = 1 / (2*SCALE*STEP)
            lower.append(center - radius)
            upper.append(center + radius)
    assert len(lower) == 4
    lo, hi = max(lower), min(upper)
    assert lo < REFERENCE < hi
    # The lower endpoint hits an even bin and the upper one hits an odd bin.
    assert observe(rows, lo) == pixels and observe(rows, hi) != pixels
    return lo, hi


def fit(pixels):
    """Rebuild joint_system and solve its normal equations over Q."""
    design = {w: row[:4] + (Q(1),) for w, row in pixels.items()}
    anchors = ("root", "L", "R")

    def plane(w):
        return design[w][:2] + (Q(1),)

    inv, _ = inverse_and_det([plane(w) for w in anchors])
    system, rhs = [], []
    for axis in range(2):
        y = {w: row[4+axis] for w, row in pixels.items()}
        weights = [dot(row, [y[w] for w in anchors]) for row in inv]
        effects = {w: y[w] - dot(plane(w), weights) for w in PAIR}
        # Group camera columns and equations by output axis.
        for w, row in design.items():
            camera = [Q(0)] * 10
            camera[5*axis:5*axis+5] = row
            pattern = effects[w[-2:]] if len(w) == 3 else Q(0)
            system.append(camera + [pattern])
            rhs.append(y[w] - effects.get(w[:2], Q(0)))

    columns = list(zip(*system, strict=True))
    gram = [[dot(a, b) for b in columns] for a in columns]
    inverse, determinant = inverse_and_det(gram)
    assert len(columns) == 11 and determinant > 0
    return dot(inverse[-1], [dot(column, rhs) for column in columns])


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    rows = {w: row for w, row in data().items() if w not in WORDS}
    assert len(rows) == 15
    pixels = observe(rows, REFERENCE)
    lo, hi = compatible(rows, pixels)
    estimate = fit(pixels)
    assert Q(".71131122") < lo < Q(".71131123") < Q(".712")
    assert Q(".722") < Q(".72279405") < hi < Q(".72279406")
    assert Q(".70823193") < estimate < Q(".70823194") < lo
    assert observe(rows, estimate) != pixels
    print(f"150 px/unit, zero phases, repeat trigger. Compatible with fixed baseline: "
          f"[{float(lo):.10f}, {float(hi):.10f}).")
    print(f"Full rank 11. Unique joint least-squares decay: {float(estimate):.10f}.")


if __name__ == "__main__":
    main()
