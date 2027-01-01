"""Ten trees and ten bushes for every environment of the notes that has plants (Barren has none: 'no breathable air and no vegetation').
Colours follow the table 'By environment': Frozen white and ice blue, Desert sand and ochre, Jungle dark green and yellow, Oceanic turquoise and coral,
Volcanic black and deep red, Industrial rust and mustard, Alien violet, acid green and magenta."""
from flora import *
def base(a='#6b5540', b='#2c2118', stem=None, **k):
    bark('bark', a, b, **k); bark('stem', stem or C(a, 1.05), C(stem or b, .8), bump=.3, bdist=.003, scale=5); mat('snow', pattern='noise', a='#eef3f7', b='#cfdde8', scale=6, rough=(.55, .8), bump=.5, bdist=.01, dirt_amt=0, isl=.03); mat('ice', pattern='smooth', a='#b4dbec', b='#7fb6d2', rough=(.06, .2), bump=.2, bdist=.01, dirt_amt=0)
    leafy('pollen', '#e8b832', '#a87414', stripe=0); mat('thorn', pattern='smooth', a='#d8c9a0', b='#8f7c55', rough=(.4, .6), dirt_amt=.2); mat('lit', pattern='smooth', a='#ff8a3c', b='#ff5a14', emit='#ff5a14', emit_s=4., dirt_amt=0)
def L_(a, **k): return shade('leaf', a, 3, **k)
def F_(a, n=2, key='petal', **k): k.setdefault('stripe', 5.); return shade(key, a, n, **k)
def shrub(n=9, L=.7, r=.012, lean=.55, side=3, m='bark', wig=.12, grav=-.25, p0=.05, sr=.5):
    """several stems from one foot, each with side shoots; fills the tips"""
    T = []
    for i in range(n):
        a = i*GA; k = lean*(.35+.65*(i+.5)/n)**.8; d = Vector((math.cos(a)*k, math.sin(a)*k, 1)); l = L*R.uniform(.78, 1.12)*(1.05-.25*k); Q, rr = limb(Vector((math.cos(a), math.sin(a), 0))*p0*math.sqrt(i/n), d, l, r, r*.35, m, 5, 5, wig, grav, .5); T.append(at(Q, 1.)+(1,))
        for j in range(side): t = .38+.55*j/max(1, side); q, e = at(Q, t); o = Matrix.Rotation(j*GA+i, 3, e) @ e.orthogonal().normalized(); S, _ = limb(q, e*.8+o*.8+UP*.2, l*sr*(1.1-.5*t), r*.55, r*.2, m, 4, 3, wig, grav); T += [at(S, .6)+(2,), at(S, 1.)+(2,)]
    P_().tips = T; return T
def mound(ids, r=.5, h=.4, n=70, s=1., out=1., base_=.0, core=None):
    """cushion: sprays standing out of a low dome"""
    if core: ico_(1., (0, 0, 0), core, (r*.80, r*.80, h*.78), 3, .12)
    for i in range(n): z = 1-(i+.5)/n*(1-base_); k = math.sqrt(1-z*z); a = i*GA; v = Vector((math.cos(a)*k, math.sin(a)*k, z)); p = Vector((v.x*r*.72, v.y*r*.72, v.z*h*.72)); put(ids, aim(p, Vector((v.x*out, v.y*out, v.z+.25))+Vector([R.uniform(-.22, .22) for _ in range(3)]), R.uniform(-.6, .6), s*R.uniform(.8, 1.2)), v, None)
def clump(ids, n=24, r=.12, lean=.6, s=1., p=(0, 0)):
    for i in range(n): a = i*GA; q = math.sqrt((i+.5)/n); put(ids, aim((p[0]+math.cos(a)*r*q, p[1]+math.sin(a)*r*q, 0), (math.cos(a)*lean*(q+.15), math.sin(a)*lean*(q+.15), 1), R.uniform(-3, 3), s*R.uniform(.72, 1.12)*(1.08-.3*q)), None, None)
def ribs(pts, r, n=12, m='skin', dep=.16, dome=True, sub=3):
    """fluted cactus column along pts"""
    C_ = catmull(pts, sub); L = len(C_); rs = np.interp(np.linspace(0, 1, L), np.linspace(0, 1, len(r)), r) if hasattr(r, '__len__') else [r]*L; C_ = [Vector(c) for c in C_]; rs = list(rs)
    if dome: d = (C_[-1]-C_[-2]).normalized(); q = rs[-1]; e = C_[-1]; C_ += [e+d*q*k for k in (.35, .65, .85, .95)]; rs += [q*k for k in (.92, .72, .45, .12)]
    bm = bmesh.new(); V = []; u = None; k = n*4; W = []
    for i, c in enumerate(C_):
        t = (C_[min(i+1, len(C_)-1)]-C_[max(0, i-1)]).normalized(); u = Vector((1, 0, 0)) if u is None else u; u = (u-t*u.dot(t)).normalized(); w = t.cross(u); row = []
        for j in range(k): a = j*6.28318/k; q = rs[i]*(1-dep*(.5-.5*math.cos(a*n))); row.append(bm.verts.new(c+(u*math.cos(a)+w*math.sin(a))*q))
        V.append(row); W.append((c, u.copy(), w, t, rs[i]))
    for A, B in zip(V, V[1:]): [bm.faces.new([A[j], A[(j+1) % k], B[(j+1) % k], B[j]]) for j in range(k)]
    bm.faces.new(V[-1]); frombm(bm, 'ribs', m, smooth=80); return W, n
def spines(W, ids, every=2, s=1., skip=0):
    X, n = W
    for i in range(1+skip, len(X), every):
        c, u, w, t, r = X[i]
        for j in range(n): a = j*6.28318/n; o = u*math.cos(a)+w*math.sin(a); put(ids, aim(c+o*r*.99, o, R.uniform(0, 6), s*R.uniform(.8, 1.2)))
def star(m='thorn', l=.05, n=6):
    def f(i): [leaf(l*R.uniform(.7, 1.2), l*.10, 'needle', m, 0, 0, 1, M=aim((0, 0, 0), (.55, math.cos(a), math.sin(a)))) for a in [k*6.283/n for k in range(n)]]; leaf(l*1.5, l*.12, 'needle', m, 0, 0, 1)
    return proto(f, 2)
def palm(H, r, ids, n=18, bend=.12, rings=True, m='bark', lo=-38, hi=72, s=1., nuts=None, swell=0., p=(0, 0, 0), d=(0, 0, 1), sk=.0):
    """ringed trunk with a crown of fronds; returns the top"""
    a = R.uniform(0, 6.28); sx = [Vector(p)+Vector((d[0], d[1], 0))*H*t+Vector((math.cos(a), math.sin(a), 0))*bend*H*t*t+UP*(H*t-.12) for t in np.linspace(0, 1, 9)]; k = 8 if rings else 2; Q = catmull(sx, k); rr = []
    for i in range(len(Q)): t = i/(len(Q)-1); rr.append(r*(1.0+.55*math.exp(-t*9)-.28*t+swell*math.sin(math.pi*min(1, t*1.4)))*(1+(.07 if i % 2 else -.05)*rings))
    tube(Q, rr, m, 12, raw=True, smooth=50); top = Q[-1]; e = (Q[-1]-Q[-4]).normalized(); ico_(r*1.15, top, m, (1, 1, 1.4), 2)
    for i in range(n): t = i/(n-1); el = math.radians(hi+(lo-hi)*t+R.uniform(-5, 5)); b = i*GA; q = Vector((math.cos(b)*math.cos(el), math.sin(b)*math.cos(el), math.sin(el)))+e*.25; put(ids, aim(top+UP*r*(.9-1.3*t)+q*r*.4, q, R.uniform(-.2, .2), s*R.uniform(.88, 1.08)*(.72+.28*min(1, t*3))), None, 0 if t < .45 else 1 if t < .8 else 2)
    if nuts: [ico_(nuts[1], top+Vector((math.cos(i*1.26)*r*1.9, math.sin(i*1.26)*r*1.9, -r*1.3-(i % 2)*nuts[1])), nuts[0], (1, 1, 1.2), 2) for i in range(nuts[2])]
    return top
