import json
from jobs3 import HERE, turn

SP = {s['id']: s for s in json.loads((HERE / 'sp.json').read_text(encoding='utf-8'))}
SK = 'smooth slimy scaleless eel skin'
RB = 'mirror-bright silver scaleless skin'
F = 'one single continuous low fin runs along the back, around the pointed tail and under the belly, small rounded pectoral fin, small eye'
AN = 'freshwater eel, long cylindrical snake-like body, blunt head with a slightly longer lower jaw, ' + F + ', '
CO = 'conger eel, long cylindrical snake-like body, blunt snout, large eye, ' + F.replace(', small eye', '') + ' with a thin black edge, '
PK = 'pike conger, long cylindrical snake-like body, long pointed snout with a large mouth full of sharp teeth reaching behind the eye, large eye, ' + F.replace(', small eye', '') + ' with a black edge, '
HT = 'very long flat ribbon-like body like a sword blade tapering to a thin thread-like tail, no tail fin, one very low transparent dorsal fin along the whole back, no belly fins, pointed head, projecting lower jaw, large fang-like teeth, big eye, '
N = dict(
    japonica=('Japanese eel', AN + 'dark greyish olive back, white belly', SK),
    eueel=('European eel', AN + 'dark olive brown back, yellowish belly', SK),
    nzlong=('New Zealand longfin eel', AN + 'plain blackish brown back, greyish belly', SK),
    marmorata=('giant mottled eel', AN + 'olive brown with a fine marbled pattern of dark brown mottling, pale belly', SK),
    aluzon=('Luzon mottled eel', AN + 'yellowish brown with a fine marbled pattern of dark brown mottling, pale belly', SK),
    bicolor=('Indian shortfin eel', AN + 'plain dark olive grey back, whitish belly', SK),
    abicol=('Indonesian shortfin eel', AN + 'plain dark olive brown back, yellowish white belly', SK),
    shortfe=('Australian shortfin eel', AN + 'plain olive green brown back, pale yellowish belly', SK),
    myriast=('whitespotted conger', CO + 'light brown with one row of small white dots along the side and another row above it, white belly', SK),
    econger=('European conger', CO + 'plain dark slate grey back, pale grey belly', SK),
    cinerco=('longfin African conger', CO + 'plain greyish brown, dark blotch on the pectoral fin', SK),
    lepturus2=('slender conger', CO + 'slender body with a very thin tail, plain light brown', SK),
    anagoar=('silvery conger', CO.replace('large eye', 'very large eye') + 'plain golden brown back, silvery white belly', SK),
    cinereus=('daggertooth pike conger', PK + 'silver grey back, white belly', SK),
    bagiomu=('common pike conger', PK + 'greyish olive silver back, white belly', SK),
    macrorh=('longbill snake eel', 'very slender snake-like body, long thin beak-like jaws with small sharp teeth, bare pointed tail tip without a fin, low dorsal and anal fin, small pectoral fin, plain light greyish brown back, silvery belly', SK),
    taenioi=('bearded worm goby', 'eel-shaped goby with a long body, short blunt head with an upturned mouth, tiny degenerate eye, short barbels under the chin, one continuous low dorsal fin and anal fin joined with the tail, plain dull reddish brown', SK),
    pinkling=('pink cusk-eel, pink ling', 'long eel-like body with a thick front, blunt head, two thin barbel-like fins under the chin, one continuous low fin around the pointed tail, pale pinkish body marbled with irregular reddish brown blotches', 'smooth skin with tiny scales'),
    ocpout=('ocean pout', 'long eel-like body with a thick front, blunt head with thick fleshy lips, large fan-like pectoral fin, one long low dorsal fin along the whole back, long low anal fin joined with the pointed tail, yellowish brown with darker brown mottling', 'thick slimy skin'),
    aba=('aba, African knifefish', 'long body, one long low wavy dorsal fin along the back, no anal fin, no belly fins, bare finger-like pointed tail tip without a fin, blunt head with a tiny eye, dark greyish brown back mottled with darker spots, pale belly', 'very tiny scales'),
    hairtail=('Pacific cutlassfish', HT + 'bright silver body with a steel blue sheen on the back', RB),
    lepturus=('largehead hairtail', HT + 'bright silver body with a steel blue sheen on the back', RB),
    savala=('Savalai hairtail', HT + 'bright silver white body', RB),
    benthod=('slender frostfish', HT.replace('no tail fin', 'with a tiny forked tail fin') + 'slim bright silver body', RB),
    tentori=('crested hairtail', HT.replace('pointed head', 'head with a convex rounded forehead') + 'slim silver grey body', RB),
)

if __name__ == '__main__':
    J = []
    for i, (n, an, skin) in N.items():
        J += turn(i, f"{n} ({SP[i]['sci']})", an, skin, (7, 11, 21))
    (HERE / 'jobs7.json').write_text(json.dumps(J, ensure_ascii=False, indent=0), encoding='utf-8')
    print(len(J), J[0])
