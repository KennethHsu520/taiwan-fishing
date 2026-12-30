import json, re
from jobs3 import HERE

SP = [s for s in json.loads((HERE / 'sp.json').read_text(encoding='utf-8')) if s['grp'] not in ('fish', 'junk')]
C = dict(
    hapaloch='yellowish beige skin, many small vivid electric blue rings and blue lines on the body and arms',
    odonto='vivid emerald green body, orange legs, blue and orange eyestalk area, white and brown leopard spots on the front shell, bright red and blue tail fan',
    congeo='glossy cream white shell with two broad bands of reddish brown blotches and a fine net of thin brown lines',
    contex='glossy cream white shell covered with a fine net of brown triangles and golden orange bands',
    turbco='rough greenish grey shell with long hollow spines, the opening closed by a round white stone-like lid',
    turbsa='rough greenish grey shell with long hollow spines, the opening closed by a round white stone-like lid',
    turbma='smooth bright green shell with white and brown patches along the whorls, the opening closed by a round smooth white stone-like lid',
    turbch='ribbed light brown shell with dark brown bars, golden orange inner opening closed by a round white stone-like lid',
    lunell='knobbly greyish brown shell, the opening closed by a round white stone-like lid',
    trochu='cone-shaped cream white shell with wavy slanted reddish purple stripes',
    charon='glossy cream shell with brown crescent-shaped markings like feathers, orange inner opening with brown and white teeth',
    lambis='glossy cream and brown mottled shell with curved finger-like spines, pinkish orange opening',
    babylo='smooth ivory white shell with rows of square orange brown spots',
    cyptig='very glossy white shell with many dark brown round spots',
    cypmon='very glossy plain pale yellow shell',
    nerita='dark grey ribbed shell with small white marks',
    haldiv='reddish brown shell with fine ridges and a row of small breathing holes',
    tridma='brilliant electric blue and turquoise wavy fleshy mantle with dark markings between pale wavy shell edges',
    tridgi='brownish green fleshy mantle with bright blue and green iridescent spots between pale wavy shell edges',
    nautil='white shell with orange brown tiger stripes on the top half, small tentacles and an eye at the opening',
    lophoz='bright red shell and claws with cream white patches, black claw tips',
    carpil='smooth pale orange cream shell with eleven round dark red spots, pale claws with dark tips',
    zosimu='pale cream shell with sculpted reddish brown patches',
    atergf='greenish brown shell with a fine pale lace pattern, black claw tips',
    psangu='olive green shell with three large maroon red round spots ringed with white on the back half',
    portunus='blue shell mottled with white, long violet blue claws',
    charyb='reddish brown and cream shell with a white cross in the middle, mottled claws',
    cnatat='reddish brown shell with rough ridges', scylla='dark olive green smooth shell, strong green claws',
    grapsus='greenish black shell with fine white lines, reddish claws', mictyr='round sky blue shell, white legs with red joints',
    xeruca='bluish white shell, one enormous white claw', tubuca='dark shell with blue marks, one enormous orange red claw',
    ocypod='pale sandy grey shell, eyestalks with horn tips', birgus='bluish purple body with thick strong legs',
    ranina='bright orange red shell with small white spots', calapp='smooth domed reddish beige shell with brown rings, high flat claws',
    macroc='orange legs with white blotches, round orange body, very long thin legs',
    metane='bright orange red and pale pink body with long thin claws',
    pornat='blue green shell, pale and dark bands on the legs, orange spines near the eyes, cream spots on the side of the tail',
    pversi='green shell with white and black patches, white lines across the tail, blue legs with white stripes',
    plongi='brownish purple shell with small white spots, pale lines along the legs', phomar='dark green shell with fine pale dots and thin pale bands across the tail',
    ppenic='dark green shell with thin white lines along the legs and small white spots', pjapon='dark reddish brown shell and legs',
    pargus='reddish brown shell with large round cream spots on the tail', pinter='plain dark orange red shell', pmargi='purplish black shell with thin white bands across the tail',
    parrib='flat broad yellowish brown shell with dark mottling and pale edges', scylsq='reddish brown knobbly shell with orange edges', ibacus='flat broad reddish orange shell with toothed edges',
    stenop='white body with broad bright red bands, long white antennae', lysmat='amber yellow sides, bright red back with one white stripe along the middle', hymeno='cream white body with large pink spots edged in purple, broad flat claws',
    lucens='translucent pink body with tiny red dots', lar='olive brown shell with long dark claws', clarkii='deep red shell with bright red bumps on the claws',
    lessoni='translucent pale cream body with fine reddish brown dots, large greenish eyes', chinensis='translucent pale pinkish white body with fine red dots', edulis='translucent pale pinkish white body with fine red dots', uroteu='translucent pale pinkish white body with fine red dots',
    todarod='pale reddish brown body with a dark stripe along the back', sthenot='reddish purple back, pale sides', pharaon='pale brown body with dark wavy tiger stripes', cuttle='pale greyish brown body with small dark-ringed eye spots', esculen='pale brown body with fine pale cross lines, thin golden line at the fin base',
    metase='purple brown body with bright yellow and pink patches', euprym='pale sandy round body with dark and iridescent green dots', octopus='mottled greyish brown skin with pale patches', fangsia='greyish yellow brown skin, one gold ring near each front arm base', nakji='plain pale greyish brown skin, very long thin arms',
    amphio='dark reddish brown body with branching dark vein-like lines, bluish white suckers', enterd='reddish brown wrinkled skin', thaumo='brown and white banded body and arms',
    culcita='plump pillow-shaped golden yellow and orange body with small brown spots', linckia='bright blue smooth arms', acanpl='greyish body with many arms covered with long sharp reddish orange spines', protor='cream body with dark brown pointed knobs', pisast='purple body with a net of small white spines',
    tripneu='dark purple body with short white spines tipped with orange', diadema='black body with very long thin black spines, five white dots and an orange ring in the middle', toxopn='covered with small pale pink and white flower-like cups', hetero='thick blunt pencil-like brick red spines with pale rings', coloba='dark purple smooth dome of flat tile-like plates',
    echmat='purplish body, brownish pink spines with a white ring at the base', stpurp='bright purple spines', mesfra='long dark red spines', parace='purple spines', anthoc='dark purple spines', evechi='greenish brown short spines with white tips', strint='greenish grey short dense spines', arachn='flat purplish grey disc with a star of fine grooves',
    astrob='pale brown finely branching curled arms', ophioc='brown and cream banded arms', stichp='dark green body with rows of orange-tipped soft bumps', thelen='reddish orange body with large star-shaped soft fleshy bumps', holoth='plain black soft body dusted with pale sand', synapt='brown and cream mottled worm-like body with feathery tentacles',
    aplysi='greenish brown soft body with small dark rings, two ear-like tentacles', hexabr='bright red body with frilly white-edged margins', chromo='blue body with black lines, white and orange edge, orange gills and horns', phylli='blue grey bumps with yellow tips and black lines between them',
    stichd='pale green carpet of short dense tentacles with a plain smooth centre', anthop='bright green thick tentacles around a flat green disc', cassio='yellowish brown disc with pale frilly arms and bluish flecks', aurelia='transparent bluish white bell with four pale violet rings', physal='translucent violet blue gas float with a pink crest, long blue tentacles',
    pollic='greenish yellow claw-like plates on dark brown scaly stalks', pollpo='white and grey plates on dark stalks', tetrac='grey ridged volcano-shaped shells',
    chelonia='olive brown shell with a sunburst pattern on each plate, flippers with yellow-edged dark scales', trachem='dark green shell with yellow lines, a red stripe behind each eye, yellow-striped legs', mauremy='olive brown shell with three low ridges, neck with many thin yellow green stripes',
    tachyp='olive greenish brown smooth horseshoe-shaped shell with a long pointed tail', bathyn='pale lilac grey armoured segments', ligiae='greyish brown armoured segments with long antennae',
    pernac='bright green shell edge with brown centre', mytico='glossy bluish black shell', solens='long straight pale yellowish brown shell', crasso='rough layered grey and white shell', cyclin='round cream shell with fine rings and a violet edge', meretr='smooth glossy yellowish beige shell with faint brown marks', liolop='oval body with eight brown overlapping plates and a scaly banded edge',
    pomacea='glossy olive brown round shell with dark bands', cellan='flat cone shell with fine ribs, greenish grey with dark rays', hermit='hermit crab in a pale snail shell, bright red legs with white spots ringed in black',
    paralc='dark reddish shell and legs with many sharp spines', lithsa='red shell and legs with many sharp spines', erimac='orange brown shell covered with short stiff hairs', chiono='pale orange brown shell, long flat legs', chiobb='orange brown shell, long flat legs', hamer='dark greenish blue shell with big heavy claws', hgamma='dark blue shell with pale mottling and big heavy claws',
)

if __name__ == '__main__':
    M = {j['out']: j for j in json.loads((HERE / 'pq' / 'main.json').read_text(encoding='utf-8'))}
    J, no = [], []
    for s in SP:
        i = s['id']
        if i not in M or i == 'pelodis':
            no.append(i)
            continue
        j = M[i]
        a, b = re.split(r'\s*Colour: ', j['prompt'], maxsplit=1)
        tail = re.search(r'One single whole animal.*', b) or re.search(r'Exact .*', b)
        tail = tail[0].replace('real wet skin, ', '')
        q = f"{a}{' Colour: ' + C[i] + '.' if i in C else ''} Use exactly the same bright colours, light areas and markings as in the drawing, not darker. {tail}"
        J.append({**j, 'prompt': q, 'seed': 11})
    (HERE / 'jobs6.json').write_text(json.dumps(J, ensure_ascii=False, indent=0), encoding='utf-8')
    print(len(J), no, [k for k in C if k not in {j['out'] for j in J}])
    print(J[5]['prompt'])