def fir(H, r, ids, whorls=13, per=6, spread=.30, s=1., first=.10, power=.9, dip=-.12, lean=(0, 0), bare=0, m='bark', wig=.03, one=None):
    """conifer: whorls of level boughs; every bough carries sprays on both sides"""
    whorls = round(whorls*1.4); s0 = s; s = s*1.45; Q, rr = limb((0, 0, -r*.6), (lean[0], lean[1], 1), H, r, r*.05, m, 9, 12, wig, 0, .8); roots(r, 5, m=m)
    for w in range(whorls):
        t = first+(1-first)*(w/whorls)**.92; q, e = at(Q, t); l = H*spread*((1-(t-first)/(1-first))**power+.06); a0 = w*1.1
        for i in range(per):
            a = a0+i*6.283/per+R.uniform(-.2, .2); u = Vector((math.cos(a), math.sin(a), dip+.55*t+R.uniform(-.06, .06)))
            if one is not None and u.dot(Vector(one)) < R.uniform(-.75, -.1): u = -u*.45
            l2 = l*R.uniform(.82, 1.1)*max(.3, u.length); E = q+u.normalized()*l2; tube([q, q.lerp(E, .5)+UP*l2*.05, E-UP*l2*.06], [r*.20*(1-t*.6), r*.12*(1-t*.6), r*.03], m, 4, n=2)
            if R.random() < bare: continue
            nn = max(1, int(l2/(.36*s0)))
            for j in range(nn): k = (j+.7)/nn; p = q.lerp(E, k*.90)-UP*l2*.06*k*k; [put(ids, aim(p, u.normalized()+Vector((-u.y, u.x, 0))*z, R.uniform(-.2, .2), s*R.uniform(.85, 1.15)*(.80+.2*(1-k))), Vector((u.x, u.y, (t-.4))), 0 if k > .6 and t > .2 else 1 if k > .3 else 2) for z in ((0,) if j == nn-1 else (.85, -.85))]
    q, e = at(Q, 1.); [put(ids, aim(q-e*.1, e+Vector((math.cos(i*2.1), math.sin(i*2.1), 0))*.35, 0, s*.62), Vector((0, 0, 1)), 1) for i in range(4)]
def shroomcap(p, r, h=.5, m='cap', g='gill', tilt=(0, 0), curl=.10, bell=0., seg=28, spots=None, d=None):
    """cap with gills underneath; h = height over radius"""
    M = Matrix.Translation(Vector(p)) @ Matrix.Rotation(tilt[0], 4, 'X') @ Matrix.Rotation(tilt[1], 4, 'Y')
    lathe([(0, r*h*.10), (r*.35, r*h*.02), (r*.80, -r*bell*.6), (r*.985, -r*(curl+bell)), (r, -r*(curl+bell)*.92), (r*.93, r*h*.25-r*bell*.5), (r*.74, r*h*.60-r*bell*.15), (r*.45, r*h*.88), (r*.18, r*h), (0, r*h*1.02)], seg, m=m, M=M, smooth=75, wob=.09)
    for i in range(seg): a = i*6.283/seg; u = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-u.y, u.x, 0)); me = bpy.data.meshes.new('g'); me.from_pydata([M @ (u*r*x+UP*r*z) for x, z in ((.16, .05*h), (.62, -.02-bell*.35), (.95, -(curl+bell)*.9), (.62, -.13-bell*.45), (.18, -.10))], [], [(0, 1, 3, 4), (1, 2, 3)]); link(me, 'g', g, smooth=None)
    if spots:
        for i in range(spots[1]): a = i*GA; t = .15+.62*math.sqrt((i+.5)/spots[1]); z = h*(1.0-.95*t**2.6)-bell*max(0, t-.5)*.5; ico_(r*R.uniform(.035, .075), M @ Vector((math.cos(a)*r*t, math.sin(a)*r*t, r*z)), spots[0], (1, 1, .5), 1)
def hang(p, l, r=.008, m='stem', sway=.05, bead=None): # hanging root, icicle, vine
    p = Vector(p); s = Vector((R.uniform(-1, 1), R.uniform(-1, 1), 0))*sway*l; tube([p, p+s*.5-UP*l*.5, p+s-UP*l], [r, r*.75, r*.15], m, 5, n=2)
    if bead: ico_(bead[1], p+s-UP*l, bead[0], sub=2)
def rockfoot(r=.3, n=4, m='footstone', a='#5d5a58', b='#34312f'): mat(m, pattern='stone', a=a, b=b, scale=4, rough=(.8, .96), bump=.8, bdist=.02, dirt_amt=.4); [ico_(r*R.uniform(.25, .45), (math.cos(i*GA)*r*.8, math.sin(i*GA)*r*.8, r*.04), m, (1.2, 1, .7), 2, .35) for i in range(n)]
T_, S_ = {}, {}       # trees, shrubs: name -> (recipe, environment)
def T(env): return lambda f: T_.__setitem__(f.__name__, (f, env)) or f
def S(env): return lambda f: S_.__setitem__(f.__name__, (f, env)) or f
def twigtree(leafargs, per=3, s=1., keep=1., **k): tree(**k); leaves(twig(**leafargs), per, s, keep=keep)
# ================================================================== FROZEN
fz = 'Frozen'
@T(fz)
def frost_fir(): base('#5a5048', '#2b2624', moss='#9fb2b8'); fir(9.5, .20, needles(L_('#46705f', tip='#8fb4b4', stripe=0), .85, .42, 13, nl=.13), 13, 6, .27, 1.0)
@T(fz)
def snow_spruce(): base('#54483e', '#28221e'); fir(7.2, .19, needles(L_('#33584f', stripe=0), .80, .44, 12, nl=.12, snow=1., droop=.42), 10, 6, .31, 1.0, .06, .8, -.42)
@T(fz)
def golden_larch(): base('#7d5a44', '#3a261c'); fir(8.5, .17, needles(L_('#c9a13c', stripe=0), .70, .34, 10, nl=.09, droop=.3), 11, 5, .24, 1.0, .18, .75, -.05, bare=.22)
@T(fz)
def ice_birch(): base('#dfe2e1', '#aeb4b6', scars='#2a2a2c', stem='#5d4a40', bump=.4); twigtree(dict(cols=L_('#8fb8a8', tip='#d4e6e4'), L=.45, leafs=9, lw=(.115, .080), droop=.4), 4, 1., H=8, r=.12, first=.36, forks=(11, 4), ang=(48, 42), ratio=(.30, .42), grav=(-.1, .35), split=3, root=6)
@T(fz)
def windbent_pine():
    base('#6a5646', '#30261f'); ids = needles(L_('#4c6f58', stripe=0, tip='#b9d0cf'), .52, .26, 12, nl=.12, droop=-.05); T0 = tree(4.6, .24, first=.30, forks=(9, 5), ang=(70, 45), ratio=(.42, .45), lean=(.95, .1), wig=.22, grav=(-.35, -.2), umbrella=.55, knots=.18, root=7)
    leaves(ids, 3, 1.05, out=.35, up=.45)
