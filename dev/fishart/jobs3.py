import json
from pathlib import Path
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
SHARK = 'matte sandpaper-like shark skin'
SLIME = 'smooth scaleless skin'
BOX = 'hard bony carapace with a faint pattern of hexagonal plates'
S = dict(
    lewini=('scalloped hammerhead shark (Sphyrna lewini)', 'Wide flat hammer-shaped head with a scalloped front edge and an eye at the end, five gill slits, grey back and white belly', SHARK),
    ghammer=('great hammerhead shark (Sphyrna mokarran)', 'Very wide flat hammer-shaped head with a straight front edge and an eye at the end, very tall sickle-shaped dorsal fin, five gill slits, grey back and white belly', SHARK),
    bonneth=('bonnethead shark (Sphyrna tiburo)', 'Flat rounded shovel-shaped head with an eye at the edge, five gill slits, grey back with small dark spots, white belly', SHARK),
    pelagic=('pelagic thresher shark (Alopias pelagicus)', 'Upper tail lobe as long as the whole body, small mouth, large round eye, deep blue back and white belly', SHARK),
    bigthre=('bigeye thresher shark (Alopias superciliosus)', 'Upper tail lobe as long as the whole body, enormous eye, deep groove above the eye, purplish brown back and pale belly', SHARK),
    sixgill=('bluntnose sixgill shark (Hexanchus griseus)', 'One single small dorsal fin far back near the tail, six long gill slits, bright green eye, blunt broad head, greyish brown body', SHARK),
    sevengl=('broadnose sevengill shark (Notorynchus cepedianus)', 'One single small dorsal fin far back near the tail, seven long gill slits, broad blunt head, grey body with small black spots', SHARK),
    frillsh=('frilled shark (Chlamydoselachus anguineus)', 'Long eel-shaped shark, six frilly reddish gill slits, mouth at the tip of the snout with needle-like teeth, one small dorsal fin far back, large anal fin, long tail fin, dark chocolate brown', SHARK),
    wobbeg=('Japanese wobbegong shark (Orectolobus japonicus)', 'Flattened carpet shark, broad flat head with branching skin fringes along the mouth, two dorsal fins far back, brown saddles and marbled camouflage pattern', SHARK),
    rhinobat=('brown guitarfish (Rhinobatos schlegelii)', 'Seen from above, wedge-shaped pointed disc that merges into a long thick tail with two small dorsal fins, translucent pointed snout, eyes and breathing holes on top, plain sandy brown', SHARK),
    bowmout=('bowmouth guitarfish, shark ray (Rhina ancylostoma)', 'Broad rounded head, humped back with ridges of large thorns, two tall sickle-shaped dorsal fins, broad triangular pectoral fins, crescent tail, blue grey with white spots', SHARK),
    goblins=('goblin shark (Mitsukurina owstoni)', 'Long flat blade-like snout, jaws pushed forward under the snout with needle-like teeth, tiny eye, flabby pink body, low rounded fins', 'soft pinkish thin skin'),
    zebrash=('zebra shark (Stegostoma tigrinum)', 'Tail as long as the body, ridges along the body, small barbels at the snout, sandy yellow with dark brown spots', SHARK),
    cookies=('cookiecutter shark (Isistius brasiliensis)', 'Small cigar-shaped shark, short blunt snout, large green eye, dark collar around the throat, two tiny dorsal fins far back, dark brown', SHARK),
    menemac=('moonfish (Mene maculata)', 'Extremely thin triangular disc-shaped body, almost straight back, sharp deeply curved belly edge, one long ribbon-like pelvic ray, blue back with rows of dark blue spots, bright silver sides', 'mirror-bright silver skin'),
    cubicus=('yellow boxfish (Ostracion cubicus)', 'Cube-shaped body, small protruding lips, small single dorsal fin far back, bright yellow with round black spots', BOX),
    meleagr=('whitespotted boxfish (Ostracion meleagris)', 'Box-shaped body, small protruding lips, small single dorsal fin far back, dark blue black with small white spots', BOX),
    immacul=('bluespotted boxfish (Ostracion immaculatus)', 'Box-shaped body, small protruding lips, small single dorsal fin far back, yellowish brown with faint bluish spots', BOX),
    cornuta=('longhorn cowfish (Lactoria cornuta)', 'Box-shaped body, two long horns in front of the eyes, two spines pointing backwards at the rear bottom, long tail fin, yellow olive with small blue spots', BOX),
    diaphal=('roundbelly cowfish (Lactoria diaphana)', 'Box-shaped body, two short horns in front of the eyes, one spine on the middle of the back, two short spines at the rear bottom, yellowish brown', BOX),
    tetgibb=('humpback turretfish (Tetrosomus gibbosus)', 'Pyramid-shaped box body with a high ridge and a strong spine on top, small spines along the bottom edge, pale sandy yellow with small bluish spots', BOX),
    kentroc=('basketfish boxfish (Kentrocapros aculeatus)', 'Box-shaped body with short spines along the ridges, brown body with dark spots, yellow fins', BOX),
    chitala=('clown knifefish (Chitala ornata)', 'Knife-shaped silver body, concave forehead and humped back, tiny feather-like dorsal fin, one very long ribbon-like anal fin joined with the tail, row of large black round spots ringed with white', 'very tiny silver scales'),
    bronzef=('bronze featherback (Notopterus notopterus)', 'Knife-shaped bronze silver body, tiny feather-like dorsal fin, one very long ribbon-like anal fin joined with the tail', 'very tiny silver scales'),
    flygurn=('oriental flying gurnard (Dactyloptena orientalis)', 'Blunt bony armoured head, one long free spine on the neck, enormous fan-like pectoral fin with blue spots, brown spotted back', 'rough scales'),
    snantai=('hillstream loach (Sinogastromyzon nantaiensis)', 'Seen from above, flattened body, broad fan-like pectoral and pelvic fins spread flat on both sides, small eyes on top, olive brown with dark blotches', 'smooth skin with tiny scales'),
    puliens=('hillstream loach (Sinogastromyzon puliensis)', 'Seen from above, flattened body, broad fan-like pectoral and pelvic fins spread flat on both sides, small eyes on top, brown with dense small dark spots', 'smooth skin with tiny scales'),
    molamol=('ocean sunfish (Mola mola)', 'Huge disc-shaped body, tall pointed dorsal fin and tall pointed anal fin at the rear, low rounded frill at the rear edge, tiny round mouth, silver grey', 'thick rough elephant-like grey skin'),
    lumpf=('lumpfish (Cyclopterus lumpus)', 'Stout ball-like body, rows of bony knobs along the sides, high ridge on the back, small eyes, round sucker under the belly, bluish green', 'thick scaleless skin with small bony knobs'),
    hoki=('blue grenadier, hoki (Macruronus novaezelandiae)', 'Long blade-like silver blue body tapering to a pointed tail, short tall first dorsal fin, long low second dorsal fin and anal fin that meet at the tail tip, large eye', 'thin bright silver skin'),
    kahawai=('kahawai, eastern Australian salmon (Arripis trutta)', 'Streamlined body, one long dorsal fin with a higher spiny front part, rows of dark spots on the blue green back, silver belly, yellow pectoral fin, forked tail', 'neat small silver scales'),
    tommyr=('Australian herring, tommy ruff (Arripis georgianus)', 'Streamlined body, one long dorsal fin with a higher spiny front part, rows of golden spots on the green back, silver belly, large eye, black tips on the forked tail', 'neat small silver scales'),
    wasalmo=('Western Australian salmon (Arripis truttaceus)', 'Streamlined body, one long dorsal fin with a higher spiny front part, rows of dark spots on the grey blue back, silver belly, yellow pectoral fin, forked tail', 'neat small silver scales'),
    inimicus=('devil stinger (Inimicus japonicus)', 'Ugly concave head with an upturned mouth and raised eyes, long separate ragged dorsal spines along the back, large fan-like pectoral fin with two free finger-like rays, mottled brown', 'warty scaleless skin with small skin flaps'),
    didacty=('bearded ghoul (Inimicus didactylus)', 'Ugly concave head with an upturned mouth and raised eyes, long separate ragged dorsal spines along the back, large orange pectoral fin with a black band and two free finger-like rays, mottled brown and yellow', 'warty scaleless skin with small skin flaps'),
    searave=('sea raven sculpin (Hemitripterus americanus)', 'Large bony head with fleshy tabs, wide mouth, ragged first dorsal fin with torn-looking separate spines, large fan-like pectoral fin, reddish brown mottled', 'rough prickly skin'),
    rhinop=('weedy scorpionfish (Rhinopias frondosa)', 'High compressed body, upturned snout, eyes set high, many branching skin tentacles on the head and body, tall separate dorsal spines, red with pale and dark blotches', 'smooth skin with branching skin flaps'),
    litulon=('yellow goosefish anglerfish (Lophius litulon)', 'Seen from above, huge flat round head, extremely wide mouth with rows of needle-like teeth, fringe of small skin flaps around the edge, thin fishing-rod spine, body tapering to a small tail, yellowish brown', 'smooth slimy scaleless skin'),
    setiger=('blackmouth goosefish anglerfish (Lophiomus setigerus)', 'Seen from above, huge flat round head, extremely wide mouth with rows of needle-like teeth, fringe of small skin flaps around the edge, thin fishing-rod spine, body tapering to a small tail, dark brown', 'smooth slimy scaleless skin'),
    monkf=('monkfish anglerfish (Lophius piscatorius)', 'Seen from above, huge flat round head, extremely wide mouth with rows of needle-like teeth, fringe of small skin flaps around the edge, thin fishing-rod spine, body tapering to a small tail, mottled olive brown', 'smooth slimy scaleless skin'),
    cynoglo=('red tonguesole (Cynoglossus joyneri)', 'Flat tongue-shaped flatfish seen from above, both tiny eyes close together near the front, small hooked mouth, one continuous low fin fringe around the body to the pointed end, three fine lateral lines, reddish brown', 'small neat scales'),
    puncti2=('speckled tonguesole (Cynoglossus puncticeps)', 'Flat tongue-shaped flatfish seen from above, both tiny eyes close together near the front, small hooked mouth, one continuous low fin fringe around the body to the pointed end, yellowish brown with irregular dark blotches', 'small neat scales'),
    pavonin=('peacock sole (Pardachirus pavoninus)', 'Oval flatfish seen from above, both small eyes close together near the front, low fin fringe around the body, small separate rounded tail fin, sandy brown with many pale rings outlined in dark brown', 'small neat scales'),
    orienta2=('oriental sole (Brachirus orientalis)', 'Oval flatfish seen from above, both small eyes close together near the front, low fin fringe joined with the tail, dark olive brown with small dark blotches', 'small neat scales'),
    sole2=('common sole, Dover sole (Solea solea)', 'Oval flatfish seen from above, both small eyes close together near the front, small curved mouth, low fin fringe around the body, small separate rounded tail fin, greyish brown with faint dark blotches', 'small neat scales'),
    samariu=('cockatoo righteye flounder (Samaris cristatus)', 'Oval flatfish seen from above, both small eyes close together near the front, a crest of long white thread-like rays above the head, low fin fringe around the body, small rounded tail fin, reddish brown with dark blotches', 'small neat scales'),
    aesopia=('unicorn sole (Aesopia cornuta)', 'Oval flatfish seen from above, one thick horn-like ray above the head, both small eyes close together near the front, low fin fringe joined with the tail, light brown with dark brown zebra bands, black tail with yellow spots', 'small neat scales'),
)
TXT = dict(
    javanicu=('giant moray eel (Gymnothorax javanicus)', 'Thick muscular snake-like body, open toothy mouth, brown body with rows of large dark leopard-like spots', 384),
    flavimr=('yellow-edged moray eel (Gymnothorax flavimarginatus)', 'Thick muscular snake-like body, open toothy mouth, yellowish body densely mottled with fine dark brown speckles, orange eye, bright yellow green edge on the fin near the tail', 384),
    echidna=('snowflake moray eel (Echidna nebulosa)', 'Snake-like body, white with two rows of large black branching snowflake-shaped blotches with yellow centres, white snout with yellow nostrils', 384),
    favagin=('honeycomb moray eel (Gymnothorax favagineus)', 'Thick muscular snake-like body, open toothy mouth, white body with densely packed large black blotches like a honeycomb', 384),
    sathete=('slender giant moray eel (Strophidon sathete)', 'Extremely long and slender snake-like body, small eye close to the snout, plain greyish brown fading to a pale belly', 320),
    rhinomu=('ribbon eel (Rhinomuraena quaesita)', 'Very slender ribbon-like eel, electric blue body, bright yellow dorsal fin along the whole back, yellow jaws, leaf-like flared nostrils', 320),
    scutica=('tiger moray eel (Scuticaria tigrina)', 'Slender cylindrical snake-like body, smooth back, yellowish tan with round dark brown spots of different sizes', 320),
    enchely=('viper moray eel (Enchelynassa canina)', 'Thick muscular snake-like body, plain dark brown, strongly curved jaws with many long fang-like teeth visible', 384),
    antenna=('spotfin lionfish (Pterois antennata)', 'Long feathery separate dorsal spines, long free white pectoral rays with dark round spots on the webbing near the base, long banded tentacles above the eyes, reddish body with dark red bars', 768),
    radiata=('clearfin lionfish (Pterois radiata)', 'Long feathery separate dorsal spines, long free white pectoral rays, dark reddish brown body with a few broad dark bars separated by thin white lines, two horizontal white lines on the tail base', 768),
    dzebra=('zebra turkeyfish dwarf lionfish (Dendrochirus zebra)', 'Broad rounded fan-like pectoral fins with dark concentric bands, feathery separate dorsal spines, reddish brown and white bars', 768),
    luluna=('luna lionfish (Pterois lunulata)', 'Long feathery separate dorsal spines, large feather-like pectoral fins, many thin reddish brown bars on a pale body, clear plain tail fin', 768),
    russli=('plaintail lionfish (Pterois russelii)', 'Long feathery separate dorsal spines, large feather-like pectoral fins, reddish brown bars on a pale body, clear plain tail fin', 768),
)

