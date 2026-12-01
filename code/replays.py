"""Map the slow-motion replays (frames 2370-3131) to their source frames and measure the frame holds.
Each frame is compared (normalized correlation, 192x144 thumbnails of the picture area) with original frames 1225-1299.
Writes results/replays.json."""
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import gray_frames, check_video, save

check_video()
th = {}
for i, f in gray_frames(1225, 3131):
    if i < 1300 or i >= 2370:
        th[i] = cv2.resize(f, (192, 144), interpolation=cv2.INTER_AREA).ravel().astype(np.float64)
def z(v): v = v - v.mean(); return v / (np.linalg.norm(v) + 1e-9)
orig = list(range(1225, 1300)); O = np.stack([z(th[k]) for k in orig])
src = {}
for r in range(2370, 3132):
    v = th[r]
    if v.std() < 0.5:          # black frames between the replays
        continue
    c = O @ z(v); src[r] = (orig[int(c.argmax())], float(c.max()))
runs = []; prev = None
for r in sorted(src):
    s = src[r][0]
    if prev is not None and s == prev[1] and r == prev[2] + 1:
        prev[2] = r
    else:
        if prev: runs.append(prev)
        prev = [r, s, r]
runs.append(prev)
segments = []
for lo, hi, holds in (("replay 1", (2370, 2600), None), ("replay 2", (2600, 3132), None)):
    rr = [q for q in runs if hi[0] <= q[0] < hi[1]]
    lengths = [q[2] - q[0] + 1 for q in rr[1:-1]]           # inner holds (the first and last can be cut)
    seg = {"frames": [rr[0][0], rr[-1][2]], "source_frames": [rr[0][1], rr[-1][1]],
           "hold_lengths": sorted(set(lengths)), "holds_counted": len(lengths),
           "min_match": round(min(src[r][1] for r in range(rr[0][0], rr[-1][2] + 1) if r in src), 4)}
    segments.append(seg)
    print("%s: frames %d-%d show original frames %d-%d; inner hold lengths %s (%d holds); lowest match %.3f" % (
        lo, seg["frames"][0], seg["frames"][1], seg["source_frames"][0], seg["source_frames"][1], seg["hold_lengths"], len(lengths), seg["min_match"]))
save("replays.json", {"segments": segments})
