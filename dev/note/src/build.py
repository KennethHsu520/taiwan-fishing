import subprocess,re,sys
R='/home/user/taiwan-fishing/'
h=subprocess.run(['git','-C',R,'show','origin/main:index.html'],capture_output=True,check=True).stdout.decode()
def rep(a,b,n=1):
    global h
    c=h.count(a); assert c==n,(c,a[:90]); h=h.replace(a,b)
D='/tmp/note/'
note=open(D+'note_art.js').read(); mod=open(D+'data/mod.js').read().replace('@HAND@',open(D+'data/hand.txt').read().strip()).replace('@AUTO@',open(D+'data/auto.txt').read().strip())
i=note.index('  return { pencil, wash'); note=note[:i]+mod+"  const api = { pencil, wash, rub, tiles, rnd, brush, seal, washi, cnN, cnD, HF, INK, RED, notes, marks, font, cut: null, paint, _run: run };\n  return api;\n};\nconst Note = noteMk();\n"
note=note.replace("if (ind && ind.cut && typeof cutFish === 'function') cutFish(c, ind.cut);","if (ind && ind.cut && api.cut) api.cut(c, ind.cut);")
assert 'api.cut(' in note
rep('  return { draw, T, weightCoef, fitW, kgP, SW: SPECIAL_W, pect, eyeCol };',open(D+'data/place.js').read()+'  return { draw, T, weightCoef, fitW, kgP, SW: SPECIAL_W, pect, eyeCol, place };')
i=h.index('\nconst Note = (() => {')+1; j=h.index('\nconst Engine = ',i)+1; h=h[:i]+note+h[j:]
F=re.findall(r'@font-face\{font-family:TWFHandB?;src:url\(img/note/handb?\.woff2\)[^}]*\}',h); assert len(F)==2,F
for f in F: rep(f,'')
rep("const tw = A.SPECIES.filter(s => A.inDex(s) && !s.world);","const tw = A.SPECIES.filter(s => A.inDex(s) && !s.world && s.grp !== 'junk');")
css=open(D+'css.css').read()
i=h.index('</style>',h.index('.blist.b2')); h=h[:i]+css+h[i:]
rep('  function gyotaku(f, date) {',open(D+'ui.js').read()+'  function gyotaku(f, date) {')
a=h.index('  function gyotaku(f, date) {'); b=h.index('  const SYN = 29.530588853;',a)
h=h[:a]+'''  function gyotaku(f) {
    const sp = SPMAP[f.sid], W = 360, H = 480, dpr = Math.min(2, window.devicePixelRatio || 1), c = document.createElement('canvas'); c.width = W * dpr; c.height = H * dpr; c.style.width = W + 'px'; c.style.height = H + 'px'; c.className = 'taku';
    const x = c.getContext('2d'); Note.washi(x, c.width, c.height, { k: dpr, seed: (f.seed || 3) % 97 }); const fc = document.createElement('canvas'), k = Math.max(.7, Math.min(1, .62 + Math.log10(Math.max(8, f.L)) * .2)), fw = 430 * k; fc.width = Math.round(fw * dpr); fc.height = Math.round(fw * .56 * dpr); Note.rub(fc, sp, rubInd(f), {});
    x.save(); x.scale(dpr, dpr); x.globalCompositeOperation = 'multiply'; x.save(); x.translate(142, H / 2 + 4); x.rotate(Math.PI / 2); x.drawImage(fc, -fw / 2, -fw * .28, fw, fw * .56); x.restore(); x.globalCompositeOperation = 'source-over';
    const n = [...sp.zh].length, fs = n > 8 ? 23 : n > 6 ? 27 : 32; Note.brush(x, sp.zh, W - 36, 30, fs, fs * .055); Note.brush(x, Note.cnD(f.L.toFixed(1)) + '公分', W - 72, 34, 18, .7); const s = spotNm(f.spot).slice(0, 11); if (s) Note.brush(x, s, W - 98, 34, 16, .5); Note.brush(x, ntDay(f.t || Date.now()), W - 121, 34, 15, .5);
    Note.seal(x, W - 57, H - 70, 42, '釣', { seed: 3, rot: -.03, dpr }); if (f.star) Note.seal(x, W - 100, H - 63, 34, '藏', { seed: 9, line: 1, rot: .04, dpr }); x.restore(); return c;
  }
'''+h[b:]
rep("const c = gyotaku(f); let el = c; try { const img = new Image(); img.src = c.toDataURL('image/png'); img.className = 'taku'; img.width = 360; img.alt = '魚拓'; el = img; } catch (e) { } $('#taku').appendChild(el); }",
"const hs = $('#taku'); hs.style.minHeight = '300px'; Note.font().then(() => { if (!hs.isConnected || hs.firstChild) return; const c = gyotaku(f); let el = c; try { const img = new Image(); img.src = c.toDataURL('image/png'); img.className = 'taku'; img.width = 360; img.alt = '魚拓'; el = img; } catch (e) { } hs.style.minHeight = ''; hs.appendChild(el); }); }")
rep('''<span class="nm${has ? '' : ' unk'}">${has ? esc(sp.zh) : typeof at === 'string' && at ? esc(at) : '未發現'}</span><span class="rar''','''<span class="nm${has ? '' : ' unk'}">${has ? esc(sp.zh) : typeof at === 'string' && at ? esc(at) : `約 ${sp.com} 公分`}</span>${dd && sp.grp !== 'junk' ? `<span class="fn-s">${dd.maxL.toFixed(1)} 公分・${ntDate(dd.first)}</span>` : ''}<span class="rar''')
rep('''data-act="${has ? 'dexd:' + sp.id : 'hint:' + sp.id}" data-sp="${sp.id}" data-got="${dd ? 1 : 0}" data-q''','''data-act="${has ? 'dexd:' + sp.id : 'hint:' + sp.id}" data-sp="${sp.id}" data-nt="${dd ? 'wash' : 'pencil'}" data-got="${dd ? 1 : 0}" data-q''')
rep('''<div class="grid g3 dgrid">${a.map(sp => cellH(sp, at && at.get(sp.id))).join('')}${'<i class="cell fill" aria-hidden="true"></i>'.repeat((3 - a.length % 3) % 3)}</div>''','''<div class="grid dgrid">${a.map(sp => cellH(sp, at && at.get(sp.id))).join('')}</div>''')
rep('.slice(0, 9); return a.length ? `<section class="dsec" id="dx-${k}">','.slice(0, 6); return a.length ? `<section class="dsec" id="dx-${k}">')
rep('grid(op ? a : a.slice(0, 9), at)','grid(op ? a : a.slice(0, 6), at)')
rep("g.querySelectorAll('.fill').forEach(x => x.remove()); for (let i = 0; i < (3 - n % 3) % 3; i++) { const x = document.createElement('i'); x.className = 'cell fill'; x.setAttribute('aria-hidden', 'true'); g.appendChild(x); } ","")
rep("function applyDexQ() { const q = dexQ.trim().toLowerCase();","function applyDexQ() { const q = dexQ.trim().toLowerCase(), hr = document.querySelector('.fn-hero'); if (hr) hr.classList.toggle('hide', !!q);")
a=h.index("    const RS = SPECIES.filter(inReg);\n"); b=h.index('''      <div class="dsearch"><input class="search" type="search" id="dq"''',a)
h=h[:a]+'''    const RS = SPECIES.filter(sp => inReg(sp) && sp.grp !== 'junk'), RJ = dexReg === 'w' ? [] : SPECIES.filter(sp => sp.grp === 'junk');
    const cnt = a => a.filter(sp => S.dex[sp.id]).length, got = cnt(RS); viewDex.rc = rc;
    const fr = RS.filter(isFreshSp), se = RS.filter(sp => !isFreshSp(sp)), bw = RS.length ? got / RS.length * 300 : 0, bx = got ? Math.max(5, bw) : 0;
    return header('圖鑑') + `<main class="fn">
      <div class="fn-top"><div class="fn-no">${got.toLocaleString('zh-TW')}<span>／${RS.length.toLocaleString('zh-TW')} 種</span></div><div class="fn-bar" aria-hidden="true"><svg viewBox="0 0 300 16" preserveAspectRatio="none">${bx ? `<path d="M0 5.5Q${bx * .3} 3.6 ${bx * .6} 4.8T${bx} 4.4Q${bx + 2.4} 8 ${bx - .6} 12Q${bx * .7} 13.4 ${bx * .4} 12.2T0 12.8Z" fill="#4c7487" fill-opacity=".5"/><path d="M0 5.5Q${bx * .3} 3.6 ${bx * .6} 4.8T${bx} 4.4Q${bx + 2.4} 8 ${bx - .6} 12Q${bx * .7} 13.4 ${bx * .4} 12.2T0 12.8" fill="none" stroke="#3b6073" stroke-opacity=".5" stroke-width=".8" vector-effect="non-scaling-stroke"/>` : ''}<path d="M0 14.2Q90 13.2 170 14.4T300 13.8" fill="none" stroke="#5b5448" stroke-opacity=".65" stroke-width="1" vector-effect="non-scaling-stroke"/></svg></div><p class="fn-ln">海水 ${cnt(se)} / ${se.length}・淡水 ${cnt(fr)} / ${fr.length}${RJ.length ? `・拾獲物 ${cnt(RJ)} / ${RJ.length} 樣` : ''}</p>${dexSub()}</div>
      ${dexFilt === 'all' && !nF ? heroHtml() : ''}
'''+h[b:]
rep('''return header(sp.zh, 'go:dex') + `<main class="dexd">
      ${sp.local ? `<p class="mute small">${esc(sp.local)}</p>` : ''}<p class="sci">${esc(sp.sci)}</p>
      <div class="spec"><div id="dfish" class="cfish pop"></div>''','''return header(sp.zh, 'go:dex') + `<main class="dexd fn">
      <p class="fn-nm">${esc(sp.zh)}</p>${sp.grp === 'junk' ? '' : `<p class="sci">${esc(sp.sci)}</p>`}${sp.local ? `<p class="mute small">${esc(sp.local)}</p>` : ''}
      <div class="spec fn-spec"><div id="dfish" class="cfish"></div><div class="fn-un"><p>${d ? Note.notes(sp).length || sp.grp === 'junk' ? '' : '辨識特徵還在查，查到再補上。' : '還沒釣到，先打個草稿。'}</p><button class="sm" id="fn3b" data-act="fn3d">拿起來轉著看</button></div>''')