MOR = 'thick leathery scaleless skin'
EEL = 'moray eel with a smooth snake-like body, the head merges straight into the bare smooth body, one small round black gill hole behind the head, one low dorsal fin runs from behind the head to the pointed tail'
S4 = dict(
    ghammer=S['ghammer'], bonneth=S['bonneth'],
    litulon=('goosefish anglerfish (Lophius litulon)', S['litulon'][1].replace('yellowish brown', 'sandy brown and greyish brown camouflage colour like the sea floor'), S['litulon'][2]),
    monkf=('monkfish anglerfish (Lophius piscatorius)', S['monkf'][1].replace('mottled olive brown', 'mottled dark brown and greyish brown camouflage colour like the sea floor'), S['monkf'][2]),
    cynoglo=('tonguesole (Cynoglossus joyneri)', S['cynoglo'][1].replace('reddish brown', 'light pinkish brown'), S['cynoglo'][2]),
    undulat=('undulated moray eel (Gymnothorax undulatus)', EEL + ', yellow green head, dark brown body with a net of pale wavy lines', MOR),
    javanicu=('giant moray eel (Gymnothorax javanicus)', EEL + ', brown body with large dark leopard-like spots', MOR),
    flavimr=('yellow-edged moray eel (Gymnothorax flavimarginatus)', EEL + ', yellowish body densely mottled with fine dark brown speckles, orange eye, yellow green edge on the fin', MOR),
    echidna=('snowflake moray eel (Echidna nebulosa)', EEL + ', white body with two rows of black branching snowflake-shaped blotches with yellow centres, white snout with yellow nostrils', MOR),
    favagin=('honeycomb moray eel (Gymnothorax favagineus)', EEL + ', white body with densely packed large black blotches like a honeycomb', MOR),
    enchely=('viper moray eel (Enchelynassa canina)', EEL + ', plain dark brown body, strongly curved jaws with many long fang-like teeth', MOR),
    sathete=('slender giant moray eel (Strophidon sathete)', EEL + ', extremely long and slender, plain greyish brown fading to a pale belly', MOR),
    scutica=('tiger moray eel (Scuticaria tigrina)', 'moray eel with a smooth slender cylindrical snake-like body, the head merges straight into the bare smooth body, one small round black gill hole behind the head, yellowish tan with round dark brown spots of different sizes', MOR),
    rhinomu=('ribbon eel (Rhinomuraena quaesita)', 'very slender ribbon-like moray eel, the head merges straight into the bare smooth body, electric blue body, bright yellow dorsal fin from the head to the pointed tail, yellow jaws, leaf-like flared yellow nostrils', MOR),
)


