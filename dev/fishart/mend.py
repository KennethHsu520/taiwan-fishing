import numpy as np
from PIL import Image, ImageDraw, ImageFilter

K = 4


def mask(size, pts, blur=0):
    m = Image.new('L', (size[0] * K, size[1] * K), 0)
    d = ImageDraw.Draw(m)
    if len(pts) == 4 and not isinstance(pts[0], tuple):
        x, y, a, b = pts
        d.ellipse([(x - a) * K, (y - b) * K, (x + a) * K, (y + b) * K], fill=255)
    else:
        d.polygon([(x * K, y * K) for x, y in pts], fill=255)
    m = m.resize(size, Image.LANCZOS)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(blur)) if blur else m, np.float32) / 255


def back(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def clear(im, *polys):
    a = np.asarray(im, np.float32).copy()
    for p in polys:
        a[..., 3] *= 1 - mask(im.size, p, .5)
    return back(a)


def heal(im, pts, dx, dy, n=1500):
    a = np.asarray(im, np.float32).copy()
    m = mask(im.size, pts) > .02
    m &= a[..., 3] > 0
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3
    q = m[y0:y1, x0:x1]
    s = a[y0 + dy:y1 + dy, x0 + dx:x1 + dx, :3]
    t = a[y0:y1, x0:x1, :3]
    ok = a[y0:y1, x0:x1, 3] > 200
    d = t - s
    d[q] = d[(~q) & ok].mean(0)
    w = np.where(q | ok, 1., 0.)[..., None]
    for _ in range(n):
        z = sum(np.roll(d * w, r, ax) for r, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))) / np.maximum(sum(np.roll(w, r, ax) for r, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))), 1e-3)
        d[q] = z[q]
    r = s + d
    t[q] = r[q]
    a[y0:y1, x0:x1, :3] = t
    return back(a)


def trim(im, x0, x1, s0=None, s1=None, lift=0, shade=.3):
    a = np.asarray(im, np.float32).copy()
    al = a[..., 3]
    top = lambda x: np.where(al[:, x] > 128)[0][0]
    y0, y1 = float(top(x0)), float(top(x1))
    s0 = (y0 - top(x0 - 8)) / 8 if s0 is None else s0
    s1 = (top(x1 + 8) - y1) / 8 if s1 is None else s1
    X = np.arange(x0, x1 + 1)
    t = (X - x0) / (x1 - x0)
    L = x1 - x0
    c = (2 * t ** 3 - 3 * t ** 2 + 1) * y0 + (t ** 3 - 2 * t ** 2 + t) * L * s0 + (3 * t ** 2 - 2 * t ** 3) * y1 + (t ** 3 - t ** 2) * L * s1 - lift * np.sin(np.pi * t)
    yy = np.arange(a.shape[0])[:, None]
    k = np.clip(yy - c[None] + .5, 0, 1)
    al[:, X] = np.minimum(al[:, X], 255 * k)
    e = np.clip(1 - np.abs(yy - c[None] - 1.2) / 2.2, 0, 1) * shade
    a[:, X, :3] *= 1 - e[..., None]
    return back(a)


def spot(im, x, y, rx, ry, col, op=1, soft=1.2, rim=None, rw=0):
    a = np.asarray(im, np.float32).copy()
    g = a[..., :3].mean(2, keepdims=True)
    for r, c in (((rx + rw, ry + rw), rim), ((rx, ry), col)):
        if c is None:
            continue
        m = mask(im.size, (x, y, *r), soft)[..., None] * op * (a[..., 3:] > 0)
        c = np.array([int(c[k:k + 2], 16) for k in (0, 2, 4)], np.float32)
        a[..., :3] = a[..., :3] * (1 - m) + (c + (g - 120) * .3) * m
    return back(a)


def grey(im, pts, k=.94):
    a = np.asarray(im, np.float32).copy()
    m = mask(im.size, pts, 2)[..., None]
    g = (a[..., :3] @ np.array([.3, .59, .11], np.float32))[..., None]
    c = g * np.array([.98, 1, 1.02], np.float32) * k
    a[..., :3] += (c - a[..., :3]) * m
    return back(a)


