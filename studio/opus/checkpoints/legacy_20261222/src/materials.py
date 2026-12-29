"""PBR material registry. SPEC is the single source for the master shaders, the web export and data/materials.json.

color: sRGB hex. metal/rough/coat as in Principled BSDF. grain=(texture, tile_mm, bump_mm): height map pressed into
the surface. Geometry modules only use the names.
"""
import bpy
SPEC = {
 # paint and decals
 'graphite':   dict(color='48484b', metal=.75, rough=.36, coat=1.0, coat_rough=.03, flake=1, flop=(1.25, .5, .52), use='dark grey metallic body paint (tank, cowl, fender, tail panels); cool, faintly violet'),
 'cowl':       dict(color='48484b', metal=.75, rough=.36, coat=1.0, coat_rough=.03, flake=1, flop=(1.25, .5, .52), use='headlight cowl paint: grey metallic like the tank (Midnight Cyan), matt blue-grey (Icon Blue), black (Tech Black)'),
 'fairing':    dict(color='08080a', metal=.0, rough=.35, coat=1.0, coat_rough=.03, use='second paint: front fender, tank side panel with the decal; gloss black (Midnight Cyan, Tech Black), matt blue-grey (Icon Blue)'),
 'ink':        dict(color='08080a', metal=.0, rough=.35, coat=1.0, coat_rough=.03, use='gloss black paint / piano black'),
 'rim':        dict(color='00bab2', metal=.0, rough=.38, spec=.3, coat=.0, coat_rough=.15, peel=1, use='cyan wheel paint (saturated albedo: AgX and the clear coat lighten it to the reference tone)'),
 'stripe':     dict(color='00bfb8', metal=.0, rough=.30, spec=.35, coat=.15, coat_rough=.08, use='cyan decal'),
 'print':      dict(color='8d9098', metal=.3, rough=.45, use='grey printed lettering'),
 'lettering':  dict(color='dfe2e4', metal=.0, rough=.45, use='YAMAHA lettering on the front fender: white, blue on Icon Blue'),
 'white':      dict(color='dfe2e4', metal=.0, rough=.45, use='white printed lettering'),
 'frame':      dict(color='34343b', metal=.15, rough=.42, coat=.35, coat_rough=.28, grain=('fine', 24, .010), use='satin anthracite paint: main frame, subframe, swingarm'),
 # plastics
 'trim':       dict(color='121214', rough=.58, ao=3, grain=('plastic', 22, .045), use='grained black plastic'),
 'satin':      dict(color='0f0f11', rough=.38, grain=('fine', 30, .010), use='smooth satin black plastic'),
 'black':      dict(color='070708', rough=.5, use='plain black, hidden parts'),
 # engine and cast metal
 'casting':    dict(color='1c1c20', metal=.55, rough=.46, coat=.15, coat_rough=.35, ao=4, grain=('cast', 30, .050), use='painted engine castings'),
 'cover':      dict(color='131316', metal=.45, rough=.36, coat=.25, coat_rough=.25, ao=3, grain=('cast', 34, .025), use='painted engine covers'),
 'iron':       dict(color='2a2a2e', metal=.8, rough=.5, grain=('cast', 26, .04), use='dark bare metal'),
 'alloy':      dict(color='a9abae', metal=1, rough=.42, grain=('cast', 26, .03), use='bare cast or forged aluminium'),
 'machined':   dict(color='c6c8ca', metal=1, rough=.22, grain=('brushed', 30, .004), use='machined aluminium'),
 'anodised':   dict(color='0d0d0f', metal=.0, rough=.30, use='black anodised aluminium: dielectric oxide layer, F0 0.04 (calibrated, colourcal) (fork, bar, clamps)'),
 'steel':      dict(color='b9bab8', metal=1, rough=.30, use='zinc-plated screws'),
 'dark_steel': dict(color='2b2c2e', metal=1, rough=.38, use='black oxide screws'),
 'chrome':     dict(color='e3e6e8', metal=1, rough=.05, use='hard chrome stanchions, polished levers'),
 'disc':       dict(color='aeb0b2', metal=1, rough=.33, shader='disc', aniso=.7, grain=('fine', 20, .004), use='brake disc friction ring (circular grinding in Cycles; textures/disc_* = axis at the image corner, 320 mm tile)'),
 'chain':      dict(color='8f9092', metal=1, rough=.36, use='chain plates, sprocket'),
 'gold':       dict(color='b08a3a', metal=1, rough=.28, use='gold anodised fork preload adjusters, shock adjuster'),
 # exhaust
 'stainless':  dict(color='a8a49e', metal=1, rough=.30, grain=('brushed', 40, .006), use='brushed stainless collector and silencer'),
 'bronze':     dict(color='8c7358', metal=1, rough=.24, grain=('brushed', 40, .003), heat=.6, use='heat-tinted header tubes (temper colour gradient along the pipe in Cycles)'),
 'weld':       dict(color='7d6d5c', metal=1, rough=.42, use='weld seams'),
 # rubber and upholstery
 'rubber':     dict(color='1c1c1e', rough=.62, sheen=.18, shader='tyre', grain=('rubber', 18, .020), use='tyre carcass, new: silky mould skin'),
 'tread':      dict(color='0b0b0c', rough=.8, use='tread grooves'),
 'sidewall':   dict(color='29292b', rough=.40, sheen=.25, spec=.55, shader='tyre', grain=('rubber', 12, .008), rvar=.3, use='raised tyre lettering: fresh moulded rubber, lighter and glossier than the carcass'),
 'hose':       dict(color='111112', rough=.55, grain=('rubber', 14, .015), use='hoses, cables, grommets'),
 'grip':       dict(color='161617', rough=.72, grain=('rubber', 12, .03), use='handlebar grips'),
 'saddle':     dict(color='151516', rough=.62, sheen=.12, grain=('leather', 28, .09), use='seat cover'),
 'stitch':     dict(color='2a2a2c', rough=.7, use='seat seams'),
 # optics
 'lens':       dict(color='ffffff', rough=.02, transmission=1.0, ior=1.49, use='clear polycarbonate lens'),
 'smoke':      dict(color='3a3d42', rough=.03, transmission=.9, ior=1.49, use='smoked lens'),
 'stop':       dict(color='c4060d', rough=.08, transmission=.65, ior=1.49, use='red lens'),
 'amber':      dict(color='e8680c', rough=.18, coat=.8, coat_rough=.05, shader='reflector', grain=('prism', 6, .3), use='amber side reflector'),
 'reflex':     dict(color='b30810', rough=.18, coat=.8, coat_rough=.05, grain=('prism', 6, .3), use='red rear reflector'),
 'reflector':  dict(color='f0f2f4', metal=1, rough=.08, use='vacuum-metallised reflector'),
 'led':        dict(color='f4f8ff', rough=.3, emit=2.0, use='white LED / light guide'),
 'led_red':    dict(color='ff1a14', rough=.3, emit=1.5, use='red LED'),
 'led_amber':  dict(color='ffa02a', rough=.35, emit=.15, use='amber LED, off'),
 'mirror':     dict(color='f2f4f5', metal=1, rough=.01, use='mirror glass'),
 'lcd':        dict(color='050608', rough=.08, coat=1.0, coat_rough=.02, use='display cover glass'),
 'oil':        dict(color='3a1c08', rough=.06, transmission=.35, ior=1.48, use='brake fluid reservoir, smoked amber'),
 'core':       dict(color='0c0c0d', metal=.6, rough=.5, use='radiator core'),
 'carbon':     dict(color='1a1b1e', rough=.22, coat=1.0, coat_rough=.03, grain=('carbon', 16, .05), use='2/2 twill carbon under clear coat (accessories)'),
 'red':        dict(color='b5121a', rough=.4, use='red switch, warning parts'),
}
def lin(h): return tuple((c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2], 16)/255 for i in (0, 2, 4)))

