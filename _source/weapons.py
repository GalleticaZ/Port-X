"""Weapons, cut like machined parts: solid blocks, boolean pockets, slots and bores, then a bevel on every edge.
Along X (grip at -X, muzzle or tip at +X), sights up. The origin stays where the game's hand expects it: see GRIP in models.gd.
Human: white shells over graphite, blue accents. Korrath (flamethrower): ash-bone plates and copper bands. Orrun: salvage."""
from pmcore import *
import scrap
from items import wrap, rebar, rags
RX, NY = (0, 90, 0), (0, -1, 0)
def paints():
    mat('ash', pattern='panel', a='#b09a6c', b='#8a764c', scale=2.4, rough=(.42, .62), bump=.3, bdist=.003, edge='#5b5348', edge_metal=1., rust='#5a3a22', rust_amt=.07, dirt='#4a3a26', dirt_amt=.7)
    mat('shell', pattern='panel', a='#c9cacb', b='#a9abad', scale=2.4, rough=(.34, .52), bump=.25, bdist=.002, edge='#63686f', edge_metal=1., dirt='#4d4c4a', dirt_amt=.6)
    mat('navy', pattern='panel', a='#1f4f7a', b='#173c5c', scale=2.4, rough=(.34, .52), bump=.25, bdist=.002, edge='#8b9096', edge_metal=1., dirt='#33322f', dirt_amt=.5)
    mat('burnt', pattern='brushed', a='#6a4a3c', b='#2c2a33', metal=1., rough=(.34, .6), bump=.2, bdist=.002, edge='#c58a5c', edge_metal=1., dirt='#15120f', dirt_amt=.7)
    mat('polymer', pattern='noise', a='#26282b', b='#1b1c1e', scale=26, rough=(.62, .8), bump=.35, bdist=.0008, edge='#55585c', edge_amt=.35, dirt='#4a4238', dirt_amt=.4)
    mat('honed', pattern='brushed', a='#c6cace', b='#a4a9ae', metal=1., rough=(.14, .28), bump=.06, bdist=.001, edge='#f2f4f5', edge_metal=1., dirt_amt=.15)
    mat('forged', pattern='hammered', a='#4b4e53', b='#303236', metal=1., rough=(.36, .56), bump=.3, bdist=.002, edge='#aeb3b8', edge_metal=1., dirt_amt=.4)
# ------------------------------------------------------------------ cutting tools
def _ex(poly, y0, y1):
    bm = bmesh.new(); A = [bm.verts.new((x, y0, z)) for x, z in poly]; B = [bm.verts.new((x, y1, z)) for x, z in poly]; bm.faces.new(A); bm.faces.new(B[::-1])
    for i in range(len(A)): j = (i+1) % len(A); bm.faces.new([A[j], A[i], B[i], B[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free(); return me
def _cy(p, q, r, seg=24):
    p, q = Vector(p), Vector(q); d = q-p; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=d.length); me = bpy.data.meshes.new('k'); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Translation((p+q)/2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); return me
def slot(x, z, w, h, a=0., n=5):
    """round-ended slot, w long, h high, turned a degrees"""
    r = h/2; s = max(0, w/2-r); P = [(s+r*math.cos(t), r*math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, n+1)]+[(-s-r*math.cos(t), -r*math.sin(t)) for t in np.linspace(-math.pi/2, math.pi/2, n+1)]
    if s < 1e-6: P = P[:-1][:n]+P[n+1:-1]
    c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(x+u*c-v*d, z+u*d+v*c) for u, v in P]
def rect(x, z, w, h, c=0., a=0.):
    P = chamf(w, h, c) if c else [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]; k, d = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(x+u*k-v*d, z+u*d+v*k) for u, v in P]
def part_(me, cuts=(), m='graphite', b=.002, seg=2, M=None, smooth=32, slim=None, add=()):
    """block minus cutters, bevelled. cuts: ('t', poly) right through · ('p', poly, half, depth) a pocket on both flanks, half = half width of the block · ('m', mesh)"""
    sc = bpy.context.scene.collection; o = bpy.data.objects.new('w', me); sc.objects.link(o); K = []
    def tool(me2, op='DIFFERENCE'): k = bpy.data.objects.new('k', me2); sc.objects.link(k); K.append(k); q = o.modifiers.new('b', 'BOOLEAN'); q.operation = op; q.object = k; q.solver = 'EXACT'
    for c in add: tool(c, 'UNION')
    for c in cuts:
        if c[0] == 't': tool(_ex(c[1], -.3, .3))
        elif c[0] == 'p': [tool(_ex(c[1], *sorted((s*(c[2]-c[3]), s*(c[2]+.05))))) for s in (1, -1)]
        else: tool(c[1])
    bpy.context.view_layer.update(); r = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); r.materials.clear(); r.attributes.active_color_index = -1
    for x in [o]+K: d = x.data; bpy.data.objects.remove(x); bpy.data.meshes.remove(d)
    bm = bmesh.new(); bm.from_mesh(r); bpy.data.meshes.remove(r); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.2), verts=bm.verts, edges=bm.edges)
    if slim:       # narrower towards the top and bottom edges: nothing machined for the hand is a plain slab
        z0, z1, k = slim
        for v in bm.verts: t = max(0, (v.co.z-z1)/max(k, 1e-6), (z0-v.co.z)/max(k, 1e-6)); v.co.y *= 1-.42*min(1, t)
    bev(bm, b, seg, 28); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); return frombm(bm, 'w', m, M, smooth=smooth)
def block(poly, th, cuts=(), m='graphite', b=.002, **k): return part_(_ex(poly, -th/2, th/2), cuts, m, b, **k)
def pipe_(x0, x1, r, ri, z=0., m='iron_dark', cuts=(), b=.0012, seg=28, y=0.):
    """hollow barrel or shroud along X"""
    return part_(_cy((x0, y, z), (x1, y, z), r, seg), [('m', _cy((x0-.01, y, z), (x1+.01, y, z), ri, seg))]+list(cuts), m, b, smooth=40)
def octo(x0, x1, w, h, c, z=0., ri=0., m='shell', cuts=(), b=.002, bore=None):
    """eight-sided shroud along X"""
    P = chamf(w, h, c); bm = bmesh.new(); A = [bm.verts.new((x0, u, z+v)) for u, v in P]; B = [bm.verts.new((x1, u, z+v)) for u, v in P]; bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new([A[(i+1) % 8], A[i], B[i], B[(i+1) % 8]]) for i in range(8)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('o'); bm.to_mesh(me); bm.free(); return part_(me, ([('m', _cy((x0-.01, 0, z), (x1+.01, 0, z), ri, 28))] if ri else [])+list(cuts), m, b)
def screws(P, y, r=.0045, m='steel'):
    for x, z in P:
        for s in (1, -1): part_(_cy((x, s*(y-.002), z), (x, s*(y+.0016), z), r, 14), [('m', _cy((x, s*(y+.0004), z), (x, s*(y+.004), z), r*.55, 6))], m, .0004, seg=1)
def ring(x, r, w, z=0., m='copper', t=.004, y=0.): return lathe([(r-t, -w/2), (r, -w/2+.001), (r, w/2-.001), (r-t, w/2)], 28, (x, y, z), RX, m, b=.0008)
def grip(x, z, h=.105, m='polymer', lean=17, th=.034, core='graphite'):
    """pistol grip: swell for the palm, finger grooves in front, chequered flanks"""
    F = [(.024, 0), (.0215, -.018), (.0265, -.030), (.0205, -.043), (.0255, -.055), (.0195, -.068), (.0240, -.080), (.0225, -h)]; Bk = [(-.026, -h-.004), (-.0300, -.080), (-.0335, -.050), (-.0290, -.022), (-.0380, -.004), (-.030, .004)]
    with track() as g:
        block(F+Bk, th, (), m, .0075, seg=4, smooth=60)
        for s in (1, -1): [block(rect(-.004, -.026-.0105*i, .036, .0052, .0018, -6), .0022, m=core, b=.0006, seg=1, M=Matrix.Translation((0, s*(th/2+.0002), 0))) for i in range(6)]
        block(rect(-.002, -h-.006, .052, .010, .002, 2), th*.94, m=core, b=.002)
    group_xf(g.o, Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(lean), 4, 'Y'))
def trigger(x, z, m='iron_dark', w=.066, d=.044):
    part_(_ex([(x-.006, z+.004), (x-.004, z-d*.62), (x+.010, z-d), (x+w-.014, z-d), (x+w, z-d*.55), (x+w+.002, z+.004)], -.006, .006), [('t', [(x-.0006, z+.010), (x+.0006, z-d*.58), (x+.012, z-d+.0052), (x+w-.016, z-d+.0052), (x+w-.0055, z-d*.52), (x+w-.0035, z+.010)])], m, .0014)
    tube([(x+.027, 0, z+.004), (x+.022, 0, z-.012), (x+.025, 0, z-.024), (x+.031, 0, z-.031)], [.0038, .0036, .0032, .0026], 'steel', 10, flat=.9)
def rail(x0, x1, z, w=.021):
    """accessory rail with real cross slots"""
    n = int((x1-x0)/.0105); part_(_ex([(x0, z), (x1, z), (x1-.002, z+.0105), (x0+.002, z+.0105)], -w/2, w/2), [('t', rect(x0+(i+.75)*.0105, z+.0092, .0050, .0060)) for i in range(n-1)], 'polymer', .0007, seg=1)
# ------------------------------------------------------------------ rifle
def rifle():
    """magnetic rifle of the human cities: two rails inside a slotted shroud, copper coils seen through the slots"""
    paints(); y = .023
    block([(-.185, .012), (-.150, -.026), (-.012, -.030), (.020, -.030), (.030, -.040), (.112, -.040), (.128, -.022), (.262, -.016), (.286, .004), (.286, .040), (-.185, .040)], .046, [('p', slot(-.052, .012, .070, .0150), y, .0035), ('p', rect(.205, .012, .100, .026, .006), y, .0050), ('t', slot(.1500, -.006, .020, .008)), ('p', rect(-.142, .012, .040, .030, .005), y, .0025)], 'graphite', .0022)       # lower receiver
    for i in range(5): block(rect(.169+i*.018, .012, .0055, .026, 0, 24), .0385, m='polymer', b=.0008, seg=1)       # cooling fins in the pocket
    block([(-.192, .038), (.300, .038), (.318, .050), (.306, .068), (.225, .084), (-.120, .084), (-.178, .072), (-.196, .056)], .050, [('p', slot(.050, .061, .105, .0165), .025, .008), ('p', rect(-.110, .060, .070, .014, .004), .025, .0020), ('p', [(.200, .046), (.290, .050), (.276, .064), (.200, .072)], .025, .0018), ('t', slot(-.170, .055, .014, .006))], 'shell', .0030, slim=(.02, .074, .012))       # upper shell with ejection port
    block(slot(.050, .061, .098, .0120), .0385, m='steel', b=.0010); block(rect(.028, .061, .020, .0100, .002), .0410, m='iron_dark', b=.0008)                                      # bolt behind the port
    for s in (1, -1): glow((-.140, s*.0235, .060), (-.082, s*.0235, .060), .0042, 'cyan', .0016)
    block([(.204, .049), (.286, .0525), (.274, .0615), (.204, .0690)], .0480, m='navy', b=.0010)
    # the accelerator: rails, coils, shroud
    for z in (.052, .022): block(rect(.500, z, .430, .0085, .001), .012, m='steel', b=.0010)
    pipe_(.27, .745, .0098, .0062, .037, 'burnt')
    for i in range(9): coil((.322+i*.037, 0, .037), .0192, 4.6, .0048, 'copper', .0024, 'X', 5, 12); ring(.319+i*.037, .0212, .0045, .037, 'polymer', .010)
    S = [('t', slot(.345+i*.060, .037, .040, .0190)) for i in range(5)]
    T = [('m', part_top(.345+i*.060)) for i in range(5)]; octo(.292, .628, .050, .062, .015, .037, .0235, 'shell', S+T, .0020)
    octo(.300, .345, .054, .066, .016, .037, .024, 'navy', b=.0016); octo(.618, .640, .054, .066, .016, .037, .012, 'graphite', b=.0020)
    block([(.330, .000), (.560, .000), (.572, -.006), (.548, -.020), (.500, -.022), (.485, -.016), (.392, -.016), (.378, -.024), (.342, -.020)], .036, [('p', rect(.440, -.006, .070, .006, .002), .018, .003)], 'polymer', .0038, seg=3)                                  # hand stop
    pipe_(.660, .755, .0180, .0085, .037, 'graphite', [('m', _cy((.683+i*.021, -.05, .037+q*.0), (.683+i*.021, .05, .037), .0058, 14)) for i in range(3) for q in (0,)]+[('m', _cy((.683+i*.021, 0, .0), (.683+i*.021, 0, .1), .0048, 14)) for i in range(3)], .0014); ring(.654, .0165, .012, .037, 'steel', .006)
    # sight: hollow hood, lens, dot emitter
    rail(-.150, .235, .0830); block([(-.040, .094), (.070, .094), (.080, .104), (.076, .140), (.066, .1445), (.018, .1445), (-.006, .116), (-.044, .112)], .040, [('m', octo_cut(.012, .10, .028, .032, .1245))], 'graphite', .0022); block(rect(.060, .1245, .002, .031), .027, m='glass', b=.0003, seg=1); block(rect(-.020, .1175, .018, .006, .001), .018, m='polymer', b=.0008); screws([(-.026, .102), (.052, .102)], .020, .0040)
    cyl(.0025, .004, (.058, 0, .1245), RX, 'redglow', seg=10, b=0); block([(.225, .092), (.232, .092), (.230, .110), (.227, .110)], .010, m='polymer', b=.0008)
    # furniture
    grip(-.092, -.018); trigger(-.060, -.026); screws([(-.165, .026), (-.020, -.014), (.118, .024), (.262, .018)], .0230)
    block([(-.182, .064), (-.182, .020), (-.232, .010), (-.300, -.020), (-.372, -.066), (-.474, -.088), (-.474, .060), (-.330, .066)], .030, [('t', [(-.262, .030), (-.300, .002), (-.372, -.040), (-.440, -.056), (-.440, .012), (-.330, .030)]), ('p', slot(-.390, .042, .090, .008), .015, .0025)], 'graphite', .0045, seg=3)
    block([(-.420, .058), (-.262, .064), (-.250, .078), (-.262, .086), (-.408, .080), (-.424, .070)], .034, [('p', slot(-.336, .073, .110, .005), .017, .002)], 'shell', .0045, seg=3)                                   # cheek rest
    part_(_ex([(-.490, .064), (-.472, .066), (-.472, -.094), (-.486, -.092), (-.492, -.040)], -.019, .019), [('m', _ex(rect(-.4925, .050-.014*i, .0070, .0050), -.03, .03)) for i in range(10)], 'rubber', .0022); pipe_(-.232, -.176, .0150, .004, .048, 'iron_dark')
    # magazine: battery and slugs in one block
    M = Matrix.Translation((.071, 0, -.036)) @ Matrix.Rotation(math.radians(-9), 4, 'Y'); block([(-.034, .012), (.034, .012), (.038, -.082), (.034, -.092), (-.030, -.094), (-.036, -.084)], .029, [('p', rect(0, -.036, .014, .062, .004), .0145, .0030)]+[('p', rect(q, -.036, .0045, .066, .001), .0145, .0018) for q in (-.019, .019)], 'graphite', .0030, M=M); block(rect(.002, -.090, .076, .010, .003), .033, m='polymer', b=.0025, M=M)
    for s in (1, -1): glow(M @ Vector((0, s*.0122, -.010)), M @ Vector((0, s*.0122, -.062)), .0070, 'cyan', .0016)
    for s in (1, -1): block(slot(-.030, .0, .024, .0070, 35), .004, m='steel', b=.0010, M=Matrix.Translation((0, s*.0240, .012))); tube([(-.445, s*.016, .046), (-.452, s*.024, .036), (-.452, s*.024, .018), (-.445, s*.016, .008)], .0024, 'steel', 8)
    block([(.120, .066), (.150, .066), (.156, .074), (.124, .074)], .066, m='iron_dark', b=.0020)                                          # charging handle
