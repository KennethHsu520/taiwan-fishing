  const NR = `@HAND@`, NA = `@AUTO@`; let NM = null;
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
