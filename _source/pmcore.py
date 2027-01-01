"""Port Meridian - shared modelling core (Blender 5.3, headless).
Units: metres. Z up, the front of every asset faces -Y. Origin on the ground, centred."""
import bpy, bmesh, math, os, json, random, time
import numpy as np
from mathutils import Vector, Matrix, Euler, noise as mnoise

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(SRC)
R = random.Random(7)

# ------------------------------------------------------------------ leave 20% of the machine free
def limit_cpu(share=.8):
    """Pin this process to 80% of the logical processors at below-normal priority (all lanes share the same ones)."""
    if os.name != 'nt': return
    import ctypes
    k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; h = ctypes.c_void_p(k.GetCurrentProcess())
    k.SetProcessAffinityMask(h, ctypes.c_size_t((1 << max(1, int(os.cpu_count()*share)))-1)); k.SetPriorityClass(h, 0x4000)
limit_cpu()
class gpu_share:
    """One GPU job at a time across all processes, followed by a rest: the GPU is busy at most ~70% of the time."""
    def __enter__(s):
        import msvcrt, tempfile
        s.f = open(os.path.join(tempfile.gettempdir(), 'pm_gpu.lock'), 'a+b')
        while True:
            try: s.f.seek(0); msvcrt.locking(s.f.fileno(), msvcrt.LK_NBLCK, 1); break
            except OSError: time.sleep(.05)
        try: busy = open(os.environ['PM_GAME']).read().startswith('JUEGO')      # a game is open: leave the graphics card to it
        except (KeyError, OSError): busy = False
        bpy.context.scene.cycles.device = 'CPU' if busy else 'GPU'; s.t = time.time(); s.busy = busy
    def __exit__(s, *a):
        import msvcrt
        time.sleep(0 if s.busy else min(20, (time.time()-s.t)*.43)); s.f.seek(0); msvcrt.locking(s.f.fileno(), msvcrt.LK_UNLCK, 1); s.f.close()

# ------------------------------------------------------------------ scene
LIVE = 'PM_Taller'
def live_reset():
    """In an open Blender (MCP) only the workshop scene is emptied; the user's scenes are never touched."""
    s = bpy.data.scenes.get(LIVE) or bpy.data.scenes.new(LIVE); bpy.context.window.scene = s
    if bpy.context.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    for o in list(s.collection.all_objects):
        if len(o.users_scene) == 1: d = o.data; bpy.data.objects.remove(o); (bpy.data.meshes.remove(d) if isinstance(d, bpy.types.Mesh) and not d.users else None)
    return s
def reset():
    if bpy.app.background: bpy.ops.wm.read_factory_settings(use_empty=True)
    else: live_reset()
    s = bpy.context.scene
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'HIP'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'HIP' and 'RX' in d.name
    s.render.engine = 'CYCLES'
    s.cycles.device = 'GPU'
    if not bpy.app.background: bpy.context.preferences.is_dirty = False      # the GPU choice is for this session, not for the user's saved settings
    s.cycles.use_denoising = False
    s.unit_settings.system = 'METRIC'
    MATS.clear(); PARTS.clear(); CFG['k'] = 1.0

# ------------------------------------------------------------------ node DSL
class NT:
    def __init__(s, tree): s.t = tree; s.n = tree.nodes; s.l = tree.links
    def node(s, typ, inp=None, **props):
        n = s.n.new(typ)
        for k, v in props.items(): setattr(n, k, v)
        for k, v in (inp or {}).items(): s.put(n.inputs[k], v)
        return n
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.l.new(v, sock)
        else:
            if hasattr(sock.default_value, '__len__') and not hasattr(v, '__len__'): v = [v]*len(sock.default_value)
            if hasattr(v, '__len__') and len(v) == 3 and len(sock.default_value) == 4: v = (*v, 1)
            sock.default_value = v
    def math(s, op, a, b=0.0, clamp=False):
        n = s.node('ShaderNodeMath', operation=op, use_clamp=clamp); s.put(n.inputs[0], a); s.put(n.inputs[1], b); return n.outputs[0]
    def mul(s, a, b): return s.math('MULTIPLY', a, b)
    def add(s, a, b): return s.math('ADD', a, b)
    def ramp(s, v, lo, hi, a=0.0, b=1.0):
        n = s.node('ShaderNodeMapRange', {'Value': v, 'From Min': lo, 'From Max': hi, 'To Min': a, 'To Max': b}, clamp=True); return n.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.node('ShaderNodeMix', data_type='RGBA', blend_type=mode, clamp_factor=True)
        s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def mixf(s, f, a, b):
        n = s.node('ShaderNodeMix', data_type='FLOAT', clamp_factor=True)
        s.put(n.inputs[0], f); s.put(n.inputs[2], a); s.put(n.inputs[3], b); return n.outputs[0]
    def noise(s, vec, scale, detail=6, rough=.55, dist=0):
        return s.node('ShaderNodeTexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}).outputs[0]
    def voro(s, vec, scale, feature='F1', rand=1.0):
        return s.node('ShaderNodeTexVoronoi', {'Vector': vec, 'Scale': scale, 'Randomness': rand}, feature=feature)
    def scale(s, vec, sc):
        n = s.node('ShaderNodeMapping'); s.put(n.inputs['Vector'], vec); s.put(n.inputs['Scale'], sc); return n.outputs[0]

def srgb(h):
    if not isinstance(h, str): return tuple(h)
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)