# ---- Cycles shaders (master file) ------------------------------------------------------------------------------------
# Height and roughness maps from textures/ (src/textures.py) are box-projected in OBJECT coordinates with tile_mm, so no
# UVs are needed. SPEC keys used only here: flake (metallic paint), heat (temper colours), shader='disc'|'tyre'|'reflector',
# peel (orange peel of a clear coat, default for glossy coats), ao (mm, darkens narrow joints), sheen, aniso, rvar
# (strength of the roughness map), thin (thin-walled transmission, default for transmissive materials).
from pathlib import Path
TEX = Path(__file__).resolve().parent.parent/'textures'
class _G:
    """tiny node-graph writer: g('Math', a, b, operation='ADD'); lowercase keywords are node properties, others inputs"""
    def __init__(s, t): s.t = t
    def __call__(s, kind, *ins, **kw):
        n = s.t.nodes.new('ShaderNode'+kind)
        for k, v in kw.items():
            if k[0].islower(): setattr(n, k, v)
        for j, v in enumerate(ins): s.put(n.inputs[j], v)
        for k, v in kw.items():
            if not k[0].islower(): s.put(n.inputs[k], v)
        return n
    def put(s, sock, v):
        if v is None: return
        if isinstance(v, bpy.types.Node): v = v.outputs[0]
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock); return
        d = sock.default_value
        if hasattr(d, '__len__'): k = len(d); v = [v]*k if isinstance(v, (int, float)) else (list(v)+[1.]*k)[:k]
        sock.default_value = v
    def m(s, op, a, b=0., c=None, clamp=False):
        n = s('Math', operation=op, use_clamp=clamp); s.put(n.inputs[0], a); s.put(n.inputs[1], b)
        if c is not None: s.put(n.inputs[2], c)
        return n.outputs[0]
    def v(s, op, a, b=None, sc=None):
        n = s('VectorMath', operation=op); s.put(n.inputs[0], a)
        if b is not None: s.put(n.inputs[1], b)
        if sc is not None: s.put(n.inputs['Scale'], sc)
        return n.outputs['Value' if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else 'Vector']
    def mix(s, f, a, b, blend='MIX'):
        n = s('Mix', data_type='RGBA', blend_type=blend); s.put(n.inputs[0], f); A, B = [x for x in n.inputs if x.type == 'RGBA'][:2]
        s.put(A, a); s.put(B, b); return next(x for x in n.outputs if x.type == 'RGBA')
