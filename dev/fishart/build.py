import sys
from pathlib import Path
from PIL import Image
from final import PICK, load
from touch import SP, fix

HERE = Path(__file__).parent
FIX = {i for i, s in SP.items() if s['tpl'] in ('goat', 'threadf', 'remora')}


def one(i, dst):
    raw = HERE / 'cut' / f'{i}.webp'
    if i in PICK or i in FIX:
        if i not in PICK and not raw.exists():
            return False
        im = fix(i, load(i, PICK[i]) if i in PICK else Image.open(raw).convert('RGBA'))
        im.save(dst / f'{i}.webp', 'WEBP', quality=80, method=6, alpha_quality=85)
    elif raw.exists():
        im = Image.open(raw).convert('RGBA')
        (dst / f'{i}.webp').write_bytes(raw.read_bytes())
    else:
        return False
    im.resize((336, round(336 * im.height / im.width)), Image.LANCZOS).save(dst / 's' / f'{i}.webp', 'WEBP', quality=74, method=6, alpha_quality=80)
    return True


if __name__ == '__main__':
    dst = Path(sys.argv[1])
    (dst / 's').mkdir(parents=True, exist_ok=True)
    no = set(Path(sys.argv[2]).read_text().split())
    ids = sys.argv[3].split(',') if len(sys.argv) > 3 else [i for i in SP if i not in no]
    miss = [i for i in ids if not one(i, dst)]
    print(len(ids) - len(miss), 'missing', len(miss), *miss[:20])
