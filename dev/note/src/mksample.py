import os,shutil,re
O='/tmp/note/out'; R='/home/user/taiwan-fishing/'
shutil.rmtree(O,ignore_errors=True); os.makedirs(O+'/seed'); shutil.copytree(R+'img',O+'/img'); shutil.copytree(R+'snd',O+'/snd')
for d,_,fs in os.walk(O):
    for f in fs:
        if f.endswith('.txt') and 'OFL' not in f: os.remove(os.path.join(d,f))
for m in ('mid','late','empty'): shutil.copy(f'/tmp/note/sample/{m}.json',O+f'/seed/{m}.json')
h=open(R+'index.html').read()
def rep(a,b):
    global h
    assert h.count(a)==1,(h.count(a),a); h=h.replace(a,b)
rep("const KEY = 'twfish_v1', DB = 'twfish'","const KEY = 'twfish_v1', DB = 'twfish_note_' + (window.name || 'new')")
h=h.replace("'twfish_v1'","('twfish_note_' + (window.name || 'new'))")
for k in ('img','hs','sig'): rep("'twfish_"+k+"'","'twfish_n"+k+"'")
rep('localStorage.getItem("twfish_v1")','localStorage.getItem("twfish_note_"+(window.name||"new"))')
rep('if("serviceWorker" in navigator&&isSecureContext)','if(0)')
h=re.sub(r'<link rel="manifest"[^>]*>','',h)
rep('<div id="app"></div>','<style id="pre">body{opacity:0}</style><div id="app"></div>')
rep('<script>App.init();</script>',"""<script>App.init();</script><script>setTimeout(() => { let q = null; try { q = parent.__seed; } catch (e) { } const S = App._state(); if (q && q.text && !Object.keys(S.dex).length) Object.assign(S, JSON.parse(q.text)); if (!q || q.mode === 'new') { S.intro = 1; S.g.sync = 1; } let n = 0; const t = setInterval(() => { App._act('close'); if (++n === 1) App._go(q ? q.page : 'dex'); if (n > 4) { clearInterval(t); window.scrollTo(0, 0); document.getElementById('pre').remove(); } }, 200); }, 250);</script>""")
print({k:h.count(k) for k in ("'twfish_v1'",'"twfish_v1"','twfish_note_')})
open(O+'/game.html','w').write(h); shutil.copy('/tmp/note/sample/wrap.html',O+'/index.html')
print(sum(len(f) for _,_,f in os.walk(O)),sum(os.path.getsize(os.path.join(d,f)) for d,_,fs in os.walk(O) for f in fs)//1024,'KB')
