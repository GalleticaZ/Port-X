"""How plants are built: wood grown branch by branch, and leaves made once and set thousands of times.
A leaf spray is modelled and baked a single time (three shades of it); every copy on the plant shares that patch of texture,
so the leaves are sharp without a huge image. Leaves in a crown take their light from the shape of the whole crown."""
from pmcore import *
UP = Vector((0, 0, 1)); GA = 2.39996
C = lambda h, k: '#'+''.join('%02x' % max(0, min(255, round(int(h[i:i+2], 16)*k))) for i in (1, 3, 5))
def blend(a, b, t): return '#'+''.join('%02x' % round(int(a[i:i+2], 16)*(1-t)+int(b[i:i+2], 16)*t) for i in (1, 3, 5))
class Plant:
    cur = None
    def __init__(s): s.pro = []; s.ins = []; s.tips = []; s.fix = set(); s.crown = None; s.trunk = None; Plant.cur = s
def P_(): return Plant.cur
# ------------------------------------------------------------------ paint
def leafy(key, a, b=None, vein=None, vk=.45, stripe=9., gloss=.45, tip=None, emit=None, spots=None):
    """leaf skin: midrib, side veins, darker heart, paler or burnt tip; 'lv' = (across -1..1, along 0..1, 0)"""
    b = b or C(a, .62); vein = vein or blend(a, '#e8e6b0', .35)
    def ex(N, d, col, ro, me, h):
        q = N.node('ShaderNodeSeparateXYZ', {0: N.node('ShaderNodeAttribute', attribute_name='lv').outputs['Vector']}); u = N.math('ABSOLUTE', q.outputs[0]); t = q.outputs[1]
        mid = N.ramp(u, .02, .10, 1, 0); s = N.math('FRACT', N.math('SUBTRACT', N.mul(t, stripe), N.mul(u, 1.3))); s = N.mul(N.ramp(N.math('ABSOLUTE', N.math('SUBTRACT', s, .5)), .40, .5), .55) if stripe else 0.
        v = N.math('MAXIMUM', mid, s); col = N.mix(N.mul(v, vk), col, srgb(vein)); col = N.mix(N.ramp(t, .0, .35, .38, 0), col, srgb(C(b, .7)))
        if tip: col = N.mix(N.ramp(N.add(t, N.mul(N.math('SUBTRACT', d['med'], .5), .5)), .62, .98), col, srgb(tip))
        if spots: col = N.mix(N.ramp(N.noise(d['lp'], 46, 3), .60, .66), col, srgb(spots))
        return col, ro, me, N.add(h, N.mul(v, -.8))
    return mat(key, pattern='noise', a=a, b=b, scale=5, rough=(max(gloss, .12)+.14, gloss+.32), bump=.25, bdist=.002, dirt_amt=0, isl=.10, emit=emit, emit_s=1.6 if emit else 0., extra=ex)
def bark(key, a, b, kind='grain', bump=.9, bdist=.02, scale=2.2, moss=None, scars=None, emit=None, **k):
    """moss = colour that settles low and on the upper side of the wood; scars = dark bands across (birch, palm); emit = light in the cracks"""
    def ex(N, d, col, ro, me, h):
        if scars: g = N.noise(N.scale(d['lp'], (9, 1.2, 1.2)), 1.6, 5, .6); f = N.ramp(g, .56, .62); col = N.mix(N.mul(f, .85), col, srgb(scars)); h = N.add(h, N.mul(f, -.4))
        if moss: q = N.node('ShaderNodeSeparateXYZ', {0: d['geo'].outputs['Normal']}); z = N.node('ShaderNodeSeparateXYZ', {0: d['pos']}).outputs[2]; f = N.ramp(N.add(N.add(N.mul(q.outputs[2], .35), N.ramp(z, 0, 2.2, .38, 0)), N.mul(N.noise(d['pos'], 5, 8, .7), .75)), .56, .72); col = N.mix(N.mul(f, .85), col, N.mix(d['fine'], srgb(C(moss, .55)), srgb(moss))); ro = N.mixf(f, ro, .95); me = N.mixf(f, me, 0.)
        return col, ro, me, h
    return mat(key, pattern=kind, a=a, b=b, scale=scale, bump=bump, bdist=bdist, rough=(.78, .96), extra=ex, dirt_amt=k.pop('dirt_amt', .35), isl=.08, **k)
