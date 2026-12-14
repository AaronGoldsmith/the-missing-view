"""Check the published experiment without modifying any reference results."""
import argparse
import csv
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from ask import predictions

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "MissingView"


def run(script):
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    result = subprocess.run([sys.executable, str(script)], cwd=script.parent, env=env,
                            text=True, stdout=subprocess.PIPE, check=True)
    return result.stdout


def check_review():
    """Check the blind file before evaluating the key or the selected point."""
    import numpy as np
    from MissingView.worlds import index, target, trees
    from one_more_turn import level, plan

    review = ROOT / "review"
    blind = (review / "Blind-Review.md").read_text(encoding="utf-8")
    data = blind.split("```csv\n")[1].split("```")[0]
    rows = list(csv.reader(io.StringIO(data)))[1:]
    assert len(rows) == 31 and all(len(r) == 7 for r in rows)
    assert [r[0] for r in rows] == ["root"] + sum([level(i) for i in range(1, 5)], [])
    assert all(r[5:] == ["", ""] for r in rows[15:])
    x = np.array([r[1:5] for r in rows], float)
    y = np.array([r[5:] for r in rows[:15]], float)
    name, selected, _, gaps = plan(x, y)
    with (review / "answers.csv").open(encoding="utf-8", newline="") as handle:
        key = list(csv.reader(handle))[1:]
    assert [r[0] for r in key] == level(4)
    truth = np.vstack([y, np.array([r[1:] for r in key], float)])
    points = trees(4)
    np.testing.assert_allclose(x, points[:, :4], atol=1e-10, rtol=0)
    np.testing.assert_allclose(truth, target(points, True), atol=1e-10, rtol=0)
    np.testing.assert_allclose(selected, truth[index(name)], atol=1e-10, rtol=0)
    exact = [float(a-b) for a, b in map(predictions, level(4))]
    np.testing.assert_allclose(gaps, exact, atol=1e-10, rtol=0)
    assert sum(v > 0 for v in exact) == 2
    print("PASS   Blind inputs, answer key and all 16 exact predictions")


def check_reference():
    """Regenerate numerical outputs in isolation and compare all saved fields."""
    import numpy as np

    def compare(a, b):
        if isinstance(a, dict):
            assert a.keys() == b.keys()
            for key in a:
                compare(a[key], b[key])
        elif isinstance(a, (int, str)):
            assert a == b
        else:
            np.testing.assert_allclose(a, b, rtol=1e-7, atol=1e-10)

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for script in ("worlds.py", "infer.py", "test.py", "forecast.py"):
            shutil.copyfile(SOURCE / script, work / script)
        run(work / "test.py")
        run(work / "forecast.py")
        for filename in ("results.json", "forecast.json"):
            saved = json.loads((SOURCE / filename).read_text(encoding="utf-8"))
            fresh = json.loads((work / filename).read_text(encoding="utf-8"))
            compare(saved, fresh)
        for filename in ("landmarks.csv", "trials.csv"):
            def read(folder):
                with (folder / filename).open(newline="", encoding="utf-8") as handle:
                    return list(csv.reader(handle))
            a, b = read(SOURCE), read(work)
            assert a[0] == b[0] and [r[0] for r in a] == [r[0] for r in b]
            np.testing.assert_allclose(np.array([r[1:] for r in a[1:]], float),
                                       np.array([r[1:] for r in b[1:]], float),
                                       rtol=1e-7, atol=1e-9)
    print("PASS   Original predictions, rounded pixels and synthetic controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proofs", action="store_true", help="run only standard-library checks")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O or PYTHONOPTIMIZE to enable assertions.")
    for script in ("certify.py", "pixel_proof.py"):
        print(run(SOURCE / script).rstrip())
    print(run(ROOT / "review" / "audit.py").rstrip())
    print(run(ROOT / "phase_proof.py").rstrip())
    print(run(ROOT / "review" / "decay.py").rstrip())
    print(run(ROOT / "review" / "queries.py").rstrip())
    print(run(ROOT / "review" / "sweep.py").rstrip())
    print(run(ROOT / "review" / "hypothesis.py").rstrip())
    if not args.proofs:
        check_reference()
        check_review()
        for script in ("one_more_turn.py", "anchor_check.py", "grid_check.py"):
            print(run(ROOT / script).rstrip())
    print("All requested checks passed.")


if __name__ == "__main__":
    main()
