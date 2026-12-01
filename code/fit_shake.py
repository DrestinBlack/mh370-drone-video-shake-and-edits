"""Test the two wiggle() expressions (X Rotation seed 1 12 Hz; Y Rotation seed 2 13 Hz; 23.976 fps timeline whose
frame 36 is the video's first frame) against our measurement (data/measured_shake.csv) and, for comparison,
Mick West's (data/mick_measured_shake.csv). Fit: two sizes per direction plus a slow drift (parabola).
Also: rank of start frame 36 among all start frames of one noise cycle, a chance level from random settings,
and ChatGPT's Zoom candidate. Writes results/fit.json.
  python3 code/fit_shake.py [--random N]"""
import os, sys, argparse
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, FPS, save, detrend
from ae_noise import wiggle

ap = argparse.ArgumentParser(); ap.add_argument("--random", type=int, default=2000); a = ap.parse_args()
n = np.arange(240)
own = np.loadtxt(os.path.join(DATA, "measured_shake.csv"), delimiter=",", skiprows=1)
mick = np.genfromtxt(os.path.join(DATA, "mick_measured_shake.csv"), delimiter=",", names=True)
M = {"own": {"ud": own[:, 1], "lr": own[:, 2]}, "mick": {"ud": mick["wing_y"], "lr": mick["nose_x"]}}
S = {"ud": dict(freq=12, prop=10, seed=1), "lr": dict(freq=13, prop=11, seed=2)}

def series(axis, buggy=True, start=36, fps=FPS):
    s = S[axis]; return wiggle((n + start) / fps, s["freq"], s["prop"], s["seed"], buggy=buggy)

def fit(raw, own_s, oth_s):
    k = n / 240.0
    A = np.stack([own_s, oth_s, np.ones(240), k, k * k], 1)
    co = np.linalg.lstsq(A, raw, rcond=None)[0]
    return float(abs(np.corrcoef(raw - A[:, 2:] @ co[2:], A[:, :2] @ co[:2])[0, 1]))

out = {}
for meas in ("own", "mick"):
    for buggy, ver in ((True, "2014"), (False, "2026")):
        ud, lr = series("ud", buggy), series("lr", buggy)
        out["fit %s %s" % (meas, ver)] = {"updown": fit(M[meas]["ud"], ud, lr), "leftright": fit(M[meas]["lr"], lr, ud)}
        print("fit, %-4s measurement, %s noise: up-down r %.3f, left-right r %.3f" % (meas, ver, *out["fit %s %s" % (meas, ver)].values()))

def scan(m, freq, prop, seed, buggy=True, fps=FPS):
    period = int(4096 * fps / freq)
    x = wiggle(np.arange(period + 240) / fps, freq, prop, seed, buggy=buggy)
    Wn = swv(x, 240)[:period]; Wn = Wn - Wn.mean(1, keepdims=True)
    return np.abs(Wn @ m) / (np.linalg.norm(Wn, axis=1) * np.linalg.norm(m))

for axis in ("ud", "lr"):
    m = detrend(M["own"][axis]); r = scan(m, **S[axis])
    far = r[np.abs(np.arange(len(r)) - 36) > 2]
    out["rank %s" % axis] = {"r_at_36": float(r[36]), "rank": int((r > r[36]).sum() + 1), "starts": len(r), "best_elsewhere": float(far.max())}
    print("own measurement, %s: start 36 r %.3f, rank %d of %d, best more than 2 frames away %.3f" % (axis, r[36], out["rank %s" % axis]["rank"], len(r), far.max()))

rng = np.random.default_rng(7); props = [3, 4, 5, 6, 10, 11, 12, 28]
best = {"ud": [], "lr": []}
for _ in range(a.random):
    f, p, s = float(rng.integers(1, 26)), int(rng.choice(props)), int(rng.integers(0, 201))
    for axis in ("ud", "lr"):
        best[axis].append(float(scan(detrend(M["own"][axis]), f, p, s).max()))
out["random"] = {"settings": a.random, "best_updown": max(best["ud"]), "best_leftright": max(best["lr"])}
print("chance: %d random settings at every start frame: best up-down %.3f, left-right %.3f" % (a.random, max(best["ud"]), max(best["lr"])))

z = wiggle((n + 24) / 24.0, 12, 12, 8)          # ChatGPT's Stage 2 Zoom candidate
out["chatgpt zoom"] = {"updown": float(np.corrcoef(detrend(M["own"]["ud"]), z)[0, 1]), "leftright": float(np.corrcoef(detrend(M["own"]["lr"]), z)[0, 1])}
print("ChatGPT's Zoom candidate on our measurement: up-down r %+.3f, left-right r %+.3f" % tuple(out["chatgpt zoom"].values()))
save("fit.json", out)
