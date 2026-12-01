"""For close-up frames, find the source frame (0-1300) and the zoom factor by multi-scale template matching
(zoom 1x to 8x in 31 steps; every second frame first, then every frame near the best). About 1 minute per close-up.
  python3 code/closeups.py [frame,frame,...]      writes results/closeups.json"""
import os, sys, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import VIDEO, check_video, save
V = VIDEO; W, H = 1280, 720
check_video()
tests = [int(v) for v in sys.argv[1].split(",")] if len(sys.argv) > 1 else [1506, 1542, 1686, 1758, 1830, 1938, 2046, 2118, 2154, 2226, 2298, 2334]
import json
_prev = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "closeups.json")
OUT = json.load(open(_prev)) if os.path.exists(_prev) and len(sys.argv) > 1 else {}
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", V, "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
orig, test = [], {}
for i in range(max(tests) + 1):
    b = p.stdout.read(W * H)
    f = np.frombuffer(b, np.uint8).reshape(H, W)[:, 160:1120]
    if i <= 1300:
        orig.append(cv2.resize(f, (480, 360), interpolation=cv2.INTER_AREA))
    if i in tests:
        test[i] = f.copy()
p.kill()
orig = np.stack(orig).astype(np.float32)
for t in tests:
    f = test[t]
    cols = np.where(f.max(0) > 25)[0]; rows = np.where(f.max(1) > 25)[0]       # drop black bars
    f = f[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1].astype(np.float32)
    best = (-1,)
    for Z in np.geomspace(1.0, 8.0, 31):
        tw, th = int(round(f.shape[1] / 2 / Z)), int(round(f.shape[0] / 2 / Z))
        if tw < 24 or th < 18 or tw > 480 or th > 360: continue
        tpl = cv2.resize(f, (tw, th), interpolation=cv2.INTER_AREA)
        for k in range(0, 1301, 2):
            r = cv2.matchTemplate(orig[k], tpl, cv2.TM_CCOEFF_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(r)
            if mx > best[0]: best = (mx, k, Z, loc)
    mx, k, Z, loc = best
    # refine source frame at the best zoom, every frame
    tw, th = int(round(f.shape[1] / 2 / Z)), int(round(f.shape[0] / 2 / Z))
    tpl = cv2.resize(f, (tw, th), interpolation=cv2.INTER_AREA)
    sc = [(cv2.minMaxLoc(cv2.matchTemplate(orig[j], tpl, cv2.TM_CCOEFF_NORMED))[1], j) for j in range(max(0, k - 3), min(1300, k + 4))]
    mx, k = max(sc)
    print("close-up %d: source frame %d, zoom %.2fx, match %.3f, crop at (%d,%d) in the half-res original" % (t, k, Z, mx, loc[0], loc[1]), flush=True)
    OUT[str(t)] = {"source": int(k), "zoom": round(float(Z), 2), "match": round(float(mx), 4)}
save("closeups.json", OUT)
