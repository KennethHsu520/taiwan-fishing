import json, base64, io, os, re, subprocess, sys
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(D, '..', '..'); X = os.path.join(R, '..', 'bake', 'out')
base = subprocess.run(['git', '-C', R, 'show', (sys.argv[1] if len(sys.argv) > 1 else 'origin/main') + ':index.html'], capture_output=True, check=True).stdout.decode('utf-8')
def sub(s, a, b):
    assert s.count(a) == 1, (a[:80], s.count(a)); return s.replace(a, b)
m = json.load(open(os.path.join(X, 'meta.json'))); 
for k in ('paper', 'pageL', 'pageR'): m[k]['p'] = [round(v, 2) for v in m[k]['p']]
t = Image.open(os.path.join(X, 'w_sun.png')).convert('RGB').resize((20, 40), Image.LANCZOS); b = io.BytesIO(); t.save(b, 'JPEG', quality=60); ph = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
js = open(os.path.join(D, 'desk.js'), encoding='utf-8').read().replace('__META__', json.dumps(m, separators=(',', ':'))).replace('__PH__', ph)
s = base
if 'const Note = (() => {' not in s: s = sub(s, '\nconst Engine = (() => {', '\n' + open(os.path.join(D, 'note_art.js'), encoding='utf-8').read().rstrip() + '\nconst Engine = (() => {')
s = sub(s, '\nconst App = (() => {', '\n' + js.rstrip() + '\nconst App = (() => {')
css = re.search(r'const css = `(.*?)`;', js, re.S).group(1).replace('${PH}', ph)
if 'font-family:TWFHand;' not in s: css = '@font-face{font-family:TWFHand;src:url(img/note/hand.woff2) format("woff2");font-display:swap}@font-face{font-family:TWFHandB;src:url(img/note/handb.woff2) format("woff2");font-display:swap;size-adjust:82%}' + css
s = sub(s, '</style></head><body>', css + '</style></head><body>')
s = re.sub(r'  const css = `.*?`;\n', '', s, count=1, flags=re.S)
s = sub(s, "    if (view.s === 'home') h = viewHome();\n", "    if (view.s === 'home') h = viewHome();\n    else if (view.s === 'desk') h = Desk.view();\n")
s = sub(s, "app.innerHTML = h + (view.s === 'fish' || ", "app.innerHTML = h + (view.s === 'fish' || view.s === 'desk' || ")
s = sub(s, "    syncTheme();\n    try { AqUI.after(view);", "    syncTheme();\n    try { Desk.after(view, deskA()); } catch (e) { try { console.error(e); } catch (e2) { } }\n    try { AqUI.after(view);")
s = sub(s, "  function after() {\n    syncTheme();", "  const deskA = () => ({ S, SPMAP, SPOTMAP, SPECIES, inDex, go });\n  function after() {\n    syncTheme();")
s = sub(s, "      case 'go': go(a, {}, isBack(el)); break;\n", "      case 'go': go(a, {}, isBack(el)); break;\n      case 'desk': Desk.act(a, deskA()); break;\n")
s = sub(s, "const tabOf = v => ['home', ", "const tabOf = v => ['home', 'desk', ")
s = sub(s, "      ${readyList()}\n", "      ${readyList()}\n      ${Desk.card()}\n")
open(os.path.join(R, 'index.html'), 'w', encoding='utf-8', newline='').write(s); print(len(base), len(s), len(js))
