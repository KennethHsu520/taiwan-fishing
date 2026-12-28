import json,re,subprocess,os,sys
from collections import Counter
from fontTools.ttLib import TTFont
os.chdir(sys.argv[1]); d=json.load(open('/tmp/qa/dump.json'))
html=re.sub(r'base64,[A-Za-z0-9+/=]{200,}','',open('/home/user/taiwan-fishing/index.html',encoding='utf8').read())
nm=set(''.join(s['zh']+(s['local'] or '') for s in d['sp']))|set(''.join(s[1]+(s[2] or '') for s in d['spots']))|set(''.join(d['ck']))
a=html.index('  function viewDex()'); b=html.index('  let shopTab = ',a); nm|=set(html[a:b])
for f in ('data/hand.txt','data/mod.js','ui.js','box.js','build.py'): nm|=set(open('/tmp/note/'+f).read())
c=Counter(ch for ch in html if '\u4e00'<=ch<='\u9fff'); common={k for k,v in c.items() if v>=6}
extra=set(map(chr,range(32,127)))|set('，。、・：；！？「」（）～—…–×°％→｜『』〇零百')
want={x for x in nm|common|extra if x.isprintable()}
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
ft=TTFont('cy2.ttf'); gs=ft.getGlyphSet(); cm=ft.getBestCmap()
def comp(ch,l,r,wl=.5):
    pen=TTGlyphPen(gs)
    for c,x0,x1 in ((l,60,60+wl*900),(r,90+wl*900,960)):
        n=cm[ord(c)]; bp=BoundsPen(gs); gs[n].draw(bp); a,b,c2,d=bp.bounds; k=(x1-x0)/(c2-a); ky=min(1,760/(d-b)); gs[n].draw(TransformPen(pen,(k,0,0,ky,x0-a*k,400-(b+d)/2*ky)))
    n='x%04X'%ord(ch); g=pen.glyph(); ft['glyf'][n]=g; g.recalcBounds(ft['glyf']); ft['hmtx'][n]=(1024,g.xMin)
    if 'vmtx' in ft: ft['vmtx'][n]=(1024,0)
    for t in ft['cmap'].tables:
        if t.isUnicode(): t.cmap[ord(ch)]=n
comp('魣','魚','予'); comp('魞','魚','入'); comp('螉','虫','翁',.38); ft.save('cy3.ttf')
cy=set(map(chr,TTFont('cy3.ttf').getBestCmap())); src='wkl.ttf' if TTFont('wkl.ttf',lazy=True) else 'wk.ttf'; wk=set(map(chr,TTFont(src).getBestCmap()))
A=(want&cy)-{'〇'}; B=(want-A)&wk; print(len(want),len(A),len(B),'缺',''.join(sorted(x for x in want-A-B if '\u4e00'<=x<='\u9fff')))
open('A.txt','w').write(''.join(sorted(A))); open('B.txt','w').write(''.join(sorted(B)))
for f,t,o in [('cy3.ttf','A.txt','hand.woff2'),(src,'B.txt','handb.woff2')]: subprocess.run(['pyftsubset',f,'--text-file='+t,'--output-file='+o,'--flavor=woff2','--layout-features=kern,palt','--no-hinting','--desubroutinize'],check=True)
