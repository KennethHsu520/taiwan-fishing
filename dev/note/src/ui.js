  const ntQ = []; let ntOn = 0;
  const ntPump = () => { if (ntOn) return; ntOn = 1; const go = () => { let j; while ((j = ntQ.shift()) && !j.i.isConnected); if (!j) { ntOn = 0; return; } let p; try { p = j.r(); } catch (e) { } Promise.resolve(p).catch(() => { }).then(() => requestAnimationFrame(go)); }; requestAnimationFrame(go); };
  function noteTo(host, sp, ind, style, w, h, cls) {
    w = Math.round(w); h = Math.round(h); const i = new Image(); i.alt = ''; i.width = w; i.height = h; i.decoding = 'async'; i.className = 'nti' + (cls ? ' ' + cls : ''); host.appendChild(i);
    const pk = Pix.fish(sp, ind, 'n' + style, w, h), kk = 'n' + pk, on = () => i.classList.add('on'); i.onload = on; if (thumbs.has(kk)) { i.src = thumbs.get(kk); return i; }
    const set = b => { if (!thumbs.has(kk)) thumbs.set(kk, URL.createObjectURL(b)); i.src = thumbs.get(kk); };
    Pix.get(pk).then(b => { if (b) return set(b); ntQ.push({ i, r: () => { if (thumbs.has(kk)) { i.src = thumbs.get(kk); return; } const c = document.createElement('canvas'), d = Math.min(2, window.devicePixelRatio || 1); c.width = Math.round(w * d); c.height = Math.round(h * d); return Note.paint(c, sp, ind, style).then(() => Pix.keep(pk, c, 'image/webp', .9)).then(b2 => { if (b2) set(b2); }); } }); ntPump(); });
    return i;
  }
  const rubInd = f => ({ seed: 1 + (f.seed || 1) % 3, fat: Math.round((f.fat || 1) * 20) / 20, mut: null, inj: f.inj || [], jit: { h: 0, s: 0, l: 0 }, cut: f.cut });
  const ntDate = t => { const d = new Date(t); return `${d.getMonth() + 1}/${d.getDate()}`; }, ntDay = t => { const d = new Date(t); return Note.cnN(d.getMonth() + 1) + '月' + Note.cnN(d.getDate()) + '日'; };
  const spotNm = id => SPOTMAP[id] ? SPOTMAP[id].name.replace(/（.*）/, '') : '';
  const ntU = s => [...s].reduce((q, c) => q + (/[\x00-\x7f]/.test(c) ? .55 : 1), 0); let ntSeg;
  function ntWrap(s, n) {
    if (ntU(s) <= n) return [s]; const q = s.indexOf('，'); if (q > 0 && ntU(s.slice(0, q + 1)) <= n + .3 && ntU(s.slice(q + 1)) <= n) return [s.slice(0, q + 1), s.slice(q + 1)]; if (ntSeg === undefined) { try { ntSeg = new Intl.Segmenter('zh-Hant', { granularity: 'word' }); } catch (e) { ntSeg = null; } }
    const W = ntSeg ? [...ntSeg.segment(s)].map(x => x.segment) : [...s], T = []; for (const w of W) { if (T.length && (/^[，。、的了～ ]/.test(w) || /[\d ～第]$/.test(T[T.length - 1]))) T[T.length - 1] += w; else T.push(w); }
    const L = Math.ceil(ntU(s) / n), goal = ntU(s) / L, o = []; let c = ''; for (const w of T) { const now = ntU(c), nx = now + ntU(w); if (c && o.length < L - 1 && (/，$/.test(c) && now > goal * .55 || nx - goal > goal - now)) { o.push(c.trim()); c = w; } else c += w; } if (c) o.push(c.trim()); return o;
  }
  function plate(host, sp, ind, style, L, o) {
    o = o || {}; const w = o.w || host.clientWidth || 340, q0 = FishArt.place(sp, ind, 1000, 1000), rt = q0 ? q0.ratio : .5, fh = Math.round(Math.max(w * .24, Math.min(w * .62, w * rt * 1.1))), M = Note.marks(sp, ind, w, fh), fs = 17, lh = 21, UP = new Set(['eye', 'd1', 'd2', 'back', 'head', 'gill', 'nape', 'll', 'body']);
    const it = L.slice(0, 4).map(([a, t]) => { const ln = ntWrap(t, w < 330 ? 8.2 : 9.4), p = M[a] || M.side; return { a, ln, p, bw: Math.max(...ln.map(ntU)) * fs * .97 + 4, up: UP.has(a) }; });
    let up = it.filter(x => x.up), dn = it.filter(x => !x.up); const mv = (A, B, s) => { while (A.length > 2 && B.length < 2) { A.sort((x, y) => s * (x.p[1] - y.p[1])); B.push(A.pop()); } }; mv(up, dn, 1); mv(dn, up, -1);
    if (up.length === 2 && !dn.length) { up.sort((x, y) => x.p[1] - y.p[1]); dn.push(up.pop()); } else if (dn.length === 2 && !up.length) { dn.sort((x, y) => y.p[1] - x.p[1]); up.push(dn.pop()); }
    const band = A => { A.sort((x, y) => x.p[0] - y.p[0]); if (A.length === 1) A[0].x = Math.max(A[0].bw / 2 + 2, Math.min(w - A[0].bw / 2 - 2, A[0].p[0])); else if (A.length === 2) { const [a, b] = A; a.x = Math.max(a.bw / 2 + 2, Math.min(w - b.bw - 14 - a.bw / 2, a.p[0] - 12)); b.x = Math.min(w - b.bw / 2 - 2, Math.max(a.x + (a.bw + b.bw) / 2 + 12, b.p[0] + 12)); } return A.length ? Math.max(...A.map(x => x.ln.length)) * lh + 16 : 4; };
    const tb = band(up), bb = band(dn), H = tb + fh + bb; host.style.height = H + 'px'; let s = '', T = '';
    const put = (x, isUp) => { const n = x.ln.length * lh, ty = isUp ? tb - 14 - n : tb + fh + 14, y0 = isUp ? ty + n + 1 : ty - 1, ax = x.p[0], ay = tb + x.p[1], mx = x.x + (ax - x.x) * .25, my = y0 + (ay - y0) * .6; s += `<path d="M${x.x.toFixed(1)} ${y0.toFixed(1)}Q${mx.toFixed(1)} ${my.toFixed(1)} ${ax.toFixed(1)} ${ay.toFixed(1)}"/><circle cx="${ax.toFixed(1)}" cy="${ay.toFixed(1)}" r="2.6"/>`; T += `<span style="left:${(x.x - x.bw / 2 - 6).toFixed(1)}px;top:${ty}px;width:${(x.bw + 12).toFixed(1)}px">${x.ln.map(esc).join('<br>')}</span>`; };
    up.forEach(x => put(x, true)); dn.forEach(x => put(x, false));
    host.innerHTML = `<div class="ntf" style="top:${tb}px;height:${fh}px"></div><svg class="ntl" viewBox="0 0 ${w} ${H}" width="${w}" height="${H}" aria-hidden="true">${s}</svg><div class="ntt">${T}</div>`; host.classList.add('ntp'); const f = host.firstChild;
    if (o.ink) { const a = noteTo(f, sp, ind, 'pencil', w, fh, 'pc'), b = noteTo(f, sp, ind, 'wash', w, fh, 'ws'); let n = 0; const go = () => { if (++n === 2) setTimeout(() => { host.classList.add('ink'); }, 260); }; a.addEventListener('load', go); b.addEventListener('load', go); } else noteTo(f, sp, ind, style, w, fh);
  }
  let fn3 = false; const fnInk = new Set();
  function fnFish(sp, d) {
    const ind = d && d.best ? d.best : defInd(sp), el = $('#dfish'); if (!el) return; if (window.Scene3D && Scene3D.viewerClose) Scene3D.viewerClose(); el.innerHTML = ''; el.style.height = ''; el.className = 'cfish'; delete el.dataset.v3; const hn = document.querySelector('.vhint'); if (hn) hn.remove(); const bt = $('#fn3b'); if (bt) bt.textContent = fn3 ? '看手繪' : '拿起來轉著看';
    if (!fn3) { const nw = d && Date.now() - d.first < 86400e3 && !fnInk.has(sp.id) && !RM(); fnInk.add(sp.id); return plate(el, sp, ind, d ? 'wash' : 'pencil', d ? Note.notes(sp) : [], { ink: nw }); }
    const fw = Math.min(360, window.innerWidth - 60), fh = Math.round(fw * .64); el.classList.add('pop'); el.appendChild(fishCanvas(sp, ind, fw, fh));
    if (G3() && Scene3D.viewer) { const hint = document.createElement('p'); hint.className = 'mute xs center vhint'; hint.textContent = '拖曳轉動・兩指縮放・點兩下回到原本角度'; el.parentNode.insertBefore(hint, el.nextSibling); setTimeout(() => { if (!el.isConnected || !fn3 || el.dataset.v3) return; el.dataset.v3 = '1'; if (!Scene3D.viewer(el, sp, ind, fw, fh)) { delete el.dataset.v3; hint.remove(); } }, 60); }
  }
  function heroPick() {
    const R = SPECIES.filter(sp => inDex(sp) && sp.grp !== 'junk' && (dexReg === 'all' || (dexReg === 'w') === !!sp.world)); let b = null; for (const sp of R) { const d = S.dex[sp.id]; if (d && (!b || d.first > b.d.first)) b = { sp, d }; } if (b) return b;
    const inf = clInfo(); for (const sp of R) { if (sp.rar > 1 || sp.prot || sp.grp !== 'fish') continue; const x = clFind(sp, inf)[0]; if (x && !x.lk && x.q && x.t && (!b || x.v > b.x.v)) b = { sp, x }; } return b;
  }
  function heroHtml() { const b = heroPick(); viewDex.hero = b; if (!b) return ''; const { sp, d, x } = b; return `<button class="fn-hero${d ? '' : ' fn-new'}" data-act="${d ? 'dexd:' : 'hint:'}${sp.id}"><span class="fn-cap">${d ? '最近畫上去的' : '現在就釣得到'}</span><span class="fn-pl"></span><span class="fn-hn">${d ? `<b>${esc(sp.zh)}</b><i class="sci">${esc(sp.sci)}</i>` : `<b>這條還沒上色</b><i class="fn-h2">${esc(x.s.name)}・看線索</i>`}</span></button>`; }
  function heroPaint() { const b = viewDex.hero, h = document.querySelector('.fn-pl'); if (!b || !h) return; const { sp, d, x } = b; plate(h, sp, d && d.best || defInd(sp), d ? 'wash' : 'pencil', d ? Note.notes(sp) : [['back', `大約 ${sp.com} 公分`], ['mouth', '愛吃' + ([...sp.bait].map(q => GEARMAP[q] ? GEARMAP[q].name : '').filter(Boolean)[0] || '小蝦')], ['tail', clTod(sp)]], { w: h.clientWidth }); }
