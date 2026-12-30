import sys
from pathlib import Path
from PIL import Image
from final import PICK, clone, load
from tone import PULL, pull, tone
from touch import DOTS, SP, fix

HERE = Path(__file__).parent
ALT = dict(cyclost='cut5/cyclost_23', nigrica='cut5/nigrica_11', pelodis='cut5/pelodis_23', euprym='cut9/euprym_11', grapsus='cut9/grapsus_11', calapp='cut9/calapp_11', cypmon='cut9/cypmon_21')
OLD = set('hdiscu birgus psangu oratosq clarkii pandal rosenb monodon metaca menipp nerita'.split())
FIX = {i for i, s in SP.items() if s['tpl'] in ('goat', 'threadf', 'remora')} | {'calapp', 'cypmon'} | set(DOTS)


def one(i, dst):
    raw = HERE / f'{ALT[i]}.webp' if i in ALT else HERE / 'cut6' / f'{i}.webp'
    if i in OLD or not raw.exists():
        raw = HERE / 'cut' / f'{i}.webp'
    if i in PICK:
        im = load(i, PICK[i])
    elif raw.exists():
        src = clone(i, Image.open(raw).convert('RGBA'))
        ref = Image.open(HERE / 'base' / f'{i}.webp')
        im = pull(src, ref, PULL[i]) if i in PULL else tone(src, ref, SP[i]['grp'])
        if im is src and i not in FIX:
            (dst / f'{i}.webp').write_bytes(raw.read_bytes())
    else:
        return False
    out = dst / f'{i}.webp'
    if i in PICK or im is not src or i in FIX:
        im = fix(i, im, i not in PICK)
        im.save(out, 'WEBP', quality=80, method=6, alpha_quality=85)
    im.resize((336, round(336 * im.height / im.width)), Image.LANCZOS).save(dst / 's' / f'{i}.webp', 'WEBP', quality=74, method=6, alpha_quality=80)
    return True


if __name__ == '__main__':
    dst = Path(sys.argv[1])
    (dst / 's').mkdir(parents=True, exist_ok=True)
    no = set(Path(sys.argv[2]).read_text().split())
    ids = sys.argv[3].split(',') if len(sys.argv) > 3 else [i for i in SP if i not in no]
    miss = [i for i in ids if not one(i, dst)]
    print(len(ids) - len(miss), 'missing', len(miss), *miss[:20])
