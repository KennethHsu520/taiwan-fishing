import math
from __main__ import shape, SP, mix, dk, curve

K = dict(
    olivaceu=(.235, 'big', 0, 'dt', 1), sflound=(.225, 'big', 0, 'dt', .5), calhal=(.215, 'big', 0, 'dt', 1),
    arsius=(.265, 'mid', 0, 'dt', 1), pentoph=(.255, 'mid', 0, 'dt', 1), cinnamo=(.275, 'mid', 0, 'dt', 1), tephrin=(.27, 'mid', 0, 'r', .3),
    psettod=(.235, 'huge', 3, 't', .15), turbot=(.375, 'big', 1, 'r', 1), panther=(.285, 'small', 2, 'r', 1), mancusb=(.29, 'small', 2, 'r', 1), myriasb=(.31, 'small', 2, 'r', 1),
    plaice=(.255, 'small', 0, 'r', .3), kareius=(.24, 'small', 0, 'r', .1), cornutu=(.29, 'tiny', 4, 'r', .1), makogar=(.235, 'tiny', 0, 'r', .7), herzen=(.24, 'tiny', 0, 'r', .7),
    matsuka=(.26, 'mid', 0, 'r', .3), numagar=(.26, 'small', 0, 'r', .15), flounder=(.25, 'small', 0, 't', .2), kurogas=(.25, 'tiny', 0, 'r', .7), yelbell=(.275, 'small', 0, 'r', .1),
    yfsole=(.26, 'tiny', 0, 'r', .9), rocksol=(.255, 'small', 0, 'r', 1), winflou=(.245, 'tiny', 0, 'r', .15), eudab=(.245, 'small', 0, 'r', 1),
    athal=(.175, 'mid', 0, 'lun', 1), pahal=(.17, 'mid', 0, 'lun', 1), arrowt=(.165, 'huge', 3, 'em', .2))

SL, X0 = 800, 52


def hh(i):
    return int(math.ceil((K[i][0] * SL * 2 + 190) / 32) * 32)


