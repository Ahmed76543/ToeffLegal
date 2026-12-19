# Freistellung v4: Rand-Flutung + eingeschlossene weisse Taschen (Felgen, Speichen) + Farb-Entmischung der Kanten
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd

HARD, SOFT, CHROMA, RING = 238, 212, 18, 0.45

def whiteness(a):
    mx, mn = a.max(2).astype(int), a.min(2).astype(int)
    return np.where(mx - mn <= CHROMA, mn, 0)

def cut(src, width=1000, debug=None):
    im = Image.open(src).convert('RGB')
    h = im.height * width // im.width
    a = np.asarray(im.resize((width, h), Image.LANCZOS)).astype(np.float32)
    L = whiteness(a.astype(np.uint8))
    H, W = L.shape
    Lf_all = a.min(2)
    yy = np.arange(H)[:, None].repeat(W, 1)
    floor = yy >= H * 0.85

    # 1) Kandidaten: helle neutrale Pixel; weiche Pixel nur im Bodenbereich (Schatten)
    hard = L >= HARD
    soft = (L >= SOFT) & ~hard
    lab, n = nd.label(hard | (soft & floor))
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    bg = np.isin(lab, border[border > 0])

    # 2) eingeschlossene Taschen: gleichmaessig weiss = Studiohintergrund (Felgen, Speichen, Rahmenluecken)
    lab2, n2 = nd.label(hard & ~bg)
    if n2:
        idx = np.arange(1, n2 + 1)
        mean = nd.mean(L, lab2, idx); std = nd.standard_deviation(L, lab2, idx)
        area = nd.sum(np.ones_like(L), lab2, idx)
        cy = np.array([c[0] for c in nd.center_of_mass(np.ones_like(L), lab2, idx)])
        # Ring um jede Tasche: Studio-Weiss endet hart an dunklen Teilen, Lack-Glanz verlaeuft in helles Grau
        ring_lab = nd.grey_dilation(lab2, size=(5, 5)) * ((lab2 == 0) & ~bg)
        light = (Lf_all >= 200).astype(float)
        ring_light = nd.mean(light, ring_lab, idx)
        ring_light = np.nan_to_num(ring_light)
        keep_bg = ((mean >= 246) & (std <= 4.5) | ((cy >= H * 0.5) & (mean >= 243) & (std <= 7))) & (ring_light <= RING)
        keep_bg |= (area >= 3000) & (mean >= 250) & (std <= 3)
        keep_bg &= area >= 3
        pocket = np.isin(lab2, idx[keep_bg])
        bg |= pocket
        if debug:
            for i in np.argsort(-area)[:25]:
                print(f'  pocket ring={ring_light[i]:.2f} area={int(area[i])} mean={mean[i]:.1f} std={std[i]:.1f} cy={cy[i]/H:.2f} -> {"BG" if keep_bg[i] else "keep"}')

    # 3) Alpha: Kantenband um den Hintergrund herum weich, Farbe von Weiss entmischen
    alpha = np.where(bg, 0.0, 1.0)
    band = nd.binary_dilation(bg, iterations=2) & ~bg
    Lf = a.min(2)
    ea = np.clip((255.0 - Lf) / (255.0 - SOFT + 1e-6), 0, 1)
    alpha = np.where(band, np.minimum(alpha, np.maximum(ea, 0.0)), alpha)
    # Bodenzone: heller Restschatten -> weicher dunkler Schatten
    shadow = floor & ~bg & (L >= 130)
    sa = np.clip((HARD - L) / (HARD - 130), 0, 1) * 0.75
    softbg = bg & floor & (L < HARD) & (L >= SOFT)
    sb = np.clip((HARD - L) / (HARD - SOFT), 0, 1) * 0.75

    rgb = a.copy()
    m = band & (alpha > 0.02) & (alpha < 1)
    al = alpha[m][:, None]
    rgb[m] = np.clip((a[m] - (1 - al) * 255.0) / al, 0, 255)
    out = np.dstack([rgb, alpha * 255.0])
    out[shadow] = [0, 0, 0, 0]; out[shadow, 3] = sa[shadow] * 255
    out[softbg] = [0, 0, 0, 0]; out[softbg, 3] = sb[softbg] * 255
    out[bg & ~softbg] = 0
    return Image.fromarray(out.round().astype(np.uint8), 'RGBA')

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    img = cut(src, debug='-d' in sys.argv)
    img.save(dst)
