import os, sys, json, numpy as np
from look import load, tone
from bg import water
from scipy.ndimage import gaussian_filter
from PIL import Image
def comp(exr, out, ex=1, **kw):
    a = load(exr); n = a.shape[0]; W = water(n, **kw); al = a[..., 3:]
    v, u = np.mgrid[0:n, 0:n] / n
    W = W + np.array([.0035, .030, .046]) * np.clip((v - .45) / .55, 0, 1)[..., None]; W = W * (1 - .28 * np.clip(np.hypot(u - .5, (v - .45)) - .38, 0, 1) / .32)[..., None]
    wrap = gaussian_filter(W, (n * .02, n * .02, 0)); edge = np.clip(gaussian_filter(al, (n * .004, n * .004, 0)), 0, 1)
    c = a[..., :3] + W * (1 - al) + wrap * al * (1 - edge) * .9
    b = np.maximum(c - 1.1, 0); c = c + .10 * gaussian_filter(b, (n * .012, n * .012, 0))
    rng = np.random.default_rng(4); P = np.zeros((n, n))
    for i in range(46):
        x, y, r, s = rng.random() * n, (.15 + .85 * rng.random()) * n, n * (.0007 + .0016 * rng.random() ** 3), rng.random() ** 2; P += s * np.exp(-(((u * n - x) ** 2 + (v * n - y) ** 2) / (2 * r * r)))
    c = c + P[..., None] * np.array([.35, .7, .7]) * .5 * (1 - .8 * al)
    im = Image.fromarray((tone(c * ex) * 255 + .5).astype(np.uint8)); im.save(out); return im
def mask(im, s, ss_=4):
    g = np.abs(np.mgrid[0:s * ss_, 0:s * ss_] / (s * ss_ - 1) * 2 - 1); k = .54; h = np.maximum(g - (1 - k), 0) / k; q = (h[0] ** 2.45 + h[1] ** 2.45) <= 1
    m = Image.fromarray((q * 255).astype(np.uint8)).resize((s, s), Image.LANCZOS); o = im.resize((s, s), Image.LANCZOS).convert('RGBA'); o.putalpha(m); return o
def sheet(ims, out):
    W = 0; c = Image.new('RGB', (700 * len(ims), 960), '#8b9aa8')
    for i, im in enumerate(ims):
        x = i * 700; big = mask(im, 640); c.paste(big, (x + 30, 30), big)
        for s, px, py in ((180, 40, 720), (120, 260, 750), (60, 420, 780), (40, 520, 790)): o = mask(im, s); c.paste(o, (x + px, py), o)
    c.save(out)
if __name__ == '__main__': kw = [eval('dict(%s)' % x) for x in sys.argv[3:]]; sheet([comp(os.path.abspath(p), os.path.abspath(sys.argv[1]).replace('.png', '_%d.png' % i), **k) for i, (p, k) in enumerate(zip(sys.argv[2].split(','), kw))], sys.argv[1])
