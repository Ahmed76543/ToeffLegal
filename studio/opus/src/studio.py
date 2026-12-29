"""Automotive studio for Cycles, rebuilt from the light measured in Yamaha's own 360-degree frames (refcal/envmap.py):
a black room with a few very bright softboxes that are fixed to the bike. The bike is rendered on a transparent film with a
shadow catcher, the background is composed afterwards (composite), so it is exactly white or an even neutral grey and never
shows a horizon, a hot spot or a tone that changes between the views of a turntable series.

    import studio; studio.setup('white'); cam = studio.camera('front_right', 1920, 1080); ...; rgb = studio.composite(rgba, 'white')

Bike frame (mm): x forward, y up, z rider's right; Blender: (x, -z, y)/1000. Directions: azimuth 0 = front, 90 = side (both
sides are lit alike), 180 = rear; elevation above the horizon, seen from the bike centre.
"""
import bpy, math
import numpy as np
from mathutils import Vector
def bl(p): return Vector((p[0]/1000, -p[2]/1000, p[1]/1000))
CENTRE = np.array([0., 600., 0.])
# name: azimuth, elevation (deg), angular width, height (deg), radiance (1 = display white on a perfect mirror), distance m, mirrored
# 22.12.2026 evening: strengths and extent from inverse lighting (refcal/lightfit.py, lightsolve.py --spread): one light group per box in 11 frames, 112'742 pixels
# of 11 materials; the overhead light runs as one band from 44 degrees in front over the zenith down to 40 degrees behind (error of the brightness spread 6.0 -> 4.6 L*)
RIG = [
    ('front_top',   0, 56, 46, 24, 3.9, 3.0, False),    # front end of the band: shoulders of the cowl, beak of the fender, front of the tank
    ('top',         0, 86, 46, 44, 4.3, 2.6, False),    # overhead box
    ('rear_top',  180, 58, 56, 38, 2.9, 3.0, False),    # rear end of the band: tank and tail from behind
    ('front_low',   0,  6, 22, 28, 1.0, 3.4, False),    # straight ahead, weak: mirror map of the paint (refcal/envmap.py) gives a sixth of the overhead light here
    ('rear_q',    138, 26, 54, 22, 3.1, 3.2, True),     # rear quarter: tank flank and tail
    ('rear_low',  122, -1, 56, 14, 1.3, 3.2, True),     # its low part: lights the side blades of the fender and the radiator shrouds (frame 32)
    ('side',       90, 45, 60, 36, 0.6, 3.2, True),     # wide weak side light: opens frame, engine and covers
    ('side_q',    112, 18, 18, 16, 5.0, 3.2, True),     # small strong panel behind the middle: glints on tank flank, frame and bare metal
    ('strip',      58, 22, 30,  8, 0.7, 3.2, True),     # low strip: line on chrome, fork and tank flank
    ('strip_v',    88, 22, 10, 18, 1.9, 3.2, True),     # its upright end, the hook in the clear coat
]
#            ambient radiance, floor albedo seen by the bike, exposure EV, scale of the rig, extra sky glow, diffuse = ambient seen by matt surfaces (opens the black plastics
# without veiling gloss black), floorlight = light on the floor only (softens the ground shadow)
STYLE = dict(white=dict(ambient=.12, fill=.26, diffuse=1.35, floor=.16, exposure=0., key=1., floorlight=1.7), grey=dict(ambient=.12, fill=.26, diffuse=1.35, floor=.16, exposure=0., key=1., floorlight=1.2), dark=dict(ambient=.04, fill=.10, diffuse=.14, floor=.03, exposure=0., key=.8, floorlight=.3))
VIEW = 'Khronos PBR Neutral'                            # product view transform: keeps the paint colours, rolls off only the highlights
def _clear():
    for o in [o for o in bpy.data.objects if o.get('studio')]: bpy.data.objects.remove(o, do_unlink=True)