def _img(tex, kind):
    f = TEX/f'{tex}_{kind}.png'; im = bpy.data.images.get(f.name)
    if im is None: im = bpy.data.images.load(str(f), check_existing=True); im.colorspace_settings.name = 'Non-Color'
    return im
def _box(g, tex, kind, uvw, blend=.25): return g('TexImage', uvw, image=_img(tex, kind), projection='BOX', projection_blend=blend, interpolation='Linear').outputs[0]
def _coords(g, scale_mm): return g.v('SCALE', g('TexCoord').outputs['Object'], sc=1000/scale_mm)     # object space in units of scale_mm
def _noise(g, vec, scale, detail=2., rough=.5): return g('TexNoise', vec, Scale=scale, Detail=detail, Roughness=rough, noise_dimensions='3D').outputs['Fac']
def _heat(g):
    """0 at the cylinder head .. 1 at the collector, from world position: the headers drop in front of the engine (x 300 mm,
    500 -> 160 mm high) and turn back to the collector weld near x 130 mm"""
    xyz = g('SeparateXYZ', g('NewGeometry').outputs['Position']); hgt = g.m('MULTIPLY', xyz.outputs['Z'], 1000); x = g.m('MULTIPLY', xyz.outputs['X'], 1000)
    down = g.m('SUBTRACT', 1, g.m('DIVIDE', g.m('SUBTRACT', hgt, 160), 340), clamp=True); back = g.m('DIVIDE', g.m('SUBTRACT', 300, x), 170, clamp=True)
    return g.m('ADD', g.m('MULTIPLY', down, .55), g.m('MULTIPLY', back, .45), clamp=True)