# ------------------------------------------------------------------ single leaves
SH = dict(ovate=lambda t: math.sin(math.pi*min(1, t**.72))**.9, lance=lambda t: math.sin(math.pi*t**.60)**1.1, round=lambda t: max(0, 1-(2*t-1)**2)**.5, heart=lambda t: (max(0, 1-(1.55*t-.55)**2)**.5)*(1-.12*t) if t > .02 else .35, strap=lambda t: min(1, t*9+.45)*(1-t**5), sword=lambda t: min(1, .75+t)*(1-t)**.55, spoon=lambda t: .18+.82*max(0, 1-((t-.68)/.33)**2)**.5 if t > .36 else .18, needle=lambda t: 1-t**2)
def leaf(L=.1, W=.05, shape='ovate', m='leaf', fold=.25, droop=.25, n=4, wave=0., th=0., lobes=0, M=None, cut=0, curl=0.):
    """one leaf along +X, face up. fold = V across, droop = bends down along its length (share of L), lobes = deep notches, th > 0 = fleshy"""
    f = SH[shape] if isinstance(shape, str) else shape; n = max(n, lobes*2 if lobes else n); V = []; A = []; ph = R.uniform(0, 6)
    for i in range(n+1):
        t = i/n; w = max(f(min(1, max(0, t))), .015)*W/2*(1 if not lobes else (1.12 if i % 2 else .52)); a = droop*t*1.2; x = L*(t-.16*droop*t**3); z = -L*droop*t*t*.8+curl*L*max(0, t-.6)**2; zw = wave*W*math.sin(t*9+ph)
        for u in (-1, 0, 1): V.append((x-(.10*L*abs(u) if lobes and i % 2 == 0 else 0), u*w*math.cos(fold), z+abs(u)*w*math.sin(fold)+u*zw)); A.append((u, t, 0))
    F = [(i*3+k, i*3+3+k, i*3+4+k, i*3+1+k) for i in range(n) for k in (0, 1)]
    if th: # underside: the leaf becomes a thick wedge
        o = len(V)
        for i in range(n+1):
            t = i/n; V.append((V[i*3+1][0], 0, V[i*3+1][2]-th*W*(1-t**3)-.0004)); A.append((0, t, 0))
        for i in range(n): F += [(i*3+3, i*3, o+i, o+i+1), (i*3+2, i*3+5, o+i+1, o+i)]
    if not th: # pointed ends are one corner, not a sliver
        E = {}
        for i in (0, n):
            if f(i/n) < .12: E[i*3] = E[i*3+2] = i*3+1
        F = [tuple(dict.fromkeys(E.get(k, k) for k in q)) for q in F]; F = [q for q in F if len(q) > 2]; U = sorted({k for q in F for k in q}); Z = {k: i for i, k in enumerate(U)}; F = [tuple(Z[k] for k in q) for q in F]; V = [V[k] for k in U]; A = [A[k] for k in U]
    me = bpy.data.meshes.new('leaf'); me.from_pydata(V, [], F); me.update(); at = me.attributes.new('lv', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.array(A, 'f').ravel()); return link(me, 'leaf', m, M, axis=0, smooth=70)
def stalk(P, r, m='stem', seg=5, up=None): return tube(P, r, m, seg, raw=True, up=up)
def aim(p, d, roll=0., s=1., up=UP):
    """matrix that lays +X along d at p, face towards up"""
    d = Vector(d).normalized(); up = Vector(up); z = up-d*up.dot(d); z = z.normalized() if z.length > 1e-3 else d.orthogonal().normalized(); y = z.cross(d); return Matrix.Translation(Vector(p)) @ Matrix((d, y, z)).transposed().to_4x4() @ Matrix.Rotation(roll, 4, 'X') @ Matrix.Scale(s, 4)
# ------------------------------------------------------------------ sprays: what is baked once and copied
def proto(fn, n=3):
    """register n versions of a spray; returns their numbers"""
    ids = []
    for i in range(n):
        with track() as g: fn(i)
        ids.append(len(P_().pro)); P_().pro.append(join(g.o, 'pro%d' % ids[-1]))
    return ids