@T(fz)
def blue_cypress(): base('#6e5f55', '#352c28'); ids = needles(L_('#5f8f9c', stripe=0, tip='#d6e8ee'), .50, .22, 11, nl=.06, droop=-.2); fir(8.8, .18, ids, 16, 6, .13, 1.05, .05, .45, .9)
@T(fz)
def icicle_willow():
    base('#77706a', '#3b3734'); T0 = tree(6.2, .24, first=.38, forks=(8, 5), ang=(52, 50), ratio=(.46, .5), grav=(-.1, 1.5), root=6)
    ids = twig(L_('#a4c6c4', tip='#dcebee'), .85, 12, (.13, .034), 'lance', droop=.15, spread=32); [put(ids, aim(p, Vector((d.x*.25, d.y*.25, -1)), R.uniform(0, 6), R.uniform(.8, 1.3)), Vector((p.x*.4, p.y*.4, .5))) for p, d, _ in T0 for _ in range(3)]; [hang(p, R.uniform(.18, .5), .018, 'ice', .0) for p, d, l in T0[::3]]
@T(fz)
def frozen_snag():
    base('#8d8a88', '#4b4847'); T0 = tree(6.0, .26, first=.30, forks=(7, 5), ang=(62, 50), ratio=(.40, .5), wig=.26, grav=(-.1, .1), knots=.22, root=7)
    for Q, l in P_().limbs: # snow lies on the level parts, ice hangs under them
        for i in range(len(Q)-1):
            d = (Q[i+1]-Q[i])
            if abs(d.normalized().z) < .72 and l == 1: tube([Q[i]+UP*.03, (Q[i]+Q[i+1])/2+UP*.055, Q[i+1]+UP*.03], [.03, .055, .03], 'snow', 6, n=2, flat=.6)
            if R.random() < .55: hang((Q[i]+Q[i+1])/2, R.uniform(.12, .42), .016, 'ice', 0)
@T(fz)
def crystal_aspen():
    base('#cfdbe2', '#93a9b8', scars='#4d6170', bump=.35); T0 = tree(7.0, .13, first=.40, forks=(9, 4), ang=(38, 40), ratio=(.32, .42), root=5)
    def shard(i): stalk([(0, 0, 0), (.30, 0, 0)], [.006, .003], 'stem', 4); [lathe([(0, 0), (.022, .02), (.030, .07), (0, .17)], 5, m='ice', M=aim((.06+.05*j, 0, 0), (.5, math.cos(j*GA), math.sin(j*GA))) @ TRS((0, 0, 0), (0, 90, 0)), smooth=8) for j in range(6)]
    leaves(proto(shard, 3), 4, 1.15)
@T(fz)
def snow_gum(): base('#b9b0a2', '#7d7468', scars='#5a4636', bump=.4, stem='#7a4434'); twigtree(dict(cols=L_('#6f9080', vein='#c9dcd2'), L=.42, leafs=10, lw=(.13, .035), shape='lance', droop=.5, spread=45), 4, 1., H=4.8, r=.17, first=.34, forks=(6, 5), ang=(46, 45), ratio=(.52, .5), split=3, umbrella=.35, wig=.2, root=6); [ico_(.16, t[0]+UP*.12, 'snow', (1.5, 1.2, .5), 2, .4) for t in P_().tips[::6]]
@S(fz)
def snow_juniper(): base('#6a5040', '#33241c'); shrub(11, .55, .014, 1.7, 3, grav=.1); leaves(needles(L_('#4a7568', stripe=0, tip='#c9dfe2'), .30, .16, 9, nl=.05, droop=.1), 3, 1.); [ico_(.085, p+UP*.05+Vector(d)*.05, 'snow', (1.5, 1.2, .5), 2, .45) for p, d, l in P_().tips[::4]]
@S(fz)
def frost_heather():
    base('#5c4238', '#2c1f1a'); F = F_('#b98fc0', 2, stripe=0); G = L_('#5d7a6a', stripe=0)
    def f(i): stalk([(0, 0, 0), (.24, 0, 0)], [.004, .0015], 'stem', 3); [leaf(.030, .007, 'needle', G[i], 0, .1, 1, M=aim((.02+.012*j, 0, 0), (.8, math.cos(j*GA), math.sin(j*GA)))) for j in range(12)]; [leaf(.017, .014, 'ovate', F[j % 2], .6, -.2, 2, M=aim((.11+.0095*j, 0, 0), (.6, math.cos(j*GA), math.sin(j*GA)))) for j in range(14)]
    shrub(16, .28, .006, 1.0, 2, m='stem'); leaves(proto(f, 3), 3, 1.)
@S(fz)
def ice_holly():
    base('#6f6a5c', '#38352d'); mat('berry', pattern='smooth', a='#c4202a', b='#8a0f1a', rough=(.12, .25), dirt_amt=0); shrub(8, .95, .018, .55, 4); leaves(twig(L_('#2f5c48', gloss=.22, vein='#a9c9b0'), .26, 8, (.085, .055), 'ovate', fold=.45, n=6, lobes=3, fruit=('berry', .011, 3)), 3, 1.05)
@S(fz)
def cotton_sedge():
    base('#8a8f5c', '#4f5434', stem='#93a06a'); clump(blades(L_('#8fa27a', stripe=0, tip='#c8b27a'), .55, .010, 'sword', 0, .55, 5), 110, .16, .75); mat('fluff', pattern='fur', a='#f7f8f5', b='#d4dcdd', scale=9, bump=.8, bdist=.004, rough=(.9, 1.), dirt_amt=0)
    def f(i): stalk([(0, 0, 0), (.32, 0, .02), (.62, 0, .0)], [.0028, .0022, .0016], 'stem', 3); ico_(.030, (.64, 0, 0), 'fluff', (1.3, 1, 1), 2, .5); [leaf(.055, .010, 'needle', 'fluff', 0, .4, 2, M=aim((.63, 0, 0), (.6+R.random(), math.cos(j*GA), math.sin(j*GA)))) for j in range(9)]
    clump(proto(f, 3), 16, .12, .4)
@S(fz)
def arctic_willow(): base('#8d6a4c', '#4c3424'); shrub(12, .42, .012, 1.9, 3, grav=.15); leaves(twig(L_('#7fa08c', vein='#dfe9df'), .20, 8, (.055, .034), 'round', droop=.1), 3, 1.)
@S(fz)
def lichen_mound():
    base(); rockfoot(.42, 6, a='#7b858c', b='#454d54'); ids = L_('#cdd8c4', stripe=0)
    def f(i): [stalk([(0, 0, 0), Vector((.05, math.cos(j*GA)*.03, math.sin(j*GA)*.03)), Vector((.085, math.cos(j*GA+.6)*.055, math.sin(j*GA+.6)*.055))], [.0055, .0045, .0020], ids[i], 4) for j in range(8)]
    mound(proto(f, 3), .42, .30, 210, 1.2, core='footstone')