def part_top(x): return _ex2(slot(x, 0, .034, .0120), 0., .2)
def _ex2(poly, z0, z1): me = _ex(poly, z0, z1); me.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); return me      # cutter that falls from above: (x, y) outline
def octo_cut(x0, x1, w, h, z):
    P = chamf(w, h, .005); me = _ex([(u, v) for u, v in P], x0, x1); me.transform(Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, z), (0, 0, 0, 1)))); me.flip_normals(); return me
# ------------------------------------------------------------------ flamethrower
def flamethrower():
    """Ashen Legion projector: bone-coloured plates, copper bands, perforated heat shroud, pilot flame under the nozzle; tanks on a back frame"""
    paints(); y = .030
    block([(-.180, .010), (-.150, -.018), (.120, -.022), (.200, -.012), (.226, .010), (.226, .052), (.200, .072), (-.150, .072), (-.180, .050)], .058, [('p', rect(.030, .000, .150, .020, .006), .029, .006), ('t', slot(.165, .004, .022, .012)), ('p', slot(-.128, .020, .036, .014), .029, .004)], 'gunmetal', .0030)
    block([(-.166, .030), (.150, .024), (.214, .034), (.214, .056), (.180, .084), (.110, .092), (-.110, .092), (-.158, .078), (-.172, .056)], .068, [('p', slot(-.060+.026*i, .052, .034, .0090, 62), .034, .007) for i in range(4)]+[('p', [(.100, .040), (.196, .046), (.176, .070), (.112, .076)], .034, .0022)], 'ash', .0040, seg=3, slim=(.0, .080, .014))
    for i in range(4): block(slot(-.060+.026*i, .052, .032, .0074, 62), .050, m='plasma', b=.0006, seg=1)
    screws([(-.148, .046), (-.140, .070), (.092, .034), (.190, .046)], .034, .0056, 'copper')
    # nozzle: inner tube, igniter ring, perforated copper shroud
    pipe_(.200, .555, .0190, .0135, .044, 'burnt'); lathe([(.0135, 0), (.026, .004), (.034, .040), (.034, .052), (.030, .052), (.022, .010), (.0135, .008)], 28, (.548, 0, .044), RX, 'burnt', b=.0008)
    H = [('m', _cy((.332+.030*i, .2*math.cos(a), .044+.2*math.sin(a)), (.332+.030*i, 0, .044), .0088, 14)) for i in range(7) for a in [(k+.5*(i % 2))*math.pi/4 for k in range(8)]]; pipe_(.300, .548, .0410, .0365, .044, 'copper', H, .0010, 40)
    for x, w in ((.298, .022), (.424, .010), (.550, .018)): ring(x, .0445, w, .044, 'gunmetal' if w > .012 else 'ash', .010)
    for i in range(6): a = i*math.pi/3; block(rect(.5735, 0, .034, .010, .003), .005, m='gunmetal', b=.0010, M=Matrix.Translation((0, 0, .044)) @ Matrix.Rotation(a, 4, 'X') @ Matrix.Translation((0, 0, .0425)))
    lathe([(0, 0), (.0125, 0), (.0100, .030), (0, .044)], 18, (.520, 0, .044), RX, 'plasma')
    tube([(.150, 0, -.014), (.230, 0, -.022), (.420, 0, -.022), (.520, 0, -.016), (.566, 0, -.002)], .0052, 'copper', 10); lathe([(.0048, 0), (.0085, .002), (.0085, .026), (.0050, .030)], 14, (.560, 0, -.004), (0, 62, 0), 'gunmetal'); lathe([(0, 0), (.0050, .002), (.0018, .024), (0, .026)], 12, (.572, 0, .003), (0, 62, 0), 'plasma')
    for x in (.300, .424, .548): block(rect(x, -.011, .012, .030, .002), .012, m='gunmetal', b=.0014)
    # regulator bottle under the body, valve wheel, gauge
    lathe([(0, -.075), (.014, -.074), (.0235, -.062), (.0235, .060), (.014, .074), (0, .075)], 24, (.150, 0, -.047), RX, 'ash', b=.001); [ring(x, .0255, .010, -.047, 'copper', .006) for x in (.108, .192)]; block([(.120, -.030), (.180, -.030), (.174, -.014), (.126, -.014)], .026, m='gunmetal', b=.0020)
    for s in (1, -1): lathe([(0, 0), (.0175, 0), (.0175, .008), (.0145, .010), (.0145, .007), (0, .007)], 24, (-.1285, s*.0275, .020), (s*-90, 0, 0), 'copper'); cyl(.0138, .001, (-.1285, s*.0350, .020), (90, 0, 0), 'whiteglow', seg=20, b=0); block(rect(0, .005, .0020, .012), .0012, m='black', b=0, seg=1, M=Matrix.Translation((-.1285, s*.0358, .018)) @ Matrix.Rotation(.7, 4, 'Y'))
    tube([(-.120, 0, .088), (-.112, 0, .124), (-.070, 0, .138), (.060, 0, .138), (.104, 0, .124), (.112, 0, .088)], .0090, 'gunmetal', 12); wrap(-.066, .056, .0105, 'leather_dark', rr=.0045, z=.138)
    grip(-.080, -.010, .112, 'polymer', 17, .038, 'gunmetal'); trigger(-.046, -.018, 'gunmetal', .064, .046)
    block([(.232, -.026), (.276, -.026), (.272, -.092), (.262, -.104), (.244, -.104), (.234, -.092)], .032, [('p', rect(.254, -.045-.014*i, .030, .006, .001), .016, .0025) for i in range(4)], 'polymer', .0060, seg=3)
    # hose to the back: ends at the frame (the game leaves out everything between the gun and the tanks)
    tube([(-.176, 0, .034), (-.262, 0, .018), (-.350, .080, -.080), (-.330, .240, -.098), (-.250, .350, -.050), (-.180, .430, -.004), (-.095, .460, .010)], .0150, 'rubber', 14, n=12); lathe([(.0165, 0), (.0215, .003), (.0215, .026), (.0165, .030)], 8, (-.172, 0, .034), (0, -96, 0), 'copper', b=.001)
    for i in range(6): lathe([(.0155, -.0032), (.0182, 0), (.0155, .0032)], 16, (-.208-.0085*i, 0, .029-.0022*i), (0, -78, 0), 'gunmetal')
    with track() as g:          # built standing up, tanks towards -X
        for s in (1, -1): block([(-.200, .110), (.200, .110), (.205, .090), (-.205, .090)], .016, [('t', slot(-.12+.08*i, .100, .030, .008)) for i in range(4)], 'gunmetal', .0020, M=Matrix.Translation((.060, 0, 0)) @ Matrix(((0, 1, 0, 0), (0, 0, s, 0), (1, 0, 0, 0), (0, 0, 0, 1))))       # side stringers
        for z in (-.165, 0, .165): block(rect(.060, z, .022, .030, .004), .220, m='gunmetal', b=.0025)
        block(rect(0, 0, .230, .300, .040), .016, [('t', slot(0, -.090+.060*i, .110, .018)) for i in range(4)], 'leather_dark', .0060, seg=3, M=Matrix.Translation((.084, 0, 0)) @ Matrix.Rotation(math.pi/2, 4, 'Z'))
        for s in (-1, 1):
            Y_ = s*.080; lathe([(0, -.225), (.036, -.222), (.062, -.200), (.070, -.170), (.070, .165), (.062, .196), (.038, .218), (.020, .222), (.020, .240), (0, .240)], 36, (-.022, Y_, 0), m='ash', b=.0010)
            for z in (-.150, .0, .148): lathe([(.069, -.013), (.0755, -.011), (.0755, .011), (.069, .013)], 36, (-.022, Y_, z), m='copper', b=.0010); block(rect(0, 0, .022, .018, .003), .016, m='gunmetal', b=.0020, M=Matrix.Translation((-.098, Y_, z)) @ Matrix.Rotation(math.pi/2, 4, 'Z'))
            block(slot(0, 0, .096, .020), .012, m='gunmetal', b=.0025, M=Matrix.Translation((-.0885, Y_, -.075)) @ Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))); block(slot(0, 0, .080, .008), .016, m='plasma', b=.0008, M=Matrix.Translation((-.0885, Y_, -.075)) @ Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1))))      # level window
            lathe([(.011, 0), (.026, .001), (.026, .009), (.011, .010)], 8, (-.022, Y_, .240), m='gunmetal', b=.001); tube([(-.022, Y_, .250), (-.022, Y_, .282), (-.022, Y_*.55, .296), (-.022, 0, .296)], .0095, 'copper', 12)
            tube([(.094, s*.075, .160), (.160, s*.092, .150), (.200, s*.100, .020), (.170, s*.096, -.120), (.094, s*.075, -.165)], .020, 'leather_dark', 8, flat=.20, up=(1, 0, 0)); block(rect(0, 0, .046, .030, .003), .006, [('t', rect(0, 0, .032, .017))], 'copper', .0012, M=Matrix.Translation((.2010, s*.0990, .030)) @ Matrix.Rotation(math.pi/2, 4, 'Z'))
        block(rect(0, .296, .044, .042, .008), .050, m='gunmetal', b=.0040, M=Matrix.Translation((-.022, 0, 0)) @ Matrix.Rotation(math.pi/2, 4, 'Z')); lathe([(.006, 0), (.006, .020), (.026, .020), (.028, .024), (.026, .028), (0, .028)], 8, (-.046, 0, .296), (0, -90, 0), 'crimson', b=.0010)
        block([(-.060, -.215), (.060, -.215), (.050, -.185), (-.050, -.185)], .060, m='gunmetal', b=.0040, M=Matrix.Translation((-.010, 0, 0)) @ Matrix.Rotation(math.pi/2, 4, 'Z'))
    group_xf(g.o, TRS((.12, .46, .0), (0, 90, 0)))
