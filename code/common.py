"""Shared paths and helpers."""
import os, json, hashlib, subprocess
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO = os.path.join(ROOT, "videos", "drone.mp4")
RESULTS = os.path.join(ROOT, "results")
DATA = os.path.join(ROOT, "data")
VIDEO_SHA256 = "f11499cc30c23b6ab3cc3284bf601597c16f243e828b55d93a039fbecc07d251"
W, H = 1280, 720
FPS = 24000 / 1001.0


def check_video(path=VIDEO):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("video %s: SHA-256 %s" % (os.path.basename(path), "matches" if h == VIDEO_SHA256 else "DIFFERS (%s)" % h))


def gray_frames(first, last, crop_pillarbox=True, path=VIDEO):
    """Yield (index, 720x960 float32 picture area, or 720x1280) for frames first..last."""
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-frames:v", str(last + 1), "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    try:
        for i in range(last + 1):
            b = p.stdout.read(W * H)
            if len(b) < W * H:
                break
            if i >= first:
                f = np.frombuffer(b, np.uint8).reshape(H, W)
                yield i, (f[:, 160:1120] if crop_pillarbox else f).astype(np.float32)
    finally:
        p.stdout.close(); p.kill(); p.wait()


def save(name, obj):
    os.makedirs(RESULTS, exist_ok=True)
    json.dump(obj, open(os.path.join(RESULTS, name), "w"), indent=1)


def detrend(v):
    n = np.arange(len(v), dtype=float)
    v = v - np.polyval(np.polyfit(n, v, 2), n)
    return v - v.mean()