@S(fz)
def winterberry(): base('#7a3b34', '#45201c', stem='#8f3f36'); mat('berry', pattern='smooth', a='#d8342c', b='#9c1a18', rough=(.12, .25), dirt_amt=0); T0 = shrub(12, 1.25, .013, .6, 4, grav=-.4, sr=.55); [ico_(.016, p+Vector([R.uniform(-.05, .05) for _ in range(3)]), 'berry', sub=1) for p, d, l in T0 for _ in range(4)]; [ico_(.040, p+UP*.02, 'snow', (1.5, 1.2, .5), 2, .4) for p, d, l in T0[::7]]
@S(fz)
def frost_fern(): base('#5c6a5a', '#2f3830', stem='#7d9a94'); rosette(frond(L_('#8fc0c2', stripe=0, tip='#eef8fb'), .85, .34, 20, .75, leaf_w=.030, r=.007), 15, lo=22, hi=74)
@S(fz)
def ice_thorn(): base('#4d5560', '#252b34'); T0 = shrub(10, 1.0, .017, .85, 4, wig=.3, grav=0); ids = proto(lambda i: [lathe([(0, 0), (.011, .01), (.013, .04), (0, .14)], 5, m='ice', M=aim((0, 0, 0), (.8, math.cos(j*2.1), math.sin(j*2.1))) @ TRS((0, 0, 0), (0, 90, 0)), smooth=8) for j in range(3)], 3); [put(ids, aim(p, d, R.uniform(0, 6), R.uniform(.7, 1.3))) for p, d, l in T0 for _ in range(2)]
@S(fz)
def snow_rose():
    base('#4f5a46', '#2a3126', stem='#6d8a5c'); rosette(twig(L_('#4d7a5e', gloss=.3), .26, 6, (.12, .050), 'lance', droop=.45, spread=48), 13, lo=10, hi=55); ids = bloom(F_('#eef0f4', 2, vein='#c7d8a0'), .062, 5, 'round', .35, w=.95, layers=2); [(stalk([(0, 0, 0), (math.cos(i*GA)*.09, math.sin(i*GA)*.09, .20), (math.cos(i*GA)*.16, math.sin(i*GA)*.16, .33+.03*(i % 3))], [.006, .005, .004], 'stem', 5), put(ids, aim((math.cos(i*GA)*.16, math.sin(i*GA)*.16, .335+.03*(i % 3)), (math.cos(i*GA)*.8, math.sin(i*GA)*.8, .7)))) for i in range(9)]
# ================================================================== DESERT
ds = 'Desert'
def skin(a, b): mat('skin', pattern='noise', a=a, b=b, scale=9, rough=(.5, .7), bump=.4, bdist=.004, dirt='#a88a58', dirt_amt=.35, isl=.05)
@T(ds)
def saguaro():
    base(); skin('#5f7f4a', '#3b5833'); ids = star(l=.05); spines(ribs([(0, 0, -.1), (.02, 0, 2.2), (.0, .04, 4.4), (.03, 0, 6.2)], [.27, .33, .32, .25], 16, sub=5), ids, 1, 1.)
    for a, z, l, r in ((.3, 2.5, 2.1, .19), (3.3, 3.1, 1.6, .18), (1.9, 3.7, 1.1, .16), (4.9, 2.2, 1.3, .16)): u = Vector((math.cos(a), math.sin(a), 0)); spines(ribs([u*.18+UP*z, u*.55+UP*(z+.02), u*.80+UP*(z+.35), u*.84+UP*(z+l*.6), u*.82+UP*(z+l)], [r*.75, r*.95, r, r, r*.8], 11, sub=4), ids, 1, .9, 3)
    fl = bloom(F_('#f3efe0', 2), .06, 9, 'spoon', .5, w=.42, layers=2); [put(fl, aim((math.cos(i*GA)*.16+.03, math.sin(i*GA)*.16, 6.36), (math.cos(i*GA), math.sin(i*GA), 1.6), 0, 1.2)) for i in range(8)]
@T(ds)
def joshua_tree(): base('#8a7355', '#4a3a28', kind='fur', scale=1.6); T0 = tree(4.6, .25, first=.45, forks=(5, 3), ang=(52, 52), ratio=(.46, .55), wig=.2, grav=(-.7, -.6), seg=(11, 9, 8), root=0, knots=.15); ids = blades(L_('#8a9a5a', stripe=0, tip='#6d4a28'), .42, .034, 'sword', .3, .05, 3); [rosette(ids, 42, p, -35, 85, R.uniform(.85, 1.1), grow=.25) for p, d, l in T0 if l and (p-Vector((0, 0, 0))).length > 0][::1]
@T(ds)
def umbrella_acacia(): base('#7d6048', '#3b2a1e'); twigtree(dict(cols=L_('#7f9446', stripe=0), L=.42, leafs=20, lw=(.060, .016), shape='lance', droop=.05, spread=78, flat=1.), 4, 1.25, H=5.2, r=.24, first=.74, forks=(9, 6), ang=(74, 58), ratio=(.72, .46), umbrella=1.15, root=6, wig=.10, grav=(-.12, 0), prof=lambda t: 1.)
@T(ds)
def date_palm(): base('#8d7050', '#4b3724', scars='#3b2a1a'); mat('date', pattern='smooth', a='#b5651f', b='#7a3a12', rough=(.25, .4), dirt_amt=.1); top = palm(7.5, .24, frond(L_('#7f9a68', stripe=0, tip='#b9a35c'), 2.6, .72, 26, .45, leaf_w=.042, r=.024), 30, .05, lo=-48, hi=76); [[tube([top, top+Vector((math.cos(a)*.35, math.sin(a)*.35, -.05)), top+Vector((math.cos(a)*.52, math.sin(a)*.52, -.65))], [.022, .015, .008], 'pollen', 5, n=3)]+[ico_(.026, top+Vector((math.cos(a)*(.47+.03*j % .11)+R.uniform(-.09, .09), math.sin(a)*.49+R.uniform(-.09, .09), -.30-.030*j)), 'date', (1, 1, 1.5)) for j in range(16)] for a in (.4, 2.5, 4.6)]
@T(ds)
def dragon_tree(): base('#9a8468', '#5a4836', scars='#6d3a26'); T0 = tree(4.2, .34, first=.72, forks=(7, 4), ang=(52, 40), ratio=(.52, .52), wig=.05, grav=(-.5, -.5), umbrella=.15, root=7, seg=(14, 9, 7)); ids = blades(L_('#6f8f6a', stripe=0, tip='#b5563a'), .55, .045, 'sword', .2, .12, 3); [rosette(ids, 34, p, 0, 80, R.uniform(.9, 1.1), grow=.3) for p, d, l in T0 if l and d.z > -.2 and p.z > 3.0][::1]
@T(ds)
def baobab(): base('#a08a74', '#6a5545', bump=.6, scars='#7d6656'); tree(7.0, .95, first=.80, forks=(9, 5), ang=(66, 48), ratio=(.36, .5), grav=(-.7, -.2), wig=.05, seg=(20, 9, 5), flare=.35, root=9, knots=.10); leaves(twig(L_('#7c9648'), .42, 9, (.13, .055), 'lance', spread=70), 3, .95)
@T(ds)
def mesquite(): base('#5e4636', '#2b1f18'); twigtree(dict(cols=L_('#8f9d4e', stripe=0), L=.45, leafs=20, lw=(.060, .012), shape='lance', droop=.4, spread=66), 4, 1.1, H=4.2, r=.19, first=.25, forks=(7, 5), ang=(56, 50), ratio=(.60, .5), split=3, wig=.24, grav=(.05, .3), knots=.15, root=6)
@T(ds)
def boojum():
    base('#b5a883', '#7f7354', bump=.5, bdist=.01); Q, rr = limb((0, 0, -.1), (.04, 0, 1), 7.0, .30, .035, 'bark', 14, 14, .05, 0, .15, .8); ids = twig(L_('#8a9a50', stripe=0), .30, 10, (.045, .020), 'ovate', spread=70)
    for i in range(110): t = .06+.93*(i/110); p, d = at(Q, t); a = i*GA; r = np.interp(t, np.linspace(0, 1, len(rr)), rr); u = Vector((math.cos(a), math.sin(a), .15)); put(ids, aim(p+u*r*.85, u, 0, R.uniform(1.3, 1.9)*(1.15-.5*t)), Vector((u.x, u.y, .2)))
    fl = bloom(F_('#ecd98a', 2), .05, 5, 'ovate', .5); [put(fl, aim(at(Q, 1)[0], (math.cos(i*GA), math.sin(i*GA), 1.), 0, 1.4)) for i in range(9)]