# ------------------------------------------------------------------ hand cannon
def hand_cannon():
    """Orrun hand cannon: a thick pipe breech-loader held together with bands, chain and welds"""
    paints(); Z = .034
    pipe_(.060, .372, .0400, .0290, Z, 's_rust', [('m', _cy((.345, -.1, Z), (.345, .1, Z), .0075, 14)), ('m', _cy((.345, 0, -.1), (.345, 0, .2), .0075, 14))], .0016, 36)
    lathe([(.029, 0), (.0465, 0), (.0500, .006), (.0500, .026), (.0460, .034), (.0460, .040), (.0530, .046), (.0560, .070), (.0520, .080), (.0350, .080), (.0290, .070)], 36, (.300, 0, Z), RX, 's_iron', b=.0012)      # flared muzzle
    for x, w, m in ((.088, .020, 's_iron'), (.150, .014, 's_steel'), (.215, .014, 's_iron'), (.272, .012, 's_steel')):
        ring(x, .0455, w, Z, m, .008); block(rect(x, Z+.0475, w, .015, .002), .014, m=m, b=.0015); part_(_cy((x, -.0120, Z+.0480), (x, .0120, Z+.0480), .0042, 6), m='s_rust', b=.0004, seg=1)
    cyl(.0285, .004, (.110, 0, Z), RX, 'amber', seg=24, b=0)
    block([(-.112, .060), (-.088, .084), (.060, .088), (.086, .070), (.086, -.012), (.060, -.026), (-.030, -.034), (-.090, -.014), (-.118, .020)], .066, [('p', slot(.018, .036, .060, .020), .033, .010), ('p', rect(-.070, .052, .040, .022, .005), .033, .003), ('t', slot(-.098, .034, .010, .012))], 's_iron', .0045, seg=2, slim=(-.02, .078, .016))
    block(slot(.018, .036, .054, .016), .0500, m='amber', b=.0010); [scrap.weld((.084, s*.034, -.008), (.084, s*.036, .068), .0038) for s in (1, -1)]
    for s in (1, -1):
        F = 0 if s < 0 else 180
        for x, z, w, h, r_, m in ((-.058, .024, .072, .052, 7, 's_rust' if s < 0 else 's_mustard'), (.050, .066, .064, .028, -5, 's_teal' if s < 0 else 's_rust'), (.050, .000, .070, .030, 4, 's_iron')): scrap.patch(w, h, TRS((x, s*.0345, z), (0, r_, F)), .0055, m, riv=True, b=.0010)
        rebar((.060, s*.050, Z-.018), (.296, s*.050, Z-.018), .0062); scrap.weld((.140, s*.047, Z-.014), (.160, s*.047, Z-.014), .0040); scrap.weld((.262, s*.047, Z-.014), (.284, s*.047, Z-.014), .0040)
    # three shells in a welded clip, hammer, sight
    block([(-.014, .084), (.112, .080), (.108, .092), (-.010, .096)], .036, m='s_rust', b=.0020)
    for i in range(3): x = .012+i*.036; lathe([(0, 0), (.0150, 0), (.0150, .004), (.0132, .006), (.0132, .034), (.0110, .042), (.0060, .050), (0, .052)], 20, (x, 0, .092), m='brass', b=.0006); ring_z(x, 0, .112, .0142, .006, 's_mustard')
    block([(-.098, .066), (-.082, .070), (-.090, .104), (-.112, .118), (-.124, .112), (-.108, .096)], .013, m='s_steel', b=.0025); scrap.cog(.024, .010, TRS((-.090, -.036, .066)), 9, 's_rust'); block([(.340, .086), (.362, .086), (.354, .110), (.348, .110)], .008, m='s_iron', b=.0014)
    # grip for a big hand: slab of wood with taped cloth, steel butt with a spike
    block([(-.096, -.004), (-.026, -.026), (-.034, -.060), (-.040, -.100), (-.054, -.180), (-.128, -.170), (-.120, -.110), (-.118, -.060)], .034, m='wood_dark', b=.0085, seg=4); block([(-.134, -.166), (-.050, -.180), (-.054, -.198), (-.082, -.204), (-.142, -.188)], .044, m='s_iron', b=.0035)
    d = Vector((-.026, 0, -.16)).normalized()
    for i in range(10): q = Vector((-.076, 0, -.050))+d*i*.0108; tube([q+Vector((math.cos(a)*.0445, math.sin(a)*.0205, math.sin(a+i)*.0022)) for a in [k*.5236 for k in range(12)]], .0062, 's_rag' if i % 4 else 'fabric_red', 6, n=2, closed=True)
    part_(_ex([(-.026, -.022), (-.030, -.072), (-.012, -.094), (.044, -.094), (.062, -.074), (.064, -.020)], -.007, .007), [('t', [(-.018, -.016), (-.021, -.068), (-.008, -.085), (.040, -.085), (.053, -.070), (.055, -.014)])], 's_rust', .0016); tube([(.022, 0, -.022), (.014, 0, -.044), (.020, 0, -.062), (.030, 0, -.070)], [.0056, .0052, .0046, .0038], 's_steel', 10)
    chain((-.092, -.036, -.180), (-.060, -.044, .010), .05, .0085, 's_iron'); cable((-.080, .036, .058), (.150, .052, .066), .024, .0042, 's_copper')
def ring_z(x, y, z, r, w, m): return lathe([(r-.003, -w/2), (r, -w/2), (r, w/2), (r-.003, w/2)], 20, (x, y, z), m=m)
def chain(p, q, sag=.05, r=.009, m='s_iron'):
    """hanging chain, links turned a quarter each"""
    p, q = Vector(p), Vector(q); P = [p.lerp(q, t)-Vector((0, 0, 4*sag*t*(1-t))) for t in np.linspace(0, 1, 60)]; L = [0.]
    for a, b in zip(P, P[1:]): L.append(L[-1]+(b-a).length)
    n = max(2, round(L[-1]/(r*2.05)))
    for i in range(n):
        s = (i+.5)/n*L[-1]; k = min(58, int(np.searchsorted(L, s))); d = (P[k+1]-P[max(0, k-1)]).normalized(); M = Matrix.Translation(P[k]) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Rotation(i % 2*1.5708+.25, 4, 'X')
        o = tube([(r*1.45*c+(r*.42 if c > 0 else -r*.42)*0, r*.78*s_, 0) for c, s_ in [(math.cos(a), math.sin(a)) for a in np.linspace(0, 6.2832, 10, endpoint=False)]], r*.27, m, 6, n=1, closed=True); o.data.transform(M)
# ------------------------------------------------------------------ blades and hafts
def steel(ctr, up, dn, th, m='honed', n=48, sect='single', bev_=.45, back=0., full=0., glow_=None, gw=.10, smooth=14, edge=None):
    """Blade swept along ctr(t)->(x, z). up/dn(t) = height above and below that line (dn is the cutting side). sect: single, double.
    bev_ = share of the height taken by the cutting bevel, full = depth of the fuller (share of the thickness), glow_ = paint of a heated edge."""
    f = lambda q, t: q(t) if callable(q) else q; R_ = []; G = []
    for i in range(n+1):
        t = i/n; c = Vector(ctr(t)); d = Vector(ctr(min(1, t+.004)))-Vector(ctr(max(0, t-.004))); d.normalize(); N = Vector((-d.y, d.x)); u, w = max(2e-4, f(up, t)), max(2e-4, f(dn, t)); h = f(th, t)/2; H = u+w
        if sect == 'single': S = [(u, 0), (u-.05*H, .72*h), (u-.16*H, h), (u-.24*H, h*(1-full)), (u-.36*H, h*(1-full)), (u-.44*H, h), (-w+bev_*H, h), (-w+gw*H*.0+.035*H, h*.13), (-w, 0)]
        else: S = [(u, 0), (u-.03*H, h*.12), (u-bev_*.5*H, h), (.10*H+(u-w)/2, h), (.05*H+(u-w)/2, h*(1-full)), (-.05*H+(u-w)/2, h*(1-full)), (-.10*H+(u-w)/2, h), (-w+bev_*.5*H, h), (-w+.03*H, h*.12), (-w, 0)]
        P = [(c+N*a, y) for a, y in S]; R_.append([(p.x, y, p.y) for p, y in P]+[(p.x, -y, p.y) for p, y in P[-2:0:-1]])
        if glow_: q = [(-w-.0012, 0), (-w+.004, h*.13+.0013), (-w+gw*H, h*(.13+.87*min(1, gw/bev_))+.0007), (-w+gw*H, 0)]; G.append([((c+N*a).x, y, (c+N*a).y) for a, y in q]+[((c+N*a).x, -y, (c+N*a).y) for a, y in q[2:0:-1]])
    def loft(Q, m_):
        bm = bmesh.new(); V = [[bm.verts.new(p) for p in r] for r in Q]; k = len(Q[0])
        for A, B in zip(V, V[1:]):
            for j in range(k): bm.faces.new([A[j], A[(j+1) % k], B[(j+1) % k], B[j]]).material_index = int(bool(edge) and Q is R_ and sect == 'single' and 6 <= j <= 9)
        bm.faces.new(V[0]); bm.faces.new(V[-1]); o = frombm(bm, 'blade', m_, smooth=smooth)
        if edge and Q is R_: o.data.materials.append(pal(edge))
        return o
    loft(R_, m)
    if glow_: loft(G[2:-2], glow_)
def inset(P, w):
    """polygon moved inwards by w (a number, or one per corner)"""
    A = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(P, P[1:]+P[:1])); sg = 1 if A > 0 else -1; o = []; n = len(P)
    for i in range(n):
        a, b, c = Vector(P[i-1]), Vector(P[i]), Vector(P[(i+1) % n]); d1, d2 = (b-a).normalized(), (c-b).normalized(); n1, n2 = Vector((-d1.y, d1.x))*sg, Vector((-d2.y, d2.x))*sg; q = n1+n2; k = w[i] if hasattr(w, '__len__') else w; q = q/max(.35, q.dot(n1)) if q.length > 1e-6 else n1; o.append(tuple(b+q*k))
    return o
def narrow(P):
    """how wide the outline is at each corner: distance to the edges that do not touch it"""
    o = []; n = len(P)
    for i in range(n):
        p = Vector(P[i]); d = 9.
        for j in range(n):
            if j in (i, (i-1) % n): continue
            a, b = Vector(P[j]), Vector(P[(j+1) % n]); e = b-a; t = max(0, min(1, (p-a).dot(e)/max(e.length_squared, 1e-12))); q = (p-a-e*t).length; l = min((p-a).length, (p-b).length)
            if abs(j-i) in (1, n-1) or (j+1) % n == (i-1) % n: # next edge but one: only counts when the outline doubles back
                if min(p.x-min(P)[0], max(P)[0]-p.x) > .004 or l > .004: continue
            d = min(d, q)
        o.append(d)
    return o
def wedge(poly, th, w, m='honed', rim=.06, M=None, smooth=12, edge=None):
    """plate ground to an edge all round: axe heads, fins, flanges, spear points. w = bevel width (number or one per corner)"""
    n = len(poly); D_ = narrow(poly); W_ = list(w) if hasattr(w, '__len__') else [w]*n; I = inset(poly, [min(a, .45*d) for a, d in zip(W_, D_)]); H_ = [min(1, d/(.6*th)+.03) for d in D_]; bm = bmesh.new(); r = th*rim/2; L = [[bm.verts.new((x, y*h, z)) for (x, z), h in zip(Q, H_)] for Q, y in ((I, -th/2), (poly, -r), (poly, r), (I, th/2))]
    for A, B in zip(L, L[1:]):
        for i in range(n): j = (i+1) % n; bm.faces.new([A[i], A[j], B[j], B[i]]).material_index = int(bool(edge) and min(W_[i], W_[j]) > .4*max(W_))
    bm.faces.new(L[0]); bm.faces.new(L[3]); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); o = frombm(bm, 'wedge', m, M, smooth=smooth)
    if edge: o.data.materials.append(pal(edge))          # freshly ground bevel
    return o
def X_(a, x=0.): return Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(a, 4, 'X')
def fan(n, f, a0=0., x=0.): return [f(X_(a0+i*2*math.pi/n, x), i) for i in range(n)]
def prof(P, x=0., m='iron_dark', seg=24, back=False, b=.0008, smooth=35): return lathe(P, seg, (x, 0, 0), (0, -90 if back else 90, 0), m, b=b, smooth=smooth)      # turned part along X: (radius, distance)
def haft(x0, x1, r=.016, m='forged', seg=20, swell=.0): return tube([(x0+(x1-x0)*t, 0, 0) for t in np.linspace(0, 1, 13)], [r*(1+swell*math.sin(t*math.pi)) for t in np.linspace(0, 1, 13)], m, seg, raw=True, smooth=35)
def gem(x, z, y, r, m='cyan', fr='forged'):
    for s in (1, -1): lathe([(r*.96, -.004), (r*1.4, -.004), (r*1.4, .0015), (r*1.2, .0035), (r*.96, .0028)], 24, (x, s*y, z), (s*-90, 0, 0), fr); lathe([(r, 0), (r*.8, r*.22), (r*.4, r*.36), (0, r*.4)], 24, (x, s*y, z), (s*-90, 0, 0), m, smooth=60)
def leaf_(L, w, k=.35, n=14): # spear point outline: widest at k
    f = lambda t: w*(math.sin(t/k*math.pi/2)**.8 if t < k else ((1-t)/(1-k))**.85); T = np.linspace(.0, 1, n); U = [(L*t, max(.0004, f(max(t, .10)))) for t in T]; return U+[(x, -z) for x, z in U[::-1]]
# ------------------------------------------------------------------ humans: city steel, white shells, blue accents
def sword():
    paints(); c = lambda t: (.045+.735*t, .010*t*t); steel(c, lambda t: .024*(1-max(0, (t-.90)/.10)**2.2)+.0003, lambda t: .022*(1-max(0, (t-.80)/.20)**1.7)+.0003, lambda t: .0074-.0030*t, full=.42, bev_=.40, glow_='cyan', gw=.07)
    block([(.030, .030), (.150, .030), (.170, .018), (.160, -.002), (.120, -.014), (.030, -.016)], .0125, [('p', slot(.095, .010, .070, .007), .00625, .0014), ('t', slot(.044, .018, .012, .006))], 'graphite', .0016)
    for s in (1, -1): glow((.066, s*.0058, .010), (.124, s*.0058, .010), .0040, 'cyan', .0014)
    block([(-.012, -.034), (.030, -.046), (.050, -.036), (.046, .034), (.026, .050), (-.012, .040), (-.022, .012), (-.022, -.012)], .030, [('p', rect(.014, .002, .030, .052, .006, 6), .015, .0030)], 'graphite', .0032, seg=3)
    for s in (1, -1): block([(.004, .020), (.024, .024), (.022, .034), (.006, .032)], .0335, m='navy', b=.0008)
    part_(_ex([(-.020, -.030), (.024, -.044), (.020, -.058), (-.030, -.062), (-.196, -.052), (-.214, -.030), (-.206, -.014), (-.194, -.016), (-.194, -.030), (-.184, -.040), (-.040, -.048)], -.010, .010), (), 'shell', .0030, seg=3)            # knuckle guard
    for i in range(11): block(rect(-.034-.0140*i, 0, .0112, .031+.0035*math.sin((i+.5)/11*math.pi), .006), .0245, m='polymer', b=.0030, seg=2)
    block(rect(-.108, 0, .170, .020, .003), .019, m='graphite', b=.0020); prof([(0, 0), (.0165, 0), (.0190, .004), (.0190, .024), (.0150, .032), (.0080, .034), (0, .034)], -.190, 'graphite', 8, True); gem(-.206, 0, .0165, .0072); screws([(.014, .018), (.014, -.016)], .0128, .0040)
