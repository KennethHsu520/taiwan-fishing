import argparse, gc, hashlib, json, os, subprocess, time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument('jobs')
ap.add_argument('--root', default='.')
ap.add_argument('--out', required=True)
ap.add_argument('--steps', type=int, default=4)
ap.add_argument('--limit', type=int, default=0)
ap.add_argument('--offload', action='store_true', help='8 GB 顯示卡用：先算完所有文字編碼，再分段載入繪圖模型')
ap.add_argument('--q8', action='store_true', help='繪圖模型用 8 位元，整個放進顯示卡')
ap.add_argument('--textbatch', type=int, default=8)
ap.add_argument('--emb', default='', help='文字編碼存到這個資料夾，張數多時省記憶體，重跑不用重算')
ap.add_argument('--yield-to', default='', help='這個資料夾的程式正在用顯示卡時，先暫停等它')
ap.add_argument('--model', default='black-forest-labs/FLUX.2-klein-4B')
a = ap.parse_args()

import torch
from PIL import Image
from diffusers import Flux2KleinPipeline
from diffusers.hooks import apply_group_offloading


def gpu_load():
    v = []
    for _ in range(3):
        r = subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu', '--format=csv,noheader,nounits'], capture_output=True, text=True)
        v.append(int(r.stdout.split()[0]))
        time.sleep(.4)
    return min(v)


def running():
    import psutil
    key = a.yield_to.lower().replace('/', '\\')
    for p in psutil.process_iter(['pid', 'name']):
        if p.info['pid'] in (os.getpid(), os.getppid()) or not (p.info['name'] or '').lower().startswith(('node', 'python', 'chrome')):
            continue
        try:
            if key in ' '.join(p.cmdline()).lower().replace('/', '\\') or key in p.cwd().lower():
                return True
        except (psutil.Error, OSError):
            pass
    return False


def busy():
    return bool(a.yield_to) and running() and gpu_load() >= 40


def wait_turn():
    said = False
    while busy():
        if not said:
            print('顯示卡讓給另一個程式，等待中', flush=True)
            if a.q8 and pipe is not None:
                pipe.transformer.to('cpu')
            torch.cuda.empty_cache()
            said = True
        time.sleep(5)
    if said:
        if a.q8 and pipe is not None:
            pipe.transformer.to('cuda')
        print('繼續', flush=True)


def ef(p):
    return Path(a.emb) / (hashlib.sha1(p.encode('utf-8')).hexdigest() + '.pt')


pipe = None


if os.name == 'nt':
    import ctypes
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)

root, out = Path(a.root), Path(a.out)
out.mkdir(parents=True, exist_ok=True)
jobs = json.loads(Path(a.jobs).read_text(encoding='utf-8'))
jobs = [j for j in jobs if not (out / (j['out'] + '.webp')).exists()]
if a.limit:
    jobs = jobs[:a.limit]
print('todo', len(jobs), flush=True)
if jobs:
    wait_turn()
    dt, cuda, cpu = torch.bfloat16, torch.device('cuda'), torch.device('cpu')
    emb = {}
    t0 = time.time()
    if a.offload or a.q8:
        P = list(dict.fromkeys(j['prompt'] for j in jobs))
        if a.emb:
            Path(a.emb).mkdir(parents=True, exist_ok=True)
            P = [p for p in P if not ef(p).exists()]
        if P:
            pipe = Flux2KleinPipeline.from_pretrained(a.model, transformer=None, vae=None, torch_dtype=dt)
            apply_group_offloading(pipe.text_encoder, onload_device=cuda, offload_device=cpu, offload_type='leaf_level', use_stream=True, low_cpu_mem_usage=True)
            with torch.no_grad():
                for i in range(0, len(P), a.textbatch):
                    b = P[i:i + a.textbatch]
                    e = pipe.encode_prompt(prompt=b, device=cuda)[0].cpu()
                    for k, p in enumerate(b):
                        v = e[k:k + 1].clone()
                        if a.emb:
                            torch.save(v, str(ef(p)) + '.tmp')
                            os.replace(str(ef(p)) + '.tmp', ef(p))
                        else:
                            emb[p] = v
                    if i // a.textbatch % 25 == 0:
                        print('text', i + len(b), '/', len(P), flush=True)
        pipe = None
        gc.collect()
        torch.cuda.empty_cache()
        print('text', len(P), round(time.time() - t0, 1), 's', round(torch.cuda.max_memory_allocated() / 1e9, 2), 'GB', flush=True)
        if a.q8:
            from diffusers import Flux2Transformer2DModel, TorchAoConfig
            from torchao.quantization import Int8WeightOnlyConfig
            tr = Flux2Transformer2DModel.from_pretrained(a.model, subfolder='transformer', quantization_config=TorchAoConfig(Int8WeightOnlyConfig()), torch_dtype=dt)
            pipe = Flux2KleinPipeline.from_pretrained(a.model, transformer=tr, text_encoder=None, tokenizer=None, torch_dtype=dt)
            pipe.transformer.to(cuda)
            torch.cuda.set_per_process_memory_fraction(.8)
        else:
            pipe = Flux2KleinPipeline.from_pretrained(a.model, text_encoder=None, tokenizer=None, torch_dtype=dt)
            pipe.transformer.enable_group_offload(onload_device=cuda, offload_device=cpu, offload_type='leaf_level', use_stream=True, low_cpu_mem_usage=True)
        pipe.vae.to(cuda)
    else:
        pipe = Flux2KleinPipeline.from_pretrained(a.model, torch_dtype=dt)
        pipe.to(cuda)
    pipe.set_progress_bar_config(disable=True)
    print('load', round(time.time() - t0, 1), 's', flush=True)
    spent = 0
    for i, j in enumerate(jobs):
        wait_turn()
        t1 = time.time()
        L = j.get('in') or []; L = [L] if isinstance(L, str) else L; L = [Image.open(root / f) for f in L]; L = [(lambda b: (b.paste(v, (0, 0), v), b)[1])(Image.new('RGB', v.size, 'white')) if v.mode == 'RGBA' else v.convert('RGB') for v in L]; ref = (L if len(L) > 1 else L[0]) if L else None
        g = torch.Generator('cpu').manual_seed(j.get('seed', 1))
        kw = dict(width=j['w'], height=j['h'], num_inference_steps=j.get('steps', a.steps), guidance_scale=1.0, generator=g)
        if a.emb or emb:
            kw['prompt_embeds'] = (torch.load(ef(j['prompt'])) if a.emb else emb[j['prompt']]).to(cuda)
        else:
            kw['prompt'] = j['prompt']
        if ref is not None:
            kw['image'] = ref
        im = pipe(**kw).images[0]
        tmp = out / (j['out'] + '.tmp')
        im.save(tmp, 'WEBP', quality=90, method=6)
        os.replace(tmp, out / (j['out'] + '.webp'))
        dtm = time.time() - t1
        spent += dtm
        print(i + 1, '/', len(jobs), j['out'], round(dtm, 1), 's', '平均', round(spent / (i + 1), 1), 's', '峰值', round(torch.cuda.max_memory_allocated() / 1e9, 2), 'GB', '保留', round(torch.cuda.max_memory_reserved() / 1e9, 2), 'GB', flush=True)
print('done', flush=True)