MATS = {}
CFG = {'k': 1.0}   # detail scale: <1 for hand-held items
PARTS = {}
def mat(key, pattern='noise', a='#808080', b='#606060', scale=3.0, rough=(.6, .85), metal=0.0, bump=.4, bdist=.01,
        edge=None, edge_w=.012, edge_metal=None, edge_amt=.8, dirt='#4a3d2e', dirt_amt=.5, ground=.0,
        rust=None, rust_amt=0.0, emit=None, emit_s=0.0, isl=.12, extra=None):
    """Weathered procedural PBR material. 'lp' is the per-part local coordinate (X = long axis)."""
    if key in MATS: return MATS[key]
    edge_w = edge_w*CFG['k']; dk = CFG['k']; ground = ground if dk >= 1 else 0
    m = bpy.data.materials.new(key); m.use_nodes = True
    N = NT(m.node_tree); N.n.clear()
    lp = N.node('ShaderNodeAttribute', attribute_name='lp').outputs['Vector']
    geo = N.node('ShaderNodeNewGeometry'); pos = geo.outputs['Position']; rnd = geo.outputs['Random Per Island']
    A, B = srgb(a), srgb(b)
    big = N.noise(pos, 1.1, 5); med = N.noise(lp, scale*3, 8, .62)
    fine = N.noise(lp, scale*28, 5, .6)
    h = fine; f = med
    if pattern == 'grain':
        g = N.noise(N.scale(lp, (1.2, 16, 16)), scale, 9, .65, .35)
        g2 = N.noise(N.scale(lp, (2.5, 90, 90)), scale, 4, .6)
        f = N.ramp(N.add(N.mul(g, .75), N.mul(g2, .3)), .3, .75); h = N.add(N.mul(g, .6), N.mul(g2, .6))
    elif pattern == 'brushed':
        g = N.noise(N.scale(lp, (2, 60, 60)), scale, 5, .6); f = N.add(N.mul(med, .7), N.mul(g, .3)); h = N.add(N.mul(g, .25), N.mul(med, .6))
    elif pattern == 'hammered':
        v = N.voro(lp, scale*9, 'SMOOTH_F1').outputs[0]; h = N.add(N.mul(v, .8), N.mul(fine, .25))
    elif pattern == 'stone':
        v = N.voro(lp, scale*1.6, 'DISTANCE_TO_EDGE').outputs[0]; crack = N.ramp(v, 0, .035)
        m2 = N.noise(lp, scale*1.2, 12, .68, .6)
        crack = N.mixf(N.ramp(m2, .5, .62), 1.0, crack)
        h = N.add(N.mul(m2, 1.2), N.add(N.mul(crack, .35), N.mul(fine, .22))); f = N.ramp(m2, .32, .68)
    elif pattern == 'leather':
        v = N.voro(lp, scale*22, 'DISTANCE_TO_EDGE').outputs[0]; c = N.ramp(v, 0, .16)
        h = N.add(N.mul(c, .45), N.mul(med, .7)); f = N.ramp(med, .12, .88)
    elif pattern == 'weave':
        w1 = N.node('ShaderNodeTexWave', {'Vector': lp, 'Scale': scale*30, 'Distortion': .6, 'Detail': 1}, bands_direction='X').outputs[1]
        w2 = N.node('ShaderNodeTexWave', {'Vector': lp, 'Scale': scale*30, 'Distortion': .6, 'Detail': 1}, bands_direction='DIAGONAL').outputs[1]
        h = N.add(N.mul(N.math('MAXIMUM', w1, w2), .4), N.mul(med, .5)); sl = N.noise(N.scale(lp, (1.5, 70, 70)), scale, 4, .6); f = N.add(N.mul(N.math('MAXIMUM', w1, w2), .30), N.add(N.mul(sl, .45), N.mul(med, .28)))      # thread and slub, not clouds
    elif pattern == 'scales':
        v = N.voro(N.scale(lp, (1, 1, .8)), scale*14, 'F1', .75); d = v.outputs[0]
        e = N.voro(N.scale(lp, (1, 1, .8)), scale*14, 'DISTANCE_TO_EDGE', .75).outputs[0]
        h = N.add(N.ramp(e, 0, .2), N.mul(N.math('SUBTRACT', 1.0, d), .5)); f = N.add(N.mul(med, .7), N.mul(N.ramp(e, 0, .15), .35))
    elif pattern == 'fur':
        g = N.noise(N.scale(lp, (3, 26, 26)), scale*2, 8, .7, .8); h = N.mul(g, 1.4); f = N.ramp(g, .3, .7)
    elif pattern == 'panel':
        def ln(sc, w, off):
            bk = N.node('ShaderNodeTexBrick', {'Vector': N.scale(lp, (scale*sc,)*3), 'Scale': 1., 'Mortar Size': w, 'Mortar Smooth': .3, 'Brick Width': 1.7, 'Row Height': .8}, offset=off, squash=1.)
            return bk.outputs[1] if len(bk.outputs) > 1 else bk.outputs[0]
        g1 = ln(1, .014, .37); h = N.add(N.mul(fine, .06), N.mul(g1, -1.)); f = N.add(N.ramp(med, .02, .98), N.mul(g1, -.9))
    elif pattern == 'carbon':
        ck = N.node('ShaderNodeTexChecker', {'Vector': N.scale(lp, (scale*40,)*3), 'Scale': 1.}).outputs[1]; h = N.mul(ck, .35); f = N.add(N.mul(ck, .5), N.mul(med, .5))
    elif pattern == 'smooth':
        h = N.mul(fine, .3); f = N.ramp(med, .3, .7)
    col = N.mix(f, B, A)
    # value variation per part + large scale tint
    col = N.mix(1.0, col, N.node('ShaderNodeCombineColor', {0: (vv := N.ramp(N.add(N.mul(rnd, .6), N.mul(big, .4)), .1, .9, 1-isl*1.6, 1+isl)), 1: vv, 2: vv}).outputs[0], 'MULTIPLY')
    ro = N.ramp(N.add(N.mul(med, .6), N.mul(fine, .4)), .3, .7, rough[0], rough[1]); me = metal
    if rust:
        rn = N.noise(pos, 3.2, 10, .7); rf = N.ramp(rn, .72-rust_amt*.45, .80-rust_amt*.42)
        rc = N.mix(N.noise(lp, 40, 6), srgb(rust), tuple(x*.35 for x in srgb(rust)))
        col = N.mix(rf, col, rc); ro = N.mixf(rf, ro, .92); me = N.mixf(rf, me, .0); h = N.add(h, N.mul(rf, .35))
    if edge:
        bv = N.node('ShaderNodeBevel', {'Radius': edge_w}, samples=6).outputs[0]
        dt = N.node('ShaderNodeVectorMath', {0: bv, 1: geo.outputs['Normal']}, operation='DOT_PRODUCT').outputs['Value']
        # keep convex edges only
        cav = N.node('ShaderNodeAmbientOcclusion', {'Distance': edge_w*2.5}, samples=6, only_local=False).outputs['AO']
        ed = N.mul(N.ramp(dt, .985, .86), N.ramp(cav, .55, .85))
        ed = N.mul(N.ramp(N.add(ed, N.mul(N.math('SUBTRACT', N.noise(pos, 14/dk, 9, .75), .5), 2.6)), .5, .85), edge_amt)
        col = N.mix(ed, col, srgb(edge)); ro = N.mixf(ed, ro, .42 if (edge_metal or metal) else .8)
        if edge_metal is not None: me = N.mixf(ed, me, edge_metal)
    if dirt_amt:
        ao = N.node('ShaderNodeAmbientOcclusion', {'Distance': .22*dk}, samples=8).outputs['AO']
        df = N.mul(N.ramp(N.add(ao, N.mul(N.math('SUBTRACT', N.noise(pos, 7/dk, 8, .65), .5), .7)), .85, .3), dirt_amt)
        if ground:
            z = N.node('ShaderNodeSeparateXYZ', {0: pos}).outputs[2]
            gz = N.ramp(N.add(z, N.mul(N.math('SUBTRACT', N.noise(pos, 3, 7), .5), ground*1.5)), ground, 0)
            df = N.math('MAXIMUM', df, N.mul(gz, .75))
        col = N.mix(df, col, srgb(dirt)); ro = N.mixf(df, ro, .95); me = N.mixf(df, me, 0.0)
    if extra: col, ro, me, h = extra(N, dict(lp=lp, pos=pos, rnd=rnd, med=med, fine=fine, geo=geo), col, ro, me, h)
    nrm = N.node('ShaderNodeBump', {'Strength': bump, 'Distance': bdist, 'Height': h}).outputs[0]
    bs = N.node('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': ro, 'Metallic': me, 'Normal': nrm})
    if emit:
        bs.inputs['Emission Color'].default_value = (*srgb(emit), 1); bs.inputs['Emission Strength'].default_value = emit_s
        m['emit'] = [*srgb(emit)]; m['emit_s'] = emit_s
    out = N.node('ShaderNodeOutputMaterial', {0: bs.outputs[0]}); out.name = 'OUT'; bs.name = 'BSDF'
    MATS[key] = m; return m

def rust_nodes(N, pos, amt, col, ro, me, h, k=1.):
    """Layered corrosion. amt 0..1 (0 = none, .5 = flaking paint, 1 = solid rust); frequencies are for ~1 m objects, k scales them."""
    n = N.noise(pos, 7/k, 12, .72); f = N.noise(pos, 55/k, 9, .72); st = N.noise(N.scale(pos, (34/k, 34/k, 4/k)), 1., 7, .65); ao = N.node('ShaderNodeAmbientOcclusion', {'Distance': .05*k}, samples=6).outputs['AO']
    v = N.add(N.add(N.mul(n, .5), N.mul(st, .28)), N.add(N.mul(f, .22), N.mul(N.math('SUBTRACT', 1., ao), .16))); v = N.add(v, N.mul(N.math('SUBTRACT', amt, .5), .62)); on = N.ramp(amt, .02, .06); rf = N.mul(N.ramp(v, .490, .525), on); halo = N.mul(N.ramp(v, .45, .50), on)
    rc = N.mix(N.ramp(f, .36, .56), (.026, .013, .009), (.105, .041, .019)); rc = N.mix(N.mul(N.ramp(N.noise(pos, 19/k, 10, .75), .55, .70), .75), rc, (.235, .088, .030)); rc = N.mix(N.mul(N.ramp(N.noise(pos, 130/k, 5, .7), .62, .74), .35), rc, (.36, .17, .07)); rc = N.mix(.30, rc, col)
    col = N.mix(N.mul(halo, .55), col, (.105, .046, .022)); col = N.mix(rf, col, rc); return col, N.mixf(rf, ro, .90), N.mixf(rf, me, .12), N.add(N.mul(h, .5), N.add(N.mul(rf, .5), N.mul(N.mul(f, rf), 1.1)))
def scrap_mat(key, a, b, amt, metal=.1, rough=(.5, .7), **k):
    d = CFG['k']; fn = lambda N, c, col, ro, me, h: rust_nodes(N, c['pos'], amt, col, ro, me, h, max(d, .12))
    return mat(key, **{**dict(pattern='noise', a=a, b=b, rough=rough, metal=metal, bump=.55, bdist=.007*max(d, .12), edge='#8f8378', edge_metal=1., edge_amt=.45, dirt='#2f2018', dirt_amt=.55, isl=.2, extra=fn), **k})
