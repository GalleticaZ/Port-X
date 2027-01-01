"""The Skarn: a machine from the deep ocean, 1.95 m. No skin, no clothes, no face: a sensor slit, black alloy plates shaped by water,
and between them bundles of living metal, the regenerative biometal, that do the work of muscles. It breathes nothing and eats nothing,
so there are intakes and pump jets where a body would have lungs and calves. Every plate is rigid on one bone; only the bundles bend."""
import characters as C, numpy as np
from pmcore import *
import weapons as W_
X_, Y_, Z_ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
BULK = [1.]
class Sk:
    """collects parts bone by bone; mir() repeats the left side on the right"""
    def __init__(s): s.p = []
    def on(s, bone, fn, soft=None):
        with track() as g: fn()
        for o in g.o: s.p.append((o, bone, soft))
    def mir(s):
        for o, b, soft in list(s.p):
            if '.L' not in b: continue
            c = copy([o], Matrix.Diagonal((-1, 1, 1, 1)))[0]; q = tuple(Vector((-v.x, v.y, v.z)) for v in soft[1:]) if soft else None; s.p.append((c, b.replace('.L', '.R'), (soft[0].replace('.L', '.R'),)+q if soft else None))
def loft(a, b, secs, m='alloy', fr=(0, -1, 0), ch=.30, bv=.0022, M=None):
    """plate or casing along a-b. secs: (t, half width, half depth, shift sideways, shift to the front), corners cut by ch"""
    a, b = Vector(a), Vector(b); d = (b-a); u = d.normalized(); f = Vector(fr); f = (f-u*f.dot(u)).normalized(); w = u.cross(f); bm = bmesh.new(); V = []
    for t, hw, hd, *o in secs:
        hw, hd = hw*BULK[0], hd*BULK[0]
        ou, ov = (list(o)+[0, 0])[:2]; c = a+d*t+w*ou+f*ov; k = min(hw, hd)*ch*2; k = min(k, hw*.95, hd*.95)
        V.append([bm.verts.new(c+w*x+f*y) for x, y in ((hw, hd-k), (hw-k, hd), (-hw+k, hd), (-hw, hd-k), (-hw, -hd+k), (-hw+k, -hd), (hw-k, -hd), (hw, -hd+k))])
    for A, B in zip(V, V[1:]): [bm.faces.new([A[i], A[(i+1) % 8], B[(i+1) % 8], B[i]]) for i in range(8)]
    bm.faces.new(V[0]); bm.faces.new(V[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bev(bm, bv, 2, 22); return frombm(bm, 'loft', m, M, smooth=28)
def fin(pts, th, m='alloy', M=None, bv=.0016):
    """flat blade in the side plane (y, z), thickness across x, thinned to the edge"""
    n = len(pts); c = Vector((0, sum(p[0] for p in pts)/n, sum(p[1] for p in pts)/n)); bm = bmesh.new(); L = [[bm.verts.new((sx*th*.10, y, z)) for y, z in pts] for sx in (1, -1)]; K = [bm.verts.new((sx*th*.5, c.y, c.z)) for sx in (1, -1)]
    for q in (0, 1): [bm.faces.new([L[q][i], L[q][(i+1) % n], K[q]]) for i in range(n)]
    [bm.faces.new([L[0][i], L[1][i], L[1][(i+1) % n], L[0][(i+1) % n]]) for i in range(n)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return frombm(bm, 'fin', m, M, smooth=20)
def disc(c, ax, r, h, m='mirror', k=1): # turned joint cap
    return lathe([(0, -h/2), (r*.82, -h/2), (r, -h/2+h*.16), (r, h/2-h*.16), (r*.82, h/2), (r*.60, h/2), (r*.56, h/2-h*.12), (r*.26, h/2-h*.12), (r*.22, h/2+h*.05), (0, h/2+h*.05)], 28, m=m, M=aim_(c, ax), smooth=32, b=.0006)
def aim_(c, ax): return Matrix.Translation(Vector(c)) @ Vector(ax).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
def bundle(a, b, r, n=5, rr=.0085, tw=1.4, bow=.012, m='living', taper=(1., .8), ph=0):
    """strands of living metal, twisted like a tendon and swollen in the middle"""
    a, b = Vector(a), Vector(b); d = b-a; u = d.normalized(); p = u.orthogonal().normalized(); q = u.cross(p)
    for i in range(n):
        P = []; R_ = []
        for k in range(9): t = k/8; an = ph+i*6.2832/n+tw*t; k_ = (taper[0]*(1-t)+taper[1]*t)*(r*(.62+.38*math.sin(math.pi*t))+bow*math.sin(math.pi*t)*.5); P.append(a+d*t+(p*math.cos(an)+q*math.sin(an))*k_); R_.append(rr*(.72+.45*math.sin(math.pi*t)))
        tube(P, R_, m, 7, n=2, smooth=80)
def build(draft=False):
    for _ in build_steps(draft): pass
def build_steps(draft=False):
    t0 = time.time(); reset(); s = C.Spec('skarn', 'male'); s.name = 'skarn'; S = s.S; J = {k: Vector(v) for k, v in s.J.items()}; K = Sk(); mat('alloy', pattern='panel', a='#565c64', b='#383c43', scale=3., metal=.85, rough=(.28, .44), bump=.3, bdist=.0018, edge='#b4bac2', edge_metal=1., dirt='#0c0d0f', dirt_amt=.55); W_.ska()
    mat('living', pattern='smooth', a='#a9b2bb', b='#6d7883', metal=1., rough=(.05, .13), bump=.35, bdist=.0022, dirt_amt=.15, dirt='#10161c'); mat('deep', pattern='panel', a='#28485a', b='#152a36', scale=3., metal=.7, rough=(.20, .36), bump=.25, bdist=.0015, edge='#8b99a2', edge_metal=1., dirt='#0a0d10', dirt_amt=.5); v = lambda x, y, z: Vector((x*S, y*S, z*S))
    # ---------------- pelvis, belly, chest
    def pelvis():
        loft(v(0, .012, .885), v(0, .012, 1.030), [(0, .050*S, .046*S), (.25, .088*S, .068*S), (.72, .112*S, .078*S), (1, .092*S, .066*S)], 'alloy'); loft(v(0, -.062, .845), v(0, -.078, 1.015), [(0, .022*S, .014*S), (.55, .050*S, .018*S), (1, .062*S, .016*S)], 'deep', fr=(0, -1, .1)); glow(v(0, -.0975, .930), v(0, -.0985, .985), .0055*S, 'redglow', .004*S)
        loft(v(0, .085, .860), v(0, .092, 1.010), [(0, .030*S, .014*S), (.6, .062*S, .022*S), (1, .050*S, .016*S)], 'deep', fr=(0, 1, 0))
        for q in (1, -1): loft(v(q*.100, .012, 1.012), v(q*.128, .014, .900), [(0, .036*S, .060*S), (.5, .024*S, .066*S), (1, .012*S, .038*S)], 'alloy'); disc(v(q*.100, .005, .930), (q, 0, 0), .050*S, .070*S, 'mirror')
    BULK[0] = 1.12; K.on('hips', pelvis)
    def belly():
        for i in range(4): z = 1.055+.047*i; k = 1-.06*i*(3-i); loft(v(0, .055, z-.017), v(0, .055, z+.017), [(0, .046*S*k, .030*S), (.5, .054*S*k, .036*S), (1, .046*S*k, .030*S)], 'alloy'); fin([(.088*S, (z-.014)*S), (.122*S, (z-.026)*S), (.092*S, (z+.014)*S)], .018*S, 'mirror'); loft(v(0, -.066+.004*i, z-.020), v(0, -.070+.004*i, z+.022), [(0, .040*S*k, .010*S), (.5, .052*S*k, .013*S), (1, .044*S*k, .010*S)], 'deep')
    K.on('spine', belly)
    for q in (1, -1):
        for y0, y1, r in ((-.030, -.045, .026), (.016, .020, .030), (.058, .070, .022)): K.on('hips', lambda q=q, y0=y0, y1=y1, r=r: bundle(v(q*.060, y0, 1.005), v(q*.088, y1, 1.245), r*S, 5, .0090*S, 1.5*q, .012*S), ('chest', v(0, 0, 1.03), v(0, 0, 1.22)))
    def chest():
        loft(v(0, .010, 1.205), v(0, .020, 1.485), [(0, .080*S, .058*S), (.22, .118*S, .080*S), (.62, .158*S, .092*S), (.86, .150*S, .078*S), (1, .096*S, .056*S)], 'alloy', ch=.34, bv=.003)
        for q in (1, -1):
            loft(v(q*.030, -.086, 1.225), v(q*.040, -.066, 1.462), [(0, .020*S, .010*S), (.22, .040*S, .018*S, -q*.018*S, .006*S), (.62, .062*S, .022*S, -q*.040*S, .014*S), (.88, .058*S, .016*S, -q*.040*S, .006*S), (1, .036*S, .010*S, -q*.026*S)], 'deep', fr=(0, -1, .10), ch=.36, bv=.003)
            for i in range(4): box((.052*S, .007*S, .0060*S), v(q*.092, -.093+.002*i, 1.268+.0165*i), (12, q*14, 0), 'mirror', .0012)                                    # intake louvres under the breast
            loft(v(q*.138, .02, 1.255), v(q*.166, .02, 1.420), [(0, .012*S, .036*S), (.5, .018*S, .062*S), (1, .012*S, .042*S)], 'deep'); [bolt(v(q*(.142+.012*i), -.030, 1.290+.040*i), .0060*S, 'mirror', (q, -.5, 0)) for i in range(3)]
        glow(v(0, -.103, 1.262), v(0, -.104, 1.400), .0065*S, 'redglow', .006*S); lathe([(0, 0), (.019*S, 0), (.024*S, .004*S), (.024*S, .012*S), (.017*S, .012*S), (.015*S, .006*S), (0, .006*S)], 6, m='mirror', M=aim_(v(0, -.101, 1.425), (0, -1, .1)), smooth=12); lathe([(0, .0065*S), (.0140*S, .0065*S), (.011*S, .011*S), (0, .012*S)], 6, m='redglow', M=aim_(v(0, -.101, 1.425), (0, -1, .1)), smooth=12)
        loft(v(0, .100, 1.180), v(0, .108, 1.470), [(0, .024*S, .014*S), (.4, .040*S, .022*S), (.85, .036*S, .020*S), (1, .022*S, .012*S)], 'deep', fr=(0, 1, 0)); [fin([(.112*S, (1.215+.052*i)*S), (.176*S-.006*S*abs(i-2), (1.200+.052*i)*S), (.124*S, (1.248+.052*i)*S)], .020*S, 'mirror') for i in range(5)]
        for q in (1, -1): # twin pump jets on the back
            M = aim_(v(q*.088, .118, 1.255), (q*.10, .20, -1)); L = S; lathe([(0, -.150*L), (.014*L, -.148*L), (.034*L, -.110*L), (.041*L, -.040*L), (.041*L, .030*L), (.034*L, .074*L), (.029*L, .080*L), (.026*L, .076*L), (.030*L, .030*L), (0, .020*L)], 26, m='alloy', M=M, smooth=34, b=.0008); lathe([(.0415*L, -.010*L), (.0450*L, -.006*L), (.0450*L, .010*L), (.0415*L, .014*L)], 26, m='mirror', M=M, smooth=30); lathe([(0, .0225*L), (.0265*L, .0245*L), (.0265*L, .028*L), (0, .026*L)], 20, m='redglow', M=M, smooth=60); [box((.044*L, .0032*L, .020*L), (0, 0, .050*L), (0, 0, i*60), 'mirror', .0008, M=M @ Matrix.Translation((0, 0, .050*L)) @ Matrix.Rotation(i*math.pi/3, 4, 'Z')) for i in range(3)]
            for i in range(3): glow(v(q*(.060+.020*i), .1005-.004*i, 1.400), v(q*(.060+.020*i), .1005-.004*i, 1.438), .0045*S, 'redglow', .004*S)
    BULK[0] = 1.10; K.on('chest', chest); BULK[0] = 1.
    for q in (1, -1): K.on('chest', lambda q=q: bundle(v(q*.048, .024, 1.460), v(q*.030, .020, 1.672), .020*S, 5, .0100*S, 1.2*q, .004*S), ('head', v(0, 0, 1.50), v(0, 0, 1.63)))
    K.on('chest', lambda: bundle(v(0, -.036, 1.455), v(0, -.030, 1.655), .013*S, 4, .0085*S, 1., .003*S), ('head', v(0, 0, 1.50), v(0, 0, 1.63)))
    K.on('neck', lambda: [loft(v(0, .045+.001*i, 1.505+.030*i), v(0, .045+.001*i, 1.525+.030*i), [(0, .024*S, .020*S), (.5, .030*S, .025*S), (1, .024*S, .020*S)], 'alloy') for i in range(6)])
    K.on('chest', lambda: lathe([(.070*S, 0), (.092*S, .004*S), (.086*S, .030*S), (.072*S, .034*S), (.064*S, .020*S)], 8, v(0, .022, 1.470), m='alloy', smooth=20, b=.0016))
    # ---------------- head: a wedge that parts the water; one slit, no face
    def head():
        a, b = v(0, .060, 1.700), v(0, -.108, 1.668); loft(a, b, [(0, .044*S, .046*S), (.14, .062*S, .066*S), (.48, .070*S, .072*S, 0, .002*S), (.80, .054*S, .050*S, 0, -.006*S), (1, .030*S, .026*S, 0, -.012*S)], 'alloy', fr=(0, 0, 1), ch=.34, bv=.003)
        loft(v(0, .085, 1.768), v(0, -.100, 1.712), [(0, .016*S, .010*S), (.35, .038*S, .016*S), (.78, .042*S, .015*S), (1, .024*S, .009*S)], 'deep', fr=(0, 0, 1), ch=.36, bv=.0024)                     # brow plate
        for q in (1, -1):
            loft(v(q*.060, .040, 1.672), v(q*.032, -.112, 1.640), [(0, .010*S, .026*S), (.5, .014*S, .030*S), (1, .010*S, .016*S)], 'deep', fr=(0, 0, 1), bv=.002); box((.006*S, .070*S, .0125*S), v(q*.0595, -.056, 1.6945), (0, 0, -q*18), 'black', .0010); glow(v(q*.0670, -.030, 1.6965), v(q*.0480, -.0915, 1.6945), .0065*S, 'redglow', .006*S)
            disc(v(q*.074, .018, 1.690), (q, 0, 0), .0240*S, .018*S, 'mirror'); fin([(.000*S, 1.690*S), (.040*S, 1.676*S), (.165*S, 1.742*S), (.110*S, 1.748*S), (.018*S, 1.718*S)], .018*S, 'alloy', Matrix.Translation((q*.076*S, 0, 0)) @ Matrix.Rotation(q*.10, 4, 'Z'))
        glow(v(-.036, -.1075, 1.6930), v(.036, -.1075, 1.6930), .0060*S, 'redglow', .007*S); fin([(-.062*S, 1.735*S), (.066*S, 1.730*S), (.178*S, 1.772*S), (.100*S, 1.803*S), (.0, 1.788*S)], .022*S, 'mirror'); [box((.016*S, .004*S, .0040*S), v(0, -.1160, 1.655-.0085*i), (0, 0, 0), 'mirror', .0008) for i in range(3)]
    def head_():
        with track() as g: head()
        c = v(0, .020, 1.700); group_xf(g.o, Matrix.Translation(c-Vector((0, 0, .012*S))) @ Matrix.Scale(1.20, 4) @ Matrix.Translation(-c))
    K.on('head', head_)
    yield 'torso'
    # ---------------- arms (left; mirrored afterwards)
    sh, el, wr = J['shoulder'], J['elbow'], J['wrist']; u1, u2 = (el-sh).normalized(), (wr-el).normalized(); up = lambda u: (Z_-u*u.z).normalized(); hinge = u1.cross(Vector((0, -1, 0))).normalized()
    BULK[0] = 1.20
    for y, z in ((-.050, 1.405), (.062, 1.400), (-.030, 1.350)): K.on('chest', lambda y=y, z=z: bundle(v(.100, y, z), sh.lerp(el, .30)+Vector((0, y*.35, -.018))*S, .017*S, 5, .0088*S, 1.3, .006*S), ('upper_arm.L', v(.12, y, z), sh.lerp(el, .20)))
    K.on('shoulder.L', lambda: (loft(v(.090, .018, 1.440), sh+Vector((-.012, 0, .002))*S, [(0, .030*S, .034*S), (.5, .036*S, .040*S), (1, .030*S, .032*S)], 'alloy'), disc(sh+Vector((-.006, 0, 0))*S, (1, -.1, -.1), .050*S, .050*S, 'mirror')))
    def upper():
        ico_s(sh, .052*S, 'mirror'); o = up(u1)
        for i in range(3): p = sh+u1*(-.040+.038*i)*S+o*(.060-.007*i)*S; loft(p-Vector((0, .058-.006*i, 0))*S, p+Vector((0, .058-.006*i, 0))*S, [(0, .020*S, .007*S, 0, -.022*S), (.25, .030*S, .010*S, 0, -.003*S), (.5, .033*S, .011*S), (.75, .030*S, .010*S, 0, -.003*S), (1, .020*S, .007*S, 0, -.022*S)], ('deep', 'alloy', 'alloy')[i], fr=tuple(o), ch=.34, bv=.0022)
        p = sh+o*.066*S; fin([(-.030*S, 0), (.030*S, -.004*S), (.125*S, .052*S), (.060*S, .040*S), (.0, .026*S)], .014*S, 'mirror', Matrix.Translation(p-u1*.012*S))
        loft(sh.lerp(el, .08), sh.lerp(el, .90), [(0, .024*S, .024*S), (.38, .037*S, .035*S), (.8, .033*S, .031*S), (1, .024*S, .024*S)], 'alloy'); loft(sh.lerp(el, .38)+o*.034*S, sh.lerp(el, .82)+o*.030*S, [(0, .012*S, .007*S), (.5, .020*S, .010*S), (1, .012*S, .006*S)], 'deep', fr=tuple(o)); a = sh.lerp(el, .45)+o*.0445*S; glow(a, a+u1*.060*S, .0042*S, 'redglow', .003*S)
    K.on('upper_arm.L', upper)
    for y in (-.024, .024): K.on('upper_arm.L', lambda y=y: bundle(sh.lerp(el, .55)+Vector((0, y, -.012))*S, el.lerp(wr, .22)+Vector((0, y, -.008))*S, .015*S, 4, .0070*S, 1.4, .006*S), ('forearm.L', sh.lerp(el, .84), el.lerp(wr, .16)))
    def fore():
        o = up(u2); disc(el, hinge, .034*S, .082*S, 'mirror'); loft(el.lerp(wr, .10), el.lerp(wr, .94), [(0, .028*S, .028*S), (.18, .041*S, .040*S), (.55, .039*S, .037*S), (.88, .028*S, .026*S), (1, .024*S, .022*S)], 'alloy', ch=.34, bv=.0026); loft(el.lerp(wr, .05)+o*.038*S, el.lerp(wr, .90)+o*.026*S, [(0, .012*S, .008*S), (.25, .028*S, .013*S), (.7, .024*S, .011*S), (1, .013*S, .006*S)], 'deep', fr=tuple(o), ch=.36)
        a = el.lerp(wr, .34)+o*.0525*S; [glow(a+u2*.026*S*i, a+u2*(.026*i+.015)*S, .0062*S, 'redglow', .003*S) for i in range(3)]; b_ = Vector((0, 1, 0)); [rod(el.lerp(wr, .16)+Vector((0, q*.043, -.010))*S, el.lerp(wr, .60)+Vector((0, q*.038, -.008))*S, .0060*S, 'mirror', b=.0006) for q in (1, -1)]
        c = Matrix((b_.cross(u2).normalized(), b_, u2)).transposed().to_4x4(); fin([(.034*S, .040*S), (.060*S, .000*S), (.118*S, -.070*S), (.090*S, .060*S), (.034*S, .170*S)], .013*S, 'mirror', Matrix.Translation(el.lerp(wr, .12)) @ c); disc(wr-u2*.010*S, u2, .0265*S, .018*S, 'mirror')
    K.on('forearm.L', fore)
    BULK[0] = 1.06; Wr, dv, fw, n_, g_ = s.fing['palm']; dv, fw, n_, Wr = (Vector(a) for a in (dv, fw, n_, Wr))
    K.on('hand.L', lambda: (loft(Wr+dv*.006*g_, Wr+dv*.086*g_, [(0, .020*g_, .012*g_), (.35, .032*g_, .015*g_), (1, .034*g_, .012*g_)], 'alloy', fr=tuple(-n_), ch=.36), loft(Wr+dv*.014*g_-n_*.014*g_, Wr+dv*.080*g_-n_*.012*g_, [(0, .012*g_, .004*g_), (.4, .025*g_, .006*g_), (1, .024*g_, .004*g_)], 'deep', fr=tuple(-n_))))
    for i, (b0, m0, e0) in enumerate(s.fing['f']+[s.fing['t']]):
        nm = 'thumb' if i == len(s.fing['f']) else ('index', 'middle', 'ring')[i]; b0, m0, e0 = Vector(b0), Vector(m0), Vector(e0); k = g_*(1.12 if nm == 'thumb' else 1.); ax = (m0-b0).cross(n_).normalized()
        K.on(f'{nm}1.L', lambda b0=b0, m0=m0, k=k, ax=ax: (disc(b0, ax, .0105*k, .0225*k, 'mirror'), loft(b0.lerp(m0, .12), b0.lerp(m0, .92), [(0, .0088*k, .0080*k), (.4, .0105*k, .0098*k), (1, .0085*k, .0080*k)], 'alloy', fr=tuple(-n_), bv=.0010)))
        K.on(f'{nm}2.L', lambda m0=m0, e0=e0, k=k, ax=ax: (disc(m0, ax, .0092*k, .0200*k, 'mirror'), loft(m0.lerp(e0, .14), m0+(e0-m0)*1.22, [(0, .0078*k, .0074*k), (.4, .0090*k, .0086*k), (.75, .0068*k, .0064*k), (1, .0018*k, .0020*k, 0, -.0030*k)], 'alloy', fr=tuple(-n_), bv=.0008)))
    yield 'arms'
    # ---------------- legs
    BULK[0] = 1.20; hp, kn, an, ba, to = (J[k] for k in ('hip', 'knee', 'ankle', 'ball', 'toe'))
    BULK[0] = 1.20
    for x, y in ((.010, -.040), (.040, .010), (-.012, .050)): K.on('hips', lambda x=x, y=y: bundle(v(.082+x*.6, .010+y*.8, .985), hp.lerp(kn, .26)+Vector((x, y, 0))*S, .020*S, 5, .0100*S, 1.2, .006*S), ('thigh.L', hp+Vector((0, 0, .04))*S, hp.lerp(kn, .16)))
    def thigh():
        ico_s(hp, .062*S, 'mirror'); loft(hp.lerp(kn, .02), hp.lerp(kn, .90), [(0, .040*S, .046*S), (.25, .058*S, .062*S), (.7, .046*S, .048*S), (1, .034*S, .036*S)], 'alloy', ch=.34, bv=.003); loft(hp.lerp(kn, .16)+Vector((.010, -.052, 0))*S, hp.lerp(kn, .84)+Vector((0, -.042, 0))*S, [(0, .022*S, .010*S), (.3, .042*S, .017*S), (.75, .034*S, .014*S), (1, .020*S, .008*S)], 'deep', ch=.36, bv=.0026)
        loft(hp.lerp(kn, .06)+Vector((.058, .004, 0))*S, hp.lerp(kn, .70)+Vector((.046, .004, 0))*S, [(0, .030*S, .007*S), (.3, .044*S, .011*S), (1, .022*S, .006*S)], 'alloy', fr=(1, 0, 0), ch=.36); a = hp.lerp(kn, .26)+Vector((.0705, .004, 0))*S; glow(a, a+(kn-hp).normalized()*.110*S, .0050*S, 'redglow', .003*S)
    K.on('thigh.L', thigh)
    for x in (-.026, .026): K.on('thigh.L', lambda x=x: bundle(hp.lerp(kn, .52)+Vector((x, .036, 0))*S, kn.lerp(an, .22)+Vector((x*.8, .034, 0))*S, .017*S, 5, .0085*S, 1.5, .010*S), ('shin.L', hp.lerp(kn, .86), kn.lerp(an, .14)))
    def shin():
        disc(kn, (1, 0, 0), .042*S, .100*S, 'mirror'); loft(kn+Vector((0, -.050, -.052))*S, kn+Vector((0, -.046, .062))*S, [(0, .018*S, .008*S), (.45, .038*S, .015*S, 0, .008*S), (.8, .030*S, .012*S), (1, .012*S, .006*S)], 'deep', ch=.36, bv=.0026)
        loft(kn.lerp(an, .10), kn.lerp(an, .93), [(0, .034*S, .034*S), (.22, .050*S, .052*S, 0, -.008*S), (.6, .040*S, .040*S), (1, .026*S, .028*S)], 'alloy', ch=.34, bv=.003); loft(kn.lerp(an, .16)+Vector((0, -.043, 0))*S, kn.lerp(an, .90)+Vector((0, -.030, 0))*S, [(0, .014*S, .008*S), (.3, .030*S, .013*S), (1, .015*S, .006*S)], 'deep', ch=.36); a = kn.lerp(an, .34)+Vector((0, -.0555, 0))*S; glow(a, a+(an-kn).normalized()*.090*S, .0052*S, 'redglow', .003*S)
        M = aim_(kn.lerp(an, .36)+Vector((0, .058, 0))*S, (0, .10, -1)); lathe([(0, -.075*S), (.016*S, -.072*S), (.030*S, -.040*S), (.032*S, .020*S), (.025*S, .058*S), (.020*S, .056*S), (.022*S, .020*S), (0, .014*S)], 22, m='alloy', M=M, smooth=34, b=.0006); lathe([(0, .0160*S), (.0195*S, .0180*S), (0, .0205*S)], 18, m='redglow', M=M, smooth=60)                      # pump jet in the calf
        for q in (1, -1): fin([(.010*S, .0), (.060*S, -.030*S), (.128*S, -.120*S), (.080*S, -.100*S), (.016*S, -.130*S)], .012*S, 'mirror', Matrix.Translation(kn.lerp(an, .20)+Vector((q*.044, .0, 0))*S) @ Matrix.Rotation(-q*.35, 4, 'Z'))
        disc(an, (1, 0, 0), .029*S, .078*S, 'mirror')
    K.on('shin.L', shin)
    def foot():
        g = lambda dx, dy, z: Vector((ba.x+dx*S, ba.y+dy*S, z*S)); loft(Vector((an.x, an.y+.052*S, .036*S)), g(0, .010, .034), [(0, .026*S, .030*S), (.35, .038*S, .036*S, 0, .008*S), (1, .042*S, .024*S)], 'alloy', fr=(0, 0, 1), ch=.34, bv=.0026); loft(Vector((an.x, an.y-.020*S, .086*S)), g(0, .000, .062), [(0, .018*S, .008*S), (.5, .030*S, .011*S), (1, .026*S, .006*S)], 'deep', fr=(0, .5, 1)); box((.076*S, .150*S, .010*S), (ba.x-.006*S, (an.y+ba.y)/2+.012*S, .005*S), (0, 0, 0), 'rubber', .003); [box((.064*S, .008*S, .006*S), (ba.x-.006*S, ba.y+.020*S+.026*S*i, .0125*S), (0, 0, 0), 'mirror', .001) for i in range(4)]
        loft(Vector((an.x, an.y+.040*S, .040*S)), Vector((an.x, an.y+.105*S, .012*S)), [(0, .018*S, .018*S), (.6, .015*S, .013*S), (1, .006*S, .010*S)], 'mirror', fr=(0, 0, 1))
    K.on('foot.L', foot)
    def toes():
        for i in range(3): u = i-1; a = Vector((ba.x+u*.027*S, ba.y+.006*S, .028*S)); b = Vector((to.x+u*.044*S, to.y+.014*S*abs(u), .018*S)); disc(a, (1, 0, 0), .0165*S, .024*S, 'mirror'); loft(a, b, [(0, .0130*S, .0150*S), (.5, .0150*S, .0165*S), (1, .0110*S, .0115*S)], 'alloy', fr=(0, 0, 1), bv=.0014); loft(b-(b-a)*.08, b+Vector((u*.010, -.046, -.012))*S, [(0, .0100*S, .0110*S), (.5, .0072*S, .0085*S), (1, .0012*S, .0020*S, 0, -.003*S)], 'mirror', fr=(0, 0, 1), bv=.0008)
    K.on('toes.L', toes); K.mir()
    BULK[0] = 1.; yield 'legs'
    # ---------------- weights: a plate belongs to one bone, a bundle goes from one to the next
    arm = C.rig(s); obs_ = []
    for o, b, soft in K.p:
        me = o.data; n = len(me.vertices)
        if soft is None: o.vertex_groups.new(name=b).add(list(range(n)), 1., 'REPLACE')
        else:
            b2, p, q = soft; A, B = o.vertex_groups.new(name=b), o.vertex_groups.new(name=b2); d = q-p; L = d.length_squared
            for x in me.vertices: t = min(1, max(0, (x.co-p).dot(d)/L)); t = t*t*(3-2*t); A.add([x.index], 1-t, 'REPLACE') if t < .999 else None; B.add([x.index], t, 'REPLACE') if t > .001 else None
        obs_.append(o)
    body = join(obs_, 'skarn_body'); d = body.dimensions.copy(); print('  skarn tris', tris(body), [round(x, 2) for x in d], flush=True)
    if not draft: yield 'bake'; unwrap(body, .002, 60); bake(body, 4096 if False else 2048, os.path.join(OUT, 'characters', 'textures', 'skarn'), samples=(8, 16, 8)); body.parent = arm; md = body.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    dd = os.environ.get('PM_DRAFT', OUT) if draft else os.path.join(OUT, '_previews', 'characters'); rs, sp = (640, 20) if draft else (1000, 64)
    if not draft: export_glb([arm, body], os.path.join(OUT, 'characters', 'skarn.glb')); json.dump(dict(name='skarn', category='characters', tris={'body': tris(body)}, texture='2048', size_m=[round(float(x), 3) for x in d], bones=len(arm.data.bones), parts=['body']), open(os.path.join(SRC, 'info', 'skarn.json'), 'w'))
    for k, az, el in (('base', -28, 13), ('back', 150, 14)): studio([body], os.path.join(dd, f'skarn_{k}.jpg'), res=rs, az=az, el=el, samples=sp, lens=85)
    me = body.data.copy(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[x for x in bm.verts if x.co.z < 1.36*S or abs(x.co.x) > .24*S], context='VERTS'); bm.to_mesh(me); bm.free(); f = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(f); studio([f], os.path.join(dd, 'skarn_face.jpg'), res=900, az=-32, el=6, samples=32, lens=85, ground=False); bpy.data.objects.remove(f); print(f'[char] skarn {time.time()-t0:.0f}s', flush=True)
def ico_s(c, r, m): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r); return frombm(bm, 'ball', m, Matrix.Translation(Vector(c)), smooth=80)