def put(ids, M, near=None, k=None, fix=False):
    """fix = part of the body of the plant: never thinned out nor enlarged"""
    if fix: P_().fix.add(len(P_().ins))
    P_().ins.append((R.choice(ids) if k is None else ids[k % len(ids)], M, near))
def shade(key, a, n=3, **k):
    """n tones of one leaf: sunlit, middle, inner"""
    T = [1.12, .92, .72, 1.0][:n]; return [leafy(key+str(i), blend(C(a, t), '#d8c860', .10 if i == 0 else 0), C(a, t*.62), **k).name and key+str(i) for i, t in enumerate(T)]
def twig(cols, L=.45, leafs=9, lw=(.13, .07), shape='ovate', stem='stem', droop=.25, spread=62, flat=.5, fold=.22, n=2, lobes=0, tuft=False, fruit=None, wave=0.):
    """leafy shoot: leaves in turn along a fine stem, one at the end"""
    n = max(n, 3) if shape in ('round', 'heart') or lw[1] > lw[0]*.62 else n
    def f(i):
        z = lambda t: -droop*L*t*t; stalk([(L*t, 0, z(t)) for t in (0, .35, .7, 1)], [.009*L/.45, .006*L/.45, .003*L/.45, .0015*L/.45], stem, 4)
        for j in range(leafs):
            t = (.20+.78*j/max(1, leafs-1)) if not tuft else .82+.18*j/leafs; a = (1 if j % 2 else -1)*math.radians(spread*(1.15-.55*t)+R.uniform(-9, 9)) if not tuft else j*GA; e = R.uniform(-.25, .45)*(1-flat*.5); d = Vector((math.cos(a), math.sin(a), e)) if not tuft else Vector((.55+.4*R.random(), math.cos(a), math.sin(a)*.8+.2)); s = R.uniform(.78, 1.12)*(.75+.45*math.sin(math.pi*min(1, t*.9+.05)))
            leaf(lw[0]*s*1.12, lw[1]*s*1.25, shape, cols[i % len(cols)], fold, R.uniform(.1, .45), n, wave, lobes=lobes, M=aim((L*t, 0, z(t)), d, R.uniform(-.35, .35)))
        leaf(lw[0], lw[1], shape, cols[i % len(cols)], fold, .3, n, wave, lobes=lobes, M=aim((L, 0, z(1)), (1, 0, -.2)))
        if fruit: [ico_(fruit[1], (L*R.uniform(.35, .9), R.uniform(-.05, .05)*L, z(.6)-fruit[1]*1.4), fruit[0]) for _ in range(fruit[2])]
    return proto(f, len(cols))
def ico_(r, p, m, s=(1, 1, 1), sub=1, wob=0.):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x*s[0], v.co.y*s[1], v.co.z*s[2]))*(1+wob*mnoise.noise(v.co/r*1.3+Vector(p)*3))
    return frombm(bm, 'ico', m, Matrix.Translation(Vector(p)), smooth=80)
def comb(a, b, k, w, m, lift=.1, sweep=.55):
    """shoot thick with needles: a toothed blade on each side of the stem, two triangles a tooth"""
    a, b = Vector(a), Vector(b); d = (b-a); L = d.length; d = d/L; s = d.cross(UP); s = s.normalized() if s.length > 1e-3 else Vector((0, 1, 0)); n = s.cross(d); V, A, F = [], [], []
    for i in range(k+1): V.append(a+d*L*i/k); A.append((0, i/k, 0))
    for q in (1, -1):
        for i in range(k): t = (i+.5)/k; l = w*(1.05-.65*t)*R.uniform(.8, 1.15); V.append(a+d*(L*t+l*sweep)+s*q*l+n*l*(lift+R.uniform(-.18, .18))); A.append((q, t, 0)); F.append((i, len(V)-1, i+1) if q < 0 else (i, i+1, len(V)-1))
    e = len(V); V += [b+d*w*.7, b+s*w*.12, b-s*w*.12]; A += [(0, 1, 0)]*3; F.append((e, e+1, e+2)); me = bpy.data.meshes.new('comb'); me.from_pydata(V, [], F); me.update(); me.attributes.new('lv', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.array(A, 'f').ravel()); return link(me, 'comb', m, axis=0, smooth=75)
