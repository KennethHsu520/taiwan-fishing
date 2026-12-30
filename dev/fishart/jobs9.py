import json
from PIL import Image
from jobs3 import HERE

M = {j['out']: j for j in json.loads((HERE / 'jobs6.json').read_text(encoding='utf-8'))}
T = ' Same bright colours as in the drawing, not darker. One single whole animal, museum specimen photography, macro sharpness, natural reflections, soft daylight, natural surface texture, isolated on a plain pure white background, no shadow, no text, no border. Keep exactly the same outline, pose, direction, size, position and number of legs and arms as the drawing.'
Q = dict(
    euprym=('base/euprym.webp', 'Turn this drawing into a real photograph of one Berry\'s bobtail squid (Euprymna berryi) seen from above. Head on the left with short arms pointing to the left, two very large round eyes on both sides of the head, short round sack-like body on the right with two rounded ear-like fins at the sides, translucent sandy brown skin covered with tiny dark brown pigment dots.'),
    hymeno=('base3/hymeno.webp', 'Turn this drawing into a real photograph of one harlequin shrimp (Hymenocera picta) seen from above. Two very large flat paddle-shaped claws in front on the left, two small leaf-shaped antennae, thin legs with purple bands, segmented tail with a tail fan on the right, cream white shell with large pink spots edged in purple.'),
    cypmon=('base/cypmon.webp', 'Turn this drawing into a real photograph of one money cowrie shell (Monetaria moneta) seen from above. Thick glossy porcelain-like shell with an uneven lumpy outline, pale yellow with three faint greyish bands across the back and a thin orange yellow ring around the top.'),
    grapsus=('base/grapsus.webp', 'Turn this drawing into a real photograph of one white-lined rock crab (Grapsus albolineatus) seen from above. Flat rounded greenish black shell with fine white cross lines, two small reddish claws, eight flat walking legs that all end in one sharp pointed tip, no paddle-shaped legs.'),
    calapp=('base/calapp.webp', 'Turn this drawing into a real photograph of one box crab, shame-faced crab (Calappa philargius) seen from the front and above. High smooth domed beige brown shell with wide wing-like rear corners, two broad flat crested claws with red spots folded tightly in front of the face, thin small pointed legs barely visible at the lower corners.'),
)

if __name__ == '__main__':
    Image.open(HERE / 'base3' / 'hymeno.png').convert('RGB').save(HERE / 'base3' / 'hymeno.webp', 'WEBP', quality=92, method=6)
    J = [{**M[i], 'in': b, 'prompt': q + T, 'out': f'{i}_{s}', 'seed': s} for i, (b, q) in Q.items() for s in (7, 11, 21, 33)]
    (HERE / 'jobs9.json').write_text(json.dumps(J, ensure_ascii=False, indent=0), encoding='utf-8')
    print(len(J), J[4])
