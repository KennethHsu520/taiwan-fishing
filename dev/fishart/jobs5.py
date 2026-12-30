import json
from jobs3 import HERE, S, SHARK, turn

SP = {s['id']: s for s in json.loads((HERE / 'sp.json').read_text(encoding='utf-8'))}
CATS = 'smooth scaleless slimy skin'
RAY = 'smooth matte skin'
C6 = 'thin whisker-like barbels around the mouth, stiff spine at the front of the dorsal fin, small fleshy adipose fin, deeply forked tail'
N = dict(
    arius=('spotted sea catfish', C6 + ', grey back with faint dark blotches, silver white belly', CATS),
    netuma=('giant marine catfish', C6 + ', dark grey back, silver white belly', CATS),
    nellapl=('smooth-headed sea catfish', C6 + ', greyish brown back, pale belly', CATS),
    bluecata=('blue salmon catfish', C6 + ', blue grey back, pale belly', CATS),
    hardhd=('hardhead sea catfish', C6 + ', grey back, white belly', CATS),
    gafftop=('gafftopsail catfish', 'very long ribbon-like barbel at the mouth, tall dorsal fin with a very long trailing filament, long filament on the pectoral fin, forked tail, steel blue back, silver white belly', CATS),
    ictalur=('channel catfish', 'eight whisker-like barbels around the mouth, small adipose fin, rounded anal fin, deeply forked tail, olive grey with small scattered black spots, white belly', CATS),
    bluecat=('blue catfish', 'eight whisker-like barbels around the mouth, small adipose fin, long straight-edged anal fin, deeply forked tail, slate blue back, white belly', CATS),
    bullhead=('brown bullhead catfish', 'eight whisker-like barbels around the mouth, chubby body, adipose fin, square tail fin, mottled dark brown, yellowish belly', CATS),
    flatcat=('flathead catfish', 'very flat broad head, lower jaw longer than the upper jaw, whisker-like barbels, large adipose fin, square tail fin, mottled yellowish brown', CATS),
    quelen=('silver catfish, jundia', 'very long whisker-like barbel, very long low adipose fin, forked tail, mottled greyish brown', CATS),
    jauzung=('gilded catfish, jau', 'broad flat head, whisker-like barbels, adipose fin, massive body, olive yellow with many round black spots', CATS),
    jaujahu=('jau catfish', 'broad flat head, whisker-like barbels, adipose fin, massive body, dark olive with many round black spots', CATS),
    pangas=('iridescent shark catfish', 'two short thin barbels at the mouth, tiny adipose fin, long anal fin, small dorsal fin near the head, deeply forked tail, dark blue grey back, silver belly', CATS),
    mekong=('Mekong giant catfish', 'no barbels, very low-set small eye, massive heavy body, tiny adipose fin, deeply forked tail, plain grey back, pale belly', CATS),
    larnaud=('spot pangasius catfish', 'two short thin barbels at the mouth, one large black spot behind the gill cover, tiny adipose fin, long anal fin, forked tail, silver grey', CATS),
    silbut=('silver butter catfish', 'short thin barbels, very small dorsal fin near the head, very long low anal fin, forked tail, a dark spot behind the gill cover, silver body', CATS),
    brevian=('Taiwanese bagrid catfish', 'whisker-like barbels around the mouth, adipose fin, small stream catfish, mottled yellowish brown', CATS),
    adiposal=('long-fat-finned bagrid catfish', 'whisker-like barbels around the mouth, very long low adipose fin, slender small stream catfish, mottled brown', CATS),
    liobagr=('Formosan torrent catfish', 'long whisker-like barbels around the mouth, flat head, tiny eye, long low adipose fin, rounded tail fin, plain yellowish brown', CATS),
    wyckio=('Asian redtail catfish', 'extremely long whisker-like barbel, adipose fin, dark grey body, white belly, bright red forked tail', CATS),
    nemurus=('Asian bagrid river catfish', 'extremely long whisker-like barbel, long adipose fin, forked tail, greyish olive brown', CATS),
    squeake=('blackspotted squeaker catfish', 'deep body with a bony shield on the neck, strong tall dorsal spine, branched barbels, very large adipose fin, deeply forked tail, brownish with many small black spots', CATS),
    semutun=('semutundu bagrid catfish', 'extremely long whisker-like barbel, very long adipose fin, forked tail, dark grey back, whitish belly', CATS),
    bayad=('bayad bagrid catfish', 'extremely long whisker-like barbel, very long adipose fin, forked tail with long thread-like tips, dark grey back, silver belly', CATS),
    bubufis=('giraffe catfish', 'long pointed snout with short thick barbels, deep body, small eye, large long adipose fin, light brown with many dark spots', CATS),
    armado=('granulated thorny catfish', 'row of pale hooked bony thorns along the side, short barbels, strong dorsal spine, thick dark olive brown body', CATS),
    hetjapo=('Japanese horn shark', 'blunt pig-like head with a ridge above the eye, two tall dorsal fins each with a white spine at the front, large pectoral fin, brown with broad dark brown bands', SHARK),
    hetzebr=('zebra horn shark', 'blunt pig-like head with a ridge above the eye, two tall dorsal fins each with a white spine at the front, large pectoral fin, cream with many narrow dark brown zebra stripes', SHARK),
    plagiosum=('whitespotted bamboo shark', 'slender long body, two equal rounded dorsal fins far back, very long low tail, short nasal barbels, brown with dark bands and many small white spots', SHARK),
    chilopun=('brownbanded bamboo shark', 'slender long body, two equal rounded dorsal fins far back, very long low tail, short nasal barbels, light brown with faint broad brown bands', SHARK),
    nursesh=('tawny nurse shark', 'two pointed dorsal fins far back, long low tail fin without a lower lobe, short nasal barbels, small mouth and tiny eye, plain tawny brown', SHARK),
    nurseatl=('Atlantic nurse shark', 'two rounded dorsal fins far back, long low tail fin without a lower lobe, short nasal barbels, small mouth and tiny eye, plain yellowish brown', SHARK),
    catshar=('small-spotted catshark', 'slender body, two small dorsal fins far back, long low tail, oval cat-like eye, sandy brown with many small dark spots', SHARK),
    spurdog=('spiny dogfish', 'slender body, large oval green eye, two dorsal fins each with a sharp spine at the front, no anal fin, grey with a row of small white spots', SHARK),
    psleep=('Pacific sleeper shark', 'heavy cylindrical body, blunt round snout, tiny eye, two small low dorsal fins, no anal fin, broad tail, dark grey', SHARK),
    greenls=('Greenland shark', 'heavy cylindrical body, blunt round snout, tiny eye, two small low dorsal fins, no anal fin, broad tail, dark greyish brown', SHARK),
    raggie=('sand tiger shark', 'pointed snout, long protruding needle-like teeth, two equal-sized dorsal fins, stout body, light brown with scattered reddish brown spots', SHARK),
    rhincodon=('whale shark', 'broad flat head with a very wide mouth at the front, ridges along the back, checkerboard pattern of white spots and thin pale lines on dark blue grey, white belly, tall crescent tail', SHARK),
    aetobat=('spotted eagle ray', 'Seen from above, wide pointed wings, projecting duck-like snout, very long whip-like tail, dark blue black with many white spots', RAY),
    spoteag=('ocellated eagle ray', 'Seen from above, wide pointed wings, projecting duck-like snout, very long whip-like tail, dark blue black with many white spots', RAY),
    batraca=('bat eagle ray', 'Seen from above, wide pointed wings, projecting blunt rounded head, long whip-like tail, plain blackish brown', RAY),
    gymnura=('Japanese butterfly ray', 'Seen from above, extremely wide diamond-shaped disc, very short thin tail with dark bands, greyish brown with fine pale dots', RAY),
    motoro=('ocellate river stingray', 'Seen from above, round disc, thick tail, brown with orange eye-like spots ringed in black', RAY),
    blueray=('bluespotted ribbontail ray', 'Seen from above, oval disc, tail with two bright blue stripes, yellowish olive with bright blue spots', RAY),
    tangi=('Tang fanray', 'Seen from above, rounded heart-shaped disc, thick tail with two small dorsal fins and a tail fin, row of pale orange thorns along the middle, plain brown', RAY),
    torpfor=('Taiwanese torpedo electric ray', 'Seen from above, thick fleshy round disc with a flat front edge, tiny eyes, short thick tail with two small dorsal fins and a large tail fin, plain dark purplish brown', 'soft flabby smooth skin'),
    narke=('Japanese sleeper electric ray', 'Seen from above, thick fleshy round disc, tiny eyes, short thick tail with one small dorsal fin and a large tail fin, plain reddish brown', 'soft flabby smooth skin'),
)