def needles(cols, L=.6, W=.30, n=15, stem='stem', nl=.11, droop=.18, side=2, snow=None, lift=.25, nw=.011):
    """conifer spray: side shoots in one plane, combed with flat needles"""
    def f(i):
        z = lambda x: -droop*L*(x/L)**2; stalk([(L*t, 0, z(L*t)) for t in (0, .5, 1)], [.010, .006, .002], stem, 4); c = cols[i % len(cols)]
        comb((0, 0, 0), (L, 0, z(L)), max(6, int(n*.8)), nl*1.15, c, lift*.5)
        for j in range(side*2): t = .16+.66*(j//2)/max(1, side)+(j % 2)*.07; q = 1 if j % 2 else -1; l = W*(1-t*.62); p = Vector((L*t, 0, z(L*t))); e = p+Vector((l*.72, q*l*.78, -droop*l*.4)); stalk([p, e], [.005, .0015], stem, 3); comb(p, e, max(4, int(n*.5*(1-t*.4))), nl, c, lift*.5)
        if snow: # settled on top, thicker in the middle
            def g(u, v): x = L*(.03+.97*u); w = W*.36*math.sin(math.pi*min(1, .12+u*.86))**.7; e = 1-abs(2*v-1)**2.2; return (x, (2*v-1)*w*(1+.2*math.sin(u*19)), z(x)+.006+.045*snow*e*(1-.5*u)*(1+.4*mnoise.noise(Vector((u*4, v*3, i)))))
            sheet(g, 5, 4, .008, 'snow')
    return proto(f, len(cols))
def frond(cols, L=2.4, W=.75, n=17, droop=.55, stem='stem', leaf_w=.05, shape='lance', rise=.25, tip=.35, v=.35, r=.018, envelope=None, seg=2):
    """feather leaf (palm, fern): two combs of leaflets on an arching rib"""
    env = envelope or (lambda t: math.sin(math.pi*min(1, t**.62*.93+.07))**.75)
    def f(i):
        c = lambda t: Vector((L*(t-.20*droop*t**3), 0, L*(rise*t-(droop+rise)*t**2.1))); stalk([c(t) for t in np.linspace(0, 1, 7)], [r, r*.9, r*.75, r*.6, r*.45, r*.3, r*.12], stem, 4)
        for j in range(n):
            t = .10+.89*(j/(n-1)); p = c(t); d = (c(min(1, t+.02))-c(t-.02)).normalized(); l = W*.62*env(t)*R.uniform(.92, 1.06)
            for q in (1, -1): e = (d*(.45+.55*t)+Vector((0, q, 0))*(1.05-.6*t)+Vector((0, 0, v*(1-t)-.25*t))).normalized(); leaf(l, leaf_w*(.7+.5*env(t)), shape, cols[i % len(cols)], .30, R.uniform(.25, .5), seg, M=aim(p, e, up=Vector((-d.z, 0, d.x))))
        leaf(W*.5*tip, leaf_w, shape, cols[i % len(cols)], .3, .2, seg, M=aim(c(1), (1, 0, -.9)))
    return proto(f, len(cols))
def fanleaf(cols, L=1.0, Rr=.55, n=13, arc=250, stem='stem', w=.09, droop=.35, split=.45, shape='lance'):
    """palmate leaf: blades out of one point at the end of a stalk"""
    def f(i):
        stalk([(0, 0, 0), (L*.5, 0, L*.06), (L, 0, 0)], [.014, .011, .008], stem, 4)
        for j in range(n): a = math.radians(-arc/2+arc*j/(n-1)); s = Rr*(.78+.22*math.cos(a*.7)); leaf(s, w, shape, cols[i % len(cols)], .35, droop*R.uniform(.7, 1.2), 3, M=aim((L, 0, 0), (math.cos(a), math.sin(a), .12+.15*math.cos(a)), 0))
    return proto(f, len(cols))
def blades(cols, L=.6, W=.05, shape='sword', th=.25, droop=.35, n=5, fold=.3, spines=None, wave=0., curl=0.):
    def f(i):
        leaf(L, W, shape, cols[i % len(cols)], fold, droop, n, wave, th, curl=curl)
        if spines:
            for q in (1, -1): [leaf(W*.24, W*.09, 'needle', spines, 0, 0, 1, M=aim((L*t*.98, q*W*.47*SH[shape](t), -L*droop*t*t*.8+W*.10), (.6, q, .1))) for t in np.linspace(.15, .88, max(4, int(L/W*1.1)))]
            leaf(W*.7, W*.08, 'needle', spines, 0, 0, 1, M=aim((L*.96, 0, -L*droop*.78), (1, 0, -droop)))
    return proto(f, len(cols))
def bloom(cols, r=.06, n=6, shape='ovate', cup=.5, heart='pollen', w=.62, layers=1, hr=.22, stem=0.):
    """flower facing +X"""
    def f(i):
        if stem: stalk([(-stem, 0, 0), (0, 0, 0)], [r*.05, r*.07], 'stem', 4)
        for k in range(layers): [leaf(r*(1-.22*k), r*w*(1-.15*k), shape, cols[i % len(cols)], .2, .25-cup*.3, 4, M=Matrix.Rotation((j+.5*k)*6.2832/n, 4, 'X') @ aim((0, 0, 0), (cup+.35*k, 0, 1), up=(1, 0, 0))) for j in range(n)]
        if heart: ico_(r*hr, (r*.10, 0, 0), heart, (1.2, 1, 1))
    return proto(f, len(cols))
# ------------------------------------------------------------------ wood
def limb(p, d, L, r0, r1, m='bark', seg=6, n=7, wig=.12, grav=0., flare=0., taper=1., curl=None, knots=0.):
    """one branch: wanders, bends with gravity (+ sags, - reaches for the light). Returns its points and radii."""
    p = Vector(p); d = Vector(d).normalized(); Q = [p.copy()]; sd = R.uniform(0, 99); st = L/n
    for i in range(n):
        q = Vector([mnoise.noise(Vector((sd+k*17, i*.55, k*3.1))) for k in range(3)]); d = (d+q*wig*2.2+UP*(-grav)/n*1.6+(Vector(curl(i/n)) if curl else Vector())).normalized(); p = p+d*st; Q.append(p.copy())
    rr = [(r0+(r1-r0)*(i/n)**taper)*(1+flare*math.exp(-i*st/(r0*2.4)))*(1+knots*mnoise.noise(Vector((sd, i*1.7, 0)))) for i in range(n+1)]; tube(Q, rr, m, seg, raw=True, smooth=80); return Q, rr
def at(Q, t): x = t*(len(Q)-1); i = min(len(Q)-2, int(x)); return Q[i].lerp(Q[i+1], x-i), (Q[i+1]-Q[i]).normalized()
def on_trunk(z, a, k=1.):
    """point on the skin of the trunk at height z, on the side a"""
    Q, rr = P_().trunk; i = min(range(len(Q)-1), key=lambda j: abs((Q[j].z+Q[j+1].z)/2-z)); t = max(0., min(1., (z-Q[i].z)/max(1e-4, Q[i+1].z-Q[i].z))); return Q[i].lerp(Q[i+1], t)+Vector((math.cos(a), math.sin(a), 0))*(rr[i]*(1-t)+rr[i+1]*t)*k
def roots(r, n=5, L=None, m='bark', drop=.35, base=(0, 0, 0), h=.35, seg=5):
    L = L or r*4.5; a0 = R.uniform(0, 6)
    for i in range(n): a = a0+i*6.2832/n+R.uniform(-.3, .3); u = Vector((math.cos(a), math.sin(a), 0)); l = L*R.uniform(.7, 1.2); s = Vector((-u.y, u.x, 0))*R.uniform(-.25, .25)*l; b = Vector(base); tube([b+u*r*.35+UP*r*h*3.4, b+u*(r*.95)+UP*r*h*1.5, b+u*l*.55+s*.4+UP*r*.30, b+u*l+s-UP*r*drop], [r*.50, r*.42, r*.27, r*.08], m, seg, n=2, smooth=80)
def tree(H=7., r=.22, m='bark', first=.35, forks=(8, 5), ang=(55, 45), ratio=(.48, .45), wig=.10, lean=(0, 0), grav=(-.25, -.10), seg=(12, 7, 5), top=True, root=5, umbrella=0., split=0, bare=False, prof=None, flare=.75, knots=.06, tw=.10):
    """trunk, limbs and branches; the ends are kept in tips for the leaves. umbrella flattens the crown, prof(t) sets limb length along the trunk"""
    T = []; G = []
    def grow(p, d, L, r0, lv, t0):
        ends = lv == len(forks); Q, rr = limb(p, d, L, r0, max(.004, r0*(.10 if lv == 0 else .22)), m, seg[min(lv, len(seg)-1)], (9, 6, 5)[min(lv, 2)], wig*(1+.5*lv), grav[min(lv-1, len(grav)-1)] if lv else 0., flare if lv == 0 else 0., 1. if lv else .85, knots=knots if lv < 2 else 0)
        if lv: G.append((Q, lv))
        elif not hasattr(P_(), 'trunk') or P_().trunk is None: P_().trunk = (Q, rr)
        if ends: T.extend([(at(Q, t)+(lv,)) for t in (.55, 1.)]); return
        if lv: T.append(at(Q, 1.)+(lv,))
        k = forks[lv]; a0 = R.uniform(0, 6.28)
        for i in range(k):
            t = t0+(1-t0)*((i+.5)/k)**.9 if lv == 0 else .32+.66*(i+.4)/k; t = min(.985, t); q, e = at(Q, t); az = a0+i*GA; o = e.orthogonal().normalized(); o = Matrix.Rotation(az, 3, e) @ o
            if lv: o = (o+UP*.15); o.z *= (1-umbrella*.6)
            an = math.radians(ang[min(lv, len(ang)-1)]*(1.12-.42*t if lv == 0 else 1)*R.uniform(.85, 1.15)); dn = e*math.cos(an)+o*math.sin(an)
            if umbrella and lv: dn.z *= 1-umbrella*.75
            l = L*ratio[min(lv, len(ratio)-1)]*R.uniform(.82, 1.14)*((prof(t) if prof else 1.12-.62*t) if lv == 0 else 1.1-.45*t); j = min(len(rr)-1, int(t*(len(rr)-1))); grow(q, dn, l, max(.006, min(rr[j]*.72, r0*(.5 if lv == 0 else .55))), lv+1, 0)
    if split: a0 = R.uniform(0, 6); [grow(Vector((math.cos(a0+i*6.283/split), math.sin(a0+i*6.283/split), 0))*r*.55, Vector((math.cos(a0+i*6.283/split)*.34, math.sin(a0+i*6.283/split)*.34, 1)), H*R.uniform(.82, 1.08), r*.72, 0, first) for i in range(split)]
    else: grow((0, 0, -r*.6), (lean[0], lean[1], 1), H, r, 0, first)
    if root: roots(r, root, m=m)
    P_().tips = T; P_().limbs = G; return T
def crown_of(P): A = np.array([tuple(p) for p in P]); lo, hi = A.min(0), A.max(0); c = Vector((lo+hi)/2); c.z = lo[2]+(hi[2]-lo[2])*.38; return c, Vector(np.maximum((hi-lo)/2, .2))
def leaves(ids, per=3, s=1., out=.6, jitter=.12, up=.25, tips=None, droop=0., keep=1., flat=0.):
    """sets sprays on the tips; the deeper inside the crown, the darker the version"""
    T = tips or P_().tips; c, e = crown_of([t[0] for t in T]); P_().crown = (c, e); jitter = min(jitter, .035*max(e))
    for p, d, *_ in T:
        for i in range(per):
            if R.random() > keep: continue
            o = Vector([(p[k]-c[k])/e[k] for k in range(3)]); a = R.uniform(0, 6.28); u = Vector((math.cos(a), math.sin(a), R.uniform(-.5, .6)*(1-flat))); q = (Vector(d)*.55+o*out+u*.75+UP*(up-droop)).normalized(); dep = o.length+R.uniform(-.25, .25); put(ids, aim(p+Vector([R.uniform(-1, 1)*jitter for _ in range(3)]), q, R.uniform(-.5, .5), s*1.3*R.uniform(.78, 1.18)), o, 0 if dep > .95 else 1 if dep > .6 else 2)
def rosette(ids, n=16, p=(0, 0, 0), lo=8, hi=78, s=1., near=True, twist=0., grow=.35, a0=None):
    """leaves out of one heart: the inner ones upright and smaller"""
    a0 = R.uniform(0, 6) if a0 is None else a0
    for i in range(n): t = i/max(1, n-1); e = math.radians(lo+(hi-lo)*t+R.uniform(-4, 4)); a = a0+i*GA; put(ids, aim(p, (math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)), twist, s*(1-grow*t)*R.uniform(.92, 1.08)), None, 0 if t < .5 else 1)
