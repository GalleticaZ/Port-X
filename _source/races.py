"""The peoples added after the first three: Vexari, Pyrran, Thalassi, Grumdar, Aelun.
Aelun, Thalassi and Grumdar are built on the human plan (real anatomy, reshaped); Vexari and Pyrran on their own.
Every one is modelled upright in standard proportions, dressed, rigged, and only then brought to the build of its people
(deform), so body, clothes and bones always move together. Looks follow guias/referencias_protesis."""
import numpy as np, math
V = lambda *a: np.array(a, 'f')
def sm(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
OWN = ('vexari', 'pyrran', 'skarn')
R = dict(                                                    # S, W, T as (male, female); hand size
    aelun=dict(plan='human', S=(1.143, 1.100), W=(.90, .83), T=(.86, .76), hand=1.0),
    thalassi=dict(plan='human', S=(1.0, .955), W=(1.02, .90), T=(1.04, .88), hand=1.06),
    grumdar=dict(plan='human', S=(.885, .845), W=(1.30, 1.16), T=(1.42, 1.22), hand=1.22),
    vexari=dict(plan='vexari', S=(1.060, 1.020), W=(1.32, 1.17), T=(1.44, 1.24), hand=1.42),
    skarn=dict(plan='skarn', S=(1.066, 1.066), W=(1.14, 1.14), T=(1.2, 1.2), hand=1.16),      # its body is in skarn.py: only joints and proportions come from here
    pyrran=dict(plan='pyrran', S=(1.050, 1.005), W=(1.28, 1.14), T=(1.50, 1.32), hand=1.28))
SKIN = dict(aelun=((.36, .43, .60), (.50, .55, .70)), thalassi=((.055, .185, .215), (.20, .36, .36)), grumdar=((.150, .139, .130), (.215, .178, .155)), vexari=((.62, .58, .50), (.13, .070, .135)), pyrran=((.060, .053, .051), (.16, .14, .13)))
EYE = dict(aelun=(.10, .45, .95), thalassi=(.10, .75, .70), grumdar=(.85, .36, .03))
KINDS = dict(aelun='skin', thalassi='skin', grumdar='hide', vexari='chitin', pyrran='rock')
PAL = dict(
    aelun=dict(cl=(.30, .33, .42), cl2=(.52, .55, .62), pt=(.085, .095, .135), lt=(.060, .065, .095), su=(.022, .026, .045), ar=(.70, .72, .77), a2=(.060, .070, .105), ac=(.055, .16, .46), dk=(.030, .036, .060), mt=(.60, .63, .70), gl=(.10, .45, 1.), am=.35, soft=(.11, .13, .20)),
    thalassi=dict(cl=(.030, .100, .150), cl2=(.36, .37, .33), pt=(.038, .060, .080), lt=(.050, .058, .066), su=(.014, .026, .036), ar=(.60, .60, .55), a2=(.035, .065, .095), ac=(.020, .200, .330), dk=(.024, .036, .048), mt=(.34, .40, .43), gl=(.03, .78, .95), am=.12, soft=(.040, .105, .130)),
    grumdar=dict(cl=(.145, .082, .040), cl2=(.26, .20, .13), pt=(.078, .064, .050), lt=(.085, .048, .026), su=(.034, .031, .029), ar=(.135, .130, .128), a2=(.060, .058, .058), ac=(.52, .235, .025), dk=(.038, .037, .037), mt=(.30, .29, .28), gl=(1., .42, .02), am=.80, soft=(.125, .080, .045)),
    vexari=dict(cl=(.082, .030, .036), cl2=(.30, .235, .155), pt=(.048, .038, .040), lt=(.075, .043, .025), su=(.026, .021, .024), ar=(.36, .295, .205), a2=(.075, .050, .048), ac=(.40, .225, .060), dk=(.040, .030, .031), mt=(.40, .27, .11), gl=(1., .40, .05), am=.18, soft=(.105, .040, .042)),
    pyrran=dict(cl=(.120, .046, .026), cl2=(.21, .165, .125), pt=(.060, .050, .045), lt=(.062, .036, .024), su=(.026, .022, .022), ar=(.115, .092, .084), a2=(.050, .044, .044), ac=(.42, .105, .018), dk=(.030, .027, .027), mt=(.25, .20, .165), gl=(1., .26, .02), am=.75, soft=(.105, .042, .026)))
# ------------------------------------------------------------------ build of each people
def deform(s, P):
    """standard proportions -> those of the people (works on vertices and on joints alike)"""
    S = s.S; P = np.array(P, 'f'); x, y, z = P[:, 0]/S, P[:, 1]/S, P[:, 2]/S; r = s.race
    if r == 'aelun': z = np.interp(z, [0, .09, .93, 1.50, 1.585, 2.2], [0, .09, .995, 1.580, 1.700, 2.315])
    elif r == 'grumdar': k = sm(z, 1.52, 1.62); f = 1+.20*k; x, y = x*f, (y-.02)*f+.02+.012*k; z = np.interp(z, [0, .09, .86, 1.56, 2.2], [0, .10, .585, 1.265, 2.035])
    elif r == 'thalassi': k = sm(-y, .02, .10)*(1-sm(z, .08, .16)); y = y*(1+.22*k); sg = np.sign(x); x = x+sg*(np.abs(x)-.128*s.W)*.28*k*(np.abs(x) < .30)
    elif r == 'vexari': import vexari; x, y, z = vexari.stance(s, x, y, z)
    elif r == 'pyrran': pass
    return np.stack([x, y, z], 1)*S
def reshape(s, obs, arm):
    import bpy
    for o in obs.values():
        me = o.data; c = np.empty(len(me.vertices)*3, 'f'); me.vertices.foreach_get('co', c); me.vertices.foreach_set('co', deform(s, c.reshape(-1, 3)).ravel()); me.update()
    for m in [m for m in bpy.context.view_layer.objects.selected if m]: m.select_set(False)      # baking leaves deleted objects in the selection
    bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    new = {e.name: deform(s, [tuple(e.head), tuple(e.tail)]).tolist() for e in arm.data.edit_bones}      # read every joint first: moving one end drags the connected bone along
    for e in arm.data.edit_bones: e.use_connect = False
    for e in arm.data.edit_bones: e.head, e.tail = new[e.name]
    bpy.ops.object.mode_set(mode='OBJECT')
# ------------------------------------------------------------------ faces on the human plan (head units, eye level at z 0)
def g(P, c, r): return np.exp(-(((P-np.array(c))/np.array(r))**2).sum(1))[:, None]
def face(s, P):
    Q = np.abs(P)*[1, 0, 0]+P*[0, 1, 1]; sx = np.sign(P[:, :1])
    if s.race == 'aelun':      # long oval, high cheekbones, narrow chin, large slanted eyes, high forehead
        w = g(Q, (.031, -.004, 0), (.024, .03, .017)); P = P+w*(P-np.c_[sx[:, 0]*.031, P[:, 1], 0*P[:, 0]])*[.20, 0, .26]; P = P+w*sx*[1, 0, 0]*0+w*np.c_[0*Q[:, 0], 0*Q[:, 0], (Q[:, 0]-.031)*.22]
        P = P*[.945, 1, 1]+P*[0, 0, .06]; P = P-sx*g(Q, (.050, .015, -.080), (.035, .06, .035))*[.0085, 0, 0]+sx*g(Q, (.050, -.004, -.026), (.018, .03, .013))*[.0040, -.0025, .001]; P = P+g(P, (0, -.032, -.034), (.020, .024, .022))*[0, -.0015, .0010]-sx*g(Q, (.012, -.030, -.040), (.012, .026, .012))*[.0030, 0, 0]
        P = P+g(P*[0, 1, 1], (0, .055, .115), (1, .09, .045))*[0, .006, .012]
    if s.race == 'thalassi':   # smooth brow, flat broad nose, wide mouth, ears closed against the head
        P = P+g(P, (0, -.030, -.030), (.017, .024, .024))*[0, .0085, 0]+sx*g(Q, (.012, -.030, -.040), (.013, .026, .012))*[.0045, .001, 0]; P = P+g(P*[0, 1, 1], (0, -.004, .024), (1, .03, .014))*[0, .0030, .001]; P = P+sx*g(Q, (.022, -.020, -.062), (.014, .03, .012))*[.0050, .001, -.001]
        w = g(Q, (.031, -.004, 0), (.024, .03, .017)); P = P+w*(P-np.c_[sx[:, 0]*.031, P[:, 1], 0*P[:, 0]])*[.14, 0, .14]; P = P+sx*g(Q, (.048, -.004, -.024), (.018, .03, .013))*[.0040, -.002, 0]
        a = np.abs(P[:, 0]); e = sm(a, .064, .070)*sm(P[:, 1], .062, .080)*(1-sm(P[:, 1], .150, .165)); P[:, 0] = np.sign(P[:, 0])*(a*(1-e)+(.066+(a-.066)*.12)*e)
    if s.race == 'grumdar':    # shelf of a brow, bulb of a nose, square jaw
        k = 1. if not s.f else .5; P = P+g(P*[0, 1, 1], (0, -.004, .024), (1, .035, .0115))*[0, -.0125*k, -.0030*k]; P = P+sx*g(Q, (.013, -.032, -.040), (.014, .030, .015))*[.0105*k, 0, 0]+g(P, (0, -.036, -.036), (.017, .024, .020))*[0, -.0060*k, -.0015*k]+g(P, (0, -.020, -.010), (.010, .03, .016))*[0, -.0040*k, 0]
        P = P+sx*g(Q, (.050, .02, -.080), (.03, .05, .035))*[.0145*k, 0, -.003]; P = P+sx*g(Q, (.046, -.004, -.026), (.020, .032, .015))*[.0050*k, -.0045*k, 0]; P = P+g(P*[0, 1, 1], (0, -.010, -.095), (1, .05, .025))*[0, -.006*k, 0]
    return P
def tri(F, a, b, c, r, k=.001, mir=True):
    """thin web of skin stretched over three points"""
    for q in ((1, -1) if mir else (1,)):
        A, B, C = (V(*p)*V(q, 1, 1) for p in (a, b, c)); n = np.cross(B-A, C-A); l = np.linalg.norm(n)
        if l < 1e-12: continue
        n = n/l; sl, X, Y, Z = F.block(np.minimum(np.minimum(A, B), C)-r, np.maximum(np.maximum(A, B), C)+r, .012+k); px, py, pz = X-A[0], Y-A[1], Z-A[2]; e = np.abs(px*n[0]+py*n[1]+pz*n[2])-r
        for p0, p1 in ((A, B), (B, C), (C, A)): m = np.cross(p1-p0, n); m /= np.linalg.norm(m); e = np.maximum(e, (X-p0[0])*m[0]+(Y-p0[1])*m[1]+(Z-p0[2])*m[2]-r)
        F.op(sl, e, k, 'add')
def extras(s, F):
    """what a human head has not: long ears, fins, crest (field F of the head, finest grid)"""
    q = s.hq; e = s.eye[0]; u = lambda x, y, z: (x*q, y*q+e[1], z*q+e[2]); s.fins = []; s.lamps = []
    if s.race == 'aelun':
        n = (1, -.42, -.10); tl = 1. if not s.f else 1.08; B, M, T = (.0700, .098, -.004), (.102, .150*tl, .040*tl), (.128, .205*tl, .092*tl); F.cap(u(*B), u(*M), .0205*q, .0150*q, .006*q, .30, n); F.cap(u(*M), u(*T), .0150*q, .0016*q, .004*q, .30, n)
        o = lambda p, k: u(p[0]+.0052*k, p[1]-.0024*k, p[2]); F.cap(o((.078, .108, .002), 1), o(M, .85), .0118*q, .0080*q, .003*q, .34, n, 'sub'); F.cap(o(M, .85), o((.119, .186*tl, .073*tl), .6), .0080*q, .0015*q, .002*q, .34, n, 'sub'); s.ear = (u(*B), u(*M), u(*T))
    if s.race == 'thalassi':
        b = [(.064, .080, .028), (.066, .092, .010), (.066, .098, -.012), (.062, .094, -.034)]; t = [(.118, .150, .092), (.142, .178, .046), (.140, .180, -.008), (.112, .150, -.052)]; m = lambda a, c, k: tuple(np.array(a)*(1-k)+np.array(c)*k)
        for i in range(4): F.cap(u(*b[i]), u(*t[i]), .0058*q, .0012*q, .005*q); s.fins.append((u(*b[i]), u(*t[i])))
        for i in range(3):
            mid = tuple(np.array(m(t[i], t[i+1], .5))*.86+np.array(m(b[i], b[i+1], .5))*.14)                       # the edge dips between the rays
            for a_, b_, c_ in ((b[i], b[i+1], mid), (b[i], t[i], mid), (b[i+1], t[i+1], mid)): tri(F, u(*a_), u(*b_), u(*c_), .0015*q)
        cb = [(0, .010, .098), (0, .060, .112), (0, .112, .102), (0, .152, .066), (0, .166, .022)]; h_ = 1. if not s.f else .82; ct = [(0, .046, .098+.040*h_), (0, .112, .112+.044*h_), (0, .168, .102+.032*h_), (0, .204, .066+.018*h_), (0, .196, .018)]
        for i in range(5): F.cap(u(*cb[i]), u(*ct[i]), .0062*q, .0014*q, .006*q, mir=False); s.fins.append((u(*cb[i]), u(*ct[i])))
        for i in range(4):
            mid = tuple(np.array(m(ct[i], ct[i+1], .5))*.90+np.array(m(cb[i], cb[i+1], .5))*.10)
            for a_, b_, c_ in ((cb[i], cb[i+1], mid), (cb[i], ct[i], mid), (cb[i+1], ct[i+1], mid)): tri(F, u(*a_), u(*b_), u(*c_), .0018*q, .001, False)
        for i in range(3): F.cap(u(.0405-.004*i, .062+.010*i, -.128-.014*i), u(.0275, .022+.008*i, -.140-.014*i), .0022*q, .0014*q, .004*q, mode='sub')      # gills
def over_body(s, F):
    """body details of the peoples on the human plan"""
    if s.race == 'thalassi':
        L = s.fing['f']; w = .0021*s.S
        for (b0, m0, _), (b1, m1, _) in zip(L, L[1:]):
            a, b, c, d = b0*.4+m0*.6-(m0-b0)*.0, b1*.4+m1*.6, b0-(m0-b0)*.35, b1-(m1-b1)*.35; mid = (a+b)/2*.86+(c+d)/2*.14
            for t in ((c, d, mid), (c, a, mid), (d, b, mid)): tri(F, *(tuple(p) for p in t), w, .003)
    if s.race == 'grumdar':    # barrel of a trunk: no waist, a hard round belly
        S, W, T = s.S, s.W, s.T; k = 1. if not s.f else .90
        F.ell((0, -.018*S*T, 1.085*S), (.148*S*W*k, .112*S*T*k, .150*S), .05*S); F.ell((0, .010*S, 1.20*S), (.150*S*W*k, .100*S*T*k, .13*S), .05*S)
# ------------------------------------------------------------------ bodies of their own
def torso(s, F, E, C):
    f = s.f
    if s.sp == 'vexari': import vexari; return vexari.torso(s, F, E, C)
    if s.sp == 'vexari':       # deep keeled thorax, waist of a wasp, narrow basin
        E(0, .014, 1.345, .128, .112, .150); C((0, -.040, 1.40), (0, -.070, 1.23), .066, .040, .05, mir=False); C((0, .030, 1.26), (0, .020, 1.03), .072, .058, .06, mir=False); E(0, .016, .955, .104*(1.08 if f else 1), .092, .088, .05); E(.060, .058, .925, .060, .056, .070); C((.02, .030, 1.505), (.150, .020, 1.458), .040, .046, .04)
        C((0, .034, 1.46), (0, .022, 1.640), .040, .027, .035, mir=False)
    else:                      # pyrran: a boulder on two pillars
        g_ = .90 if f else 1.; E(0, .016, 1.325, .190*g_, .150, .180, .05); E(0, .0, 1.12, .150*g_, .126, .150, .05); E(0, .010, .955, .152*g_, .120, .100, .05); E(.090*g_, -.082, 1.380, .098*g_, .058, .075, .02, (0, 10, 0)); C((0, .058, 1.590), (.205*g_, .030, 1.490), .070, .074, .05); C((.110*g_, .070, 1.40), (.095*g_, .055, 1.13), .080, .056, .04); E(.085, .080, .920, .088, .080, .086)
        for i, z in enumerate((1.190, 1.115, 1.045)): E(.044, -.112+.003*i, z, .044, .024, .034, .010)
        C((0, .046, 1.48), (0, .024, 1.610), .092, .078, .04, mir=False)
def head(s, F, P, E, C, eye):
    q, f = s.hq, s.f
    if s.sp == 'vexari': import vexari; return vexari.head(s, F, P, E, C)
    if s.sp == 'vexari':
        E(0, .018, .034, .058, .078, .056); C((0, -.026, .014), (0, -.092, -.084), .046, .0185, .03, .86, mir=False); E(.036, -.030, .028, .030, .036, .036, .02); E(0, -.052, .052, .030, .030, .026, .02)
        s.gem = [(P(.0500, -.0530, .0270), (.0215*q, .0300*q, .0380*q), (8, -24, 26))]; c, r, rt = s.gem[0]; F.ell(c, tuple(v*1.16 for v in r), .004*q, rt); F.ell((c[0]+.0030*q, c[1]-.0060*q, c[2]), tuple(v*1.03 for v in r), .0010*q, rt, 'sub'); F.ell((c[0]+.0008*q, c[1]-.0020*q, c[2]), tuple(v*1.0 for v in r), .0006*q, rt); s.eye = (c, .030*q)       # great compound eyes in a raised rim
        for a, b, ra, rb in (((.0200, -.080, -.070), (.0310, -.106, -.090), .0095, .0080), ((.0310, -.106, -.090), (.0060, -.126, -.106), .0080, .0014), ((.0100, -.092, -.086), (.0150, -.112, -.112), .0050, .0014)): C(a, b, ra, rb, .003)       # mandibles and palps
        C((0, -.094, -.036), (0, -.112, -.082), .0012, .0012, .002, mode='sub', mir=False); C((.004, -.086, .012), (.026, -.078, -.052), .0014, .0010, .003, mode='sub'); C((0, -.083, .070), (0, -.090, .010), .0040, .0026, .006, mir=False)
        for x, z in ((0, .066), (.0105, .054)): F.ell(P(x, -.0800, z), .0042*q, .0010*q)                                      # three small extra eyes
        N = [(.0190, -.056, .072), (.0330, -.066, .118), (.0640, -.030, .172), (.0960, .040, .190), (.1130, .115, .170), (.1160, .160, .135)]; ra = (.0072, .0054, .0046, .0038, .0032, .0014)
        for i in range(5): C(N[i], N[i+1], ra[i], ra[i+1], .002)
        s.ant = [(tuple(P(*N[i])), tuple(P(*N[i+1]))) for i in range(5)]
        for i in range(5):
            for t in (.25, .75): c = tuple(np.array(N[i])*(1-t)+np.array(N[i+1])*t); F.ell(P(*c), (ra[i]*(1-t)+ra[i+1]*t+.0010)*q, .001*q)
        L = 1.15 if f else .85; C((0, -.010, .076), (0, .125*L, .118), .0230, .0060, .014, .55, mir=False); C((.0300, .000, .070), (.0480, .130*L, .096), .0170, .0040, .012, .55); C((.0500, .020, .040), (.0700, .115*L, .046), .0140, .0030, .010, .55); C((0, .070, -.01), (0, .046, -.09), .028, .024, .03, mir=False)      # crown of caste
    else:
        B = lambda c, z, rd, k=.004, rot=(0, 0, 0), mode='add': F.box(P(*c), tuple(v*q for v in z), rd*q, k*q, rot, mode); B((0, .010, .022), (.150, .170, .140), .040); B((0, -.070, .038), (.138, .052, .036), .012, .006, (12, 0, 0)); B((0, -.046, -.066), (.128 if not f else .108, .120, .062), .018, .006); B((.052, -.052, -.018), (.036, .060, .042), .012, .008); B((0, -.092, -.012), (.030, .030, .042), .008, .006, (-14, 0, 0))
        E(.0310, -.1000, .0060, .0190, .0200, .0085, .003, mode='sub'); s.eye = (P(.0310, -.0800, .0060), .0125*q); F.ell(s.eye[0], (.0160*q, .0125*q, .0088*q), .0004*q); C((0, -.112, -.0470), (.046, -.090, -.0440), .0032, .0020, .002, mode='sub'); C((0, -.104, -.082), (0, -.110, -.060), .0020, .0020, .003, mode='sub', mir=False)
        k = 1. if not f else 1.25
        for a, b, ra in (((0, -.030, .070), (0, -.012, .070+.068*k), .0170), ((.030, -.010, .070), (.044, .014, .070+.060*k), .0160), ((.0, .038, .078), (0, .070, .078+.070*k), .0180), ((.052, .036, .058), (.082, .066, .058+.054*k), .0165), ((.062, .060, .020), (.108, .102, .020+.040*k), .0150), ((.036, .078, .060), (.054, .118, .060+.048*k), .0145)): C(a, b, ra, .0016, .003); s.bones.append((P(*a), P(*b), ra*q, .002*q, 'shard'))
def cells(P, f, sd=0.):
    """Voronoi: distance to the first and second centre, a random number and a random direction for the cell"""
    out = []
    for A in np.array_split(P*f+np.array((3.1, 7.7, 1.3))+sd, max(1, len(P)//60000)):
        b = np.floor(A); d1 = np.full(len(A), 9., 'f'); d2 = d1.copy(); h1 = np.zeros((len(A), 3), 'f'); c1 = np.zeros((len(A), 3), 'f')
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    c = b+np.array((i, j, k)); h = np.stack([np.modf(np.sin(c @ np.array(v))*43758.5453)[0] for v in ((12.9898, 78.233, 37.719), (39.346, 11.135, 83.155), (73.156, 52.235, 9.151))], 1); h = h-np.floor(h); o = c+.12+.76*h; d = np.linalg.norm(A-o, axis=1); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1); h1[m] = h[m]; c1[m] = o[m]
        out.append(np.c_[d1, d2, h1, A-c1])
    return np.concatenate(out).astype('f')
def rock(s, P):
    """-> closeness to a seam 0..1, random per block, offset inside it. Small blocks on head and hands."""
    S = s.S; z = P[:, 2]/S; ax = np.abs(P[:, 0])/S; Q = np.c_[np.abs(P[:, 0])*np.where(P[:, 0] < 0, 1.0, 1.0)+np.where(P[:, 0] < 0, .9, 0), P[:, 1:]]; a = cells(Q, 11./S); fine = (z > 1.55) | ((ax > .50*s.W) & (z > .6)) | (z < .13); b = cells(Q[fine], 26./S, 5.); a[fine] = b; k = np.where(fine, 26., 11.)/S
    return a[:, 1]-a[:, 0], a[:, 2:5], a[:, 5:]/k[:, None], fine
def finish(s, F, H):
    if s.sp == 'vexari': import vexari; return vexari.finish(s, F)
    S, J = s.S, s.J; i = np.argwhere(np.abs(F.d) < .014*S)
    if not len(i): return
    P = F.lo+i.astype('f')*F.h
    if s.sp == 'pyrran':
        if F.d.shape[2]*F.h > 1.5*S: s.bare = F.d.copy()                       # cloth is cut on the body before it cracks into plates
        e, h, o, fine = rock(s, P); w = np.where(fine, .35, 1.)*np.where(np.linalg.norm(np.abs(P)*[1, 0, 0]+P*[0, 1, 1]-np.array(s.eye[0]), axis=1) < .022*S, .0, 1.); t = (o*(h-.5)).sum(1)*.55
        from characters import segd; Q_ = np.abs(P)*[1, 0, 0]+P*[0, 1, 1]
        for a, b, ra, rb, kd in s.bones:
            if kd == 'shard': d_, t_ = segd(Q_, a, b); w = w*np.where(t_ > .12, sm(d_-(ra*(1-t_)+rb*t_), .003*S, .010*S), 1.)       # glass does not crack like the rest
        F.d[i[:, 0], i[:, 1], i[:, 2]] += ((.0095*S*(1-sm(e, 0, .16))**1.4-.0085*S*(h[:, 0]-.35)+t)*w).astype('f')
    else:                      # chitin: overlapping rings on limbs and belly, a seam down the breast
        from characters import pt, sm as _s
        x, y, z = np.abs(P[:, 0])/S, P[:, 1]/S, P[:, 2]/S; d = np.zeros(len(P))
        lip = lambda u: np.where(u > 0, np.exp(-u/.012), np.exp(u/.0022))                                       # a plate edge: sharp step, slow rise
        for a, b, T_ in (('hip', 'knee', (.30, .62, .90)), ('knee', 'ankle', (.10, .40, .72)), ('shoulder', 'elbow', (.34, .64, .92)), ('elbow', 'wrist', (.12, .46, .80))):
            A, B = np.array(J[a]), np.array(J[b]); L = np.linalg.norm(B-A)/S; Q = np.c_[np.abs(P[:, 0]), P[:, 1:]]; t = (Q-A)@(B-A)/(np.linalg.norm(B-A)**2); r = np.linalg.norm(Q-A-t[:, None]*(B-A), axis=1)/S; on = (r < .085) & (t > -.05) & (t < 1.08)
            for t0 in T_: d -= np.where(on, .0050*lip((t0-t)*L), 0)
        to = (x < .16*s.W) & (z > .93) & (z < 1.47)
        for z0 in (.985, 1.035, 1.085, 1.135, 1.185): d -= np.where(to & (z < 1.215), .0050*lip(z0+.10*x*np.where(y < 0, 1, -.4)-z), 0)
        d += np.where(to & (y < 0) & (z > 1.21), .0055*np.exp(-(np.minimum(np.abs(x-.004), np.abs(z-1.33-.55*x))/.0030)**2), 0)+np.where(to & (y > 0), .0060*np.exp(-(x/.0035)**2), 0)
        F.d[i[:, 0], i[:, 1], i[:, 2]] += (d*S).astype('f')
        for a, b, l in (('knee', 'hip', .055), ('elbow', 'shoulder', .050)):       # spurs behind elbow and before the knee
            c = np.array(J[a]); y_ = -1 if a == 'knee' else 1; p0, p1 = tuple(c+np.array((0, y_*.020, .004))*S), tuple(c+np.array((.004, y_*(.028+l), .045 if a == 'knee' else .030))*S); F.cap(p0, p1, .0165*S, .0016*S, .010*S); s.bones.append((p0, p1, .015*S, .002*S, 'gold'))
# ------------------------------------------------------------------ skins
def tint(s, P, N, st):
    """second coat over the human paint"""
    from characters import nz, segd, under
    cloth = under(s, P) if s.race in ('aelun', 'thalassi', 'grumdar') else np.zeros(len(P), 'f')
    col, ro, me, em, msk = st; S, q = s.S, s.hq; e = s.eye[0]; ax = np.abs(P[:, 0]); x, y, z = ax/q, (P[:, 1]-e[1])/q, (P[:, 2]-e[2])/q; hd = z > -.12; Q = np.c_[ax, P[:, 1:]]; d_ = np.linalg.norm(Q-np.array(e), axis=1); eye = d_ < s.eye[1]*1.04
    def mix(w, c, r=None, g_=None):
        w = np.clip(w, 0, 1)*(~eye)*(1-cloth); col[:] = col*(1-w[:, None])+np.array(c, 'f')*w[:, None]
        if r is not None: ro[:] = ro*(1-w)+r*w
        if g_ is not None: em[:] = em*(1-w[:, None])+np.array(g_, 'f')*w[:, None]
    a, b = (np.array(c, 'f') for c in SKIN[s.race])
    if s.race == 'aelun':
        mix(.45*sm(-N[:, 1], .2, .9)*hd, b); mix(.55*np.exp(-((x/.0225)**6+((z+.0615)/.0085)**4))*(y < .005), (.23, .13, .24), .36); gl = np.array((.10, .42, 1.)); L = np.zeros(len(P))
        L = np.maximum(L, (1-sm(x, .0010, .0022))*sm(z, .034, .040)*sm(.092-z, 0, .02)*(y < .04)); L = np.maximum(L, (1-sm(np.abs(x-.010-.35*(z-.034)), .0008, .0018))*sm(z, .040, .046)*sm(.074-z, 0, .012)*(y < .04))
        for x0, z0, k, l in ((.030, -.0235, -.34, .018), (.036, -.0320, -.34, .015), (.041, -.0405, -.34, .011)): L = np.maximum(L, (1-sm(np.abs(z-z0-k*(x-x0)*-1), .0007, .0017))*(np.abs(x-x0) < l*.5)*(y < .05))
        for A, B, t0, t1 in (('shoulder', 'elbow', .10, .88), ('elbow', 'wrist', .10, .90), ('hip', 'knee', .15, .9), ('knee', 'ankle', .1, .8)):
            p, k = np.array(s.J[A]), np.array(s.J[B]); u = (k-p)/np.linalg.norm(k-p); t = (Q-p)@u/np.linalg.norm(k-p); w = Q-p-((Q-p)@u)[:, None]*u; r = np.linalg.norm(w, axis=1); o = np.array((1., 0, 0)); o = o-u*(o@u); o /= np.linalg.norm(o); an = np.arccos(np.clip(w@o/np.maximum(r, 1e-6), -1, 1)); L = np.maximum(L, (np.abs(r*an) < .0016*S)*(t > t0)*(t < t1)*(r < .09*S)*(np.modf(t*3.2)[0] < .82))
        c = np.abs(ax/S-.030-.25*(P[:, 2]/S-1.20)); L = np.maximum(L, (c < .0016)*(P[:, 2] > 1.10*S)*(P[:, 2] < 1.43*S)*(P[:, 1] < 0)*(ax < .12*S)); mix(L, gl*.8, .3, gl*.75)
        t = segd(Q, s.ear[0], s.ear[2]); mix(.35*(t[0] < .024*q)*sm(t[1], .2, .8), (.52, .36, .50))
    if s.race == 'thalassi':
        back = sm(N[:, 1]*.8+N[:, 2]*.45, .05, .7); mix(.70*back, (.018, .060, .115)); mix(.60*sm(-N[:, 1], .15, .9)*sm(.150*S-ax, 0, .07*S)*sm(P[:, 2]/S, .55, 1.05)*(P[:, 2] < 1.60*S), b); mix(.55*sm(nz(P, 17/S, 4)+.5*nz(P, 47/S, 2), .25, .8)*(N[:, 1] > -.55), (.022, .085, .150)); mix(.40*sm(-N[:, 1], .3, .9)*hd*(z < .03), b*.8); mix(.5*np.exp(-((x/.0245)**6+((z+.0615)/.0070)**4))*(y < .005), (.055, .120, .150), .35)
        for p, k in s.fins: pass
        f_ = np.min([segd(Q, p, k)[0] for p, k in s.fins], 0); fin = ((ax > .074*q)*(y > .070)+(ax < .010*q)*(z > .112-.9*np.maximum(y-.10, 0)))*hd > 0; mix(fin*.92, (.025, .270, .330), .28); mix(fin*(1-sm(f_, .0045*q, .0075*q))*.9, (.016, .050, .100), .4); gl = np.array((.04, .80, .92)); mix(fin*sm(f_, .0150*q, .0205*q)*.30, gl*.6, .3, gl*.25)
        L = np.zeros(len(P))                                                              # rows of light: temples, collarbone, arms, ribs
        for i in range(6): L = np.maximum(L, 1-sm(np.hypot(y-.030-.011*i, z-.040-.0045*i+.0016*i*i*.6)*(x > .03)+9*(x <= .03), .0024-.0002*i, .0036-.0002*i))
        for A, B, n in (('shoulder', 'elbow', 8), ('elbow', 'wrist', 8), ('hip', 'knee', 8)):
            p, k = np.array(s.J[A]), np.array(s.J[B]); l = np.linalg.norm(k-p); u = (k-p)/l; t = (Q-p)@u/l; w = Q-p-((Q-p)@u)[:, None]*u; r = np.linalg.norm(w, axis=1); o = np.array((1., .25, 0)); o = o-u*(o@u); o /= np.linalg.norm(o); an = r*np.arccos(np.clip(w@o/np.maximum(r, 1e-6), -1, 1)); tt = (np.modf(np.clip(t, 0, .999)*n)[0]-.5)*l/n; L = np.maximum(L, (1-sm(np.hypot(an, tt), .0040*S, .0058*S))*(t > .12)*(t < .92)*(r < .10*S))
        zz = P[:, 2]/S; tt = (np.modf(zz*28)[0]-.5)/28; L = np.maximum(L, (1-sm(np.hypot(ax/S-.112*s.W+.2*(zz-1.2)**2, tt), .0040, .0058))*(zz > 1.06)*(zz < 1.40)*(P[:, 1] < .06*S)); mix(L, gl*.8, .25, gl*.85); ro[:] = np.where(eye, ro, np.clip(ro*.62, .22, .6))
    if s.race == 'grumdar':
        mix(.45*hd, a*.85); g1 = np.clip((1-np.abs(nz(P, 13/S, 4))-.84)/.16, 0, 1); mix(.40*g1*(~hd), a*.50); mix(.38*sm(nz(P, 21/S, 9)+.4*nz(P, 60/S, 2), .1, .8)*(~hd), b); mix(.30*np.exp(-((x/.016)**2+((z+.036)/.014)**2))*(y < -.02), (.36, .17, .13)); mix(.22*hd*np.exp(-(((x-.043)/.016)**2+((z+.030)/.014)**2)), (.34, .17, .13)); soot = sm(nz(P, 9/S, 7)+.5*nz(P, 30/S, 3), .45, 1.0); mix(.50*soot*(~hd), (.050, .044, .040), .8)
    return col, ro, me, em, msk
def paint(s, P, N):
    """whole skin of the peoples with a body of their own"""
    if s.sp == 'vexari': import vexari; return vexari.paint(s, P, N)
    from characters import nz, segd, under
    S, q, J = s.S, s.hq, s.J; n = len(P); a, b = (np.array(c, 'f') for c in SKIN[s.sp]); col = np.tile(a, (n, 1)); ro = np.full(n, .5, 'f'); me = np.zeros(n, 'f'); em = np.zeros((n, 3), 'f'); msk = np.ones(n, 'f'); ax = np.abs(P[:, 0]); Q = np.c_[ax, P[:, 1:]]; z = P[:, 2]/S; hz = (P[:, 2]-s.hc)/q; hy = P[:, 1]/q; hx = ax/q; hd = hz > -.115
    def mix(w, c, r=None, m=None, g_=None):
        w = np.clip(w, 0, 1).astype('f'); col[:] = col*(1-w[:, None])+np.array(c, 'f')*w[:, None]
        for v, k in ((ro, r), (me, m)):
            if k is not None: v[:] = v*(1-w)+k*w
        if g_ is not None: em[:] = em*(1-w[:, None])+np.array(g_, 'f')*w[:, None]
    if s.sp == 'vexari':
        ro[:] = .30; col *= (1+.07*nz(P, 9/S, 3)+.04*nz(P, 60/S, 1))[:, None]; mix(.40*sm(nz(P, 6/S, 8), 0, .8), (.46, .40, .42)); deep = np.zeros(n)     # pearl plates, wine-dark joints
        for A, B, T_ in (('hip', 'knee', (.30, .62, .90)), ('knee', 'ankle', (.10, .40, .72)), ('shoulder', 'elbow', (.34, .64, .92)), ('elbow', 'wrist', (.12, .46, .80))):
            p, k = np.array(J[A]), np.array(J[B]); l = np.linalg.norm(k-p); t = (Q-p)@(k-p)/l/l; r = np.linalg.norm(Q-p-t[:, None]*(k-p), axis=1); on = (r < .085*S) & (t > -.05) & (t < 1.08)
            for t0 in T_: u = (t-t0)*l/S; deep = np.maximum(deep, on*(u > .0008)*np.exp(-np.maximum(u, 0)/.010)); mix(on*(u <= .0008)*(u > -.0045)*.9, (.44, .275, .085), .32, .8)
            if A in ('elbow', 'knee'): deep = np.maximum(deep, np.exp(-(np.linalg.norm(Q-p, axis=1)/(.034*S))**2)*.95)
        to = (ax < .16*S*s.W) & (z > .93) & (z < 1.215); x_ = ax/S
        for z0 in (.985, 1.035, 1.085, 1.135, 1.185): u = z0+.10*x_*np.where(P[:, 1] < 0, 1, -.4)-z; deep = np.maximum(deep, to*(u < 0)*np.exp(np.minimum(u, 0)/.010)*.8)
        deep = np.maximum(deep, .95*sm(z, 1.485, 1.510)*sm(-np.hypot(ax/S, P[:, 1]/S-.028), -.066, -.052)*(P[:, 2] < s.hc-(.045+.35*np.clip(hy+.02, -.1, .05))*q)); rib = sm(np.abs(np.sin((z-1.40)*np.pi/.0165)), .80, .96)*(z > 1.49)*(z < 1.64); mix(deep, b, .42); mix(deep*rib*.75, (.46, .29, .09), .34, .7); mix(.55*sm(N[:, 1], .1, .8)*(z > .9)*(ax < .16*S), (.30, .20, .30)); mix(.65*hd*sm(hz, .050, .085)*(hy > -.045), (.34, .21, .33)); mix(hd*(hz > .082)*(hx < .026)*(hy > .02)*.9, (.44, .275, .085), .32, .8)
        ant = hd*(hz > .078)*(hx > .016)*((hy < -.035)+(hx > .058)*(hz > .11)) > 0; mix(ant*1., (.13, .065, .10), .4); mix(ant*(np.modf(hx*95+hz*60)[0] < .3)*.9, (.46, .29, .09), .32, .8); mix(hd*(hz < -.076)*(hy < -.080)*1., (.11, .055, .07), .3); mix(hd*np.exp(-((hx-.050)**2+(hy+.040)**2+(hz+.010)**2)/.00040)*.5, (.33, .16, .24))
        c, r, rt = s.gem[0]; from mathutils import Euler; M = np.array(Euler([math.radians(rt[0]), math.radians(rt[1]), math.radians(rt[2])]).to_matrix().transposed()); u = (Q-np.array((c[0]+.0008*q, c[1]-.0020*q, c[2])))@M.T; k = np.linalg.norm(u/np.array(r), axis=1); on = k < 1.045; f1 = cells(Q[on], 330./S); w = np.zeros(n); w[on] = 1; mix(w, (.60, .26, .030), .10); h = np.zeros(n); h[on] = 1-sm(f1[:, 1]-f1[:, 0], .02, .16); mix(h*.75, (.13, .035, .010), .2); g_ = np.zeros(n); g_[on] = np.clip(1-np.linalg.norm(u[on][:, [0, 2]]/np.array(r)[[0, 2]]-np.array((-.15, .1)), axis=1)/.62, 0, 1); mix(g_*.75, (.09, .020, .012)); mix((np.linalg.norm(Q-np.array(((0*q), -.080*q, s.hc+.066*q)), axis=1) < .0050*q)+(np.linalg.norm(Q-np.array((.0105*q, -.080*q, s.hc+.054*q)), axis=1) < .0050*q)*1., (.55, .22, .03), .1)
        msk = np.where(on, 0, 1.)*(1-ant*.8)
    else:
        e, h, o, fine = rock(s, P); ro[:] = .82; col *= (.72+.62*h[:, 1]+.16*nz(P, 40/S, 2))[:, None]; mix(.45*(h[:, 2] > .68), (.115, .070, .055)); mix(.45*sm(N[:, 2], .35, .9), (.17, .155, .15), .95); heat = np.clip(.35+.75*nz(P, 5/S, 3)+.55*np.exp(-((z-1.30)/.16)**2)+.30*hd-.5*(z < .5), 0, 1)*(1-.45*fine); wd = np.where(fine, .046, .036)*(.55+.9*heat)
        glow = (1-sm(e, wd*.45, wd))*sm(heat, .15, .5); core = (1-sm(e, wd*.12, wd*.5))*sm(heat, .3, .7); mix(.75*(1-sm(e, wd, wd*2.6)), (.030, .018, .015), .9); mix(glow, (.85, .13, .010), .6, 0., (.85, .115, .006)); mix(core, (1., .42, .05), .5, 0., (1.3, .42, .045))
        d = np.linalg.norm((Q-np.array(s.eye[0]))/np.array((.0160, .0125, .0088))/q, axis=1); mix((d < 1.10)*1., (1., .40, .05), .3, 0., (1.05, .30, .025)); mix(1-sm(d, .25, .55), (1., .75, .30), .3, 0., (1.5, .85, .22)); mix(hd*(np.abs(hz+.0455-.03*hx) < .0030)*(hx < .047)*(hy < -.080)*1., (.9, .20, .02), .5, 0., (.95, .17, .012)); msk = 1-np.maximum(glow, d < 1.06); up = under(s, P)*0
    for a_, b_, ra, rb, kd in s.bones:
        lo, hi = np.minimum(a_, b_)-ra*1.6, np.maximum(a_, b_)+ra*1.6; i = np.where(((Q > lo) & (Q < hi)).all(1))[0]
        if not len(i): continue
        d, t = segd(Q[i], a_, b_); k = np.zeros(n); k[i] = (1-sm(d-(ra*(1-t)+rb*t), .0004, .0024*S))*sm(t, 0, .12); t_ = np.zeros(n); t_[i] = t
        if kd == 'gold': mix(k, (.46, .29, .09), .30, .85); msk = msk*(1-k)
        elif kd == 'shard': em *= (1-k)[:, None]; mix(k, (.020, .017, .022), .12); mix(k*(1-sm(t_, .0, .35))*.8, (.75, .11, .01), .5, 0., (.65, .09, .005)); msk = msk*(1-k)
        elif kd == 'claw': em *= (1-k)[:, None]; mix(k, (.10, .055, .075) if s.sp == 'vexari' else (.035, .030, .032), .25); msk = msk*(1-k)
    if s.sp == 'vexari' or s.f: u = under(s, P); mix(u, (.055, .045, .065) if s.sp == 'vexari' else (.050, .040, .036), .85); em *= (1-u)[:, None]; msk = msk*(1-u)
    return col, ro, me, em, msk
# ------------------------------------------------------------------ hair and beard
def styles(s):
    m = getattr(s, 'mane', None)
    if s.race == 'aelun':
        def comb(p, r): x, y, z = p; q = np.sign(x); t = float(np.clip((y-.075)/.06, 0, 1)); return np.array([.10*q*(1-t), 1.0*(1-t)+.16*t, .02*(1-t)-1.2*t])         # combed back behind the ears, then down
        return dict(n=760, top=.0115, keep=lambda x, y, z: abs(x) < .071 and not (abs(x) > .050 and z < .046 and y < .135) and not (y < -.006 and z < .066), long=lambda x, y, z: .30-.05*(z < .02)+(.06 if s.f else 0), w=.0098, lift=.05, grav=1.05, comb=comb, seg=8, off=(.002, .012), col=(.56, .59, .68), shave=lambda x, y, z: 1.)
    if s.race == 'grumdar' and m == 'beard':
        def comb(p, r): x, y, z = p; return np.array([-.25*x/.05 if z < -.10 else .10*np.sign(x), -.55 if z > -.13 else -.10, -1.0])
        return dict(n=520, top=.030, mask=lambda x, y, z: (z < -.030-.012*np.clip((np.abs(x)-.040)/.02, 0, 1)*0)*(z > -.128)*(y < .046-.9*np.clip(np.abs(x)-.040, 0, .04))*(np.abs(x) < .075)*~((np.abs(x) < .0255)*(z > -.0730)*(z < -.0545))*~((np.abs(x) < .034)*(z > -.0455))*~((z > -.052)*(np.abs(x) < .052)*(y < .012)*(np.abs(x) > .034)), keep=lambda x, y, z: True, long=lambda x, y, z: (.035 if z > -.056 and abs(x) < .034 else .060 if abs(x) > .050 else .205-1.6*max(0, abs(x)-.012)), w=.0100, lift=.30, grav=1.0, comb=comb, seg=8, off=(.006, .040), col=(.165, .145, .130), shave=lambda x, y, z: 1.)
    if s.race == 'grumdar':
        def comb(p, r): x, y, z = p; return np.array([.35*np.sign(x)*(abs(x) > .015), 1.0, -.10 if y < .08 else -1.2])
        return dict(n=430, top=.0130, keep=lambda x, y, z: not (abs(x) > .058 and z < .020 and y < .125), long=lambda x, y, z: .20, w=.0118, lift=.10, grav=.9, comb=comb, seg=8, off=(.003, .014), col=(.30, .095, .030), shave=lambda x, y, z: 1.)
def manes(s): return dict(aelun=['hair'], thalassi=[], grumdar=['beard'] if not s.f else ['hair'], vexari=[], pyrran=[]).get(s.race)
