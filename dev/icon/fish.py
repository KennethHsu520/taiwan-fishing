import numpy as np
from scipy.interpolate import PchipInterpolator as P
from scipy.ndimage import gaussian_filter

rng = np.random.default_rng(7)
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def gau(x, w): return np.exp(-(x / w) ** 2)
def mix(a, b, t): return a + (b - a) * t[..., None]
def C(h):
    h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)

TOP = P([0, .003, .010, .025, .05, .09, .14, .2, .27, .35, .45, .55, .65, .75, .85, .92, 1.0, 1.04],
        [-.040, -.024, -.006, .024, .068, .122, .168, .206, .234, .247, .243, .224, .19, .146, .098, .070, .063, .066])
BOT = P([0, .003, .010, .025, .05, .09, .14, .2, .3, .4, .5, .6, .7, .8, .9, 1.0, 1.04],
        [-.070, -.082, -.094, -.108, -.122, -.138, -.156, -.172, -.188, -.19, -.18, -.156, -.12, -.086, -.064, -.06, -.063])
WID = P([0, .003, .012, .03, .07, .13, .2, .3, .4, .5, .6, .7, .8, .9, 1.0, 1.04],
        [.012, .020, .031, .042, .058, .075, .086, .093, .092, .084, .070, .053, .037, .024, .0125, .0015])
OPX = P([-.175, -.15, -.12, -.08, -.03, .01, .05, .09, .13], [.13, .175, .222, .262, .29, .298, .288, .265, .235])
PRX = P([-.15, -.12, -.08, -.03, .02, .07, .12], [.10, .145, .185, .203, .206, .2, .19])
EYE = (.128, .073, .0315)