def flat(a, i):
    R, mouth, eyes, tail, arch = K[i]
    H = R * SL
    c = a.h / 2
    f = dict(matsuka='b8a88a', numagar='a8803e', yfsole='b09a48').get(i, a.c[3])
    M = .44 if R < .3 else .47
    pd = .115 if R < .2 else .13
    p = pd / R * .42 * (1 if R < .2 else 1.15)

    def g(t):
        if t <= 0:
            return 0
        if t < M:
            return max(.0, math.sin(math.pi / 2 * t / M)) ** (.72 if R > .2 else .8)
        return p + (1 - p) * max(0, math.cos(math.pi / 2 * min(1, (t - M) / (1 - M)))) ** .82

    X = lambda t: X0 + SL * t
    top = lambda t: c - H * g(t)
    bot = lambda t: c + H * g(t)
    d0 = .3 if i == 'psettod' else .16 if i == 'arrowt' else .075
    fh = min(84, 40 + H * .2) * (.85 if R < .2 else 1)
    prof = lambda u: math.sin(math.pi / 2 * min(1, u / .42)) ** .85 * math.sin(math.pi / 2 * min(1, (1 - u) / .5)) ** .8 if 0 < u < 1 else 0
    xt = X(1)

    tw, hp = 118 if R >= .2 else 104, H * p
    if tail == 'lun':
        T = [(xt - 14, c - hp), (xt + 48, c - hp * 1.9), (xt + tw, c - H * .72, 1), (xt + tw - 26, c, ), (xt + tw, c + H * .72, 1), (xt + 48, c + hp * 1.9), (xt - 14, c + hp)]
    elif tail == 'em':
        T = [(xt - 14, c - hp), (xt + 50, c - hp * 1.7), (xt + tw, c - H * .55, 1), (xt + tw - 12, c), (xt + tw, c + H * .55, 1), (xt + 50, c + hp * 1.7), (xt - 14, c + hp)]
    elif tail == 'dt':
        T = [(xt - 14, c - hp), (xt + 50, c - hp * 1.7), (xt + tw - 14, c - hp * 2.1, 1), (xt + tw + 4, c), (xt + tw - 14, c + hp * 2.1, 1), (xt + 50, c + hp * 1.7), (xt - 14, c + hp)]
    elif tail == 't':
        T = [(xt - 14, c - hp), (xt + 50, c - hp * 1.7), (xt + tw - 8, c - hp * 2, 1), (xt + tw, c), (xt + tw - 8, c + hp * 2, 1), (xt + 50, c + hp * 1.7), (xt - 14, c + hp)]
    else:
        T = [(xt - 14, c - hp), (xt + 44, c - hp * 1.75), (xt + tw - 26, c - hp * 1.6), (xt + tw, c), (xt + tw - 26, c + hp * 1.6), (xt + 44, c + hp * 1.75), (xt - 14, c + hp)]
    a.fin(T, f, 13, ((xt - 14, c - hp * .9), (xt - 14, c + hp * .9)), ((xt + tw + 20, c - hp * 2.6), (xt + tw + 20, c + hp * 2.6)))
    kt = a.n
    ks = []
    for z, s0 in ((-1, d0), (1, .27)):
        e = .985
        n = 26
        edge = [(X(s0 + (e - s0) * k / n) + 26 * prof(k / n), c + z * (H * g(s0 + (e - s0) * k / n) + fh * prof(k / n))) for k in range(n + 1)]
        base = [(X(s0 + (e - s0) * k / 12), c + z * (H * g(s0 + (e - s0) * k / 12) - 14)) for k in range(12, -1, -1)]
        a.fin(edge + base, f)
        ks.append((a.n, s0, e, z))
        N = 62
        r = ''.join(f'<path d="M{X(t):.0f} {c + z * (H * g(t) - 6):.0f}L{X(t) + 34:.0f} {c + z * (H * g(t) + fh * 1.2):.0f}"/>' for t in [s0 + (e - s0) * k / N for k in range(N + 1)])
        a.e.append(f'<g clip-path="url(#f{a.n})" stroke="#{dk(f, .42)}" stroke-width="2.2" opacity=".6">{r}</g>')
    if i in ('numagar', 'matsuka'):
        for k, s0, e, z in ks:
            q = ''
            for n in range(7):
                t = s0 + .05 + (e - s0 - .1) * (n + .5) / 7
                x, y = X(t), c + z * H * g(t)
                if i == 'numagar':
                    q += f'<path d="M{x - 9:.0f} {y:.0f}L{x + 11:.0f} {y:.0f}L{x + 38:.0f} {y + z * fh * 1.2:.0f}L{x + 12:.0f} {y + z * fh * 1.2:.0f}Z" fill="#1c1812"/><path d="M{x + 14:.0f} {y:.0f}L{x + 44:.0f} {y:.0f}L{x + 72:.0f} {y + z * fh * 1.2:.0f}L{x + 42:.0f} {y + z * fh * 1.2:.0f}Z" fill="#c89a48" opacity=".7"/>'
                else:
                    q += f'<path d="M{x - 6:.0f} {y + z * 8:.0f}L{x + 12:.0f} {y + z * 8:.0f}L{x + 30:.0f} {y + z * fh * .86:.0f}L{x + 10:.0f} {y + z * fh * .86:.0f}Z" fill="#1c1812" opacity=".9"/>'
            a.e.append(f'<g clip-path="url(#f{k})">{q}</g>')
        q = ''.join(f'<path d="M{xt + 18:.0f} {c + v * hp * .75:.0f}L{xt + tw - 10:.0f} {c + v * hp * 1.35:.0f}" stroke="#1c1812" stroke-width="{13 if i == "numagar" else 10}"/>' for v in (-1, -.34, .34, 1))
        a.e.append(f'<g clip-path="url(#f{kt})">{q}</g>')
    if i == 'arsius' or i == 'olivaceu':
        for k, s0, e, z in ks:
            a.e.append(f'<g clip-path="url(#f{k})">' + ''.join(f'<circle cx="{X(s0 + (e - s0) * (n + .5) / 16) + 12:.0f}" cy="{c + z * (H * g(s0 + (e - s0) * (n + .5) / 16) + fh * .45):.0f}" r="7" fill="#{dk(f, .5)}" opacity=".5"/>' for n in range(16)) + '</g>')
    x = X(.2)
    a.fin([(x - 8, bot(.2) - 14), (x + 8, bot(.2) + 34), (x + 34, bot(.22) + 44), (x + 44, bot(.24) - 6)], f, 6, ((x - 6, bot(.2) - 10), (x + 40, bot(.24) - 8)), ((x + 4, bot(.2) + 60), (x + 52, bot(.24) + 50)))
    n = 24
    pts = [(X(k / n), top(k / n)) for k in range(n + 1)] + [(X(k / n), bot(k / n)) for k in range(n, 0, -1)]
    col = a.c[:3]
    a.body(pts, (mix(col[0], col[1], .35), col[1], mix(col[1], col[2], .3)), flat=True)
    box = (X(.2), top(M), X(.97), bot(M))
    s = SP[i]['pat']
    b0, dark = a.c[0], dk(a.c[0], .5)
    if i == 'olivaceu':
        a.mott(26, dark, 10, 24, .28).spots(46, dk(b0, .62), 5, 11, op=.7).spots(26, 'e6dcc4', 4, 8, op=.75)
    elif i == 'sflound':
        a.mott(24, dark, 10, 26, .28).spots(26, dk(b0, .55), 8, 15, op=.55)
    elif i == 'calhal':
        a.mott(26, dark, 10, 24, .26).spots(30, dk(b0, .5), 5, 11, op=.55).spots(24, 'd8ccb0', 4, 7, op=.6)
    elif i in ('arsius', 'cinnamo', 'pentoph'):
        a.mott(20, dark, 8, 20, .2).spots(44, dk(b0, .5), 5, 9, op=.6, ring=mix(a.c[2], 'ffffff', .1))
        E = dict(arsius=((.4, 0, 21), (.68, 0, 14)), cinnamo=((.41, -.02, 22),), pentoph=((.4, -.42, 17), (.4, .42, 17), (.66, -.34, 15), (.66, .34, 15), (.86, 0, 12)))[i]
        for t, v, r in E:
            y = c + v * H
            a.dot(X(t), y, r * 1.45, mix(a.c[2], 'fff4dc', .4), .85).dot(X(t), y, r, '2c2018', .95)
            for m in range(5):
                a.dot(round(X(t) + r * 1.15 * math.cos(m * 1.256)), round(y + r * 1.15 * math.sin(m * 1.256)), 3, 'f4ead4', .9)
    elif i == 'tephrin':
        a.mott(54, dark, 12, 34, .4).spots(26, 'cfc2a8', 5, 10, op=.5).spots(20, '1e1812', 5, 11, op=.6)
    elif i == 'psettod':
        for t in (.3, .47, .64, .81):
            a.patch([(X(t), top(t)), (X(t) + 64, top(t)), (X(t) + 74, c), (X(t) + 60, bot(t)), (X(t) - 2, bot(t)), (X(t) + 8, c)], '3c3828', .45)
        a.mott(18, dark, 10, 22, .22)
    elif i == 'turbot':
        a.mott(46, dark, 10, 26, .3).spots(90, dk(b0, .5), 4, 9, op=.6).spots(46, 'd4c8ac', 3, 7, op=.7)
        a.spots(60, mix(a.c[2], 'ffffff', .25), 4, 6, box, .8, dk(b0, .5), 2)
    elif i in ('panther', 'mancusb', 'myriasb'):
        blue = dict(panther='6a5a44', mancusb='4a8cc0', myriasb='5a90b0')[i]
        a.mott(26, dark, 10, 24, .22)
        if i == 'panther':
            a.spots(54, 'd8ccb4', 9, 17, None, .85, '5a4a36', 1.5).spots(40, '5a4a36', 4, 7, op=.6).spots(16, '5aa0c0', 4, 6, op=.8)
        elif i == 'mancusb':
            a.spots(60, mix(a.c[1], '6a6a50', .5), 9, 17, None, .85, blue, 1.5).spots(40, blue, 3, 6, op=.8).spots(20, '34341f', 6, 11, op=.55)
        else:
            a.spots(150, blue, 3, 5, op=.8).spots(30, 'e4dac4', 4, 7, op=.6)
        for t in ((.4, .7) if i != 'myriasb' else (.55,)):
            a.dot(X(t), c, 20, '2a2418', .55)
    elif i in ('plaice', 'flounder', 'eudab'):
        o = dict(plaice='dc5a28', flounder='c4763a', eudab='c07c3c')[i]
        a.mott(26, dark, 8, 20, .22).spots(28, o, 9 if i == 'plaice' else 6, 14 if i == 'plaice' else 10, box, .92 if i == 'plaice' else .7, mix(b0, 'e0d0b0', .35) if i == 'plaice' else None, 1.8)
        for k, s0, e, z in ks:
            a.e.append(f'<g clip-path="url(#f{k})">' + ''.join(f'<circle cx="{X(s0 + (e - s0) * (n + .5) / 9) + 12:.0f}" cy="{c + z * (H * g(s0 + (e - s0) * (n + .5) / 9) + fh * .42):.0f}" r="9" fill="#{o}" opacity=".8"/>' for n in range(9)) + '</g>') if i == 'plaice' else None
    elif i == 'kareius':
        a.mott(30, dark, 8, 22, .26).spots(24, 'dcd2bc', 5, 10, op=.55)
        for v, L in ((-.42, (.3, .92)), (0, (.3, .9)), (.42, (.32, .88))):
            for n in range(13):
                t = L[0] + (L[1] - L[0]) * n / 12
                y = c + v * H * g(t)
                a.e.append(f'<ellipse cx="{X(t):.0f}" cy="{y:.0f}" rx="13" ry="7" fill="#{mix(a.c[1], "c8baa0", .55)}" stroke="#{dk(b0, .5)}" stroke-width="2"/>')
    elif i == 'cornutu':
        a.mott(30, dark, 8, 20, .24).spots(120, dk(b0, .5), 4, 9, op=.7)
    elif i in ('matsuka', 'numagar'):
        a.mott(34, dark, 10, 26, .32)
        if i == 'numagar':
            a.spots(110, mix(a.c[2], 'ffffff', .1), 2, 4, op=.7)
    elif i in ('athal', 'pahal'):
        a.mott(44, dark, 10, 30, .32).spots(40, mix(a.c[2], 'ffffff', .1), 4, 9, op=.45)
    elif i == 'arrowt':
        a.mott(20, dark, 10, 26, .14)
    elif i == 'rocksol':
        a.mott(44, dark, 10, 28, .36).spots(16, 'c8a84a', 4, 7, op=.7).spots(12, 'a8483a', 4, 7, op=.55)
    elif i == 'kurogas':
        a.mott(44, dark, 12, 30, .36)
        for k, s0, e, z in ks:
            a.e.append(f'<g clip-path="url(#f{k})">' + ''.join(f'<path d="M{X(t) - 3:.0f} {c + z * H * g(t):.0f}L{X(t) + 9:.0f} {c + z * H * g(t):.0f}L{X(t) + 38:.0f} {c + z * (H * g(t) + fh * 1.2):.0f}L{X(t) + 26:.0f} {c + z * (H * g(t) + fh * 1.2):.0f}Z" fill="#1c1812" opacity=".85"/>' for t in [s0 + (e - s0) * (n + .7) / 8 for n in range(8)]) + '</g>')
    else:
        a.mott(44, dark, 8, 24, .3).spots(18, dk(b0, .5), 5, 10, op=.5)

    gx = X(.255)
    ly = c - H * .1
    L = [(gx - 6, ly - 8), (X(.3), ly - 8 - H * .2 * arch), (X(.36), ly - H * .16 * arch), (X(.42), ly + 4), (X(.6), c - 2), (X(.8), c), (X(.99), c)]
    a.line(L, dk(b0, .55), 3, .7)
    a.line([(X(.2), top(.17) + H * .3), (gx - 8, c - H * .34), (gx + 8, c), (gx - 12, c + H * .4), (X(.17), bot(.17) - H * .12)], dk(b0, .6), 4, .75)
    a.line([(X(.17), c - H * .1), (X(.185), c + H * .12), (X(.165), c + H * .32), (X(.13), c + H * .44)], dk(b0, .5), 3, .5)
    pl = 118 if eyes == 2 else 92
    py = c + H * .08
    a.fin([(gx + 10, py - 11), (gx + 46, py - 28), (gx + pl, py - 20), (gx + pl - 4, py + 8), (gx + 48, py + 18), (gx + 10, py + 11)], mix(f, a.c[2], .25), 7, ((gx + 10, py - 9), (gx + 10, py + 9)), ((gx + pl + 6, py - 32), (gx + pl + 6, py + 26)), op=.95)

    er = 19 if R < .2 else 21
    lx, lyy = X(.118), c - H * .1
    ux, uy = X(.13), lyy - er * 2.5
    if eyes == 2:
        lx, lyy, ux, uy = X(.105), c - H * .02, X(.155), c - H * .42
    if eyes == 1:
        lx, lyy, ux, uy = X(.125), c - H * .07, X(.148), c - H * .3
    if eyes == 3:
        lx, lyy, ux, uy = X(.125), c - H * .16, X(.15), top(.15) + er * 1.05
    if eyes == 4:
        er = 23
        lx, lyy, ux, uy = X(.092), c - H * .06, X(.112), c - H * .06 - er * 2.35
    if mouth == 'big':
        m = [(X(.004), c + H * .02), (X(.035), c + H * .07), (X(.08), c + H * .19), (X(.13), c + H * .29)]
    elif mouth == 'huge':
        m = [(X(.002), c + H * .0), (X(.04), c + H * .05), (X(.1), c + H * .2), (X(.17), c + H * .36)]
    elif mouth == 'mid':
        m = [(X(.004), c + H * .03), (X(.032), c + H * .09), (X(.066), c + H * .19), (X(.1), c + H * .27)]
    elif mouth == 'small':
        m = [(X(.004), c + H * .04), (X(.022), c + H * .11), (X(.045), c + H * .19), (X(.066), c + H * .24)]
    else:
        m = [(X(.003), c + H * .04), (X(.016), c + H * .1), (X(.03), c + H * .15), (X(.042), c + H * .17)]
    a.line([(x - 2, y - 11) for x, y in m[1:]], mix(a.c[1], 'e8c8b4', .4), 7, .55)
    a.line([(x - 3, y + 11) for x, y in m[1:]], mix(a.c[1], 'e8c8b4', .45), 8, .6)
    a.line(m, dk(b0, .75), 5, .95)
    if mouth in ('big', 'huge'):
        a.e.append(f'<g fill="#f2ead8">' + ''.join(f'<path d="M{x - 4:.0f} {y - 1:.0f}L{x + 4:.0f} {y - 1:.0f}L{x + 1:.0f} {y + 9:.0f}Z"/>' for x, y in [(m[0][0] + (m[3][0] - m[0][0]) * k, m[0][1] + (m[3][1] - m[0][1]) * (k ** 1.25)) for k in (.2, .34, .48, .62, .76)]) + '</g>')
    for x, y in ((lx, lyy), (ux, uy)):
        a.dot(round(x), round(y), er * 1.5, mix(b0, a.c[1], .4), .8)
        a.eye(round(x), round(y), er, 'a88c58')
    a.dot(round((lx + X0) / 2 + 6), round((uy + lyy) / 2 + 2), 4, dk(b0, .7), .8)
    a.marks = dict(eyes=[(lx, lyy, er), (ux, uy, er)])