def mace():
    paints(); haft(-.265, .300, .0145, 'graphite', 20)
    for i in range(12): ringx(-.250+i*.0165, .0150, .0205, .0125, 'polymer')
    prof([(0, 0), (.017, 0), (.0225, .004), (.0225, .016), (.0140, .026), (0, .027)], -.262, 'graphite', 8, True); prof([(.0150, 0), (.0260, .003), (.0260, .012), (.0150, .016)], -.050, 'shell', 8)
    block(rect(.110, .0, .250, .030, .006), .020, [('t', slot(.030+.052*i, 0, .034, .011)) for i in range(4)], 'shell', .0024); fan(2, lambda M, i: glow(M @ Vector((.010, 0, .0152)), M @ Vector((.215, 0, .0152)), .0045, 'cyan', .0016))
    prof([(.0150, 0), (.030, .008), (.034, .020), (.034, .150), (.030, .162), (.0150, .170)], .235, 'graphite', 8, b=.0020, smooth=20)
    def head(M, i):
        block([(.250, .026), (.262, .062), (.286, .084), (.352, .088), (.384, .066), (.394, .026)], .024, [('p', slot(.320, .056, .070, .013), .012, .0035), ('t', slot(.284, .040, .012, .006, 60))], 'shell' if i % 2 == 0 else 'steel', .0028, seg=2, M=M); block(rect(.322, .087, .058, .012, .003), .030, m='steel', b=.0022, M=M)
        if i % 2 == 0: block(slot(.320, .056, .064, .0085), .0190, m='cyan', b=.0008, M=M)
        block(rect(.320, .035, .100, .006, .001), .008, m='copper', b=.0010, M=M @ Matrix.Rotation(math.pi/6, 4, 'X'))
    fan(6, head); prof([(.024, 0), (.026, .006), (.018, .016), (.0050, .052), (0, .054)], .402, 'steel', 6, smooth=10)
def ringx(x, r0, r1, w, m, seg=20): return lathe([(r0*.9, 0), (r0, 0), (r1, w*.28), (r1, w*.72), (r0, w), (r0*.9, w)], seg, (x, 0, 0), RX, m)
def spear():
    paints(); haft(-.950, .640, .0135, 'graphite', 20); [ringx(-.330+i*.0155, .0140, .0185, .0120, 'polymer') for i in range(16)]; [ringx(.170+i*.0155, .0140, .0180, .0120, 'polymer') for i in range(11)]
    for x in (-.880, -.560, -.350, -.070, .155, .350, .530): prof([(.0130, 0), (.0190, .003), (.0190, .017), (.0130, .020)], x, 'steel', 8)
    for a, b_ in ((-.850, -.580), (-.040, .140), (.375, .520)): fan(3, lambda M, i: block(rect((a+b_)/2, .0140, b_-a, .0060, .001), .010, m='shell' if i else 'navy', b=.0014, M=M))
    block([(.560, -.020), (.600, -.034), (.690, -.036), (.742, -.018), (.742, .018), (.690, .036), (.600, .034), (.560, .020)], .034, [('p', slot(.655, 0, .090, .016), .017, .0050), ('t', slot(.704, .024, .016, .006, 30)), ('t', slot(.704, -.024, .016, .006, -30))], 'shell', .0036, seg=3); [glow((.618, s*.0125, 0), (.692, s*.0125, 0), .0085, 'cyan', .0025) for s in (1, -1)]
    P = [(.735, .015), (.775, .040), (.850, .034), (1.000, .020), (1.180, .0004), (1.180, -.0004), (1.000, -.020), (.850, -.034), (.775, -.040), (.735, -.015)]; I = [(.770, .0075), (.960, .0060), (.990, 0), (.960, -.0060), (.770, -.0075)]
    wedge(P, .0125, [.004, .013, .015, .011, .0003, .0003, .011, .015, .013, .004], 'honed'); block(slot(.865, 0, .190, .0065), .0142, m='cyan', b=.0006); block(slot(.865, 0, .206, .0120), .0134, m='graphite', b=.0008)
    for s in (1, -1): wedge([(.640, s*.030), (.725, s*.030), (.700, s*.052), (.612, s*.078), (.632, s*.050)], .010, .006, 'steel')
    prof([(0, 0), (.016, 0), (.0195, .006), (.0165, .040), (.0040, .105), (0, .108)], -.945, 'steel', 6, True, smooth=12)
# ------------------------------------------------------------------ Korrath: ash-bone plates, copper bands, dark steel, claws
def claw(M, L=.06, r=.010, k=.45, m='bone'): o = tube([(L*t, 0, -k*L*t*t) for t in np.linspace(0, 1, 9)], [r*(1-.96*t**1.3) for t in np.linspace(0, 1, 9)], m, 10, raw=True); o.data.transform(M); return o
def sword_korrath():
    paints(); c = lambda t: (.050+.660*t, .030*math.sin(t*2.6)-.085*max(0, t-.35)**1.6); steel(c, lambda t: .022+.012*t if t < .93 else .0332*(1-((t-.93)/.07)**1.5)+.0004, lambda t: .020+.034*max(0, t-.30)**1.1 if t < .86 else (.020+.034*.56**1.1)*(1-((t-.86)/.14)**1.6)+.0004, lambda t: .0115-.004*t, 'forged', bev_=.34, full=.35, smooth=13, edge='honed')
    for i in range(6): t = .10+i*.105; p = c(t); wedge([(-.020, 0), (.024, 0), (-.004, .026), (-.022, .016)], .0085, .0045, 'forged', M=TRS((p[0], 0, p[1]+.019+.012*t), (0, -4+10*t, 0)))
    block([(.040, .028), (.260, .044), (.300, .034), (.250, .010), (.150, -.004), (.040, -.018)], .0165, [('t', slot(.110, .012, .040, .010, 6)), ('t', slot(.180, .020, .040, .010, 6))], 'ash', .0030, seg=3); screws([(.060, .010), (.240, .028)], .0083, .0060, 'copper')
    block([(-.020, -.040), (.030, -.060), (.056, -.050), (.052, .046), (.024, .062), (-.020, .046)], .036, [('p', rect(.016, 0, .034, .058, .008), .018, .0040)], 'ash', .0060, seg=3); [ring(x, .0225, .012, 0, 'copper', .008) for x in (-.030, -.214)]
    for s in (1, -1): claw(TRS((.044, 0, s*.052), (0, -s*28, 0)) @ Matrix.Rotation(0 if s > 0 else math.pi, 4, 'X'), .075, .0115)
    haft(-.225, -.010, .0150, 'gunmetal', 16, .12); wrap(-.200, -.040, .0175, 'leather_dark', rr=.0060); gem(.016, 0, .0165, .0105, 'ember', 'copper'); prof([(0, 0), (.0170, 0), (.026, .008), (.026, .024), (.0180, .034), (0, .036)], -.220, 'copper', 8, True); claw(TRS((-.250, 0, 0), (0, 180, 0)), .055, .0130, .3)
def mace_korrath():
    paints(); haft(-.280, .330, .0165, 'gunmetal', 16); wrap(-.262, -.070, .0190, 'leather_dark', rr=.0062); [ring(x, .0225, .013, 0, 'copper', .007) for x in (-.272, -.058, .070, .200)]; prof([(0, 0), (.020, 0), (.030, .010), (.026, .026), (.010, .034), (0, .035)], -.272, 'copper', 8, True)
    fan(4, lambda M, i: block([(-.040, .014), (.060, .014), (.055, .024), (-.030, .023)], .018, m='ash', b=.0025, M=M)); prof([(.017, 0), (.046, .014), (.056, .040), (.058, .080), (.050, .120), (.030, .146), (0, .150)], .240, 'gunmetal', 20, smooth=30)
    def pl(M, i): block([(.252, .038), (.262, .066), (.290, .080), (.340, .080), (.368, .062), (.380, .034)], .034, m='ash', b=.0060, seg=3, M=M); claw(M @ TRS((.312, 0, .074), (0, -62, 0)), .074, .0150, .35); screws_(M, (.276, .0165, .060)); claw(M @ X_(math.pi/5) @ TRS((.352, 0, .046), (0, -38, 0)), .052, .0095, .3, 'forged')
    fan(5, pl); [ring(x, .0615, .010, 0, 'copper', .010) for x in (.268, .358)]; claw(TRS((.384, 0, 0)), .078, .0170, .0, 'forged')
def screws_(M, p, r=.0055, m='copper'):
    for s in (1, -1): lathe([(r, 0), (r*.8, r*.5), (0, r*.62)], 10, M=M @ TRS((p[0], s*p[1], p[2]), (s*-90, 0, 0)), m=m)
def spear_korrath():
    paints(); haft(-1.000, .660, .0155, 'wood_dark', 16); wrap(-.420, -.100, .0170, 'leather_dark', rr=.0056); wrap(.180, .360, .0170, 'leather_dark', rr=.0056); [ring(x, .0215, .016, 0, 'copper', .007) for x in (-.960, -.660, -.430, -.090, .170, .370, .540)]
    c = lambda t: (.700+.440*t, .012+.030*math.sin(t*3.0)-.060*t*t); steel(c, lambda t: .026*(1-max(0, (t-.75)/.25)**1.6)+.0004, lambda t: (.022+.050*math.sin(min(1, t*1.45)*math.pi)**1.0*(t < .69))*(1-max(0, (t-.69)/.31)**1.5)+.0004, lambda t: .0120-.004*t, 'forged', full=.35, bev_=.36, edge='honed')
    block([(.560, -.024), (.640, -.034), (.760, -.026), (.790, .000), (.770, .034), (.640, .038), (.560, .024)], .036, [('p', slot(.660, .002, .100, .022), .018, .0050)], 'ash', .0070, seg=3); gem(.660, .002, .0140, .0095, 'ember', 'copper'); wedge([(.610, .030), (.690, .034), (.668, .072), (.596, .124), (.618, .074)], .013, .0075, 'forged')
    for s in (1, -1): claw(TRS((.580, s*.014, -.012), (0, 30, s*24)), .085, .0110, .3)
    [sheet(lambda u, v, a=a: (.555+.018*a-.10*v*(1+.3*a), (u-.5)*.036+.018*math.sin(v*6+a*2), -.018-.120*v+.012*math.sin(u*9)), 5, 9, .0022, 'fabric_red') for a in (0, 1)]; prof([(0, 0), (.0170, 0), (.0230, .010), (.0180, .034), (.0040, .096), (0, .098)], -.985, 'forged', 6, True, smooth=12)
# ------------------------------------------------------------------ Vexari: ivory shells, gilded clockwork, a blade heated amber
def vex(): paints(); mat('ivory', pattern='smooth', a='#dedbd2', b='#c9c4b8', rough=(.16, .30), bump=.04, bdist=.001, edge='#a8936a', edge_amt=.5, dirt='#6a5a40', dirt_amt=.35); mat('gilt', pattern='brushed', a='#c09a52', b='#8f6c32', metal=1., rough=(.20, .38), bump=.08, bdist=.001, edge='#f2d79a', edge_metal=1., dirt='#2e2110', dirt_amt=.55)
def scroll(P, r, m='gilt'): return tube(P, [r, r*.95, r*.7, r*.22], m, 10, n=8)
def sword_vexari():
    vex(); c = lambda t: (.050+.760*t, .090*t*t-.020*t); steel(c, lambda t: .0125*(1-t**5)+.0003, lambda t: .0150*(1-max(0, (t-.55)/.45)**1.8)+.0003, lambda t: .0062-.003*t, 'honed', full=.35, bev_=.50, glow_='amber', gw=.12, n=64)
    c2 = lambda t: (.040+.300*t, .0165+.013*t+.090*(.38*t)**2-.008*t); steel(c2, lambda t: .0075*(1-t**2.5)+.0003, lambda t: .0060*(1-t**3)+.0003, .0088, 'gilt', full=.0)
    for s in (1, -1): scroll([(.030, 0, s*.012), (.075, 0, s*.045), (.050, 0, s*.078), (.010, 0, s*.066)], .0062)
    scroll([(.020, 0, -.014), (-.050, 0, -.052), (-.150, 0, -.050), (-.200, 0, -.018)], .0060); lathe([(.006, 0), (.017, .004), (.021, .016), (.016, .030), (.009, .034)], 24, (.010, 0, 0), RX, 'gilt'); gem(.026, 0, .0150, .0085, 'amber', 'gilt')
    haft(-.215, .012, .0120, 'ivory', 20, .22); [ring(-.030-.026*i, .0152+.0018*math.sin(i/6*math.pi), .0035, 0, 'gilt', .005) for i in range(7)]; prof([(.008, 0), (.0150, .004), (.0110, .012), (.0170, .022), (.0120, .036), (.0030, .058), (0, .060)], -.208, 'gilt', 24, True)