def make(name):
    s = SPEC[name]; m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; g = _G(t); b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); i = b.inputs
    c = lin(s['color'])+(1,); m.diffuse_color = c; rough = s.get('rough', .5); shader = s.get('shader'); m.metallic = s.get('metal', 0); m.roughness = rough
    g.put(i['Metallic'], s.get('metal', 0)); g.put(i['Coat Weight'], s.get('coat', 0)); g.put(i['Coat Roughness'], s.get('coat_rough', .05)); g.put(i['IOR'], s.get('ior', 1.5))
    g.put(i['Transmission Weight'], s.get('transmission', 0)); g.put(i['Sheen Weight'], s.get('sheen', 0)); g.put(i['Sheen Roughness'], .4); g.put(i['Specular IOR Level'], s.get('spec', .5))
    if s.get('emit'): g.put(i['Emission Color'], c); g.put(i['Emission Strength'], s['emit'])
    if s.get('thin', bool(s.get('transmission'))) and 'Thin Wall' in i: g.put(i['Thin Wall'], True)
    rgb = g('RGB'); rgb.outputs[0].default_value = c; col = rgb.outputs[0]; nrm = None
    big = _noise(g, _coords(g, 90.), 1., 2., .5)                           # slow variation over centimetres: nothing looks stamped out
    rgh = g.m('MULTIPLY_ADD', g.m('SUBTRACT', big, .5), rough*.16, rough)
    if s.get('grain'):
        tex, tile, amp = s['grain']; uvw = _coords(g, tile); h = _box(g, tex, 'height', uvw); r = _box(g, tex, 'rough', uvw)
        nrm = g('Bump', Strength=1., Distance=amp/1000, Height=h).outputs[0]
        rgh = g.m('MULTIPLY', rgh, g.m('MULTIPLY_ADD', g.m('SUBTRACT', r, .8), 1.25*s.get('rvar', .6), 1.))
        if tex in ('cast', 'plastic'): col = g.mix(g.m('MULTIPLY', g.m('SUBTRACT', 1, h), .5), col, g.v('SCALE', col, sc=.8))
        if tex == 'leather': col = g.mix(g.m('POWER', g.m('SUBTRACT', 1, h), 2.), col, g.v('SCALE', col, sc=.65))
    if s.get('flake'):        # metallic paint: tilted aluminium flakes of 0.1 mm under the clear coat, face brighter than flank
        rc = g('TexVoronoi', g('TexCoord').outputs['Object'], Scale=1000/.11, Randomness=1., voronoi_dimensions='3D').outputs['Color']
        n0 = g('NewGeometry').outputs['Normal'] if nrm is None else nrm; tilt = g.v('SCALE', g.v('SUBTRACT', rc, (.5, .5, .5)), sc=s['flake']*.42)
        nrm = g.v('NORMALIZE', g.v('ADD', n0, tilt)); lw = g('LayerWeight', Blend=.35).outputs['Facing']; fl = s.get('flop', (1.3, .5, .6))
        col = g.mix(g.m('POWER', lw, 1.2), g.v('SCALE', col, sc=fl[0]), g.v('MULTIPLY', col, (fl[1], fl[1], fl[2])))
        spark = g.m('MULTIPLY_ADD', g('SeparateColor', rc).outputs[0], .35, .82); col = g.mix(1., col, g('CombineColor', Red=spark, Green=spark, Blue=spark), blend='MULTIPLY')
    if s.get('heat'):         # temper colours: violet-blue straw next to the head, gold-brown, fading to straw steel at the collector
        h = _heat(g); ramp = g('ValToRGB', h); e = ramp.color_ramp.elements; e[0].position, e[0].color = 0., (*lin('706c7c'), 1); e[1].position, e[1].color = 1., (*lin('a69e92'), 1)
        for p, hx in ((.15, '86725f'), (.36, '9b7a55'), (.6, '9e8562'), (.82, 'a3947e')): e.new(p).color = (*lin(hx), 1)
        col = g.mix(s['heat'], col, ramp.outputs[0]); g.put(i['Thin Film Thickness'], g.m('MULTIPLY_ADD', g.m('SUBTRACT', 1, h), s.get('film', 0), 0.)); g.put(i['Thin Film IOR'], 2.2)
    if shader == 'disc':      # ground friction ring: circular grinding around the object's axle (bike z = Blender Y); centre = bounding-box centre
        q = g('SeparateXYZ', g.v('SUBTRACT', g('TexCoord').outputs['Generated'], (.5, .5, .5))); rad = g('CombineXYZ', X=q.outputs['X'], Y=0., Z=q.outputs['Z']).outputs[0]
        tan = g('VectorTransform', g.v('CROSS_PRODUCT', (0, 1., 0), rad), vector_type='VECTOR', convert_from='OBJECT', convert_to='WORLD').outputs[0]
        g.put(i['Tangent'], g.v('NORMALIZE', tan)); g.put(i['Anisotropic'], s.get('aniso', .7))
        r = g.v('LENGTH', rad); ang = g.m('ARCTAN2', q.outputs['Z'], q.outputs['X']); polar = g('CombineXYZ', X=g.m('MULTIPLY', r, 1400.), Y=g.m('MULTIPLY', ang, 1.5), Z=0.).outputs[0]
        groove = _noise(g, polar, 1., 4., .65); nrm = g('Bump', Strength=1., Distance=.000004, Height=groove, Normal=nrm).outputs[0]
        rgh = g.m('MULTIPLY_ADD', g.m('SUBTRACT', groove, .5), .16, rgh)
    elif s.get('aniso'): g.put(i['Anisotropic'], s['aniso'])
    if shader == 'reflector':  # round side reflector: six wedges of corner cubes, alternately brighter (centre = bounding-box centre)
        q = g('SeparateXYZ', g.v('SUBTRACT', g('TexCoord').outputs['Generated'], (.5, .5, .5))); wedge = g.m('FLOOR', g.m('MULTIPLY_ADD', g.m('ARCTAN2', q.outputs['Z'], q.outputs['X']), 6/6.2832, 3.))
        sh = g.m('MULTIPLY_ADD', g.m('MODULO', wedge, 2.), .3, .82); col = g.mix(1., col, g('CombineColor', Red=sh, Green=sh, Blue=sh), blend='MULTIPLY')
    if shader == 'tyre': g.put(i['Sheen Tint'], (.62, .62, .64, 1))
    if s.get('ao'):            # darken only narrow joints, local to the object
        ao = g('AmbientOcclusion', Distance=s['ao']/1000, only_local=True, samples=6).outputs['AO']; col = g.mix(g.m('SUBTRACT', 1, ao), col, g.v('SCALE', col, sc=.5))
    if s.get('peel', s.get('coat', 0) >= .8 and not s.get('grain')):        # orange peel of a sprayed clear coat: 2-4 mm waves of a few micrometres
        pe = _noise(g, _coords(g, 3.), 1., 3., .45); g.put(i['Coat Normal'], g('Bump', Strength=1., Distance=.0000022, Height=pe).outputs[0])
    elif nrm is not None and s.get('coat'): g.put(i['Coat Normal'], nrm)
    g.put(i['Base Color'], col); g.put(i['Roughness'], rgh)
    if nrm is not None: g.put(i['Normal'], nrm)
    return m
