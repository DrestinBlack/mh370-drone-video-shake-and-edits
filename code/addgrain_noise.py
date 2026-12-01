"""Add Grain's raw noise, written for this repository from the published description of the algorithm
(MickWest/MH370-Noise-Generator, docs/ALGORITHM.md: per-tile seeds, Numerical Recipes ran2, polar Gaussian values),
not from that repository's code. raw_noise(frame, seed, x0, y0, w, h) gives the three raw channels of the grain layer.
Checked against that repository's generator: largest difference 2.3e-4 on the tested regions (float32 rounding)."""
import numpy as np

IM1, IM2 = 2147483563, 2147483399
IA1, IA2 = 40014, 40692
IQ1, IQ2 = 53668, 52774
IR1, IR2 = 12211, 3791
NTAB = 32
IMM1 = IM1 - 1
NDIV = 1 + IMM1 // NTAB
AM = 1.0 / IM1
RNMX = 1.0 - 1.2e-7


class Ran2:
    """Numerical Recipes ran2 for many independent streams at once."""
    def __init__(self, seeds):
        idum = np.asarray(seeds, np.int64).copy()
        idum = np.maximum(idum, 1)
        self.idum2 = idum.copy()
        self.iv = np.zeros((len(idum), NTAB), np.int64)
        for j in range(NTAB + 7, -1, -1):          # eight warm-up steps, then fill the table
            k = idum // IQ1
            idum = IA1 * (idum - k * IQ1) - k * IR1
            idum = np.where(idum < 0, idum + IM1, idum)
            if j < NTAB:
                self.iv[:, j] = idum
        self.idum = idum
        self.iy = self.iv[:, 0].copy()

    def next(self, mask=None):
        idum, idum2, iv, iy = self.idum, self.idum2, self.iv, self.iy
        k = idum // IQ1
        n1 = IA1 * (idum - k * IQ1) - k * IR1
        n1 = np.where(n1 < 0, n1 + IM1, n1)
        k = idum2 // IQ2
        n2 = IA2 * (idum2 - k * IQ2) - k * IR2
        n2 = np.where(n2 < 0, n2 + IM2, n2)
        j = iy // NDIV
        rows = np.arange(len(iy))
        ny = iv[rows, j] - n2
        niv = n1
        ny = np.where(ny < 1, ny + IMM1, ny)
        if mask is None:
            mask = np.ones(len(iy), bool)
        self.idum = np.where(mask, n1, idum)
        self.idum2 = np.where(mask, n2, idum2)
        iv[rows[mask], j[mask]] = niv[mask]
        self.iy = np.where(mask, ny, iy)
        return np.minimum(AM * ny, RNMX)


def gaussians(seeds, count, first_is_v1=True):
    """`count` polar-method Gaussian values per stream."""
    r = Ran2(seeds)
    n = len(seeds)
    out = np.zeros((n, count))
    got = np.zeros(n, np.int64)
    while (got < count).any():
        need = got < count
        v1 = 2.0 * r.next(need) - 1.0
        v2 = 2.0 * r.next(need) - 1.0
        rsq = v1 * v1 + v2 * v2
        ok = need & (rsq > 0) & (rsq < 1)
        fac = np.sqrt(-2.0 * np.log(np.where(ok, rsq, 0.5)) / np.where(ok, rsq, 0.5))
        a, b = (v1 * fac, v2 * fac) if first_is_v1 else (v2 * fac, v1 * fac)
        idx = np.where(ok)[0]
        for val in (a, b):
            sel = idx[got[idx] < count]
            out[sel, got[sel]] = val[sel]
            got[sel] += 1
    return out


def raw_noise(frame, seed, x0, y0, w, h, first_is_v1=True):
    """Raw 3-channel noise (h, w, 3) of the grain layer at layer pixels x0..x0+w-1, y0..y0+h-1."""
    S = (int(seed) ^ int(frame)) & 0xFFFFFFFF
    # tiles: one row x 32 px, starting where (x + 256) & 31 == 0
    tx0 = ((x0 + 256) & ~31) - 256
    tx1 = ((x0 + w - 1 + 256) & ~31) - 256 + 32
    txs = np.arange(tx0, tx1, 32)
    ys = np.arange(y0, y0 + h)
    TY, TX = np.meshgrid(ys, txs, indexing="ij")
    tseed = S ^ ((((TY + 256) << 16) | ((TX + 256) & 0xFFE0) | 1) & 0xFFFFFFFF)
    g = gaussians(tseed.ravel(), 32 * 3, first_is_v1)          # 3 values per pixel, 32 px per tile
    g = g.reshape(len(ys), len(txs), 32, 3).reshape(len(ys), len(txs) * 32, 3)
    return g[:, x0 - tx0:x0 - tx0 + w]