def mace_vexari():
    vex(); haft(-.300, .300, .0105, 'ivory', 20); [ring(-.260+.022*i, .0130, .0034, 0, 'gilt', .005) for i in range(9)]; [prof([(.010, 0), (.0175, .004), (.0130, .010), (.0190, .018), (.010, .026)], x, 'gilt') for x in (-.055, .120, .232)]; prof([(.008, 0), (.0160, .006), (.0110, .016), (.0060, .040), (.0018, .070), (0, .072)], -.292, 'gilt', 24, True)
    fan(3, lambda M, i: scroll([M @ Vector(p) for p in ((-.030, 0, .012), (.020, 0, .026), (.090, 0, .024), (.120, 0, .012))], .0040))
    prof([(0, 0), (.020, .006), (.0310, .030), (.0330, .056), (.0270, .086), (.0120, .108), (0, .112)], .285, 'amber', 24, smooth=60)
    def pet(M, i): wedge([(.268, .012), (.288, .052), (.330, .078), (.372, .070), (.430, .014), (.412, .030), (.372, .044), (.330, .046), (.300, .032)], .0090, .0055, 'ivory' if i % 2 else 'gilt', M=M)
    fan(8, pet); [ring(x, r, .005, 0, 'gilt', .006) for x, r in ((.300, .0365), (.372, .0345))]; prof([(.012, 0), (.0140, .010), (.0040, .060), (0, .064)], .392, 'gilt', 8, smooth=12)
def spear_vexari():
    vex(); haft(-1.000, .700, .0105, 'ivory', 20)
    for x in (-.930, -.620, -.360, -.060, .200, .400, .600): prof([(.010, 0), (.0160, .003), (.0125, .009), (.0180, .017), (.0125, .025), (.0160, .031), (.010, .034)], x, 'gilt')
    fan(2, lambda M, i: scroll([M @ Vector(p) for p in ((-.320, 0, .010), (-.260, 0, .020), (-.120, 0, .020), (-.070, 0, .010))], .0030)); [ring(-.300+.020*i, .0125, .0030, 0, 'gilt', .004) for i in range(12)]
    wedge([(x+.700, z) for x, z in leaf_(.480, .021, .22, 16)], .0105, .0085, 'honed'); steel(lambda t: (.730+.330*t, 0), lambda t: .0026*(1-t)+.0003, lambda t: .0026*(1-t)+.0003, .0124, 'amber', n=8, sect='double')
    for s in (1, -1): scroll([(.660, 0, s*.010), (.720, 0, s*.040), (.790, 0, s*.052), (.860, 0, s*.034)], .0066); scroll([(.665, 0, s*.010), (.640, 0, s*.040), (.600, 0, s*.052), (.575, 0, s*.040)], .0046)
    gem(.690, 0, .0105, .0085, 'amber', 'gilt'); prof([(.009, 0), (.0150, .006), (.0080, .022), (.0022, .110), (0, .112)], -.995, 'gilt', 12, True)
# ------------------------------------------------------------------ Pyrran: knapped obsidian and basalt over a glowing vein
def pyr(): paints(); mat('obsidian', pattern='stone', a='#1d1a22', b='#0b0a0e', scale=7, rough=(.06, .24), bump=.25, bdist=.002, edge='#6d5f6c', edge_amt=.5, dirt='#3a2018', dirt_amt=.35); mat('slag', pattern='stone', a='#4a3d38', b='#221b19', scale=6, rough=(.72, .92), bump=.8, bdist=.004, edge='#8a6f5c', edge_amt=.5, dirt='#160d0a', dirt_amt=.6)
def knap(poly, th, m='obsidian', w=.02, M=None, sd=1, amp=.0022, cut=6):
    """stone plate flaked to an edge: every face a hollow chip"""
    o = wedge(poly, th, w, m, .10, None, 8); me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .02], cuts=2, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=bm.faces)
    for v in bm.verts: q = mnoise.noise_vector(Vector((v.co.x*34+sd, v.co.y*60, v.co.z*34))); k = min(1, abs(v.co.y)/(th*.3)); v.co += Vector((q.x*amp*.8, q.y*amp*1.1*k, q.z*amp))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    if M is not None: me.transform(M)
    me.set_sharp_from_angle(angle=math.radians(9)); return o
def rock(M, r=(.05, .05, .05), m='slag', sd=0, cut=2, amp=.22):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=cut+1, radius=1)
    for v in bm.verts: d = v.co.normalized(); c = max(d.dot(Vector(q).normalized()) for q in ((1, .2, .1), (-1, .1, -.2), (.1, 1, .3), (-.2, -1, .2), (.2, .1, 1), (-.1, .3, -1), (.8, .8, -.5), (-.7, .6, .7), (.6, -.8, .6), (-.6, -.7, -.7))); v.co = d*(.93/max(.72, c))*(1+amp*.5*mnoise.noise(d*2.3+Vector((sd, 0, 0)))); v.co = Vector((v.co.x*r[0], v.co.y*r[1], v.co.z*r[2]))
    return frombm(bm, 'rock', m, M, smooth=24)
def veins(P, r=.0035): return tube(P, r, 'ember', 6, n=3)
def sword_pyrran():
    pyr(); knap([(.030, .030), (.180, .046), (.330, .040), (.470, .054), (.620, .046), (.760, .010), (.800, -.010), (.690, -.034), (.560, -.040), (.420, -.054), (.260, -.040), (.120, -.046), (.030, -.030)], .030, w=[.006, .016, .018, .020, .018, .012, .008, .016, .020, .022, .020, .016, .006], sd=3)
    for s in (1, -1): veins([(.050, s*.0145, .004), (.140, s*.0165, -.006), (.220, s*.0160, .008), (.330, s*.0165, -.008), (.430, s*.0160, .010), (.540, s*.0155, 0), (.620, s*.0135, .012)], .0042); veins([(.220, s*.0155, .008), (.260, s*.0150, .022), (.300, s*.0120, .030)], .0028); veins([(.430, s*.0155, .008), (.460, s*.0145, -.014), (.500, s*.0110, -.030)], .0028)
    [rock(TRS((.012, 0, z), (0, 20*z*30, 0)), (.030, .026, .028), 'slag', i) for i, z in enumerate((-.044, 0, .044))]; haft(-.230, .0, .0150, 'slag', 9, .15); wrap(-.200, -.040, .0168, 'copper', rr=.0040); rock(TRS((-.248, 0, 0)), (.030, .028, .028), 'slag', 7); gem(.012, 0, .0215, .0105, 'ember', 'copper')
def mace_pyrran():
    pyr(); haft(-.290, .300, .0170, 'slag', 9); wrap(-.262, -.060, .0188, 'copper', rr=.0042); rock(TRS((-.300, 0, 0)), (.030, .028, .028), 'slag', 3); prof([(.018, 0), (.026, .004), (.026, .020), (.018, .024)], .215, 'copper', 12); lathe([(0, -.062), (.050, -.050), (.066, 0), (.050, .050), (0, .062)], 16, (.330, 0, 0), RX, 'ember', smooth=60)
    for i, (x, a, r) in enumerate([(.330+.034*sx, k*2*math.pi/5+(sx > 0)*.62, .050) for sx in (-1, 1) for k in range(5)]): M = X_(a) @ TRS((x, 0, .048), (12*(i % 3-1), 15*(-1)**i, 0)); rock(M, (.0335, .0300, .036), 'slag' if i % 3 else 'obsidian', i, 2, .3)
    rock(TRS((.400, 0, 0)), (.026, .034, .034), 'slag', 21); [knap([(-.013, 0), (.013, 0), (.002, .044)], .016, w=.0045, sd=i, M=X_(i*2*math.pi/5+.3, .335) @ Matrix.Translation((0, 0, .070))) for i in range(5)]; fan(3, lambda M, i: tube([M @ Vector(p) for p in ((.210, 0, .020), (.236, 0, .034), (.262, 0, .052))], .0052, 'copper', 8))
def spear_pyrran():
    pyr(); haft(-1.000, .680, .0160, 'slag', 9); wrap(-.420, -.110, .0178, 'copper', rr=.0040); wrap(.200, .350, .0178, 'copper', rr=.0040); [prof([(.016, 0), (.0235, .003), (.0235, .017), (.016, .020)], x, 'copper', 12) for x in (-.900, -.600, .060, .520, .610)]
    knap([(.640, .018), (.700, .050), (.790, .056), (.930, .034), (1.060, .022), (1.200, .000), (1.080, -.018), (.940, -.036), (.800, -.054), (.700, -.046), (.640, -.018)], .032, w=[.004, .012, .020, .018, .012, .004, .010, .018, .020, .012, .004], sd=9)
    for s in (1, -1): veins([(.690, s*.0165, 0), (.780, s*.0172, .010), (.860, s*.0165, -.006), (.960, s*.0145, .004), (1.040, s*.0110, 0)], .0040); knap([(.0, 0), (.058, .012), (.030, .066), (-.020, .084)], .018, w=.007, sd=4+s, M=Matrix.Translation((.625, 0, 0)) @ Matrix.Rotation(0 if s > 0 else math.pi, 4, 'X') @ Matrix.Translation((0, 0, .012)))
    rock(TRS((.655, 0, 0)), (.036, .026, .026), 'slag', 4); gem(.655, 0, .0235, .0085, 'ember', 'copper'); knap([(0, .016), (.105, .0005), (.105, -.0005), (0, -.016)], .028, w=[.004, .0003, .0003, .004], sd=2, M=TRS((-.990, 0, 0), (0, 180, 0)))
# ------------------------------------------------------------------ Thalassi: shell and deep-blue composite, fins, living light
def tha(): paints(); mat('nacre', pattern='smooth', a='#c9d3d0', b='#93a9b0', rough=(.16, .32), bump=.10, bdist=.002, edge='#e9f1ee', edge_amt=.4, dirt='#35505a', dirt_amt=.5); mat('abyss', pattern='panel', a='#1f4c66', b='#12303f', scale=2.2, rough=(.26, .44), bump=.2, bdist=.002, edge='#5fb0c4', edge_amt=.6, dirt='#0c1a20', dirt_amt=.5); mat('fin', pattern='smooth', a='#2f8fa8', b='#1b5a78', rough=(.24, .4), bump=.1, bdist=.001, edge='#8fe4ee', edge_amt=.7, dirt_amt=.2)
def finn(M, L=.10, h=.06, n=5, m='fin', th=.0030, sweep=.55):
    """webbed fin: bony rays with a membrane sagging between them"""
    tip = [(L*(k/(n-1))*.72+sweep*h*(1-.35*k/(n-1)), h*(1-.55*(k/(n-1))**1.4)) for k in range(n)]; base = [(L*k/(n-1)*.86, 0) for k in range(n)]
    def f(u, v): a = u*(n-1); i = min(n-2, int(a)); q = a-i; sag = 1-.22*math.sin(q*math.pi)*v; return (((1-q)*base[i][0]+q*base[i+1][0])*(1-v)+v*sag*((1-q)*tip[i][0]+q*tip[i+1][0])+(1-sag)*0, .0, ((1-q)*tip[i][1]+q*tip[i+1][1])*v*sag)
    group_xf([sheet(f, (n-1)*5, 6, th, m)]+[tube([(b[0], 0, b[1]), ((b[0]+t[0])/2-.003, 0, (b[1]+t[1])/2), (t[0]*1.03, 0, t[1]*1.06)], [th*1.25, th*1.0, th*.35], 'abyss', 8, n=4) for b, t in zip(base, tip)], M)
def sword_thalassi():
    tha(); c = lambda t: (.045+.690*t, .075*math.sin(t*2.0)*t-.030*t); steel(c, lambda t: .017*(1-max(0, (t-.7)/.3)**2)+.0004, lambda t: (.016+.022*math.sin(t*math.pi)**1.5)*(1-max(0, (t-.8)/.2)**1.8)+.0004, lambda t: .0088-.004*t, 'nacre', bev_=.42, full=.30, glow_='cyan', gw=.06, n=60)
    for i in range(3): p = c(.13+.17*i); finn(TRS((p[0], 0, p[1]+.012), (0, -6-6*i, 0)), .092, .046-.006*i, 5)
    block([(.020, .024), (.180, .026), (.240, .014), (.180, .002), (.110, -.012), (.020, -.020)], .0145, [('p', slot(.110, .010, .090, .009, 1), .00725, .0025)], 'abyss', .0042, seg=3); [glow((.072, s*.0056, .010), (.146, s*.0056, .011), .0050, 'cyan', .0018) for s in (1, -1)]
    prof([(.010, 0), (.026, .004), (.032, .014), (.024, .030), (.012, .036)], -.006, 'nacre', 24); [finn(TRS((.020, 0, s*.020), (0, 0, 0)) @ Matrix.Rotation(0 if s > 0 else math.pi, 4, 'X') @ Matrix.Rotation(2.6, 4, 'Y') @ Matrix.Scale(-1, 4, (1, 0, 0)), .050, .050, 4) for s in (1, -1)]
    haft(-.215, 0, .0135, 'abyss', 18, .20); [ringx(-.200+.0200*i, .0140, .0180+.0020*math.sin(i/8*math.pi), .0130, 'polymer') for i in range(9)]; gem(.008, 0, .0270, .0085, 'cyan', 'abyss'); prof([(.012, 0), (.0220, .008), (.0200, .024), (.0060, .040), (0, .041)], -.210, 'nacre', 24, True)
