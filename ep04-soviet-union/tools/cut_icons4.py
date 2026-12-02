"""Cut the 4 EP04 ChatGPT icon sheets (5x4 grid, transparent background) into trimmed transparent PNGs in icons/.
usage: python tools/cut_icons4.py <dir with 17.webp..20.webp>"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
SRC = sys.argv[1]
NAMES = {
 17: "red_guard red_inf white_off red_cav armoured_train pol_inf1920 fin_ski sov_inf ger_ww2 sov_winter t34 tiger il2 stuka katyusha us_truck sov_cold us_cold mujahid heli",
 18: "mushroom icbm sputnik vostok cosmonaut mig u2 submarine carrier cargo_ship c47 pumpjack oil_barrel pipeline chernobyl radiation watchtower queue grain_sack lada",
 19: "flag_su flag_ru flag_us mausoleum reichstag berlin_wall brandenburg white_house steelworks dam tractor ruins sealed_wagon stalin_tower khrushchyovka lodge moscow_parliament lubyanka human_chain cuba_site",
 20: "p_lenin p_trotsky p_stalin p_kerensky p_hitler p_churchill p_roosevelt p_zhukov p_paulus p_truman p_khrushchev p_kennedy p_castro p_mao p_gagarin p_brezhnev p_nixon p_reagan p_gorbachev p_yeltsin",
}
for n, names in NAMES.items():
    im = Image.open(f"{SRC}/{n}.webp").convert("RGBA"); W, H = im.size
    A = np.asarray(im)[:, :, 3].copy(); A[A < 60] = 0
    # label whole-sheet shapes, then give each shape to the grid cell holding its centre
    L, nL = ndimage.label(ndimage.binary_dilation(A > 40, iterations=3))
    cy, cx = np.array(ndimage.center_of_mass(A > 40, L, range(1, nL + 1))).T
    sz = ndimage.sum(A > 40, L, range(1, nL + 1))
    cell_of = (np.clip(cy // (H / 4), 0, 3) * 5 + np.clip(cx // (W / 5), 0, 4)).astype(int)
    for i, name in enumerate(names.split()):
        ks = [k for k in range(nL) if cell_of[k] == i]
        r, c = divmod(i, 5); box = np.zeros_like(A, bool); box[r*H//4:(r+1)*H//4, c*W//5:(c+1)*W//5] = True
        if n == 20 or not ks:  # portraits touch each other: plain grid crop
            a = np.where(box, A, 0).astype(np.uint8)
        else:
            big = max(sz[k] for k in ks); ks = [k + 1 for k in ks if sz[k] >= 0.08 * big]
            a = np.where(np.isin(L, ks), A, 0).astype(np.uint8)
        ys, xs = np.nonzero(a > 40)
        out = im.copy(); out.putalpha(Image.fromarray(a))
        out.crop((max(0, xs.min()-3), max(0, ys.min()-3), xs.max()+4, ys.max()+4)).save(f"icons/{name}.png")
    print("sheet", n, "done", flush=True)
