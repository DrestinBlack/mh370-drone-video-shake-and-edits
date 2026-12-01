"""Is the wiggle shake present in frames 1290-1488? Validated first on four windows before the flash. Measure frame-to-frame motion (phase correlation of blurred
frames, fixed overlay removed), then score the two wiggles' predicted steps at every start frame of one cycle."""
import os, sys, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ae_noise import wiggle
from common import VIDEO, save
from numpy.lib.stride_tricks import sliding_window_view as swv
V = VIDEO; W, H = 1280, 720
RESULT = {}
def window(A, B):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", V, "-frames:v", str(B + 1), "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    fr = []
    for i in range(B + 1):
        f = np.frombuffer(p.stdout.read(W * H), np.uint8).reshape(H, W)[:, 160:1120].astype(np.float32)
        if i >= A - 1: fr.append(cv2.GaussianBlur(f, (0, 0), 3.0))
    p.wait()
    fr = np.stack(fr); fr -= fr.mean(0)                      # remove the screen-fixed overlay (reticle) and fixed patterns
    win = cv2.createHanningWindow((960, 720), cv2.CV_32F)
    steps = []; resp = []
    for k in range(1, len(fr)):
        (dx, dy), r = cv2.phaseCorrelate(fr[k - 1], fr[k], win)
        steps.append((dx, dy)); resp.append(r)
    steps = np.array(steps); resp = np.array(resp)
    frames = np.arange(A, B + 1)                              # step k is frame (A-1+k-1) -> (A-1+k)
    print("frames %d-%d: step SD x %.2f px, y %.2f px; median phase-correlation response %.3f" % (A, B, steps[:, 0].std(), steps[:, 1].std(), np.median(resp)))
    for name, fps, ph in (("23.976 fps", 24000 / 1001, 0.0), ("24 fps, +0.25 frame", 24.0, 0.25)):
        for axis, col, freq, prop, seed in (("up-down", 1, 12, 10, 1), ("left-right", 0, 13, 11, 2)):
            d = steps[:, col] - steps[:, col].mean()
            period = int(4096 * fps / freq)
            t = (np.arange(A - 1, A - 1 + period + len(d) + 1) + ph) / fps      # start s = video frame offset
            x = wiggle(t, freq, prop, seed)
            Wn = swv(np.diff(x), len(d))[:period]; Wn = Wn - Wn.mean(1, keepdims=True)
            r = np.abs(Wn @ d) / (np.linalg.norm(Wn, axis=1) * np.linalg.norm(d))
            print("  %-20s %-10s start 36: |r| %.3f, rank %d of %d; best elsewhere %.3f" % (
                name, axis, r[36], (r > r[36]).sum() + 1, period, np.delete(r, range(34, 39)).max()))
            if ph:
                RESULT.setdefault("%d-%d" % (A, B), {})[axis] = {"r_at_36": float(r[36]), "rank": int((r > r[36]).sum() + 1), "starts": period}
    mad = lambda v: 1.4826 * np.median(np.abs(v - np.median(v)))
    print("  robust step size (MAD): x %.2f px, y %.2f px" % (mad(steps[:, 0]), mad(steps[:, 1])))
    RESULT.setdefault("%d-%d" % (A, B), {})["step_mad_px"] = {"x": float(mad(steps[:, 0])), "y": float(mad(steps[:, 1]))}

for A, B in ((1, 239), (600, 719), (1080, 1199), (1160, 1277), (1290, 1488)):
    window(A, B)
save("gap_check.json", RESULT)
