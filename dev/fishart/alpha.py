import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd


def one(t):
    src, ref, dst, width, q = t
    im = np.asarray(Image.open(src).convert('RGB'), np.float32) / 255
    H, W, _ = im.shape
    edge = np.concatenate([im[:4].reshape(-1, 3), im[-4:].reshape(-1, 3), im[:, :4].reshape(-1, 3), im[:, -4:].reshape(-1, 3)])
    bg = np.median(edge, 0)
    d = (bg - im).max(2)
    ds = nd.gaussian_filter(np.abs(bg - im).max(2), .8)
    lab, n = nd.label(ds < .03)
    rim = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    back = np.isin(lab, rim[rim > 0])
    r = np.asarray(Image.open(ref).convert('L').resize((W, H)), np.float32) / 255
    empty = nd.binary_erosion(r > .985, iterations=2)
    l2, n2 = nd.label((ds < .022) & ~back)
    if n2:
        ar = nd.sum_labels(np.ones_like(d), l2, range(1, n2 + 1))
        em = nd.mean(empty, l2, range(1, n2 + 1))
        for i in range(n2):
            if ar[i] > 60 and em[i] > .6:
                back |= l2 == i + 1
    keep, m = nd.label(~back)
    if m > 1:
        ar = nd.sum_labels(np.ones_like(d), keep, range(1, m + 1))
        for i in range(m):
            if ar[i] < max(120, ar.max() * .002):
                back |= keep == i + 1
    dist = nd.distance_transform_edt(~back)
    top = nd.maximum_filter(np.clip(d, 0, 1), 7)
    a = np.where(dist > 3, 1, np.clip(np.clip(d, 0, 1) / np.maximum(top, .06), 0, 1))
    a = np.where(back, 0, a)
    c = np.clip((im - (1 - a[..., None]) * bg) / np.maximum(a[..., None], .05), 0, 1)
    c = np.where(a[..., None] > 0, np.clip(c / bg, 0, 1), 1)
    o = Image.fromarray((np.dstack([c, a]) * 255 + .5).astype(np.uint8), 'RGBA')
    if W > width:
        p = Image.fromarray((np.dstack([c * a[..., None], a]) * 255 + .5).astype(np.uint8), 'RGBA').resize((width, round(H * width / W)), Image.LANCZOS)
        p = np.asarray(p, np.float32) / 255
        aa = p[..., 3:]
        o = Image.fromarray((np.dstack([np.where(aa > .004, np.clip(p[..., :3] / np.maximum(aa, .004), 0, 1), 1), aa[..., 0]]) * 255 + .5).astype(np.uint8), 'RGBA')
    o.save(dst, 'WEBP', quality=q, method=6, alpha_quality=80)
    ys, xs = np.where(a > .4)
    box = [xs.min() / W, ys.min() / H, xs.max() / W, ys.max() / H] if len(xs) else [0, 0, 0, 0]
    return Path(dst).stem, [round(float(v), 3) for v in box], round(float((a > .4).mean()), 3)


if __name__ == '__main__':
    jobs, raw, dst = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')), Path(sys.argv[2]), Path(sys.argv[3])
    width, q = int(sys.argv[4]) if len(sys.argv) > 4 else 720, int(sys.argv[5]) if len(sys.argv) > 5 else 80
    dst.mkdir(parents=True, exist_ok=True)
    T = [(raw / (j['out'] + '.webp'), Path(sys.argv[1]).parent / j['in'] if (Path(sys.argv[1]).parent / j['in']).exists() else Path('.') / j['in'], dst / (j['out'] + '.webp'), width, q) for j in jobs if (raw / (j['out'] + '.webp')).exists()]
    with ProcessPoolExecutor() as ex:
        R = {k: [b, f] for k, b, f in ex.map(one, T)}
    (dst / 'info.json').write_text(json.dumps(R), encoding='utf-8')
    print(len(R), round(sum((dst / (k + '.webp')).stat().st_size for k in R) / 1e6, 1), 'MB')