def body(nx=1500, nv=1200):
    q = np.linspace(0, 1, nx); x = 1.0399 * q ** 1.35
    ph = -np.pi / 2 + 2 * np.pi * np.arange(nv) / nv
    X, PH = np.meshgrid(x, ph, indexing='ij')
    t, b, w = TOP(X), BOT(X), WID(X)
    zc, H = (t + b) / 2, (t - b) / 2
    X = X + .018 * ss(.93, 1.04, X) * (np.sin(PH) ** 2 * 2 - 1)
    s, c = np.sin(PH), np.cos(PH)
    p = np.where(s > 0, 1.12, .82)
    Z = zc + H * s; Y = w * np.sign(c) * np.abs(c) ** p
    zn = s
    d = np.zeros_like(X); col = np.zeros(X.shape + (3,))

    He = (.215 ** .45) * H ** .55
    a = np.cumsum(np.gradient(x) / He[:, 0]) ; A = np.repeat(a[:, None], nv, 1)
    B = (Z - zc) / He + .12 * np.sin(np.clip((X - .25) * 3, 0, 3))
    pitch = .078
    ua, ub = A / pitch, B / (pitch * .80)
    j0 = np.round(ub)
    best = np.full(X.shape, 1e9); hh = np.zeros_like(X); idx = np.zeros(X.shape + (2,), int); rad = np.zeros_like(X); lat = np.zeros_like(X); lon = np.zeros_like(X)
    for dj in (-1, 0, 1):
        jj = j0 + dj; off = .5 * (np.mod(jj, 2))
        i0 = np.floor(ua - off)
        for di in (-1, 0, 1):
            ii = i0 + di; cx = ii + off; dx = ua - cx; dy = (ub - jj) * .80
            r = np.sqrt((dx / 1.02) ** 2 + (dy / .66) ** 2)
            ok = (r < 1) & (dx > -.35) & (cx < best)
            best = np.where(ok, cx, best)
            hh = np.where(ok, dx, hh); rad = np.where(ok, r, rad); lat = np.where(ok, dy, lat); lon = np.where(ok, dx, lon)
            idx[..., 0] = np.where(ok, ii, idx[..., 0]); idx[..., 1] = np.where(ok, jj, idx[..., 1])
    R = rng.random((4000, 400)); R2 = rng.random((4000, 400)); R3 = rng.random((4000, 400))
    ri, rj = np.mod(idx[..., 0], 4000), np.mod(idx[..., 1], 400)
    r1, r2, r3 = R[ri, rj], R2[ri, rj], R3[ri, rj]
    side = np.sign(c)

    xop = OPX(np.clip(Z, -.175, .13)); xpr = PRX(np.clip(Z, -.15, .12))
    inz = ss(.145, .115, Z)
    nape = ss(.17, .23, X + np.clip(Z - .1, 0, 1) * .55)
    behind = np.where(Z < .13, ss(-.002, .012, X - xop), nape)
    msk = behind * ss(1.05, 1.0, X)
    cheek = ss(0, .012, X - xpr) * ss(0.0, -.012, X - xop) * inz
    cheek2 = ss(.118, .15, X + (Z < .03) * .02) * ss(0, -.02, X - xpr) * ss(.05, .02, Z) * ss(-.11, -.07, Z)
    sm = np.maximum(msk, .75 * cheek + .60 * cheek2)
    scl = pitch * He
    d += sm * scl * (.085 * hh + .030 * (1 - rad ** 2)) * (.6 + .8 * r1)
    d += msk * scl * .005 * np.sin(rad * 34) * ss(.2, .5, rad)

    ed = X - xop
    d += inz * (.0050 * ss(-.095, -.010, ed) * ss(.0035, -.0045, ed) - .003 * gau(ed - .004, .005))
    ep = X - xpr
    d += inz * .0024 * ss(-.05, -.004, ep) * ss(.008, -.004, ep)
    ex, ez, er = EYE
    re = np.sqrt((X - ex) ** 2 + (Z - ez) ** 2)
    d += .004 * gau(re - er * 1.16, er * .16) - .012 * ss(er * 1.03, er * .9, re)
    d += -.0016 * gau(re - er * 1.55, er * .2) * ss(.03, .07, Z + .02)
    for nx_, nz_, rr in ((.079, .064, .0045), (.070, .058, .003)):
        dn = np.sqrt((X - nx_) ** 2 + ((Z - nz_) / .8) ** 2); d += -.004 * ss(rr, rr * .4, dn) + .0012 * gau(dn - rr * 1.4, rr * .5)
    zm = -.055 - .30 * X - 2.0 * X ** 2; gap = .0165 * np.clip(1 - X / .066, 0, 1) ** .8
    dm = np.abs(Z - zm) - gap; mx = ss(.076, .060, X)
    lipu = np.where(Z > zm, 1, 1.15)
    lip = mx * gau(dm - .0075, .0062) * (dm > -.002) * lipu
    d += .0062 * lip - .003 * mx * gau(dm - .0185, .003)
    mth = ss(.0015, -.003, dm) * ss(.068, .058, X)
    fold = np.abs(Z - (-.012 - .55 * X)); d += -.0020 * gau(fold, .0025) * ss(.02, .035, X) * ss(.095, .075, X)
    ll = zc + H * (.47 - .28 * ss(.3, .95, X)); dl = (Z - ll) / scl
    llm = gau(dl, .22) * msk * ss(.26, .30, X) * (np.abs(lon - .25) < .28)
    d += .0010 * llm

    dn_x = np.gradient(X, axis=0); dn = [np.gradient(v, axis=0) / dn_x for v in (X, Y, Z)]
    dv = [np.roll(v, -1, 1) - np.roll(v, 1, 1) for v in (X, Y, Z)]
    n = np.stack([dn[1] * dv[2] - dn[2] * dv[1], dn[2] * dv[0] - dn[0] * dv[2], dn[0] * dv[1] - dn[1] * dv[0]], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    sg = np.sign((n[..., 1] * Y).sum()); n *= sg
    fade = ss(0, .006, X)
    V = np.stack([X, Y, Z], -1) + n * (d * (.15 + .85 * fade))[..., None]
    V[..., 1] = V[..., 1] * (1 - .82 * mth); V[..., 0] += .050 * mth * ss(.06, 0, X)
    V[..., 2] = V[..., 2] + (Z < zm) * -.004 * ss(.09, .0, X)

    V[..., 0] += .010 * (Z < zm) * ss(.07, .0, X) * (1 - mth)
    up = zn
    back, bk2, flank, pale, belly = C('#8a1512'), C('#c42a1e'), C('#e85a44'), C('#f6b8a8'), C('#fdf0ea')
    k = up + .10 * np.sin(X * 9) * .5
    col = mix(np.broadcast_to(belly, col.shape), pale, ss(-.75, -.30, k))
    col = mix(col, flank, ss(-.42, .22, k)); col = mix(col, bk2, ss(.10, .62, k)); col = mix(col, back, ss(.5, .97, k))
    sc = .80 + .42 * r1
    edge = ss(.55, .98, rad)
    col = col * (1 + .6 * msk * (sc - 1))[..., None]
    silver = C('#f6d9d0'); col = mix(col, silver, msk * ss(.62, .15, rad) * (.10 + .52 * r2 ** 1.6) * ss(.95, .1, up))
    deep = C('#5a0f14'); col = mix(col, deep, msk * edge * (.16 + .34 * ss(-.35, .5, up)))
    pb = .93 + .05 * np.sin(X * 23 + Z * 31) * np.sin(X * 11 - Z * 47)
    spots = (r3 > pb) & (up > .08) & (up < .93) & (X > .2) & (X < .95)
    blue = C('#3fb4ea'); bm = msk * spots * ss(.60, .18, rad) * (.45 + .55 * r2); col = mix(col, blue, .92 * bm)
    hd = 1 - np.maximum(msk, 0)
    hc = mix(np.broadcast_to(C('#f6d3c6'), col.shape), C('#e2604c'), ss(-.62, .02, up)); hc = mix(hc, C('#ae2a20'), ss(.02, .55, up)); hc = mix(hc, C('#761414'), ss(.5, .95, up))
    fine = gaussian_filter(rng.standard_normal(X.shape), (3.2 * nx / 1000, 2.4 * nv / 800)); fine /= fine.std(); mid_ = gaussian_filter(rng.standard_normal(X.shape), (9 * nx / 1000, 7 * nv / 800)); mid_ /= mid_.std()
    hc = mix(hc, C('#f6dccf'), (.60 * cheek + .25 * cheek2) * ss(.55, -.3, up) * (.5 + .5 * r2)); hc = mix(hc, C('#7a2a2c'), np.clip(.16 * mid_ + .10 * fine, 0, .5) * ss(-.5, .2, up)); hc = mix(hc, C('#7c5a86'), .30 * ss(.35, .8, up) * np.clip(.5 + .4 * mid_, 0, 1)); d_h = hd * (1 - mth) * fine; hc = hc * (1 + (cheek + cheek2) * .35 * (r1 - .5))[..., None]
    hc = mix(hc, deep, (cheek + .7 * cheek2) * edge * .28)
    col = mix(col, hc, hd)
    col = mix(col, C('#4a0d10'), inz * .72 * gau(ed - .0035, .0045) + inz * .16 * gau(ep - .003, .006) * ss(-.13, -.04, Z))
    col = mix(col, C('#7a1a1c'), .5 * gau(np.sqrt((X - .30) ** 2 + (Z + .035) ** 2), .018))
    col = mix(col, C('#3a78b8'), .55 * gau(re - er * 1.35, er * .22) * ss(.01, .03, Z - ez))
    col = mix(col, C('#e58a78'), .55 * ss(.10, .02, X) * (Z < zm)); col = mix(col, C('#f0b09f'), .75 * lip); col = mix(col, C('#1a0506'), mth)
    col = mix(col, C('#2a0808'), ss(er * 1.06, er * .95, re))
    for nx_, nz_, rr in ((.079, .064, .0045), (.070, .058, .003)):
        dn = np.sqrt((X - nx_) ** 2 + ((Z - nz_) / .8) ** 2); col = mix(col, C('#220606'), .85 * ss(rr, rr * .5, dn))
    col = mix(col, C('#f7e6dd'), .5 * llm)
    col = mix(col, C('#d2382b'), ss(.955, 1.02, X) * .92)
    met = np.clip(.18 + .42 * msk * ss(.95, -.1, up) + .22 * cheek + .5 * bm, 0, 1) * (1 - mth) * (1 - .8 * lip)
    rough = np.clip(.40 + .15 * hd - .10 * msk + .05 * r2 + .5 * mth, .12, 1)
    i = np.arange(nx - 1)[:, None]; j = np.arange(nv)[None]; j2 = (j + 1) % nv
    F = np.stack([i * nv + j, i * nv + j2, (i + 1) * nv + j2, (i + 1) * nv + j], -1).reshape(-1, 4)
    if sg < 0: F = F[:, ::-1]
    capv = np.array([[.004, 0, -.055]]); nV = nx * nv
    cap = np.stack([np.full(nv, nV), np.arange(nv), (np.arange(nv) + 1) % nv], -1)
    V = V + n * (.00022 * np.clip(d_h, -2.5, 2.5) * ss(.02, .10, X))[..., None]
    return np.vstack([V.reshape(-1, 3), capv]), F, cap, np.vstack([np.clip(col, 0, 1).reshape(-1, 3), C('#1a0506')[None]]), np.append(met.ravel(), 0), np.append(rough.ravel(), .8)

def fin(base, dirs, lens, spine, cols, k=14, nt=90, curl=0., scallop=.0, wave=(0, 0, 0), stiff=None, edge=None, op=(.80, .97), branch=True, ynorm=None, side=0.):
    base, dirs, lens = np.asarray(base, float), np.asarray(dirs, float), np.asarray(lens, float)
    nr = len(lens); m = (nr - 1) * k + 1; r = np.linspace(0, nr - 1, m); ri = np.arange(nr)
    f = lambda a: P(ri, a)(r)
    b = np.stack([f(base[:, i]) for i in range(3)], -1); D = np.stack([f(dirs[:, i]) for i in range(3)], -1); D /= np.linalg.norm(D, axis=1, keepdims=True)
    L = f(lens); fr = np.abs(r - np.round(r)); sp = f(np.asarray(spine, float))
    L = L * (1 - scallop * sp * np.sin(np.pi * np.mod(r, 1)) ** 1.0 * .9)
    t = np.linspace(0, 1, nt)
    Tn = np.gradient(b, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True) + 1e-9
    N = np.cross(Tn, D); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    U, Tt = np.meshgrid(r, t, indexing='ij')
    pos = b[:, None] + D[:, None] * (L[:, None] * t[None])[..., None]
    back = np.array([1, 0, 0]); pos = pos + back * (curl * L[:, None] * t[None] ** 2)[..., None]
    a, w1, w2 = wave
    lat = a * L[:, None] * t[None] ** 1.6 * np.sin(w1 * U / nr * 2 * np.pi + w2 * Tt)
    sub = 1 + 3 * ss(.35, .55, t)[None] * (1 - sp[:, None]) if branch else np.ones_like(U)
    dist = np.abs(U - np.round(U))
    br = np.abs(np.mod(U * 4 + .5, 1) - .5) / 4
    wr = (.17 * (1 - .55 * t[None]) + .03)
    ray = np.maximum(ss(wr, wr * .35, dist), (1 - sp[:, None]) * ss(.35, .6, t)[None] * .75 * ss(.075, .02, br)) if branch else ss(wr, wr * .35, dist)
    seg = 1 - .25 * (1 - sp[:, None]) * ray * (np.mod(t[None] * L[:, None] / .0055, 1) < .22)
    hgt = .0030 * ray * (1 - .6 * t[None]) * seg
    pos = pos + N[:, None] * (lat + hgt)[..., None]
    c0, c1, c2 = [C(h) for h in cols]
    cc = mix(np.broadcast_to(c0, U.shape + (3,)), c1, ss(0, .7, Tt)); cc = mix(cc, c2, ray * .75)
    if edge:
        for (h, lo, hi, amt) in edge: cc = mix(cc, C(h), amt * ss(lo, hi, Tt))
    alpha = op[0] + (op[1] - op[0]) * ray; alpha = np.where(Tt < .12, np.maximum(alpha, 1 - Tt * 1.5), alpha) * (1 - .35 * ss(.93, 1, Tt) * (1 - ray))
    i = np.arange(m - 1)[:, None]; j = np.arange(nt - 1)[None]
    F = np.stack([i * nt + j, i * nt + j + 1, (i + 1) * nt + j + 1, (i + 1) * nt + j], -1).reshape(-1, 4)
    return pos.reshape(-1, 3), F, np.clip(cc, 0, 1).reshape(-1, 3), alpha.ravel(), ray.ravel()

def fins():
    out = {}
    n1, n2 = 12, 11; n = n1 + n2
    bx = np.concatenate([np.linspace(.285, .60, n1), np.linspace(.622, .835, n2)])
    base = np.stack([bx, 0 * bx, TOP(bx) - .006], -1)
    ang = np.radians(np.concatenate([np.linspace(4, 34, n1), np.linspace(38, 62, n2)]))
    ln = np.array([.056, .092, .116, .122, .120, .115, .109, .103, .097, .091, .086, .083, .085, .088, .090, .091, .090, .087, .082, .074, .064, .050, .030])
    out['dorsal'] = fin(base, np.stack([np.sin(ang), 0 * ang, np.cos(ang)], -1), ln, [1] * n1 + [0] * n2, ('#c02219', '#e8503c', '#ffb9a0'), scallop=.26, wave=(.10, .9, 1.2), curl=.10, edge=[('#7d1d20', .86, 1, .45)], op=(.80, .98))
    n1, n2 = 3, 9; bx = np.concatenate([np.linspace(.625, .665, n1), np.linspace(.685, .81, n2)])
    base = np.stack([bx, 0 * bx, BOT(bx) + .006], -1); ang = np.radians(np.concatenate([np.linspace(38, 42, n1), np.linspace(44, 64, n2)]))
    ln = np.array([.036, .072, .080, .084, .085, .083, .078, .071, .063, .053, .043, .032])
    out['anal'] = fin(base, np.stack([np.sin(ang), 0 * ang, -np.cos(ang)], -1), ln, [1] * n1 + [0] * n2, ('#e0654f', '#ec7059', '#ffcdbb'), scallop=.2, wave=(-.10, .8, 1), curl=.12, edge=[('#d8e4f0', .8, 1, .35)], op=(.74, .97))
    n = 19; v = np.linspace(1, -1, n); bz = .001 + v * .060
    base = np.stack([.990 + .012 * (1 - v ** 2), 0 * v, bz * .93], -1)
    ang = np.radians(34 * np.sign(v) * np.abs(v) ** .85)
    ln = .150 + .218 * np.abs(v) ** 2.1; ln[0] *= .78; ln[-1] *= .78; ln[1] *= .965; ln[-2] *= .965; ln *= np.where(v < 0, .965, 1)
    out['caudal'] = fin(base, np.stack([np.cos(ang), 0 * v, np.sin(ang)], -1), ln, [0] * n, ('#c22a20', '#e64a36', '#ffa088'), k=18, nt=130, wave=(.05, .5, 1), edge=[('#3a0d12', .86, .985, .80)], op=(.86, .98))
    n = 6; f = np.linspace(0, 1, n)
    for sd, nm in ((1, 'pelvL'), (-1, 'pelvR')):
        base = np.stack([.345 + .034 * f, sd * (.030 - .012 * f), BOT(.345 + .034 * f) + .010], -1); a = np.radians(62 + 10 * f)
        dr = np.stack([np.sin(a), sd * (.36 - .1 * f), -np.cos(a)], -1)
        out[nm] = fin(base, dr, [.150, .178, .176, .160, .136, .106], [1, 0, 0, 0, 0, 0], ('#e88a76', '#ea6f59', '#ffcfbf'), k=20, curl=.03, wave=(.04, .5, 1), edge=[('#cfe0f2', .8, 1, .4)], op=(.80, .97))
    n = 14; f = np.linspace(0, 1, n)
    for sd, nm in ((1, 'pecL'), (-1, 'pecR')):
        bx = .300 + .012 * f; bz = -.022 - .052 * f
        base = np.stack([bx, sd * (WID(bx) * .985), bz], -1); a = np.radians(-14 - 44 * f ** 1.1)
        dr = np.stack([np.cos(a), sd * (.30 + .10 * f), np.sin(a)], -1)
        ln = .335 * (1 - .80 * f ** .80); ln[0] *= .80; ln[1] *= .97
        out[nm] = fin(base, dr, ln, [0] * n, ('#b82a20', '#e8644f', '#ffbfab'), k=16, nt=130, wave=(.05, .4, 2), curl=0, op=(.62, .95), edge=[('#f3c9bb', .8, 1, .4)])
    return out