# ------------------------------------------------------------------ mesh out
def _arrays(o):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); nv, nf = len(me.vertices), len(me.polygons); co = np.empty(nv*3, 'f'); me.vertices.foreach_get('co', co); lv = np.empty(nf*3, 'i'); me.loops.foreach_get('vertex_index', lv); uv = np.empty(nf*6, 'f'); me.uv_layers.active.data.foreach_get('uv', uv)
    nr = np.empty(nf*9, 'f'); me.loops.foreach_get('normal', nr); pid = np.empty(nf, 'i'); me.attributes['pid'].data.foreach_get('value', pid); return co.reshape(-1, 3), lv.reshape(-1, 3), uv.reshape(-1, 3, 2), nr.reshape(-1, 3, 3), pid
FAR = 1000.
def assemble(name, tdir, tex, draft=False, share=.55, soft=.5, budget=34000):
    """join wood and sprays, bake them once, then set every spray. Returns the finished object."""
    P = P_(); wood = [o for o in objs() if o not in P.pro]; parts = wood[:]
    def pid(o, i): a = o.data.attributes.new('pid', 'INT', 'FACE'); a.data.foreach_set('value', [i]*len(o.data.polygons))
    for o in wood: pid(o, 0)
    used = sorted({i for i, *_ in P.ins}); [bpy.data.objects.remove(P.pro[i]) for i in range(len(P.pro)) if i not in used]
    for i in used: o = P.pro[i]; pid(o, i+1); o.data.transform(Matrix.Translation((0, 0, FAR*(i+1)))); parts.append(o)
    area = [sum(sum(p.area for p in o.data.polygons) for o in L) for L in (wood, [P.pro[i] for i in used])]; o = join(parts, name); k = 1.
    if used and area[0] > 0: k = max(.25, min(60, math.sqrt(share/(1-share)*area[0]/max(area[1], 1e-6))))
    if draft:
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    else: unwrap(o, margin=.002, boost=(FAR/2, k)); bake(o, tex, tdir)
    mats = [s.material for s in o.material_slots]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()      # material numbers belong to triangles, like everything below
    mi = np.empty(len(o.data.polygons), 'i'); o.data.polygons.foreach_get('material_index', mi)
    co, tri, uv, nr, pi = _arrays(o)
    ga = lambda n: (lambda b: (o.data.attributes[n].data.foreach_get('vector', b), b.reshape(-1, 3))[1])(np.empty(len(o.data.vertices)*3, 'f')) if n in o.data.attributes else np.zeros((len(o.data.vertices), 3), 'f')
    lv, lp = ga('lv'), ga('lp'); sub = {}
    for i in [0]+[u+1 for u in used]: f = pi == i; ids, inv = np.unique(tri[f], return_inverse=True); sub[i] = (co[ids]-np.array([0, 0, FAR*i], 'f'), inv.reshape(-1, 3), uv[f], nr[f], mi[f], lv[ids], lp[ids])
    wt = len(sub[0][1])+sum(len(sub[P.ins[j][0]+1][1]) for j in P.fix); it = sum(len(sub[q[0]+1][1]) for j, q in enumerate(P.ins) if j not in P.fix); lim = max(budget-wt, 6000); fr = min(1., lim/max(it, 1))
    def level(name, frac, big):
        """keep a share of the sprays and enlarge them so the crown stays as full"""
        Vv, Tt, Uu, Nn, Mm, Lv, Lp = [], [], [], [], [], [], []; off = 0; INS = [(j in P.fix,)+q for j, q in enumerate(P.ins) if j in P.fix or (j*.6180340) % 1 < frac]; sc = min(big, frac**-.45) if frac < 1 else 1.
        def add(i, M=None, near=None):
            nonlocal off
            v, t, u, n, m, a, b = sub[i]
            if M is not None:
                M = np.array(M); v = v @ M[:3, :3].T+M[:3, 3]; n = n @ np.linalg.inv(M[:3, :3]); n = n/np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
                if near is not None: # light of the whole crown, not of each leaf
                    g = np.array(near, 'f')/max(1., float(np.linalg.norm(near)))+np.array([0, 0, .75], 'f'); g = g/max(1e-6, np.linalg.norm(g)); s = np.sign((n*g).sum(2, keepdims=True)); s[s == 0] = 1; n = n*s*(1-soft)+g*soft; e = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]]); f = (e @ g) < 0; t = t.copy(); u = u.copy(); n[f] = n[f][:, ::-1]; t[f] = t[f][:, ::-1]; u[f] = u[f][:, ::-1]; n = n/np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
            Vv.append(v); Tt.append(t+off); Uu.append(u); Nn.append(n); Mm.append(m); Lv.append(a); Lp.append(b); off += len(v)
        if len(sub[0][0]): add(0)
        for fx, i, M, near in INS: add(i+1, M if fx else M @ Matrix.Scale(sc, 4), near)
        V, T, U, NR = np.concatenate(Vv), np.concatenate(Tt), np.concatenate(Uu), np.concatenate(Nn); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f').ravel()); me.loops.add(len(T)*3); me.loops.foreach_set('vertex_index', T.astype('i').ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, len(T)*3, 3, dtype='i'))
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', U.astype('f').ravel()); [me.materials.append(x) for x in mats]; me.polygons.foreach_set('material_index', np.concatenate(Mm)); me.update()
        if draft:
            for n, A in (('lv', Lv), ('lp', Lp)): me.attributes.new(n, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.concatenate(A).astype('f').ravel())
        me.polygons.foreach_set('use_smooth', [True]*len(T)); me.normals_split_custom_set(NR.reshape(-1, 3).astype('f').tolist()); q = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(q); return q
    out = [level(name, fr, 1.6)]
    if not draft: out += [level(name+'_lod1', fr*.36, 2.4), level(name+'_lod2', fr*.12, 3.8)]
    bpy.data.objects.remove(o); return out
