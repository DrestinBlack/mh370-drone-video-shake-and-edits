"""Check lag 36 after removing the constant odd-even component. Python 3 + NumPy."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
WEST = "https://raw.githubusercontent.com/MickWest/MH370x-Camera-Shake/439dfa72e73138f36c087e24973b69d95f1f7515/"
# Normalize line endings and remove leading/trailing whitespace before hashing.
HASHES = {
    "data/measured_shake.csv":
        "bcbd74fdce5169a3a86d2bebacf5e15a28ca74048a3aaa0ed69d3d392adab0e9",
    "aftereffects/runs/wiggle_values_10.5x253_20261205_113742.txt":
        "86d9d8e67517fab5975dfde946a70c5a359fb7f0700e0d27684e6cde74009184",
    "aftereffects/runs/wiggle_values_11.0.4x2_20261204_233516.txt":
        "841a2bfdfe185d066eda8cc99393a3376e4c5d4747e4797e5c7983fe9aa2cb78",
    "results/audit_steps.csv":
        "5ec54d55a538ab1bdce30acae770fe77240fef37ff9b2937e50a1d4439316926",
    "code/ae_noise.py":
        "78ea07b7b7ff92cd47563ac44290340a907edbba8b2ca781e9f780c25b058fb6",
}

def checked(path, source):
    raw = path.read_bytes() if path.exists() else urlopen(WEST + source, timeout=45).read()
    data = raw.decode().replace("\r\n", "\n").strip().encode()
    if sha256(data).hexdigest() != HASHES[source]:
        raise ValueError(f"Input mismatch: {source}")
    return data.decode()


def residual(x, parity=True, degree=0):
    t = np.linspace(-1, 1, len(x))
    columns = [t**k for k in range(degree + 1)]
    if parity:
        columns.append((-1.)**np.arange(len(x)))
    A = np.column_stack(columns)
    return x - A @ np.linalg.lstsq(A, x, rcond=None)[0]


def corr(x, y):
    return np.corrcoef(x, y)[0, 1]


def rotations(text):
    blocks = text.split("{count=276}")[1:3]
    z = np.array([np.fromstring(b.split("{end}")[0], sep=" ") for b in blocks])
    assert z.shape == (2, 276)
    return z[:, 36:]


def scan(x, pred, parity):
    # Project each candidate window separately. Since x is already residualized,
    # only the denominator needs candidate-specific group mean corrections.
    n = len(x)
    x = residual(x, parity)
    power = np.correlate(pred**2, np.ones(n), "valid")
    groups = 2 if parity else 1
    for k in range(groups):
        mask = (np.arange(n) % groups == k).astype(float)
        power -= np.correlate(pred, mask, "valid")**2 / mask.sum()
    r = np.correlate(pred, x, "valid") / np.sqrt(power * (x @ x))
    best = int(np.argmax(abs(r)))
    for k in [0, 36, len(r)-1, best]:
        direct = corr(x, residual(pred[k:k+n], parity))
        assert abs(direct - r[k]) < 1e-9
    return r, best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, help="Read West's three text files locally by basename")
    args = parser.parse_args()
    cache = args.inputs or ROOT / "out" / "parity_inputs"
    cache.mkdir(parents=True, exist_ok=True)
    inputs = {}
    for source in HASHES:
        if source.startswith(("code/", "results/")):
            path = ROOT / source
            if not path.is_file():
                raise FileNotFoundError(path)
        else:
            path = cache / Path(source).name
            if args.inputs and not path.exists():
                raise FileNotFoundError(path)
        inputs[source] = checked(path, source)
        if not path.exists():
            path.write_text(inputs[source] + "\n")
    from ae_noise import wiggle

    tracks = np.loadtxt(inputs["data/measured_shake.csv"].splitlines(),
                        delimiter=",", skiprows=1)[:, [1, 3]].T
    dumps = [rotations(s) for name, s in inputs.items() if name.startswith("aftereffects/")]
    assert len(dumps) == 2 and np.array_equal(*dumps)
    steps = np.loadtxt(inputs["results/audit_steps.csv"].splitlines(), delimiter=",", skiprows=1)
    assert steps.shape == (3281, 2) and tracks.shape == (2, 240)
    axes = ["vertical", "horizontal"]
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    with (out / "parity_positions.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["axis", "quadratic_both", "quadratic_and_parity_both",
                         "step_r", "step_r_without_parity", "track_parity_fraction",
                         "two_axis_all", "two_axis_mask_34_38"])
        t = np.arange(240)
        w = np.array([wiggle((t+36)/(24000/1001), 12+k, 10+k, 1+k) for k in (0, 1)]).T
        A = np.column_stack([w, np.ones(240), t/240, (t/240)**2])
        for name, x, y in zip(axes, tracks, dumps[0]):
            base = residual(x, False, 2)
            clean = residual(x, True, 2)
            dx, dy = np.diff(x), np.diff(y)
            # Separate diagnostic of West's unshifted two-axis fit and optional mask.
            beta = np.linalg.lstsq(A, x, rcond=None)[0]
            m = x - A[:, 2:] @ beta[2:]
            z = w @ beta[:2]
            keep = (t < 34) | (t > 38)
            vals = [corr(base, residual(y, False, 2)), corr(clean, residual(y, True, 2)),
                    corr(dx, dy), corr(residual(dx), residual(dy)), 1-clean.var()/base.var(),
                    corr(m, z), corr(m[keep], z[keep])]
            writer.writerow([name] + [f"{v:.8f}" for v in vals])

    intervals = [(0, 239), (0, 1488), (240, 1488), (240, 1319),
                 (1200, 1319), (1489, 3281), (0, 3281)]
    with (out / "parity_steps.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["first", "last", "axis", "fps", "delay", "parity_removed",
                         "r36", "rank36", "offsets", "best_offset"])
        for a, b in intervals:
            for j, name in enumerate(axes):
                freq = 12+j
                for rate, delay in [(24, 0), (24000/1001, 0), (24, .25)]:
                    count = round(4096*rate/freq)
                    t = (np.arange(count+b-a)+a+delay)/rate
                    pred = np.diff(wiggle(t, freq, 10+j, 1+j))
                    for remove in (False, True):
                        r, best = scan(steps[a:b, j], pred, remove)
                        assert len(r) == count
                        rank = 1 + np.count_nonzero(abs(r) > abs(r[36]))
                        writer.writerow([a, b, name, f"{rate:.8f}", delay, int(remove),
                                         f"{r[36]:.8f}", rank, count, best])
    for filename in ("parity_positions.csv", "parity_steps.csv"):
        reference = ROOT / "results" / filename
        if reference.is_file():
            assert (out / filename).read_text() == reference.read_text(), filename
            print("Matched", filename)
        else:
            print("Wrote", out / filename)


if __name__ == "__main__":
    main()
