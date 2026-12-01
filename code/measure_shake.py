"""Measure the camera shake in frames 0-239 by phase correlation of image patches (a different method from Mick West's
edge crossings). Coordinates are those of the full 1280x720 frame. Up-down: vertical shift of the drone's wing band
(rows 30-164, columns 220-1079, vertical gradient of the blurred image). Left-right: horizontal shift of the nose
(rows 240-659, columns 160-419).
Each frame is registered to frame 0. Writes data/measured_shake.csv."""
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import gray_frames, check_video, DATA

check_video()
WING = (slice(30, 165), slice(220, 1080))
NOSE = (slice(240, 660), slice(160, 420))
gy = lambda im: cv2.Sobel(cv2.GaussianBlur(im, (0, 0), 1.5), cv2.CV_32F, 0, 1)
ref_w = ref_n = None; rows = []
for i, f in gray_frames(0, 239, crop_pillarbox=False):
    w, n = gy(f[WING]), f[NOSE]
    if ref_w is None:
        ref_w, ref_n = w, n
        win_w = cv2.createHanningWindow(w.shape[::-1], cv2.CV_32F)
        win_n = cv2.createHanningWindow(n.shape[::-1], cv2.CV_32F)
    dy = cv2.phaseCorrelate(ref_w, w, win_w)[0][1]
    dx = cv2.phaseCorrelate(ref_n, n, win_n)[0][0]
    rows.append((i, dy, dx))
os.makedirs(DATA, exist_ok=True)
np.savetxt(os.path.join(DATA, "measured_shake.csv"), np.array(rows), delimiter=",", fmt=["%d", "%.5f", "%.5f"],
           header="frame,updown_px,leftright_px", comments="")
print("wrote data/measured_shake.csv (%d frames)" % len(rows))