def mace_thalassi():
    tha(); haft(-.290, .300, .0145, 'abyss', 18); [ringx(-.272+.0200*i, .0150, .0195, .0130, 'polymer') for i in range(11)]; prof([(.012, 0), (.0240, .008), (.0220, .026), (.0060, .044), (0, .045)], -.280, 'nacre', 24, True); [prof([(.014, 0), (.0230, .004), (.0230, .014), (.014, .018)], x, 'nacre') for x in (-.045, .090, .215)]
    P = [(.016+.044*math.sin(min(1, t*1.15)*math.pi*.62)*(1-.25*t), .170*t) for t in np.linspace(0, 1, 9)]; prof(P+[(.020, .182), (0, .186)], .232, 'nacre', 28, smooth=40)           # sea-shell head: spiral ridge with spines
    H = [Vector((.246+.150*t, math.cos(t*18)*(.018+.044*math.sin(min(1, t*1.15)*math.pi*.62)*(1-.22*t)), math.sin(t*18)*(.018+.044*math.sin(min(1, t*1.15)*math.pi*.62)*(1-.22*t)))) for t in np.linspace(0, 1, 70)]; tube(H, [.006, .010, .010, .008, .005], 'abyss', 10, raw=True); tube([Vector((p.x+.013, p.y*1.02, p.z*1.02)) for p in H[6:-6]], .0036, 'cyan', 6, raw=True)
    for i in range(5, 66, 5): p = H[i]; d = Vector((0, p.y, p.z)).normalized(); o = claw(Matrix.Translation(p+d*.004) @ (d+Vector((.25, 0, 0))).to_track_quat('X', 'Z').to_matrix().to_4x4(), .050, .0095, .0, 'nacre')
    prof([(.018, 0), (.0140, .014), (.0030, .062), (0, .064)], .408, 'nacre', 12)
def spear_thalassi():
    tha(); haft(-1.000, .640, .0135, 'abyss', 18); [ringx(-.400+.0200*i, .0140, .0185, .0130, 'polymer') for i in range(15)]; [ringx(.180+.0200*i, .0140, .0180, .0130, 'polymer') for i in range(9)]; [prof([(.013, 0), (.0210, .004), (.0210, .016), (.013, .020)], x, 'nacre') for x in (-.960, -.640, -.430, -.090, .160, .380, .560)]
    fan(2, lambda M, i: glow(M @ Vector((-.060, 0, .0135)), M @ Vector((.140, 0, .0135)), .0050, 'cyan', .0020)); block([(.600, -.026), (.660, -.046), (.720, -.040), (.760, -.014), (.760, .014), (.720, .040), (.660, .046), (.600, .026)], .032, [('p', slot(.680, 0, .070, .016), .016, .005)], 'nacre', .0080, seg=4); gem(.680, 0, .0125, .0085, 'cyan', 'abyss')
    def tine(z0, z1, x1, w): # barbed prong
        c = lambda t: (.725+(x1-.725)*t, z0+(z1-z0)*math.sin(min(1, t*1.5)*math.pi/2)); steel(c, lambda t: w*(1-.30*t)*(1-max(0, (t-.72)/.28))+.0004, lambda t: w*(1-.30*t)*(1-max(0, (t-.72)/.28))+.0004, lambda t: .0130*(1-.5*t), 'nacre', n=30, sect='double', bev_=.7, full=.25)
        for s in (1, -1):
            p = c(.76); wedge([(.030, 0), (-.012, s*.010), (-.030, s*.024), (-.022, 0)], .0070, .0035, 'nacre', M=Matrix.Translation((p[0], 0, p[1]))) if abs(z1) < .001 or s*z1 < 0 else None
    tine(0, 0, 1.200, .0135); tine(.020, .066, 1.080, .0110); tine(-.020, -.066, 1.080, .0110); finn(TRS((.560, 0, .012), (0, 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0)) @ Matrix.Translation((-.05, 0, 0)), .090, .052, 5); finn(Matrix.Rotation(math.pi, 4, 'X') @ TRS((.560, 0, .012)) @ Matrix.Scale(-1, 4, (1, 0, 0)) @ Matrix.Translation((-.05, 0, 0)), .090, .052, 5)
    prof([(.012, 0), (.0200, .010), (.0150, .040), (.0030, .100), (0, .102)], -.985, 'nacre', 12, True)
# ------------------------------------------------------------------ Grumdar: slabs of dark forged iron, furnace light, miners' shapes
def gru(): paints(); mat('deep', pattern='hammered', a='#4a4d52', b='#2b2d31', metal=1., rough=(.40, .62), bump=.45, bdist=.002, edge='#a9adb2', edge_metal=1., rust='#5a3218', rust_amt=.05, dirt='#17130f', dirt_amt=.6)
def ghaft(x0, x1, tape=(-.26, -.06)):
    block(rect((x0+x1)/2, 0, x1-x0, .034, .009), .029, m='wood_dark', b=.0060, seg=3); wrap(tape[0], tape[1], .0175, 'leather_dark', rr=.0055)
    for x in (x0+.012, tape[1]+.018): block(rect(x, 0, .024, .044, .006), .039, m='deep', b=.0040); screws([(x, 0)], .0195, .0060, 'brass')
def sword_grumdar():
    """bearded axe: the clans cut with axes"""
    gru(); ghaft(-.300, .400); block([(.215, -.028), (.395, -.028), (.405, .000), (.395, .032), (.215, .032), (.205, .000)], .052, [('p', slot(.305, .002, .120, .016), .026, .008)], 'deep', .0055, seg=3); [glow((.262, s*.0195, .002), (.348, s*.0195, .002), .0105, 'amber', .0030) for s in (1, -1)]
    P = [(.250, -.026), (.240, -.066), (.180, -.112), (.128, -.176), (.190, -.196), (.270, -.198), (.350, -.186), (.420, -.156), (.396, -.110), (.372, -.066), (.366, -.026)]; wedge(P, .030, [.002, .004, .006, .016, .034, .038, .036, .018, .006, .004, .002], 'forged', rim=.05, edge='honed')
    for s in (1, -1):
        tube([(.262, s*.0150, -.056), (.300, s*.0152, -.078), (.338, s*.0150, -.056)], .0032, 'brass', 8); tube([(.232, s*.0148, -.100), (.300, s*.0152, -.122), (.372, s*.0148, -.100)], .0032, 'brass', 8); rivets([(.300, s*.0150, -.098)], .0070, 'brass', (0, s, 0))
    block([(.262, .030), (.352, .030), (.346, .078), (.326, .092), (.288, .092), (.268, .078)], .044, [('t', slot(.307, .058, .036, .008))], 'deep', .0055, seg=3); prof([(0, 0), (.020, 0), (.022, .010), (.016, .026), (0, .028)], .404, 'deep', 8); prof([(.010, 0), (.021, .001), (.024, .006), (.024, .018), (0, .022)], -.297, 'deep', 8, True)
def mace_grumdar():
    gru(); ghaft(-.300, .300); block(rect(.330, 0, .094, .190, .016), .092, [('p', rect(.330, 0, .050, .084, .010), .046, .012)], 'deep', .0080, seg=3)
    for s in (1, -1):
        block([(.276, s*.092), (.384, s*.092), (.392, s*.104), (.386, s*.142), (.274, s*.142), (.268, s*.104)], .104, m='forged', b=.0080, seg=3); [block(rect(.330, s*q, .114, .007, .002), .110, m='brass', b=.0020) for q in (.086,)]
        for k in range(4): x, y = .330+(-1)**k*.030, (.026 if k < 2 else -.026); part_(_cy((x, y, s*.141), (x, y, s*.150), .0110, 6), m='deep', b=.0020)
        for z in (-.024, 0, .024): glow((.312, s*.0355, z), (.348, s*.0355, z), .0125, 'amber', .0040)
        screws_(Matrix.Identity(4), (.296, .0450, s*.064), .0065, 'brass'); screws_(Matrix.Identity(4), (.364, .0450, s*.064), .0065, 'brass')
    prof([(0, 0), (.030, 0), (.030, .014), (.018, .026), (0, .028)], .374, 'deep', 8); fan(4, lambda M, i: block([(.170, .016), (.284, .016), (.284, .034), (.200, .024)], .014, m='deep', b=.0026, M=M)); prof([(.010, 0), (.021, .001), (.026, .006), (.026, .022), (0, .028)], -.297, 'deep', 8, True)
def spear_grumdar():
    """war pick: a miner's tool that goes through plate"""
    gru(); ghaft(-.420, .420, (-.38, -.12)); block([(.300, -.034), (.420, -.034), (.430, 0), (.420, .034), (.300, .034), (.290, 0)], .060, [('p', slot(.360, 0, .070, .020), .030, .009)], 'deep', .0060, seg=3); [glow((.338, s*.0225, 0), (.382, s*.0225, 0), .0130, 'amber', .0035) for s in (1, -1)]
    c = lambda t: (.360-.100*t**2.0, -.028-.250*t); steel(c, lambda t: .030*(1-t)**.8+.0010, lambda t: .030*(1-t)**.8+.0010, lambda t: .046*(1-t)**.7+.0016, 'forged', n=30, sect='double', bev_=.8, smooth=16)
    block([(.318, .032), (.402, .032), (.396, .100), (.384, .116), (.336, .116), (.324, .100)], .052, m='forged', b=.0060, seg=3); block(rect(.360, .060, .090, .010, .002), .058, m='brass', b=.0022); [block(rect(.360, z, .070, .0065, .001), .058, m='deep', b=.0015) for z in (.078, .092)]
    wedge([(.428, .022), (.560, .0005), (.560, -.0005), (.428, -.022)], .030, [.004, .0003, .0003, .004], 'forged'); block(rect(.360, -.044, .076, .012, .002), .052, m='brass', b=.0022); prof([(.010, 0), (.021, .001), (.024, .006), (.024, .018), (0, .022)], -.417, 'deep', 8, True)
# ------------------------------------------------------------------ Aelun: swept white wings around a line of light
def ael(): paints(); mat('halo', pattern='smooth', a='#dfe4ec', b='#b9c3d2', rough=(.12, .26), metal=.25, bump=.04, bdist=.001, edge='#ffffff', edge_amt=.4, dirt='#4a5568', dirt_amt=.3); mat('slate', pattern='panel', a='#2c3240', b='#1a1e29', scale=2.4, metal=.6, rough=(.25, .42), bump=.2, bdist=.002, edge='#8fa0b8', edge_metal=1., dirt_amt=.2)
def wing(P, th=.012, w=.008, m='halo', M=None): return wedge(P, th, w, m, .16, M, 16)
def sword_aelun():
    ael(); c = lambda t: (.060+.800*t, .055*t**2-.012*math.sin(t*3.14)); steel(c, lambda t: .0165*(1-t**3.2)+.0003, lambda t: -.0045+.0*t+.0060*(1-t**4)+.0003, lambda t: .0088-.0045*t, 'halo', bev_=.3, n=56); steel(lambda t: (c(t)[0], c(t)[1]-.0125), lambda t: .0035*(1-t**6)+.0002, lambda t: .0055*(1-t**4)+.0003, lambda t: .0042-.002*t, 'cyan', bev_=.6, n=56)          # the cutting line of light floats under the spine
    for i in range(4): x = .16+i*.17; p = c((x-.06)/.8); block(slot(x, p[1]-.0055, .026, .0085, 4), .0070, m='slate', b=.0014)
    for s in (1, -1): wing([(.000, s*.010), (.070, s*.014), (.110, s*.034), (.170, s*.092), (.090, s*.062), (.030, s*.040), (-.010, s*.026)], .0140, .0085)
    wing([(-.010, -.016), (-.060, -.040), (-.150, -.052), (-.230, -.030), (-.150, -.040), (-.060, -.028)], .0100, .0050); block([(-.030, -.018), (.050, -.020), (.075, 0), (.050, .020), (-.030, .018), (-.040, 0)], .026, m='slate', b=.0050, seg=3); gem(.022, 0, .0130, .0090, 'cyan', 'halo')
    haft(-.225, -.020, .0125, 'slate', 20, .16); [ring(-.200+.0265*i, .0152, .0040, 0, 'halo', .004) for i in range(7)]; prof([(.010, 0), (.0150, .006), (.0100, .026), (.0020, .066), (0, .068)], -.215, 'halo', 16, True)
def mace_aelun():
    ael(); haft(-.290, .230, .0120, 'slate', 20); [ring(-.270+.0265*i, .0148, .0040, 0, 'halo', .004) for i in range(9)]; prof([(.010, 0), (.0170, .006), (.0110, .026), (.0024, .060), (0, .062)], -.282, 'halo', 16, True); [prof([(.012, 0), (.0185, .004), (.0185, .012), (.012, .016)], x, 'halo') for x in (-.020, .100, .200)]
    lathe([(0, -.030), (.022, -.022), (.030, 0), (.022, .022), (0, .030)], 24, (.330, 0, 0), RX, 'cyan', smooth=60)
    fan(4, lambda M, i: tube([M @ Vector((.225+.205*t, 0, .010+.050*math.sin(t*math.pi)**.8)) for t in np.linspace(0, 1, 15)], .0052, 'slate', 10, raw=True))
    def w_(M, i): wing([(.262, .044), (.300, .058), (.352, .064), (.440, .040), (.372, .096), (.318, .108), (.286, .094), (.268, .070)], .016, .0100, M=M @ X_(math.pi/4))
    fan(4, w_); lathe([(.086, -.006), (.093, -.003), (.093, .003), (.086, .006), (.082, 0)], 48, (.330, 0, 0), RX, 'halo', b=.0008); lathe([(.0935, -.0016), (.0950, 0), (.0935, .0016), (.0925, 0)], 48, (.330, 0, 0), RX, 'cyan'); prof([(.012, 0), (.0160, .008), (.0060, .040), (.0010, .086), (0, .087)], .428, 'halo', 12)
