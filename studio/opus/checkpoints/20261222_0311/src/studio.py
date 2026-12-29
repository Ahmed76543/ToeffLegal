"""Automotive studio for Cycles: long overhead softboxes, strip lights for clean reflection lines, kickers, a low-level HDRI,
a seamless cove (light grey or dark anthracite) or a shadow catcher, AgX, and camera presets in bike millimetres.

    import studio; studio.setup('light'); cam = studio.camera('front_right', 1920, 1080)

Bike frame (mm): x forward, y up, z rider's right; Blender: (x, -z, y)/1000. Lights are fixed to the bike, so the reflections
stay consistent between the 360-degree views; one weak fill follows the camera.
"""
import bpy, math
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
HDRI = [ROOT/'textures/hdri/studio_small_09_4k.hdr', ROOT/'textures/hdri/studio_small_09_1k.hdr', ROOT.parent.parent/'toeffcheck/img/studio/studio_small_09_1k.hdr']
def bl(p): return Vector((p[0]/1000, -p[2]/1000, p[1]/1000))
STYLE = dict(    # exposure (EV), cove albedo, background seen far away (linear), HDRI strength, light scale, rim scale
    light=dict(exposure=-1.4, floor=.90, far=(2.30, 2.31, 2.34), hdri=.8, key=.6, rim=1., look='AgX - Medium High Contrast'),   # calibrated with src/refcal/colourcal.py (frames 1, 5)
    dark=dict(exposure=.3, floor=.028, far=(.0105, .011, .012), hdri=.05, key=.85, rim=1.8, look='AgX - Medium High Contrast'))
# name: centre (bike mm), aim point (bike mm), size x, size y (m), power W, kind
LIGHTS = [
    ('top_main',    (0, 2750, 0),       (0, 0, 0),         4.2, 1.3, 1500, 'soft'),     # long overhead box: calm stripe along tank and seat
    ('top_front',   (1350, 2500, 0),    (500, 700, 0),     1.6, 1.1, 420, 'soft'),      # over the headlight / cowl
    ('strip_r_fr',  (1500, 1250, 2700), (250, 650, 0),     .32, 2.4, 300, 'strip'),     # vertical strips: reflection lines on tank flanks
    ('strip_r_bk',  (-1700, 1250, 2600),(-250, 650, 0),    .32, 2.4, 260, 'strip'),
    ('strip_l_fr',  (1500, 1250, -2700),(250, 650, 0),     .32, 2.4, 300, 'strip'),
    ('strip_l_bk',  (-1700, 1250, -2600),(-250, 650, 0),   .32, 2.4, 260, 'strip'),
    ('kick_front',  (3300, 700, 0),     (0, 550, 0),       1.4, .6, 160, 'rim'),        # edge lights low, front and rear
    ('kick_rear',   (-3400, 900, 0),    (0, 650, 0),       1.4, .6, 180, 'rim'),
    ('floor_r',     (0, 300, 3200),     (0, 350, 0),       3.2, .45, 150, 'strip'),     # low horizontal strips: wheels, engine, exhaust
    ('floor_l',     (0, 300, -3200),    (0, 350, 0),       3.2, .45, 150, 'strip'),
]
def _clear():
    for o in [o for o in bpy.data.objects if o.get('studio')]: bpy.data.objects.remove(o, do_unlink=True)
def _soft_node(l, edge=.32, kind='soft'):
    """area-light emission falling off towards the rim like a diffusion panel"""
    l.use_nodes = True; t = l.node_tree; em = next(n for n in t.nodes if n.type == 'EMISSION'); geo = t.nodes.new('ShaderNodeTexCoord'); sep = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(geo.outputs['UV'], sep.inputs[0])
    def edge_fn(o, e):
        a = t.nodes.new('ShaderNodeMath'); a.operation = 'PINGPONG'; t.links.new(o, a.inputs[0]); a.inputs[1].default_value = .5      # 0 at the rim, .5 in the middle
        s = t.nodes.new('ShaderNodeMapRange'); s.interpolation_type = 'SMOOTHSTEP'; t.links.new(a.outputs[0], s.inputs['Value']); s.inputs['From Min'].default_value = 0; s.inputs['From Max'].default_value = e; return s.outputs[0]
    m = t.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; t.links.new(edge_fn(sep.outputs['X'], edge*.5 if kind != 'strip' else .2), m.inputs[0]); t.links.new(edge_fn(sep.outputs['Y'], edge*.5 if kind != 'strip' else .06), m.inputs[1])
    k = t.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; t.links.new(m.outputs[0], k.inputs[0]); k.inputs[1].default_value = .9; k.inputs[2].default_value = .1
    t.links.new(k.outputs[0], em.inputs['Strength'])
