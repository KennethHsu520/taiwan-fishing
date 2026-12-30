import argparse, json, os, time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('jobs')
ap.add_argument('--root', default='.')
ap.add_argument('--out', required=True)
ap.add_argument('--steps', type=int, default=4)
ap.add_argument('--limit', type=int, default=0)
ap.add_argument('--offload', action='store_true')
ap.add_argument('--model', default='black-forest-labs/FLUX.2-klein-4B')
a = ap.parse_args()

import torch
from PIL import Image
from diffusers import Flux2KleinPipeline

root, out = Path(a.root), Path(a.out)
out.mkdir(parents=True, exist_ok=True)
jobs = json.loads(Path(a.jobs).read_text(encoding='utf-8'))
jobs = [j for j in jobs if not (out / (j['out'] + '.webp')).exists()]
if a.limit:
    jobs = jobs[:a.limit]
print('todo', len(jobs), flush=True)
if jobs:
    pipe = Flux2KleinPipeline.from_pretrained(a.model, torch_dtype=torch.bfloat16)
    if a.offload:
        pipe.enable_model_cpu_offload()
    else:
        pipe.to('cuda')
    t0 = time.time()
    for i, j in enumerate(jobs):
        ref = Image.open(root / j['in']).convert('RGB') if j.get('in') else None
        g = torch.Generator('cpu').manual_seed(j.get('seed', 1))
        kw = dict(prompt=j['prompt'], width=j['w'], height=j['h'], num_inference_steps=j.get('steps', a.steps), guidance_scale=1.0, generator=g)
        if ref is not None:
            kw['image'] = ref
        im = pipe(**kw).images[0]
        tmp = out / (j['out'] + '.tmp')
        im.save(tmp, 'WEBP', quality=90, method=6)
        os.replace(tmp, out / (j['out'] + '.webp'))
        if i % 10 == 0 or i == len(jobs) - 1:
            print(i + 1, '/', len(jobs), round((time.time() - t0) / (i + 1), 2), 's each', round(torch.cuda.max_memory_allocated() / 1e9, 1), 'GB', flush=True)
print('done', flush=True)
