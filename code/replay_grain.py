"""Which grain do the replay frames carry? Our own Add Grain generator (code/addgrain_noise.py), decoding, residuals,
prediction and scoring.
A: replay frame carries its source frame's grain (number = source + 36)
B: grain added after the slow-down (number = replay frame + 36)
Controls: grain numbers shifted by d = -24..24 (d = 0 is the hypothesis), pooled over frames."""
import os, sys, subprocess, time
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from addgrain_noise import raw_noise
from common import VIDEO, check_video, save

V = VIDEO
check_video()
W, H = 1280, 720; CW, CH = 640, 360
R0, R1, C0, C1 = 100, 200, 90, 550          # Cb crop (rows, cols), inside the picture area
pairs = [(2381 + 5 * j, 1244 + j) for j in range(37)] + [(2622 + 20 * j, 1263 + j) for j in range(18)]
originals = [(s, s) for s in range(1244, 1281, 3)]
keep = {f for f, _ in pairs} | {s for s, _ in originals}

def bandpass(img):
    img = img.astype(np.float32)
    return cv2.GaussianBlur(img, (0, 0), 0.6) - cv2.GaussianBlur(img, (0, 0), 2.5)

p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", V, "-frames:v", "3140", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"],
                     stdout=subprocess.PIPE)
fsize = W * H + 2 * CW * CH
acc = np.zeros((CH, CW)); n = 0; kept = {}
for i in range(3140):
    b = p.stdout.read(fsize)
    if len(b) < fsize: break
    U = np.frombuffer(b, np.uint8, CW * CH, W * H).reshape(CH, CW)
    r = bandpass(U)
    if i <= 1488: acc += r; n += 1
    if i in keep: kept[i] = r
p.wait()
mean = acc / n
mask = np.abs(mean) > 5 * np.median(np.abs(mean))
RES = {}
for i, r in kept.items():
    r = r - mean; r[mask] = 0; RES[i] = r[R0:R1, C0:C1].astype(np.float64)

M = 6                                         # margin in Cb pixels for the filters
CACHE = {}
def pred(F):
    if F not in CACHE:
        gx0, gy0 = 3 * (C0 - M), 3 * (R0 - M)
        gw, gh = 3 * (C1 - C0 + 2 * M), 3 * (R1 - R0 + 2 * M)
        raw = raw_noise(F, 0, gx0, gy0, gw, gh).astype(np.float32)
        chans = []
        for c in range(3):
            g = cv2.GaussianBlur(raw[..., c], (0, 0), 1.0)
            g = cv2.resize(g, (gw // 3, gh // 3), interpolation=cv2.INTER_AREA)   # 3 grain px = 1 Cb px
            chans.append(bandpass(g)[M:-M, M:-M].ravel())
        Q = np.stack(chans, 1).astype(np.float64)
        CACHE[F] = Q - Q.mean(0)
    return CACHE[F]

def score(f, F):
    y = RES[f].ravel(); y = y - y.mean()
    Q = pred(F)
    c, *_ = np.linalg.lstsq(Q, y, rcond=None)
    q = Q @ c
    return float(q @ y / (np.linalg.norm(q) * np.linalg.norm(y) + 1e-12))

D = list(range(-24, 25))
def run(label, items, hyp):
    t0 = time.time()
    S = np.array([[score(f, hyp(f, s) + d) for d in D] for f, s in items])
    m = S.mean(0); k0 = D.index(0); ctrl = np.delete(m, k0)
    z = (m[k0] - ctrl.mean()) / ctrl.std()
    print("%-36s frames %2d | NCC at hypothesis %.4f | controls %.4f +- %.4f | z %5.1f | best shift %+d | %.0fs" % (
        label, len(items), m[k0], ctrl.mean(), ctrl.std(), z, D[int(m.argmax())], time.time() - t0), flush=True)
    return {"frames": len(items), "ncc": float(m[k0]), "control_mean": float(ctrl.mean()), "control_sd": float(ctrl.std()),
            "z": float(z), "best_shift": D[int(m.argmax())]}

r1p = [q for q in pairs if q[0] < 2600]; r2p = [q for q in pairs if q[0] > 2600]
out = {}
out["originals"] = run("originals (number = frame + 36)", originals, lambda f, s: f + 36)
out["replay1 source grain"] = run("replay 1, A: source + 36", r1p, lambda f, s: s + 36)
out["replay2 source grain"] = run("replay 2, A: source + 36", r2p, lambda f, s: s + 36)
out["replay1 new grain"] = run("replay 1, B: replay frame + 36", r1p, lambda f, s: f + 36)
out["replay2 new grain"] = run("replay 2, B: replay frame + 36", r2p, lambda f, s: f + 36)
save("replay_grain.json", out)