def _light(name, c, aim, sx, sy, w, kind, scale):
    l = bpy.data.lights.new('studio.'+name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sx, sy; l.energy = w*scale; l.color = (1, .985, .965) if kind != 'rim' else (.97, .985, 1)
    l.spread = math.radians(120 if kind == 'soft' else 90); _soft_node(l, kind=kind)
    o = bpy.data.objects.new('studio.'+name, l); bpy.context.scene.collection.objects.link(o); o['studio'] = True; o.location = bl(c)
    d = bl(aim)-bl(c); o.rotation_euler = d.to_track_quat('-Z', 'Y' if abs(d.normalized().z) < .95 else 'X').to_euler(); o.visible_camera = False; return o
def _cove(style, transparent):
    """round floor of 30 m, curving up into a 6 m wall from 9 m out; only seen far away by the camera as an even tone"""
    S = STYLE[style]; prof = [(r, 0.) for r in np.linspace(.25, 9, 10)]+[(9+3*math.sin(a), 3*(1-math.cos(a))) for a in np.linspace(.1, math.pi/2, 10)]+[(12, 6.)]; n = 96; V, F = [], []
    for r, z in prof: V += [(r*math.cos(2*math.pi*k/n), r*math.sin(2*math.pi*k/n), z) for k in range(n)]
    for j in range(len(prof)-1): F += [(j*n+k, (j+1)*n+k, (j+1)*n+(k+1) % n, j*n+(k+1) % n) for k in range(n)]      # normals up/inwards
    V.append((0., 0., 0.)); F += [(len(V)-1, k, (k+1) % n) for k in range(n)]      # centre fan, no collapsed quads
    me = bpy.data.meshes.new('studio.cove'); me.from_pydata(V, [], F); me.validate(); me.shade_smooth(); o = bpy.data.objects.new('studio.cove', me); bpy.context.scene.collection.objects.link(o); o['studio'] = True
    if transparent: o.is_shadow_catcher = True; o.visible_glossy = True
    m = bpy.data.materials.new('studio.floor'); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    b.inputs['Base Color'].default_value = (S['floor'],)*3+(1,); b.inputs['Roughness'].default_value = .42 if style == 'light' else .55; b.inputs['Specular IOR Level'].default_value = .25 if style == 'light' else .2
    geo = N.new('ShaderNodeNewGeometry'); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(geo.outputs['Position'], ln.inputs[0])
    fade = N.new('ShaderNodeMapRange'); fade.interpolation_type = 'SMOOTHSTEP'; L.new(ln.outputs['Value'], fade.inputs['Value']); fade.inputs['From Min'].default_value = 2.6; fade.inputs['From Max'].default_value = 7.0
    lp = N.new('ShaderNodeLightPath'); f = N.new('ShaderNodeMath'); f.operation = 'MULTIPLY'; L.new(fade.outputs[0], f.inputs[0]); L.new(lp.outputs['Is Camera Ray'], f.inputs[1])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*S['far'], 1); em.inputs['Strength'].default_value = 1.
    far_dim = N.new('ShaderNodeBsdfDiffuse'); far_dim.inputs['Color'].default_value = (S['floor']*.8,)*3+(1,)
    g2 = N.new('ShaderNodeMath'); g2.operation = 'MULTIPLY'; L.new(fade.outputs[0], g2.inputs[0]); inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(lp.outputs['Is Camera Ray'], inv.inputs[1]); L.new(inv.outputs[0], g2.inputs[1])
    a = N.new('ShaderNodeMixShader'); L.new(g2.outputs[0], a.inputs[0]); L.new(b.outputs[0], a.inputs[1]); L.new(far_dim.outputs[0], a.inputs[2])
    c = N.new('ShaderNodeMixShader'); L.new(f.outputs[0], c.inputs[0]); L.new(a.outputs[0], c.inputs[1]); L.new(em.outputs[0], c.inputs[2]); L.new(c.outputs[0], out.inputs['Surface'])
    m.cycles.emission_sampling = 'NONE'                                  # the far tone is for camera rays only, never a light
    me.materials.append(m); return o