def spear_aelun():
    ael(); haft(-1.050, .640, .0110, 'slate', 20, .25); [ring(-.360+.0300*i, .0165-.0002*i, .0040, 0, 'halo', .005) for i in range(10)]; [prof([(.011, 0), (.0190, .004), (.0190, .014), (.011, .018)], x, 'halo') for x in (-.800, -.560, .100, .330, .520)]
    for s in (1, -1):
        wing([(.560, s*.010), (.660, s*.016), (.760, s*.012), (1.180, s*.0040), (.900, s*.030), (.780, s*.044), (.700, s*.040), (.620, s*.026)], .0130, .0085); wing([(.500, s*.012), (.600, s*.022), (.660, s*.050), (.740, s*.110), (.640, s*.078), (.560, s*.044)], .0110, .0070); wing([(-.980, s*.008), (-.900, s*.012), (-.960, s*.030), (-1.080, s*.052), (-1.010, s*.024)], .0090, .0050)
    steel(lambda t: (.700+.530*t, 0), lambda t: .0048*(1-t**5)+.0003, lambda t: .0048*(1-t**5)+.0003, .0060, 'cyan', n=16, sect='double', bev_=.9); block([(.540, -.014), (.660, -.018), (.710, 0), (.660, .018), (.540, .014)], .026, m='slate', b=.0045, seg=3); gem(.640, 0, .0130, .0090, 'cyan', 'halo'); prof([(.008, 0), (.0140, .010), (.0030, .100), (0, .102)], -1.040, 'halo', 12, True)
# ------------------------------------------------------------------ Skarn: tools of a machine: no grip tape, a coupling, black alloy, one red line
def ska(): paints(); mat('alloy', pattern='panel', a='#33363b', b='#1d1f23', scale=3., metal=.95, rough=(.24, .40), bump=.25, bdist=.0015, edge='#9ba1a9', edge_metal=1., dirt='#0c0d0f', dirt_amt=.5); mat('mirror', pattern='brushed', a='#8d939b', b='#6c7178', metal=1., rough=(.12, .24), bump=.05, bdist=.001, edge='#e4e8ec', edge_metal=1., dirt_amt=.2)
def coupling(x0, x1):
    pipe_(x0, x1, .0165, .0060, 0, 'alloy', [('m', _cy((x0+.030+.030*i, -.1, 0), (x0+.030+.030*i, .1, 0), .0062, 6)) for i in range(int((x1-x0-.03)/.030))], .0012, 12); [prof([(.012, 0), (.0230, .002), (.0230, .016), (.012, .018)], x, 'mirror', 6) for x in (x0, x1-.018)]; fan(3, lambda M, i: rod(M @ Vector((x0+.010, 0, .0195)), M @ Vector((x1-.010, 0, .0195)), .0030, 'mirror', b=.0005))
def sword_skarn():
    ska(); coupling(-.230, -.010); block([(-.020, -.032), (.120, -.040), (.160, -.026), (.160, .026), (.110, .042), (-.020, .030)], .034, [('p', slot(.060, 0, .110, .012), .017, .006), ('t', slot(.126, .014, .014, .014)), ('t', slot(.126, -.014, .014, .014))], 'alloy', .0024); [glow((.012, s*.0118, 0), (.108, s*.0118, 0), .0060, 'redglow', .0030) for s in (1, -1)]
    wedge([(.120, -.026), (.640, -.026), (.780, .016), (.780, .024), (.120, .024)], .0100, [.002, .020, .014, .004, .002], 'mirror', rim=.04); block([(.110, .006), (.660, .006), (.690, .014), (.690, .032), (.660, .038), (.110, .038)], .0160, [('t', slot(.200+.110*i, .022, .070, .014)) for i in range(5)], 'alloy', .0018); [block(rect(.200+.110*i, .022, .066, .0040), .0060, m='redglow', b=.0006) for i in range(5)]
    for i in range(26): wedge([(-.010, .002), (.010, .002), (.003, -.0105)], .0072, .0030, 'mirror', M=Matrix.Translation((.140+.0190*i, 0, -.025)))
    for x in (.150, .400, .650): part_(_cy((x, -.0115, .022), (x, .0115, .022), .0100, 6), m='mirror', b=.0010)
def mace_skarn():
    """powered ram"""
    ska(); coupling(-.300, -.060); block(rect(.060, 0, .260, .040, .008), .036, [('p', slot(.060, 0, .210, .012), .018, .006)]+[('t', slot(-.030+.045*i, .0, .010, .006, 90)) for i in range(5)], 'alloy', .0024); [glow((-.030, s*.0125, 0), (.150, s*.0125, 0), .0060, 'redglow', .0030) for s in (1, -1)]
    fan(4, lambda M, i: (rod(M @ Vector((.150, 0, .040)), M @ Vector((.330, 0, .040)), .0075, 'mirror', b=.0008), rod(M @ Vector((.120, 0, .040)), M @ Vector((.235, 0, .040)), .0125, 'alloy', b=.0014)), math.pi/4); [prof([(.012, 0), (.060, .002), (.060, .014), (.012, .016)], x, 'alloy', 8, b=.0016, smooth=20) for x in (.116, .226)]
    block(rect(.350, 0, .110, .140, .020), .140, [('t', slot(.350, z, .072, .012)) for z in (-.036, .036)]+[('m', _cy((.35, 0, -.2), (.35, 0, .2), .012, 6))], 'alloy', .0050)
    for y in (-1, 0, 1):
        for z in (-1, 0, 1): wedge([(-.019, -.019), (.019, -.019), (.019, .019), (-.019, .019)], .036, .0150, 'mirror', M=Matrix.Translation((.404, y*.043, z*.043)) @ Matrix.Rotation(math.pi/2, 4, 'Z'))
    [block(rect(.350, z, .066, .0060), .1100, m='redglow', b=.0006) for z in (-.036, .036)]
def spear_skarn():
    """drill lance"""
    ska(); pipe_(-.980, .560, .0130, .0050, 0, 'alloy', (), .0010, 12); coupling(-.420, -.100); [prof([(.012, 0), (.0215, .002), (.0215, .018), (.012, .020)], x, 'mirror', 6) for x in (-.960, -.680, .140, .360)]; fan(3, lambda M, i: rod(M @ Vector((-.080, 0, .0170)), M @ Vector((.540, 0, .0170)), .0028, 'mirror', b=.0004)); block([(.530, -.032), (.660, -.042), (.700, -.030), (.700, .030), (.660, .042), (.530, .032)], .064, [('p', slot(.614, 0, .110, .014), .032, .010), ('t', slot(.614, .026, .060, .006)), ('t', slot(.614, -.026, .060, .006))], 'alloy', .0040, seg=3); [glow((.568, s*.0225, 0), (.660, s*.0225, 0), .0075, 'redglow', .0030) for s in (1, -1)]
    R0 = lambda x: .034*(1-((x-.700)/.480))**.85+.0006; lathe([(0, 0)]+[(R0(x)*.72, x-.700) for x in np.linspace(.700, 1.178, 16)]+[(0, .482)], 20, (.700, 0, 0), RX, 'alloy')
    for k in range(3): # cutting flutes
        T = np.linspace(0, 1, 90); bm = bmesh.new(); V = []
        for t in T: x = .704+.470*t; a = k*2*math.pi/3+t*13; r = R0(x); u = Vector((0, math.cos(a), math.sin(a))); w = .0075*(1-.75*t)+.0006; V.append([bm.verts.new(Vector((x+dx, 0, 0))+u*q) for dx, q in ((-w, r*.62), (-w*.25, r*1.10), (w*.15, r*1.10), (w, r*.62))])
        for A, B in zip(V, V[1:]): [bm.faces.new([A[i], A[(i+1) % 4], B[(i+1) % 4], B[i]]) for i in range(4)]
        bm.faces.new(V[0]); bm.faces.new(V[-1]); frombm(bm, 'flute', 'mirror', smooth=24)
    prof([(0, 0), (.0150, 0), (.0150, .020), (.0060, .034), (.0020, .100), (0, .101)], -.975, 'mirror', 6, True, smooth=15)
# ------------------------------------------------------------------ Myxil: bone and dead wood that the colony has grown around
def myxp(): paints(); mat('rot', pattern='grain', a='#5a4a34', b='#2c2418', bump=.8, bdist=.004, rough=(.7, .92), edge='#8f7a54', edge_amt=.4, dirt='#1c1a10', dirt_amt=.6); mat('myc', pattern='noise', a='#cfc3a0', b='#9a8a62', scale=20, rough=(.62, .85), bump=.5, bdist=.002, dirt='#5a4a2c', dirt_amt=.5); mat('cap_', pattern='noise', a='#a5602c', b='#6e3518', scale=12, rough=(.34, .6), bump=.35, bdist=.002, edge='#d9a062', edge_amt=.4, dirt='#3a1c10', dirt_amt=.5)
def shroom(p, d, r=.02, h=.03, m='cap_', g=True):
    M = Matrix.Translation(Vector(p)) @ Vector(d).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(R.uniform(0, 6), 4, 'Z') @ Matrix.Rotation(R.uniform(-.25, .25), 4, 'X')
    lathe([(0, -h*.3), (r*.34, -h*.3), (r*.22, h*.3), (r*.26, h*.8), (0, h*.85)], 12, m='myc', M=M, smooth=60, wob=.2); lathe([(r*.24, h*.74), (r*.62, h*.80), (r*.98, h*.70), (r, h*.76), (r*.86, h*.76+r*.30), (r*.5, h*.76+r*.52), (0, h*.76+r*.60)], 18, m=m, M=M, smooth=60, wob=.12)
    if g: [lathe([(0, 0), (r*.10, r*.02), (0, r*.08)], 8, m='amber', M=M @ TRS((math.cos(a)*r*.55, math.sin(a)*r*.55, h*.76+r*.46), (-25*math.sin(a), 25*math.cos(a), 0)), smooth=60) for a in (0.4, 2.3, 4.4)]
def hyph(p, q, r, n=10, turns=2.5, m='myc', k=3, lump=.25): # strands that climb along a haft from x=p to x=q
    for j in range(k): s = R.uniform(0, 6.28); tube([Vector((p+(q-p)*t+R.uniform(-.004, .004), math.cos(s+t*turns*6.28*(-1)**j)*r*(1+.12*math.sin(t*40+j)), math.sin(s+t*turns*6.28*(-1)**j)*r*(1+.12*math.cos(t*33+j)))) for t in np.linspace(0, 1, n*3)], [.0022+.0030*abs(math.sin(i*1.9+j)) for i in range(12)], m, 7, n=2)
def bough(x0, x1, r, m='rot', bend=.004): return tube([(x0+(x1-x0)*t, bend*.5*math.sin(t*7+1)*math.sin(t*math.pi), bend*math.sin(t*5)*math.sin(t*math.pi)) for t in np.linspace(0, 1, 14)], [r*(1+.16*math.sin(i*2.1)) for i in range(14)], m, 14, n=3)
def sword_myxil():
    myxp(); c = lambda t: (.030+.560*math.sin(t*1.75), .150*(1-math.cos(t*1.75))-.0*t); steel(c, lambda t: .026*(1-t**2.4)+.0005, lambda t: (.018+.012*math.sin(t*3.1))*(1-t**4)+.0004, lambda t: .0170*(1-.6*t), 'bone', bev_=.62, full=.35, n=60, smooth=20)
    for i in range(13): t = .10+i*.062; p = c(t); q = c(t+.01); a = math.degrees(math.atan2(q[1]-p[1], q[0]-p[0])); wedge([(-.009, .004), (.011, .004), (.007, -.0165)], .0080, .0030, 'bone', M=TRS((p[0], 0, p[1]), (0, -a, 0)) @ Matrix.Translation((0, 0, -.017-.010*math.sin(t*3.1))))
    bough(-.240, .075, .0165); hyph(-.060, .150, .0205); wrap(-.205, -.075, .0185, 's_rag', rr=.0050)
    for p, d, r in (((.075, -.012, .026), (-.2, -.7, 1), .026), ((.115, .010, .036), (.1, .5, 1), .018), ((.045, .014, .018), (-.4, 1, .6), .022), ((.150, -.012, .030), (.2, -1, .6), .014), ((-.226, 0, .004), (-1, .1, .4), .021), ((.330, -.004, .044), (-.4, -.4, 1), .013), ((.352, .004, .050), (-.4, .4, 1), .009)): shroom(p, d, r, r*1.2)
def mace_myxil():
    myxp(); bough(-.300, .330, .0180); wrap(-.262, -.080, .0205, 's_rag', rr=.0055); hyph(.050, .300, .0235, k=4, turns=3)
    lathe([(.018, 0), (.046, .010), (.078, .046), (.084, .080), (.070, .120), (.040, .144), (0, .150)], 26, (.255, 0, 0), RX, 'myc', smooth=60, wob=.35)
    for i in range(13): a = i*2.4; t = (i+.5)/13; v = Vector((-.8+1.6*t, math.sqrt(max(0, 1-(1.6*t-.8)**2))*math.cos(a), math.sqrt(max(0, 1-(1.6*t-.8)**2))*math.sin(a))); p = Vector((.335, 0, 0))+Vector((v.x*.070, v.y*.076, v.z*.076)); claw(Matrix.Translation(p) @ v.to_track_quat('X', 'Z').to_matrix().to_4x4(), .040+.012*(i % 3), .0110, .15*(i % 2), 'bone')
    for i in range(10): a = i*2.4+1.1; t = (i+.5)/10; k = math.sqrt(max(0, 1-(1.7*t-.85)**2)); v = Vector((-.85+1.7*t, k*math.cos(a), k*math.sin(a))); p = Vector((.335, 0, 0))+Vector((v.x*.066, v.y*.074, v.z*.074)); lathe([(0, -.006), (.012, -.003), (.0150, .004), (.010, .012), (0, .014)], 12, M=Matrix.Translation(p) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(.75+.2*(i % 3), 4), m='amber' if i % 3 == 0 else 'cap_', smooth=60)
    [shroom(p, d, r, r*1.2) for p, d, r in (((.120, 0, .020), (-.3, .1, 1), .018), ((.165, .016, -.010), (-.2, 1, -.4), .015), ((-.292, 0, 0), (-1, .06, .03), .024))]; prof([(0, 0), (.0195, 0), (.0195, .016), (0, .016)], -.312, "myc", 12)