def make(name, fn, cat, env, tex=1024, draft=False, res=700, k=1., budget=34000):
    t0 = time.time(); reset(); CFG['swap'] = None; CFG['k'] = k; R.seed(sum(map(ord, name))*31+7); Plant(); fn(); O_ = assemble(name, os.path.join(OUT, cat, 'textures'), tex, draft, budget=budget); o = O_[0]; bpy.context.view_layer.update(); nt = tris(o); d = o.dimensions
    if draft: studio([o], os.path.join(os.environ['PM_DRAFT'], 'f_'+name+'.jpg'), res=res, samples=20, az=-30, el=12, gz=0.); print(f'{name} tris={nt} {d.x:.1f}x{d.y:.1f}x{d.z:.1f} {time.time()-t0:.0f}s', flush=True); return
    export_glb(O_, os.path.join(OUT, cat, name+'.glb')); studio([o], os.path.join(OUT, '_previews', cat, name+'.jpg'), res=700, samples=32, az=-30, el=12, gz=0.)
    os.makedirs(os.path.join(SRC, 'info'), exist_ok=True); json.dump(dict(name=name, category=cat, environment=env, tris=nt, lods=[tris(x) for x in O_], texture=tex, size_m=[round(x, 3) for x in d], parts=[x.name for x in O_]), open(os.path.join(SRC, 'info', name+'.json'), 'w')); print(f'[done] {name} tris={nt} size={[round(x, 2) for x in d]} {time.time()-t0:.0f}s', flush=True)
