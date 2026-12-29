"""The three factory colours of the MT-09 2024 as material overrides: geometry, node names and material names stay the same.

  import variants; variants.apply('icon_blue')        in Blender: rebuilds the paint materials of the open scene
  blender -b --factory-startup -P src/variants.py -- --json     writes data/color_variants.json for the web viewer

Tones: median display values per material in the 36 press frames of each colour (src/refcal/variantcal.py, 22.12.2026), converted
with the ratio between display value and albedo that the same material reaches in studio.py. They are photographic estimates, no
paint codes. Midnight Cyan is the SPEC of materials.py.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE)]
VARIANTS = {
 'midnight_cyan': dict(label='Midnight Cyan', reference='Midnight_Cyan', materials={}),
 'icon_blue': dict(label='Icon Blue', reference='Icon_Blue', materials={
    'graphite':  dict(color='263ac2', metal=.8),                                                      # tank, tail: blue metallic      (32, 49, 175)
    'cowl':      dict(color='4e5168', metal=.25, rough=.48, coat=.15, coat_rough=.35, flake=.15),     # headlight cowl: matt blue-grey (75, 78, 98)
    'fairing':   dict(color='454860', metal=.25, rough=.48, coat=.15, coat_rough=.35),                # front fender, tank side panel  (57, 59, 78)
    'rim':       dict(color='18189c'),                                                                # wheels: deep blue              (18, 17, 127)
    'stripe':    dict(color='36b1ff'),                                                                # decal: light blue              (50, 165, 250)
    'model_print': dict(color='36b1ff', metal=0),                                                     # same tone as the decal
    'lettering': dict(color='2b45c8')}),
 'tech_black': dict(label='Tech Black', reference='Tech_Black', materials={
    'graphite':  dict(color='272728', coat=.55, coat_rough=.14),                                      # black metallic                 (29, 29, 29)
    'cowl':      dict(color='242425', coat=.55, coat_rough=.14),                                      # (24, 24, 24)
    'fairing':   dict(color='121213', coat=.8, coat_rough=.12),                                       # (22, 22, 22)
    'rim':       dict(color='202021'),                                                                # wheels: black                  (24, 24, 24)
    'model_print': dict(color='7c7c7e'),                                                              # (128, 128, 129)
    'stripe':    dict(color='636364')})}                                                              # decal: grey                    (92, 92, 92)
def spec(colour):
    """complete SPEC of a colour (dict of dicts)"""
    import materials
    return {n: {**s, **VARIANTS[colour]['materials'].get(n, {})} for n, s in materials.SPEC.items()}
def apply(colour):
    import bpy, materials
    S = spec(colour); keep = dict(materials.SPEC)
    for n in {k for v in VARIANTS.values() for k in v['materials']}:
        old = bpy.data.materials.get(n)
        if old is None: continue
        materials.SPEC[n] = S[n]; new = materials.make(n); materials.SPEC[n] = keep[n]; old.user_remap(new); bpy.data.materials.remove(old); new.name = n
def web(look=True):
    """glTF material factors (linear) per colour; only materials that differ from the GLB"""
    import materials
    names = sorted({k for v in VARIANTS.values() for k in v['materials']}); out = {}
    for c, v in VARIANTS.items():
        S = spec(c); out[c] = dict(label=v['label'], materials={n: dict(baseColorFactor=[round(x, 4) for x in materials.lin(S[n]['color'])]+[1], baseColorHex='#'+S[n]['color'], metallicFactor=S[n].get('metal', 0), roughnessFactor=S[n]['rough'], clearcoatFactor=S[n].get('coat', 0), clearcoatRoughnessFactor=S[n].get('coat_rough', .05)) for n in names})
    sys.path.insert(0, str(HERE.parent)); import pack_glb          # factors calibrated in the web viewer (scripts/viewer_look.py)
    for c in out if look else ():
        for n, s in pack_glb.look(c).items():
            if n in out[c]['materials']: out[c]['materials'][n].update({**s, 'baseColorHex': '#%02x%02x%02x' % tuple(round(255*(12.92*x if x <= .0031308 else 1.055*x**(1/2.4)-.055)) for x in s['baseColorFactor'][:3])})
    return dict(schemaVersion=1, bike='yamaha-mt-09-2024', note='Set these factors on the GLB materials of the same name (three.js: color.setRGB(r, g, b, LinearSRGBColorSpace), metalness, roughness, clearcoat, clearcoatRoughness). Geometry, nodes and textures stay. Tones estimated from press photos, no paint codes.', default='midnight_cyan', variants=out)
if __name__ == '__main__':
    import json
    f = HERE.parent/'data/color_variants.json'; f.write_text(json.dumps(web(), indent=1, ensure_ascii=False), encoding='utf8'); print('wrote', f.name)
