import argparse, json, os
from pathlib import Path
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('raw')
ap.add_argument('dst')
ap.add_argument('--model', default='pq/lite.onnx')
ap.add_argument('--width', type=int, default=720)
ap.add_argument('--q', type=int, default=80)
ap.add_argument('--threads', type=int, default=4)
ap.add_argument('--part', default='0/1')
ap.add_argument('--only', default='')
a = ap.parse_args()

import onnxruntime as ort

M, S = np.array([.485, .456, .406], np.float32), np.array([.229, .224, .225], np.float32)
o = ort.SessionOptions()
o.intra_op_num_threads = a.threads
o.enable_cpu_mem_arena = False
net = ort.InferenceSession(a.model, o, providers=['CPUExecutionProvider'])
inp = net.get_inputs()[0].name


def matte(im):
    W, H = im.size
    Z = max(W, H)
    p = Image.new('RGB', (Z, Z), 'white')
    p.paste(im, (0, (Z - H) // 2))
    x = ((np.asarray(p.resize((1024, 1024), Image.LANCZOS), np.float32) / 255 - M) / S).transpose(2, 0, 1)[None].astype(np.float32)
    r = net.run(None, {inp: x})[-1][0, 0]
    if r.min() < -.01 or r.max() > 1.01:
        r = 1 / (1 + np.exp(-r))
    m = Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8)).resize((Z, Z), Image.LANCZOS)
    return np.asarray(m.crop((0, (Z - H) // 2, W, (Z - H) // 2 + H)), np.float32) / 255


def cut(src, dst):
    im = Image.open(src).convert('RGB')
    W, H = im.size
    c, m = np.asarray(im, np.float32) / 255, matte(im)
    al = np.clip((m - .04) / .92, 0, 1)
    edge = al[..., None]
    c = np.where(edge > .02, np.clip((c - (1 - edge)) / np.maximum(edge, .35), 0, 1), c)
    w, h = (a.width, round(H * a.width / W)) if W > a.width else (W, H)
    p = np.asarray(Image.fromarray((np.dstack([c * edge, al]) * 255 + .5).astype(np.uint8), 'RGBA').resize((w, h), Image.LANCZOS), np.float32) / 255
    aa = p[..., 3:]
    rgb = np.where(aa > .004, np.clip(p[..., :3] / np.maximum(aa, .004), 0, 1), 1)
    t = str(dst) + '.tmp'
    Image.fromarray((np.dstack([rgb, aa[..., 0]]) * 255 + .5).astype(np.uint8), 'RGBA').save(t, 'WEBP', quality=a.q, method=6, alpha_quality=85)
    os.replace(t, dst)
    ys, xs = np.where(al > .4)
    return [round(float(v), 3) for v in (xs.min() / W, ys.min() / H, xs.max() / W, ys.max() / H, (al > .4).mean())] if len(xs) else [0] * 5


raw, dst = Path(a.raw), Path(a.dst)
dst.mkdir(parents=True, exist_ok=True)
k, n = map(int, a.part.split('/'))
F = sorted(raw.glob('*.webp'))[k::n]
if a.only:
    F = [f for f in F if f.stem in a.only.split(',')]
R = {}
for f in F:
    if not (dst / f.name).exists():
        R[f.stem] = cut(f, dst / f.name)
        print(f.stem, R[f.stem], flush=True)
j = dst / f'info_{k}.json'
if j.exists():
    R = {**json.loads(j.read_text(encoding='utf-8')), **R}
j.write_text(json.dumps(R), encoding='utf-8')