def ink(im, pts, k):
    a = np.asarray(im, np.float32).copy()
    m = mask(im.size, pts, 2.5)[..., None]
    g = (a[..., :3] @ np.array([.3, .59, .11], np.float32))[..., None]
    a[..., :3] += (g * k + 8 - a[..., :3]) * m
    return back(a)


def flip(im, axis, x0):
    f = np.asarray(im)
    H = f.shape[0]
    b = np.zeros_like(f)
    for y in range(H):
        v = round(2 * axis - y)
        if 0 <= v < H and y > axis:
            b[y, x0:] = f[v, x0:]
    o = Image.fromarray(b, 'RGBA')
    o.alpha_composite(im)
    return o


def shave(im, box, lim=222, n=14):
    a = np.asarray(im, np.float32).copy()
    x0, y0, x1, y1 = box
    c = a[y0:y1, x0:x1]
    w = (c[..., :3].min(2) > lim) & (c[..., 3] > 0)
    out = c[..., 3] < 60
    for _ in range(n):
        g = out.copy()
        g[1:] |= out[:-1]
        g[:-1] |= out[1:]
        g[:, 1:] |= out[:, :-1]
        g[:, :-1] |= out[:, 1:]
        out = out | (g & w)
    k = np.asarray(Image.fromarray((out * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)), np.float32) / 255
    c[..., 3] *= np.clip(1.6 - 1.6 * k, 0, 1)
    a[y0:y1, x0:x1] = c
    return back(a)


JAW = [(0, 250), (0, 160), (44, 160), (47, 190), (52, 200), (62, 206), (90, 214), (125, 227), (145, 235), (170, 242), (170, 292), (0, 292)]
CHIN = [(0, 292), (0, 160), (40, 160), (43, 197), (52, 205), (62, 208), (90, 215), (125, 227.5), (145, 235.5), (170, 243), (170, 292)]
def sat(im, k):
    a = np.asarray(im, np.float32).copy()
    g = (a[..., :3] @ np.array([.3, .59, .11], np.float32))[..., None]
    a[..., :3] = g + (a[..., :3] - g) * k
    return back(a)


