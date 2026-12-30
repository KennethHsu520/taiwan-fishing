import json
from pathlib import Path
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
SC = 'fine small scales on matte camouflage skin'
F = dict(
    olivaceu=('olive flounder, Japanese halibut (Paralichthys olivaceus)', 'olive brown with dark and pale spots, big mouth with sharp teeth', SC),
    sflound=('southern flounder (Paralichthys lethostigma)', 'plain olive brown with soft dark blotches, big mouth with sharp teeth', SC),
    calhal=('California halibut (Paralichthys californicus)', 'brown with faint pale and dark mottling, big mouth with sharp teeth', SC),
    arsius=('largetooth flounder (Pseudorhombus arsius)', 'sandy brown with faint dark rings and two dark eyespots along the lateral line', SC),
    pentoph=('fivespot flounder (Pseudorhombus pentophthalmus)', 'pale sandy brown with five dark eyespots ringed with white dots', SC),
    cinnamo=('cinnamon flounder (Pseudorhombus cinnamoneus)', 'cinnamon brown with many faint small rings and one dark eyespot on the lateral line', SC),
    tephrin=('Chinese brill (Tephrinectes sinensis)', 'dark brown densely mottled with darker and paler blotches', SC),
    psettod=('Indian halibut (Psettodes erumei)', 'greyish brown with four broad dark cross bands, very large mouth with strong teeth, upper eye on the top edge of the head, dorsal fin beginning far behind the eyes', SC),
    turbot=('turbot (Scophthalmus maximus)', 'almost circular body, sandy brown with many small dark and pale speckles and scattered small bony knobs', 'scaleless rough skin with scattered small bony tubercles'),
    panther=('leopard flounder (Bothus pantherinus)', 'pale sandy colour covered with ring-shaped spots, two eyes set wide apart on the same side', SC),
    mancusb=('peacock flounder (Bothus mancus)', 'greyish olive covered with blue flower-shaped rings and small blue spots, two eyes set wide apart on the same side', SC),
    myriasb=('starry flounder of Taiwan (Bothus myriaster)', 'sandy brown with countless tiny bluish dots, two eyes set wide apart on the same side', SC),
    plaice=('European plaice (Pleuronectes platessa)', 'brown with bright orange red spots on the body and fins, small mouth', 'smooth skin with tiny scales'),
    kareius=('stone flounder (Kareius bicoloratus)', 'brown, scaleless, with three rows of rough bony plates along the back, the middle and the belly side, small mouth', 'smooth scaleless skin with rows of bony plates'),
    cornutu=('ridged-eye flounder (Pleuronichthys cornutus)', 'brown densely covered with small dark spots, strongly bulging eyes, tiny mouth', SC),
    makogar=('marbled sole (Pseudopleuronectes yokohamae)', 'brown with faint dark mottling, tiny mouth', SC),
    herzen=('yellow striped flounder (Pseudopleuronectes herzensteini)', 'greyish brown with faint dark mottling, tiny mouth', SC),
    matsuka=('barfin flounder (Verasper moseri)', 'dark brown body, pale fins with black bars, black bars on the tail fin', 'rough scales'),
    numagar=('starry flounder (Platichthys stellatus)', 'dark brown body with rough star-shaped bony scales, orange yellow fins with bold black bands, banded tail fin', 'rough star-shaped bony tubercles'),
    flounder=('European flounder (Platichthys flesus)', 'olive brown with faint orange spots, small mouth, nearly square tail fin', SC),
    kurogas=('cresthead flounder (Pseudopleuronectes schrenki)', 'dark olive brown with black mottling and thin black streaks on the fins, tiny mouth', SC),
    yelbell=('yellowbelly flounder (Rhombosolea leporina)', 'olive green brown with faint mottling, small mouth', SC),
    yfsole=('yellowfin sole (Limanda aspera)', 'olive brown mottled body with yellowish fins, tiny mouth', 'rough scales'),
    rocksol=('rock sole (Lepidopsetta bilineata)', 'brown and grey strongly mottled with a few small yellowish and reddish dots, small mouth, lateral line with a high arch', 'rough scales'),
    winflou=('winter flounder (Pseudopleuronectes americanus)', 'dark reddish brown with faint mottling, tiny mouth, thick body', SC),
    eudab=('common dab (Limanda limanda)', 'light sandy brown with small faint orange spots, small mouth, lateral line with a high arch', 'rough scales'),
    athal=('Atlantic halibut (Hippoglossus hippoglossus)', 'long diamond-shaped thick body, dark greenish grey brown with faint pale marbling, crescent-shaped tail fin', 'smooth skin with tiny scales'),
    pahal=('Pacific halibut (Hippoglossus stenolepis)', 'long diamond-shaped thick body, dark greyish green brown marbled with pale blotches, crescent-shaped tail fin', 'smooth skin with tiny scales'),
    arrowt=('arrowtooth flounder (Atheresthes stomias)', 'long slender body, plain greyish brown, very large mouth with arrow-shaped teeth, upper eye on the top edge of the head', 'large thin scales'))

