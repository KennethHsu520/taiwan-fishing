import json, re, sys, colorsys
from pathlib import Path
from anat import ANAT, GENUS, HOLD, HOLDT, LATE, OBJ, SCALE, SNAKE

HERE = Path(__file__).parent
FAM = dict(grouper='grouper', grouperbig='giant grouper', groupers='grouper', wrasse='wrasse', wrasseh='wrasse', shark='shark', goby='goby', bream='sea bream', snapper='snapper', snapperl='slender snapper', snapperd='deep-bodied snapper', jack='jack trevally', minnow='minnow', minnowl='slender minnow', flat='flatfish with both eyes on the upper side', sole='sole flatfish', perch='perch-like fish', perchbig='perch-like fish', perchd='deep-bodied perch-like fish', puffer='pufferfish with smooth scaleless skin', puffers='pufferfish', carpd='deep-bodied carp', carpl='slender carp', carp='carp', carpbig='large carp', croaker='croaker', croakerbig='large croaker', salmon='salmonid', salmonb='large salmon', trout='trout', taimen='taimen salmonid', butterfly='butterflyfish', bflyl='longnose butterflyfish', scorp='scorpionfish', stonefish='stonefish with warty skin', rockfish='rockfish', goat='goatfish with two chin barbels', damsel='damselfish', clown='anemonefish', ray='ray seen from above', shovel='shovelnose catfish', scad='scad', scadbig='large scad', trigger='triggerfish', surgeon='surgeonfish', surgeonu='unicornfish surgeonfish', herring='herring-like fish', herringd='deep-bodied herring-like fish', parrot='parrotfish with beak-like teeth', parroth='humphead parrotfish', eel='eel', moray='moray eel', conger='conger eel', drummer='sea chub', drummerl='sea chub', pompano='pompano', pompanol='pompano', mackerel='mackerel', wahoo='wahoo', tuna='tuna', tunabig='large tuna', bigeye='bigeye fish', bigeyeg='bigeye fish', cichlid='cichlid', tilapia='tilapia', bass='bass', mullet='mullet', sweetlips='sweetlips', threadb='threadfin bream', threadf='threadfin', threadfin='threadfin', sillago='sillago whiting', squirrel='squirrelfish', spiny='spiny lobster', emperor='emperor fish', emperorl='longface emperor fish', rabbit='rabbitfish', needle='needlefish with long beak', halfbeak='halfbeak with long lower jaw', silverside='silverside', barracudal='barracuda', barracuda='large barracuda', lizard='lizardfish', bagrid='bagrid catfish', cod='cod', loach='loach', grunt='grunt fish', angel='angelfish', catfishl='long catfish', catfish='catfish', catfishf='catfish', eelcat='eeltail catfish', seacat='sea catfish', pangas='shark catfish', snakehead='snakehead fish', amberjack='amberjack', octopus='octopus', boxfish='boxfish', flathead='flathead fish', flathal='flathead fish', marlin='marlin billfish', sailfish='sailfish', swordfish='swordfish', ribbon='ribbon-like fish', lion='lionfish', bat='batfish', fusilier='fusilier', gurnard='gurnard', stargazer='stargazer', prawn='shrimp', pike='pike', greenling='greenling', sunfish='freshwater sunfish', pony='ponyfish', filel='slender filefish', file='filefish', morwong='morwong', turban='turban snail shell', pacu='pacu', mojarra='mojarra', tarpon='tarpon', queenfish='queenfish', porcupine='porcupinefish with spines', tile='tilefish', tilel='slender tilefish', razor='razorfish', bannerfish='bannerfish', swimcrab='swimming crab seen from above', cuttle='cuttlefish', grayling='grayling', gar='gar', snook='snook', flyfish='flying fish', roundcrab='crab seen from above', rockcrab='crab seen from above', abalone='abalone shell seen from above', dory='john dory', gempyl='snake mackerel', gempyll='long snake mackerel', squid='squid', calamari='squid', urchinn='sea urchin', dolphin='dolphinfish', milk='milkfish-like fish', culter='culter carp', slipper='slipper lobster', slipper2='slipper lobster', limpet='limpet shell seen from above', frogfish='frogfish', wolffish='wolffish', zander='pikeperch', lingf='ling', pollock='pollock', elephant='elephantfish')
TRASH = {'slipper', 'bottle', 'can', 'net', 'lostlure', 'driftbottle', 'branch', 'bag'}
FLATV = {'ray', 'seaturtle', 'turtle', 'softshell'}


