"""Broad search on our measurement: 49,600 settings (properties 3,4,5,6,10,11,12,28; first and second part; seeds 0-30;
1-25 Hz; 23.976, 24, 25 and 30 fps), each at every start frame of one noise cycle, 2014 noise. Writes the 12 best per
direction to results/search_top.json. About 20 minutes on 2 cores.  python3 code/search.py [--workers N]"""
import os, sys, itertools, json, argparse
import numpy as np
from multiprocessing import Pool
from numpy.lib.stride_tricks import sliding_window_view as swv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import DATA, RESULTS, detrend
from ae_noise import wiggle

own = np.loadtxt(os.path.join(DATA, "measured_shake.csv"), delimiter=",", skiprows=1)
UD, LR = detrend(own[:, 1]), detrend(own[:, 2])
M = np.stack([UD / np.linalg.norm(UD), LR / np.linalg.norm(LR)], 1)
GRID = list(itertools.product([3, 4, 5, 6, 10, 11, 12, 28], [0, 1], range(0, 31), range(1, 26), [24000 / 1001, 24.0, 25.0, 30.0]))

def job(c):
    prop, dim, seed, freq, fps = c
    period = int(4096 * fps / freq)
    x = wiggle(np.arange(period + 240) / fps, freq, prop, seed, dim=dim)
    Wn = swv(x, 240)[:period]; Wn = Wn - Wn.mean(1, keepdims=True)
    r = np.abs(Wn @ M) / np.linalg.norm(Wn, axis=1)[:, None]
    k = r.argmax(0)
    return (c, int(k[0]), float(r[k[0], 0]), int(k[1]), float(r[k[1], 1]))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--workers", type=int, default=os.cpu_count()); a = ap.parse_args()
    with Pool(a.workers) as p:
        res = p.map(job, GRID, chunksize=200)
    out = {"candidates": len(GRID)}
    for ax, i in (("up-down", 0), ("left-right", 1)):
        srt = sorted(res, key=lambda q: -q[2 + 2 * i])[:12]
        out[ax] = [dict(prop=q[0][0], dim=q[0][1], seed=q[0][2], freq=q[0][3], fps=round(q[0][4], 3),
                        start=q[1 + 2 * i], r=round(q[2 + 2 * i], 4)) for q in srt]
        b = out[ax][0]
        print("%s: best = property %d, seed %d, %d Hz, %.3f fps, start %d, r %.3f" % (ax, b["prop"], b["seed"], b["freq"], b["fps"], b["start"], b["r"]))
    json.dump(out, open(os.path.join(RESULTS, "search_top.json"), "w"), indent=1)