@T(ds)
def organ_pipe():
    base(); skin('#6d8450', '#465f38'); ids = star(l=.045)
    for i in range(13): a = i*GA; q = .10+.62*math.sqrt(i/13); H = (3.9-1.6*q)*R.uniform(.88, 1.1); u = Vector((math.cos(a), math.sin(a), 0)); spines(ribs([u*q*.25-UP*.08, u*q*.95+UP*.35, u*q*1.18+UP*H*.55, u*q*1.22+UP*H], [.075, .115, .12, .10], 10, sub=4), ids, 2, .85, 1)
@T(ds)
def dead_ironwood(): base('#a3968a', '#5f564e', bump=1.1); tree(4.4, .30, first=.22, forks=(7, 5), ang=(60, 52), ratio=(.52, .5), wig=.42, grav=(-.05, .1), split=2, knots=.32, root=8)
@S(ds)
def barrel_cactus():
    base(); skin('#6b8a4c', '#40603a'); ids = star(l=.075); spines(ribs([(0, 0, -.04), (0, 0, .12), (0, 0, .36), (0, 0, .58)], [.24, .33, .35, .26], 20, dep=.2, sub=3), ids, 1, 1.); spines(ribs([(.42, .1, -.03), (.42, .1, .10), (.42, .1, .26)], [.12, .17, .14], 16, dep=.2, sub=3), ids, 1, .6); fl = bloom(F_('#e58a2a', 2, tip='#c2401f'), .055, 10, 'lance', .7, w=.35, layers=2); [put(fl, aim((math.cos(i*.785)*.15, math.sin(i*.785)*.15, .70), (math.cos(i*.785)*.4, math.sin(i*.785)*.4, 1))) for i in range(8)]
@S(ds)
def prickly_pear():
    base(); skin('#7c9a5a', '#527544'); st = star(l=.022, n=4); mat('tuna', pattern='smooth', a='#b0304a', b='#7a1a34', rough=(.3, .5), dirt_amt=.1)
    def pad(i): lathe([(0, 0), (.05, .012), (.125, .13), (.135, .22), (.09, .315), (0, .345)], 20, m='skin', M=Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, .16, 0, 0), (0, 0, 0, 1))), smooth=80)
    ids = proto(pad, 3)
    def g(p, d, n, s, lv):
        M = aim(p, d, R.uniform(-1.6, 1.6), s); put(ids, M, fix=True); [put(st, M @ Matrix.Translation((.05+.27*((j*.618) % 1), (.10*math.sin(j*2.1)), q*.020)) @ Matrix.Rotation(-q*1.57, 4, 'Y') @ Matrix.Scale(.9, 4)) for j in range(9) for q in (1, -1)]
        if lv: [g(M @ Vector((.30-.05*abs(j), .085*j, 0)), (M.to_3x3() @ Vector((1, .75*j+R.uniform(-.2, .2), R.uniform(-.3, .3)))), n, s*.93, lv-1) for j in ((-1, 1) if R.random() < .75 else (0,))]
        else: [ico_(.024*s, M @ Vector((.345, .055*j, 0)), 'tuna', (1, 1, 1.4), 2) for j in (-1, 0, 1)]
    for i in range(6): a = i*GA; g((math.cos(a)*.10, math.sin(a)*.10, -.03), (math.cos(a)*.65, math.sin(a)*.65, 1), 2, 1., 2)
@S(ds)
def blue_agave(): base(); rosette(blades(L_('#7fa3a0', stripe=0, tip='#5d3a24', gloss=.4), .85, .13, 'sword', .30, .06, 6, .45, 'thorn'), 34, lo=2, hi=84, grow=.4)
@S(ds)
def desert_aloe():
    base(stem='#a87a4c'); rosette(blades(L_('#7d9a62', stripe=0, spots='#c4d0a0', gloss=.35), .48, .085, 'sword', .42, -.18, 6, .4, 'thorn'), 24, lo=6, hi=80); F = F_('#e0602c', 2, tip='#eebb55')
    for k, (x, y, h) in enumerate(((.03, .0, 1.05), (-.05, .05, .85))): stalk([(0, 0, .05), (x, y, h*.5), (x*1.6, y*1.6, h)], [.014, .011, .006], 'stem', 6); ids = proto(lambda i: leaf(.050, .012, 'lance', F[i % 2], .5, .3, 2, th=.6), 2) if k == 0 else ids; [put(ids, aim((x*1.5, y*1.5, h*(.62+.38*j/46)), (math.cos(j*GA), math.sin(j*GA), -.55+.9*(j/46)), 0, 1.15-.4*j/46)) for j in range(46)]
@S(ds)
def ocotillo():
    base('#8f8468', '#4d4433', bump=1.); lv = twig(L_('#7c9a4c', stripe=0), .10, 6, (.034, .015), 'spoon', spread=70); F = F_('#d63a24', 2, stripe=0); fl = proto(lambda i: ([leaf(.045, .009, 'lance', F[j % 2], .4, .3, 1, M=aim((.01*j, 0, 0), (.9, math.cos(j*GA), math.sin(j*GA)))) for j in range(16)], 0)[1], 2)
    for i in range(15): a = i*GA; Q, rr = limb((math.cos(a)*.05, math.sin(a)*.05, -.02), (math.cos(a)*.55, math.sin(a)*.55, 1), R.uniform(2.0, 2.9), .024, .008, 'bark', 6, 8, .07, -.18, .5); [put(lv, aim(*(lambda q: (q[0], q[1]+Vector((math.cos(j*GA), math.sin(j*GA), .2))*1.4))(at(Q, .10+.84*j/26)), 0, R.uniform(.7, 1.1))) for j in range(26)]; put(fl, aim(*at(Q, 1.), 0, 1.3))
