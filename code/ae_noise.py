"""After Effects wiggle() and its noise, written for this repository from Ken Perlin's reference noise3 and the machine
code of After Effects CC 12.2.1 (BEE.dylib, SHA-256 994fe3ef...8e0): the 2014 table reads its gradient numbers as
unsigned 32-bit values (buggy=True) and scales by 3.0; the later table (buggy=False) is signed and scales by 2.4.
wiggle(t, freq, prop, seed, dim) gives what wiggle(freq, 1) adds to one part of a property at times t (seconds);
prop: property number (10 = X Rotation, 11 = Y Rotation, 12 = Zoom, 3 = Position, ...); seed: layer number minus 1."""
import numpy as np

N = 4096
SEED0 = 0x496347CD


def build(buggy):
    s = SEED0
    grad = np.empty((N, 3))
    for i in range(N):
        comp = []
        for _ in range(3):
            s = (s * 1103515245 + 12345) % 2**32
            v = ((s & 0x1FFF) - 4096) % 2**32 if buggy else (s & 0x1FFF) - 4096
            comp.append(v / 4096.0)
        comp = np.array(comp)
        grad[i] = comp / np.sqrt((comp ** 2).sum())
    perm = np.arange(N)
    for i in range(N - 1, 0, -1):
        s = (s * 1103515245 + 12345) % 2**32
        j = s & 0xFFF
        perm[i], perm[j] = perm[j], perm[i]
    P = np.concatenate([perm, perm, perm[:2]])
    G = np.concatenate([grad, grad, grad[:2]])
    return G, P


TAB = {True: build(True), False: build(False)}


def noise(x, y, z, buggy=True):
    G, P = TAB[buggy]
    pts = [np.asarray(v, float) + 65536.0 for v in np.broadcast_arrays(x, y, z)]
    I = [np.floor(v).astype(np.int64) for v in pts]   # all positive, so floor == trunc
    F = [v - i for v, i in zip(pts, I)]
    b0 = [i & (N - 1) for i in I]
    b1 = [(i + 1) & (N - 1) for i in I]
    S = [f * f * (3 - 2 * f) for f in F]
    def corner(ix, iy, iz, ox, oy, oz):
        g = G[P[P[ix] + iy] + iz]
        return g[..., 0] * (F[0] - ox) + g[..., 1] * (F[1] - oy) + g[..., 2] * (F[2] - oz)
    lerp = lambda t, a, b: a + t * (b - a)
    v = {}
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                v[dx, dy, dz] = corner((b0, b1)[dx][0], (b0, b1)[dy][1], (b0, b1)[dz][2], dx, dy, dz)
    def plane(dz):
        a = lerp(S[0], v[0, 0, dz], v[1, 0, dz])
        b = lerp(S[0], v[0, 1, dz], v[1, 1, dz])
        return lerp(S[1], a, b)
    out = lerp(S[2], plane(0), plane(1))
    return out * (3.0 if buggy else 2.4)


def wiggle(t, freq, prop, seed, dim=0, buggy=True):
    t = np.asarray(t, float)
    a = np.full(t.shape, prop / 7.3923 + 0.17312)
    b = np.full(t.shape, dim / 2.5271 + seed * 0.3373 + 0.47512)
    c = (t + 0.761234) * freq + seed * 0.5123
    pt = [a, b, c]
    pt[dim % 3], pt[2] = pt[2], pt[dim % 3]
    return noise(*pt, buggy=buggy)