PRE = dict(
    upeneus=lambda im: clear(im, [(0, 170), (50, 176), (53, 183), (51, 188), (46.5, 191), (45, 200), (0, 215)]),
    pcilia=lambda im: clear(im, CHIN, [(0, 180), (49, 186), (47.5, 193), (51, 199.5), (60, 205.5), (60, 215), (0, 215)]),
    pindicus=lambda im: clear(heal(im, [(68, 196), (80, 192), (92, 206), (92, 224), (78, 222)], 30, 8), CHIN),
    sulphur=lambda im: clear(heal(im, [(50, 190), (62, 190), (64, 210), (50, 210)], 16, 4), CHIN, [(0, 180), (45, 180), (47, 187), (45, 194), (46, 199), (52, 202), (62, 206), (62, 215), (0, 215)]),
    vanicol=lambda im: clear(im, CHIN, [(30, 197), (46, 198), (52, 201), (62, 204.5), (62, 215), (30, 215)]),
    redmul=lambda im: clear(im, CHIN, [(0, 185), (45, 186), (45, 193), (47, 199), (0, 208)]),
    molucup=lambda im: clear(heal(im, [(68, 186), (82, 184), (96, 204), (96, 224), (78, 222)], 36, 4), CHIN, [(0, 170), (49, 176), (51, 183), (49, 188), (46, 192), (46, 200), (0, 215)]),
    heptaca=lambda im: clear(im, [(0, 292), (0, 180), (43, 182), (47, 194), (56, 199), (72, 202), (90, 208), (125, 224), (145, 233), (170, 241), (170, 292)], [(0, 180), (50, 183), (50, 189), (49, 195), (54, 200), (40, 210), (0, 215)]),
    spilurpa=lambda im: clear(im, CHIN, [(30, 197), (46, 199), (54, 202), (66, 206), (66, 216), (30, 216)]),
    hkumu=lambda im: clear(im, CHIN),
    multifas=lambda im: clear(im, CHIN),
    cyclost=lambda im: clear(im, [(20, 196), (39, 196), (52, 196), (56, 206), (40, 240), (20, 240)]),
)
POST = dict(
    algar=lambda im: trim(im, 132, 168),
    flavimr=lambda im: trim(im, 90, 112),
    javanicu=lambda im: trim(im, 84, 118),
    favagin=lambda im: trim(im, 82, 112),
    scutica=lambda im: trim(im, 34, 88, None, None, 1),
    sathete=lambda im: trim(im, 38, 84, None, None, 1.5),
    undulat=lambda im: trim(im, 84, 114),
    echidna=lambda im: trim(im, 84, 118, None, None, 0, 0),
    enchely=lambda im: trim(im, 82, 120),
    pike=lambda im: trim(im, 90, 142),
    itpike=lambda im: trim(im, 88, 142),
    muskie=lambda im: trim(im, 88, 142),
    chainp=lambda im: trim(im, 88, 142),
    hepset=lambda im: trim(im, 90, 142),
    bicuda=lambda im: trim(im, 90, 142),
    triodon=lambda im: trim(im, 118, 186, None, None, 1),
    itoyo=lambda im: trim(im, 74, 128, None, None, 3),
    blkrock=lambda im: trim(im, 70, 128, None, None, 3),
    spotwol=lambda im: trim(im, 70, 118),
    nigropun=lambda im: clear(heal(im, [(136, 72), (140, 62), (166, 54), (176, 78), (162, 84), (150, 80)], 40, 14), [(0, 0), (200, 0), (200, 46), (164, 60), (130, 76), (104, 92), (84, 108), (66, 126), (54, 140), (0, 140)]),
    trimacu=lambda im: ink(heal(spot(heal(im, (161, 152, 23, 22), 40, 6), 176, 128, 13, 12, '1c2350', .95, 1.6), [(456, 160), (478, 146), (504, 148), (530, 172), (566, 186), (594, 196), (594, 262), (592, 316), (572, 318), (564, 268), (530, 262), (490, 248), (458, 218), (452, 186)], -118, 6, 6000), [(352, 478), (380, 486), (440, 484), (520, 440), (580, 372), (600, 318), (584, 316), (560, 356), (500, 410), (430, 448), (362, 458)], .14),
    pony=lambda im: spot(heal(im, (197, 115, 25, 23), 62, -4), 236, 92, 19, 13, '3a3f42', .8, 4),
    bindus=lambda im: grey(im, [(112, 128), (120, 114), (136, 112), (148, 116), (145, 126), (143.5, 134), (145, 144), (148, 150), (128, 152), (114, 144)]),
    squeake=lambda im: heal(im, [(108, 112), (112, 96), (134, 90), (146, 96), (142, 116), (124, 122)], 34, 26),
    kkeokji=lambda im: spot(heal(im, (155, 176, 25, 23), 40, 30), 186, 170, 10, 9, '1c3a3c', .8, 1.9, 'b08a5a', 2.6),
    oyanira=lambda im: spot(heal(im, (166, 181, 25, 26), -40, 14), 184, 174, 10, 9, '1e5a6e', .8, 1.9, 'bc8a56', 2.6),
    intermed=lambda im: clear(im, [(0, 121), (34, 120.6), (44, 120.4), (52, 120.6), (52, 150), (0, 150)]),
    quoyi=lambda im: clear(im, [(0, 121), (34, 120.6), (44, 120.2), (52, 120.6), (52, 150), (0, 150)]),
    lepidoc=lambda im: clear(im, [(0, 119), (35, 119.5), (38, 122.5), (46, 125.5), (46, 150), (0, 150)]),
    promet=lambda im: clear(im, [(0, 119), (35, 119.5), (38, 122.5), (46, 125.5), (46, 150), (0, 150)]),
    pharaon=lambda im: flip(im, 191, 80),
)
NEW = dict(
    winflou=lambda im: sat(im, .55),
    cinnamo=lambda im: sat(im, .72),
)
