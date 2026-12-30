import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from tone import PULL, pull, tone
from trim import TRIM

HERE = Path(__file__).parent
NEW = ('cut5', 'cut7', 'cut8', 'cut9')
PICK = dict(
    lewini='cut3/lewini_11', pelagic='cut3/pelagic_7', bigthre='cut3/bigthre_7', sixgill='cut3/sixgill_7*', sevengl='cut3/sevengl_7*',
    frillsh='cut3/frillsh_7', wobbeg='cut3/wobbeg_7', rhinobat='cut3/rhinobat_11', bowmout='cut3/bowmout_7', goblins='cut3/goblins_11',
    zebrash='cut3/zebrash_7', cookies='cut3/cookies_7', menemac='cut3/menemac_11', cubicus='cut3/cubicus_7', meleagr='cut3/meleagr_11',
    immacul='cut3/immacul_11', cornuta='cut3/cornuta_11', diaphal='cut3/diaphal_7', tetgibb='cut3/tetgibb_7', kentroc='cut3/kentroc_7',
    chitala='cut3/chitala_11*', bronzef='cut3/bronzef_7*', flygurn='cut3/flygurn_11', snantai='cut3/snantai_11', puliens='cut3/puliens_7',
    molamol='cut3/molamol_7', lumpf='cut3/lumpf_7', hoki='cut3/hoki_7*', kahawai='cut3/kahawai_7', tommyr='cut3/tommyr_7', wasalmo='cut3/wasalmo_7',
    inimicus='cut3/inimicus_7', didacty='cut3/didacty_11', searave='cut3/searave_7', rhinop='cut3/rhinop_7', setiger='cut3/setiger_7',
    puncti2='cut3/puncti2_7', pavonin='cut3/pavonin_7', orienta2='cut5/orienta2_43', sole2='cut3/sole2_7', samariu='cut3/samariu_11', aesopia='cut3/aesopia_7',
    antenna='cut3/antenna_7', radiata='cut3/radiata_7', dzebra='cut3/dzebra_7', luluna='cut3/luluna_7', russli='cut3/russli_7',
    undulat='cut4/undulat_33*', javanicu='cut4/javanicu_31*', flavimr='cut4/flavimr_31*', echidna='cut4/echidna_31*', favagin='cut4/favagin_33*', enchely='cut4/enchely_33*',
    sathete='cut4/sathete_33*', scutica='cut4/scutica_33*', rhinomu='cut4/rhinomu_32*', bonneth='cut4/bonneth_34', litulon='cut4/litulon_32', monkf='cut4/monkf_32', cynoglo='cut4/cynoglo_31',
    ghammer='cut4/ghammer_34',
    pterois='cut4/pterois', fistula='cut4/fistula', petimba='cut4/petimba', aulosto='cut4/aulosto',
)
PICK.update({r.rsplit('_', 1)[0]: f'cut5/{r}' for r in '''adiposal_7 aetobat_7 arius_7 armado_7 batraca_11 bayad_7 bluecat_11 bluecata_7 blueray_7 brevian_11 bronzef_42 bubufis_7 bullhead_11 catshar_7 chilopun_7 flatcat_11 gafftop_7 greenls_7 gymnura_11 hardhd_11 hetjapo_7 hetzebr_11 ictalur_7 jaujahu_11 jauzung_11 larnaud_7 liobagr_11 mekong_7 motoro_7 narke_7 nellapl_7 nemurus_7 netuma_7 nurseatl_7 nursesh_7 pangas_7 plagiosum_11 psleep_7 quelen_7 raggie_7 rhincodon_11 semutun_7 silbut_7 spoteag_7 spurdog_7 squeake_11 tangi_11 torpfor_11 wyckio_7'''.split()})
PICK.update({r.rstrip('*').rsplit('_', 1)[0]: f'cut7/{r}' for r in '''aba_7* abicol_7 aluzon_7 anagoar_7 bagiomu_7* bicolor_7 cinerco_7 cinereus_7* econger_7 eueel_7 japonica_7 lepturus2_7 macrorh_7* marmorata_7 myriast_7 nzlong_7 ocpout_7 pinkling_7 shortfe_7 taenioi_7
hairtail_21 lepturus_11 savala_11 benthod_11 tentori_21'''.split()})
PICK.update({r.rsplit('_', 1)[0]: f'cut8/{r}' for r in 'bigskat_11 kenojei_7 kuhlii_21 leopray_21 thornb_7'.split()})
PICK['hymeno'] = 'cut9/hymeno_11'
TINT = dict(cynoglo=(.8, .66, .56))
CLONE = dict(nigrica=[(166, 262, 40, 36, -70)], ghammer=[(108, 139, 21, 18, 24)], undulat=[(223, 156, 66, 24, 140)], javanicu=[(156, 130, 32, 24, 75)], flavimr=[(164, 125, 30, 24, 70)], enchely=[(216, 152, 72, 26, 150)], favagin=[(200, 152, 62, 24, 130)])


def sil(i, size, r=2):
    im = Image.open(HERE / 'base3' / f'{i}.webp').convert('L')
    m = np.asarray(im) < 247
    H, W = m.shape
    f = np.zeros_like(m)
    for x in range(W):
        y = np.where(m[:, x])[0]
        if len(y):
            d = np.where(np.diff(y) > 14)[0]
            s, e = [y[0], *y[d + 1]], [*y[d], y[-1]]
            for a, b in zip(s, e):
                f[a:b + 1, x] = True
    k = Image.fromarray((f * 255).astype(np.uint8)).resize(size, Image.LANCZOS)
    for _ in range(r):
        k = k.filter(ImageFilter.MaxFilter(3))
    return np.asarray(k.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255


def clone(i, im):
    if i not in CLONE:
        return im
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    for x, y, rx, ry, dx in CLONE[i]:
        m = np.clip((1 - np.hypot((xx - x) / rx, (yy - y) / ry)) * 3, 0, 1) * (np.roll(a[..., 3], -dx, 1) / 255)
        a[..., :3] += (np.roll(a[..., :3], -dx, 1) - a[..., :3]) * m[..., None]
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def load(i, ref):
    p = ref.rstrip('*')
    im = Image.open(HERE / f'{p}.webp').convert('RGBA')
    if ref.endswith('*'):
        a = np.asarray(im).copy()
        a[..., 3] = (a[..., 3] * sil(i, im.size)).astype(np.uint8)
        im = Image.fromarray(a, 'RGBA')
    im = clone(i, im)
    if ref[:4] in NEW:
        b3 = Image.open(HERE / 'base3' / f'{i}.webp')
        im = pull(im, b3, PULL[i]) if i in PULL else tone(im, b3)
    if i in TRIM:
        im = TRIM[i](im)
    if i in TINT:
        a = np.asarray(im).copy()
        a[..., :3] = (a[..., :3] * np.array(TINT[i])).astype(np.uint8)
        im = Image.fromarray(a, 'RGBA')
    return im


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('dst')
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    dst = Path(a.dst)
    (dst / 's').mkdir(parents=True, exist_ok=True)
    for i in a.only.split(',') if a.only else PICK:
        im = load(i, PICK[i])
        im.save(dst / f'{i}.webp', 'WEBP', quality=80, method=6, alpha_quality=85)
        print(i, im.size)