for i in K:
    shape(i, w=1024, h=hh(i))(flat)


@shape('ranzani', w=1024, h=832)
def ranzani(a, i):
    c = 416
    b, m, l = '2e4658', '8fa0ae', 'eef2f4'
    f = '4a5a68'
    for z in (-1, 1):
        a.fin([(752, c + z * 172, 1), (792, c + z * 262), (846, c + z * 372), (872, c + z * 388), (880, c + z * 366), (884, c + z * 260), (890, c + z * 158, 1)], f, 15, ((760, c + z * 160), (886, c + z * 160)), ((838, c + z * 400), (892, c + z * 392)))
    a.fin([(856, c - 172, 1), (900, c - 160), (916, c - 90), (922, c), (918, c + 86), (902, c + 154), (856, c + 168, 1)], f, 17, ((866, c - 160), (866, c + 160)), ((930, c - 172), (930, c + 172)))
    top = [(50, c - 30), (92, c - 74), (160, c - 124), (260, c - 164), (400, c - 188), (560, c - 194), (720, c - 186), (840, c - 174), (890, c - 164)]
    bot = [(896, c + 158), (840, c + 172), (720, c + 186), (560, c + 192), (400, c + 184), (260, c + 158), (160, c + 116), (92, c + 66), (50, c + 28)]
    a.body(top + bot, (b, m, l), stops=(0, .16, .42, .72))
    S = [
        [(112, c - 20), (120, c + 20), (128, c + 58), (124, c + 100)],
        [(160, c - 28), (170, c + 26), (184, c + 84), (180, c + 140)],
        [(206, c - 26), (222, c + 30), (246, c + 96), (244, c + 164)],
        [(258, c - 60), (272, c + 10), (300, c + 90), (306, c + 180)],
        [(318, c - 100), (326, c - 20), (352, c + 70), (372, c + 188)],
        [(384, c + 70), (400, c + 110), (422, c + 150), (436, c + 190)],
        [(446, c + 96), (460, c + 126), (480, c + 158), (496, c + 192)],
    ]
    for p in S:
        for w, k in ((19, '2c3844'), (10, 'f0f4f6')):
            a.e.append(f'<g clip-path="url(#{a.clip})">')
            a.line(p, k, w, .92)
            a.e.append('</g>')
    a.spots(70, '26323e', 4, 8, (400, c - 170, 860, c + 60), .75)
    a.spots(30, 'dfe7ec', 4, 8, (700, c - 150, 880, c + 150), .7)
    for p in ([(790, c - 150), (796, c - 60), (788, c + 40)], [(830, c - 130), (838, c - 40), (830, c + 90)]):
        a.line(p, 'dfe7ec', 7, .6)
    a.fin([(352, c + 4), (392, c - 34), (470, c - 62), (520, c - 60), (504, c - 34), (430, c + 6), (366, c + 24)], '6c7c88', 9, ((356, c + 4), (364, c + 22)), ((530, c - 74), (516, c - 18)), op=.96)
    a.line([(338, c - 34), (334, c - 6), (340, c + 20)], '202c38', 5, .8)
    a.e.append(f'<ellipse cx="50" cy="{c - 2}" rx="10" ry="24" fill="#d8dcde" stroke="#3a444c" stroke-width="3"/>')
    a.line([(48, c - 20), (46, c - 2), (48, c + 16)], '1c2228', 4, .9)
    a.eye(190, c - 66, 25, 'a89c7c')
    a.marks = dict(eyes=[(190, c - 66, 25)])


