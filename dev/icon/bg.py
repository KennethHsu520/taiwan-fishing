import numpy as np
from scipy.ndimage import gaussian_filter, zoom
def fbm(x, y, seed, oct=5, rot=.7):
    r = np.random.default_rng(seed); s = 0; a = 1; tot = 0
    for o in range(oct):
        g = r.random((256, 256)); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi; fx, fy = fx**3*(fx*(fx*6-15)+10), fy**3*(fy*(fy*6-15)+10)
        G = lambda i, j: g[i & 255, j & 255]
        s += a * ((G(xi, yi) * (1 - fx) + G(xi + 1, yi) * fx) * (1 - fy) + (G(xi, yi + 1) * (1 - fx) + G(xi + 1, yi + 1) * fx) * fy); tot += a; a *= .5
        x, y = 2.03 * (x * np.cos(rot) - y * np.sin(rot)) + 17.3, 2.03 * (x * np.sin(rot) + y * np.cos(rot)) + 9.1
    return s / tot
def water(n, fov=78, pitch=20, h=1.5, sun=(.30, .62, .72), seed=5, amp=.16, cx=0, wl=1.35, ss_=2):
    m = n * ss_; v, u = np.mgrid[0:m, 0:m]; f = 1 / np.tan(np.radians(fov / 2)); px = (u + .5) / m * 2 - 1 + cx; pz = 1 - (v + .5) / m * 2
    a = np.radians(pitch); dx, dy, dz = px, np.full_like(px, f), pz; dy, dz = dy * np.cos(a) - dz * np.sin(a), dy * np.sin(a) + dz * np.cos(a)
    L = np.sqrt(dx * dx + dy * dy + dz * dz); dx, dy, dz = dx / L, dy / L, dz / L
    up = dz > .02; t = np.where(up, h / np.maximum(dz, .02), 1e3); X, Y = dx * t, dy * t
    def H(x, y): return fbm(x * wl + 3.1, y * wl * .75 + 7.7, seed, 4) + .48 * fbm(x * wl * 3.1, y * wl * 2.6 + 4, seed + 1, 3)
    e = .012; h0 = H(X, Y); nx = -(H(X + e, Y) - h0) / e * amp; ny = -(H(X, Y + e) - h0) / e * amp
    nl = np.sqrt(nx * nx + ny * ny + 1); nx, ny, nz = nx / nl, ny / nl, 1 / nl
    c = dx * nx + dy * ny + dz * nz; eta = 1.333; k = 1 - eta * eta * (1 - c * c); T = k > 0
    ct = np.sqrt(np.maximum(k, 0)); tx, ty, tz = eta * dx + (ct - eta * c) * nx, eta * dy + (ct - eta * c) * ny, eta * dz + (ct - eta * c) * nz
    rs = ((1.333 * c - ct) / (1.333 * c + ct)) ** 2; rp = ((c - 1.333 * ct) / (c + 1.333 * ct)) ** 2; F = np.where(T, np.clip((rs + rp) / 2, 0, 1), 1)
    s = np.array(sun) / np.linalg.norm(sun); cs = np.clip(tx * s[0] + ty * s[1] + tz * s[2], 0, 1)
    sky = np.array([.62, .80, .92]) * (.75 + .25 * tz[..., None]) + np.array([1, .86, .62]) * (5.5 * cs[..., None] ** 24 + 40 * cs[..., None] ** 600)
    rz = dz - 2 * c * nz; deep = np.array([.012, .115, .145]) * (1 + 1.1 * np.clip(-rz, -.4, 1))[..., None]
    surf = np.where(T[..., None], sky, 0) * (1 - F[..., None]) + deep * F[..., None]
    att = np.exp(-np.minimum(t, 60)[..., None] * np.array([.30, .085, .075]))
    el = dz
    scat = np.array([.006, .070, .098]) * np.exp(1.55 * np.clip(el + .15, -.5, 1))[..., None] * np.array([1.0, 1.05, 1.0]); scat = scat * np.where(el < 0, np.exp(2.2 * el), 1)[..., None]
    col = np.where(up[..., None], surf * att + scat * (1 - att), scat)
    sx, sz = s[0] / s[1] * f * .92, 1.55; ang = np.arctan2(px - sx * .75, sz - pz); rr = np.hypot(px - sx * .75, sz - pz)
    ray = fbm(ang * 9 + 50, np.zeros_like(ang) + 2.5 + rr * .10, seed + 7, 4); ray = np.clip((ray - .47) / .28, 0, 1) ** 1.4
    col = col + (np.array([.10, .40, .40]) * .55)[None, None] * (ray * np.exp(-1.15 * rr) * np.exp(-(ang / .75) ** 2))[..., None]
    col = col.reshape(n, ss_, n, ss_, 3).mean((1, 3)); return col
