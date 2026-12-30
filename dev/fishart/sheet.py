import json, sys
from pathlib import Path
from PIL import Image, ImageDraw

jobs, out, dst, cols, cw = sys.argv[1], Path(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
J = [j for j in json.loads(Path(jobs).read_text(encoding='utf-8')) if (out / (j['out'] + '.webp')).exists()]
rows = []
for i in range(0, len(J), cols):
    r = [(j, Image.open(out / (j['out'] + '.webp')).convert('RGB')) for j in J[i:i + cols]]
    r = [(j, im.resize((cw, round(im.height * cw / im.width)), Image.LANCZOS)) for j, im in r]
    rows.append((max(im.height for _, im in r) + 16, r))
S = Image.new('RGB', (cols * cw, sum(h for h, _ in rows)), 'white')
d = ImageDraw.Draw(S)
y = 0
for h, r in rows:
    for c, (j, im) in enumerate(r):
        S.paste(im, (c * cw, y + 14))
        d.text((c * cw + 4, y + 2), j['out'], fill='black')
    y += h
S.save(dst, quality=88)
print(S.size)