def _world(style):
    S = STYLE[style]; w = bpy.data.worlds.get('studio.world') or bpy.data.worlds.new('studio.world'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputWorld'); bg = t.nodes.new('ShaderNodeBackground'); t.links.new(bg.outputs[0], out.inputs[0]); bg.inputs['Strength'].default_value = S['hdri']
    f = next((p for p in HDRI if p.exists()), None)
    if f:
        env = t.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(str(f), check_existing=True); mp = t.nodes.new('ShaderNodeMapping'); tc = t.nodes.new('ShaderNodeTexCoord')
        mp.inputs['Rotation'].default_value = (0, 0, math.radians(110)); t.links.new(tc.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], env.inputs[0])
        sat = t.nodes.new('ShaderNodeHueSaturation'); sat.inputs['Saturation'].default_value = .35; t.links.new(env.outputs[0], sat.inputs['Color']); t.links.new(sat.outputs[0], bg.inputs['Color'])
    else: bg.inputs['Color'].default_value = (.5, .5, .52, 1)
    lp = t.nodes.new('ShaderNodeLightPath'); far = t.nodes.new('ShaderNodeBackground'); far.inputs['Color'].default_value = (*S['far'], 1); mx = t.nodes.new('ShaderNodeMixShader')
    t.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); t.links.new(bg.outputs[0], mx.inputs[1]); t.links.new(far.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], out.inputs[0])   # the camera never sees the HDRI
    return w
POWER = .1         # global light scale (calibrated: light cove about sRGB 205 next to the bike)
def setup(style='light', transparent=False):
    """lights, cove, world and colour management. Removes an earlier studio. Returns the scene."""
    s = bpy.context.scene; S = STYLE[style]; _clear(); s.render.engine = 'CYCLES'
    for n, c, aim, sx, sy, w, kind in LIGHTS: _light(n, c, aim, sx, sy, w, kind, POWER*(S['rim'] if kind == 'rim' else S['key']))
    fill = _light('fill_cam', (0, 1500, 6000), (0, 550, 0), 2.5, 2.0, 140, 'soft', POWER*S['key']); fill['follow'] = True
    _cove(style, transparent); _world(style)
    s.render.film_transparent = transparent; s.cycles.film_transparent_glass = False
    v = s.view_settings; v.view_transform = 'AgX'; v.look = S['look']; v.exposure = S['exposure']; v.gamma = 1; s.display_settings.display_device = 'sRGB'
    c = s.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 12, 4, 6, 10, 16; c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 8.; c.sample_clamp_direct = 0.; c.blur_glossy = .5; c.use_light_tree = False; c.light_sampling_threshold = .01     # light tree: stack overflow with some meshes in 5.3.1; 12 area lights do not need it
    s.render.use_persistent_data = True; s.render.filter_size = 1.2; return s
# -- cameras ------------------------------------------------------------------------------------------------------------
HULL = ([(x+r*math.cos(a), y+r*math.sin(a), z) for x, y, r in ((715, 300, 300), (-715, 315, 315)) for z in (-95, 95) for a in np.linspace(0, 2*math.pi, 16, endpoint=False)]
        +[(-1045, 650, s*70) for s in (-1, 1)]+[(-1020, 420, s*100) for s in (-1, 1)]+[(230, 1290, s*440) for s in (-1, 1)]+[(310, 1010, s*410) for s in (-1, 1)]
        +[(680, 900, s*140) for s in (-1, 1)]+[(-580, 830, s*170) for s in (-1, 1)]+[(0, 120, 0), (80, 1050, 0)])
# full views: azimuth from the front towards the rider's right, elevation, focal length (mm, 36 mm film)
FULL = dict(front_left=(-38, 9, 85), front_right=(38, 9, 85), rear_left=(-142, 10, 85), rear_right=(142, 10, 85), side_right=(90, 4, 100), side_left=(-90, 4, 100),
            front=(0, 6, 120), rear=(180, 8, 120))
