import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
SP = {s['id']: s for s in json.loads((HERE / 'sp.json').read_text(encoding='utf-8'))}
RAYS = dict(eleuthero=4, rhadinu=4, sextarius=6, plebeius=5, moi=6, gthread=4, kingthr=5)
K = 4


def bez(p, n=60):
    p = np.array(p, float)
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 3) * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]


def hair(im, pts, w0, w1, col):
    W, H = im.size
    m = Image.new('L', (W * K, H * K), 0)
    s = Image.new('L', (W * K, H * K), 0)
    d, e = ImageDraw.Draw(m), ImageDraw.Draw(s)
    P = bez(pts, 160) * K
    for k, (x, y) in enumerate(P):
        r = (w0 + (w1 - w0) * k / len(P)) * K / 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
        e.ellipse((x - r * .5, y - r * .8, x + r * .5, y), fill=150)
    m, s = (np.asarray(z.resize((W, H), Image.LANCZOS), np.float32) / 255 for z in (m, s))
    a = np.asarray(im, np.float32).copy()
    c = np.array(col, np.float32)
    c = c[None, None] + (255 - c) * s[..., None] * .4
    al = a[..., 3:] / 255
    o = m[..., None] + al * (1 - m[..., None])
    a[..., :3] = np.where(o > 0, (c * m[..., None] + a[..., :3] * al * (1 - m[..., None])) / np.maximum(o, 1e-4), 0)
    a[..., 3:] = o * 255
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def low(a, x):
    return np.where(a[:, x])[0][-1]


def mean(im, x, y, r=5):
    p = np.asarray(im)[max(0, y - r):y + r, x - r:x + r].reshape(-1, 4).astype(float)
    p = p[p[:, 3] > 200]
    return p[:, :3].mean(0) if len(p) else np.array([180, 170, 150.])


def goat(im):
    W, H = im.size
    a = np.asarray(im.getchannel('A')) > 120
    x = round(W * .085)
    y = low(a, x)
    c = mean(im, x + 8, y - 12) * .55 + np.array([214, 172, 140]) * .45
    for dx, l, dy, k in ((12, .125, .082, .74), (0, .155, .062, .95)):
        q = (x + dx, y - 5)
        im = hair(im, [q, (q[0] + W * .012, q[1] + W * dy * 1.1), (q[0] + W * l * .55, q[1] + W * dy * 1.25), (q[0] + W * l, q[1] + W * dy)], 5.2, 1.8, c * k)
    return im


def thread(im, n):
    W, H = im.size
    a = np.asarray(im.getchannel('A')) > 120
    x = round(W * .235)
    y = low(a, x) - round(W * .02)
    c = mean(im, x, y - 6) * .3 + np.array([206, 186, 130]) * .6
    for k in range(n):
        q = (x + k * W * .008, y - (n - k) * 1.5)
        l, dy = W * (.12 + k * .03), W * (.092 - k * .0115)
        im = hair(im, [q, (q[0] + l * .25, q[1] + dy * .9), (q[0] + l * .6, q[1] + dy * 1.15), (q[0] + l, q[1] + dy)], 3.6, 1.4, c * (.78 + .22 * k / n))
    return im


def disc(im):
    W, H = im.size
    a = np.asarray(im.getchannel('A')) > 120
    X = np.arange(round(W * .07), round(W * .225))
    y = np.array([np.where(a[:, x])[0][0] for x in X], float)
    y = np.polyval(np.polyfit(X, y, 2), X)
    h = W * .013 * np.sqrt(np.clip(1 - ((X - X.mean()) / (len(X) / 2)) ** 2, 0, 1)) + 1
    L = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    up = [(x * K, (v - g) * K) for x, v, g in zip(X, y, h)]
    dn = [(x * K, (v + W * .006) * K) for x, v in zip(X, y)]
    d.polygon(up + dn[::-1], fill=(92, 88, 84, 255))
    for k in range(4, len(X) - 4, 6):
        d.line([(up[k][0], up[k][1] + 4), (dn[k][0] + 6, dn[k][1] - 2)], fill=(38, 36, 34, 255), width=7)
        d.line([(up[k][0] + 8, up[k][1] + 4), (dn[k][0] + 14, dn[k][1] - 2)], fill=(150, 144, 136, 255), width=4)
    d.line(up, fill=(60, 57, 54, 255), width=5)
    im = im.copy()
    im.alpha_composite(L.resize((W, H), Image.LANCZOS))
    return im


def fix(i, im):
    t = SP[i]['tpl']
    return goat(im) if t == 'goat' else disc(im) if t == 'remora' else thread(im, RAYS[i]) if i in RAYS else im