@shape('lessoni', w=1024, h=448)
def lessoni(a, i):
    c = 224
    f = 'cdb9a6'
    for z in (-1, 1):
        a.fin([(404, c + z * 40, 1), (440, c + z * 96), (540, c + z * 134), (690, c + z * 168), (800, c + z * 166), (890, c + z * 118), (950, c + z * 48), (968, c, 1), (900, c, 1)], f, 34, ((410, c + z * 40), (960, c)), ((420, c + z * 190), (1010, c + z * 120)), edge='8c7664')
    arms = [(-60, 262, 13), (-40, 236, 15), (-20, 226, 16), (0, 222, 14), (20, 228, 16), (40, 238, 15), (60, 264, 13)]
    for y, x, w in arms:
        a.fin([(372, c + y * .55 - w), (310, c + y * .8 - w * .8), (x, c + y * 1.25 - 2), (x - 6, c + y * 1.3 + 2), (310, c + y * .8 + w * .8), (372, c + y * .55 + w)], 'd6c4b2', edge='8c7664')
    for z in (-1, 1):
        a.fin([(330, c + z * 10 - 6), (220, c + z * 16 - 6), (120, c + z * 18 - 6), (84, c + z * 22 - 12), (52, c + z * 22), (84, c + z * 22 + 12), (120, c + z * 18 + 6), (220, c + z * 16 + 6), (330, c + z * 10 + 6)], 'd6c4b2', edge='8c7664')
    a.body([(352, c - 40), (380, c - 56), (420, c - 52), (436, c), (420, c + 52), (380, c + 56), (352, c + 40)], ('c0ac98', 'dccab8', 'eee2d6'), flat=True)
    a.spots(26, '7a4632', 3, 6, op=.7)
    a.body([(414, c - 64), (470, c - 76), (600, c - 82), (740, c - 72), (860, c - 42), (950, c - 8), (962, c), (950, c + 8), (860, c + 42), (740, c + 72), (600, c + 82), (470, c + 76), (414, c + 64), (424, c)], ('c0ac98', 'e0d0be', 'f0e6da'), flat=True)
    a.spots(150, '7a4632', 3, 8, op=.62)
    for k in range(9):
        x = 460 + k * 52
        a.e.append(f'<path d="M{x} {c - 46 + k * 3}L{x + 4} {c - 8}M{x + 18} {c + 10}L{x + 14} {c + 48 - k * 3}" stroke="#faf4ea" stroke-width="7" stroke-linecap="round" opacity=".75"/>')
    for z in (-1, 1):
        a.dot(382, c + z * 62, 30, '6e8a78').eye(382, c + z * 62, 22, '7ab89a')
    a.marks = dict(eyes=[(382, c - 62, 22), (382, c + 62, 22)])