@S(ds)
def tumbleweed():
    base('#b99a62', '#7d6236')
    def f(i): Q = [Vector((0, 0, 0)), Vector((.16, .04, .05)), Vector((.30, -.02, .02)), Vector((.40, .05, -.08))]; stalk(Q, [.006, .005, .003, .0015], 'bark', 4); [stalk([Q[j % 3].lerp(Q[j % 3+1], .5), Q[j % 3].lerp(Q[j % 3+1], .5)+Vector((.10, math.cos(j*GA)*.13, math.sin(j*GA)*.13))+Vector((0, 0, .0)), Q[j % 3].lerp(Q[j % 3+1], .5)+Vector((.09, math.cos(j*GA+.8)*.21, math.sin(j*GA+.8)*.21))], [.0035, .0025, .001], 'bark', 3) for j in range(9)]
    ids = proto(f, 3); [put(ids, aim((math.cos(i*GA)*.05, math.sin(i*GA)*.05, .40), (lambda z: (math.sqrt(1-z*z)*math.cos(i*GA), math.sqrt(1-z*z)*math.sin(i*GA), z*.82))(1-2*(i+.5)/80), R.uniform(0, 6), R.uniform(.85, 1.1))) for i in range(80)]
@S(ds)
def sagebrush(): base('#8d7a62', '#4c3f30'); shrub(12, .62, .016, .75, 4, wig=.28); leaves(twig(L_('#a9b59a', stripe=0, gloss=.6), .20, 12, (.050, .012), 'spoon', spread=40, droop=-.1), 4, 1.05)
@S(ds)
def creosote():
    base('#54463a', '#29211b'); shrub(13, 1.25, .012, .65, 5, wig=.2); leaves(twig(L_('#8b9a34', stripe=0, gloss=.22), .22, 14, (.026, .013), 'ovate', spread=52), 3, 1.1); fl = bloom(F_('#ecc62c', 1), .020, 5, 'ovate', .2); [put(fl, aim(p+Vector([R.uniform(-.1, .1) for _ in range(3)]), d+UP)) for p, d, l in P_().tips[::2]]
@S(ds)
def cholla():
    base('#6b5a48', '#382d24'); skin('#a3a86a', '#6d7a48'); T0 = tree(1.15, .050, first=.35, forks=(6, 3), ang=(60, 60), ratio=(.36, .6), wig=.1, grav=(-.8, -.3), root=0, seg=(8, 6, 5)); st = star(l=.045, n=9)
    for p, d, l in T0[::2]: e = p+Vector(d)*.17; tube([p-Vector(d)*.06, p+Vector(d)*.03, p+Vector(d)*.12, e], [.022, .038, .036, .012], 'skin', 10, n=2); [put(st, aim(p.lerp(e, j/24)+o*.034, o)) for j in range(22) for o in [(Matrix.Rotation(j*GA, 3, Vector(d)) @ Vector(d).orthogonal().normalized())]]
@S(ds)
def desert_rose():
    base('#a8988a', '#6f6156', bump=.35); lathe([(0, -.10), (.20, -.08), (.235, .08), (.17, .24), (.09, .38), (.05, .46), (0, .47)], 18, m='bark', smooth=80, wob=.30); T = []
    for i in range(8): a = i*GA; Q, _ = limb((math.cos(a)*.05, math.sin(a)*.05, .34), (math.cos(a)*.9, math.sin(a)*.9, 1), R.uniform(.35, .55), .034, .015, 'bark', 7, 5, .2, -.4); T.append(at(Q, 1.)+(1,)); T.append(at(Q, .7)+(1,))
    P_().tips = T; leaves(twig(L_('#54783c', gloss=.25), .10, 9, (.095, .040), 'spoon', tuft=True), 1, 1., up=.6); fl = bloom(F_('#dc3f78', 2, vein='#f7c9d8'), .055, 5, 'round', .35, w=.95); [put(fl, aim(p+Vector(d)*.07+Vector([R.uniform(-.05, .05) for _ in range(3)]), Vector(d)+UP*.6)) for p, d, l in T for _ in range(2)]
# ================================================================== JUNGLE
jg = 'Jungle'
@T(jg)
def kapok():
    base('#8d8570', '#4d4636', moss='#5d7a34'); T0 = tree(15., .50, first=.62, forks=(9, 5), ang=(66, 48), ratio=(.36, .48), umbrella=.45, root=0, seg=(16, 8, 5), wig=.04, flare=.3)
    for i in range(7): # plank buttresses
        a = i*6.283/7+R.uniform(-.2, .2); u = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-u.y, u.x, 0)); L = R.uniform(1.5, 2.3); sheet(lambda s, t: tuple(u*(.28+L*s)+w*.22*math.sin(s*3+i)*s+UP*(t*3.4*(1-s)**2.1-.25*(1-t))), 9, 6, .11, 'bark', 60)
    leaves(twig(L_('#3f6b2c'), .70, 9, (.24, .085), 'lance', spread=70), 3, 1.25); [hang(p, R.uniform(1.5, 4.), .014, 'stem', .05) for p, d, l in T0[::9]]
@T(jg)
def strangler_fig():
    base('#8a7a62', '#4a3e2e', moss='#62803a'); T0 = tree(9.0, .42, first=.48, forks=(9, 5), ang=(64, 46), ratio=(.50, .48), umbrella=.3, root=9, wig=.12)
    for i in range(12): a = i*.5236; tube([Vector((math.cos(a+t*1.6*(-1)**i)*(.40+.18*(1-t)**3), math.sin(a+t*1.6*(-1)**i)*(.40+.18*(1-t)**3), t*5.0-.1)) for t in np.linspace(0, 1, 9)], [.13, .10, .075, .06, .04], 'bark', 6, n=2)
    for Q, l in P_().limbs:
        if l == 1: [tube([q-UP*.02, Vector((q.x*1.02, q.y*1.02, q.z*.5)), Vector((q.x*1.03, q.y*1.03, -.1))], [.045, .035, .06], 'bark', 6, n=4) for q in [at(Q, R.uniform(.5, .85))[0]]]
    leaves(twig(L_('#44702f', gloss=.25), .50, 9, (.17, .085), 'ovate', spread=62), 4, 1.15)