def spear_myxil():
    myxp(); bough(-1.000, .700, .0165, bend=.005); wrap(-.420, -.150, .0205, 's_rag', rr=.0052); hyph(.380, .740, .0205, n=14, turns=4, k=4); hyph(-.900, -.640, .0190, k=2)
    steel(lambda t: (.680+.500*t, .012*math.sin(t*5)), lambda t: (.010+.026*math.sin(min(1, t*2.4)*math.pi/2))*(1-t**1.6)+.0004, lambda t: (.010+.022*math.sin(min(1, t*2.8)*math.pi/2))*(1-t**1.6)+.0004, lambda t: .0230*(1-.75*t), 'bone', sect='double', bev_=.8, full=.35, n=44, smooth=20)
    for i, (x, s) in enumerate(((.740, 1), (.770, -1), (.840, 1), (.870, -1), (.940, 1))): claw(TRS((x, 0, s*.018), (0, -s*142, 0)) @ Matrix.Rotation(0 if s > 0 else math.pi, 4, 'X'), .062-.007*i, .0085, .3)
    for p, d, r in (((.660, -.010, .018), (-.3, -.5, 1), .030), ((.620, .014, .010), (-.3, 1, .6), .022), ((.700, .008, .022), (.2, .4, 1), .017), ((.640, 0, -.018), (-.2, .2, -1), .021), ((.560, -.014, .006), (-.2, -1, .5), .015), ((-.520, .0, .018), (.1, .2, 1), .016), ((-.988, 0, 0), (-1, 0, .2), .020)): shroom(p, d, r, r*1.2)
    [tube([(.690+.02*i, 0, -.016), (.680+.02*i, .004*(-1)**i, -.050-.012*i), (.700+.02*i, 0, -.085-.018*i)], [.0024, .0018, .0030], 'myc', 7) for i in range(4)]
# ------------------------------------------------------------------ Orrun: welded salvage, meant for four big hands
def sword_orrun():
    """cleaver cut from a leaf spring, a saw-blade let into its back"""
    paints(); P = [(.040, .034), (.200, .046), (.420, .052), (.560, .068), (.700, .066), (.745, .030), (.720, -.030), (.640, -.062), (.470, -.058), (.300, -.048), (.130, -.044), (.040, -.034)]
    wedge(P, .0150, [.002, .003, .003, .004, .006, .010, .018, .024, .024, .022, .016, .002], 's_iron', rim=.08, edge='s_steel'); wedge([(.330, -.040), (.360, -.074), (.372, -.040)], .010, .003, 's_iron'); part_(_ex([(.610, .010), (.680, .014), (.676, .040), (.612, .036)], -.02, .02), (), 's_rust', .0020)
    with track() as g: scrap.cog(.100, .0075, None, 22, 's_iron')
    group_xf(g.o, TRS((.300, 0, .036)))
    for s in (1, -1):
        F = 0 if s < 0 else 180
        for x, z, w, h, a, m in ((.120, .000, .150, .058, 4, 's_rust'), (.480, -.004, .130, .052, -7, 's_mustard' if s < 0 else 's_teal')): scrap.patch(w, h, TRS((x, s*.0095, z), (0, a, F)), .0055, m, b=.0010)
        scrap.weld((.215, s*.0070, .046), (.390, s*.0070, .050), .0050); block(slot(.300, .012, .046, .046), .0050, m='s_rust', b=.0012, M=Matrix.Translation((0, s*.0090, 0))); bolt((.300, s*.0110, .012), .0150, 's_steel', (0, s, 0))
    block([(-.024, -.082), (.030, -.074), (.044, -.030), (.040, .036), (.026, .078), (-.024, .072), (-.030, 0)], .034, [('t', slot(.004, .052, .016, .014)), ('t', slot(.004, -.054, .016, .014))], 's_iron', .0040); scrap.weld((.044, -.012, -.030), (.044, -.012, .034), .0050); scrap.weld((.044, .012, -.030), (.044, .012, .034), .0050)
    rebar((-.300, 0, 0), (0, 0, 0), .0130); rags(-.268, -.030, .0180); [claw(TRS((.006, 0, s*.074), (0, -s*70, 0)) @ Matrix.Rotation(0 if s > 0 else math.pi, 4, 'X'), .052, .0110, .1, 's_steel') for s in (1, -1)]; prof([(.010, 0), (.026, .002), (.026, .022), (0, .026)], -.286, 's_iron', 6, True); chain((-.300, .010, -.006), (.004, .020, -.054), .07, .0100); block(rect(.006, 0, .030, .050, .006), .038, m='s_mustard', b=.0030)
def mace_orrun():
    """engine block on a drive shaft"""
    paints(); rod((-.320, 0, 0), (.420, 0, 0), .0190, 's_rust', seg=18); rags(-.290, -.060, .0230); [prof([(.018, 0), (.0290, .002), (.0290, .020), (.018, .022)], x, 's_iron', 6, smooth=15) for x in (-.310, -.045, .120, .215)]
    block(rect(.330, 0, .170, .150, .022), .130, [('p', rect(.330, 0, .110, .080, .012), .065, .018), ('m', _cy((.29, 0, -.2), (.29, 0, .2), .024, 24)), ('m', _cy((.37, 0, -.2), (.37, 0, .2), .024, 24))], 's_iron', .0060, seg=3)
    for s in (1, -1):
        for i in range(4): block(rect(.330, -.030+.020*i, .100, .0080), .010, m='s_rust', b=.0015, M=Matrix.Translation((0, s*.0520, 0)))
        for x in (.262, .398): [bolt((x, s*.0650, z), .0100, 's_steel', (0, s, 0)) for z in (-.056, .056)]
        for x in (.290, .370): prof_z(x, s*.070, s)
        for x in (.262, .330, .398): claw(TRS((x, s*.058, s*.050), (0, 0, s*90)) @ TRS((0, 0, 0), (0, -28*s, 0)), .060, .0135, .0, 's_steel')
        scrap.weld((.246, s*.060, -.070), (.246, s*.060, .070), .0055)
    lathe([(.040, 0), (.046, .004), (.040, .022), (.018, .040), (.005, .090), (0, .092)], 8, (.412, 0, 0), RX, 's_steel', smooth=14, b=.0010)
    tube([(.200, .020, .020), (.180, .050, .060), (.240, .078, .050), (.262, .074, .010)], .0070, 's_copper', 10); chain((-.300, .014, -.010), (-.040, .024, -.010), .07, .0100); cyl(.012, .044, (.170, 0, .030), RX, 'amber', seg=16); ring(.170, .024, .010, 0, 's_mustard', .005)
def prof_z(x, z, s): lathe([(.0225, -.020), (.0225, .006), (.0180, .012), (0, .013)], 24, (x, 0, z), (0 if s > 0 else 180, 0, 0), 's_steel', b=.0010); lathe([(.0260, -.002), (.0310, -.002), (.0310, .006), (.0260, .006)], 24, (x, 0, z), (0 if s > 0 else 180, 0, 0), 's_rust')
def spear_orrun():
    """road-sign pole with a blade cut from a car door and a trident of rebar"""
    paints(); rod((-1.050, 0, 0), (.640, 0, 0), .0180, 's_rust', seg=16); [prof([(.017, 0), (.0265, .002), (.0265, .020), (.017, .022)], x, 's_iron', 6, smooth=15) for x in (-.980, -.660, -.070, .130, .420, .560)]; rags(-.430, -.120, .0220); rags(.180, .380, .0220)
    wedge([(.590, .026), (.660, .036), (.700, .084), (.800, .070), (.960, .040), (1.200, .004), (1.060, -.026), (.900, -.050), (.780, -.090), (.720, -.060), (.690, -.034), (.590, -.026)], .0150, [.002, .004, .010, .016, .018, .004, .016, .020, .014, .010, .004, .002], 's_iron', rim=.08, edge='s_steel')
    for s in (1, -1):
        scrap.patch(.150, .062, TRS((.740, s*.0100, .004), (0, 6*s, 0 if s < 0 else 180)), .0065, 's_teal' if s < 0 else 's_mustard', b=.0010); rebar((.440, s*.0250, 0), (.930, s*.0150, .010), .0070); scrap.weld((.560, s*.0230, .012), (.640, s*.0230, .012), .0060)
        tube([(.560, 0, s*.020), (.610, 0, s*.070), (.680, 0, s*.104), (.780, 0, s*.112)], [.0090, .0085, .0070, .0016], 's_rust', 8); scrap.weld((.555, .008, s*.022), (.590, .008, s*.050), .0055)
    chain((.420, .024, -.012), (.640, .020, -.022), .06, .0095); [sheet(lambda u, v, a=a: (.170+.020*a-.170*v*(1+.2*a), (u-.5)*.046+.02*math.sin(v*7+a), -.020-.110*v), 5, 10, .0022, 'fabric_red') for a in (0, 1)]; cell((.400, 0, .036), RX, .0150, .060, 'amber', 's_iron'); prof([(0, 0), (.0190, 0), (.0260, .010), (.0060, .120), (0, .122)], -1.040, 's_iron', 6, True, smooth=15)
def rifle_orrun():
    rifle()
    for s in (1, -1):
        F = 0 if s < 0 else 180
        for x, z, w, h, a, m in ((-.095, .046, .110, .046, 6, 's_rust'), (.232, .020, .090, .050, -8, 's_teal' if s < 0 else 's_mustard'), (-.340, .000, .120, .050, -20, 's_rust')): scrap.patch(w, h, TRS((x, s*(.0275 if x > -.3 else .0185), z), (0, a*-s*-1, F)), .0055, m, b=.0010)
        rebar((.280, s*.0310, .008), (.735, s*.0250, .012), .0060); [scrap.weld((x, s*.0290, .012), (x+.022, s*.0290, .012), .0042) for x in (.296, .612)]; scrap.weld((-.180, s*.0255, .076), (.200, s*.0255, .080), .0036)
    lathe([(.0190, 0), (.0330, 0), (.0350, .006), (.0350, .070), (.0300, .080), (.0190, .080)], 10, (.690, 0, .037), RX, 's_rust', b=.0014, smooth=20); claw(TRS((.700, 0, -.004), (0, 6, 0)), .110, .0085, -.15, 's_steel'); wrap(.380, .470, .0340, 's_rag', rr=.0055, z=.030); cable((-.100, -.030, .070), (.330, -.036, .050), .05, .0046, 's_copper'); cable((-.060, .030, .060), (.360, .036, .040), .06, .0050, 'rubber'); chain((-.430, .018, .010), (.300, .036, -.004), .10, .0095)
def flamethrower_orrun():
    flamethrower()
    for s in (1, -1):
        F = 0 if s < 0 else 180
        for x, z, w, h, a, m in ((-.105, .050, .080, .050, -6, 's_rust'), (.150, .052, .085, .052, 8, 's_mustard' if s < 0 else 's_teal')): scrap.patch(w, h, TRS((x, s*.0365, z), (0, a, F)), .0060, m, b=.0010)
        rebar((.200, s*.0470, .020), (.560, s*.0480, .020), .0060); scrap.weld((-.150, s*.0345, .082), (.110, s*.0345, .090), .0042)
    with track() as g:
        for s in (-1, 1): scrap.patch(.110, .120, TRS((-.099, s*.080, .072), (0, 0, -90)), .0060, 's_rust' if s < 0 else 's_mustard', b=.0010); scrap.weld((-.030, s*.0, -.12), (-.030, s*.0, .12), .0060)
        scrap.cog(.042, .012, TRS((-.076, 0, .100), (0, 0, -90)), 10, 's_rust'); chain((-.060, -.150, .150), (-.060, .150, .150), .09, .0110)
    group_xf(g.o, TRS((.12, .46, .0), (0, 90, 0)))
# ------------------------------------------------------------------
KIN = ('korrath', 'vexari', 'pyrran', 'thalassi', 'grumdar', 'aelun', 'skarn', 'myxil', 'orrun'); VIEW = dict(sword=dict(el=30, az=-20, k=.3), mace=dict(el=30, az=-26, k=.3), spear=dict(el=34, az=-50, k=.3), rifle=dict(el=20, az=-24, k=.3), flamethrower=dict(el=28, az=-24, k=.35), hand_cannon=dict(el=20, az=-26, k=.3, swap=scrap.SWAP))
ARMS = {n: (globals()[n], 2048, VIEW[n]) for n in VIEW}
for n_ in ('sword', 'mace', 'spear'):
    for k_ in KIN: ARMS[n_+'_'+k_] = (globals()[n_+'_'+k_], 2048, {**VIEW[n_], **({'swap': scrap.SWAP} if k_ == 'orrun' else {})})
SWAP_ = {**scrap.SWAP, 'shell': ['s_rust', 's_cream', 's_iron'], 'ash': ['s_rust', 's_iron', 's_cream'], 'navy': ['s_teal'], 'gunmetal': ['s_iron', 's_rust'], 'burnt': ['s_iron'], 'copper': ['s_copper'], 'crimson': ['s_mustard']}
for n_ in ('rifle', 'flamethrower'): ARMS[n_+'_orrun'] = (globals()[n_+'_orrun'], 2048, {**VIEW[n_], 'swap': SWAP_})
if __name__ == '__main__': run(ARMS, 'items')