SCRAP = dict(s_rust=('#80482a', '#54301f', 1.0, .25, (.75, .92)), s_iron=('#5d5a57', '#3b3937', .56, .9, (.42, .62)), s_teal=('#3f8078', '#2c5e58', .53), s_cream=('#b3a68a', '#8d8068', .53), s_mustard=('#b9812a', '#8a5c1a', .54), s_steel=('#9b9a97', '#6d6c6a', .44, 1., (.3, .5)), s_copper=('#a8623c', '#70402a', .36, 1., (.35, .55)), s_weld=('#7a726c', '#4c4643', .42, .9, (.35, .55)))
# ------------------------------------------------------------------ palette
def pal(k):
    if CFG.get('swap'): k = R.choice(CFG['swap'].get(k, [k]))
    if k in MATS: return MATS[k]
    if k in SCRAP: return scrap_mat(k, *SCRAP[k])
    P = {
     'white':   dict(pattern='panel', a='#d3d2cc', b='#a9a9a4', scale=2.2, rough=(.36, .56), bump=.35, bdist=.004, edge='#7c8086', edge_metal=1., rust='#6f5a48', rust_amt=.05, ground=.35, dirt='#6a5b48', dirt_amt=.55),
     'graphite':dict(pattern='panel', a='#3a3e44', b='#24272b', scale=2.2, rough=(.38, .58), metal=.6, bump=.35, bdist=.004, edge='#9aa0a8', edge_metal=1., ground=.3, dirt='#5b4c3b', dirt_amt=.45),
     'black':   dict(pattern='smooth', a='#1c1d20', b='#111214', rough=(.42, .65), bump=.12, bdist=.002, edge='#5c6066', edge_metal=.6, edge_amt=.6, dirt='#4a4034', dirt_amt=.4),
     'blue':    dict(pattern='panel', a='#285a7c', b='#1a4059', scale=2.2, rough=(.35, .55), bump=.3, bdist=.004, edge='#8b9096', edge_metal=1., rust='#6f5a48', rust_amt=.06, ground=.3, dirt='#5f5140'),
     'orange':  dict(pattern='panel', a='#d0661c', b='#a34a10', scale=2.2, rough=(.38, .58), bump=.3, bdist=.004, edge='#8b9096', edge_metal=1., ground=.3, dirt='#4b3a2a'),
     'crimson': dict(pattern='panel', a='#8c1f1a', b='#5e120f', scale=2.2, rough=(.36, .56), bump=.3, bdist=.004, edge='#9a8f88', edge_metal=1., ground=.3, dirt='#2f2019'),
     'basalt':  dict(pattern='panel', a='#6d5a4c', b='#46382f', scale=.9, rough=(.62, .85), bump=.6, bdist=.012, edge='#a8917c', edge_w=.02, edge_amt=.6, ground=.6, dirt='#8a5f3e', dirt_amt=.55),
     'gunmetal':dict(pattern='panel', a='#4b4a4c', b='#2f2e31', scale=1.8, metal=.9, rough=(.38, .6), bump=.4, bdist=.006, edge='#b5a99f', edge_metal=1., rust='#6b3216', rust_amt=.12, ground=.3),
     'teal':    dict(pattern='panel', a='#2f7a72', b='#1f544f', scale=2.2, rough=(.4, .6), bump=.3, bdist=.004, edge='#a59a86', edge_metal=1., ground=.3, dirt='#6b563c'),
     'carbon':  dict(pattern='carbon', a='#2c2e32', b='#141518', rough=(.3, .48), bump=.2, bdist=.001, edge='#686c72', edge_amt=.4, dirt_amt=.35),
     'solar':   dict(pattern='panel', a='#16294d', b='#0b1530', scale=6., rough=(.08, .2), metal=.3, bump=.2, bdist=.002, dirt='#7a6a52', dirt_amt=.5),
     'cyan':    dict(pattern='smooth', a='#2fc4ee', b='#2fc4ee', rough=(.2,.3), dirt_amt=0, emit='#22bdf0', emit_s=3.0, isl=0.),
     'amber':   dict(pattern='smooth', a='#ff9d2e', b='#ff9d2e', rough=(.2,.3), dirt_amt=0, emit='#ff8a14', emit_s=3.0, isl=0.),
     'redglow': dict(pattern='smooth', a='#ff3a1c', b='#ff3a1c', rough=(.2,.3), dirt_amt=0, emit='#ff2508', emit_s=3.0, isl=0.),
     'green':   dict(pattern='smooth', a='#3dea8c', b='#3dea8c', rough=(.2,.3), dirt_amt=0, emit='#25e67c', emit_s=2.5, isl=0.),
     'plasma':  dict(pattern='smooth', a='#ff6a1c', b='#ff6a1c', rough=(.2,.3), dirt_amt=0, emit='#ff5208', emit_s=4.0, isl=0.),
     'whiteglow':dict(pattern='smooth', a='#ffe9c8', b='#ffe9c8', rough=(.2,.3), dirt_amt=0, emit='#ffdcae', emit_s=2.5, isl=0.),
     'wood':    dict(pattern='grain', a='#9a7650', b='#54391f', bump=.55, bdist=.006, edge='#b89a72', edge_amt=.55, ground=.25),
     'wood_grey':dict(pattern='grain', a='#93877a', b='#4c4238', bump=.7, bdist=.008, edge='#b3a896', edge_amt=.5, ground=.25),
     'wood_dark':dict(pattern='grain', a='#5d3c24', b='#2a180d', bump=.4, bdist=.004, edge='#8d6844', edge_amt=.55, rough=(.4, .65)),
     'bark':    dict(pattern='grain', a='#6b5540', b='#2c2118', scale=2.2, bump=1., bdist=.03, rough=(.85, .97)),
     'endgrain':dict(pattern='noise', a='#c49b69', b='#8d6538', scale=5, bump=.3),
     'iron':    dict(pattern='brushed', a='#6d6f72', b='#43464a', metal=1., rough=(.38, .6), bump=.25, bdist=.004, edge='#b9bcc0', edge_metal=1., rust='#7a3d1c', rust_amt=.28),
     'iron_dark':dict(pattern='hammered', a='#45474b', b='#26282b', metal=1., rough=(.42, .65), bump=.35, bdist=.004, edge='#9a9da2', edge_metal=1., rust='#6d3519', rust_amt=.16),
     'steel':   dict(pattern='brushed', a='#a9adb2', b='#7f848a', metal=1., rough=(.22, .42), bump=.12, bdist=.002, edge='#e2e5e8', edge_metal=1., dirt_amt=.35),
     'rusty':   dict(pattern='noise', a='#7c4526', b='#472617', metal=.35, rough=(.75, .95), bump=.6, bdist=.008, edge='#a08d80', edge_metal=.9, edge_amt=.6, rust='#8d4a22', rust_amt=.55, ground=.3),
     'copper':  dict(pattern='brushed', a='#c57a4c', b='#8f4d2b', metal=1., rough=(.28, .5), bump=.15, bdist=.003, edge='#eeb08a', edge_metal=1., rust='#4f8d78', rust_amt=.14),
     'brass':   dict(pattern='brushed', a='#c49a4a', b='#8d6a2c', metal=1., rough=(.28, .48), bump=.12, bdist=.002, edge='#efd592', edge_metal=1., dirt_amt=.5),
     'alu':     dict(pattern='brushed', a='#c3c7ca', b='#989da2', metal=1., rough=(.35, .55), bump=.12, bdist=.003, edge='#eef0f2', edge_metal=1., ground=.3),
     'paint_white':dict(pattern='smooth', a='#c9c4b6', b='#a8a292', rough=(.5, .7), bump=.15, bdist=.004, edge='#7f8286', edge_metal=1., rust='#7a4424', rust_amt=.2, ground=.5, dirt='#6b5a44'),
     'paint_blue':dict(pattern='smooth', a='#3f6277', b='#2d4a5c', rough=(.48, .7), bump=.15, bdist=.004, edge='#8b8e92', edge_metal=1., rust='#7a4424', rust_amt=.2, ground=.4, dirt='#6b5a44'),
     'paint_mustard':dict(pattern='smooth', a='#c08f2e', b='#96691d', rough=(.5, .7), bump=.15, bdist=.004, edge='#85888c', edge_metal=1., rust='#6d3a1d', rust_amt=.25, ground=.35, dirt='#5a4a36'),
     'paint_red':dict(pattern='smooth', a='#8f3324', b='#632017', rough=(.5, .7), bump=.15, bdist=.004, edge='#85888c', edge_metal=1., rust='#5c3018', rust_amt=.2, ground=.35),
     'stone':   dict(pattern='stone', a='#94897a', b='#5d5549', scale=2., rough=(.82, .96), bump=.75, bdist=.025, edge='#b3a898', edge_w=.025, edge_amt=.6, ground=.4),
     'sandstone':dict(pattern='stone', a='#b98d5f', b='#82583a', scale=1.8, rough=(.84, .97), bump=.7, bdist=.022, edge='#d9b588', edge_w=.03, edge_amt=.65, ground=.5, dirt='#4e3626'),
     'sandpale': dict(pattern='stone', a='#b9b2a4', b='#857d70', scale=1.9, rough=(.84, .97), bump=.7, bdist=.02, edge='#d8d2c5', edge_w=.028, edge_amt=.6, ground=.4),
     'darkstone':dict(pattern='stone', a='#5e5148', b='#362d27', scale=1.8, rough=(.8, .95), bump=.7, bdist=.02, edge='#8b7a6b', edge_w=.025, edge_amt=.6, ground=.4),
     'concrete':dict(pattern='stone', a='#8f8c84', b='#6d6a62', scale=.8, rough=(.85, .97), bump=.35, bdist=.01, edge='#aaa69c', edge_amt=.5, ground=.3),
     'earth':   dict(pattern='noise', a='#7d5f41', b='#4c3825', scale=2.5, rough=(.92, 1.), bump=1., bdist=.03, dirt_amt=.3),
     'soil':    dict(pattern='noise', a='#5b402a', b='#2f2014', scale=5, rough=(.92, 1.), bump=1., bdist=.025, dirt='#1f150d'),
     'leather': dict(pattern='leather', a='#8a5a35', b='#55331b', rough=(.5, .75), bump=.45, bdist=.003, edge='#b98d62', edge_amt=.55, edge_w=.008),
     'leather_dark':dict(pattern='leather', a='#4d3322', b='#291a10', rough=(.48, .72), bump=.45, bdist=.003, edge='#8d6a4a', edge_amt=.55, edge_w=.008),
     'hide':    dict(pattern='leather', a='#b08a5e', b='#7d5a38', scale=1.2, rough=(.75, .92), bump=.5, bdist=.008, edge='#d0b088', edge_amt=.35, ground=.3),
     'hide_red':dict(pattern='leather', a='#8f4a30', b='#5f2c1c', scale=1.2, rough=(.75, .92), bump=.5, bdist=.008, edge='#b9785a', edge_amt=.35, ground=.3),
     'fur':     dict(pattern='fur', a='#9b7c58', b='#4c3824', rough=(.9, 1.), bump=1., bdist=.02),
     'fabric':  dict(pattern='weave', a='#b3a27f', b='#857553', rough=(.88, .98), bump=.4, bdist=.002, edge='#cfc2a2', edge_amt=.3),
     'fabric_blue':dict(pattern='weave', a='#4a6474', b='#31444f', rough=(.88, .98), bump=.4, bdist=.002, edge='#8298a4', edge_amt=.35),
     'fabric_red':dict(pattern='weave', a='#8a3a2a', b='#5a2219', rough=(.88, .98), bump=.4, bdist=.002, edge='#b8705c', edge_amt=.35),
     'fabric_ochre':dict(pattern='weave', a='#b57e36', b='#835620', rough=(.88, .98), bump=.4, bdist=.002, edge='#d8ab6c', edge_amt=.35),
     's_rag':   dict(pattern='weave', a='#6f5a3a', b='#3f3222', rough=(.9, 1.), bump=.6, bdist=.003, edge='#8d7a58', edge_amt=.3, dirt='#231a12', dirt_amt=.85),
     'burlap':  dict(pattern='weave', a='#a58a5f', b='#6e5838', scale=.7, rough=(.92, 1.), bump=.6, bdist=.004, ground=.12),
     'rope':    dict(pattern='weave', a='#b39768', b='#7a6240', scale=1.5, rough=(.92, 1.), bump=.7, bdist=.004),
     'bone':    dict(pattern='grain', a='#ded0b0', b='#b39c74', scale=2, rough=(.45, .7), bump=.3, bdist=.004, dirt='#6e5436', dirt_amt=.85, edge='#f0e8d2', edge_amt=.4),
     'coal':    dict(pattern='stone', a='#26262a', b='#0c0c0e', scale=5, rough=(.25, .7), bump=.8, bdist=.012, edge='#4a4a50', edge_amt=.5, dirt='#0a0a0a'),
     'sulfur':  dict(pattern='stone', a='#dcc53a', b='#a88a1c', scale=6, rough=(.5, .85), bump=.7, bdist=.01, edge='#f0e27a', edge_amt=.6, dirt='#6b5618'),
     'saltpeter':dict(pattern='stone', a='#dedad0', b='#b3ab9a', scale=6, rough=(.35, .7), bump=.6, bdist=.008, edge='#f5f3ee', edge_amt=.5, dirt='#7d6a50'),
     'rubber':  dict(pattern='noise', a='#2b2a29', b='#171615', rough=(.7, .9), bump=.3, bdist=.003, dirt_amt=.7),
     'oil':     dict(pattern='smooth', a='#0d0a08', b='#050403', rough=(.04, .1), bump=.05, bdist=.004, dirt_amt=0),
     'fuel':    dict(pattern='smooth', a='#b3651a', b='#8a4410', rough=(.05, .12), bump=.03, dirt_amt=0),
     'glass':   dict(pattern='smooth', a='#2d4650', b='#1a2c34', rough=(.05, .18), bump=.05, dirt_amt=.5, metal=.2),
     'lamp':    dict(pattern='smooth', a='#ffd9a0', b='#ffc070', rough=(.3, .4), dirt_amt=0, emit='#ffb45a', emit_s=6.),
     'screen':  dict(pattern='smooth', a='#1b4a44', b='#0f2f2c', rough=(.1, .2), dirt_amt=0, emit='#4fe0b8', emit_s=2.2),
     'ember':   dict(pattern='stone', a='#ff7a1e', b='#a82206', scale=6, rough=(.8, .95), dirt_amt=0, emit='#ff5a10', emit_s=5.),
     'leaf':    dict(pattern='noise', a='#6d8a3c', b='#3d5721', scale=8, rough=(.55, .75), bump=.3, bdist=.002, dirt_amt=.4, isl=.25),
     'leaf_dry':dict(pattern='noise', a='#8d8a4c', b='#5c5a2c', scale=8, rough=(.7, .85), bump=.3, bdist=.002, dirt_amt=.4, isl=.25),
     'grain':   dict(pattern='grain', a='#dcb45e', b='#a87a30', scale=6, rough=(.6, .8), bump=.3, bdist=.001, dirt='#6b4818', isl=.22),
     'thatch':  dict(pattern='grain', a='#c2a260', b='#7d6232', scale=5, rough=(.9, 1.), bump=.8, bdist=.012, isl=.2),
     'powder':  dict(pattern='noise', a='#38363a', b='#1a191b', scale=20, rough=(.9, 1.), bump=.8, bdist=.004, dirt_amt=.2),
     'plaster': dict(pattern='stone', a='#a89a80', b='#80735c', scale=.9, rough=(.88, .98), bump=.35, bdist=.01, edge='#c0b498', ground=.5, dirt='#5a4731'),
    }[k]
    return mat(k, **P)

