import numpy as np
from PIL import Image, ImageDraw

K = 4


def edges(a):
    X = np.where((a > 128).any(0))[0]
    t = np.array([np.where(a[:, x] > 128)[0][0] for x in X], float)
    b = np.array([np.where(a[:, x] > 128)[0][-1] for x in X], float)
    return X.astype(float), t, b


def env(x, y, deg, up):
    u = (x - x.mean()) / np.ptp(x)
    w = np.ones_like(y)
    for _ in range(40):
        f = np.polyval(np.polyfit(u, y, deg, w=w), u)
        r = (f - y) if up else (y - f)
        w = np.where(r > .8, .02, 1.)
    return f


def cut(a, x, line, up):
    H = a.shape[0]
    y = np.arange(H)[:, None]
    m = np.clip((y - line[None] + .5) if up else (line[None] - y + .5), 0, 1)
    a[:, x.astype(int), 3] *= m
    return a


def line(im, x0, x1, up, y0=None, y1=None):
    a = np.asarray(im, np.float32).copy()
    X, t, b = edges(a[..., 3])
    e = t if up else b
    x = X[(X >= x0) & (X <= x1)]
    y0 = e[X == x[0]][0] if y0 is None else y0
    y1 = e[X == x[-1]][0] if y1 is None else y1
    return Image.fromarray(cut(a, x, np.interp(x, (x[0], x[-1]), (y0, y1)), up).astype(np.uint8), 'RGBA')


def smooth(im, x0, x1, deg, up):
    a = np.asarray(im, np.float32).copy()
    X, t, b = edges(a[..., 3])
    k = (X >= x0) & (X <= x1)
    f = env(X[k], (t if up else b)[k], deg, up)
    return Image.fromarray(cut(a, X[k], f, up).astype(np.uint8), 'RGBA'), X[k], f


def backfin(im, x0, x1, h, col=(196, 206, 212)):
    im, X, f = smooth(im, x0 - 20, x1 + 10, 6, True)
    im, _, _ = smooth(im, x0 + 10, x1, 6, False)
    W, H = im.size
    L = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    xs = np.linspace(x0, x1, 200)
    y = np.interp(xs, X, f)
    g = h * np.clip((xs - x0) / 16, 0, 1) ** .6 * (1 - ((xs - x0) / (x1 - x0)) ** 1.5 * .8)
    top = [(p * K, (q - r) * K) for p, q, r in zip(xs, y, g)]
    d.polygon(top + [(p * K, (q + 3) * K) for p, q in zip(xs[::-1], y[::-1])], fill=(*col, 150))
    for p in np.arange(x0 + 6, x1 - 4, 4.4):
        q, r = np.interp(p, xs, y), np.interp(p, xs, g)
        s = r * .45
        d.line([(p * K, (q + 1) * K), ((p + s) * K, (np.interp(p + s, xs, y) - np.interp(p + s, xs, g)) * K)], fill=(112, 124, 134, 170), width=4)
    d.line(top, fill=(104, 116, 126, 210), width=4, joint='curve')
    o = L.resize((W, H), Image.LANCZOS)
    o.alpha_composite(im)
    return o


def ribbon(im):
    return backfin(im, 104, 640, 13)


def conger(im):
    return line(im, 280, 405, False)


def aba(im):
    im, _, _ = smooth(im, 110, 580, 4, False)
    X, t, b = edges(np.asarray(im.getchannel('A'), np.float32))
    t0, b0 = t[X == 590][0], b[X == 580][0]
    c = (t0 + b0) / 2 + 3
    return line(line(im, 586, 702, True, t0, c - 3), 580, 702, False, b0, c + 3)


TRIM = dict(hairtail=ribbon, lepturus=ribbon, savala=ribbon, benthod=ribbon, tentori=ribbon, cinereus=conger, bagiomu=conger, aba=aba)