# details: eye, target (bike mm), focal length, f-stop (None = no depth of field)
DETAIL = dict(cockpit=((-950, 1620, -120), (330, 1000, 0), 85, 8.), engine=((350, 640, 2350), (60, 470, 120), 100, 11.), exhaust=((1250, 520, 1650), (120, 240, 70), 100, 11.),
              tank=((1300, 1750, -1450), (-30, 930, 0), 100, 11.), front_brake=((1500, 520, 1300), (715, 300, 120), 120, 8.), rear_drive=((-250, 620, -1850), (-700, 330, -100), 100, 8.))
VIEWS = list(FULL)+list(DETAIL)
def _points():
    """bounding-box corners of the visible bike, or the nominal hull before a model exists"""
    P = []; bpy.context.view_layer.update()                # freshly appended collections report invisible until updated
    for o in bpy.context.scene.objects:
        if o.type == 'MESH' and not o.get('studio') and o.visible_get() and not o.hide_render: P += [o.matrix_world@Vector(c) for c in o.bound_box]
    return P if len(P) > 50 else [bl(p) for p in HULL]
def _look(cam, eye, target):
    cam.location = eye; cam.rotation_euler = (target-eye).to_track_quat('-Z', 'Y').to_euler()
def _fit(cam, az, el, lens, w, h, margin=.05):
    """distance and aim so that the bike fills the frame with `margin` on the tighter side (pure math, no depsgraph)"""
    P = np.array([tuple(p) for p in _points()]); T = (P.min(0)+P.max(0))/2; a, e = math.radians(az), math.radians(el)
    d = np.array([math.cos(e)*math.cos(a), -math.cos(e)*math.sin(a), math.sin(e)]); f = -d; r = np.cross(f, (0, 0, 1.)); r /= np.linalg.norm(r); u = np.cross(r, f); fx = 18/lens; fy = fx*h/w
    def proj(T, D): q = P-(T+d*D); z = q@f; return z, q@r/z/fx, q@u/z/fy
    def dist(T):
        lo, hi = .3, 60.
        for _ in range(48):                      # bisection on the distance
            D = (lo+hi)/2; z, x, y = proj(T, D)
            if (z > .05).all() and max(np.abs(x).max(), np.abs(y).max()) <= 1-margin: hi = D
            else: lo = D
        return hi
    for _ in range(6):                           # centre the projected extent, then refit
        D = dist(T); z, x, y = proj(T, D); zc = np.median(z); T = T+(r*(x.max()+x.min())/2*fx+u*(y.max()+y.min())/2*fy)*zc
    D = dist(T); _look(cam, Vector(T+d*D), Vector(T)); return D
def camera(view, w=1920, h=1080, dof=None):
    """place (or create) the scene camera for a preset; also aims the fill light from behind the camera"""
    s = bpy.context.scene; cam = s.camera
    if cam is None or not cam.get('studio'):
        cam = bpy.data.objects.new('studio.camera', bpy.data.cameras.new('studio.camera')); s.collection.objects.link(cam); cam['studio'] = True; s.camera = cam
    c = cam.data; c.sensor_width = 36; c.sensor_fit = 'HORIZONTAL'; c.clip_start = .05; c.clip_end = 60; s.render.resolution_x, s.render.resolution_y = w, h
    if view in FULL:
        az, el, lens = FULL[view]; c.lens = lens; _fit(cam, az, el, lens, w, h); c.dof.use_dof = bool(dof); target = None
    else:
        eye, tg, lens, fs = DETAIL[view]; c.lens = lens; _look(cam, bl(eye), bl(tg)); c.dof.use_dof = (dof if dof is not None else fs) is not None
        if c.dof.use_dof: c.dof.focus_distance = (bl(tg)-bl(eye)).length; c.dof.aperture_fstop = dof or fs; c.dof.aperture_blades = 7
    for o in s.objects:
        if o.get('follow'):         # fill from behind the camera, raised, aimed at the bike centre
            fwd = cam.matrix_world.to_3x3()@Vector((0, 0, -1)); p = cam.location-fwd*1.5+Vector((0, 0, 1.2)); o.location = p; _look(o, p, bl((0, 550, 0)))
    return cam
