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
    if (feed) return feed[style || 'real']; const c = work; c.width = W; c.height = H; FishArt.draw(c, sp, ind, { style: style || 'real' }); if (ind && ind.cut && typeof cutFish === 'function') cutFish(c, ind.cut);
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
  return { pencil, wash, rub, tiles, rnd, brush, seal, washi, cnN, HF, INK, RED };
})();
