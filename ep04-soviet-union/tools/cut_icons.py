"""Cut the 5 ChatGPT icon sheets (5x4 grids) into trimmed transparent PNGs in icons/."""
import sys, os, numpy as np
from PIL import Image
SRC = sys.argv[1]
NAMES = {
 12: "streltsy hussar cossack swe_inf swe_cav rus_inf1700 rus_dragoon janissary sipahi tatar fr_inf1812 fr_cuirassier rus_inf1812 brit_inf caucasus central_asia jap_inf rus_inf1904 rus_ww1 ger_ww1",
 13: "cannon mortar warship galley ott_ship fireship battleship torpedo_boat paddle_steamer sinking_ship train wagon troika river_boat tents serf peasant_woman worker merchant priest",
 14: "kremlin peterpaul winter_palace ostrog village church ott_fortress mosque_city swe_fortress euro_city paris coastal_fort pacific_port central_asia_city aul jap_castle chinese_gate factory shipyard frozen_port",
 15: "scroll treaty swords crown eagle coins moneybag furs wheat chains bread bowl cotton red_flag bomb banknotes snowflake bell mask grave_cross",
 16: "p_fyodor p_false_dmitry p_minin p_pozharsky p_mikhail p_peter p_charles12 p_mazepa p_sultan p_catherine p_napoleon p_alexander1 p_kutuzov p_nicholas1 p_alexander2 p_shamil p_nicholas2 p_meiji p_togo p_brusilov",
}
rem = None
for n, names in NAMES.items():
    im = Image.open(f"{SRC}/{n}.webp").convert("RGBA"); W, H = im.size
    for i, name in enumerate(names.split()):
        r, c = divmod(i, 5)
        cell = im.crop((c*W//5, r*H//4, (c+1)*W//5, (r+1)*H//4 - (H//60 if r < 3 else 0)))
        if n == 13:  # grey background -> remove
            if rem is None:
                from rembg import remove, new_session; rem = new_session("isnet-general-use")
            rgb = np.asarray(cell.convert("RGB")).astype(int)
            ra = np.asarray(remove(cell.convert("RGB"), session=rem))[:, :, 3].astype(int)
            bg = np.array([135, 136, 140]); dist = np.abs(rgb - bg).sum(2)
            ka = np.clip((dist - 18) * 12, 0, 255)
            cell = cell.convert("RGB"); cell.putalpha(Image.fromarray(np.maximum(ra, ka).astype(np.uint8)))
        a = np.asarray(cell)[:, :, 3]
        from scipy import ndimage
        lab, nl = ndimage.label(ndimage.binary_dilation(a > 40, iterations=1))
        if nl > 1:
            sizes = ndimage.sum(np.ones_like(a), lab, range(1, nl + 1))
            keep = [i + 1 for i, s_ in enumerate(sizes) if s_ >= 0.2 * sizes.max()]
            a = np.where(np.isin(lab, keep), a, 0)
        a2 = np.where(a > 24, a, 0).astype(np.uint8)
        cell.putalpha(Image.fromarray(a2))
        ys, xs = np.nonzero(a2 > 40)
        cell = cell.crop((max(0, xs.min()-3), max(0, ys.min()-3), xs.max()+4, ys.max()+4))
        cell.save(f"icons/{name}.png")
print("done", len(os.listdir("icons")))
