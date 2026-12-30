import json, math, random, subprocess, sys
from pathlib import Path

HERE = Path(__file__).parent


def mix(a, b, t):
    A, B = ([int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in (a, b))
    return ''.join(f'{round(x + (y - x) * t):02x}' for x, y in zip(A, B))


def dk(a, t=.4):
    return mix(a, '100c08', t)


def curve(pts, closed=True, k=.17):
    n = len(pts)
    cor = [len(p) > 2 for p in pts]
    P = [(p[0], p[1]) for p in pts]

    def tan(i):
        if cor[i] or (not closed and i in (0, n - 1)):
            return 0, 0
        a, b = P[(i - 1) % n], P[(i + 1) % n]
        return (b[0] - a[0]) * k, (b[1] - a[1]) * k
    d = f'M{P[0][0]:.1f} {P[0][1]:.1f}'
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        a, b, s, e = P[i], P[j], tan(i), tan(j)
        d += f'C{a[0] + s[0]:.1f} {a[1] + s[1]:.1f} {b[0] - e[0]:.1f} {b[1] - e[1]:.1f} {b[0]:.1f} {b[1]:.1f}'
    return d + ('Z' if closed else '')


class Art:
    def __init__(s, w, h, col, seed=3):
        s.w, s.h, s.c, s.e, s.d, s.n, s.r, s.clip = w, h, col, [], [], 0, random.Random(seed), None

    def fin(s, pts, col=None, rays=0, frm=None, to=None, op=1, edge=None):
        col = col or s.c[3]
        d = curve(pts)
        s.n += 1
        s.d.append(f'<clipPath id="f{s.n}"><path d="{d}"/></clipPath>')
        s.e.append(f'<path d="{d}" fill="#{col}" fill-opacity="{op}" stroke="#{edge or dk(col, .5)}" stroke-width="2"/>')
        if rays:
            g = ''
            for i in range(rays):
                t = (i + .5) / rays
                a = [frm[0][k] + (frm[1][k] - frm[0][k]) * t for k in (0, 1)]
                b = [to[0][k] + (to[1][k] - to[0][k]) * t for k in (0, 1)]
                g += f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}"/>'
            s.e.append(f'<g clip-path="url(#f{s.n})" stroke="#{dk(col, .45)}" stroke-opacity=".55" stroke-width="1.8">{g}</g>')
        return s

    def body(s, pts, cols=None, stops=(0, .3, .58, .9), flat=False):
        b, m, l = cols or s.c[:3]
        ys = [p[1] for p in pts]
        s.n += 1
        i = s.n
        d = curve(pts)
        if flat:
            xs = [p[0] for p in pts]
            s.d.append(f'<radialGradient id="g{i}" gradientUnits="userSpaceOnUse" cx="{sum(xs) / len(xs):.0f}" cy="{(min(ys) + max(ys)) / 2:.0f}" r="{(max(xs) - min(xs)) * .5:.0f}"><stop offset="0" stop-color="#{b}"/><stop offset=".6" stop-color="#{mix(b, m, .5)}"/><stop offset="1" stop-color="#{m}"/></radialGradient>')
        else:
            s.d.append(f'<linearGradient id="g{i}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{min(ys)}" y2="{max(ys)}"><stop offset="{stops[0]}" stop-color="#{dk(b, .15)}"/><stop offset="{stops[1]}" stop-color="#{b}"/><stop offset="{stops[2]}" stop-color="#{m}"/><stop offset="{stops[3]}" stop-color="#{l}"/></linearGradient>')
        s.d.append(f'<clipPath id="c{i}"><path d="{d}"/></clipPath>')
        s.clip, s.box = f'c{i}', (min(p[0] for p in pts), min(ys), max(p[0] for p in pts), max(ys))
        s.e.append(f'<path d="{d}" fill="url(#g{i})" stroke="#{dk(b, .45)}" stroke-width="2"/>')
        return s

    def spots(s, n, col, a, b, box=None, op=.9, ring=None, gap=1.4, asp=1):
        x0, y0, x1, y1 = box or s.box
        got, g = [], ''
        for _ in range(n * 40):
            if len(got) >= n:
                break
            r = s.r.uniform(a, b)
            x, y = s.r.uniform(x0, x1), s.r.uniform(y0, y1)
            if all(math.hypot(x - u, (y - v) * asp) > (r + w) * gap for u, v, w in got):
                got.append((x, y, r))
                if ring:
                    g += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r * 1.35:.1f}" ry="{r * 1.35 / asp:.1f}" fill="#{ring}"/>'
                g += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r:.1f}" ry="{r / asp:.1f}" fill="#{col}"/>'
        s.e.append(f'<g clip-path="url(#{s.clip})" opacity="{op}">{g}</g>')
        return s

    def patch(s, pts, col, op=.7, clip=True):
        s.e.append(f'<path d="{curve(pts)}" fill="#{col}" opacity="{op}"' + (f' clip-path="url(#{s.clip})"' if clip else '') + '/>')
        return s

    def mott(s, n, col, a, b, op=.45):
        x0, y0, x1, y1 = s.box
        for _ in range(n):
            x, y, r = s.r.uniform(x0, x1), s.r.uniform(y0, y1), s.r.uniform(a, b)
            s.patch([(x + r * s.r.uniform(.6, 1.3) * math.cos(t), y + r * .7 * s.r.uniform(.6, 1.3) * math.sin(t)) for t in [i * math.pi / 4 for i in range(8)]], col, op)
        return s

    def line(s, pts, col=None, w=3, op=.85):
        s.e.append(f'<path d="{curve(pts, False)}" fill="none" stroke="#{col or dk(s.c[0], .6)}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>')
        return s

    def dot(s, x, y, r, col, op=1):
        s.e.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#{col}" opacity="{op}"/>')
        return s

    def eye(s, x, y, r, iris='c8b88a', pupil='0c0a08', slit=False):
        s.dot(x, y, r * 1.18, dk(s.c[0], .55)).dot(x, y, r, iris)
        s.e.append(f'<ellipse cx="{x}" cy="{y}" rx="{r * (.28 if slit else .58):.1f}" ry="{r * (.7 if slit else .58):.1f}" fill="#{pupil}"/>')
        return s.dot(x - r * .25, y - r * .3, r * .16, 'ffffff')

    def gills(s, xs, y0, y1, lean=-6, w=3):
        for x in xs:
            s.line([(x, y0), (x - lean * .2 + 3, (y0 + y1) / 2), (x + lean, y1)], w=w)
        return s

    def svg(s):
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}"><defs>{"".join(s.d)}</defs><rect width="100%" height="100%" fill="#fff"/>{"".join(s.e)}</svg>'


SP = {s['id']: s for s in json.loads((HERE / 'sp.json').read_text(encoding='utf-8'))}
SHAPE = {}


def shape(*ids, w=1024, h=384):
    def go(f):
        for i in ids:
            SHAPE[i] = (f, w, h)
        return f
    return go


def make(i):
    f, w, h = SHAPE[i]
    a = Art(w, h, SP[i]['col'])
    f(a, i)
    return a.svg(), w, h


import shapes2, shapes3, shapes4

if __name__ == '__main__':
    out = HERE / 'base3'
    out.mkdir(exist_ok=True)
    ids = sys.argv[1:] or list(SHAPE)
    J = []
    for i in ids:
        v, w, h = make(i)
        J.append(dict(id=i, svg=v, w=w, h=h))
    (out / 'svg.json').write_text(json.dumps(J), encoding='utf-8')
    subprocess.run(['node', str(HERE / 'shapes.js'), str(out)], check=True)
    print(len(ids))
