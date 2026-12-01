"""Graphic: the zoomed close-ups are digital blow-ups of finished frames (fine zoom refit, then draw)."""
import os, sys, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import VIDEO, ROOT
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

V = VIDEO; W, H = 1280, 720
PAIRS = [(1686, 443), (2226, 838)]
need = sorted({a for p in PAIRS for a in p})
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", V, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
fr = {}
for i in range(max(need) + 1):
    b = p.stdout.read(W * H * 3)
    if i in need:
        fr[i] = np.frombuffer(b, np.uint8).reshape(H, W, 3)[:, 160:1120].copy()
p.kill()

def fit(close, src):
    g = cv2.cvtColor(close, cv2.COLOR_RGB2GRAY).astype(np.float32)
    cols = np.where(g.max(0) > 25)[0]; rows = np.where(g.max(1) > 25)[0]
    c0, c1, r0, r1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
    g = g[r0:r1, c0:c1]
    s = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY).astype(np.float32)
    best = (-1,)
    for Z in np.arange(4.0, 8.01, 0.02):
        tw, th = int(round(g.shape[1] / Z)), int(round(g.shape[0] / Z))
        r = cv2.matchTemplate(s, cv2.resize(g, (tw, th), interpolation=cv2.INTER_AREA), cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        if mx > best[0]: best = (mx, Z, loc, tw, th)
    mx, Z, loc, tw, th = best
    # box of the whole close-up frame (including black part) in source coordinates
    x0 = loc[0] - c0 / Z; y0 = loc[1] - r0 / Z
    return mx, Z, (x0, y0, 960 / Z, 720 / Z), (c0, c1)

fig, axes = plt.subplots(2, 2, figsize=(16, 14), facecolor="#111")
for row, (cu, src) in enumerate(PAIRS):
    mx, Z, (x0, y0, bw, bh), (c0, c1) = fit(fr[cu], fr[src])
    print("close-up %d <- frame %d: zoom %.2fx, match %.3f, box x %.0f-%.0f y %.0f-%.0f" % (cu, src, Z, mx, x0, x0 + bw, y0, y0 + bh))
    a = axes[row, 0]; b = axes[row, 1]
    a.imshow(fr[src]); a.add_patch(Rectangle((x0, y0), bw, bh, fill=False, ec="#ffd400", lw=3))
    a.set_title("Original frame %d (full picture)" % src, color="w", fontsize=17, pad=10)
    b.imshow(fr[cu])
    b.set_title("Close-up frame %d = yellow box enlarged %.1fx (match %.3f)" % (cu, Z, mx), color="w", fontsize=17, pad=10)
    for ax in (a, b):
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values(): s.set_color("#ffd400" if ax is b else "#555"); s.set_linewidth(3 if ax is b else 1)
    if row == 0:
        a.set_xlim(-2, 962); a.set_ylim(722, -2)
        b.annotate("reticle line,\nenlarged with the picture", xy=(646, 650), xytext=(330, 560), color="#ffd400", fontsize=15,
                   arrowprops=dict(arrowstyle="->", color="#ffd400", lw=2.5))
    else:
        a.set_xlim(-2, 1080); a.set_ylim(722, -2); a.set_facecolor("#111")
        a.add_patch(Rectangle((0, 0), 960, 720, fill=False, ec="#888", lw=1.5, ls="--"))
        a.text(964, 30, "frame\nedge", color="#aaa", fontsize=12)
        a.annotate("the box runs past\nthe edge of the frame", xy=(1000, y0 + bh * 0.8), xytext=(560, 560),
                   color="#ffd400", fontsize=15, arrowprops=dict(arrowstyle="->", color="#ffd400", lw=2.5))
        b.text((c1 + 960) / 2, 360, "Black: beyond the edge\nof the original frame.\n\nA real camera zoom\ncan't show this.",
               color="#ffd400", fontsize=16, ha="center", va="center")
fig.suptitle("MH370 \"drone\" video: the orb close-ups are blow-ups of the finished video, not a camera zoom",
             color="w", fontsize=21, y=0.985)
fig.text(0.5, 0.012, "Each close-up was found inside an earlier frame of the same video by multi-scale image matching (1.0 = identical). "
         "The on-screen reticle is enlarged along with the picture.", color="#bbb", ha="center", fontsize=13)
plt.tight_layout(rect=(0, 0.03, 1, 0.96), h_pad=4)
plt.savefig(os.path.join(ROOT, "figures", "zoom_blowups.png"), dpi=110, facecolor=fig.get_facecolor())
print("saved")
