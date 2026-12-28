import pandas as pd,json
N='/tmp/claude-0/-home-user/712fe558-4730-557c-9448-b32d5268028c/scratchpad/net/'
m=pd.read_pickle(N+'m.pkl').drop_duplicates('sci').set_index('sci'); S=json.load(open('/tmp/qa/dump.json'))['sp']
hand={l.split('|')[0] for l in open('/tmp/note/data/hand.txt')}
def g(v):
    try: return None if pd.isna(v) else int(float(v))
    except Exception: return None
def rg(a,b): 
    a,b=g(a),g(b); b=a if b is None or b<(a or 0) else b
    return (a,b)
out=[]; 
for s in S:
    if s['grp']!='fish' or s['id'] in hand or s['sci'] not in m.index: continue
    r=m.loc[s['sci']]; d,sr,a,ar=rg(r.d0,r.d1),rg(r.r0,r.r1),rg(r.a0,r.a1),rg(r.b0,r.b1); p=[]
    if d[0] and 4<=d[0]<=20 and d[1]-d[0]<=3: p.append('D'+(f'{d[0]}' if d[0]==d[1] else f'{d[0]}-{d[1]}'))
    elif sr[0] and not d[0] and 6<=sr[0]<=80 and sr[1]-sr[0]<=8: p.append('R'+(f'{sr[0]}' if sr[0]==sr[1] else f'{sr[0]}-{sr[1]}'))
    if a[0] and (d[0] or 0)>=4 and a[0]==a[1] and (a[0]<=3 or a[0]==7 and s['tpl']=='rabbit') and ar[0] and ar[1]-ar[0]<=5: p.append(f'A{a[0]}.'+(f'{ar[0]}' if ar[0]==ar[1] else f'{ar[0]}-{ar[1]}'))
    if r.Scutes=='along lateral line': p.append('L')
    if r.Scutes=='along belly': p.append('B')
    if str(r.BarbelsNo) in('2','4','8'): p.append('H'+str(int(r.BarbelsNo)//2))
    if str(r.Keels) in('1','2','3') and s['tpl'] in('tuna','tunabig','mackerel','sailfish','marlin','swordfish','wahoo'): p.append('K')
    f=rg(r.f0,r.f1)
    if f[0] and f[0]>=4: p.append(f'F{f[0]}'+(f'-{f[1]}' if f[1]>f[0] else ''))
    if p: out.append(s['id']+' '+' '.join(p))
open('/tmp/note/data/auto.txt','w').write('\n'.join(out)); print(len(out),sum(map(len,out)),out[:8])
