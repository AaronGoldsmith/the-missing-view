"""Optimal fixed and adaptive costs over all shared grid phases."""
import argparse
import csv
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from math import floor
from pathlib import Path
import sys

from queries import HALF, LAWS, WORDS, predictions

# Each reflected pair gives identical heights for every law (checked in predictions).
PATHS = tuple(w for w in WORDS if w.startswith("L"))
ALL = tuple(range(len(PATHS)))
REPORT = Path(__file__).with_name("sweep.csv")
HEADER = ("pixels_per_unit", "fixed_worst", "adaptive_worst", "fixed_mean",
          "adaptive_mean", "mean_saving")


def transcripts(heights, scale):
    """Yield each possible pixel vector and the exact length of its phase interval."""
    shifted = [scale * y + HALF for y in heights]
    cuts = sorted({Q(0), Q(1)} | {-y % 1 for y in shifted})
    for lo, hi in zip(cuts, cuts[1:]):
        # At a boundary the upper pixel already applies, even on negative inputs.
        yield tuple(floor(y + lo) for y in shifted), hi - lo


def worlds(table, scale):
    for law in LAWS:
        for pixels, weight in transcripts([table[w][law] for w in PATHS], scale):
            yield law, pixels, weight / len(LAWS)


def costs(table, scale):
    """Minimize worst depth and mean depth separately. Return None on collision."""
    laws, replies, mass = zip(*worlds(table, scale))
    assert sum(mass) == 1
    if len(set(replies)) < len(replies):
        # Within a law every boundary increases at least one pixel.
        assert len(set(zip(laws, replies))) == len(laws)
        return None

    def partition(rows, columns):
        groups = defaultdict(list)
        for i in rows:
            groups[tuple(replies[i][j] for j in columns)].append(i)
        return [tuple(g) for g in groups.values() if len({laws[i] for i in g}) > 1]

    rows = tuple(range(len(laws)))

    @lru_cache(None)
    def fixed(used):
        pending = partition(rows, used)
        if not pending:
            return 0, Q(0)
        # One common next column for all unresolved histories. Charge only
        # their probability mass, since resolved histories can stop early.
        charge = sum(mass[i] for group in pending for i in group)
        options = [fixed(used | {j}) for j in ALL if j not in used]
        return 1 + min(d for d, _ in options), charge + min(m for _, m in options)

    @lru_cache(None)
    def adaptive(group):
        options = []
        for j in ALL:
            children = partition(group, (j,))
            if children == [group]:
                continue  # Also excludes all previously read columns.
            branches = [adaptive(child) for child in children]
            options.append((max((d for d, _ in branches), default=0),
                            sum((m for _, m in branches), Q(0))))
        charge = sum(mass[i] for i in group)
        return 1 + min(d for d, _ in options), charge + min(m for _, m in options)

    f, fm = fixed(frozenset())
    a, am = adaptive(rows)
    assert a <= f and am <= fm
    return f, a, fm, am


def sweep():
    table = predictions()
    for scale in range(20, 61):
        result = costs(table, scale)
        if result is None:
            yield [str(scale), "impossible", "impossible", "", "", ""]
        else:
            f, a, fm, am = result
            yield [str(scale), str(f), str(a), *(f"{float(x):.6f}" for x in (fm, am, fm-am))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", action="store_true", help="print a fresh CSV to stdout")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run with assertions enabled.")
    rows = list(sweep())
    if args.csv:
        csv.writer(sys.stdout, lineterminator="\n").writerows([HEADER, *rows])
        return
    with REPORT.open(encoding="utf-8", newline="") as f:
        assert list(csv.reader(f)) == [list(HEADER), *rows]
    assert [int(r[0]) for r in rows if r[1] != r[2]] == [30, 35]
    assert sum(r[1] == "impossible" for r in rows) == 8
    assert rows[4][1:3] == ["4", "4"] and rows[5][1] == "impossible"
    table = predictions()
    for scale, g, l in [(25, ".81", ".37"), (29, ".99", ".52")]:
        assert all(floor(scale * row["G"] + Q(g) + HALF) ==
                   floor(scale * row["L"] + Q(l) + HALF) for row in table.values())
    print("PASS   41 scales, 8 impossible, adaptive worst-case savings at 30 and 35")
    print("       At 30, mean readings (fixed, adaptive, saving):", *rows[10][3:])


if __name__ == "__main__":
    main()
