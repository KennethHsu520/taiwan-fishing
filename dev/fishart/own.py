import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from final import PICK

MARK = dict(
    pterois='d1:.45,.12;anal:.68,.78', antenna='d1:.45,.12;anal:.7,.72', radiata='d1:.42,.14;anal:.68,.74', dzebra='d1:.45,.1;anal:.68,.8', russli='d1:.42,.14;anal:.66,.78',
    luluna='side:.5,.45;pect:.4,.72', fistula='tail:.93,.45;back:.5,.4', cornuta='head:.08,.12;tail:.9,.52;anal:.74,.93', meleagr='d1:.68,.1', tetgibb='d1:.72,.42',
    snantai='d1:.52,.5', setiger='d1:.2,.5', monkf='d1:.2,.5', molamol='d1:.72,.12', kahawai='d1:.42,.08', flygurn='pect:.55,.75;body:.3,.32', rhinop='d1:.42,.12;anal:.68,.88',
    didacty='d1:.45,.12;anal:.68,.82', diaphal='d1:.67,.12', petimba='d1:.72,.42', samariu='d1:.1,.12', bronzef='d1:.49,.06', hoki='d1:.23,.1', cinereus='head:.08,.44;mouth:.06,.62', bagiomu='head:.08,.44;mouth:.06,.62', macrorh='head:.08,.44')

if __name__ == '__main__':
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    L = []
    for i in PICK:
        a = np.asarray(Image.open(src / f'{i}.webp').getchannel('A')) > 90
        H, W = a.shape
        y, x = np.where(a)
        b = [x.min() / W, y.min() / H, (x.max() + 1) / W, (y.max() + 1) / H]
        q = f"{i}|{','.join(f'{v:.3f}'.lstrip('0') or '0' for v in b)},{(y.max() + 1 - y.min()) / (x.max() + 1 - x.min()):.3f}"
        L.append(q + (f'|{MARK[i]}' if i in MARK else ''))
    out.write_text('\n'.join(L), encoding='utf-8')
    print(len(L), len('\n'.join(L)))