rep('''顯示全部 ${spots.length} 個釣點</button></div>` : dexAllSpots && spots.length > 6 ? `<div class="btns"><button class="btn ghost" data-act="dexall">收起來</button></div>` : ''}
''','''顯示全部 ${spots.length} 個釣點</button></div>` : dexAllSpots && spots.length > 6 ? `<div class="btns"><button class="btn ghost" data-act="dexall">收起來</button></div>` : ''}
      ${d && Note.notes(sp).length ? `<p class="mute xs">辨識特徵參考 ${sp.grp === 'fish' ? 'FishBase、臺灣魚類資料庫' : 'SeaLifeBase、海洋保育署'}</p>` : ''}
''')
a=h.index("      const sp = SPMAP[view.p.id]; const d = S.dex[sp.id]; const ind = d && d.best ? d.best : defInd(sp), fw = Math.min(360, window.innerWidth - 60)"); b=h.index("    if (view.s === 'dex') { const q = $('#dq');",a)
h=h[:a]+'''      const sp = SPMAP[view.p.id]; fnFish(sp, S.dex[sp.id]);
    }
'''+h[b:]
rep("    if (view.s === 'dex') { const q = $('#dq');","    if (view.s === 'dex') heroPaint();\n    if (view.s === 'box' && boxTab === 'box') boxPaint();\n    if (view.s === 'dex') { const q = $('#dq');")
rep("const w = $('#clsv'); if (w) w.appendChild(fishCanvas(sp, defInd(sp), Math.min(300, w.clientWidth || 300), 140, 'sil'));","const w = $('#clsv'); if (w) { w.classList.add('ntb'); noteTo(w, sp, defInd(sp), 'pencil', Math.min(300, w.clientWidth || 300), 150); }")
rep('''<li data-act="hintn:${sp.id}"><span class="bth" data-sp="${sp.id}" data-got="0"></span><div><b>約 ${sp.com} 公分</b>''','''<li data-act="hintn:${sp.id}"><span class="bth" data-sp="${sp.id}" data-got="0" data-nt="pencil"></span><div><b>約 ${sp.com} 公分</b>''')
rep("const host = el.classList.contains('cell') ? el.querySelector('.th') : el; if (!host || host.firstChild) return; thumbTo(","const host = el.classList.contains('cell') ? el.querySelector('.th') : el; if (!host || host.firstChild) return; if (el.dataset.nt) return void noteTo(host, sp, defInd(sp), el.dataset.nt, host.clientWidth || 160, host.clientHeight || 80); thumbTo(")
a=h.index("    const row = (f, i) => { const sp = SPMAP[f.sid], mk = mktTxt(f); return `<li data-fid="); b=h.index("  let shopTab = 'rod';",a)
h=h[:a]+open(D+'box.js').read()+h[b:]
rep("      case 'takuview':","      case 'fn3d': { fn3 = !fn3; const sp = SPMAP[view.p.id]; if (view.s === 'dexd' && sp) fnFish(sp, S.dex[sp.id]); break; }\n      case 'takuview':")
i=h.index('  const BSORT = {'); h=h[:i]+"  Note.cut = cutFish;\n"+h[i:]
out=sys.argv[1] if len(sys.argv)>1 else R+'index.html'
open(out,'w').write(h); print(len(h))
open('/tmp/note/t/index.html','w').write(h.replace("_state: () => S, _fresh","_plate: plate, _noteTo: noteTo, _gy: gyotaku, _state: () => S, _fresh",1))