def _soft_node(l, edge=.12):
    """emission falling off towards the rim like a diffusion panel"""
    l.use_nodes = True; t = l.node_tree; em = next(n for n in t.nodes if n.type == 'EMISSION'); geo = t.nodes.new('ShaderNodeTexCoord'); sep = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(geo.outputs['UV'], sep.inputs[0])
    def rim(o):
        a = t.nodes.new('ShaderNodeMath'); a.operation = 'PINGPONG'; t.links.new(o, a.inputs[0]); a.inputs[1].default_value = .5      # 0 at the rim, .5 in the middle
        s = t.nodes.new('ShaderNodeMapRange'); s.interpolation_type = 'SMOOTHSTEP'; t.links.new(a.outputs[0], s.inputs['Value']); s.inputs['From Min'].default_value = 0; s.inputs['From Max'].default_value = edge; return s.outputs[0]
    m = t.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; t.links.new(rim(sep.outputs['X']), m.inputs[0]); t.links.new(rim(sep.outputs['Y']), m.inputs[1]); t.links.new(m.outputs[0], em.inputs['Strength'])
def _box(name, az, el, w, h, radiance, dist, edge=.12):
    a, e = math.radians(az), math.radians(el); d = np.array([math.cos(e)*math.cos(a), math.sin(e), math.cos(e)*math.sin(a)]); l = bpy.data.lights.new('studio.'+name, 'AREA'); l.shape = 'RECTANGLE'
    l.size, l.size_y = 2*dist*math.tan(math.radians(w/2)), 2*dist*math.tan(math.radians(h/2)); l.energy = radiance*math.pi*l.size*l.size_y; _soft_node(l, edge)      # radiance = W / (pi * area)
    o = bpy.data.objects.new('studio.'+name, l); bpy.context.scene.collection.objects.link(o); o['studio'] = True; c = bl(CENTRE+d*dist*1000); o.location = c; o.rotation_euler = (bl(CENTRE)-c).to_track_quat('-Z', 'X' if el > 80 else 'Y').to_euler(); o.visible_camera = False; return o
