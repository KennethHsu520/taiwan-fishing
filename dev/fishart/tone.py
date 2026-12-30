import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageCms

HERE = Path(__file__).parent
S, L = ImageCms.createProfile('sRGB'), ImageCms.createProfile('LAB')
TO, BACK = ImageCms.buildTransform(S, L, 'RGB', 'LAB'), ImageCms.buildTransform(L, S, 'LAB', 'RGB')


def lab(im):
    a = np.asarray(ImageCms.applyTransform(im.convert('RGB'), TO)).astype(np.float32)
    a[..., 1:] = np.where(a[..., 1:] > 127, a[..., 1:] - 256, a[..., 1:])
    return a


PULL = dict(zugei=.85, akajei=.6, bennett=.45, narke=.45, cpagur=.5, cuttle=.6, hrufes=.3, pinkling=.5)


def pull(im, base, k):
    b = base.convert('RGB').resize(im.size)
    m = (np.asarray(im.getchannel('A')) > 200) & (np.asarray(b).min(2) < 244)
    x, y = lab(im), lab(b)
    for c in (1, 2):
        x[..., c] += (float(y[..., c][m].mean()) - x[..., c]) * k
    return pack(x, im)


def pack(x, im):
    o = np.stack([np.clip(x[..., 0], 0, 255), np.clip(x[..., 1], -128, 127) % 256, np.clip(x[..., 2], -128, 127) % 256], -1).astype(np.uint8)
    r = ImageCms.applyTransform(Image.fromarray(o, 'LAB'), BACK)
    r.putalpha(im.getchannel('A'))
    return r


def tone(im, base, animal='fish'):
    b = base.convert('RGB').resize(im.size)
    m = (np.asarray(im.getchannel('A')) > 200) & (np.asarray(b).min(2) < 244)
    if m.sum() < 500:
        return im
    x, y = lab(im), lab(b)
    cx, cy = (float(np.hypot(v[..., 1][m], v[..., 2][m]).mean()) for v in (x, y))
    dl = float(y[..., 0][m].mean() - x[..., 0][m].mean())
    k = 1 - (.5 if animal == 'fish' else .6) * (1 - cy / cx) if cx > cy * 1.12 else 1
    if animal != 'fish' and dl > 20:
        g = np.log((x[..., 0][m].mean() + dl * .45) / 255) / np.log(x[..., 0][m].mean() / 255)
        x[..., 0] = 255 * (x[..., 0] / 255) ** g
    elif k > .97:
        return im
    x[..., 1:] *= k
    return pack(x, im)
