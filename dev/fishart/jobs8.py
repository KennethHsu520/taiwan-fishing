import json
from jobs3 import HERE, turn

SP = {s['id']: s for s in json.loads((HERE / 'sp.json').read_text(encoding='utf-8'))}
SK = 'Seen from above, diamond-shaped flat disc with a pointed snout, thick straight tail with a row of small thorns and two small dorsal fins near the tip, '
RY = 'Seen from above, diamond-shaped flat disc, long whip-like tail, '
W = 'smooth matte skin'
N = dict(
    kenojei=('ocellate spot skate', SK + 'plain brown with many small dark brown spots', W),
    thornb=('thornback ray, roker skate', SK + 'greyish brown with dark speckles and pale round blotches, scattered thorns on the back', 'rough matte skin'),
    bigskat=('big skate', SK + 'greyish brown with small pale spots and one large dark eye-like spot ringed with a pale halo on each wing', W),
    kuhlii=('Kuhls maskray, bluespotted stingray', RY + 'light brown with bright blue spots, a dark band across the eyes, tail with black and white rings near the end', W),
    leopray=('honeycomb whipray', RY + 'sandy yellow densely covered with small dark brown leopard-like spots, very long tail with dark and pale brown rings', W),
)

if __name__ == '__main__':
    J = []
    for i, (n, an, skin) in N.items():
        J += turn(i, f"{n} ({SP[i]['sci']})", an, skin, (7, 11, 21))
    (HERE / 'jobs8.json').write_text(json.dumps(J, ensure_ascii=False, indent=0), encoding='utf-8')
    print(len(J), J[0]['w'], J[0]['h'])