def cname(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    H, L, S = colorsys.rgb_to_hls(r, g, b)
    H *= 360
    if L > .93: return 'white'
    if L < .13: return 'black'
    if S < .12: return 'pale silver grey' if L > .75 else 'silver grey' if L > .55 else 'grey' if L > .35 else 'dark grey'
    tone = 'pale ' if L > .8 else 'light ' if L > .66 else 'dark ' if L < .3 else ''
    if S < .3 and 20 < H < 70: return tone + 'brownish grey'
    if S < .3 and H >= 170 and H < 260: return tone + 'bluish grey'
    for lim, n in ((14, 'red'), (24, 'reddish orange' if L > .45 else 'reddish brown'), (42, 'orange' if L > .5 and S > .6 else 'brown'), (64, 'yellow' if L > .5 and S > .4 else 'olive brown'), (80, 'olive yellow' if L > .5 else 'olive'), (165, 'green'), (195, 'teal'), (225, 'steel blue' if S < .5 else 'blue'), (255, 'blue'), (290, 'violet'), (335, 'pink' if L > .5 else 'purple'), (361, 'pinkish red' if L > .5 else 'red')):
        if H < lim: return tone + n
    return tone + 'red'


def nw(n):
    n = int(float(n))
    return {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten'}.get(n, 'many')


def pats(p):
    o = []
    for q in filter(None, (p or '').split(';')):
        op, _, a = q.partition(':')
        a = a.split(',')
        try:
            if op == 'vb': o.append(f'{nw(a[0])} {"faint " if float(a[2]) < .35 else ""}{cname(a[1])} vertical bar{"s" if float(a[0]) > 1 else ""}')
            elif op == 'hs': o.append(f'{nw(a[0])} {"faint " if float(a[2]) < .35 else ""}{cname(a[1])} horizontal stripe{"s" if float(a[0]) > 1 else ""}')
            elif op == 'hc': o.append(f'{nw(a[0])} {cname(a[1])} curved stripes')
            elif op in ('sp', 'dt'): o.append(f'{"scattered fine" if float((a + ["", ""])[2] or .006) < .012 else "soft round"} {cname(a[1])} spots')
            elif op == 'sr': o.append(f'rows of {cname(a[2])} spots')
            elif op == 'es': o.append(f'a {cname(a[3])} eyespot with pale ring')
            elif op == 'bl': o.append(f'a {cname(a[3])} blotch')
            elif op in ('mt', 'rt'): o.append(f'{cname(a[0])} {"mottling" if op == "mt" else "worm-like reticulated lines"}')
            elif op == 'ln': o.append(f'a {cname(a[0])} stripe along the side')
            elif op == 'dg': o.append(f'{nw(a[0])} {cname(a[1])} oblique bands')
            elif op == 'sd': o.append(f'{nw(a[0])} {cname(a[1])} saddles on the back')
            elif op == 'wl': o.append(f'thin wavy {cname(a[1])} lines on the back')
            elif op == 'tl': o.append(f'{cname(a[0])} tail fin')
            elif op == 'df': o.append(f'{cname(a[0])} dorsal fin')
            elif op == 'af': o.append(f'{cname(a[0])} anal fin')
            elif op == 'te': o.append(f'{cname(a[0])} edge on the tail fin')
            elif op == 'fe': o.append(f'{cname(a[0])} fin edges')
            elif op == 'eb': o.append(f'a {cname(a[0])} band through the eye')
            elif op == 'hl': o.append(f'thin {cname(a[0])} lines on the head')
            elif op == 'ir': o.append(f'{cname(a[0])} iris')
        except (IndexError, ValueError):
            pass
    return ', '.join(o)


COL = re.compile(r'colou?r|silver|brown|yellow|blue|green|red\b|reddish|black|white|whitish|grey|gray|orange|pink|purple|olive|golden|stripe|spots?\b|blotch|dusky|bars?\b|bands?\b|dark|pale', re.I)
BAD = re.compile(r'juvenile|young|alcohol|preserv|larva|gill rak|times in|in SL|genus|distinguish|differs|peritoneum|unlike|\bcongener|night|death|dead|breeding|nuptial|eggs', re.I)


def fbtext(t):
    if not isinstance(t, str):
        return ''
    t = re.sub(r'<[^>]+>', '. ', t)
    t = re.sub(r'\((?:Refs?\.?)[^)]*\)', '', t)
    t = re.sub(r'\s+', ' ', t)
    out, n = [], 0
    for s in re.split(r'(?<=[a-z)\]])[.;]\s+|\.\s+(?=[A-Z])', t):
        s = s.strip(' .;:')
        if len(s) < 12 or len(s) > 340 or not COL.search(s) or BAD.search(s):
            continue
        s = re.sub(r'^(Colou?r(ation)?( in life)?|Description|Diagnosis)\s*[:\-]\s*', '', s)
        if n + len(s) > 430:
            break
        out.append(s)
        n += len(s)
    return '; '.join(out)


STYLE = dict(
    p=('a real photograph of', 'museum specimen photography, macro sharpness, real wet skin, natural reflections, soft daylight'),
    a=('an extremely detailed scientific natural history painting of', 'masterful realistic watercolor and gouache, subtle iridescent highlights'))
NOFISH = {'spiny', 'prawn', 'swimcrab', 'roundcrab', 'rockcrab', 'octopus', 'squid', 'calamari', 'cuttle', 'turban', 'abalone', 'limpet', 'urchinn', 'slipper', 'slipper2'}


def build(style='a'):
    import pandas as pd
    S = json.loads((HERE / 'sp.json').read_text(encoding='utf-8'))
    N = json.loads((HERE / 'notes.json').read_text(encoding='utf-8'))
    pq = HERE / 'pq'
    sp, md = pd.read_parquet(pq / 'species.parquet'), pd.read_parquet(pq / 'morphdat.parquet')
    sp['sci'] = sp.Genus + ' ' + sp.Species
    code = dict(zip(sp.sci, sp.SpecCode))
    eng = {k: v for k, v in zip(sp.sci, sp.FBname) if isinstance(v, str)}
    add = {k: v for k, v in zip(md.Speccode, md.AddChars) if isinstance(v, str)}
    sl = pd.read_parquet(pq / 'slb_species.parquet')
    slb = {f'{g} {p}': v for g, p, v in zip(sl.Genus, sl.Species, sl.FBname) if isinstance(v, str)}
    M = {**json.loads((HERE / 'base' / 'meta_all.json').read_text(encoding='utf-8')), **json.loads((HERE / 'base' / 'meta.json').read_text(encoding='utf-8'))}
    J, head, tail = [], *STYLE[style]
    for s in S:
        if s['tpl'] in TRASH or s['id'] not in M:
            continue
        c = s['col']
        fam = FAM.get(s['tpl'], s['tpl'])
        name = eng.get(s['sci']) or slb.get(s['sci']) or fam
        col = fbtext(add.get(code.get(s['sci'])))
        own = f'{cname(c[0])} back, {cname(c[1])} sides, {cname(c[2])} belly, {cname(c[3])} fins' if s['sci'] in code else f'{cname(c[0])} and {cname(c[1])}'
        pt = pats(s['pat'])
        det = '，'.join(v for _, v in N.get(s['id'], []) if not re.search(r'硬棘.*[0-9]|軟條|[0-9]+ ?根|枚|還在查|鰓耙', v))
        det = '，'.join(v for v in re.split('[，、。]', det) if v and not re.search('沒有|無|不', v))
        t = s['tpl']
        if t in OBJ:
            q = f"Turn this drawing into {head} one {OBJ[t]}. It is {name if name != fam else s['sci']} ({s["sci"]}). Colour: {cname(c[0])} and {cname(c[1])}{', ' + pt if pt else ''}. {det + '。' if det else ''} One single whole animal, {tail}, natural surface texture, only this one object in the picture"
        else:
            an, skin, free = GENUS.get(s['sci'].split()[0]) or (*ANAT.get(t, ('', SCALE)), None)
            q = f"{'A real photograph of' if free else 'Turn this drawing into ' + head} {name} ({s['sci']}){'' if fam == name or s['sci'].split()[0] in GENUS else ', a kind of ' + fam}. {an[:1].upper() + an[1:] + '. ' if an else ''}Colour: {own}{', ' + pt if pt else ''}. {col + '. ' if col else ''}{det + '。' if det else ''}"
            q += f" Exact {'top' if t in FLATV or s['sci'].startswith('Rhinobatos') else 'side'} view of the whole animal{', head on the left, tail on the right' if free else ''}, {tail}, {skin}, {'lifelike eye' if t in SNAKE else 'translucent fins with fine rays, lifelike glossy eye with natural size, natural mouth and gill anatomy'}"
        q += ', isolated on a plain pure white background, no shadow, no text, no border.'
        if t not in OBJ and free:
            J.append(dict(out=s['id'], prompt=q, w=free[0], h=free[1], seed=7))
            continue
        q += f" Keep the same direction, size, position and colour pattern as the drawing, but correct the anatomy so it looks like the real species{'' if t in OBJ else ', and let the markings blend softly into the skin'}."
        J.append(dict(out=s['id'], **{'in': f"base/{s['id']}.webp"}, prompt=q, w=M[s['id']]['W'], h=M[s['id']]['H'], seed=7))
    return J


if __name__ == '__main__':
    J = build(sys.argv[1] if len(sys.argv) > 1 else 'a')
    (HERE / 'pq' / 'jobs.json').write_text(json.dumps(J, ensure_ascii=False, indent=0), encoding='utf-8')
    print(len(J), max(len(j['prompt']) for j in J))
    T = {s['id']: s for s in json.loads((HERE / 'sp.json').read_text(encoding='utf-8'))}
    R = [j for j in J if j['out'] not in HOLD and T[j['out']]['tpl'] not in HOLDT]
    R.sort(key=lambda j: (T[j['out']]['tpl'] in LATE, bool(T[j['out']]['world']), -float(T[j['out']]['com'] or 0)))
    (HERE / 'pq' / 'main.json').write_text(json.dumps(R, ensure_ascii=False, indent=0), encoding='utf-8')
    print('main', len(R))