# ------------------------------------------------------------------ geometry
def _long_axis(co):
    ext = co.max(0) - co.min(0); return int(np.argmax(ext))
def link(me, name, m, M=None, axis=None, smooth=35):
    """Create an object from a mesh; stores 'lp' (local coords, long axis on X, random offset)."""
    co = np.empty(len(me.vertices)*3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ax = _long_axis(co) if axis is None else axis
    lp = np.roll(co, -ax, 1) + np.array([R.uniform(-40, 40) for _ in range(3)])
    at = me.attributes.new('lp', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', lp.astype('f').ravel())
    if M is not None: me.transform(M)
    if M is not None and M.determinant() < 0: me.flip_normals()
    me.materials.append(pal(m) if isinstance(m, str) else m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if smooth is not None:
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(smooth))
    return o
def TRS(loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1)):
    if not hasattr(sc, '__len__'): sc = (sc,)*3
    return Matrix.LocRotScale(Vector(loc), Euler([math.radians(r) for r in rot]), Vector(sc))
def frombm(bm, name, m, M=None, **k):
    me = bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return link(me, name, m, M, **k)
def bev(bm, w, seg=2, ang=30):
    if w <= 0: return
    es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(ang)]
    bmesh.ops.bevel(bm, geom=es, offset=w, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)

def box(size, loc=(0, 0, 0), rot=(0, 0, 0), m='wood', b=.008, seg=2, jit=0., cuts=0, name='box', taper=None, M=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))
        if taper and v.co.z > 0: v.co.x *= taper[0]; v.co.y *= taper[1]
    if jit:
        for v in bm.verts: v.co += Vector([R.uniform(-jit, jit) for _ in range(3)])
    if cuts:
        ax = max(range(3), key=lambda i: size[i])
        es = [e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co).normalized()[ax]) > .8]
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=cuts)
        sd = R.uniform(0, 99)
        for v in bm.verts:
            t = v.co[ax]
            for i in range(3):
                if i != ax: v.co[i] += mnoise.noise(Vector((t*1.7+sd, i*9., 0)))*jit*1.6
    bev(bm, min(b, min(size)*.45), seg)
    X = TRS(loc, rot)
    return frombm(bm, name, m, (M @ X) if M is not None else X)