@T(jg)
def royal_palm(): base('#b3aa96', '#7d7462', scars='#5a5140', bump=.35); mat('shaft', pattern='smooth', a='#7fa24a', b='#527a34', rough=(.3, .45), dirt_amt=.2); top = palm(10., .26, frond(L_('#4c7a30', stripe=0), 3.2, 1.0, 28, .65, leaf_w=.055, r=.030), 17, .02, lo=-30, hi=80, swell=.22); tube([top-UP*1.2, top-UP*.6, top+UP*.1], [.20, .185, .12], 'shaft', 12, n=3)
@T(jg)
def tree_fern(): base('#4c3a28', '#1f1610', kind='fur', scale=1.4, moss='#6a8036'); palm(3.6, .17, frond(L_('#5b8a34', stripe=0, tip='#a8b84c'), 2.0, .85, 27, .8, leaf_w=.065, r=.018), 20, .10, False, lo=-8, hi=74); ids = frond(shade('dry', '#8a6a3c', 2, stripe=0), 1.2, .5, 14, 1.2, leaf_w=.04, r=.012); [put(ids, aim((math.cos(i*GA)*.15, math.sin(i*GA)*.15, 3.25), (math.cos(i*GA)*.6, math.sin(i*GA)*.6, -1))) for i in range(8)]
@T(jg)
def banana_plant():
    base('#8a8a4c', '#5a5228', stem='#7d9a3c'); L = L_('#6a9a34', stripe=22., vein='#c4d878', vk=.35, tip='#a88a3c'); mat('fruit', pattern='smooth', a='#c9c23a', b='#8fa02c', rough=(.35, .5), dirt_amt=.1); mat('bud', pattern='smooth', a='#7a2440', b='#4d142c', rough=(.35, .5), dirt_amt=.1)
    def f(i): stalk([(0, 0, 0), (.35, 0, .06), (.55, 0, .05)], [.030, .022, .016], 'stem', 6); leaf(1.75, .56, lambda t: math.sin(math.pi*min(1, t**.75*.96+.03))**.55, L[i], .22, .62, 11, .02, M=Matrix.Translation((.52, 0, .05))); stalk([(.55+1.62*t, 0, .055-1.75*.62*t*t*.8*.86+.012) for t in np.linspace(0, .95, 6)], [.016, .013, .010, .007, .004, .002], 'stem', 4)
    ids = proto(f, 3)
    for x, y, H, n in ((0, 0, 2.6, 11), (.45, .25, 1.5, 7), (-.3, .42, .9, 5)):
        tube([(x, y, -.1), (x*1.1, y*1.1, H*.5), (x*1.2, y*1.2, H)], [.15*H/2.6+.03, .12*H/2.6+.02, .07*H/2.6+.02], 'bark', 11, n=4); rosette(ids, n, (x*1.2, y*1.2, H-.10), 6, 80, .55+.45*H/2.6, grow=.3)
        if n == 11: tube([(0, 0, H-.1), (.32, .1, H+.05), (.55, .16, H-.45), (.55, .16, H-1.05)], [.035, .03, .024, .018], 'stem', 7, n=4); [tube([(.55+math.cos(a)*.03, .16+math.sin(a)*.03, z), (.55+math.cos(a)*.10, .16+math.sin(a)*.10, z+.01), (.55+math.cos(a)*.13, .16+math.sin(a)*.13, z+.09)], [.010, .019, .007], 'fruit', 6, n=2) for k, z in enumerate((H-.50, H-.61, H-.72, H-.82)) for a in [j*.698+k*.3 for j in range(9)]]; lathe([(0, 0), (.055, .07), (.045, .17), (0, .24)], 12, (.55, .16, H-1.10), (180, 0, 0), 'bud', smooth=60)
@T(jg)
def giant_bamboo():
    base(stem='#8f9a4a'); mat('cane', pattern='smooth', a='#86a044', b='#5d7a30', rough=(.22, .4), bump=.1, dirt='#5d5a2c', dirt_amt=.3, isl=.16); ids = twig(L_('#6f9a38', stripe=0), .45, 10, (.19, .026), 'lance', droop=.5, spread=42)
    for i in range(17):
        a = i*GA; q = .75*math.sqrt(i/17); H = R.uniform(6.5, 9.5); u = Vector((math.cos(a), math.sin(a), 0)); b = Vector((math.cos(a)*q, math.sin(a)*q, 0)); r = R.uniform(.040, .058); Q = [b+u*(.45+.5*q)*H*.20*t**2.4+UP*(H*(t-.10*t**4)) for t in np.linspace(0, 1, 34)]; tube(Q, [r*(1.13 if j % 2 else 1.)*(1-.78*(j/33)**1.6) for j in range(34)], 'cane', 7, raw=True, smooth=40)
        for j in range(13): t = .36+.63*j/12; p, d = at(Q, t); w = Vector((math.cos(j*GA+i), math.sin(j*GA+i), .1)); put(ids, aim(p, w+d*.25-UP*.2*t, 0, R.uniform(.8, 1.35)), Vector((w.x, w.y, t-.3))); put(ids, aim(p, -w+d*.3, 0, R.uniform(.7, 1.1)), Vector((-w.x, -w.y, t-.3)))
@T(jg)
def flame_tree(): base('#8f8068', '#54483a', moss='#6d8238'); T0 = tree(8.5, .28, first=.42, forks=(9, 5), ang=(60, 46), ratio=(.52, .48), umbrella=.55, root=8); leaves(frond(L_('#5f8a34', stripe=0), .62, .30, 14, .3, leaf_w=.034, r=.007), 3, 1.1); fl = bloom(F_('#e8481c', 2, tip='#f2b02c'), .085, 5, 'spoon', .4, w=.8); [put(fl, aim(p+Vector([R.uniform(-.28, .28) for _ in range(3)])+UP*.26, UP+Vector(d)*.5, 0, R.uniform(.9, 1.5))) for p, d, l in T0 for _ in range(4) if p.z > 5]
@T(jg)
def cacao_tree(): base('#7a5c44', '#3d2c20', moss='#8a9a5a'); mat('pod', pattern='noise', a='#c9762a', b='#8f3a1c', scale=6, rough=(.35, .5), bump=.5, bdist=.008, dirt_amt=.1); T0 = tree(5.2, .17, first=.45, forks=(7, 4), ang=(56, 46), ratio=(.48, .5), root=6); leaves(twig(L_('#4c7430', vein='#a8c070', tip='#9a6a3c'), .55, 8, (.26, .095), 'ovate', droop=.6, spread=55), 3, 1.05); [ribs([b-u*.02, b+u*.05-UP*.08, b+u*.06-UP*.20], [.03, .060, .030], 6, 'pod', .16, sub=3) for i in range(11) for u in [Vector((math.cos(i*GA), math.sin(i*GA), 0))] for b in [on_trunk(R.uniform(.7, 2.2), i*GA)]]
@T(jg)
def stilt_palm():
    base('#8d8068', '#554a3a', scars='#3d3428', moss='#7a8a4a'); palm(6.2, .13, frond(L_('#48762f', stripe=0), 2.1, .95, 15, .7, leaf_w=.13, shape='heart', r=.020), 13, .05, p=(0, 0, 1.7), lo=-25, hi=75); [tube([(math.cos(a)*.05, math.sin(a)*.05, 2.1-.05*(i % 5)), (math.cos(a)*.38, math.sin(a)*.38, 1.15), (math.cos(a)*(.75+.25*(i % 3)*.5), math.sin(a)*(.75+.25*(i % 3)*.5), -.1)], [.030, .038, .034], 'bark', 6, n=4) for i, a in enumerate([j*GA for j in range(19)])]
@T(jg)
def cecropia(): base('#a8a392', '#6d685a', scars='#4a4538', bump=.35); T0 = tree(8.0, .15, first=.58, forks=(6, 3), ang=(62, 45), ratio=(.36, .45), grav=(-.8, -.6), root=0); [tube([(math.cos(a)*.04, math.sin(a)*.04, .75), (math.cos(a)*.3, math.sin(a)*.3, .42), (math.cos(a)*.46, math.sin(a)*.46, -.08)], [.03, .035, .03], 'bark', 6, n=3) for a in [i*.785 for i in range(8)]]; ids = fanleaf(L_('#5c8a3c', vein='#c0d490', stripe=7.), .55, .46, 9, 320, w=.17, droop=.45, shape='spoon'); [rosette(ids, 7, p, -15, 60, R.uniform(.9, 1.15), grow=.2) for p, d, l in T0 if l]
@S(jg)
def monstera():
    base('#5f7a3c', '#3a4f28', stem='#6d9040'); L = L_('#35662c', gloss=.22, stripe=7., vein='#8fb060')
    def f(i): stalk([(0, 0, 0), (.38, 0, .10), (.72, 0, .06)], [.014, .012, .008], 'stem', 5); leaf(.58, .50, 'heart', L[i], .16, .35, 12, 0, 0, 6, M=Matrix.Translation((.66, 0, .06)), cut=1)
    rosette(proto(f, 3), 17, lo=18, hi=78, grow=.3)
