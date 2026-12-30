import sys
from pathlib import Path
from PIL import Image
import mend
import touch
from build import ALT, HERE, OLD, PICK, SP, PULL, clone, load, pull, tone

PICK2 = dict(
    olivaceu=52, sflound=52, calhal=52, arsius=51, pentoph=52, cinnamo=51, tephrin=53, psettod=52, turbot=51, panther=51, mancusb=51, myriasb=53, plaice=52, kareius=52, cornutu=52, makogar=52, herzen=52, matsuka=51, numagar=51, flounder=51, kurogas=51, yelbell=51, yfsole=51, rocksol=51, winflou=52, eudab=51, athal=52, pahal=53, arrowt=52, ranzani=51, lessoni=51)


def pre(i):
    raw = HERE / f'{ALT[i]}.webp' if i in ALT else HERE / 'cut6' / f'{i}.webp'
    if i in OLD or not raw.exists():
        raw = HERE / 'cut' / f'{i}.webp'
    if i in PICK:
        return load(i, PICK[i])
    src, ref = clone(i, Image.open(raw).convert('RGBA')), Image.open(HERE / 'base' / f'{i}.webp')
    return pull(src, ref, PULL[i]) if i in PULL else tone(src, ref, SP[i]['grp'])


def one(i, dst):
    if i in PICK2:
        im = Image.open(HERE / 'cut10' / f'{i}_{PICK2[i]}.webp').convert('RGBA')
        im = mend.NEW[i](im) if i in mend.NEW else im
    else:
        im = pre(i)
        im = mend.PRE[i](im) if i in mend.PRE else im
        im = touch.fix(i, im, i not in PICK)
        if i == 'heptaca':
            im = touch.goat(im)
        im = mend.POST[i](im) if i in mend.POST else im
    im.save(dst / f'{i}.webp', 'WEBP', quality=82, method=6, alpha_quality=88)
    im.resize((336, round(336 * im.height / im.width)), Image.LANCZOS).save(dst / 's' / f'{i}.webp', 'WEBP', quality=76, method=6, alpha_quality=82)


if __name__ == '__main__':
    dst = Path(sys.argv[1])
    (dst / 's').mkdir(parents=True, exist_ok=True)
    ids = sys.argv[2:] or [*mend.PRE, *mend.POST, *PICK2]
    for i in ids:
        one(i, dst)
    print(len(ids))