G = dict(
    ranzani='Turn this drawing into a real photograph of one slender sunfish (Ranzania laevis). Oblong flattened body cut off straight at the back with a short soft rear fringe instead of a tail, tall narrow dorsal and anal fins at the very back, dark steel blue back, brilliant silver sides, narrow curved white stripes edged in black running from the head down to the belly, small dark dots, tiny funnel mouth, smooth skin with tiny hexagonal plates. One single lifelike glossy eye. Exact side view of the whole animal, head on the left,',
    lessoni='Turn this drawing into a real photograph of one bigfin reef squid (Sepioteuthis lessoniana) seen from above. Translucent pale cream body with fine reddish brown dots and short white bars, broad pale beige rippled fins running along both sides of the whole body, short arms and two longer tentacles on the left, two large greenish eyes, one on each side of the head. Both fins are complete, opaque and clearly visible with a darker edge. Exact view from above of the whole animal,')


def turn(i, name, an, skin, seeds):
    im = Image.open(HERE / 'base3' / f'{i}.png').convert('RGB')
    im.filter(ImageFilter.GaussianBlur(1.6)).save(HERE / 'base3' / f'{i}.webp', quality=88)
    q = f"Turn this drawing into a real photograph of one {name}, a flatfish. Very thin flat fish lying on its blind side, both eyes are on this same upper side of the head just as drawn, twisted mouth at the left end, one long continuous dorsal fin fringe above and one long anal fin fringe below. {an[:1].upper() + an[1:]}. Exact view of the eyed side of the whole animal, head on the left, museum specimen photography, macro sharpness, real wet skin, soft daylight, {skin}, two lifelike small glossy eyes with natural size, natural fins with fine detail, isolated on a plain pure white background, no shadow, no text, no border. Keep exactly the same outline, direction, size, position, exactly two eyes in the same places and the same colour pattern as the drawing, let the markings blend softly into the skin."
    return [{'out': f'{i}_{s}', 'in': f'base3/{i}.webp', 'prompt': q, 'w': im.width, 'h': im.height, 'seed': s} for s in seeds]


if __name__ == '__main__':
    J = []
    for i, v in F.items():
        J += turn(i, *v, (51, 52, 53))
    for i, q in G.items():
        im = Image.open(HERE / 'base3' / f'{i}.png').convert('RGB')
        im.filter(ImageFilter.GaussianBlur(1.6)).save(HERE / 'base3' / f'{i}.webp', quality=88)
        J += [{'out': f'{i}_{s}', 'in': f'base3/{i}.webp', 'prompt': q + ' museum specimen photography, macro sharpness, soft daylight, isolated on a plain pure white background, no shadow, no text, no border. Keep exactly the same outline, direction, size, position and colour pattern as the drawing, let the markings blend softly into the skin.', 'w': im.width, 'h': im.height, 'seed': s} for s in (51, 52, 53)]
    (HERE / 'jobs10.json').write_text(json.dumps(J, ensure_ascii=False, indent=0), encoding='utf-8')
    print(len(J))