@S(jg)
def elephant_ear():
    base(stem='#8f5a5a'); L = L_('#4f8038', stripe=6., vein='#b8cf80')
    def f(i): stalk([(0, 0, 0), (.45, 0, .16), (.86, 0, .10)], [.022, .017, .010], 'stem', 6); leaf(.78, .62, 'heart', L[i], .12, .75, 7, .03, M=aim((.80, 0, .10), (1, 0, -.35)))
    rosette(proto(f, 3), 12, lo=30, hi=80, grow=.3)
@S(jg)
def heliconia():
    base(stem='#6f8f3c'); L = L_('#4d8034', stripe=14., vein='#a8c468'); F = F_('#d8301c', 2, stripe=0, tip='#eecb3c')
    def f(i): stalk([(0, 0, 0), (.5, 0, .02), (1., 0, 0)], [.016, .013, .009], 'stem', 5); [leaf(.62-.06*j, .19, 'ovate', L[i], .28, .45, 5, M=aim((.42+.24*j, 0, 0), (1, .55*(-1)**j, .1))) for j in range(3)]; leaf(.6, .18, 'ovate', L[i], .28, .4, 5, M=aim((1, 0, 0), (1, 0, 0)))
    clump(proto(f, 3), 15, .24, .45)
    def g(i): stalk([(0, 0, 0), (.8, 0, .03), (1.05, 0, -.08), (1.22, 0, -.36)], [.012, .011, .009, .005], 'stem', 5); [leaf(.19-.015*j, .050, 'sword', F[i % 2], .9, -.1, 3, M=aim((1.03+.03*j, 0, -.05-.052*j), (.35, (-1)**j, .15), up=(1, 0, 0))) for j in range(7)]
    clump(proto(g, 2), 5, .12, .55)
@S(jg)
def birdnest_fern(): base('#4a3a28', '#241a12'); ico_(.13, (0, 0, .04), 'bark', (1, 1, .8), 2, .4); rosette(blades(L_('#6fa03c', stripe=16., vein='#3b2a1a', gloss=.25), .92, .17, 'lance', 0, .42, 9, .25, wave=.06), 22, (0, 0, .06), 14, 80, grow=.35)
@S(jg)
def scarlet_bromeliad(): base(); rosette(blades(L_('#5f8f3a', stripe=0, gloss=.25), .52, .065, 'strap', 0, .55, 7, .5), 22, lo=6, hi=62, grow=.2); rosette(blades(F_('#d42a3c', 2, stripe=0, tip='#f0a040'), .26, .055, 'sword', 0, .35, 5, .5), 15, (0, 0, .07), 28, 85, grow=.4)
@S(jg)
def torch_ginger():
    base(stem='#6d8a3c'); clump(twig(L_('#4b7c34', stripe=12.), 1.5, 13, (.34, .075), 'lance', droop=.30, spread=60, flat=1., n=5), 13, .28, .55); F = F_('#dd3a4a', 2, stripe=0)
    def f(i): stalk([(0, 0, 0), (.35, 0, .0), (.72, 0, 0)], [.016, .014, .012], 'stem', 6); [leaf(.13-.012*k, .055-.005*k, 'spoon', F[k % 2], .5, .3-.4*(k/6), 3, M=Matrix.Translation((.70+.018*k, 0, 0)) @ Matrix.Rotation(j*1.047+k*.5, 4, 'X') @ aim((0, 0, 0), (.25+.32*k, 0, 1), up=(1, 0, 0))) for k in range(6) for j in range(6)]
    clump(proto(f, 2), 5, .30, .4)
@S(jg)
def hibiscus(): base('#7d6248', '#45342a'); shrub(9, 1.05, .018, .6, 4); leaves(twig(L_('#447034', gloss=.28), .28, 7, (.10, .070), 'ovate', n=6, lobes=0), 4, 1.05); fl = bloom(F_('#e8334c', 2, vein='#7a0f24', vk=.5), .085, 5, 'round', .3, 'pollen', 1.0, 1, .12); [put(fl, aim(p+Vector((p.x, p.y, .2)).normalized()*.13, Vector((p.x, p.y, .5)))) for p, d, l in P_().tips[::3]]
@S(jg)
def painted_caladium():
    base(stem='#a05a6a'); L = shade('leaf', '#c4486a', 3, stripe=6., vein='#f0b8c0'); [leafy('rim%d' % i, C('#4f8038', k)) for i, k in enumerate((1.1, .9, .7))]
    def f(i): stalk([(0, 0, 0), (.22, 0, .05), (.42, 0, .03)], [.007, .005, .004], 'stem', 4); leaf(.30, .235, 'heart', 'rim%d' % i, .12, .45, 6, M=aim((.40, 0, .030), (1, 0, -.25))); leaf(.24, .175, 'heart', L[i], .13, .45, 6, M=aim((.415, 0, .0345), (1, 0, -.25)))
    rosette(proto(f, 3), 24, lo=22, hi=80, grow=.35)
@S(jg)
def sword_fern(): base('#5a4a30', '#2c2216', stem='#7d8a3c'); rosette(frond(L_('#5f9434', stripe=0), .95, .20, 26, .9, leaf_w=.028, r=.006, envelope=lambda t: min(1, 1.6*(1-t)+.12)), 26, lo=18, hi=80)
@S(jg)
def pitcher_vine():
    base('#6a7a3c', '#3c4a24', stem='#7f9a44'); mat('jug', pattern='noise', a='#a8b04a', b='#8f3a34', scale=7, rough=(.25, .4), bump=.2, dirt_amt=.1); mat('lip', pattern='smooth', a='#b52a34', b='#741420', rough=(.15, .28), dirt_amt=0); rosette(blades(L_('#648a38', stripe=0, vein='#b8c870'), .50, .095, 'lance', 0, .35, 6, .3), 16, lo=12, hi=78)
    def f(i): stalk([(0, 0, 0), (.14, 0, -.02), (.22, 0, -.14), (.20, 0, -.24)], [.004, .003, .003, .005], 'stem', 4); lathe([(0, -.26), (.032, -.245), (.044, -.19), (.034, -.11), (.043, -.06), (.040, -.058), (.030, -.11), (0, -.20)], 14, (.225, 0, .0), m='jug', smooth=70); lathe([(.040, -.064), (.055, -.060), (.052, -.048), (.040, -.052)], 14, (.225, 0, 0), m='lip', smooth=70); leaf(.09, .075, 'round', 'jug', .1, -.3, 4, M=aim((.180, 0, -.050), (1, 0, .55)))
    rosette(proto(f, 3), 11, (0, 0, .10), 5, 48, 1.15)