if __name__ == '__main__':
    J = []
    for i, (n, an, skin) in N.items():
        J += turn(i, f"{n} ({SP[i]['sci']})", an, skin, (7, 11))
    J += turn('ghammer', 'scalloped hammerhead shark', S['ghammer'][1], SHARK, (7, 11, 31, 32))
    for i in ('chitala', 'bronzef', 'hoki', 'orienta2'):
        J += turn(i, *S[i], (41, 42, 43))
    M = {j['out']: j for j in json.loads((HERE / 'pq' / 'main.json').read_text(encoding='utf-8'))}
    tail = ' Exact ' + M['cyclost']['prompt'].split(' Exact ')[1]
    top = ' Exact ' + M['pelodis']['prompt'].split(' Exact ')[1]
    for i, src, q in (
        ('cyclost', 'base/cyclost.webp', 'Turn this drawing into a real photograph of the yellow colour phase of the goldsaddle goatfish (Parupeneus cyclostomus), two long chin barbels, two separate dorsal fins, forked tail. The whole body and all fins are plain golden yellow, with a slightly brighter yellow saddle on top of the tail base, a few faint bluish lines around the eye.' + tail),
        ('nigrica', 'base3/nigrica.webp', 'Turn this drawing into a real photograph of a whitecheek surgeonfish (Acanthurus nigricans). Oval compressed body, small mouth, blackish grey body, one small white elongated patch directly below the eye, a narrow yellow band along the base of the dorsal fin and of the anal fin that widens towards the tail, yellow spine at the tail base, whitish tail fin.' + tail),
        ('pelodis', 'base/pelodis.webp', 'Turn this drawing into a real photograph of one Chinese softshell turtle (Pelodiscus sinensis) seen from above. One single head with a thin tube-like snout stretched out to the left, round flat leathery olive shell without scutes, exactly four webbed feet, very short tail at the right.' + top)):
        J += [{**M[i], 'in': src, 'prompt': q, 'out': f'{i}_{s}', 'seed': s} for s in (7, 11, 23)]
    (HERE / 'jobs5.json').write_text(json.dumps(J, ensure_ascii=False, indent=0), encoding='utf-8')
    print(len(J), J[0]['prompt'])