def lathe(prof, seg=24, loc=(0, 0, 0), rot=(0, 0, 0), m='iron', sc=1, b=0, name='lathe', smooth=35, axis=None, M=None, wob=0):
    """Revolve a list of (radius, z). Closed at the ends when radius is 0."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        if r < 1e-6: rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((math.cos(2*math.pi*i/seg)*r*(1+wob*mnoise.noise(Vector((math.cos(6.283*i/seg)*1.5, math.sin(6.283*i/seg)*1.5, z*2+r)))),
                                        math.sin(2*math.pi*i/seg)*r*(1+wob*mnoise.noise(Vector((math.cos(6.283*i/seg)*1.5+7, math.sin(6.283*i/seg)*1.5, z*2+r)))), z)) for i in range(seg)])
    for A, B in zip(rings, rings[1:]):
        if len(A) == 1 and len(B) == 1: continue
        for i in range(seg):
            j = (i+1) % seg
            q = [A[0], B[j], B[i]] if len(A) == 1 else [A[i], A[j], B[0]] if len(B) == 1 else [A[i], A[j], B[j], B[i]]
            bm.faces.new(q)
    if len(prof) > 2 and len(rings[0]) > 1 and len(rings[-1]) > 1:      # open profile = ring: close it onto itself
        if (Vector(prof[0])-Vector(prof[-1])).length > 1e-6:
            for i in range(seg): j = (i+1) % seg; bm.faces.new([rings[-1][i], rings[-1][j], rings[0][j], rings[0][i]])
        else: bmesh.ops.remove_doubles(bm, verts=rings[0]+rings[-1], dist=1e-6)
    else:
        for rr in (rings[0], rings[-1]):
            if len(rr) > 1: bm.faces.new(rr)
    bev(bm, b, 2, 40)
    X = TRS(loc, rot, sc)
    return frombm(bm, name, m, (M @ X) if M is not None else X, smooth=smooth, axis=axis)

def cyl(r, h, loc=(0, 0, 0), rot=(0, 0, 0), m='iron', b=.004, seg=20, r2=None, **k):
    r2 = r if r2 is None else r2
    return lathe([(r, -h/2), (r2, h/2)], seg, loc, rot, m, b=min(b, h*.4, min(r, r2)*.45 if min(r, r2) > 0 else b), axis=2, **k)

def rod(p, q, r, m='iron', r2=None, seg=12, b=.003, **k):
    p, q = Vector(p), Vector(q); d = q-p
    M = Matrix.Translation((p+q)/2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return cyl(r, d.length, m=m, seg=seg, r2=r2, b=b, M=M, **k)
def beam(p, q, w, h, m='wood', b=.008, jit=0, cuts=0, roll=0):
    p, q = Vector(p), Vector(q); d = q-p
    M = Matrix.Translation((p+q)/2) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'X')
    return box((d.length, w, h), m=m, b=b, jit=jit, cuts=cuts, M=M)

def catmull(pts, n=8, closed=False):
    P = [Vector(p) for p in pts]; out = []; L = len(P)
    rng = range(L if closed else L-1)
    for i in rng:
        g = (lambda j: P[j % L]) if closed else (lambda j: P[max(0, min(L-1, j))])
        a, b_, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for s in range(n):
            t = s/n
            out.append(.5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(-a+3*b_-3*c+d)*t**3))
    if not closed: out.append(P[-1])
    return out
def tube(pts, r, m='iron', seg=10, n=6, closed=False, smooth=60, flat=1.0, up=None, raw=False):
    """Sweep along a spline. r = float or list (interpolated). flat squashes one axis (straps)."""
    C = [Vector(p) for p in pts] if raw else catmull(pts, n, closed); L = len(C)
    rs = [r]*L if not hasattr(r, '__len__') else list(np.interp(np.linspace(0, 1, L), np.linspace(0, 1, len(r)), r))
    bm = bmesh.new(); rings = []; u = None
    for i, c in enumerate(C):
        a = C[(i-1) % L] if closed else C[max(i-1, 0)]; b_ = C[(i+1) % L] if closed else C[min(i+1, L-1)]
        t = (b_-a).normalized() if (b_-a).length > 1e-9 else Vector((0, 0, 1))
        if up is not None: u = Vector(up)
        elif u is None: u = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))
        u = (u-t*u.dot(t)).normalized(); w = t.cross(u)
        rings.append([bm.verts.new(c+(w*math.cos(6.28318*k/seg)+u*math.sin(6.28318*k/seg)*flat)*max(rs[i], 1e-4)) for k in range(seg)])
    prs = list(zip(rings, rings[1:]))+([(rings[-1], rings[0])] if closed else [])
    for A, B in prs:
        for k in range(seg): bm.faces.new([A[k], A[(k+1) % seg], B[(k+1) % seg], B[k]])
    if not closed: bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    # local coord: length along X
    me = bpy.data.meshes.new('tube'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = link(me, 'tube', m, smooth=smooth)
    acc = [0.]
    for i in range(1, L): acc.append(acc[-1]+(C[i]-C[i-1]).length)
    lp = np.zeros((L*seg, 3), 'f'); off = [R.uniform(-9, 9) for _ in range(3)]
    for i in range(L):
        for k in range(seg): lp[i*seg+k] = (acc[i]+off[0], math.cos(6.28318*k/seg)*rs[i]+off[1], math.sin(6.28318*k/seg)*rs[i]+off[2])
    o.data.attributes['lp'].data.foreach_set('vector', lp.ravel()); return o

def extrude(poly, th, loc=(0, 0, 0), rot=(0, 0, 0), m='iron', b=.004, seg=2, M=None, sc=1, smooth=35):
    """Extrude a 2D polygon (x, z) by th along Y, centred."""
    bm = bmesh.new(); A = [bm.verts.new((x, -th/2, z)) for x, z in poly]; B = [bm.verts.new((x, th/2, z)) for x, z in poly]
    bm.faces.new(A); bm.faces.new(B[::-1])
    for i in range(len(A)): j = (i+1) % len(A); bm.faces.new([A[j], A[i], B[i], B[j]])
    bev(bm, b, seg); X = TRS(loc, rot, sc)
    return frombm(bm, 'ext', m, (M @ X) if M is not None else X, smooth=smooth)

def sheet(fn, nu, nv, th=.01, m='fabric', smooth=60, sub=0):
    """Thick surface from fn(u,v)->xyz, u,v in 0..1."""
    vs = [Vector(fn(i/nu, j/nv)) for j in range(nv+1) for i in range(nu+1)]
    fs = [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new('sheet'); me.from_pydata(vs, [], fs); me.update()
    bm = bmesh.new(); bm.from_mesh(me); 
    if th: bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=th)
    return frombm(bm, 'sheet', m, smooth=smooth)

def ico(loc=(0, 0, 0), sc=1., rot=(0, 0, 0), m='stone', sub=3, disp=.25, freq=1.4, facet=0, seed=None, smooth=40, rough=.0):
    """Rock / lump: icosphere, noise displacement, optional planar facets."""
    seed = R.uniform(0, 999) if seed is None else seed
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    rr = random.Random(seed); pl = []
    for _ in range(facet):
        n = Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized(); pl.append((n, rr.uniform(.52, .85)))
    for v in bm.verts:
        p = v.co.copy()
        for n, d in pl:
            k = p.dot(n)
            if k > d: p -= n*(k-d)*.96
        q = p*freq+Vector((seed, seed*.7, 0))
        p *= 1+disp*mnoise.noise(q)+rough*mnoise.noise(q*4)+rough*.5*mnoise.noise(q*9)
        v.co = p
    return frombm(bm, 'rock', m, TRS(loc, rot, sc), smooth=smooth)

def pillow(size, loc=(0, 0, 0), rot=(0, 0, 0), m='burlap', n=3.2, wr=.06, sub=4, sag=0., seed=None, M=None):
    """Superellipsoid with wrinkles: sacks, sandbags, cushions."""
    seed = R.uniform(0, 999) if seed is None else seed
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2**sub-1, use_grid_fill=True)
    for v in bm.verts:
        p = v.co; l = (abs(p.x)**n+abs(p.y)**n+abs(p.z)**n)**(1/n); p = p/l
        pz = max(0, 1-abs(p.x)**3)*.35+.65; p = Vector((p.x, p.y*(1-.12*abs(p.x)**4), p.z*pz))
        q = Vector((p.x*size[0], p.y*size[1], p.z*size[2]))*9+Vector((seed, 0, seed))
        w = mnoise.noise(q)*.6+mnoise.noise(Vector((q.x*2.6, q.y*.7, q.z*.9)))*.6*abs(p.x)
        p *= 1+wr*w
        if sag and p.z < 0: p.z *= 1-sag; 
        v.co = Vector((p.x*size[0]/2, p.y*size[1]/2, p.z*size[2]/2))
    X = TRS(loc, rot); return frombm(bm, 'pillow', m, (M @ X) if M is not None else X, smooth=60)

def rivets(pts, r=.01, m='iron', nrm=(0, -1, 0)):
    q = Vector(nrm).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return [lathe([(r, -r*.1), (r*.9, r*.3), (r*.5, r*.6), (0, r*.7)], 8, m=m, M=Matrix.Translation(Vector(p)) @ q, smooth=60) for p in pts]
def coil(p, r, n, pitch, m='rope', rr=.012, axis='Z', seg=8, st=14):
    pts = [Vector((math.cos(6.2832*i/st)*r, math.sin(6.2832*i/st)*r, pitch*i/st)) for i in range(int(n*st)+1)]
    if axis != 'Z':
        q = (axis if isinstance(axis, Vector) else Vector({'X': (1, 0, 0), 'Y': (0, 1, 0)}[axis])).to_track_quat('Z', 'Y'); pts = [q @ v for v in pts]
    return tube([v+Vector(p) for v in pts], rr, m, seg, raw=True)
def bolt(p, r=.02, m='iron_dark', nrm=(0, -1, 0)):
    q = Vector(nrm).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    return lathe([(r, 0), (r, r*.7)], 6, m=m, b=r*.15, M=Matrix.Translation(Vector(p)) @ q)

# ---- sci-fi vocabulary
def chamf(w, h, c, c2=None):
    c2 = c if c2 is None else c2
    return [(-w/2+c, -h/2), (w/2-c2, -h/2), (w/2, -h/2+c2), (w/2, h/2-c), (w/2-c, h/2), (-w/2+c2, h/2), (-w/2, h/2-c2), (-w/2, -h/2+c)]
def plateY(w, h, th, loc=(0, 0, 0), rot=(0, 0, 0), m='white', c=None, b=.006, M=None):
    """Chamfered armour plate facing -Y."""
    c = min(w, h)*.18 if c is None else c; return extrude(chamf(w, h, c), th, loc, rot, m, b=b, M=M)
def glow(p, q, w=.02, m='cyan', d=.012): return beam(p, q, w, d, m, b=min(w, d)*.3)
def vent(w, h, loc, rot=(0, 0, 0), n=5, fr='graphite', inner='black', M=None):
    with track() as g:
        box((w, .03, h), (0, 0, 0), m=inner, b=.004)
        for s in (1, -1): box((w+.03, .045, .02), (0, -.004, s*h/2), m=fr, b=.005); box((.02, .045, h+.03), (s*w/2, -.004, 0), m=fr, b=.005)
        for i in range(n): box((w-.01, .03, h/n*.35), (0, -.010, -h/2+(i+.5)*h/n), (35, 0, 0), fr, b=.002)
    return group_xf(g.o, (M @ TRS(loc, rot)) if M is not None else TRS(loc, rot))
def cable(p, q, sag=.15, r=.014, m='rubber', n=5):
    p, q = Vector(p), Vector(q); return tube([p+(q-p)*i/n-Vector((0, 0, sag*4*(i/n)*(1-i/n))) for i in range(n+1)], r, m, 8, n=4)
def screen(w, h, loc, rot=(0, 0, 0), m='screen', fr='black', M=None):
    with track() as g:
        plateY(w+.05, h+.05, .04, (0, .012, 0), m=fr, c=.02); box((w, .008, h), (0, -.010, 0), m='glass', b=.002)
        n = max(3, int(h/.045))
        for i in range(n): L = w*R.uniform(.25, .8); box((L, .004, h/n*.32), (-w*.43+L/2, -.0145, h*.42-(i+.4)*h*.88/n), m=m, b=0)
        for i in range(5): k = h*R.uniform(.1, .4); box((w*.035, .004, k), (w*(.22+.05*i), -.0148, -h*.42+k/2), m=m, b=0)
    return group_xf(g.o, (M @ TRS(loc, rot)) if M is not None else TRS(loc, rot))
def cell(p, rot=(0, 0, 0), r=.03, h=.12, m='cyan', cap='graphite'):
    """Energy cell, axis Z, centred."""
    with track() as g:
        cyl(r*.72, h*.7, m=m, seg=18, b=0)
        for s in (1, -1): lathe([(0, 0), (r, 0), (r, h*.16), (r*.8, h*.22), (0, h*.22)], 18, (0, 0, s*h/2), (180 if s > 0 else 0, 0, 0), cap, b=.0015)
        for i in range(4): a = i*1.5708; box((r*.22, r*.16, h*.7), (math.cos(a)*r*.86, math.sin(a)*r*.86, 0), (0, 0, math.degrees(a)+90), cap, b=.001)
    return group_xf(g.o, TRS(p, rot))
def cargo(M, s=(1., .7, .6), m='white', acc='blue', gl='cyan', fr='graphite'):
    """Sealed sci-fi cargo case."""
    x, y, z = s; k = min(s)
    with track() as g:
        box((x*.96, y*.96, z*.9), (0, 0, z*.5), m='black', b=k*.05)
        for a in (1, -1):
            for w, ln, rz in ((x, y, 0), (y, x, 90)):
                X = Matrix.Rotation(math.radians(rz+(0 if a > 0 else 180)), 4, 'Z')
                plateY(w*.80, z*.36, k*.05, (0, -ln*.49, z*.27), m=m, c=k*.07, b=k*.012, M=X); plateY(w*.80, z*.30, k*.05, (0, -ln*.49, z*.70), m=acc if rz == 0 else m, c=k*.07, b=k*.012, M=X)
                box((w*.55, k*.03, k*.028), (0, -ln*.487, z*.49), m=gl, b=k*.004, M=X)
                if rz: tube([X @ Vector(v) for v in ((-w*.17, -ln*.505, z*.72), (-w*.15, -ln*.56, z*.72), (w*.15, -ln*.56, z*.72), (w*.17, -ln*.505, z*.72))], k*.022, 'black', 8, n=3)
            for b in (1, -1):
                for zz in (.07, .93): box((k*.24, k*.24, z*.14), (a*(x/2-k*.11), b*(y/2-k*.11), z*zz), m=fr, b=k*.04, seg=2)
                box((k*.14, k*.14, z*.8), (a*(x/2-k*.08), b*(y/2-k*.08), z*.5), m=fr, b=k*.03)
        plateY(x*.78, y*.76, k*.06, (0, 0, z*.96), (90, 0, 0), m, c=k*.12, b=k*.014); box((x*.4, y*.16, k*.03), (0, 0, z*.99), m=acc, b=k*.01)
        for a in (1, -1): box((k*.10, k*.05, z*.16), (a*x*.25, -y*.52, z*.5), m=fr, b=k*.015)
    return group_xf(g.o, M)

def group_xf(objs, M):
    for o in objs:
        o.data.transform(M)
        if M.determinant() < 0: o.data.flip_normals()
    return objs
def copy(objs, M):
    out = []
    for o in objs:
        me = o.data.copy(); me.transform(M)
        if M.determinant() < 0: me.flip_normals()
        c = bpy.data.objects.new(o.name, me); bpy.context.scene.collection.objects.link(c); out.append(c)
    return out
def objs(): return [o for o in bpy.context.scene.objects if o.type == 'MESH']
class track:
    """with track() as g: ... -> g.o = objects created inside"""
    def __enter__(s): s.b = set(bpy.context.scene.objects); s.o = []; return s
    def __exit__(s, *a): s.o = [o for o in bpy.context.scene.objects if o not in s.b]

# ------------------------------------------------------------------ bake
def sel(obs, act=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = act or obs[0]
def join(obs, name):
    sel(obs); 
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name; return o
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)

def uv_pairs(me, isl, U, res=3072):
    """Pairs of triangles of the same island that lie on top of each other in the texture. Returns polygon ids."""
    me.calc_loop_triangles(); m = len(me.loop_triangles); L = np.empty(m*3, 'i4'); me.loop_triangles.foreach_get('loops', L); G = np.empty(m, 'i4'); me.loop_triangles.foreach_get('polygon_index', G); T = U[L].reshape(-1, 3, 2)*res
    lo = np.floor(T.min(1)-.5).astype(int)+1; hi = np.ceil(T.max(1)-.5).astype(int); K, I = [], []; wh = np.maximum(hi-lo, 0); area = wh[:, 0]*wh[:, 1]; ok = np.flatnonzero(area > 0)
    for a in range(0, len(ok), 4000):          # pixel centres strictly inside each triangle, a batch at a time
        t = ok[a:a+4000]; n = area[t]; w = np.repeat(np.arange(len(t)), n); j = np.arange(n.sum())-np.repeat(np.cumsum(n)-n, n); x = lo[t][w, 0]+j%wh[t][w, 0]; y = lo[t][w, 1]+j//wh[t][w, 0]; p = np.stack([x+.5, y+.5], 1); q = T[t][w]
        d = [(q[:, (k+1)%3, 0]-q[:, k, 0])*(p[:, 1]-q[:, k, 1])-(q[:, (k+1)%3, 1]-q[:, k, 1])*(p[:, 0]-q[:, k, 0]) for k in range(3)]; e = 1e-3; g = ((d[0] > e) & (d[1] > e) & (d[2] > e)) | ((d[0] < -e) & (d[1] < -e) & (d[2] < -e))
        K.append(np.stack([isl[G[t]][w[g]], x[g], y[g]], 1)); I.append(G[t][w[g]])
    if not K: return np.zeros((0, 2), int), 0.
    K, I = np.concatenate(K), np.concatenate(I); K -= K.min(0); s_ = K.max(0)+1; k = K[:, 0].astype('i8')*s_[1]*s_[2]+K[:, 1].astype('i8')*s_[2]+K[:, 2]; r = np.argsort(k, kind='stable'); k, I = k[r], I[r]; d = (k[1:] == k[:-1]) & (I[1:] != I[:-1])
    return np.unique(np.sort(np.stack([I[:-1][d], I[1:][d]], 1), 1), axis=0), d.sum()/max(1, len(k))
def uv_split(o, passes=8):
    """The projection can fold one island over itself (a plate and the suit behind it, joined at the rim): the buried copy is cut out as its own island."""
    from bpy_extras.mesh_utils import mesh_linked_uv_islands
    me = o.data; uv = me.uv_layers[0].data; U = np.empty(len(uv)*2, 'f'); uv.foreach_get('uv', U); U = U.reshape(-1, 2).astype('f8'); n = len(me.polygons); isl = np.zeros(n, int); C = mesh_linked_uv_islands(me)
    for i, c in enumerate(C): isl[c] = i
    ls = np.empty(n, 'i4'); me.polygons.foreach_get('loop_start', ls); lt = np.empty(n, 'i4'); me.polygons.foreach_get('loop_total', lt); ar = np.empty(n, 'f'); me.polygons.foreach_get('area', ar); nx = len(C); f0 = None
    E = {}; ad = [[] for _ in range(n)]
    for p in me.polygons:
        for e in p.edge_keys:
            for q in E.setdefault(e, []): ad[q].append(p.index); ad[p.index].append(q)
            E[e].append(p.index)
    for _ in range(passes):
        P, fr = uv_pairs(me, isl, U); f0 = fr if f0 is None else f0
        if not len(P): break
        O = np.zeros(n, bool); O[P.ravel()] = True; comp = np.full(n, -1); nc = 0
        for i in np.flatnonzero(O):
            if comp[i] >= 0: continue
            comp[i] = nc; st = [i]
            while st:
                for q in ad[st.pop()]:
                    if O[q] and comp[q] < 0 and isl[q] == isl[i]: comp[q] = nc; st.append(q)
            nc += 1
        A = np.bincount(comp[O], ar[O], nc); X = {}; own = set(); F_ = {}
        for a, b in P:
            u, v = comp[a], comp[b]
            if u == v: own.add(int(u)); F_.setdefault(int(a), []).append(int(b)); F_.setdefault(int(b), []).append(int(a))
            else: X.setdefault(u, set()).add(v); X.setdefault(v, set()).add(u)
        out = set()
        for c in np.argsort(-A):
            if any(q not in out and A[q] >= A[c] and q != c and (A[q] > A[c] or q < c) for q in X.get(c, ())): out.add(c)
        G = [np.flatnonzero(comp == c) for c in out]
        for c in own:      # a piece folded onto itself: grow patches that never cover themselves
            left = set(np.flatnonzero(comp == c).tolist()); first = c not in out; G = [g for g in G if comp[g[0]] != c]
            while left:
                i = max(left, key=lambda q: ar[q]); g = {i}; no = set(); st = [i]
                while st:
                    for q in ad[st.pop(0)]:
                        if q in left and q not in g and q not in no:
                            if any(k in g for k in F_.get(q, ())): no.add(q)
                            else: g.add(q); st.append(q)
                left -= g
                if not first: G.append(np.array(sorted(g)))
                first = False
        for g in G:
            l = np.concatenate([np.arange(ls[i], ls[i]+lt[i]) for i in g]); U[l] += (2.*(nx-len(C)+1)-U[l].min(0)[0], 0) if 0 else (2.*(nx-len(C)+1), 0); isl[g] = nx; nx += 1
    c = U.max(0); uv.foreach_set('uv', U.astype('f').ravel()); me.update(); return f0 or 0., uv_pairs(me, isl, U)[1], nx-len(C)
def unwrap(o, margin=.003, ang=66, boost=None):
    sel([o])
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name='UVMap')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(ang), island_margin=0, area_weight=.2, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT'); print('  uv solape %.3f -> %.4f, %d islas nuevas' % uv_split(o), o.name, flush=True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    if boost:        # faces are looked at from close: islands above this height get more texture
        bpy.ops.object.mode_set(mode='OBJECT'); from bpy_extras.mesh_utils import mesh_linked_uv_islands; me = o.data; uv = me.uv_layers[0].data; u = np.empty(len(uv)*2, 'f'); uv.foreach_get('uv', u); u = u.reshape(-1, 2)
        for isl in mesh_linked_uv_islands(me):
            if sum(me.polygons[i].center.z for i in isl)/len(isl) > boost[0]: l = [j for i in isl for j in me.polygons[i].loop_indices]; u[l] *= boost[1]
        uv.foreach_set('uv', u.ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, margin=margin, shape_method='AABB' if len(o.data.polygons) > 60000 else 'CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')

def _outs(m, kind):
    """Rewire a procedural material so that an EMIT bake returns the wanted channel."""
    N = NT(m.node_tree); b = N.n['BSDF']; out = N.n['OUT']
    for x in [n for n in N.n if n.name.startswith('TMP')]: N.n.remove(x)
    def src(k):
        i = b.inputs[k]; return i.links[0].from_socket if i.links else (tuple(i.default_value) if hasattr(i.default_value, '__len__') else i.default_value)
    if kind == 'NORMAL': N.l.new(b.outputs[0], out.inputs[0]); return
    e = N.node('ShaderNodeEmission'); e.name = 'TMP_e'
    if kind == 'COLOR': N.put(e.inputs[0], src('Base Color'))
    elif kind == 'ORM':
        ao = N.node('ShaderNodeAmbientOcclusion', {'Distance': .6}, samples=16); ao.name = 'TMP_ao'
        c = N.node('ShaderNodeCombineColor'); c.name = 'TMP_c'
        N.put(c.inputs[0], ao.outputs['AO']); N.put(c.inputs[1], src('Roughness')); N.put(c.inputs[2], src('Metallic')); N.put(e.inputs[0], c.outputs[0])
    elif kind == 'EMIT' and N.n.get('EMITSRC'): N.put(e.inputs[0], N.n['EMITSRC'].outputs[2])
    elif kind == 'EMIT':
        N.put(e.inputs[0], tuple(m['emit'])+(1,) if 'emit' in m else (0, 0, 0, 1))
    N.l.new(e.outputs[0], out.inputs[0])

def cage(o, ext):
    """Copy of the low mesh pushed out so that every face, not just every vertex, clears the detailed one by ext: big flat faces with tilted corner normals otherwise start their rays inside it."""
    me = o.data.copy(); c = bpy.data.objects.new(o.name+'_cage', me); c.matrix_world = o.matrix_world; bpy.context.scene.collection.objects.link(c); c.hide_render = True; me.materials.clear()
    n = len(me.vertices); P = np.empty(n*3, 'f'); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); me.calc_loop_triangles(); T = np.empty(len(me.loop_triangles)*3, 'i4'); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
    A = np.cross(P[T[:, 1]]-P[T[:, 0]], P[T[:, 2]]-P[T[:, 0]]); F = A/np.maximum(np.linalg.norm(A, axis=1, keepdims=True), 1e-12); V = np.zeros_like(P); [np.add.at(V, T[:, k], A) for k in range(3)]; V /= np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-12)
    lo = np.ones(n, 'f'); [np.minimum.at(lo, T[:, k], (F*V[T[:, k]]).sum(1)) for k in range(3)]
    e = ext/np.clip(lo, .45, 1.); from mathutils.bvhtree import BVHTree     # in a narrow gap the ray must start before the neighbour, not inside it
    bv = BVHTree.FromPolygons(P.tolist(), T.tolist())
    for i in range(n):
        v = Vector(V[i]); r = bv.ray_cast(Vector(P[i])+v*2e-4, v, float(e[i])*2.3)
        if r[0] is not None: e[i] = max(ext*.12, r[3]*.42)
    me.vertices.foreach_set('co', (P+V*e[:, None]).astype('f').ravel()); me.update(); return c
def bake(o, size, tdir, high=None, ext=.0, samples=(12, 24, 12)):
    s = bpy.context.scene; os.makedirs(tdir, exist_ok=True)
    src = high or o; mats = {x.material for x in src.material_slots if x.material}
    emis = any('emit' in m for m in mats)
    imgs = {}
    others = [x for x in s.objects if high and x not in (o, high) and not x.hide_render]
    for x in others: x.hide_render = True      # clothes already baked must not occlude this one in AO rays
    cg = cage(o, ext) if high else None
    if high: o.visible_shadow = o.visible_diffuse = False      # nor the low mesh itself
    if high:
        lm = bpy.data.materials.new('low'); lm.use_nodes = True; o.data.materials.clear(); o.data.materials.append(lm); holders = [lm]
    else: holders = list(mats)
    for kind in ['COLOR', 'ORM', 'NORMAL']+(['EMIT'] if emis else []):
        im = bpy.data.images.new(f'{o.name}_{ {"COLOR":"BaseColor","ORM":"ORM","NORMAL":"Normal","EMIT":"Emissive"}[kind]}', size, size, alpha=False, float_buffer=False)
        im.colorspace_settings.name = 'sRGB' if kind in ('COLOR', 'EMIT') else 'Non-Color'
        for m in mats: _outs(m, kind)
        for m in holders:
            t = m.node_tree.nodes.get('BAKE') or m.node_tree.nodes.new('ShaderNodeTexImage'); t.name = 'BAKE'; t.image = im
            m.node_tree.nodes.active = t
            for n in m.node_tree.nodes: n.select = (n == t)
        s.cycles.samples = {'COLOR': samples[0], 'ORM': samples[1], 'NORMAL': samples[2], 'EMIT': 4}[kind]
        sel([high, o] if high else [o], o)
        with gpu_share(): res = bpy.ops.object.bake(type='NORMAL' if kind == 'NORMAL' else 'EMIT', margin=max(4, size//256), use_selected_to_active=bool(high),
                            cage_extrusion=ext, use_cage=bool(high), cage_object=cg.name if high else '', max_ray_distance=ext*30 if high else 0, use_clear=True)
        px = np.empty(size*size*4, 'f'); im.pixels.foreach_get(px)
        if 'FINISHED' not in res or (kind != 'EMIT' and px.reshape(-1, 4)[:, :3].max() < .02): raise RuntimeError(f'bake {kind} failed for {o.name}: {res}')
        p = os.path.join(tdir, im.name+'.png'); im.filepath_raw = p; im.file_format = 'PNG'; im.save(); imgs[kind] = im
    if high: o.visible_shadow = o.visible_diffuse = True; q_ = cg.data; bpy.data.objects.remove(cg); bpy.data.meshes.remove(q_)
    for x in others: x.hide_render = False
    pm = bpy.data.materials.new('M_'+o.name); pm.use_nodes = True; N = NT(pm.node_tree); N.n.clear()
    bs = N.node('ShaderNodeBsdfPrincipled'); N.node('ShaderNodeOutputMaterial', {0: bs.outputs[0]})
    def tex(k): return N.node('ShaderNodeTexImage', image=imgs[k]).outputs[0]
    N.put(bs.inputs['Base Color'], tex('COLOR'))
    sp = N.node('ShaderNodeSeparateColor', {0: tex('ORM')}); N.put(bs.inputs['Roughness'], sp.outputs[1]); N.put(bs.inputs['Metallic'], sp.outputs[2])
    N.put(bs.inputs['Normal'], N.node('ShaderNodeNormalMap', {'Color': tex('NORMAL')}).outputs[0])
    if emis:
        N.put(bs.inputs['Emission Color'], tex('EMIT')); bs.inputs['Emission Strength'].default_value = max(m.get('emit_s', 0) for m in mats)
    # glTF occlusion
    g = bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
    if not g.interface.items_tree: g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    gn = N.n.new('ShaderNodeGroup'); gn.node_tree = g; N.put(gn.inputs[0], sp.outputs[0])
    o.data.materials.clear(); o.data.materials.append(pm)
    for p in o.data.polygons: p.material_index = 0
    return pm

# ------------------------------------------------------------------ preview + export
def studio(o_list, path, res=900, az=-32, el=30, samples=64, fill=1.0, ground=True, lens=70, gz=None):
    s = bpy.context.scene; s.render.resolution_x = s.render.resolution_y = res
    pts = np.array([o.matrix_world @ Vector(c) for o in o_list for c in o.bound_box]); lo, hi = pts.min(0), pts.max(0); c = Vector((lo+hi)/2); rad = float(np.linalg.norm(hi-lo))/2
    tmp = []
    def add(d, n): ob = bpy.data.objects.new(n, d); s.collection.objects.link(ob); tmp.append(ob); return ob
    cam = bpy.data.cameras.new('c'); cam.lens = lens; co = add(cam, 'c'); d = rad/math.sin(cam.angle/2)*.92/fill
    a, e = math.radians(az), math.radians(el); dv = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e)))
    co.rotation_euler = dv.to_track_quat('Z', 'Y').to_euler(); s.camera = co; cam.clip_end = 1000; cam.clip_start = .01; co.location = c+dv*d; bpy.context.view_layer.update()
    vs = []
    for o in o_list:
        n = len(o.data.vertices); q = np.empty(n*3, 'f'); o.data.vertices.foreach_get('co', q); q = q.reshape(-1, 3)[::max(1, n//4000)]; mw = np.array(o.matrix_world); vs.append(q @ mw[:3, :3].T+mw[:3, 3])
    loc, _ = co.camera_fit_coords(bpy.context.evaluated_depsgraph_get(), np.concatenate(vs).ravel().tolist()); co.location = loc+dv*(loc-c).length*.09/fill
    def area(az2, el2, dist, size, pw, col):
        l = bpy.data.lights.new('l', 'AREA'); l.size = size*rad; l.energy = pw*rad*rad*10; l.color = col; ob = add(l, 'l')
        a2, e2 = math.radians(az+az2), math.radians(el2); v = Vector((math.sin(a2)*math.cos(e2), -math.cos(a2)*math.cos(e2), math.sin(e2)))
        ob.location = c+v*dist*rad; ob.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
    area(-48, 48, 4, 1.6, 34, (1, .93, .82)); area(65, 25, 4.5, 3, 9, (.72, .84, 1)); area(170, 42, 4, 1.8, 30, (.85, .92, 1))
    w = s.world or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND']
    bg = bg[0] if bg else None
    if bg is None:
        N = NT(w.node_tree); bg = N.node('ShaderNodeBackground'); N.node('ShaderNodeOutputWorld', {0: bg.outputs[0]})
    bg.inputs[0].default_value = (.30, .33, .37, 1); bg.inputs[1].default_value = .55
    if ground:
        if gz is not None: lo[2] = gz
        me = bpy.data.meshes.new('g'); k = rad*30; me.from_pydata([(-k, -k, lo[2]), (k, -k, lo[2]), (k, k, lo[2]), (-k, k, lo[2])], [], [(0, 1, 2, 3)]); g = add(me, 'g')
        gm = bpy.data.materials.new('g'); gm.use_nodes = True
        for n in gm.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Base Color'].default_value = (.16, .155, .15, 1); n.inputs['Roughness'].default_value = .9
        me.materials.append(gm)
    hid = [o for o in s.objects if o not in o_list and o not in tmp and not o.hide_render]
    for o in hid: o.hide_render = True
    s.render.resolution_x = s.render.resolution_y = res; s.cycles.samples = samples; s.cycles.use_denoising = True
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    os.makedirs(os.path.dirname(path), exist_ok=True); s.render.image_settings.file_format = 'JPEG' if path.endswith('jpg') else 'PNG'; s.render.image_settings.quality = 92
    s.render.filepath = path
    with gpu_share(): bpy.ops.render.render(write_still=True)
    for o in tmp: bpy.data.objects.remove(o)
    for o in hid: o.hide_render = False
    s.cycles.use_denoising = False

def export_glb(obs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); sel(obs)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, use_active_scene=True, export_apply=False, export_tangents=False, export_yup=True,
                              export_image_format='WEBP', export_image_quality=92, export_attributes=False, export_vertex_color='NONE', export_extras=False)

def part(obs, name, pivot=(0, 0, 0)):
    """Mark objects as a separate node of the final asset (roof, door, turret head...)."""
    PARTS.setdefault(name, tuple(pivot))
    for o in obs:
        a = o.data.attributes.get('part') or o.data.attributes.new('part', 'INT', 'FACE')
        a.data.foreach_set('value', [list(PARTS).index(name)+1]*len(o.data.polygons))
def split(o):
    if not PARTS or 'part' not in o.data.attributes: return [o]
    ids = np.empty(len(o.data.polygons), 'i'); o.data.attributes['part'].data.foreach_get('value', ids); out = []
    for i, (n, pv) in enumerate([(o.name+'_body', (0, 0, 0))]+[(o.name+'_'+k, v) for k, v in PARTS.items()]):
        if not (ids == i).any(): continue
        me = o.data.copy(); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if ids[f.index] != i], context='FACES'); bm.to_mesh(me); bm.free()
        me.transform(Matrix.Translation(-Vector(pv))); me.name = n; c = bpy.data.objects.new(n, me); c.location = pv; bpy.context.scene.collection.objects.link(c)
        if 'part' in me.attributes: me.attributes.remove(me.attributes['part'])
        out.append(c)
    bpy.data.objects.remove(o); bpy.context.view_layer.update(); return out

def finish(name, cat, tex=2048, pivot='ground', prev=True, draft=False, **st):
    """Join, unwrap, bake, export GLB + textures, render a preview."""
    t0 = time.time(); o = join(objs(), name)
    co = np.empty(len(o.data.vertices)*3, 'f'); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    if pivot == 'centre': o.data.transform(Matrix.Translation(-Vector((co.min(0)+co.max(0))/2)))
    pv = os.path.join(OUT, '_previews', cat, name+'.jpg')
    if draft: studio([o], os.path.join(os.environ.get('PM_DRAFT', OUT), name+'.jpg'), res=700, samples=32, **st); print(f'[draft] {name} tris={tris(o)} {time.time()-t0:.0f}s', flush=True); return o
    unwrap(o); bake(o, tex, os.path.join(OUT, cat, 'textures')); 
    if 'lp' in o.data.attributes: o.data.attributes.remove(o.data.attributes['lp'])
    d = Vector(o.dimensions); nt = tris(o); obl = split(o)
    export_glb(obl, os.path.join(OUT, cat, name+'.glb'))
    if prev: studio(obl, pv, **st)
    info = dict(name=name, category=cat, tris=nt, texture=tex, size_m=[round(x, 3) for x in d], parts=[x.name for x in obl])
    mp = os.path.join(SRC, 'info'); os.makedirs(mp, exist_ok=True); json.dump(info, open(os.path.join(mp, name+'.json'), 'w'))
    print(f'[done] {name} tris={info["tris"]} size={info["size_m"]} {time.time()-t0:.0f}s', flush=True); return obl

def run(table, cat):
    """CLI: blender -b -P file.py -- [draft] [name ...]"""
    import sys, traceback
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; dr = 'draft' in a; a = [x for x in a if x != 'draft']; bad = []
    for n, (fn, tex, *st) in table.items():
        if a and n not in a: continue
        try:
            reset(); CFG['swap'] = (st[0] if st else {}).get('swap'); CFG['k'] = (st[0] if st else {}).get('k', 1.0); R.seed(sum(map(ord, n))*31); fn(); finish(n, cat, tex, draft=dr, **{a_: b_ for a_, b_ in (st[0] if st else {}).items() if a_ not in ('k', 'swap')})
        except Exception: traceback.print_exc(); bad.append(n); print('[FAIL]', n, flush=True)
    print('FAILED:', bad, flush=True)
def import_glb(path):
    """Our small occlusion node group shares its name with the importer's own, bigger one: step aside while it loads."""
    g = bpy.data.node_groups.get('glTF Material Output'); old = None
    if g and 'Iridescence Factor' not in [i.name for i in g.interface.items_tree]: g.name = 'pm_occlusion'; old = g
    bpy.ops.import_scene.gltf(filepath=path)
    if old and old.users == 0: bpy.data.node_groups.remove(old)
