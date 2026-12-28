const noteMk = () => {
  const N = 256, cl = (v, a, b) => v < a ? a : v > b ? b : v, ss = (a, b, v) => { v = cl((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v); };
  let T = null;
  const rnd = seed => { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; };
  function value(oct, seed, pers) {
    const o = new Float32Array(N * N), r = rnd(seed); let amp = 1, tot = 0;
    for (const f of oct) {
      const g = new Float32Array(f * f); for (let i = 0; i < g.length; i++) g[i] = r();
      for (let y = 0; y < N; y++) { const v = y / N * f, y0 = Math.floor(v), fy = v - y0, sy = fy * fy * (3 - 2 * fy), a = (y0 % f) * f, b = ((y0 + 1) % f) * f; for (let x = 0; x < N; x++) { const u = x / N * f, x0 = Math.floor(u), fx = u - x0, sx = fx * fx * (3 - 2 * fx), x1 = (x0 + 1) % f, q = x0 % f; const p = g[a + q] + (g[a + x1] - g[a + q]) * sx, w = g[b + q] + (g[b + x1] - g[b + q]) * sx; o[y * N + x] += (p + (w - p) * sy) * amp; } }
      tot += amp; amp *= pers;
    }
    let mn = 9, mx = -9; for (const v of o) { if (v < mn) mn = v; if (v > mx) mx = v; } for (let i = 0; i < o.length; i++) o[i] = (o[i] - mn) / (mx - mn); return o;
  }
  function tiles() {
    if (T) return T;
    const grain = value([64, 128], 77, .8), low = value([4, 8, 16], 5, .55), low2 = value([4, 8, 16], 91, .55), mid = value([16, 32, 64], 31, .6);
    const fib = new Float32Array(N * N), r = rnd(9); for (let k = 0; k < 520; k++) { let x = r() * N, y = r() * N, a = (r() - .5) * .9 + (r() < .2 ? 1.5 : 0); const L = 14 + r() * 50, w = .25 + r() * .75; for (let i = 0; i < L; i++) { x += Math.cos(a); y += Math.sin(a); a += (r() - .5) * .16; const q = ((y | 0) & 255) * N + ((x | 0) & 255); fib[q] = Math.max(fib[q], w * Math.sin(Math.PI * i / L)); } }
    T = { grain, low, low2, mid, fib }; return T;
  }
  const at = (t, x, y) => t[(y & 255) * N + (x & 255)];
  const lerpAt = (t, x, y) => { const x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0, a = at(t, x0, y0), b = at(t, x0 + 1, y0), c = at(t, x0, y0 + 1), d = at(t, x0 + 1, y0 + 1); return a + (b - a) * fx + (c + (d - c) * fx - a - (b - a) * fx) * fy; };
  function blur(src, W, H, r) {
    if (r < .5) return Float32Array.from(src); const o = new Float32Array(W * H), t = new Float32Array(W * H), R = Math.max(1, Math.round(r)); let a = src, b = t;
    for (let p = 0; p < 2; p++) {
      const k = 1 / (2 * R + 1);
      for (let y = 0; y < H; y++) { let s = 0; const q = y * W; for (let i = -R; i <= R; i++) s += a[q + cl(i, 0, W - 1)]; for (let x = 0; x < W; x++) { b[q + x] = s * k; s += a[q + Math.min(W - 1, x + R + 1)] - a[q + Math.max(0, x - R)]; } }
      for (let x = 0; x < W; x++) { let s = 0; for (let i = -R; i <= R; i++) s += b[cl(i, 0, H - 1) * W + x]; for (let y = 0; y < H; y++) { o[y * W + x] = s * k; s += b[Math.min(H - 1, y + R + 1) * W + x] - b[Math.max(0, y - R) * W + x]; } }
      a = o; if (!p) a = Float32Array.from(o);
    }
    return o;
  }
  const work = typeof document === 'undefined' ? null : document.createElement('canvas'); let feed = null;
  function source(sp, ind, W, H, style) {
    if (feed) return feed[style || 'real']; const c = work; c.width = W; c.height = H; FishArt.draw(c, sp, ind, { style: style || 'real' }); if (ind && ind.cut && api.cut) api.cut(c, ind.cut);
    return c.getContext('2d').getImageData(0, 0, W, H).data;
  }
  function planes(d, W, H) {
    const n = W * H, A = new Float32Array(n), L = new Float32Array(n);
    for (let i = 0, j = 0; i < n; i++, j += 4) { const a = d[j + 3] / 255; A[i] = a; L[i] = a ? 1 - a + a * (d[j] * .299 + d[j + 1] * .587 + d[j + 2] * .114) / 255 : 1; }
    return { A, L };
  }
  function lines(P, W, H, k, o) {
    const n = W * H, s1 = Math.max(.6, k * .55), g1 = blur(P.L, W, H, s1), g2 = blur(P.L, W, H, s1 * 2.6), a1 = blur(P.A, W, H, s1), a2 = blur(P.A, W, H, s1 * 2.6), E = new Float32Array(n);
    for (let i = 0; i < n; i++) { const e = Math.max(Math.abs(a1[i] - a2[i]) * 3.4, i > W && i < n - W ? (Math.abs(a1[i + 1] - a1[i - 1]) + Math.abs(a1[i + W] - a1[i - W])) * s1 * 1.25 : 0), q = (g2[i] - g1[i]) * o.detail; E[i] = cl(Math.max(ss(.25, 1, e), ss(.08, .8, q)), 0, 1); }
    return E;
  }
  const seedOf = (sp, ind) => { let h = 2166136261; for (const c of sp.id) h = Math.imul(h ^ c.charCodeAt(0), 16777619); return (h ^ ((ind && ind.seed || 1) * 7919)) >>> 0; };
  function box(A, W, H) { let x0 = W, x1 = 0, y0 = H, y1 = 0; for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) if (A[y * W + x] > .4) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; } return [x0, y0, x1, y1]; }
  function range(F, A) { let mn = 1, mx = 0; for (let i = 0; i < F.length; i += 5) if (A[i] > .9) { if (F[i] < mn) mn = F[i]; if (F[i] > mx) mx = F[i]; } return [mn, Math.max(.22, mx - mn)]; }
  function pencil(cv, sp, ind, o) {
    o = o || {}; const W = cv.width, H = cv.height, t = tiles(), P = planes(source(sp, ind, W, H), W, H), k = o.k || Math.max(1, W / 300), r = rnd(seedOf(sp, ind)), E = lines(P, W, H, k * 1.12, { detail: 9 }), S = blur(P.L, W, H, k * 1.3), F = blur(P.A, W, H, k * 9);
    const I = planes(source(sp, ind, W, H, 'ink'), W, H).L, Ib = blur(I, W, H, k * 2.5), im = new ImageData(W, H), D = im.data, ox = r() * 256, oy = r() * 256, amp = 2.1 * k, sc = .42 / k, ca = Math.cos(-.62), sa = Math.sin(-.62), pr = o.press || 1, Bx = box(P.A, W, H), [mn, rg] = range(S, P.A);
    const get = (Q, x, y) => { x = x | 0; y = y | 0; return x < 0 || y < 0 || x >= W || y >= H ? 0 : Q[y * W + x]; };
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = y * W + x, u = x * sc + ox, v = y * sc + oy, n1 = lerpAt(t.low, u, v), n2 = lerpAt(t.low2, u, v), dx = (n1 - .5) * amp * 2, dy = (n2 - .5) * amp * 2;
      const l1 = get(E, x + dx, y + dy), l2 = get(E, x - dx * 1.6 + k * 1.2, y - dy * 1.6 - k), pv = .62 + .8 * lerpAt(t.low, u * .7 + 90, v * .7);
      let g = l1 * pv * .86 + l2 * .3;
      if (get(P.A, x + dx, y + dy) > .5) {
        const L = get(S, x + dx, y + dy), fm = 1 - ss(.62, 1, get(F, x, y)), tn = (1 - L) * .72 + (1 - (L - mn) / rg) * .22 + fm * .3 + .06 * n2;
        const h = (x * sa + y * ca) / k + (n1 - .5) * 7, s = (x * ca - y * sa) / k, id = Math.floor(h / 3.1), br = lerpAt(t.mid, s * .16 + id * 37, id * 11.3), st = Math.pow(.5 + .5 * Math.cos((h / 3.1 - id - .5) * 6.283), 1.5), on = ss(.2, .42, br);
        g += ss(.2, .92, tn) * (.1 + st * on * .6); const h2 = (x * sa * .2 + y) / k + (n2 - .5) * 6, st2 = Math.pow(.5 + .5 * Math.cos(h2 * 2.1), 1.5); g += ss(.6, 1.05, tn) * st2 * .4;
        const pt = ss(.5, .66, lerpAt(t.low, x * .13 / k + oy, y * .13 / k + ox)); if (pt) g += cl((get(I, x + dx, y + dy) - get(Ib, x + dx, y + dy)) * 6, 0, .5) * pt;
      }
      const gr = .5 + .85 * at(t.grain, x, y); g = cl(g * gr * pr, 0, .92); const j = i * 4; D[j] = 74; D[j + 1] = 72; D[j + 2] = 76; D[j + 3] = Math.round(g * 15) * 17;
    }
    const c = cv.getContext('2d'); c.putImageData(im, 0, 0);
    if (o.guide !== 0) guides(c, Bx, k, r, W, H); else cv.box = Bx;
    return cv;
  }
  function guides(c, B, k, r, W, H) {
    const [x0, y0, x1, y1] = B, w = x1 - x0, h = y1 - y0, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2; if (w < 8) return; c.save(); c.globalCompositeOperation = 'destination-over'; c.lineCap = 'round'; c.lineWidth = Math.max(.7, k * .62);
    const ln = (a, b, d, e, al) => { c.strokeStyle = `rgba(70,68,74,${al})`; c.beginPath(); c.moveTo(a, b); c.quadraticCurveTo((a + d) / 2 + (r() - .5) * 4 * k, (b + e) / 2 + (r() - .5) * 4 * k, d, e); c.stroke(); };
    ln(Math.max(1, x0 - w * .05), cy + (r() - .5) * 3 * k, Math.min(W - 1, x1 + w * .05), cy + (r() - .5) * 3 * k, .2);
    for (const u of [.02, .27, .8, .98]) { const x = x0 + w * u; ln(x, Math.max(1, cy - h * .5), x + (r() - .5) * 2 * k, Math.min(H - 1, cy + h * .5), .13); }
    for (let i = 0; i < 2; i++) { c.strokeStyle = `rgba(70,68,74,${.15 - i * .04})`; c.beginPath(); c.ellipse(x0 + w * (.41 + (r() - .5) * .02), cy + (r() - .5) * 3 * k, w * (.41 + i * .012), h * (.36 + r() * .05), (r() - .5) * .05, r() * 3, r() * 3 + 6.1); c.stroke(); } c.restore();
  }
  function wash(cv, sp, ind, o) {
    o = o || {}; const W = cv.width, H = cv.height, n = W * H, t = tiles(), d = source(sp, ind, W, H), P = planes(d, W, H), k = o.k || Math.max(1, W / 300), r = rnd(seedOf(sp, ind));
    const ch = [0, 1, 2].map(q => { const f = new Float32Array(n); for (let i = 0, j = q; i < n; i++, j += 4) f[i] = d[j] / 255 * P.A[i]; return blur(f, W, H, k * .9); }), Am = blur(P.A, W, H, k * .9), Ae = blur(P.A, W, H, k * 3.2), Lb = blur(P.L, W, H, k * 3), E = lines(P, W, H, k, { detail: 7 });
    const im = new ImageData(W, H), D = im.data, ox = r() * 256, oy = r() * 256, sc = .42 / k, amp = 1.7 * k;
    const bl = []; for (let i = 0; i < 3; i++) bl.push([W * (.2 + r() * .55), H * (.35 + r() * .3), W * (.05 + r() * .09)]);
    const get = (F, x, y) => { x = x | 0; y = y | 0; return x < 0 || y < 0 || x >= W || y >= H ? 0 : F[y * W + x]; };
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = y * W + x, u = x * sc + ox, v = y * sc + oy, n1 = lerpAt(t.low, u, v), n2 = lerpAt(t.low2, u, v), dx = (n1 - .5) * amp * 2, dy = (n2 - .5) * amp * 2, sx = x + dx * 1.4 + k * .8, sy = y + dy * 1.4 + k * .5;
      const m0 = get(Am, sx, sy); let al = 0, R = 0, G = 0, B = 0;
      if (m0 > .04) {
        const e2 = 2.2 * k, rl = m0 > .97 ? 1 : m0 / Math.max(m0, get(Am, sx + e2, sy), get(Am, sx - e2, sy), get(Am, sx, sy + e2), get(Am, sx, sy - e2)), m = ss(.3, .62, m0 + (at(t.mid, x, y) - .5) * .16), qx = sx | 0, qy = sy | 0, q = cl(qy, 0, H - 1) * W + cl(qx, 0, W - 1), mm = Math.max(.02, m0); let c0 = ch[0][q] / mm, c1 = ch[1][q] / mm, c2 = ch[2][q] / mm;
        const Lq = (c0 * .3 + c1 * .59 + c2 * .11), lv = 5.5, fl = Math.floor(Lq * lv + n1 * .7) / lv, tr = Lq + (fl + .09 - Lq) * .55, f = tr / Math.max(.05, Lq); c0 *= f; c1 *= f; c2 *= f;
        const mean = (c0 + c1 + c2) / 3, sa = 1.34; c0 = cl(mean + (c0 - mean) * sa, .03, .985); c1 = cl(mean + (c1 - mean) * sa, .03, .985); c2 = cl(mean + (c2 - mean) * sa, .03, .985);
        const eg = cl((m0 - get(Ae, sx, sy)) * 2.6, 0, 1); let den = .66 + .5 * (n2 - .35) + eg * .75 + (at(t.grain, x, y) - .5) * .3 + (at(t.mid, x * 2 | 0, y * 2 | 0) - .5) * .2;
        for (const b of bl) { const e = Math.hypot(x - b[0], y - b[1]) / b[2] + (at(t.mid, x >> 1, y >> 1) - .5) * .5; if (e < 1.25) den += e < .85 ? -.2 * (1 - e) : (1 - Math.abs(e - 1) / .25) * .2; }
        den = Math.max(.18, den); c0 = Math.pow(c0, den); c1 = Math.pow(c1, den); c2 = Math.pow(c2, den);
        const hl = ss(.8, .97, Lb[q]) * .5; al = m * (1 - hl * .5) * (1 - ss(.66, .86, Math.min(c0, c1, c2)) * (1 - ss(.72, .97, rl)) * .95); R = c0; G = c1; B = c2;
        const wt = Math.min(R, G, B), cov = cl(1 - wt * .92, .1, 1); if (rl < .8) al *= ss(.3, .8, rl); R = (R - (1 - cov)) / cov; G = (G - (1 - cov)) / cov; B = (B - (1 - cov)) / cov; al *= cov;
      }
      const l1 = get(E, x + dx, y + dy) * ss(.03, .3, get(Am, x + dx, y + dy)), lp = cl(l1 * (.5 + .6 * n1) * (.5 + .8 * at(t.grain, x, y)), 0, .82), oa = lp + al * (1 - lp), j = i * 4;
      if (oa > .01) { D[j] = cl((58 / 255 * lp + R * al * (1 - lp)) / oa, 0, 1) * 255; D[j + 1] = cl((52 / 255 * lp + G * al * (1 - lp)) / oa, 0, 1) * 255; D[j + 2] = cl((52 / 255 * lp + B * al * (1 - lp)) / oa, 0, 1) * 255; D[j + 3] = Math.round(oa * 31) * 8.22; }
    }
    cv.getContext('2d').putImageData(im, 0, 0); return cv;
  }
  function rub(cv, sp, ind, o) {
    o = o || {}; const W = cv.width, H = cv.height, n = W * H, t = tiles(), P = planes(source(sp, ind, W, H), W, H), k = o.k || Math.max(1, W / 300), r = rnd(seedOf(sp, ind)), I = planes(source(sp, ind, W, H, 'ink'), W, H);
    const a1 = blur(P.A, W, H, k * .8), a3 = blur(P.A, W, H, k * 5), g1 = blur(P.L, W, H, k * .5), g2 = blur(P.L, W, H, k * 2.4), Lb = blur(P.L, W, H, k * 5), ib = blur(I.L, W, H, k * 2.5), im = new ImageData(W, H), D = im.data, ox = r() * 256 | 0, oy = r() * 256 | 0, sc = .3 / k, [mn, rg] = range(Lb, P.A);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = y * W + x; if (a1[i] < .03) continue; const u = x * sc + ox, v = y * sc + oy, lo = lerpAt(t.low, u, v), l2 = lerpAt(t.low2, u * 1.4, v * 3), md = lerpAt(t.mid, x / k * .9 + ox, y / k * 1.5 + oy), gr = at(t.grain, x + ox, y + oy);
      const tn = (1 - (Lb[i] - mn) / rg) * .55 + (1 - Lb[i]) * .45, eg = cl((a1[i] - a3[i]) * 2, 0, 1), s1 = cl((I.L[i] - ib[i]) * 3.4, -.6, .8), ln = cl((g2[i] - g1[i]) * 5, -.6, .75);
      let den = .5 + tn * .38 + eg * .32 + ln * .6 - s1 * .95 + (lo - .5) * .34; const thin = .58 - den * .3 + (.5 - l2) * .5, dry = ss(.3, .62, thin * .62 + (md - .5) * .42 + (gr - .5) * .62); den = den * (1 - dry * .8) - at(t.fib, x, y) * .2;
      den = ss(.04, .9, den) * ss(.25, .6, a1[i] + (md - .5) * .3); const j = i * 4; D[j] = 32; D[j + 1] = 30; D[j + 2] = 30; D[j + 3] = Math.round(cl(den, 0, .95) * 15) * 17;
    }
    cv.getContext('2d').putImageData(im, 0, 0); return cv;
  }
  const HF = '"TWFHand","TWFHandB","PingFang TC",sans-serif', INK = '#26241f', RED = '#b2352a';
  function brush(c, txt, x, y, size, w, o) {
    o = o || {}; c.save(); c.font = size + 'px ' + HF; c.fillStyle = c.strokeStyle = o.col || INK; c.lineJoin = c.lineCap = 'round'; c.lineWidth = w; c.textBaseline = 'middle';
    if (o.h) { c.textAlign = o.al || 'left'; if (w) c.strokeText(txt, x, y); c.fillText(txt, x, y); } else { c.textAlign = 'center'; const st = size * (o.gap || 1.04); [...txt].forEach((ch, i) => { const q = y + size / 2 + i * st; if (ch === '.' || ch === '・') { c.beginPath(); c.arc(x, q, Math.max(1, size * .07), 0, 7); c.fill(); return; } if (w) c.strokeText(ch, x, q); c.fillText(ch, x, q); }); }
    c.restore();
  }
  function seal(c, x, y, s, txt, o) {
    o = o || {}; const px = Math.max(24, Math.round(s * (o.dpr || 2))), k = document.createElement('canvas'); k.width = k.height = px; const g = k.getContext('2d'), r = rnd(o.seed || 7), t = tiles(), L = [...txt], n = L.length;
    const e = () => (r() - .5) * px * .035, m = px * .05; g.fillStyle = o.col || RED; g.strokeStyle = g.fillStyle; g.lineJoin = 'round'; g.beginPath();
    const P = [[m, m], [px * .5, m * .8], [px - m, m], [px - m * .8, px * .5], [px - m, px - m], [px * .5, px - m * .8], [m, px - m], [m * .8, px * .5]].map(p => [p[0] + e(), p[1] + e()]); P.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); if (o.line) { g.lineWidth = px * .06; g.stroke(); } else { g.lineWidth = px * .05; g.stroke(); g.fill(); }
    if (!o.line) g.globalCompositeOperation = 'destination-out'; g.fillStyle = g.strokeStyle = o.line ? (o.col || RED) : '#000'; g.textAlign = 'center'; g.textBaseline = 'middle'; const cols = n > 2 ? 2 : 1, rows = Math.ceil(n / cols), fs = px * (n === 1 ? .74 : n === 2 ? .47 : .46); g.font = fs + 'px ' + HF; g.lineWidth = fs * .07;
    L.forEach((ch, i) => { const cx = cols === 1 ? px / 2 : i < rows ? px * .73 : px * .28, cy = n === 1 ? px * .52 : px * (.5 + ((i % rows) - (rows - 1) / 2) * .43); g.save(); g.translate(cx, cy); g.scale(n === 2 ? 1.5 : 1, 1); g.strokeText(ch, 0, 0); g.fillText(ch, 0, 0); g.restore(); });
    g.globalCompositeOperation = 'source-over'; const im = g.getImageData(0, 0, px, px), D = im.data, ox = r() * 256 | 0; for (let q = 0; q < px * px; q++) { if (!D[q * 4 + 3]) continue; const X = q % px, Y = q / px | 0, w = at(t.grain, X + ox, Y) * .6 + at(t.mid, X + ox, Y + ox) * .55; D[q * 4 + 3] *= 1 - ss(.72, .95, w) * .85; } g.putImageData(im, 0, 0);
    c.save(); c.translate(x + s / 2, y + s / 2); c.rotate(o.rot || 0); c.globalAlpha = o.a || .92; c.drawImage(k, -s / 2, -s / 2, s, s); c.restore();
  }
  function washi(c, W, H, o) {
    o = o || {}; const t = tiles(), im = c.getImageData(0, 0, W, H), D = im.data, k = o.k || 1, ox = (o.seed || 1) * 53 & 255, b = o.base || [246, 241, 230];
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4, u = x / k, v = y / k, q = (at(t.grain, u + ox | 0, v | 0) - .5) * 5 + (lerpAt(t.low, u * .5 + ox, v * .5) - .5) * 9 - at(t.fib, (u + ox) | 0, v | 0) * 13; D[i] = b[0] + q; D[i + 1] = b[1] + q; D[i + 2] = b[2] + q * 1.15; D[i + 3] = 255; }
    c.putImageData(im, 0, 0);
  }
  const CN = '〇一二三四五六七八九', cnN = n => { n = Math.round(n); if (n < 10) return CN[n]; if (n < 100) return (n >= 20 ? CN[n / 10 | 0] : '') + '十' + (n % 10 ? CN[n % 10] : ''); if (n >= 1000) return [...String(n)].map(d => CN[+d]).join(''); const r = n % 100; return CN[n / 100 | 0] + '百' + (r ? r < 10 ? '零' + CN[r] : CN[r / 10 | 0] + '十' + (r % 10 ? CN[r % 10] : '') : ''); };
  const NR = `lateoj|mouth:下巴比上顎突出;gill:前鰓蓋後緣有鋸齒;back:背側有黑點散布;d1:硬棘 12 到 15 根
schlegelii|ll:側線起點有一顆黑點;side:銀灰底，暗橫帶不明顯;pect:胸鰭帶橘黃色，其他鰭灰暗;anal:臀鰭第二棘特別粗
latus|pelv:腹鰭、臀鰭是黃的;anal:第二根棘最粗長;tail2:尾鰭下半偏黃
major|side:新鮮時有一點一點的藍;tail:尾鰭後緣黑、下緣白;d1:硬棘 12 根
fuscescens|d1:棘又細又尖，有毒;ll:側線起點下常有深斑;fork:分叉不深
lepturus|tail:沒有尾鰭，越來越細;d1:背鰭一路到尾，沒有硬棘;belly:沒有腹鰭
kasmira|side:四條藍線橫過身體;d1:鰭是鮮黃色
hippurus|d1:背鰭從頭頂一路到尾;head:成熟公魚額頭很高;side:銀底泛金，有一排排小暗斑
mullet|eye:眼睛蓋著一層脂膜;head:頭又寬又扁;d1:第一背鰭只有 4 根棘
sebastisc|head:頭上凹凸不平，有棘;back:背鰭基部有五塊白斑;d1:硬棘 12 根;side:雲石紋和白點
nilo|tail:整片尾鰭都是直條紋;d1:硬棘 15 到 18 根
hasu|anal:臀鰭很大，鰭條明顯
chanos|mouth:嘴小，沒有牙齒;fork:尾鰭大，深深分叉;d1:背鰭只有一片
dumerili|side:身體中間一條琥珀色縱帶;ped:尾柄旁沒有稜鱗
japonica|side:顏色素淨，沒有花斑;d1:背鰭和尾鰭連在一起
marmorata|side:一身斑駁花紋;d1:背鰭起點比白鰻前面
argus|body:身體接近方形;side:成魚的斑點可能只剩背側;d1:硬棘 10 到 11 根;anal:臀鰭棘 4 根
lates|mouth:嘴大，超過眼睛後面;tail:尾鰭是圓的;gill:前鰓蓋有鋸齒和硬棘
sarba|pelv:腹鰭上方有鮮黃色斑
undosqu|side:身體中線有 8 到 10 塊暗斑;ped:背上有一片小脂鰭
ignobilis|ll:尾巴前有一排硬稜鱗;belly:胸口有一塊沒長鱗;head:額頭很凸
sexfasc|gill:鰓蓋上角有小黑點;ll:尾巴前有 27 到 36 枚稜鱗
pelates|side:4 到 6 條細暗縱線
jarbua|side:三、四條彎彎的黑褐帶;tail:最下面一條延到尾鰭
sihama|side:沒有斑點，銀亮;ll:側線鱗大約 70 枚
vaigien|side:一條條金色縱線;d1:背鰭和臀鰭都很低
quinque|mouth:上顎後上角有稜角;pelv:胸鰭和腹鰭差不多長
awoara|side:四條暗橫帶，尾柄再一條;tail:背鰭、尾鰭有黃邊;body:全身小黃點
fasciatus|side:加上眼帶，一共七條黑帶;pelv:胸鰭、腹鰭是黑的;mouth:牙齒長成鸚鵡嘴;d1:硬棘 12 根
shibin|side:七條黑橫帶，幼魚最清楚;mouth:兩對鬚，嘴在下面
kuhua|mouth:下顎像鏟子，用來刮藻;head:成魚吻端有硬硬的追星;barb:兩對很短的鬚
girella|side:每片鱗的基部有小黑斑;tail:尾鰭末端內凹;head:頭背平直
plotosus|barb:四對鬚;side:兩條白線從頭到尾;d1:第一根棘有劇毒，邊緣有鋸齒;tail:背鰭、臀鰭和尾鰭連在一起
abudefd|side:五條寬寬的藍黑帶;back:前幾條帶之間常帶黃色;fork:尾鰭分叉
sjaponic|back:背上細紋彎彎曲曲
austral|back:背上斜紋彎彎曲曲;belly:肚子有細碎的波浪線
carp|barb:兩對鬚;d1:背鰭很長，15 到 20 根軟條;side:鱗片又大又厚
trachurus|ll:整條側線都是稜鱗，69 到 73 枚;ped:沒有小離鰭
auripes|eye:一條黑帶穿過眼睛，後面接白帶;side:深褐色橫線;tail:尾鰭邊緣透明
xige|gill:公魚的鰓蓋和頭下是橘紅色;ll:側線鱗 48 枚以上
macracan|eye:眼睛很大;mouth:嘴往上斜，下巴突出;anal:背鰭、臀鰭有鏽色小點
merra|body:深褐斑擠在一起，縫隙像網子;pect:胸鰭上有清楚的小黑點
kyphosus|side:鱗片一排金、一排藍;d1:背鰭和臀鰭都很低;tail:尾鰭稍微內凹
microcan|side:第五條黑帶往臀鰭轉折;belly:肚子下緣有幾顆斷開的黑點
lemuru|gill:鰓蓋後緣有一顆黑點;side:身體中間一條淡金線
gibbosar|d1:背鰭起點有一顆黑點;side:一條金色中線
equulal|back:背高高隆起;mouth:嘴伸出來時朝下;head:頭和胸口沒有鱗
kmugil|tail:尾鰭每葉兩條斜黑帶，尖端白;mouth:吻端和下巴偏黑
amphcla|side:兩條白帶，尾柄再一條;tail:尾鰭顏色比身體淡
jaydia|side:10 到 12 條褐色細帶
fistula|tail:尾鰭中間拖一條長絲;back:背上有兩條藍線或藍點
flavicau|side:兩條黃褐色縱帶;tail:尾鰭偏黃;eye:眼睛大
gerres|d1:第二根棘拉成長絲;pect:胸鰭很長，超過臀鰭起點
theraps|side:四條褐色縱帶;d1:背鰭硬棘部有大黑斑;gill:鰓蓋下面那根棘特別長
oyena|side:6 到 8 條很淡的暗帶
tol|ll:5 到 8 個直橢圓黑斑;d2:背鰭前葉外半截是黑的
crucian|mouth:沒有鬚;d1:背鰭前面那根硬棘有鋸齒;body:身體厚，尾柄短
intermed|mouth:下巴像針一樣伸長;side:4 到 6 條直斑;tail2:尾鰭下葉比上葉長
giuris|head:頭扁;mouth:嘴大，下巴突出;d1:硬棘 7 根
gambus|d1:背鰭很後面，對著臀鰭後段
indicus|head:頭壓得很扁;tail:尾鰭有 2 到 3 條黑橫紋;gill:鰓蓋兩根棘，下面那根最長
sordidus|ped:尾柄上面一塊黑斑;side:六條寬寬的灰帶
sexfas2|side:五條寬暗帶;tail:尾鰭上下葉各一條黑帶
diodon|eye:眼睛上下各一塊大褐斑;back:背上有大暗斑;body:全身硬刺，鰭上沒有斑點
wiebeli|eye:黑帶穿過眼睛，後面接白帶;side:斜斜的紅褐線;mouth:吻端是黑的
kanagurta|pect:胸鰭下緣附近有一顆黑點
trimacul|ped:尾柄上方有一顆黑斑;pect:胸鰭基部上面也有一顆
elopsm|mouth:上顎一直到眼睛後面;d1:背鰭只有一片
aeolus|side:散著長長的深褐斑
konosir|gill:鰓孔後面一顆黑點，後面跟著幾排小點;belly:肚子邊緣有鋸齒狀稜鱗
crumeno|eye:脂膜幾乎蓋滿眼睛;gill:鰓蓋邊有黑點;side:一條黃色縱帶
atule|eye:脂膜蓋住眼睛，只留一條直縫;ll:後段有稜鱗
djedaba|gill:鰓蓋上緣黑斑，上面有小白點;ll:39 到 51 枚稜鱗;tail:尾鰭偏黃，上葉尖端黑
monod|body:身體是菱形的;eye:眼睛大、嘴小;d1:鰭尖帶黃和灰黑
leptolep|side:一條寬寬的黃帶;gill:鰓蓋邊有大黑點;eye:眼睛很大
candidia|side:一條藍黑色縱帶，前半段斷斷續續;ped:尾柄末端一顆大黑斑
quadrli|side:一條條金黃色縱帶
triosteg|side:四條直黑帶;ped:尾柄兩側各有一根會立起來的尖棘;eye:一條黑帶穿過黃色的眼睛
spinus|side:迷宮一樣的細紋;eye:金色虹膜，中間十字紋;d1:棘有毒
cirrhit|gill:鰓蓋後上角有一顆鑲淡邊的深斑;side:紅褐色的不規則斑塊
nemjap|gill:鰓孔後面有一顆黑點;mouth:下顎往外翻
spilurpa|ped:尾柄上有黑斑，前面一塊黃;barb:下巴有一對鬚
crocodil|mouth:上下顎都像長針;body:身體是圓筒形;anal:背鰭、臀鰭前端高起來
cyaneac|body:全身亮藍色;d1:母魚背鰭後面有小黑點;tail:公魚尾巴是黃的
vari|gill:鰓蓋後面有暗斑，有時不明顯;ll:48 到 69 枚稜鱗
aurita|side:一條淡金色中線;gill:鰓孔後面有淡金色斑
luluna|side:暗帶裡的鱗片中心顏色淡，像網子;pect:胸鰭鰭條有 V 字紋，鰭棘有毒
cinereus|mouth:嘴很大，牙齒又大又明顯;head:吻很長
pony|nape:頸背有一塊暗斑;body:身體高，很會反光
sulphur|barb:下巴有一對鬚;d1:第一背鰭 8 根棘
tumbil|body:身體像雪茄;tail2:尾鰭下葉偏黑;head:頭尖又扁
pentoph|side:五顆眼斑，側線上下各兩顆
cinnamo|side:側線轉彎的地方有一顆眼斑;body:全身都是暗色小圈
lysan|ll:側線上下各一排暗斑;d2:背鰭前葉外半截全黑
kleinii|side:兩條寬寬的白帶;eye:黑帶直直穿過眼睛
tibicen|side:身體中間一塊長長的白斑;pelv:腹鰭偏黃;d1:鰭邊有一條細藍線
ebleek|tail2:尾鰭下半偏藍，沒有斑點;body:橘紅到褐色的小斑
russellii|back:背鰭下方有一顆黑斑
triacan|d1:第一背鰭前半的膜很黑;pelv:腹部兩根長棘，可以卡住立起來
argentata|pect:胸鰭很長，超過硬棘部的尾端
aureus|tail:尾鰭邊緣粉紅到鮮紅，沒有直條紋
flygurn|pect:胸鰭像翅膀，有藍色波紋;body:全身像盔甲
aruanus|side:白底，三條黑帶;pelv:腹鰭是黑的
virgatus|tail:尾鰭上葉拖著一條長絲;pect:胸鰭、腹鰭都很長
hemiculter|ll:側線在胸鰭後面突然往下折
diplop|tail:尾鰭是圓的;pelv:腹鰭很長;body:多半是一身黃
quoyi|mouth:下巴像針，但比頭短
formosce|side:一條條細藍線;tail:尾鰭是圓的
nipjapo|pect:胸鰭很長，到臀鰭起點
zillii|belly:肚子鮮紅;side:明顯的直條紋;d1:硬棘 14 到 16 根
tfxanth|side:背側有好幾條白線;tail:每一片鰭都是黃的
vitta|side:身體中間一條黃褐到黑色的縱帶
hispidus|body:背和側面滿是白點;belly:肚子是白條紋
mulloid|side:眼睛到尾巴一條黃線;back:第一背鰭下有暗斑;barb:下巴有一對鬚
vanicol|side:一條黃色縱帶;tail:每一片鰭都是黃的;barb:下巴有一對鬚
pmaculat|back:背上幾塊大黑斑，一塊像馬鞍
cornuta|head:眼睛上方一對長角;tail:尾鰭特別長;anal:後面還有一對往後的棘
hystrix|body:全身長刺，不生氣時往後倒;side:很多小黑點
abbotti|side:側線上有八塊圓暗斑;barb:一對短鬚
genivit|d1:第二根棘最長，拉成絲;side:三條褐色縱帶
hartzfel|side:六條暗橫帶;eye:大魚眼睛周圍有粉紅放射線
lunare|fork:尾鰭有黃色的新月;pect:藍色胸鰭帶粉紅;head:粉紫色的不規則帶
baillonii|ll:側線附近 1 到 6 顆小黑點;d2:背鰭、臀鰭前端高起
thazard|ped:背側 8 個、腹側 7 個小離鰭;d1:兩片背鰭離得很遠
rochei|back:沒鱗的地方有 15 條以上的寬暗帶;pect:胸鰭很短
efusca|head:頭扁、嘴大;d1:硬棘 7 根
guttatus|back:背鰭末端旁有一塊亮黃斑;d1:棘很粗，有毒;head:頭上有線條和斑點
berda|anal:第二根棘比第三根長
bilunul|ped:尾巴前有一塊黑色馬鞍斑
azurio|side:胸鰭上方有一塊斜斜的暗楔形
trimac|body:全身紅褐色小圓點
strifr|body:全身平行的深色條紋;head:頭上有一根小釣竿
coioides|side:橘褐色小斑，越大越淡;body:五條斜斜的暗帶，下面會分岔
malabar|mouth:嘴很大;tail:尾鰭後緣是平的;body:全身紅色，鰭也偏紅
commer|ll:側線上 5 到 8 塊灰色大圓斑;body:背上暗綠，肚子銀白
albacares|d2:第二背鰭很長，亮黃色;ped:8 到 10 個小離鰭;anal:臀鰭也拉得很長
pelamis|belly:肚子有 4 到 6 條暗縱帶;back:背上沒有花紋
platypt|d1:背鰭像一面帆;side:大約 20 條藍色直紋;mouth:上顎長成一把槍
glauca|mouth:吻又長又尖;pect:胸鰭又窄又長;back:背上深藍
nigricans|side:大約 15 列淡藍條紋;mouth:上顎長成一把槍
scylla|body:殼很光滑;head:前緣兩側的齒又寬又尖
charyb|back:殼上有白色十字紋;body:紅褐和白色的花紋;belly:腳和螯上有白點
portunus|head:殼兩邊各 9 根齒，最後一根最長;body:公的帶藍花紋，母的偏綠
psangu|back:殼後面有三顆暗紅斑;head:兩邊各 9 根齒，最後一根最長
grapsus|back:殼上綠白相間的橫紋;body:殼是圓的
monodon|side:一圈一圈的深色橫帶;head:額角上緣 7 到 8 根齒
diadema|body:長刺，黑色或黑白相間;back:中間有一圈橘色，旁邊五顆亮點
fangsia|head:眼睛前下方各有一個金綠色的圈
ranina|body:殼長得像一面盾，前寬後窄;head:螯和腳都是扁的
calapp|head:眼睛周圍有暗紅圈;body:兩隻大螯可以把臉遮住
carpil|back:殼上有九顆大紅斑;body:殼又圓又滑
lessoni|side:肉鰭從頭到尾，幾乎跟身體一樣長;body:裡面是透明的軟殼，不是硬骨板`, NA = `gigas D7 A1.7-8
grass R10-11
silverc R7-10
blackcarp R7-9
clarias R59-63
clariasg H4
moz D15-18 A3.7-12
pearl D17-18
lmbass D10 A3.10-12
striata R38-43
ayu R10-11
kuhlia D10 A3.11-12
rupestris D10 A3.9-11
marmorat D7 A1.8
sjaponica D12 A2.22-24
megalops R16-21
elops R23-27
kaakan D12 A3.7
drepane D8-10 A3.17-19
pacificus D11 A3.8-9
taiwanensis D11 A3.8-9
hypsel D12 A3.8
bleekeri D10-11 A3.8-9
nebulosus D10 A3.8
harak D10 A3.8
olivaceus D10 A3.8
griseus D10 A3.9-10
monotaxis D10 A3.9
argentim D10 A3.8
stellatus D10 A3.8
fulvus D10 A3.8
gibbus D10 A3.8
bohar D10 A3.8
rivulatus D10 A3.8
sebae D11 A3.10
erythro D11 A3.8-9
monostig D10 A3.8-9
fulviflam D10 A3.8
macolor D10 A3.10-11
coruscans D10 A3.8
filamen D10 A3.8
aprion D10 A3.8
chaetod D11-12 A3.7-9
lineatus D12-13 A3.7-8
nigripin D11 A3.9-10
cinerasc D11 A3.11-12
punctatus D11 A3.11-13
vermicul D13 A7.9
canalic D13 A7.9
akaara D11 A3.8
lanceol D11 A3.8
fuscogut D11 A3.8
quoyanus D11 A3.8
efascia D11 A3.8
leopard D7-8 A3.8
variola D9 A3.8
miniata D9 A3.8-9
cargus D9 A3.9
melampyg D9 A3.17-21 L
lalandi D5-6
rivoliana D8 A3.18-22
blochii D7 A3.16-18
maruadsi D9 A3.25-30
macarell D9 A3.27-31
cordyla D9 A3.16-17 L F7-9
speciosus D8 A3.15-17 L
ciliaris D7-8 A3.15-20 L
dentex D9 A3.21-22
elagatis D7 A2.18-22
affinis K F8-10
obesus D13-14 K F8-9
alalunga D11-14 K F7-10
commerson D15-18 K F8-10
niphonius D19-21 K F7-9
scogutt D15-18 K F7-10
koreanus D14-17 K F7-9
solandri K F8-9
sarda D17-19 K F8
audax R42-48
barracuda D6 A2.8
jello D6 A2.7-9
obtusata D6 A2.9
hians R23-26
sajori R14-18
diacanth D10-11 A2.7
crocea D9-10 A2.7-9
johnius D10-11 A2.7
eleuthero D9 A3.14-16
sextarius D9 A3.11-13
olivaceu R77-81
nigropun R10-11
lunaris R11-13
schoenl D13 A3.10
hortulan D9 A3.11
aygula D9 A3.12
trilob D9 A3.8
ghobban D9 A3.9
calotom D9 A3.9-10
unicorn D6 A2.27-30
xanthop D8-9 A3.23-25
scalprum D9
schlegel D13 A3.6-8
pterois D13 A3.6-8
cruentat D10 A3.13-14
spinifer D11
murdjan D11
multifas D8 A1.7 H1
upeneus D7
auriga D12-13 A3.19-21
orbicul D5 A3.25-29
caesio D10 A3.10-12
cuning D10 A3.10-12
monogram D10 A3.7
doederl D9 A3.6-8
zeus D9-11 B
beryx D4
spinosus R15-17
variegat R10-14
canadum D7-9
lobotes D11-12 A3.11-12
dorab R16-19
molitor R11-15
oscar D12-14 A3.16-20
candidia2 D7 A1.7-9
decuss D10 A3.8-9
quinquel D10 A3.8
ehrenb D10 A3.7-9
lentjan D10 A3.8
obsolet D10 A3.8
erythrac D10 A3.8
gnathod D10 A3.8-10
vosmeri D10 A3.7
bilinea D10 A3.7
barberin D8 A1.7 H1
cyclost D8 A1.7 H1
malabar2 D11 A3.8
maculat D11 A3.8
polyphek D11 A3.8
bruneus D11 A3.8-9
octofasc D11 A3.9
urodeta D9 A3.8-9
boenak D9 A3.8
laevis D7-8 A3.8
anyper D11 A3.8-9
papuens D9 A3.16-19 L
lugubris D9 A3.16-19 L
ductor D5-6 A3.15-17
equiseli R52-59
unicolor D13-15 K F6-7
tonggol K F9
sinensis D15-17 K F6-7
anastom R17-21
gibbosus D14 A3.7-8
vittatus D12-14 A3.7-8
diagram D9-10 A3.7
analis D11 A3.9-10
argentpo D12 A3.7
purpur D8 A3.10-12
tenuisp D9 A3.13-15
eoethin D9 A3.10
perditio D12 A3.11
hemigym D9 A3.11
pavo D9 A3.12-13
rubrovio D9 A3.9
hippos D9 A3.9
dussum D9 A3.24-26
lituratu D6 A2.27-30
argenteu D13 A7.9
oblongus R12-14
verruc D12-14 A3.5-6
rubrum D11
hamrur D10 A3.13-16
bengal D8 A2.13-14
multid D10 A3.8
ruvettus D13-15
lepidoc D8-9 F4-6
serpens A3.10-12 F5-6
ostich D11-12
uranosc D4-6
atherin D5-8 A1.12-17
plebeius D9 A2.11-12
teira D5-6
henioch D11-12 A3.17-19
evolans R9
rhodeus R13-14
pingtung R10
melanoth D15-17 A3.8-10
tricho D6-8
mykiss R14-16
awaous D7 A1.10
eleotris D7 A1.8
ophiocar D7 A1.7
boleoph R24-31
polyact D10-11 A2.9-10
otolith D10-11 A2.7-8
ilisha B
psenops D6-7 A3.24-28
formio L
malakich D9-10 A3.8-9
etelisc D10 A3.8
aphareus D10 A3.8
johnii D10 A3.8
bathybi D10 A3.7
psettod D9-11
lagocep R12-13
pomasemi D13 A3.18-22
zanclus D6-7
albula R15-19
cephson D9 A3.9
eareol D11 A3.8
etauv D11 A3.8
varalb D9 A3.8
seriolin D8-9 A2.15-18
ostorh D8 A2.8
ctenoch D8 A3.24-28
kingsal R10-14
sockeye R11-16
coho R9-13
chum R10-14
pink R10-15
cutthr R8-11
archar D4-5
laketr D4-5
dolly R10-16
argray R17-25
eugray D5-8
pike R17-25
walleye A2.11-14
euperch A2.7-10
smallmb D9-11
pollack R29-33
ling R75-83
atmack A1.12-13 K F5
herring R13-21
yelleye D13 A3.5-8
wsturg R44-48
mekong H1
nileper D7-8 A3.7-9
saratoga R20-24
rpirana R16-18 B
tigerf R10
hapuku D9-12 A3.7-9
attarp R13-16
bonefsh R15-19
permit D6-7
snook D8-9 A3.6
goliath D11 A3.8
rsnapr D10 A3.8-9
gsnapr D10 A3.7-8
gag D11 A3.10-12
atblue D12-14 F8-10
kingmk K F7-10
pacsnap D10 A3.8
eubass D8-10 A3.10-12
hexagon D11 A3.8
epsexf D11 A3.8
spiloto D11 A3.8
amblyce D11 A3.8
episti D11 A3.8
aurantia D9 A3.8-9
sexmac D9 A3.9
leopardc D9 A3.9-10
lutjanus D10-12 A3.8
auricil D10 A3.8
macular D10 A3.10
aphfurca D10 A3.8
microdon D10 A3.8
xanthoc D10 A3.8
flavomac D12-13 A3.7
distinct D10 A2.7
pawak D11 A2.7
nibe D10-11 A2.7
oualens D6
pulchel D5 A1.17
forster D10 A3.6
ephippus D9 A3.15-17
drepanel D8-9 A3.17-19
toxotes D4 A3.15-17
sciliata D10 A3.7-8
digramm D10 A3.11-12
ephippc D12-14 A3.20-23
punctfa D13-14 A3.17-18
imperat D13-14 A3.18-21
lutesc D8 A3.11
amblyce2 D8 A3.10-11
mesotho D12 A3.11-12
cfascia D9 A3.8
cheilio D9 A3.11-12
hemimela D9 A3.11
holoann D9 A3.12
holodol D9 A3.12
gaimard D9 A3.12
anampses D9 A3.11-13
stetho D9 A3.11
sieboldi D8-9 A3.10
quinqvit D8 A3.10-12
rivulat D9 A3.9
prasiog D9 A3.9
microrh D9 A3.9
forsteni D9 A3.9
sniger D9 A3.9
carolin D9 A3.9
septfas D13 A2.11-13
notatus D13 A2.13-14
cnotata D13-14 A2.10-12
cviridis D12 A2.9-11
coelest D13 A2.14-15
dascyl D12 A2.14-15
azysron D13 A2.11-12
alineat D9 A3.25-28
anigrica D9 A3.23-26
brevir D6 A2.27-30
olivace D9 A3.22-24
scopas D4-5 A3.19-21
nigrofus D9 A3.22-24
hexacan D6 A2.27-30
spunct D13 A7.9
vulpinus D13 A7.9
javus D13 A7.9
pcilia D8 A1.7 H1
pindicus D8 A1.7 H1
tragula D8 A1.6
semilin D8 A2.8
doeder D8 A2.8
macrodon D7 A2.8
sammara D11
caudimac D11
antenna D13 A3.6
radiata D11-13 A3.6-7
dzebra D13 A3.6-7
strongia D12 A3.5
minous D9-11 A2.7-10
inegocia D9
cociella D9
rubripes R16-19
reticul R10
stellat2 R10-12
patoca R9-11
inermis R13-14
rivulata R9-10
flavidus R15-16
meleagr R9
tetgibb R9
kurroid D9 A3.22-25 L
macroso D9 A3.27-30 L
helvola D9 A3.19-22 L
ovatus D7 A3.22-25
boops D9 A3.19-21 L
forsteri D6 A2.9
helleri D6 A2.8-9
putnamae D6 A2.7-9
hydussu R14-16
lutkei R12-15
argalus R12-15
vaigien2 D5 A3.7-9
seheli D5 A3.9
engraul R12-14 B
hamilt B
kammal B
stoleph R15-17 B
punctif R12-15 B
gracilis R12-13 B
thrissa B
brevir2 D8 A3.14
gjapon D10 A3.7
bindus D8 A3.14
iijimae R10
banares R10-11 H1
snantai R11-12
kaoping R10-11
convict D17-19
biocell D7 A1.8
taenioi D6 A1.42-47
gaureus D7 A1.7-9
giurinu D7 A1.8
maculaf D7 A1.8-9
nantai2 D7 A1.7-8
delicat D7 A1.7-10
lanyuen D7 A1.8
henchue D7 A1.7-8
rformos D7 A1.7-8
stiphod D6-7 A1.10-11
koiloma D7 A1.7-9
ocellar D7 A1.10
argenti A1.8-11
mabei D6-8 A1.7-9
decadac D4
cookeol D10 A3.12-14
polymix D4-6
setiger D6
antigon D8-9 A3.30-35
zenopsi D9 A3.24-25
angusti R51-57
lampris R48-55
bramajp R33-36
taract R33-37
harpado R11-13
erythcl D11 A3.9-10
dentexa D12 A3.8
pachyce D13 A3.6
setarch D11-13 A3.4-6
scombro D9-10 A3.12-13
malakic D10 A3.7-8
satyric D7
cyttops D7-8
pampusa R37-43
pampusc R43-50
thyrsit D19-21 A1.10-12 F5-7
molamol R15-18
ranzani R18
remoram R22-26
pinnatu D5-6 A3.24-28
brachys D8-11 K F5
gonorhy R10
kumu D9-10
symphor D10 A3.9
ornatus D10 A3.8
rubrioc D10 A3.8
bigibbu D11 A3.10-12
spinife D11-13 A3.7-8
parvisq D13-14 A2.22-24
rhadinu D9 A3.14-16
chloros D11 A3.8
areolat2 D7-8 A3.8
rogaa D9 A3.8-9
longisp D11 A3.8
ongus D11 A3.8
epheni D11 A3.8
morrhua D11 A3.7-8
radiosu D10 A3.8
typus D10 A3.8
argyrog D10 A3.8
sieboldi2 D10 A3.8
buergeri D8 A3.9
snyderi2 D5
guppy R7-8
swordt R11-14
kichiji D15-16 A3.5
wakasag R8-10
himemas R11-16
pherring R13-21 B
tawilis R15-18 B
goramy D12-14
dflath D8-9
swhit D12 A2.15-17
bbream D10-13 A3.8-10
tailor D8-9
kahawai D9 A3.9-10
dhufish D8 A3.9
sleepyc D7 A1.7-9
sbluefin K F8-10
tarakih D17-18 A3.14-15
gemfish D18-19 A2.13-16
bluenose D7-8 A3.15-17
trumpet D17-19 A3.26-30
kgwhit D12-14 A2.21-24
kob D10-11 A2.7
hapuu D11 A3.9
moi D9 A3.11
aholeh D10 A3.11-12
lingcod A3.21-24
blkrock D13-14 A3.7-9
sablef A3.15-19
kelpgr A1.23-24
stripb D9-11
lwhitef R11-13
pumpk D10-12 A3.8-11
sseatr D9-11 A2.10-11
bdrum D11 A2.5-7
ytsnap D10 A3.8-9
redgr D11 A3.8-10
cubera D10 A3.7-8
cjack D9 A3.15-18
smack D17-19 K F7-9
blackfin D13 F8
ladyf R25-29
chainp R17-21
wseab D10-11 A2.8-9
vermil D13 A3.7
ptredsn D10 A3.8
sierra D15-18 K F7-10
pbonito D17-19 K F8
srsnap D10 A3.8
ysnapr D10 A3.8
leopgr D11 A3.10-11
owhite D9 A2.23
pejer D6 A1.18-22
gthread D9 A3.11-12
afrsnap D10 A3.8
meagre D10-11
garrick D8 A3.17-21
musselc D11 A3.10
romanb D11-12 A3.7-9
steenb D11 A3.8
dassie D12 A3.13-14
roving D7-8 A3.8
hepset R9
yellowb D15-16 A3.10-11
monkf D8
rscorp D12 A3.5
athorse D9
garfish R16-20
hake R43-51
cdentex D11 A3.7-9
wsbream D11-12 A3.11-14
dgroup D11 A3.8-9
gilthd D11 A3.11-12
ltunny D15-16 K F8-10
promet D18-20
pinecon D5-7
flashli D6-7 A2.9-11
snipefi D6-8
sailban D4 A3.8-10
triodon R10-12
rhinop D12 A3.5
didacty D15-17 A2.10-12
russli D13 A3.7-8
diabol D12 A3.5-6
vlaming D6 A3.27-29
annulat D5 A2.27-28
tongan D5 A2.26-28
bluetang D9 A3.18-19
guttatu D9 A3.23-26
nigrica D9 A3.26-28
matasur D9 A3.23-24
japsurg D9
virgatu D13 A7.9
puellus D13 A7.9
lessoni2 D12-13 A3.7-8
picussw D12-14 A3.7-8
chrysow D13 A3.7-8
albovit D13 A3.7
kishin D11 A3.8-9
redfinem D10 A3.8
atkinso D10 A3.8
semicin D10 A3.8
lipoch D10 A3.8
bengasn D11 A3.8
carpono D10 A3.9
pinjalo D11 A3.8-10
pinlew D12 A3.8-9
zonatpr D10 A3.8
caerupa D10 A3.8
sordipa D10 A3.8
caeluna D10 A3.10-11
tilefus D10-12 A3.13
peronii D10 A3.7
hexodon D10 A3.7
zysron D10 A3.7
furcosu D10 A3.7
japsco D10 A3.7
taeniop D10 A3.7
margasc D10 A3.7
caninuspe D10 A3.7
nagasak D10 A3.7
inermisp D10 A3.7
eriomma D10 A3.7
corallgr D11 A3.8
stictus D11 A3.8
tukula D11 A3.8
cyanost D9 A3.7-8
spilopar D9 A3.9-10
igarash D9 A3.9
triso D11 A3.9-12
aulaco D9 A3.9
pogono D7 A3.8
squamant D10 A3.6-7
pleuran D10 A3.6-7
caprodo D10 A3.7-8
niphpri D10 A3.10
berndti D11
kuntee D11
vittamy D11
sargdia D11
frenasc D9 A3.9
oviceps D9 A3.9
schlesc D9 A3.9
festivu D9 A3.9
anchora D12-13 A3.9
fasciach D12 A3.10
robustu D13 A3.10
loxozon D12 A3.11-12
axilbod D12 A3.12-13
anthiob D12 A3.10-12
cleaner D9 A3.10
pentada D9 A3.12-13
chlorch D10 A3.8
unifaso D9 A3.8-11
pterago D9 A3.9-10
bandane D9 A3.11
trilobt D8 A3.11
meleaga D9 A3.11-13
novacul D9 A3.12-13
annulap D13 A3.20
sexstri D13-14 A3.18-19
xanthom D13-14 A3.16-18
pygopli D14 A3.17-19
vroliki D14 A3.16-17
bicolce D15 A3.17-18
trimacu D14 A3.17-19
lunulac A3.17-20
lunulat D13-14 A3.18-21
vagabun D13 A3.19-22
flavfor D12-13 A3.17-19
chelmon D9 A3.19-21
unimac D12-13 A3.18-20
ornatis D12-13 A3.20-23
lineola D12 A3.19-22
henmono D12 A3.17-19
singula D11-12 A3.17-18
coradio D8 A3.20-22
clownfi D10-11 A2.11-13
frenatu D9-10 A2.13-15
perider D9-10 A2.12-13
polymnu D10-11 A2.12-14
scelera R10-13
inermla R12-14
porphyr R12-17
manilen R9-11
mappapu R11-12
valentp R9
chilret R12-14
orbicuc R11-13
diaphal R9
atropus D9 A3.17-18
russdec D9 A3.25-28 L
tabldec D9 A3.24-26
bajadca D9 A3.22-24 L
dinemaca D9 A3.15-17 L
hedland D9 A3.16-18
oblongu D9 A3.15-17 L
uluamen D9 A3.17-18 L
tilleca D9 A3.16-18 L
molucup D8 A1.7
crassil D8 A1.7
pleurpa D8 A1.7 H1
qenieba D6 A2.7-9
petimba R13-15
strongy R12-15
hilsake R16-19 B
herklot R16-23 B
delicsp R11-13 B
coilmys B
setipin B
comenem B
reevesi B
macropen D11 A2.7
semifas D11 A2.7
ratabul D10
samariu R73-78
ingenuu D13 A2.17
pacifpa D5 A1.17-18
multipa D5 A1.19
millepa D4 A1.16-17
pinncir D10 A3.6
arcapar D10 A3.6
longhaw D10 A3.7
taractr R30-32
lactari D8-9 A3.25-28
psammow D8 A3.8
pentapr D9-10
tentori D5 A2.47-50
rhyacic D8 A1.8-9
gonionb H2
bunakag D7 A1.8
disjunc R10-14
lagosic D6-7 A1.10
trident D7 A1.10-11
kyuri R8-11
chika R9-11
tkajika D9-10
sanma R9-12 F4-6
argusch R49-54
sebarau R11
bronzef R7-9
julienb R13
sultan R9
rockbfh D14-16 A3.11-12
nannyg D6-7
redthro D10 A3.8
sootyg D11-12 A3.8-10
chatare D5-6 A3.15-17
bonybre B
inanga R10-12
yemulle D5 A3.12
jockst D12 A3.5
hoki D12-13
hkumu D8
hmamo D13 A2.13-15
yfsole R61-69
redlord D10-12
eulach R10-13
rockbass D10-13
longgar R6-9
mtwhite R11-15
pikemin R9-10
hogfish D14 A3.10
blackgr D11 A3.11-13
whgrunt D12 A3.9
lanesn D10 A3.8-9
muttons D10-11 A3.7-8
vermsna D12-13 A3.8
joltpor D12 A3.10
bluerun D9 A3.19-21
yelljac D8-9
ceromac D16-18 K F7-9
nassau D11-12 A3.8
horseye D8-9
mexbarr D10 A3.9
greenja R18-21
starryg D11 A3.8
bicuda R10-11
pescada D11 A2.5-6
boga R11-12
patblen D7-8
threesp D15-18 A3.9-13
silbut H4
bottlen R62-68
semutun H4
sixbard R24-25
bichir D9-11
eleccat H4
bobocro D11 A2.6-7
guachan D6 A2.8
whgroup D10-11 A3.7-9
carpent D12 A3.8
slinger D12 A3.8
santer D11-12 A3.8
whstump D11 A3.10-11
geelbek D10-11 A2.9-10
musscr D12 A3.8
whsteen D11 A3.8
yelhind D9 A3.8-10
galitil D15-17 A3.9-11
bayad H4
capelin R10-14
thicklp D5 A3.8-9
blackbr D11
ruffe A2.5-6
islgro D11 A3.10-12
atbonito D20-23 K F7-9
pandora D12 A3.8-9
corisju D8-10 A3.11-12
striste D11 A3.10-11
jacksme A1.21-26
whcroak D13-16 A2.11-12
gariba D12 A2.13-14
bluroc D13 A3.8-10
bocacc D13-15 A3.8-10
undulatus D9 A3.8
bolbomet D9 A3.9
flyblk R12-14`; let NM = null;
  function parse() { NM = new Map(); for (const l of NR.split('\n')) { const [i, q] = l.split('|'); if (q) NM.set(i, q.replace(/(\d) 到 (\d)/g, '$1～$2').split(';').map(s => { const k = s.indexOf(':'); return [s.slice(0, k), s.slice(k + 1)]; })); } for (const l of NA.split('\n')) { const a = l.split(' '), id = a.shift(); if (!id || NM.has(id)) continue; const o = [], R = s => s.replace('-', '～'); for (const c of a) { const v = c.slice(1); if (c[0] === 'D') o.push(['d1', `背鰭硬棘 ${R(v)} 根`]); else if (c[0] === 'R') o.push(['d1', `背鰭沒有硬棘，軟條 ${R(v)} 根`]); else if (c[0] === 'A') { const [p, q] = v.split('.'); o.push(['anal', `臀鰭棘 ${p} 根，軟條 ${R(q)}`]); } else if (c[0] === 'L') o.push(['ll', '側線後段有一排硬稜鱗']); else if (c[0] === 'B') o.push(['belly', '肚子邊緣有稜鱗']); else if (c[0] === 'H') o.push(['barb', ['', '一', '兩', '三', '四'][+v] + '對鬚']); else if (c[0] === 'K') o.push(['ped', '尾柄兩側有隆起的稜']); else if (c[0] === 'F') o.push(['ped', `背側有 ${R(v)} 個小離鰭`]); } if (o.length) NM.set(id, o); } }
  const notes = sp => { if (!NM) parse(); return NM.get(sp.id) || []; };
  const FR = { eye: [.12, .42], mouth: [.03, .56], barb: [.05, .66], head: [.15, .3], gill: [.25, .42], nape: [.24, .3], d1: [.42, .12], d2: [.64, .16], anal: [.66, .84], tail: [.95, .5], ped: [.82, .5], back: [.45, .26], side: [.5, .5], belly: [.45, .76], pect: [.3, .6], pelv: [.4, .86], ll: [.58, .42], body: [.55, .38] };
  const CR = { head: [.27, .5], back: [.5, .54], body: [.6, .5], belly: [.14, .6], side: [.5, .62] }, FN = { crab: CR, swimcrab: CR, mitten: CR, prawn: { head: [.07, .47] }, octopus: { head: [.63, .5] }, diadema: { back: [.5, .46], body: [.32, .74] }, squid: { side: [.76, .1] }, boxcrab: { head: [.44, .17], body: [.24, .28] } };
  function marks(sp, ind, W, H) {
    const q = FishArt.place(sp, ind, W, H); if (q) return q; const w = 160, h = Math.max(20, Math.round(160 * H / W)), A = planes(source(sp, ind, w, h), w, h).A, B = box(A, w, h), k = W / w, o = {}, F = FN[sp.tpl] || {};
    for (const a in FR) { const f = F[a] || FR[a], x = B[0] + (B[2] - B[0]) * f[0], y = B[1] + (B[3] - B[1]) * f[1]; let bx = x, by = y, bd = 1e9; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { if (A[j * w + i] < .5) continue; const d = (i - x) * (i - x) + (j - y) * (j - y); if (d < bd) { bd = d; bx = i; by = j; } } if (bd < 2) { bx = x; by = y; } o[a] = [bx * k, by * k]; } return o;
  }
  let fp = null;
  const font = () => fp || (fp = Promise.race([Promise.all(['TWFHand', 'TWFHandB'].map(f => document.fonts ? document.fonts.load('20px ' + f, '魚鰧') : 0)), new Promise(r => setTimeout(r, 6000))]).catch(() => { }));
  const cnD = s => { const [a, b] = String(s).split('.'); return cnN(+a) + (+b ? '・' + CN[+b] : ''); };
  function run(q) { feed = { real: q.a, ink: q.b }; let im = null; const cv = { width: q.W, height: q.H, getContext: () => ({ putImageData: x => { im = x; } }) }; api[q.style](cv, { id: q.sid }, { seed: q.seed }, { guide: 0 }); return { d: im.data.buffer, box: cv.box }; }
  let wk = null, wn = 0; const wq = new Map();
  function worker() {
    if (wk !== null) return wk; try { const u = URL.createObjectURL(new Blob(['const FishArt=null,SPMAP={};const N=(' + noteMk.toString() + ')();onmessage=e=>{const q=e.data;try{const r=N._run(q);postMessage({n:q.n,d:r.d,box:r.box},[r.d])}catch(x){postMessage({n:q.n,x:String(x)})}}'], { type: 'text/javascript' })); wk = new Worker(u);
      const drop = () => { wk = false; const L = [...wq.values()]; wq.clear(); L.forEach(f => f(null)); }; wk.onmessage = e => { const f = wq.get(e.data.n); wq.delete(e.data.n); if (f) f(e.data.x ? null : e.data); }; wk.onerror = e => { if (e.preventDefault) e.preventDefault(); drop(); }; } catch (e) { wk = false; } return wk;
  }
  function paint(cv, sp, ind, style) {
    const W = cv.width, H = cv.height, w = worker(); if (!w) { api[style](cv, sp, ind, {}); return Promise.resolve(cv); }
    return new Promise(res => { const n = ++wn, a = source(sp, ind, W, H), b = style === 'wash' ? null : source(sp, ind, W, H, 'ink'), seed = ind && ind.seed || 1, late = setTimeout(() => { const f = wq.get(n); wq.delete(n); if (f) f(null); }, 9000);
      wq.set(n, r => { clearTimeout(late); if (!r) { api[style](cv, sp, ind, {}); return res(cv); } const c = cv.getContext('2d'); c.putImageData(new ImageData(new Uint8ClampedArray(r.d), W, H), 0, 0); if (r.box) { const g = rnd(seedOf(sp, ind)); g(); g(); guides(c, r.box, Math.max(1, W / 300), g, W, H); } res(cv); });
      w.postMessage({ n, style, W, H, sid: sp.id, seed, a, b }, b ? [a.buffer, b.buffer] : [a.buffer]); });
  }
  const api = { pencil, wash, rub, tiles, rnd, brush, seal, washi, cnN, cnD, HF, INK, RED, notes, marks, font, cut: null, paint, _run: run };
  return api;
};
const Note = noteMk();