def turn(i, name, an, skin, seeds):
    im = Image.open(HERE / 'base3' / f'{i}.png').convert('RGB')
    im.filter(ImageFilter.GaussianBlur(1.6)).save(HERE / 'base3' / f'{i}.webp', quality=88)
    top = 'seen from above' in an.lower()
    fin = '' if skin == MOR else ', natural fins with fine detail'
    q = f"Turn this drawing into a real photograph of one {name}. {an[:1].upper() + an[1:]}. Exact {'top view, seen straight from above,' if top else 'side view'} of the whole animal, head on the left, museum specimen photography, macro sharpness, real wet skin, natural reflections, soft daylight, {skin}, lifelike glossy eye with natural size{fin}, isolated on a plain pure white background, no shadow, no text, no border. Keep exactly the same outline, direction, size, position and colour pattern as the drawing, let the markings blend softly into the skin."
    return [{'out': f'{i}_{s}', 'in': f'base3/{i}.webp', 'prompt': q, 'w': im.width, 'h': im.height, 'seed': s} for s in seeds]


if __name__ == '__main__':
    J = []
    for i, v in S.items():
        J += turn(i, *v, (7, 11))
    for i, (name, an, h) in TXT.items():
        q = f'Studio photo of one {name}. {an}. Full body side profile, head pointing to the left, tail to the right, exact lateral view, natural history museum photograph, sharp detailed skin texture, soft even light, isolated on a plain pure white background.'
        J += [{'out': f'{i}_{s}', 'prompt': q, 'w': 1024 if h > 600 else 1280, 'h': h, 'seed': s} for s in (7, 11, 23)]
    J4 = []
    for i, v in S4.items():
        J4 += turn(i, *v, (31, 32, 33, 34) if i in ('ghammer', 'bonneth') else (31, 32, 33))
    for n, j in ((3, J), (4, J4)):
        (HERE / f'jobs{n}.json').write_text(json.dumps(j, ensure_ascii=False, indent=0), encoding='utf-8')
        print(n, len(j))