def _floor(albedo):
    me = bpy.data.meshes.new('studio.floor'); r = 8; me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('studio.floor', me); bpy.context.scene.collection.objects.link(o); o['studio'] = True; o.is_shadow_catcher = True
    m = bpy.data.materials.new('studio.floor'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (albedo,)*3+(1,); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = 0; me.materials.append(m); return o
def _floorlight(k):
    """unblocked overhead light that reaches only the floor (light linking): the shadow keeps its shape but gets lighter"""
    if not k: return
    o = _box('floorlight', 0, 90, 40, 40, 7.*k, 3.0, .3); D = bpy.data
    for n in ('studio.receivers', 'studio.blockers'):
        if n not in D.collections: D.collections.new(n)
    r = D.collections['studio.receivers']; [r.objects.unlink(q) for q in list(r.objects)]; r.objects.link(D.objects['studio.floor']); o.light_linking.receiver_collection = r; o.light_linking.blocker_collection = r
FLOOR_CARD = dict(centre=(-140, -40), half=(430, 235), radiance=(1.85, 1.83, 1.68))       # bright floor under the bike as the press frames show it in the bare metal (envmap, 22.12.2026)
def _floorcard(k=1.):
    """lit patch of the white floor, seen only in reflections: opens the undersides of exhaust, engine and tail"""
    (cx, cz), (a, b) = FLOOR_CARD['centre'], FLOOR_CARD['half']; me = bpy.data.meshes.new('studio.floorcard'); me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('studio.floorcard', me)
    bpy.context.scene.collection.objects.link(o); o.location = bl((cx, 3, cz)); o.scale = (a/1000, b/1000, 1); m = bpy.data.materials.new('studio.floorcard'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = t.nodes.new
    out, em, tr, mix, tc, ln, mr = n('ShaderNodeOutputMaterial'), n('ShaderNodeEmission'), n('ShaderNodeBsdfTransparent'), n('ShaderNodeMixShader'), n('ShaderNodeTexCoord'), n('ShaderNodeVectorMath'), n('ShaderNodeMapRange'); L = t.links.new
    ln.operation = 'LENGTH'; mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = 1.; mr.inputs['From Max'].default_value = .45; em.inputs['Color'].default_value = (*[v*k for v in FLOOR_CARD['radiance']], 1)
    L(tc.outputs['Object'], ln.inputs[0]); L(ln.outputs['Value'], mr.inputs['Value']); L(mr.outputs['Result'], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs['Surface'])
    m.cycles.emission_sampling = 'NONE'; me.materials.append(m); o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = o.visible_volume_scatter = False
def _world(ambient, fill, diffuse):
    """dim room: ambient everywhere, a wide weak glow from the sides so that black parts keep their relief"""
    w = bpy.data.worlds.get('studio.world') or bpy.data.worlds.new('studio.world'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N, L = t.nodes, t.links
    out = N.new('ShaderNodeOutputWorld'); bg = N.new('ShaderNodeBackground'); L.new(bg.outputs[0], out.inputs[0]); tc = N.new('ShaderNodeTexCoord'); xyz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], xyz.inputs[0])
    up = N.new('ShaderNodeMapRange'); up.interpolation_type = 'SMOOTHSTEP'; L.new(xyz.outputs['Z'], up.inputs['Value']); up.inputs['From Min'].default_value = -.1; up.inputs['From Max'].default_value = .75; up.inputs['To Min'].default_value = ambient; up.inputs['To Max'].default_value = ambient+fill
    bg.inputs['Color'].default_value = (1, 1, 1, 1)
    lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMix'); mx.data_type = 'FLOAT'; L.new(lp.outputs['Is Diffuse Ray'], mx.inputs[0]); L.new(up.outputs[0], mx.inputs[2]); mx.inputs[3].default_value = diffuse; L.new(mx.outputs[0], bg.inputs['Strength']); return w
CLEAR = {'lens', 'stop', 'smoke'}
def _clear_covers():
    """clear covers let the light through to what is behind them; without caustics Cycles would put it in full shadow (running light, projector, indicators, tail light)"""
    for o in bpy.context.scene.objects:
        if o.type == 'MESH' and not o.get('studio') and o.data.materials and all(m and m.name in CLEAR for m in o.data.materials): o.visible_shadow = False
def setup(style='white', transparent=True):
    """lights, shadow catcher, world and colour management. Removes an earlier studio. Returns the scene."""
    _clear_covers()
    s = bpy.context.scene; S = STYLE[style]; _clear(); s.render.engine = 'CYCLES'
    for n, az, el, w, h, L, d, both in RIG:
        for sg in ((1, -1) if both else (1,)): _box(n+('_r' if sg > 0 else '_l') if both else n, sg*az, el, w, h, L*S['key'], d, dict(top=.12, side=.45).get(n, .1))
    _floor(S['floor']); _floorlight(S['floorlight']); _floorcard(S.get('floorcard', 1.)); _world(S['ambient'], S['fill'], S['diffuse']); s.render.film_transparent = True; s.cycles.film_transparent_glass = True; s.cycles.film_transparent_roughness = .1
    v = s.view_settings; v.view_transform = VIEW; v.look = 'None'; v.exposure = S['exposure']; v.gamma = 1; s.display_settings.display_device = 'sRGB'
    c = s.cycles; c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 12, 4, 6, 10, 16; c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 6.; c.sample_clamp_direct = 0.; c.blur_glossy = .3; c.use_light_tree = False; c.light_sampling_threshold = .01     # light tree: stack overflow with some meshes in 5.3.1; 9 area lights do not need it
    s.render.use_persistent_data = True; s.render.filter_size = 1.2; return s
def background(style, w, h):
    """display-referred background, h x w x 3: pure white, or an even neutral grey, a touch lighter behind the bike"""
    if style == 'white': return np.ones((h, w, 3), np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.sqrt(((x/w-.5)/.62)**2+((y/h-.46)/.70)**2); t = np.clip(d, 0, 1); t = t*t*(3-2*t); hi, lo = ((.865, .870, .878), (.690, .697, .708)) if style == 'grey' else ((.165, .170, .180), (.045, .047, .052))
    return (np.array(hi)*(1-t[..., None])+np.array(lo)*t[..., None]).astype(np.float32)
def shadow(rgba):
    """ground shadow as light and tight as in the press frames: only pixels of the shadow catcher (pure black, not opaque) get less alpha, the bike stays untouched"""
    a = np.clip(rgba[..., 3:4], 0, 1); k = np.clip(1.6-rgba[..., :3].max(-1, keepdims=True)/.006, 0, 1); return np.concatenate([rgba[..., :3], a+k*(np.where(a < .97, .75*a**3, a)-a)], -1)
def composite(rgba, style):
    """straight-alpha render (display values 0..1) over the background of the style; half a grey level of noise against banding"""
    h, w = rgba.shape[:2]; q = shadow(rgba) if style != 'dark' else rgba; a = np.clip(q[..., 3:4], 0, 1); out = q[..., :3]*a+background(style, w, h)*(1-a)
    if style != 'white': out = out+(np.random.default_rng(7).random((h, w, 1), dtype=np.float32)-.5)/255
    return np.clip(out, 0, 1)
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
    return cam
