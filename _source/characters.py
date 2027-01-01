"""Playable species of the first version, sculpted as signed distance fields, then retopologised, baked and rigged.
Each GLB: one armature + body + equipment slots (section 33) as separate skinned meshes, all sharing the skeleton."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pmcore import *
import openvdb
import scrap, myxil, anat, beast, locks, wear, races
V = lambda *a: np.array(a, 'f')

class Field:
    def __init__(s, lo, hi, h):
        s.lo = V(*lo); s.h = h; s.n = tuple(int(math.ceil((b-a)/h)) for a, b in zip(lo, hi))
        s.ax = [s.lo[i]+np.arange(s.n[i], dtype='f')*h for i in range(3)]; s.d = np.full(s.n, .5, 'f')
    def like(s): q = object.__new__(Field); q.lo, q.h, q.n, q.ax = s.lo, s.h, s.n, s.ax; q.d = np.full(s.n, .5, 'f'); return q
    def copy(s): q = s.like(); q.d = s.d.copy(); return q
    def slab(s, a, b):
        q = object.__new__(Field); q.h = s.h; q.ax = [s.ax[0][a:b], s.ax[1], s.ax[2]]; q.lo = V(float(s.ax[0][a]), s.lo[1], s.lo[2]); q.d = s.d[a:b]; q.n = q.d.shape; return q
    def grid(s): return s.ax[0][:, None, None], s.ax[1][None, :, None], s.ax[2][None, None, :]
    def block(s, lo, hi, m):
        sl = [slice(max(0, int((lo[i]-m-s.lo[i])/s.h)), max(0, min(s.n[i], int((hi[i]+m-s.lo[i])/s.h)+2))) for i in range(3)]
        return tuple(sl), s.ax[0][sl[0]][:, None, None], s.ax[1][sl[1]][None, :, None], s.ax[2][sl[2]][None, None, :]
    def op(s, sl, e, k, mode):
        a = s.d[sl]
        if mode == 'add': h = np.maximum(k-np.abs(a-e), 0)/k if k else 0; s.d[sl] = np.minimum(a, e)-h*h*k*.25
        elif mode == 'sub': e = -e; h = np.maximum(k-np.abs(a-e), 0)/k if k else 0; s.d[sl] = np.maximum(a, e)+h*h*k*.25
    def cap(s, a, b, ra, rb=None, k=.02, flat=1., up=(0, 1, 0), mode='add', mir=True):
        """Tapered capsule; 'flat' scales the section along 'up'."""
        rb = ra if rb is None else rb
        for q in ((1, -1) if mir else (1,)):
            A, B = V(*a)*V(q, 1, 1), V(*b)*V(q, 1, 1); r = max(ra, rb)*max(1, flat); sl, X, Y, Z = s.block(np.minimum(A, B)-r, np.maximum(A, B)+r, .07+k)
            ab = B-A; L2 = float(ab@ab)+1e-9; px, py, pz = X-A[0], Y-A[1], Z-A[2]; t = np.clip((px*ab[0]+py*ab[1]+pz*ab[2])/L2, 0, 1); qx, qy, qz = px-t*ab[0], py-t*ab[1], pz-t*ab[2]
            if flat != 1: u = V(*up); d = ab/math.sqrt(L2); u = u-d*float(u@d); u /= np.linalg.norm(u)+1e-9; w = qx*u[0]+qy*u[1]+qz*u[2]; g = 1/flat-1; qx, qy, qz = qx+u[0]*w*g, qy+u[1]*w*g, qz+u[2]*w*g
            s.op(sl, (np.sqrt(qx*qx+qy*qy+qz*qz)-(ra+(rb-ra)*t))*min(1, flat), k, mode)
        return s
    def ell(s, c, r, k=.02, rot=(0, 0, 0), mode='add', mir=True):
        r = V(*r) if hasattr(r, '__len__') else V(r, r, r)
        for q in ((1, -1) if mir and abs(c[0]) > 1e-6 else (1,)):
            C = V(*c)*V(q, 1, 1); m = float(r.max()); sl, X, Y, Z = s.block(C-m, C+m, .07+k); x, y, z = X-C[0], Y-C[1], Z-C[2]
            if any(rot): M = np.array(Euler([math.radians(rot[0]), math.radians(rot[1]*q), math.radians(rot[2]*q)]).to_matrix().transposed(), 'f'); x, y, z = (M[i, 0]*x+M[i, 1]*y+M[i, 2]*z for i in range(3))
            else: x, y, z = np.broadcast_arrays(x, y, z)
            k0 = np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); k1 = np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; s.op(sl, k0*(k0-1)/k1, k, mode)
        return s
    def box(s, c, sz, rd=.01, k=.0, rot=(0, 0, 0), mode='add', mir=True):
        sz = V(*sz)/2
        for q in ((1, -1) if mir and abs(c[0]) > 1e-6 else (1,)):
            C = V(*c)*V(q, 1, 1); m = float(np.linalg.norm(sz)); sl, X, Y, Z = s.block(C-m, C+m, .05+k); x, y, z = np.broadcast_arrays(X-C[0], Y-C[1], Z-C[2])
            if any(rot): M = np.array(Euler([math.radians(rot[0]), math.radians(rot[1]*q), math.radians(rot[2]*q)]).to_matrix().transposed(), 'f'); x, y, z = (M[i, 0]*x+M[i, 1]*y+M[i, 2]*z for i in range(3))
            a, b, c_ = np.abs(x)-sz[0]+rd, np.abs(y)-sz[1]+rd, np.abs(z)-sz[2]+rd
            s.op(sl, np.sqrt(np.maximum(a, 0)**2+np.maximum(b, 0)**2+np.maximum(c_, 0)**2)+np.minimum(np.maximum(a, np.maximum(b, c_)), 0)-rd, k, mode)
        return s
    def sample(s, P):
        g = (P-s.lo)/s.h; i = np.clip(np.floor(g).astype(int), 0, np.array(s.n)-2); f = (g-i).astype('f'); o = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): o = o+s.d[i[:, 0]+a, i[:, 1]+b, i[:, 2]+c]*(f[:, 0] if a else 1-f[:, 0])*(f[:, 1] if b else 1-f[:, 1])*(f[:, 2] if c else 1-f[:, 2])
        return o
    def mesh(s, name):
        if s.d.dtype == np.float16: s.d = s.d.astype('f'); s.d *= s.h
        bg = s.h*3; g = openvdb.FloatGrid(bg); g.transform = openvdb.createLinearTransform(s.h); g.gridClass = openvdb.GridClass.LEVEL_SET
        g.copyFromArray(np.clip(s.d, -bg, bg), tolerance=0.0); p, q = g.convertToQuads(0.0); p = p+s.lo
        me = bpy.data.meshes.new(name); me.vertices.add(len(p)); me.vertices.foreach_set('co', p.astype('f').ravel()); me.loops.add(len(q)*4); me.loops.foreach_set('vertex_index', q[:, ::-1].astype('i').ravel())
        me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(len(q), dtype='i')*4); me.update(calc_edges=True); me.validate()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        n = np.empty(len(me.vertices)*3, 'f'); me.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); c = verts(o); i = np.linspace(0, len(c)-1, 400).astype(int)
        if np.median(s.sample(c[i]+n[i]*s.h*1.5)-s.sample(c[i]-n[i]*s.h*1.5)) < 0: me.flip_normals()
        me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); return o
def verts(o): c = np.empty(len(o.data.vertices)*3, 'f'); o.data.vertices.foreach_get('co', c); return c.reshape(-1, 3)
def normals(o): c = np.empty(len(o.data.vertices)*3, 'f'); o.data.vertices.foreach_get('normal', c); return c.reshape(-1, 3)
def mod(o, t, **k):
    m = o.modifiers.new('m', t); [setattr(m, a, b) for a, b in k.items()]; sel([o]); bpy.ops.object.modifier_apply(modifier='m')
def segd(P, a, b):
    a, b = V(*a), V(*b); ab = b-a; t = np.clip((P-a)@ab/float(ab@ab+1e-9), 0, 1); return np.linalg.norm(P-a-t[:, None]*ab, axis=1), t
def sm(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def nz(P, f, sd=0):
    """cheap smooth pseudo-noise in -1..1"""
    x, y, z = P[..., 0]*f+sd, P[..., 1]*f+sd*1.7, P[..., 2]*f-sd; return (np.sin(x*1.3+2*np.sin(y*.9+z*.4))+np.sin(y*1.7+2*np.sin(z*1.1+x*.3))+np.sin(z*1.5+2*np.sin(x*.8+y*.5)))/3

# ------------------------------------------------------------------ species
class Spec:
    def __init__(s, sp, sex):
        s.race, s.sex, f = sp, sex, sex == 'female'; s.f = f; s.name = f'{sp}_{sex}'; r_ = races.R.get(sp); sp = s.sp = r_['plan'] if r_ else sp; tb = lambda k, d: r_[k][f] if r_ else d[sp][f]
        s.S = tb('S', dict(human=(1., .94), korrath=(1.09, 1.04), orrun=(1.28, 1.20)))
        s.W = tb('W', dict(human=(1., .90), korrath=(1.22, 1.06), orrun=(1.40, 1.22)))      # width of the joints
        s.T = tb('T', dict(human=(1.13, .92), korrath=(1.34, 1.14), orrun=(1.62, 1.38))); s.Ty = s.T if r_ else dict(human=s.T, korrath=1.30, orrun=1.54)[sp]*(1 if sp == 'human' or not f else .92); s.bones = []      # thickness of the limbs
        p = lambda x, y, z: (x*s.S*s.W, y*s.S, z*s.S); s.p = p
        s.J = J = dict(pelvis=p(0, .01, .97), waist=p(0, .0, 1.09), chest=p(0, .01, 1.29), neck=p(0, .025, 1.505), head=p(0, .0, 1.60), top=p(0, 0, 1.80), hip=p(.098, .005, .93), knee=p(.118, -.012, .51), ankle=p(.128, .02, .09), ball=p(.140, -.105, .028), toe=p(.146, -.165, .022),
                       clav=p(.03, .0, 1.455), shoulder=p(.185, .015, 1.452), elbow=p(.385, .035, 1.222), wrist=p(.562, -.012, 1.036))
        if sp == 'orrun': J.update(shoulder=p(.198, .020, 1.468), elbow=p(.352, .045, 1.248), wrist=p(.462, -.030, 1.030), clav2=p(.03, .01, 1.25), shoulder2=p(.158, .020, 1.225), elbow2=p(.272, .045, 1.002), wrist2=p(.348, -.055, .790), hip=p(.104, .005, .93), knee=p(.122, -.012, .51), ankle=p(.130, .02, .09), ball=p(.140, -.115, .032), toe=p(.146, -.180, .026))
        if sp == 'korrath' or sp in races.OWN: J.update(toe=p(.146, -.178, .024))
        if sp == 'vexari': J.update(elbow=p(.392, .035, 1.205), wrist=p(.572, -.012, .985), neck=p(0, .0, 1.490), head=p(0, -.085, 1.545), top=p(0, -.165, 1.715))      # long, heavy arms
        if sp == 'korrath': s.tail = [p(0, .07, .985), p(0, .22, .88), p(0, .42, .68), p(0, .63, .46), p(0, .85, .29), p(0, 1.06, .20)]
        s.arms = [('', 'shoulder', 'elbow', 'wrist')]+([('2', 'shoulder2', 'elbow2', 'wrist2')] if sp == 'orrun' else [])
        s.fing = {}
        for tag, _, e, w in s.arms:
            E, Wr = V(*J[e]), V(*J[w]); d = (Wr-E)/np.linalg.norm(Wr-E); fw = V(0, -1, 0); fw = fw-d*float(fw@d); fw /= np.linalg.norm(fw); n = np.cross(d, fw); n *= -1 if n[2] > 0 else 1      # n = palm normal
            q = s.S*(r_['hand'] if r_ else dict(human=1., korrath=1.20, orrun=1.34)[sp])*(.93 if f else 1); nf = 4 if sp == 'human' else 3; L = []
            s.fing['palm'+tag] = (Wr, d, fw, n, q)
            for i in range(nf):
                u = (i/(nf-1)-.5)*(-1); b = Wr+d*(.088-.010*abs(u)*1.4)*q+fw*u*.062*q; ln = (.078, .086, .080, .062)[i]*q if nf == 4 else (.080, .088, .074)[i]*q; dd = d+fw*u*.16+n*.10; dd /= np.linalg.norm(dd); m = b+dd*ln*.5; d2 = dd+n*.30; d2 /= np.linalg.norm(d2); L.append((b, m, m+d2*ln*.5))
            b = Wr+d*.028*q+fw*.026*q; dt = d*.62+fw*.70+n*.30; dt /= np.linalg.norm(dt); m = b+dt*.045*q; dt2 = dt+d*.45; dt2 /= np.linalg.norm(dt2); s.fing['f'+tag] = L; s.fing['t'+tag] = (b, m, m+dt2*.036*q)

def sculpt(s, h, bd=None):
    if s.sp != 'human': return beast.sculpt(s, h, bd)
    J, S, T, W, p, f = s.J, s.S, s.T, s.W, s.p, s.f; reach = max(J['wrist'][0], 0)+.24*S
    F = Field((-reach, -.36*S, -.012), (reach, (1.12 if s.sp == 'korrath' else .36)*S, 1.95*S if s.sp == 'human' else 2.02*S), h) if bd is None else Field(*bd, h); r = lambda x: x*S*T; ks = .035*S
    E = lambda x, y, z, a, b, c, k=ks, rot=(0, 0, 0), mode='add': F.ell(p(x, y, z), (a*S*W, b*S*T, c*S), k, rot, mode)
    # torso
    E(0, .012, 1.30, .150, .104*(.93 if f else 1), .20); E(0, .004, 1.10, .126*(.90 if f else 1), .088, .17); E(0, .012, .965, .152*(1.10 if f else 1), .102, .105)
    E(.078, .062, .925, .080*(1.06 if f else 1), .072, .086)
    if f: E(.066, -.070, 1.325, .064, .055, .060, .03*S)
    else: E(.074, -.066, 1.360, .080, .044, .060, .022*S)
    E(.112, .035, 1.27, .050, .068, .135); E(.06, .078, 1.37, .062, .036, .10); F.cap(p(0, .040, 1.56), p(.150, .022, 1.478), r(.036), r(.036), ks); F.cap(p(.020, -.052, 1.452), p(.160, -.005, 1.478), r(.013), r(.013), .02*S)
    if not f or s.sp != 'human':
        for i, z in enumerate((1.205, 1.145, 1.08)): E(.031, -.074+.004*i, z, .030, .014, .029, .018*S)
    # legs
    HP, K, A = J['hip'], J['knee'], J['ankle']; F.cap(HP, K, r(.082), r(.052), ks); L = lambda t, dx=0, dy=0: tuple(np.array(HP)*(1-t)+np.array(K)*t+np.array((dx*S, dy*S, 0)))
    F.cap(L(.12, .008, -.026), L(.72, 0, -.020), r(.056), r(.040), ks); F.cap(L(.72, .024, -.030), L(.90, .018, -.028), r(.026), r(.020), .02*S); F.cap(L(.75, -.026, -.026), L(.93, -.022, -.024), r(.026), r(.020), .02*S); F.cap(L(.1, 0, .034), L(.85, 0, .018), r(.052), r(.034), ks)
    F.ell((K[0], K[1]-.040*S, K[2]+.005*S), (r(.027), r(.020), .032*S), .018*S); F.cap(K, A, r(.047), r(.031), ks); C = lambda t, dx=0, dy=0: tuple(np.array(K)*(1-t)+np.array(A)*t+np.array((dx*S, dy*S, 0)))
    F.ell(C(.28, .016, .030), (r(.032), r(.036), .095*S), .02*S); F.ell(C(.30, -.018, .030), (r(.031), r(.036), .10*S), .02*S); F.cap(C(.08, 0, -.030), C(.85, 0, -.018), r(.018), r(.014), .025*S); F.cap(C(.7, 0, .022), (A[0], A[1]+.030*S, .045*S), r(.014), r(.014), .02*S)
    for q in (1, -1): F.ell((A[0]+q*.030*S*T, A[1], A[2]+.002*S), r(.013), .015*S, mir=True) if 0 else None
    B, TO = J['ball'], J['toe']; F.cap((A[0], A[1]+.030*S, .036*S), (B[0], B[1], .032*S), r(.034), r(.033), .03*S); F.cap((A[0], A[1]-.005*S, .080*S), (B[0]-.006*S, B[1]+.01*S, .036*S), r(.030), r(.026), .03*S)
    nt = 5 if s.sp == 'human' else 3
    for i in range(nt):
        u = i/(nt-1)-.5; x = B[0]+u*.074*S*T; y1 = TO[1]+(.030*(i/(nt-1))**1.5*S if nt == 5 else .012*abs(u)*S); rr = (.0135 if i == 0 else .0100)*S if nt == 5 else .0185*S
        F.cap((x*.97, B[1]+.01*S, .024*S), (x, y1, .014*S), rr*1.15, rr, .010*S)
        if nt == 3: F.cap((x, y1-.006*S, .018*S), (x, y1-.045*S, .006*S), .0095*S, .002*S, .004*S)
    # arms
    for tag, a, b, c in s.arms:
        q = 1. if tag == '' else .88; SH, EL, WR = (np.array(J[k]) for k in (a, b, c)); U = lambda t, dy=0, dz=0: tuple(SH*(1-t)+EL*t+np.array((0, dy*S, dz*S))); G = lambda t, dy=0, dz=0: tuple(EL*(1-t)+WR*t+np.array((0, dy*S, dz*S)))
        R_ = lambda x: r(x)*q; F.cap(tuple(SH), tuple(EL), R_(.045), R_(.035), ks); ax = (SH-EL)/np.linalg.norm(SH-EL); F.cap(U(-.02, 0, .004), U(.30, -.004, .010), R_(.055), R_(.034), .03*S); F.cap(U(.32, -.022, -.002), U(.72, -.018), R_(.036), R_(.028), .02*S); F.cap(U(.25, .024, -.004), U(.75, .016), R_(.036), R_(.026), .02*S)
        F.cap(U(.0, .0, -.045), tuple(np.array(p(.10, .02, 1.36 if tag == '' else 1.16))), R_(.034), R_(.05), .04*S); F.cap(tuple(EL), tuple(WR), R_(.034), R_(.024), ks); F.cap(G(.05, -.012, .006), G(.45, -.004, .006), R_(.030), R_(.024), .025*S); F.cap(G(.05, .014, -.004), G(.5, .008), R_(.028), R_(.022), .025*S); F.ell(U(1, .024, -.002), R_(.018), .02*S)
        Wr, d, fw, n, g = s.fing['palm'+tag]; g = g*(1 if s.sp == 'human' else 1.05); nf = len(s.fing['f'+tag]); fr = (.0092 if nf == 4 else .0135)*g*(.92 if f else 1)
        for i, (b0, m0, e0) in enumerate(s.fing['f'+tag]):
            F.cap(tuple(Wr+d*.012*g+fw*(b0-Wr)@fw*.62*g/g*0+(b0-Wr-d*float((b0-Wr)@d))*.55), tuple(b0), .0165*g, fr*1.25, .016*g, .80, tuple(n)); F.cap(tuple(b0), tuple(m0), fr*1.12, fr, .006*g); F.cap(tuple(m0), tuple(e0), fr*1.03, fr*.80, .004*g)
            if s.sp != 'human': dd = (e0-m0)/np.linalg.norm(e0-m0); F.cap(tuple(e0+dd*.002), tuple(e0+dd*.030*g+n*.012*g), fr*.62, .0015, .004*g)
        b0, m0, e0 = s.fing['t'+tag]; F.cap(tuple(Wr+d*.012*g), tuple(b0), .017*g, fr*1.6, .016*g); F.cap(tuple(b0), tuple(m0), fr*1.5, fr*1.15, .010*g); F.cap(tuple(m0), tuple(e0), fr*1.18, fr*.9, .004*g)
        if s.sp != 'human': dd = (e0-m0)/np.linalg.norm(e0-m0); F.cap(tuple(e0), tuple(e0+dd*.026*g), fr*.62, .0015, .004*g)
    # neck
    nk = dict(human=.052, korrath=.062, orrun=.084)[s.sp]*(.84 if f else 1); F.cap(p(0, .030, 1.48), p(0, .012, 1.64), r(nk)*1.08, r(nk)*.96, ks, mir=False) if s.sp != 'orrun' else (F.cap(p(0, .036, 1.47), p(0, .036, 1.592), r(nk)*.98, r(nk)*.80, .05*S, mir=False), F.cap(p(.020, .050, 1.600), p(.130, .030, 1.475), r(.026), r(.034), .05*S)); F.cap(p(.050, .030, 1.620), p(.018, -.040, 1.465), r(.009), r(.011), .035*S)
    X_, Y_, Z_ = F.grid(); F.d = (F.d+.0052*S*np.exp(-(X_/(.015*S))**2)*np.clip((Z_-1.02*S)/(.08*S), 0, 1)*np.clip((1.47*S-Z_)/(.10*S), 0, 1)*np.clip((Y_-.02*S)/(.03*S), 0, 1)).astype('f')      # spinal furrow follows the back at an even depth
    H = F.like(); head(s, H); hk = (.026 if s.sp == 'orrun' else .020)*S
    if s.race in races.R: races.over_body(s, F)
    F.d = (lambda a, b: np.minimum(a, b)-(np.maximum(hk-np.abs(a-b), 0)/hk)**2*hk*.25)(F.d, H.d)
    if s.sp == 'korrath':
        t = s.tail; R2 = [.088, .072, .056, .040, .025, .008]
        for i in range(5): F.cap(t[i], t[i+1], r(R2[i]), r(R2[i+1]), .03*S, mir=False)
        for i in range(17):
            u = i/16*4.4; j = min(4, int(u)); c = np.array(t[j])*(1-u+j)+np.array(t[j+1])*(u-j); rr = r(R2[j]*(1-u+j)+R2[j+1]*(u-j)); F.cap(tuple(c+np.array((0, .15*rr, rr*.85))), tuple(c+np.array((0, .6*rr+.02*S, rr*1.0+.038*S*(1-u*.16)))), .011*S*(1-u*.12), .0015, .010*S, mir=False)
        for i in range(7, 8):      # spines only where clothes leave room: nape and tail
            z = 1.07+i*.062; y = (.095, .098, .105, .115, .118, .116, .10, .085)[i]; F.cap(p(0, y-.005, z), p(0, y+.040+.012*math.sin(i*.45), z+.028), .014*S, .002, .012*S, mir=False)
        for i in range(0): F.cap(p(.165+.012*i, .035, 1.492-.026*i), p(.190+.022*i, .070, 1.535-.030*i), .012*S, .002, .010*S)
    return F, H

def head(s, F):
    J, S = s.J, s.S; f = s.f; z0 = (1.690 if s.sp != 'vexari' else 1.588)*S; s.hy = 0. if s.sp != 'vexari' else -.140*S; q = S*dict(human=1., korrath=1.10, orrun=1.13, vexari=1.10, pyrran=1.04).get(s.sp, 1.)*(.955 if f else 1)
    P = lambda x, y, z: (x*q, y*q+s.hy, z0+z*q); E = lambda x, y, z, a, b, c, k=.02, rot=(0, 0, 0), mode='add': F.ell(P(x, y, z), (a*q, b*q, c*q), k*q, rot, mode); C = lambda a, b, ra, rb=None, k=.01, flat=1., mode='add', up=(0, 0, 1), mir=True: F.cap(P(*a), P(*b), ra*q, (ra if rb is None else rb)*q, k*q, flat, up, mode, mir)
    s.hc = z0; s.hq = q
    def eye(x, y, z, r, op=.40, tilt=6, lid=.0018):
        F.ell(P(x, y, z), r*q, .0008*q); s.eye = (P(x, y, z), r*q)
        L = F.like(); L.ell(P(x, y, z), (r+lid)*q, .0005*q); L.ell(P(x+.0015, y-r*1.1, z-.0006), (r*1.10*q, r*1.5*q, r*op*q), .0014*q, (0, -tilt, 0), 'sub'); k = .0045*q; a, b = F.d, L.d; F.d = np.minimum(a, b)-(np.maximum(k-np.abs(a-b), 0)/k)**2*k*.25
        F.ell(P(x+.0015, y-r*1.1, z-.0006), (r*1.04*q, r*1.5*q, r*op*.92*q), .0006*q, (0, -tilt, 0), 'sub'); F.ell(P(x, y, z), r*q, .0004*q)
    if s.sp in races.OWN: return races.head(s, F, P, E, C, eye)
    if s.sp in ('human', 'orrun') and not getattr(s, 'old_head', False):      # real anatomy; only what a person has not is sculpted
        F.d = np.minimum(F.d, anat.head_field(s, F)); s.eye = anat.eyeball(s)
        if s.race in races.R: races.extras(s, F)
        for c in s.eye2: F.ell(tuple(c), s.eye[1], .0004*q, mir=False)
        if s.sp == 'orrun':
            u = lambda x, y, z: ((x*q), (y*q)+s.eye[0][1], z*q+s.eye[0][2]); g = lambda a, b, ra, rb, k=.004, mode='add': F.cap(u(*a), u(*b), ra*q, rb*q, k*q, 1., (0, 0, 1), mode); tl = 1. if not s.f else .6
            s.tusk = (u(.0245, -.024, -.070), u(.0300, -.036, -.070+.030*tl)); g((.0245, -.016, -.078), (.0275, -.032, -.064), .0088, .0074, .005); g((.0275, -.032, -.064), (.0300, -.036, -.070+.034*tl), .0074, .0014, .002)
            s.horn = (u(.066, .062, .058), u(.090, .150, .054)); s.bones += [(u(.056, .046, .050), u(.080, .086, .066), .0195*q, .0165*q, 'horn'), (u(.080, .086, .066), u(.090, .140, .056), .0165*q, .0098*q, 'horn'), (u(.090, .140, .056), u(.084, .170, .036), .0098*q, .003*q, 'horn')]; g((.056, .046, .050), (.080, .086, .066), .0185, .0150, .014); g((.080, .086, .066), (.090, .140, .056), .0150, .0085, .003); g((.090, .140, .056), (.084, .170, .036), .0085, .0020, .002)
        return
    if s.sp == 'human':
        m = 0 if f else 1
        E(0, .014, .024, .0745, .094, .086); E(0, -.028, -.012, .0615, .062, .070, .02); E(0, -.034, -.056, .049+.004*m, .050, .040, .025)
        E(.030, -.046, -.040, .033, .036, .034, .02); E(0, -.056, -.050, .036, .036, .028, .015); E(0, -.074, -.086, .017+.007*m, .017, .015, .016); C((.054+.002*m, -.002, -.046), (.026+.003*m, -.066, -.082), .0115+.003*m, .0110+.003*m, .02)
        E(.041, -.062, -.014, .023, .021, .0135, .02); C((.008, -.0885, .0235), (.040, -.0745, .0255), .0072+.0022*m, .0058+.0016*m, .012); E(.0315, -.1000, .0050, .0200, .0150, .0110, .012, mode='sub')
        C((0, -.085, .020), (0, -.1055, -.0150), .0068, .0082, .010, mir=False); E(0, -.1080, -.0190, .0088+.001*m, .0092, .0078, .006); E(.0112, -.0975, -.0220, .0062+.0008*m, .0085, .0062, .005); E(.0056, -.1035, -.0275, .0036, .0055, .0028, .002, mode='sub')
        eye(.0312, -.0752, .0050, .0124, .46 if m else .52, 5, .0016); C((.0190, -.0850, .0125), (.0430, -.0745, .0122), .0022, .0018, .004)
        # mouth: two lips following the dental arch, parted by a crease
        up = [(0, -.0955, -.0462), (.0085, -.0950, -.0450), (.0165, -.0895, -.0478), (.0238, -.0815, -.0508)]; lo = [(0, -.0940, -.0565), (.0100, -.0922, -.0562), (.0175, -.0870, -.0545), (.0232, -.0815, -.0520)]; cr = [(0, -.1010, -.0512), (.0100, -.0985, -.0510), (.0180, -.0925, -.0514), (.0262, -.0830, -.0516)]
        lr = (.0046, .0048, .0036, .0020) if m else (.0052, .0054, .0040, .0020); l2 = (.0056, .0054, .0040, .0018) if m else (.0064, .0060, .0044, .0018)
        for a in range(3): C(up[a], up[a+1], lr[a], lr[a+1], .003); C(lo[a], lo[a+1], l2[a], l2[a+1], .003)
        for a in range(3): C(cr[a], cr[a+1], .0011, .0009, .0016, mode='sub')
        C((0, -.1010, -.0335), (0, -.0990, -.0415), .0022, .0026, .003, mode='sub', mir=False); C((.0170, -.0960, -.0240), (.0290, -.0860, -.0430), .0004, .0004, .008, mode='sub'); C((0, -.0960, -.0690), (.010, -.0930, -.0680), .0022, .0010, .006, mode='sub')
        E(.0750, .012, -.004, .0062, .0180, .0300, .006, (14, 0, 22)); E(.0805, .008, -.001, .0050, .0105, .0185, .004, (14, 0, 22), 'sub'); E(.0765, .003, -.027, .0052, .0072, .008, .004); C((.0790, .000, .006), (.0795, .018, .018), .0022, .0022, .003)
    elif s.sp == 'korrath': beast.korrath_head(s, F, P, E, C, eye)
    elif s.sp == 'korrath_old':
        E(0, .022, .020, .074, .098, .070, .02); E(0, -.050, -.020, .058, .085, .044, .03); C((0, -.05, -.008), (0, -.158, -.028), .046, .031, .03, .82, mir=False); C((.012, -.04, -.052), (.010, -.146, -.056), .034, .023, .02, .62); E(.056, .005, -.040, .028, .046, .034, .03)
        C((.030, -.020, .036), (.036, -.100, .022), .0135, .010, .012); C((.034, .000, .042), (.058, .085, .070), .0165, .0085, .012); C((.058, .085, .070), (.066, .150, .098), .0085, .0012, .004); C((.054, .010, .010), (.082, .090, .018), .013, .002, .010); C((.052, .000, -.035), (.080, .066, -.040), .012, .002, .010)
        C((0, .0, .086), (0, .035, .112), .010, .002, .010, mir=False); C((0, .050, .082), (0, .092, .110), .012, .002, .010, mir=False); C((0, -.066, .034), (0, -.094, .060), .0095, .0015, .008, mir=False); C((0, -.128, .002), (0, -.148, .020), .0080, .0012, .006, mir=False)
        E(.054, -.066, .012, .015, .020, .0115, .010, (0, 0, 40), 'sub'); eye(.0420, -.0600, .0115, .0135, .42, 14)
        C((0, -.198, -.040), (.024, -.186, -.0415), .0034, .0034, .002, mode='sub'); C((.024, -.186, -.0415), (.042, -.140, -.0425), .0036, .0036, .002, mode='sub'); C((.042, -.140, -.0425), (.062, -.050, -.036), .0036, .0026, .002, mode='sub'); E(.0125, -.1840, -.012, .0052, .0065, .0038, .004, (0, 0, 30), 'sub')
        for i in range(5): t = i/4; C((.022+.016*t, -.168+.075*t, -.036), (.0235+.017*t, -.172+.075*t, -.052-.002*(i % 2)*3), .0042, .0008, .001)
        for i in range(3): C((.030+.008*i, -.105+.036*i, -.066), (.036+.012*i, -.098+.040*i, -.092), .0075, .0012, .006)
    else:
        E(0, .018, .022, .082, .098, .080, .02); E(0, -.030, -.026, .070, .064, .066, .025); E(0, -.036, -.066, .066 if not f else .058, .062, .040, .025); C((.058, -.004, -.060), (.036, -.070, -.084), .022, .018, .02); E(0, -.080, -.086, .030, .020, .018, .018)
        C((0, -.090, .030), (.046, -.076, .034), .0165 if not f else .012, .0135 if not f else .010, .014); E(.050, -.066, -.016, .026, .022, .018, .02); E(.034, -.106, .006, .020, .020, .0115, .010, mode='sub'); eye(.0345, -.0780, .006, .0115, .40, 3)
        C((0, -.092, .016), (0, -.104, -.020), .015, .019, .012, .8, mir=False); E(.0165, -.103, -.024, .0100, .0110, .0080, .006); E(.0110, -.1120, -.0285, .0052, .0055, .0034, .003, mode='sub')
        C((0, -.0930, -.0520), (.034, -.0800, -.0560), .0070, .0040, .006); C((0, -.0960, -.0625), (.032, -.0820, -.0610), .0085, .0045, .006); C((0, -.108, -.0570), (.040, -.084, -.0585), .0018, .0012, .002, mode='sub')
        tl = 1. if not f else .62; C((.030, -.084, -.064), (.039, -.108, -.050+.004*tl), .0098, .0080, .003); C((.039, -.108, -.050), (.044, -.114, -.050+.040*tl), .0080, .0012, .002)
        E(.090, .018, -.002, .0075, .0240, .0400, .008, (24, 0, 34)); E(.098, .012, .000, .0060, .0140, .0260, .005, (24, 0, 34), 'sub'); C((.093, .032, .030), (.112, .052, .062), .0080, .0025, .010)
        C((.044, -.044, .066), (.062, -.040, .100), .0150, .0100, .010); C((.062, -.040, .100), (.078, -.020, .122), .0100, .0020, .004)

def hair(s, H):
    """Sculpted hair volume following the skull, returned as a field (or None)."""
    S, q, z0 = s.S, s.hq, s.hc; G = H.like(); P = lambda x, y, z: (x*q, y*q, z0+z*q); X, Y, Z = H.grid(); x, y, z = X/q, Y/q, (Z-z0)/q
    if s.sp == 'korrath': return None
    G.ell(P(0, .019, .030), ((.0815 if s.sp == 'human' else .089)*q, .101*q, (.092 if s.sp == 'human' else .086)*q), 0)
    line = np.maximum(-(z-(.050-.0*x)-.9*(y+.062)*-1*.0-np.where(y < -.02, .010, 0)), y*0-1)       # placeholder keeps shape
    front = (y+.055)*-.9-(z-.062)*.75; side = -(z+.012)-(y-.0)*1.1; cut = np.maximum(np.minimum(front, 9), np.minimum(side, 9)); a = np.arctan2(x, y+.02); st = .0012*np.sin(a*46+z*60+3*np.sin(z*40))+.0010*np.sin(a*83-z*90)
    k = .010; d = np.maximum(G.d+st*S, cut*q*.8); G.d = np.where(np.isfinite(d), d, .5).astype('f')
    if s.sp == 'human' and s.f:
        G.ell(P(0, .112, .050), (.034*q, .031*q, .033*q), .010*q); [G.cap(P(.020*u, .125, .035), P(.030*u, .135, -.075-.01*abs(u)), .012*q, .004*q, .008*q, mir=False) for u in (-1, 0, 1)]
    if s.sp == 'human' and not s.f: G.ell(P(.0, -.050, .088), (.048*q, .040*q, .017*q), .012*q, (14, 0, 0)); 
    if s.sp == 'orrun':
        for i in range(7):
            a = (i-3)/3; b0 = P(.070*a, .085-.03*abs(a), .02); b1 = P(.095*a, .150-.05*abs(a), -.10); b2 = P(.085*a, .160-.04*abs(a), -.24)
            for A, B_ in ((b0, b1), (b1, b2)):
                for t in range(6): c = np.array(A)*(1-t/6)+np.array(B_)*t/6; G.ell(tuple(c), (.0155*q, .0155*q, .019*q), .006*q, mir=False)
            G.box(b2, (.030*q, .030*q, .022*q), .004*q, mir=False)
        if not s.f:
            for x0 in (-.026, 0, .026):
                for t in range(8): G.ell(P(x0*(1-.4*t/8), -.090-.012*math.sin(t*.4), -.098-.018*t), (.0125*q*(1-.05*t), .0115*q, .0135*q), .005*q, mir=False)
            G.ell(P(0, -.070, -.088), (.050*q, .030*q, .022*q), .012*q)
    # stay outside the skin
    return G

# ------------------------------------------------------------------ paint
SK = dict(human=((.47, .275, .195), (.30, .12, .075)), korrath=((.235, .150, .075), (.42, .30, .165)), orrun=((.112, .100, .092), (.185, .150, .125)))
def paint_body(s, P, N):
    if s.sp in races.OWN: return races.paint(s, P, N)
    J, S, q, z0 = s.J, s.S, s.hq, s.hc; n = len(P); a, b = (np.array(c, 'f') for c in (races.SKIN.get(s.race) or SK[s.sp])); hum_ = s.race == 'human'
    if s.f and s.race not in races.R: a = a*np.array({'human': (.80, .74, .70), 'korrath': (1.05, .85, .72), 'orrun': (1.25, 1.08, .95)}[s.sp], 'f')
    col = np.tile(a, (n, 1)); ro = np.full(n, .52, 'f'); me = np.zeros(n, 'f'); em = np.zeros((n, 3), 'f'); msk = np.ones(n, 'f'); ax = np.abs(P[:, 0]); hx, hy, hz = ax/q, P[:, 1]/q, (P[:, 2]-z0)/q; hd = hz > -.115
    def mix(w, c, r=None): 
        nonlocal col, ro; w = np.clip(w, 0, 1)[:, None]; col = col*(1-w)+np.array(c, 'f')*w
        if r is not None: ro = ro*(1-w[:, 0])+r*w[:, 0]
    col *= (1+.10*nz(P, 14/S, 3)+.07*nz(P, 45/S, 9))[:, None]; dk = a*.55
    if hasattr(s, 'skin_src'):       # the photograph gives pores, lips and flush; the species gives the tint
        ph = np.where(hz > -.17)[0]; c, ds = anat.photo(s, P[ph], 'u_skin_f_a.png' if s.f and s.sp == 'human' else 'u_skin_m_a.png'); c = c[:, :3]; k = (np.clip(1-ds/.012, 0, 1)*sm(P[ph, 2], 1.525*S, 1.56*S))[:, None]; mean = np.median(c[ds < .004], 0); d_ = np.clip(c/mean, .15, 1.6)**(1.35 if s.sp == 'human' else 1.0)
        col[ph] = col[ph]*(1-k)+a*d_*k; al = anat.brows(s, P[ph]); s.bald = locks.scalp(s, P)
        if s.sp == 'human' and s.race != 'thalassi':
            hc = np.array(locks.styles(s)['col']); w_ = np.zeros(n, 'f'); w_[ph] = al; mix(w_*.92, hc*(.8 if hum_ else .7), .7); kp = np.array([bool(locks.styles(s)['keep'](*v)) for v in np.c_[P[:, 0]/q, P[:, 1]/q, (P[:, 2]-s.eye[0][2])/q]]) if s.sp == 'human' else 0; kp = kp*(s.race != 'grumdar' or s.f); s.bald = s.bald*(1 if hum_ else kp); mix(s.bald*(.80+.20*nz(P, 700)), hc*1.15, .75); mix(s.bald*kp*.9, hc*.75, .7)
            if not s.f and s.race != 'aelun': e_ = s.eye[0][2]; zz = (P[:, 2]-e_)/q; yy = (P[:, 1]-s.eye[0][1])/q; mix(.42*sm(-zz, .045, .066)*sm(-zz, .125, .108)*sm(.075-yy, 0, .03)*hd*(.7+.3*nz(P, 850)), hc*1.4, .7)
    if s.sp == 'human' and not hasattr(s, 'skin_src'):
        for k in ('knee', 'elbow'): mix(.35*np.exp(-(np.linalg.norm(np.abs(P)*[1, 0, 0]+P*[0, 1, 1]-np.array(J[k]), axis=1)/(.05*S))**2), a*np.array((1.0, .72, .66)))
        red = a*np.array((1.12, .66, .60)); mix(hd*.22*np.exp(-((hx-.040)**2+(hy+.075)**2+(hz+.022)**2)/.0005), red); mix(hd*.28*np.exp(-((hx)**2+(hy+.112)**2+(hz+.02)**2)/.00022), red); mix(hd*.4*sm(hx, .0755, .080)*(np.abs(hz) < .036)*(np.abs(hy-.01) < .026), red)
        lip = np.exp(-((hx/.0225)**6+((hz+.0512+.0010)/(.0098*np.sqrt(np.clip(1-(hx/.0265)**2, .05, 1))))**6))*(hy < -.068); mix(lip*.62, a*np.array((.95, .50, .48)), .38)
        mix(hd*np.exp(-(((hx-.029)/.0175)**4+((hz-.0255+.9*np.maximum(0, hx-.036)**1.0*.35)/(.0042 if not s.f else .0026))**4))*(hy < -.05)*(.75+.25*np.sin((hx*1.0+hz*.6)*2600)), (.035, .022, .014), .7)
        if not s.f: mix(.60*sm(-hz, .022, .050)*sm(-hy, -.01, .03)*hd*(1-lip)*(.75+.25*nz(P, 900)), (.10, .075, .06), .7)
    if s.sp == 'korrath':
        belly = sm(-N[:, 1], .15, .75)*(ax < .115*S*s.W)*(P[:, 2] > .86*S)*sm(1.60*S-P[:, 2], 0, .10*S); mix(belly*.9, b); mix(.8*sm(-hz, .035, .055)*hd*(hy < .02), b); back = sm(N[:, 1]*.7+N[:, 2]*.6, .15, .8); mix(.50*sm(nz(P, 20/S, 6)+.45*nz(P, 55/S, 1), .15, .75), dk*np.array((.80, .70, .66))); mix(back*.62, dk*np.array((.75, .62, .55))); mix(.55*back*(np.sin(P[:, 2]*34/S+P[:, 1]*18/S+2*nz(P, 8, 2)) > .35), (.055, .028, .016)); mix(.55*hd*sm(hz, .015, .05)*(.75+.25*nz(P, 60/S)), (.19, .050, .028)); mix(.9*hd*(hy < -.045)*sm(.0052-np.abs(hz+.0405-.044*(hy+.050)), 0, .002), (.085, .018, .016), .4); mix(.55*hd*np.exp(-((hx-.044)**2+(hy+.062)**2+(hz-.011)**2)/.00055), (.050, .026, .018))
        msk = 1-.75*belly
    if s.sp == 'orrun':
        mix(.55*sm(-N[:, 1], .1, .8)*(ax < .13*S*s.W)*(P[:, 2] < 1.5*S), b*.92); w = nz(P, 5/S, 5); mix(.45*sm(w, .25, .7), dk); g1 = np.clip((1-np.abs(nz(P, 15/S, 4))-.86)/.14, 0, 1); mix(.55*g1*(~hd), (.030, .024, .020)); mix(.40*sm(nz(P, 23/S, 9)+.4*nz(P, 60/S, 2), .1, .8)*(~hd), (.200, .160, .125)); a_, b_ = np.array(J['shoulder']), np.array(J['elbow']); u_ = (b_-a_)/np.linalg.norm(b_-a_); t_ = (np.c_[ax, P[:, 1:]]-a_)@u_/np.linalg.norm(b_-a_); st = sum(((np.abs(t_-c_-.02*nz(P, 40/S, 3)) < w_) for c_, w_ in ((.56, .045), (.70, .020))))*(P[:, 2] > 1.15*S)*(ax > .24*S)*(~hd); mix(.85*st*(.72+.28*nz(P, 120/S, 2)), (.30, .018, .012))       # brushed war paint round the upper arms
        e_ = np.array(s.eye[0]); ex, ey, ez = P[:, 0]/q, (P[:, 1]-e_[1])/q, (P[:, 2]-e_[2])/q; br = .0035*nz(P, 90/S, 4)+.0025*nz(P, 260/S, 8); face_ = hd*(ey < .035); red_ = (.30, .018, .012); dry = .72+.28*nz(P, 330/S, 2)     # war paint, brushed on by hand
        mix(face_*dry*sm(.0125+br-np.abs(ex-.030-.10*ez), 0, .0025)*(ez > -.058)*(ez < .075+br*3), red_, .6); mix(face_*dry*sm(.0065+br-np.abs(ex+.002-.05*ez), 0, .002)*(ez > .012)*(ez < .085), red_, .6); mix(face_*dry*sm(.0055+br-np.abs(ez+.030-.25*ex), 0, .002)*(ex < -.022)*(ex > -.062), red_, .6)
    if s.sp == 'human':       # lash line
        ec, er = s.eye; Q = np.c_[ax, P[:, 1:]]-np.array(ec, 'f'); d = np.linalg.norm(Q, axis=1)/er; mix((d > 1.035)*(d < 1.22)*(Q[:, 1] < -.3*er)*np.exp(-((Q[:, 2]/er-(.50 if s.f else .46))/.16)**2)*(.9 if s.f else .6), (.02, .012, .009), .6); mix((d < 1.7)*(d > 1.035)*.25, a*.55)
    # horn / claw / teeth
    if s.sp != 'human':
        for tag, *_ in s.arms:
            for (b0, m0, e0) in s.fing['f'+tag]+[s.fing['t'+tag]]: d = np.linalg.norm(np.abs(P)*[1, 0, 0]+P*[0, 1, 1]-(e0+(e0-m0)*.55), axis=1); mix(1-sm(d, .016*S, .021*S), (.055, .042, .035), .3)
        mix((P[:, 2] < .034*S)*(P[:, 1] < J['toe'][1]-.004*S)*1., (.055, .042, .035), .3)
    bn = np.array((.62, .52, .36)); bw = np.zeros(n)
    if s.bones:
        Q_ = np.c_[ax, P[:, 1:]]
        for a_, b_, ra, rb, kd_ in s.bones:
            lo_, hi_ = np.minimum(a_, b_)-ra*1.6, np.maximum(a_, b_)+ra*1.6; i_ = np.where(((Q_ > lo_) & (Q_ < hi_)).all(1))[0]
            if not len(i_): continue
            d_, t_ = segd(Q_[i_], a_, b_); k_ = np.zeros(n); k_[i_] = (1-sm(d_-(ra*(1-t_)+rb*t_), .0004, .0022*S))*sm(t_, .0, .12); tt_ = np.zeros(n); tt_[i_] = t_; mix(k_, np.array({'claw': (.050, .038, .030), 'tooth': (.70, .62, .46), 'spine': (.30, .235, .150), 'horn': (.21, .165, .110)}[kd_])*np.ones(3), .32); mix(k_*tt_*(.55 if kd_ in ('horn', 'spine') else 0), (.055, .040, .030)); bw = np.maximum(bw, k_)
    if s.sp == 'korrath_old': spk = sm(np.where(P[:, 2] > 1.05*S, P[:, 1]-.135*S, -1), 0, .012*S)*(ax < .02*S)*(~hd); mix(spk, bn*.62, .4); hn = hd*(((hx > .040)*(hy > .075)*(hz > .058)) | ((hx < .012)*(hz > .092)) | ((hx > .072)*(hy > .055))); mix(hn*1., bn*.60, .4); mix(1.*hd*(hz < -.0375)*(hz > -.060)*(hx > .021)*(hy < -.085)*(np.abs(N[:, 2]) < .8)*(np.sin((hy+.168)/.075*4*2*np.pi*.25+1.57) > .55)*0, bn)
    if s.sp == 'orrun': d1, t1 = segd(np.c_[ax, P[:, 1:]], *s.tusk); mix(1-sm(d1, .0082*q, .0100*q), bn*(.62+.38*t1[:, None]), .32); d2, t2_ = segd(np.c_[ax, P[:, 1:]], *s.horn); mix(1-sm(d2, .0130*q, .0165*q), bn*(.30+.55*t2_[:, None]), .42)
    # eyes
    ec, er = s.eye; Q = np.c_[ax, P[:, 1:]]-np.array(ec, 'f'); d = np.linalg.norm(Q, axis=1); on = d < er*1.035; look = np.array((.12 if s.sp != 'korrath' else .55, -1, -.02)); look /= np.linalg.norm(look); c = np.where(on, (Q@look)/np.maximum(d, 1e-6), -1); mix(on*1., (.50, .44, .40) if s.sp == 'human' else (.10, .06, .03) if s.sp == 'korrath' else (.34, .24, .16), .10); ic = {'human': (.07, .16, .20) if not s.f else (.12, .07, .025), 'korrath': (.95, .42, .04), 'orrun': (.75, .50, .10)}[s.sp]; ic = races.EYE.get(s.race, ic)
    ca = {'human': .865, 'korrath': .70, 'orrun': .86}[s.sp]; mix((c > ca)*1., ic, .06); mix((c > ca)*(c < ca+.035)*.8, np.array(ic)*.2); pup = (c > .972) if s.sp != 'korrath' else ((np.abs(Q@np.cross(look, (0, 0, 1))) < er*.13)*(c > ca+.05)); mix(pup*1., (.004, .004, .004), .05)
    if s.sp == 'korrath': em[(c > ca) & ~pup] = np.array(ic)*.35
    msk = msk*(1-bw*.9)
    if s.sp == 'orrun': msk = msk*sm(d1, .009*q, .012*q)*sm(d2, .013*q, .019*q)
    msk = np.where(on, 0, msk)
    # undergarments (painted band, slightly raised in the sculpt)
    u = under(s, P); mix(u, (.055, .058, .065), .85); msk = msk*(1-u); mix(u*(under(s, P, .012) < .5), (.16, .13, .09), .8)
    return races.tint(s, P, N, (col, ro, me, em, msk)) if s.race in races.R else (col, ro, me, em, msk)
def under(s, P, inset=0.):
    S = s.S; ax = np.abs(P[..., 0]); z = P[..., 2]/S; i = inset; u = (P[..., 1] < (.125 if s.sp == 'korrath' else .22)*S*s.T)*(z < 1.015-i)*(z > .80+i+.25*np.maximum(0, .10-ax/S/s.W)*0)*(ax < .215*S*s.W); 
    if s.f: u = u | ((z > 1.245+i)*(z < 1.395-i)*(ax < .172*S*s.W)); 
    return u.astype('f')

def cmat(name, kind):
    """Material driven by painted vertex attributes + procedural micro detail."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = NT(m.node_tree); N.n.clear(); at = lambda n: N.node('ShaderNodeAttribute', attribute_name=n)
    pos = N.node('ShaderNodeNewGeometry').outputs['Position']; col = at('col').outputs['Color']; o = N.node('ShaderNodeSeparateXYZ', {0: at('orm').outputs['Vector']}); ro, me, msk = o.outputs[0], o.outputs[1], o.outputs[2]
    n1 = N.noise(pos, 260, 6, .65); n2 = N.noise(pos, 28, 8, .62); v = N.add(N.mul(N.math('SUBTRACT', n1, .5), .25), N.add(N.mul(N.math('SUBTRACT', n2, .5), .45), 1.)); 
    if kind == 'scales':
        vs = 135; e = N.voro(pos, vs, 'DISTANCE_TO_EDGE', .45).outputs[0]; dome = N.ramp(N.voro(pos, vs, 'F1', .45).outputs[0], .75, .05); g = N.mixf(msk, N.mul(N.ramp(n1, .3, .7), .25), N.add(N.mul(dome, .75), N.mul(N.ramp(e, 0, .09), .45))); h = g; v = N.mul(v, N.mixf(msk, 1., N.mul(N.ramp(e, 0, .07, .62, 1.04), N.ramp(N.noise(pos, 62, 3, .5), .35, .65, .82, 1.16)))); st, ds = .50, .0024
    elif kind == 'hide': e = N.voro(pos, 330, 'DISTANCE_TO_EDGE').outputs[0]; wr = N.noise(N.scale(pos, (45, 45, 150)), 1., 5, .6, .5); h = N.add(N.mul(N.mul(N.ramp(e, 0, .2), .30), msk), N.add(N.mul(n1, .45), N.mul(wr, .35))); st, ds = .30, .0018
    elif kind == 'lock': lc = at('lc').outputs['Vector']; g = N.noise(N.scale(lc, (5., 1.4, .35)), 1., 5, .62, .2); h = N.add(N.mul(g, 1.), N.mul(N.noise(N.scale(lc, (15., 3., .5)), 1., 3, .5), .5)); v = N.mul(v, N.ramp(g, .30, .70, .50, 1.45)); st, ds = .60, .0016
    elif kind == 'hair': g = N.noise(N.scale(pos, (420, 420, 40)), 1., 5, .6, .3); h = N.add(N.mul(g, .9), N.mul(n2, .2)); v = N.mul(v, N.ramp(g, .3, .7, .62, 1.25)); st, ds = .5, .002
    elif kind == 'chitin': e = N.voro(pos, 210, 'DISTANCE_TO_EDGE').outputs[0]; h = N.add(N.mul(N.mul(N.ramp(e, 0, .12), .18), msk), N.add(N.mul(n1, .35), N.mul(n2, .8))); v = N.mul(v, N.ramp(n1, .3, .7, .80, 1.18)); st, ds = .40, .0022
    elif kind == 'rock': e = N.voro(pos, 52, 'DISTANCE_TO_EDGE').outputs[0]; h = N.add(N.mul(N.mul(N.ramp(e, 0, .06), .35), msk), N.add(N.mul(n1, .45), N.mul(n2, 1.1))); v = N.mul(v, N.ramp(n1, .3, .7, .72, 1.25)); st, ds = .75, .0055
    elif kind == 'skin': e = N.voro(pos, 480, 'DISTANCE_TO_EDGE').outputs[0]; h = N.add(N.mul(N.ramp(e, 0, .2), .3), N.mul(n1, .6)); st, ds = .18, .0012
    elif kind == 'cloth':
        w1 = N.node('ShaderNodeTexWave', {'Vector': pos, 'Scale': 110, 'Distortion': .5, 'Detail': 1}, bands_direction='Z').outputs[1]; w2 = N.node('ShaderNodeTexWave', {'Vector': pos, 'Scale': 110, 'Distortion': .5, 'Detail': 1}, bands_direction='X').outputs[1]; h = N.add(N.mul(N.math('MAXIMUM', w1, w2), .4), N.mul(n2, .7)); st, ds = .35, .002
    elif kind == 'fungus':  # felt, fibres and fine pores
        fb = N.noise(N.scale(pos, (90, 90, 26)), 3., 7, .7, .4); e = N.voro(pos, 330, 'DISTANCE_TO_EDGE').outputs[0]; h = N.add(N.mul(fb, .7), N.mul(N.ramp(e, 0, .25), .35)); v = N.mul(v, N.ramp(fb, .32, .66, .62, 1.22)); st, ds = .55, .0022
    elif kind == 'scrap':   # salvage: msk is the amount of rust, 0 = leather and undersuit
        col, ro, me, h = rust_nodes(N, pos, msk, col, ro, me, N.add(N.mul(n1, .3), N.mul(n2, .3)), .8); st, ds = .6, .0040
        gN = N.node('ShaderNodeNewGeometry').outputs['Normal']; bv = N.node('ShaderNodeBevel', {'Radius': .005}, samples=6).outputs[0]; dt = N.node('ShaderNodeVectorMath', {0: bv, 1: gN}, operation='DOT_PRODUCT').outputs['Value']
        ed = N.mul(N.mul(N.ramp(dt, .97, .86), N.ramp(msk, .02, .06)), N.ramp(N.noise(pos, 30, 9, .72), .50, .62)); ed = N.mul(ed, .6); col = N.mix(ed, col, (.40, .36, .33)); me = N.mixf(ed, me, 1.); ro = N.mixf(ed, ro, .42)
    else:   # armour: painted metal/composite with worn edges
        h = N.add(N.mul(n1, .3), N.mul(n2, .2)); st, ds = .15, .0015
        gN = N.node('ShaderNodeNewGeometry').outputs['Normal']; bv = N.node('ShaderNodeBevel', {'Radius': .005}, samples=6).outputs[0]; dt = N.node('ShaderNodeVectorMath', {0: bv, 1: gN}, operation='DOT_PRODUCT').outputs['Value']; cav = N.node('ShaderNodeAmbientOcclusion', {'Distance': .012}, samples=6).outputs['AO']
        ed = N.mul(N.mul(N.ramp(dt, .985, .87), N.ramp(cav, .55, .85)), N.mul(N.ramp(N.noise(pos, 24, 9, .72), .42, .60), msk)); col = N.mix(ed, col, (.55, .56, .58)); me = N.mixf(ed, me, 1.); ro = N.mixf(ed, ro, .38)
    col = N.mix(1., col, N.node('ShaderNodeCombineColor', {0: v, 1: v, 2: v}).outputs[0], 'MULTIPLY')
    if kind not in ('skin', 'scales', 'hair', 'hide', 'chitin', 'rock'):
        ao = N.node('ShaderNodeAmbientOcclusion', {'Distance': .035}, samples=8).outputs['AO']; df = N.mul(N.ramp(N.add(ao, N.mul(N.math('SUBTRACT', n2, .5), .6)), .85, .35), .6); col = N.mix(df, col, (.085, .058, .036)); ro = N.mixf(df, ro, .92); me = N.mixf(df, me, 0.)
    ro = N.add(ro, N.mul(N.math('SUBTRACT', n2, .5), .25)); es = at('emi').outputs['Color']; sw = N.mix(0.0, es, es); sw.node.name = 'EMITSRC'
    bs = N.node('ShaderNodeBsdfPrincipled', {'Base Color': col, 'Roughness': ro, 'Metallic': me, 'Normal': N.node('ShaderNodeBump', {'Strength': st, 'Distance': ds, 'Height': h}).outputs[0], 'Emission Color': es, 'Emission Strength': 3.})
    bs.name = 'BSDF'; N.node('ShaderNodeOutputMaterial', {0: bs.outputs[0]}).name = 'OUT'; return m
def setattrs(o, col, ro, me, em, msk):
    n = len(o.data.vertices); a = o.data.attributes; a.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[col, np.ones(n)].astype('f').ravel()); a.new('orm', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.c_[ro, me, msk].astype('f').ravel()); a.new('emi', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[em, np.ones(n)].astype('f').ravel())

# ------------------------------------------------------------------ rig
def bones(s):
    if hasattr(s, 'bl'): return s.bl
    J = s.J; L = [('hips', None, J['pelvis'], J['waist'], .11), ('spine', 'hips', J['waist'], J['chest'], .11), ('chest', 'spine', J['chest'], J['neck'], .12), ('neck', 'chest', J['neck'], J['head'], .055), ('head', 'neck', J['head'], J['top'], .085)]
    for q, sd in ((1, 'L'), (-1, 'R')):
        m = lambda v: tuple(np.array(v)*np.array((q, 1, 1))); L += [(f'thigh.{sd}', 'hips', m(J['hip']), m(J['knee']), .075), (f'shin.{sd}', f'thigh.{sd}', m(J['knee']), m(J['ankle']), .048), (f'foot.{sd}', f'shin.{sd}', m(J['ankle']), m(J['ball']), .038), (f'toes.{sd}', f'foot.{sd}', m(J['ball']), m(J['toe']), .03)]
        for tag, a, b, c in s.arms:
            cl = 'clav'+tag; W, d, fw, n, g = s.fing['palm'+tag]; L += [(f'shoulder{tag}.{sd}', 'chest', m(J[cl]), m(J[a]), .055), (f'upper_arm{tag}.{sd}', f'shoulder{tag}.{sd}', m(J[a]), m(J[b]), .046), (f'forearm{tag}.{sd}', f'upper_arm{tag}.{sd}', m(J[b]), m(J[c]), .034), (f'hand{tag}.{sd}', f'forearm{tag}.{sd}', m(J[c]), m(W+d*.085*g), .030)]
            for i, (b0, m0, e0) in enumerate(s.fing['f'+tag]+[s.fing['t'+tag]]): nm = 'thumb' if i == len(s.fing['f'+tag]) else ('index', 'middle', 'ring', 'pinky')[i]; L += [(f'{nm}1{tag}.{sd}', f'hand{tag}.{sd}', m(b0), m(m0), .011), (f'{nm}2{tag}.{sd}', f'{nm}1{tag}.{sd}', m(m0), m(e0), .010)]
    if s.sp == 'vexari': BR = dict(chest=.150, spine=.125, hips=.125, upper_arm=.046, forearm=.047, hand=.036, thigh=.064, shin=.064, foot=.048); L = [(n, p_, a, b, BR.get(n.split('.')[0], r)) for n, p_, a, b, r in L]      # forearms and shins as thick as the limb above: the joint must stay at the joint
    if s.sp == 'korrath': L += [(f'tail{i+1}', 'hips' if i == 0 else f'tail{i}', s.tail[i], s.tail[i+1], (.08, .064, .048, .032, .018)[i]) for i in range(5)]
    return L
def rig(s):
    ar = bpy.data.armatures.new(s.name+'_rig'); o = bpy.data.objects.new(s.name+'_rig', ar); bpy.context.scene.collection.objects.link(o); sel([o]); bpy.ops.object.mode_set(mode='EDIT')
    for n, pa, a, b, r in bones(s):
        e = ar.edit_bones.new(n); e.head, e.tail = a, b; e.roll = 0
        if pa: e.parent = ar.edit_bones[pa]; e.use_connect = (e.head-e.parent.tail).length < 1e-4
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def skin(s, o, arm, only=None, on=None):
    P = verts(o)
    if on is not None:      # cloth moves with the skin right under it: take the weights of the nearest body point, so the body never cuts through
        from mathutils.bvhtree import BVHTree
        me = on.data; me.calc_loop_triangles(); bv = BVHTree.FromPolygons(verts(on).tolist(), [tuple(t.vertices) for t in me.loop_triangles]); P = np.array([(bv.find_nearest(Vector(p))[0] or p) for p in P.tolist()], 'f')
    BL = bones(s); D = np.stack([segd(P, a, b)[0]/(r*s.S*s.T) for _, _, a, b, r in BL], 1); nm = [b[0] for b in BL]
    side = np.array([1 if n.endswith('.L') else -1 if n.endswith('.R') else 0 for n in nm]); 
    for i, q in enumerate(side):
        if q: D[:, i] += np.where(P[:, 0]*q < -.004, 6, 0)
    if only: D[:, [i for i, n in enumerate(nm) if n.split('.')[0] not in only]] = 99
    # arms must not grab the torso and vice versa
    W = 1/np.maximum(D, .25)**7; idx = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, idx, 1); w[w < w[:, :1]*.02] = 0; w /= w.sum(1, keepdims=True)
    vg = [o.vertex_groups.new(name=n) for n in nm]
    for k in range(4):
        for g in range(len(nm)):
            sel_ = np.where((idx[:, k] == g) & (w[:, k] > 0))[0]
            if len(sel_):
                qv = np.round(w[sel_, k]*64)/64
                for val in np.unique(qv): 
                    if val > 0: vg[g].add(sel_[qv == val].tolist(), float(val), 'REPLACE')
    used = {int(g) for k in range(4) for g in np.unique(idx[:, k][w[:, k] > 0])}
    o.parent = arm; md = o.modifiers.new('Armature', 'ARMATURE'); md.object = arm

def rigid(o, hard, s=None, seg=None):
    """Metal and bone do not bend: every connected plate takes one shared set of weights, so it swings as a solid piece on its joint."""
    me = o.data; n = len(me.vertices); E = np.empty(len(me.edges)*2, 'i4'); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); E = E[hard[E[:, 0]] & hard[E[:, 1]]]; L = np.arange(n)
    if s is not None:     # plates may touch at a joint, but never count as one piece across it: the cop stays with the upper part, vambrace and greave go with the lower one
        P = verts(o); P[:, 0] = np.abs(P[:, 0]); lab = np.zeros(n, int); J = {k: np.array(v, 'f') for k, v in s.J.items()}
        for i, (a, b, c_, q, lim) in enumerate([(a, b, w_, .14, .17) for _, a, b, w_ in s.arms]+[('hip', 'knee', 'ankle', .15, .19)]):
            d0, _ = segd(P, J[a], J[b]); d1, _ = segd(P, J[b], J[c_]); l = np.linalg.norm(J[c_]-J[b]); u = (J[c_]-J[b])/l; t = (P-J[b])@u/l; far = np.minimum(d0, d1) > lim*s.S*max(1., s.T); lab[(~far) & (d0 <= d1)] = 10*i+1; lab[(~far) & (t > q) & (d1 <= d0*1.6)] = 10*i+2; lab[(~far) & (t > .97) & (d1 <= d0)] = 10*i+3
        if seg is not None: lab = seg
        E = E[lab[E[:, 0]] == lab[E[:, 1]]]
    while True:
        m = np.minimum(L[E[:, 0]], L[E[:, 1]]); M = L.copy(); np.minimum.at(M, E[:, 0], m); np.minimum.at(M, E[:, 1], m); M = M[M]
        if (M == L).all(): break
        L = M
    W = np.zeros((n, len(o.vertex_groups)), 'f')
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    k = 0; ids, c = np.unique(L[hard], return_counts=True)
    for r in ids[c > 5]:
        i = np.where((L == r) & hard)[0]; w = W[i].mean(0); q = np.argsort(-w)[:2]; w2 = w[q]/w[q].sum(); il = i.tolist(); k += 1
        if w2[0] > .62: w2 = np.array((1., 0.))
        for g in o.vertex_groups: g.remove(il)
        for g, x in zip(q, w2):
            if x > 0: o.vertex_groups[int(g)].add(il, float(x), 'REPLACE')
    return k

# ------------------------------------------------------------------ equipment
PAL = dict(human=dict(cl=(.115, .135, .150), cl2=(.30, .255, .175), pt=(.085, .080, .070), lt=(.085, .052, .030), ar=(.60, .59, .55), ac=(.045, .155, .27), dk=(.035, .038, .045), gl=(.05, .62, .95)),
           korrath=dict(cl=(.27, .055, .030), cl2=(.30, .20, .10), pt=(.075, .050, .036), lt=(.075, .038, .022), ar=(.46, .37, .22), ac=(.36, .150, .060), dk=(.030, .028, .028), gl=(1., .06, .01)),
           orrun=dict(cl=(.40, .23, .070), cl2=(.33, .26, .16), pt=(.12, .085, .055), lt=(.13, .072, .036), ar=(.24, .20, .17), ac=(.32, .024, .015), dk=(.050, .040, .032), gl=(1., .38, .03)))
class Piece:
    """Shell of the body field inside a region, painted by rules."""
    def __init__(s, sp, B): s.s = sp; s.B = B; s.F = B.like(); s.rules = []
    def add(s, e, k=0.): a = s.F.d; s.F.d = (np.minimum(a, e) if not k else np.minimum(a, e)-(np.maximum(k-np.abs(a-e), 0)/k)**2*k*.25).astype('f')
def tcoord(F, a, b, mir=True):
    X, Y, Z = F.grid(); X = np.abs(X) if mir else X; a, b = V(*a), V(*b); ab = b-a; L = float(np.linalg.norm(ab)); u = ab/L; t = ((X-a[0])*u[0]+(Y-a[1])*u[1]+(Z-a[2])*u[2]); qx, qy, qz = X-a[0]-t*u[0], Y-a[1]-t*u[1], Z-a[2]-t*u[2]; return t, np.sqrt(qx*qx+qy*qy+qz*qz), L
def pt(P, a, b): Q = np.c_[np.abs(P[:, 0]), P[:, 1:]]; a, b = V(*a), V(*b); ab = b-a; L = np.linalg.norm(ab); return (Q-a)@ab/L/L

def garments(s, B, H, BF=None, SF=None, old=False):
    """name -> (field, kind, paint(P,N)->(col,ro,me,em,msk), target tris)"""
    J, S, W, p, c = s.J, s.S, s.W, s.p, races.PAL.get(s.race) or PAL[s.sp]; X, Y, Z = B.grid(); aX = np.abs(X); d = B.d; z = Z/S; BF = BF or B; soft = B.copy(); soft.ell(p(0, .0, 1.15), (.137*S*W, .108*S*s.T, .200*S), .05*S); soft.ell(p(0, -.012, 1.33), (.150*S*W, .118*S*s.T*(1. if not s.f else .96), .130*S), .05*S); SF = SF or soft; ds_ = soft.d; out = {}; mx, mn = np.maximum, np.minimum; hsel = Z-(J['neck'][2]+.035*S)
    armt = {tag: (tcoord(B, J[a], J[b]), tcoord(B, J[b], J[w])) for tag, a, b, w in s.arms}
    def in_arm(tag, lo, hi, which, rad=.105):          # region around an arm bone
        t, r, L = armt[tag][which]; return mx(mx(lo*L-t, t-hi*L), r-rad*S*s.T)
    armsall = None
    for tag in armt:
        t, r, L = armt[tag][0]; e = mx((.10 if s.sp == 'human' else -.06)*L-t, r-.13*S*s.T); t2, r2, L2 = armt[tag][1]; e = mn(e, mx(-t2-.05*S, r2-.12*S*s.T)); armsall = e if armsall is None else mn(armsall, e)
    torso = mx(mx(p(0, 0, .90)[2]-Z, Z-p(0, 0, 1.52)[2]), -armsall)
    legs = lambda z0, z1: mx(mx(z0*S-Z, Z-z1*S), aX-.26*S*W)
    fold = lambda A, f=1., sd=0.: A*S*(np.sin(Z*(52*f/S)+2.2*np.sin(X*(16/S)+sd)+1.7*np.sin(Y*(19/S)-sd))+.6*np.sin(Z*(91*f/S)-3*np.sin(X*(21/S)+Y*(13/S)+sd)))
    tail = 1 if s.sp == 'korrath' else 0
    if tail: tt = np.full_like(d, 1.); 
    if tail:
        for a, b in zip(s.tail, s.tail[1:]): t, r, L = tcoord(B, a, b, False); tt = mn(tt, np.where((t > -.02) & (t < L+.02), r-.108*S, 1.))
        nota = lambda e: mx(e, -(mx(tt, (.100*S*s.T)-Y)))
    else: nota = lambda e: e
    def shell(off, reg, k=.006): e = d-off; q = k*S; return mx(e, reg)+(np.maximum(q-np.abs(e-reg), 0)/q)**2*q*.25
    def fill(P, base, ro, me=0.): n = len(P); return np.tile(np.array(base, 'f'), (n, 1)), np.full(n, ro, 'f'), np.full(n, me, 'f'), np.zeros((n, 3), 'f'), np.ones(n, 'f')
    def put(st, w, col, ro=None, me=None, em=None, msk=None):
        w = np.clip(np.asarray(w, 'f'), 0, 1); st[0][:] = st[0]*(1-w[:, None])+np.array(col, 'f')*w[:, None]
        for i, v in ((1, ro), (2, me), (4, msk)):
            if v is not None: st[i][:] = st[i]*(1-w)+v*w
        if em is not None: st[3][:] = st[3]*(1-w[:, None])+np.array(em, 'f')*w[:, None]
    glow_ = lambda st, w: put(st, w, c['gl'], .3, 0., c['gl'], 0.)
    zt = lambda P: P[:, 2]/S; ax_ = lambda P: np.abs(P[:, 0])/S/W
    slv = {'human': .80}.get(s.sp, -.0)
    # ---- worn clothes (top): patched tech-fabric jacket / vest with hem, collar and chest harness
    reg = mx(mx(.955*S-Z, Z-1.525*S), mx(aX-.235*S*W, -armsall)); 
    if slv > 0: t, r, L = armt[''][0]; t2, r2, L2 = armt[''][1]; reg = mn(reg, mx(mx(-t-.03*S, t2-slv*L2), mn(r-.155*S*s.T, r2-.13*S*s.T)))
    neckhole = mx(np.sqrt((X)**2+(Y-.015*S)**2)-.072*S*s.T, 1.47*S-Z); reg = mx(reg, -neckhole)
    vneck = mx(aX-(Z-1.38*S)*.42, Y+.0*S); q_ = .006*S; e0 = ds_-.012*S-fold(.0019); rg = mx(reg, -vneck); e = mx(e0, rg)+(np.maximum(q_-np.abs(e0-rg), 0)/q_)**2*q_*.25
    e = mn(e, mx(np.abs(d-.013*S)-.006*S, mx(np.abs(Z-1.518*S-.12*(Y))-.024*S, mx(np.sqrt(X**2+(Y-.015*S)**2)-.115*S*s.T, -vneck))))
    # hood/scarf roll, belt
    e = mn(e, mx(ds_-.020*S, mx(np.abs(Z-.985*S)-.019*S, aX-.235*S*W))); e = mn(e, mx(ds_-.0185*S, mx(np.abs((X*.8+(Z-1.27*S)*.62*np.sign(1)))-.017*S, mx(1.0*S-Z, mx(Z-1.50*S, -armsall))))); e = nota(e)
    F = B.like(); F.d = mx(e, -(d-.0025*S)).astype('f'); 
    F.box((.055*S*W, float(-.128*S*s.T-.012*S), .985*S), (.040*S, .022*S, .034*S), .004*S, .002*S, mir=False); F.box((-.105*S*W, -.112*S*s.T, .955*S), (.062*S, .040*S, .078*S), .008*S, .002*S, (0, 0, 24), mir=False); F.box((.135*S*W, .100*S*s.T*.3, .955*S), (.036*S, .070*S, .078*S), .008*S, .002*S, mir=False)
    def pc(P, N):
        st = fill(P, c['cl'], .88); zz = zt(P); dd = SF.sample(P)/S; put(st, (zz > 1.30)*(dd < .0165), np.array(c['cl'])*.62); put(st, (np.abs(np.sin(P[:, 0]/S*31+1)*np.sin(zz*27)) > .82)*(P[:, 0] > 0)*(zz < 1.28), c['cl2']); put(st, (np.abs(zz-.985) < .021)*(dd > .0145), c['lt'], .6); strap = np.abs(P[:, 0]*.8/S+(zz-1.27)*.62) < .018; put(st, strap*(dd > .0145)*(zz > 1.0), c['lt'], .6); put(st, dd > .0225, c['dk'], .5, .6); put(st, (zz > 1.495)*(ax_(P) < .13), c['cl2'], .92)
        glow_(st, (np.abs(P[:, 0]/S-.055*W) < .012)*(np.abs(zz-.985) < .005)*(P[:, 1] < -.10*S)); put(st, (np.abs(pt(P, J['elbow'], J['wrist'])-slv*.93) < .06)*(slv > 0)*(P[:, 0]**2 > (.38*S*W)**2), c['lt'], .7); return st
    out['worn_top'] = (F, 'cloth', pc, 7000)
    # ---- pants
    reg = mx(mx(.115*S-Z, Z-1.005*S), aX-.25*S*W); reg = mx(reg, -armsall) if s.sp != 'orrun' else reg; w_ = np.clip((Z/S-.30)/.07, 0, 1); loose = .0055*S+.0065*S*w_+.012*S*w_*np.exp(-((Z-.375*S)/(.06*S))**2)+.004*S*np.exp(-((Z-.52*S)/(.09*S))**2)
    hands = None
    for tag in armt: t2, r2, L2 = armt[tag][1]; q = mx(-t2, r2-.14*S); hands = q if hands is None else mn(hands, q)
    e = nota(mx(shell(loose+fold(.0022, .8, 2.)*(.25+.75*w_), reg), -hands)); F = B.like(); F.d = mx(e, -(d-.0025*S)).astype('f'); kn = J['knee']; F.ell((kn[0], kn[1]-.050*S*s.T, kn[2]+.01*S), (.045*S, .030*S*s.T, .062*S), .006*S)
    tm = tuple(np.array(J['hip'])*.45+np.array(kn)*.55); F.box((tm[0]+.083*S*s.T, tm[1], tm[2]+.02*S), (.036*S, .085*S, .115*S), .010*S, .006*S)
    F.d = mx(F.d, -(d-.002*S)).astype('f')
    def pp(P, N):
        st = fill(P, c['pt'], .9); zz = zt(P); dd = BF.sample(P)/S; k = np.linalg.norm((np.c_[np.abs(P[:, 0]), P[:, 1:]]-np.array((kn[0], kn[1]-.05*S*s.T, kn[2]+.01*S)))/np.array((.050, .042*s.T, .066))/S, axis=1); put(st, (k < 1.05)*(P[:, 1] < kn[1]-.02*S), c['dk'], .55, .3); put(st, (np.abs(k-.62) < .05)*(P[:, 1] < kn[1]-.05*S), c['ac'], .5); put(st, zz > .975, c['lt'], .6); put(st, (dd > .028)*(np.abs(zz-tm[2]/S-.02) < .06), np.array(c['pt'])*1.5, .85); put(st, (dd > .028)*(np.abs(zz-tm[2]/S-.05) < .006), c['lt'], .6); put(st, np.abs(zz-.150) < .014, c['lt'], .7); return st
    out['pants'] = (F, 'cloth', pp, 6500)
    # ---- boots
    F = B.like(); A, BL, TO = J['ankle'], J['ball'], J['toe']; claw = 0 if s.sp == 'human' else .035
    F.d = mx(shell(.0135*S, mx(Z-.315*S, aX-.26*S*W)), -9).astype('f'); r = lambda x: x*S*s.T; F.cap((A[0], A[1]+.030*S, .045*S), (BL[0], BL[1], .043*S), r(.045), r(.047), .02*S); F.cap((BL[0], BL[1], .043*S), (TO[0]-.004*S, TO[1]-claw*S*.6, .036*S), r(.048), r(.036)+claw*.15*S, .015*S)
    sole = mx(np.abs(Z-.013*S)-.015*S, F.d-.0055*S); F.d = mx(mn(F.d, sole), -Z); tread = mx(Z-.007*S, np.abs(np.mod(Y, .026*S)-.013*S)-.004*S); F.d = mx(F.d, -tread)
    F.d = mn(F.d, mx(d-.0225*S, mx(np.abs(Z-.292*S)-.020*S, aX-.26*S*W))); F.d = mn(F.d, mx(d-.0195*S, mx(np.abs(Z-.165*S-.15*(Y-A[1]))-.013*S, aX-.26*S*W))); sh = mx(mx(d-.024*S, mx(np.abs(Z-.225*S)-.042*S, Y-(A[1]-.012*S))), aX-.26*S*W); F.d = mn(F.d, sh); F.d = mx(F.d, -mx(d-.003*S, .16*S-Z)).astype('f'); F.d = nota(F.d).astype('f')
    def pb(P, N):
        st = fill(P, c['lt'], .62); zz = zt(P); dd = BF.sample(P)/S; put(st, zz < .029, c['dk'], .85); put(st, (zz > .270), np.array(c['lt'])*.6, .6); put(st, (np.abs(zz-.225) < .044)*(dd > .0215)*(P[:, 1] < A[1]-.01*S), c['ar'], .42, .4); put(st, (P[:, 1] < BL[1]-.030*S)*(zz > .029)*(zz < .14), np.array(c['dk'])*1.6, .62, .3); glow_(st, (np.abs(zz-.225) < .005)*(dd > .0215)*(P[:, 1] < A[1]-.03*S)*(np.abs(np.abs(P[:, 0])-A[0]) < .02*S)); return st
    out['boots'] = (F, 'armour', pb, 5000)
    # ---- armour helpers
    fr = Y < 0; cyl_ = np.sqrt(X**2+(Y-.01*S)**2)
    def pads(F, off, lo, hi, which, k=.0, tags=None, th=.0):
        for tag in (tags or armt): e = mx(d-off*S, in_arm(tag, lo, hi, which)); F.d = mn(F.d, e).astype('f')
    def pauldron(F, r1, drop, gap=.012):
        for tag, a, b, w in s.arms:
            q = 1 if tag == '' else .84; t, r, L = armt[tag][0]; a0 = np.array(J[a]); u = (np.array(J[b])-a0)/np.linalg.norm(np.array(J[b])-a0); up = np.array((0, 0, 1.))-u*u[2]; up /= np.linalg.norm(up)
            for i in range(3):
                cc = a0+u*(.012+.040*i*q)*S+up*(.006-.004*i)*S; rr = (r1-.009*i)*S*s.T*q; e = np.sqrt((aX-cc[0])**2+((Y-cc[1])*.94)**2+(Z-cc[2])**2)-rr; h = (aX-cc[0])*up[0]+(Y-cc[1])*up[1]+(Z-cc[2])*up[2]; al = (aX-cc[0])*u[0]+(Y-cc[1])*u[1]+(Z-cc[2])*u[2]
                e = mx(mx(e, -(e+.013*S)), mx(-h-drop*S, mx(al-.050*S*q, -al-.052*S))); F.d = mn(F.d, e).astype('f')
    # ---- light armour: leather + fabric vest with composite inserts
    reg = mx(mx(1.0*S-Z, Z-1.485*S), mx(-armsall, aX-.225*S*W)); reg = mx(reg, -neckhole); F = B.like(); F.d = shell(.0215*S, reg).astype('f')
    if s.f: pass
    chest = mx(mx(1.225*S+.30*aX-Z, Z-1.445*S+.25*aX), mx(aX-.140*S*W, Y+.03*S)); F.d = mn(F.d, mx(d-.0345*S, chest)); belly = mx(mx(1.045*S-Z, Z-1.200*S-.30*aX), mx(aX-.105*S*W, Y+.02*S)); F.d = mn(F.d, mx(d-.0300*S, belly)); F.d = mx(F.d, -mx(np.abs(aX)-.003*S, mx(-d+.026*S, Z-1.21*S))); back = mx(mx(1.12*S-Z, Z-1.43*S), mx(aX-.120*S*W, .03*S-Y)); F.d = mn(F.d, mx(d-.0325*S, back)); F.d = mn(F.d, mx(d-.0285*S, mx(np.abs(Z-1.018*S)-.018*S, aX-.225*S*W)))
    pads(F, .017, .10, .86, 1); pads(F, .025, .24, .72, 1); F.d = mx(F.d, -(d-.013*S)).astype('f')
    L_, ks_ = F.like(), .0; pauldron(L_, .071, .012); F.d = mn(F.d, L_.d)
    for xx in (-.075, .0, .075): F.box((xx*S*W, -.122*S*s.T-.018*S, 1.018*S), (.046*S, .030*S, .058*S), .006*S, .0, mir=False)
    F.d = nota(F.d).astype('f'); F.d = mx(F.d, -(d-.010*S)).astype('f')
    def pl(P, N):
        st = fill(P, c['lt'], .62); zz = zt(P); dd = BF.sample(P)/S; x = ax_(P); y = P[:, 1]; pl_ = dd > .0275; tors = (x < .20)*(zz > .98); put(st, tors*(np.abs(np.sin(zz*110)) > .93)*(dd < .024), np.array(c['lt'])*.4); put(st, tors*(np.abs(x-.155) < .03)*(dd < .024), c['cl'], .9)
        put(st, tors*(y < 0)*(zz > 1.205)*pl_, c['ar'], .45, .15); put(st, tors*(y < 0)*(zz < 1.205)*(zz > 1.04)*(dd > .0262), c['dk'], .5, .3); put(st, tors*(y > 0)*pl_*(zz > 1.05), c['dk'], .5, .3); put(st, tors*(zz < 1.055)*(dd > .034), c['cl2'], .85); 
        arm = ~(tors > 0); put(st, arm*(dd > .0205), c['ar'], .45, .15); glow_(st, tors*(y < 0)*(np.abs(zz-1.335-.0*x) < .0045)*(x > .035)*(x < .085)*pl_); put(st, tors*(y < 0)*(np.abs(zz-1.235-.31*x) < .010)*pl_, c['ac'], .5, .1)
        sh_ = np.zeros(len(P)); 
        for tag, a, b, w in s.arms: t = pt(P, J[a], J[b]); q = np.linalg.norm(np.c_[np.abs(P[:, 0]), P[:, 1:]]-np.array(J[a]), axis=1); sh_ = np.maximum(sh_, (q < .13*S*s.T)*(dd > .012)*(t > -.35)*(x > .13))
        put(st, sh_*(np.linalg.norm(N, axis=1) > 0), c['ar'], .45, .15); 
        for tag, a, b, w in s.arms: t = pt(P, J[a], J[b])*np.linalg.norm(np.array(J[b])-np.array(J[a]))/S; put(st, sh_*(np.abs(t-.052) < .006), c['ac'], .5)
        return st
    out['light_armor'] = (F, 'armour', pl, 18000)
    # ---- heavy armour: full plate, powered
    F = B.like(); reg = mx(mx(.99*S-Z, Z-1.49*S), mx(-armsall, aX-.225*S*W)); reg = mx(reg, -neckhole); F.d = shell(.018*S, reg).astype('f'); D2 = .046
    up_ = mx(mx(1.235*S+.35*aX-Z, Z-1.478*S+.12*aX), mx(aX-.172*S*W, Y+.012*S)); q = mx(d-D2*S, up_); q = mx(q, -mx(np.abs(aX-.012*S-.0*Z)-.0045*S, .034*S-d)); q = mx(q, -mx(np.abs(Z-1.345*S-.35*aX)-.0035*S, mx(.037*S-d, .05*S*W-aX))); F.d = mn(F.d, q)
    for i in range(3): z0 = 1.205-.060*i; e = mx(np.abs(Z-z0*S-.30*aX)-.0265*S, mx(aX-(.128-.006*i)*S*W, Y+.0*S)); F.d = mn(F.d, mx(d-(.036-.003*i)*S, e))
    bk = mx(mx(1.09*S-Z, Z-1.475*S), mx(aX-.160*S*W, .012*S-Y)); q = mx(d-.040*S, bk); 
    for z0 in (1.17, 1.27, 1.37): q = mx(q, -mx(np.abs(Z-z0*S+.3*aX)-.0035*S, .030*S-d))
    F.d = mn(F.d, q); F.d = mn(F.d, mx(d-.036*S, mx(np.abs(Z-1.008*S)-.024*S, aX-.225*S*W)))
    # collar
    col_ = np.sqrt(X**2+(Y-.012*S)**2*1.0)-(.098*S*s.T+(Z-1.49*S)*.35); F.d = mn(F.d, mx(np.abs(col_)-.0075*S, mx(1.455*S-Z, mx(Z-1.555*S-.25*(Y), -(Y+.066*S)-9))))
    pads(F, .032, .06, .90, 1); pads(F, .026, .42, .84, 0); L_ = F.like(); pauldron(L_, .094, .030); F.d = mn(F.d, L_.d)
    # tassets, thigh plates, greaves
    hp, an = J['hip'], J['ankle']; t, rr, L = tcoord(B, hp, kn); q = mx(d-.034*S, mx(mx(.20*L-t, t-.78*L), mx(rr-.15*S*s.T, (Y-hp[1])-.020*S))); q = mx(q, -mx(np.abs(t-.50*L)-.0035*S, .026*S-d)); F.d = mn(F.d, mx(q, .030*S*W-aX)); t2, r2, L2 = tcoord(B, kn, an); q = mx(d-.036*S, mx(mx(.14*L2-t2, t2-.66*L2), mx(r2-.13*S*s.T, (Y-kn[1])-.022*S))); q = mx(q, -mx(np.abs(aX-kn[0]-.03*t2)-.003*S, .029*S-d)); F.d = mn(F.d, q)
    F.d = mx(F.d, -hands_free(armt, S, mx)) if s.sp == 'orrun' else F.d
    F.d = nota(F.d); F.d = mx(F.d, -(d-.0100*S)).astype('f'); F.ell((kn[0], kn[1]-.052*S*s.T, kn[2]+.012*S), (.052*S, .036*S*s.T, .062*S), .002*S); F.d = mx(F.d, -(d-.010*S)).astype('f')
    if s.sp == 'korrath': [F.cap(p(.205+.016*i, .0+.03*(i-1), 1.545-.012*i), p(.245+.034*i, .015+.05*(i-1), 1.640-.030*i), .013*S, .0015, .004*S) for i in range(3)]
    if s.sp == 'orrun': [F.cap(p(.235+.03*i, -.02, 1.565-.012*i), p(.275+.05*i, -.05, 1.655-.02*i), .013*S, .002, .003*S) for i in range(2)]
    F.box((0, -.118*S*s.T-.034*S, 1.342*S), (.040*S, .030*S, .052*S), .006*S, 0, mir=False)
    if not s.f or 1: F.box((0, .100*S*s.T+.040*S, 1.30*S), (.115*S*W, .036*S, .17*S), .012*S, .004*S, mir=False)
    def ph(P, N):
        st = fill(P, c['dk'], .6, .2); zz = zt(P); dd = BF.sample(P)/S; x = ax_(P); y = P[:, 1]; tors = (x < .19)*(zz > .97); hi = dd > .0235; arm = 1-tors; put(st, hi, c['ar'], .42, .35); put(st, tors*(y < 0)*(zz < 1.225+.3*x)*(zz > 1.035)*hi, np.array(c['dk'])*1.5, .45, .7); put(st, tors*(np.abs(zz-1.008) < .026)*hi, c['ac'], .5, .1)
        put(st, tors*(zz > 1.40-.0*x)*(y < 0)*hi*(x > .02), c['ac'], .45, .2); glow_(st, tors*(np.abs(x) < .012)*(np.abs(zz-1.342) < .018)*(dd > .040)*(y < 0)); glow_(st, tors*(y < 0)*(np.abs(x-.012/W) < .006)*(dd < .0385)*(dd > .0325)*(zz > 1.24)); glow_(st, tors*(y > 0)*(np.abs(x-.03) < .005)*(np.abs(zz-1.30) < .05)*(dd > .045)); put(st, tors*(zz > 1.482), c['ar'], .42, .35)
        for tag, a, b, w in s.arms:
            sl_ = np.linalg.norm(np.array(J[b])-np.array(J[a])); t = pt(P, J[a], J[b])*sl_/S; q = np.linalg.norm(np.c_[np.abs(P[:, 0]), P[:, 1:]]-np.array(J[a]), axis=1)/S; near = (q < .16*s.T)*(x > .125)*(t > -.08); put(st, near*(np.abs(t-(.062 if tag == '' else .054)) < .007), c['ac'], .45, .2); t2 = pt(P, J[b], J[w]); glow_(st, (np.abs(t2-.72) < .018)*(dd > .029)*(x > .25)*(zz > .7)*(q > .16))
        leg = zz < .93; put(st, leg*(np.abs(zz-.70) < .018)*hi, c['ac'], .45, .2); glow_(st, leg*(zz > .30)*(zz < .40)*(dd < .0335)*(dd > .0270)*(y < kn[1]-.03*S)*(np.abs(np.abs(P[:, 0])-kn[0]-.03*(kn[2]-P[:, 2])) < .006*S)); 
        if s.sp != 'human': put(st, (zz > 1.565)*(x > .15), (.60, .50, .34), .4, 0.); 
        return st
    out['heavy_armor'] = (F, 'armour', ph, 28000)
    # ---- helmet
    q, z0, hy0 = s.hq, s.hc, s.hy; h = H.d; x, y, zz = X/q, (Y-hy0)/q, (Z-z0)/q; G = B.like(); PH = lambda a, b, c_: (a*q, b*q+hy0, z0+c_*q); k = .0
    if s.sp == 'human': G.ell(PH(0, .010, .020), (.099*q, .134*q, .116*q), 0); G.ell(PH(0, -.034, -.052), (.079*q, .100*q, .096*q), .03*q); G.cap(PH(.088, .010, -.004), PH(.104, .010, -.004), .026*q, .024*q, .004*q)
    elif s.sp == 'korrath': G.ell(PH(0, .012, .022), (.104*q, .128*q, .096*q), 0); G.cap(PH(0, -.030, -.020), PH(0, -.168, -.036), .076*q, .050*q, .022*q, mir=False); G.cap(PH(.022, -.150, .004), PH(.060, -.062, .044), .013*q, .019*q, .008*q); G.cap(PH(.060, -.062, .044), PH(.092, .030, .050), .019*q, .010*q, .010*q)      # armoured muzzle; cheek ridges run up into the brow
    if s.sp == 'korrath': [G.cap(PH(0, -.030+.040*i, .112-.006*i), PH(0, .010+.046*i, .150-.012*i), .0115*q, .0016*q, .003*q, mir=False) for i in range(4)]
    if s.sp == 'orrun': G.ell(PH(0, .008, .026), (.123*q, .150*q, .118*q), 0); G.ell(PH(0, -.030, -.040), (.104*q, .118*q, .090*q), .03*q); G.cap(PH(.028, -.128, .046), PH(.092, -.086, .034), .017*q, .015*q, .008*q); G.cap(PH(.092, -.086, .034), PH(.118, .010, .030), .015*q, .012*q, .010*q)      # beaten pot with a heavy brow; his own horns come out through it
    if s.sp == 'vexari': G.ell(PH(0, .014, .030), (.086*q, .112*q, .092*q), 0); G.cap(PH(0, -.030, .010), PH(0, -.104, -.092), .066*q, .034*q, .030*q, mir=False)
    if s.sp == 'pyrran': G.box(PH(0, .006, .020), (.196*q, .222*q, .190*q), .060*q, 0, mir=False); G.box(PH(0, -.050, -.056), (.170*q, .150*q, .110*q), .032*q, .020*q, mir=False); G.box(PH(0, -.098, .044), (.170*q, .046*q, .040*q), .014*q, .008*q, (12, 0, 0), mir=False)
    if s.race in races.R: e_ = h-.0135*q; k_ = .012*q; G.d = (mn(G.d, e_)-(mx(k_-np.abs(G.d-e_), 0)/k_)**2*k_*.25).astype('f')      # ears, fins, horns and crowns go inside, each under its own guard
    if s.sp == 'vexari':      # antennae must stay free: they come out through two holes
        for a_, b_ in s.ant: u_ = np.array(b_)-np.array(a_); L_ = np.linalg.norm(u_); u_ = u_/L_; t_ = np.clip((np.abs(X)-a_[0])*u_[0]+(Y-a_[1])*u_[1]+(Z-a_[2])*u_[2], 0, L_); G.d = mx(G.d, .0270*q-np.sqrt((np.abs(X)-a_[0]-u_[0]*t_)**2+(Y-a_[1]-u_[1]*t_)**2+(Z-a_[2]-u_[2]*t_)**2)).astype('f')
    zb = {'human': -.142, 'korrath': -.108, 'orrun': -.125, 'vexari': -.112, 'pyrran': -.112}[s.sp] if s.race != 'grumdar' or s.f else -.085; g = mx(G.d, zb*q+z0-Z-.35*(Y-hy0)*1.0); 
    vz = {'korrath': .012, 'vexari': .024, 'pyrran': .008}.get(s.sp, .004); vis = mx(np.abs(zz-vz-.10*x*np.sign(x))-.0165, mx(y+.022, np.abs(x)-.098)) if s.sp != 'korrath' else mx(np.abs(zz-.014-.32*(np.abs(x)-.050))-.0125, mx(mx(y+.030, -y-.108), .026-np.abs(x))); g0 = g; g = mx(g, -mx(vis*q, -(g0+.0065*q)))
    g = mx(g, -mx(np.abs(np.abs(x)-.020)*q-.0022*q, mx(-(g0+.004*q), mx((.035-zz)*q, 0*x)))); jl = mx(np.abs(zz+.030+.25*y)*q-.0018*q, mx(-(g0+.0035*q), (y-.06)*q)); g = mx(g, -jl)
    for i in range(3): g = mx(g, -mx(mx(np.abs(zz+.062+.012*i)-.0032, mx(np.abs(np.abs(x)-.022)-.013, y+.06))*q, -(g0+.005*q)))
    g = mx(g, -mx(mx(np.abs(x)-.050-.10*np.maximum(0, -.05-zz), zz+.026)*q, (y+.045)*q)) if s.sp == 'orrun' else g      # open mouth between the cheek guards: the tusks need it
    if s.sp == 'korrath':       # jaw seam with steel teeth, breathing slits at the tip
        g = mx(g, -mx(mx(np.abs(zz+.050-.10*(y+.10))*q-.0030*q, (y+.030)*q), -(g0+.0070*q)))
        for i in range(3): g = mx(g, -mx(mx(np.abs(y+.128+.013*i)-.0028, mx(np.abs(zz+.024)-.011, .020-np.abs(x)))*q, -(g0+.0055*q)))
        for i in range(6): y_ = -.070-.021*i; f_ = B.like(); x_ = .0765-.0045*i-.0012*i*i*.4; f_.cap(PH(x_*.93, y_, -.045+.10*(y_+.10)), PH(x_*.95, y_-.002, -.066+.10*(y_+.10)), .0052*q, .0010*q, 0); g = mn(g, f_.d)
    crest = mx(np.abs(X)-(.0085 if s.sp != 'orrun' else .013)*q, mx(G.d-.013*q, mx((.045-zz)*q, -(G.d+.004*q)))); g = mn(g, crest);
    if s.sp == 'orrun':
        for ax_0, y_0, z_0 in ((.036, -.118, .085), (.074, -.090, .080), (.104, -.030, .060), (.112, .040, .060), (.092, -.062, -.050), (.084, -.052, -.090), (.050, .0, .142), (.050, -.066, .124)):  g = mn(g, mx(np.sqrt((np.abs(x)-ax_0)**2+(y-y_0)**2+(zz-z_0)**2)*q-.0085*q, G.d-.0050*q))
        for i in range(3): f_ = B.like(); f_.cap(PH(0, -.075+.062*i, .134-.012*i*i*.5), PH(0, -.060+.090*i, .182-.016*i*i), .0125*q, .0014*q, 0, mir=False); g = mn(g, f_.d)
    g = mx(g, -(G.d+.017*q)); G.d = mx(g, -(h-.0015*S)*0-9).astype('f')
    def phm(P, N):
        st = fill(P, c['ar'], .40, .3); hx, hy, hz = P[:, 0]/q, (P[:, 1]-hy0)/q, (P[:, 2]-z0)/q; ah = np.abs(hx); v = (np.abs(hz-vz-.10*ah) < .0150)*(hy < -.020)*(ah < .097); put(st, (np.abs(hz-vz-.10*ah) < .0230)*(hy < -.015), c['dk'], .4, .5); put(st, v, np.array(c['gl'])*.5, .08, 0., np.array(c['gl'])*.55, 0.); put(st, (hz < -.034-.25*hy)*(hy < .06) if s.sp != 'korrath' else (hz < -.050+.10*(hy+.10))*(hy < .02), c['dk'], .5, .5); put(st, (ah < .018)*(hz > .036), c['ac'], .42, .2)
        if s.sp == 'human': put(st, (ah > .094)*(np.hypot(hy-.01, hz+.004) < .027), c['ac'], .42, .2); glow_(st, (ah > .110)*(np.abs(np.hypot(hy-.01, hz+.004)-.015) < .003))
        if s.sp == 'korrath':
            put(st, v*1., c['ar'], .40, .3); st[3][v] = 0; e_ = (np.abs(hz-.014-.32*(ah-.050)) < .0125)*(ah > .027)*(hy < -.030)*(hy > -.107)*(G.sample(P) > -9); dp = np.abs(N[:, 0]); put(st, (np.abs(hz-.014-.32*(ah-.050)) < .0165)*(ah > .022)*(hy < -.026)*(hy > -.111), c['dk'], .4, .5); put(st, e_*1., np.array(c['gl'])*.5, .08, 0., np.array(c['gl'])*.55, 0.)
            put(st, (np.abs(hz-.066) < .006)*(hy < .10), c['ac'], .38, .7); put(st, (ah < .010)*(hy < -.085)*(hz > -.03), c['ac'], .38, .7); put(st, ((hz > .118-.10*np.maximum(hy, 0))*(ah < .012)), (.30, .235, .15), .45, 0.); put(st, (ah > .0585-.10*(-hy-.10))*(np.abs(hz+.056) < .012)*(hy < -.066)*(ah > .040)*(np.abs(np.mod(-hy-.070+.0105, .021)-.0105) < .0045), c['dk'], .3, .9)
        if s.sp == 'orrun':       # iron, a dragged stroke of red, rust in the seams
            n1 = nz(P, 26/S, 5)+.6*nz(P, 75/S, 2)+.4*nz(P, 200/S, 9); keep = ~v; put(st, keep*(st[3].sum(1) <= 0), (.105, .098, .092), .45, .75); put(st, keep*(hx > .012+.004*nz(P, 90/S, 3))*(hx < .062+.006*nz(P, 80/S, 7))*(hz > .02), (.230, .026, .018), .5, .3); put(st, keep*(np.abs(hz-.040) < .018)*(hy < -.03)*1., (.150, .105, .075), .6, .5); put(st, keep*(n1 > .55), (.125, .046, .018), .85, .1)
        return st
    out['helmet'] = (G, 'armour', phm, 5000)
    # ---- backpack
    F = B.like(); by = .100*S*s.T+.016*S if s.sp != 'vexari' else .222*S; F.box((0, by+.075*S, 1.24*S), (.300*S*W, .150*S, .380*S), .040*S, 0, mir=False); F.box((0, by+.160*S, 1.19*S), (.215*S*W, .060*S, .20*S), .022*S, .006*S, mir=False); F.box((.172*S*W, by+.080*S, 1.15*S), (.060*S, .110*S, .16*S), .018*S, .006*S)
    F.cap((-.165*S*W, by+.080*S, 1.485*S), (.165*S*W, by+.080*S, 1.485*S), .056*S, .056*S, .006*S, mir=False); F.d = mx(F.d, -(np.abs(np.abs(X)-.090*S*W)-.0025*S+np.where(d > .02*S, 0, 1))*0-9).astype('f')
    for xx in (.085,): F.box((xx*S*W, by+.080*S, 1.30*S), (.026*S, .178*S, .52*S), .008*S, .0)
    F.box((0, by+.194*S, 1.205*S), (.090*S, .016*S, .070*S), .005*S, 0, mir=False); F.cap((-.05*S, by+.03*S, 1.55*S), (.05*S, by+.03*S, 1.55*S), .009*S, .009*S, .0, mir=False)
    th_, tw_, ti_ = (.0205, .0050, .0160) if s.sp == 'human' and (s.f or s.race != 'human') else (.030, .0065, .0225)      # flat enough to pass under a slender breastplate
    strap = mx(np.abs(d-th_*S)-tw_*S, mx(np.abs(aX-(.104*W if s.sp != 'vexari' else .176)*S-.10*(Z-1.40*S))-(.021 if s.sp != 'vexari' else .017)*S, mx(1.10*S-Z, mx(-armsall, mx(Z-1.58*S, .086*S*s.T-np.sqrt(X**2+(Y-.02*S)**2)-9*(Z < 1.47*S)))))); st2 = mx(np.abs(d-th_*S)-tw_*S, mx(np.abs(Z-1.115*S)-.015*S, mx(aX-.22*S*W, -armsall))); F.d = mn(F.d, mn(strap, st2)).astype('f'); F.d = mx(F.d, -(d-ti_*S)).astype('f')
    def pk(P, N):
        st = fill(P, c['cl2'], .9); x = P[:, 0]/S/W; ax = np.abs(x); y = P[:, 1]/S; zz = zt(P); b_ = by/S; roll = np.hypot(y-b_-.08, zz-1.485) < .062; put(st, roll*(y > .05), c['cl'], .92); put(st, roll*(y > .05)*(ax > .155), np.array(c['cl'])*.6); put(st, (np.abs(ax-.085) < .015)*(y > b_-.005), c['lt'], .6); put(st, (y < b_-.004), c['lt'], .65); put(st, (ax < .108)*(y > b_+.128)*(zz < 1.292)*(ax < .07), np.array(c['cl2'])*.78); m = (ax < .048/W)*(y > b_+.187)*(np.abs(zz-1.205) < .038); put(st, m, c['dk'], .5, .4); glow_(st, (ax < .030/W)*(y > b_+.196)*(np.abs(np.abs(zz-1.205)-.016) < .005)); put(st, (np.abs(zz-1.345) < .007)*(y > b_+.05)*(ax < .15), c['dk'], .6); return st
    out['backpack'] = (F, 'cloth', pk, 5500)
    return out
def garments_lean(s, B, H, n=32, names=None):
    """Same result as garments(), computed in slabs along X so only a fraction of the grid is in memory at once."""
    S, W, p = s.S, s.W, s.p; SF = B.copy(); SF.ell(p(0, .0, 1.15), (.137*S*W, .108*S*s.T, .200*S), .05*S); SF.ell(p(0, -.012, 1.33), (.150*S*W, .118*S*s.T*(1. if not s.f else .96), .130*S), .05*S)
    e = np.linspace(0, B.n[0], n+1).astype(int); out = {}; keep_ = {}
    for a, b in zip(e, e[1:]):
        for k, (F, kind, pf, tr, w) in wear.garments(s, B.slab(a, b), H.slab(a, b), B, SF, names).items():
            if k not in out: G = object.__new__(Field); G.lo, G.h, G.n, G.ax = B.lo, B.h, B.n, B.ax; G.d = np.empty(B.n, np.float16); out[k] = (G, kind, pf, tr)
            if w and k not in keep_: w.F = out[k][0]; w.lab = np.zeros(B.n, np.uint8); w.pid = np.zeros(B.n, np.uint8); keep_[k] = w
            out[k][0].d[a:b] = np.clip(F.d, -3*B.h, 3*B.h)/B.h
            if w:
                mp = np.array([keep_[k].id(q) for q in w.names], np.uint8); keep_[k].lab[a:b] = mp[F.lab]; keep_[k].pid[a:b] = F.pid
        del F
    for k in keep_: out[k][0].wear = keep_[k]
    return out
def hard_of(w, F, P):
    """Which points belong to a hard piece, by what the piece is and not by its paint: rust and flaking do not make a plate soft."""
    i = np.clip(np.round((P-F.lo)/F.h).astype(int), 0, np.array(F.n)-1); return w.pid[i[:, 0], i[:, 1], i[:, 2]].astype(int)      # 0 = cloth, else the number of the rigid part
def salvage(s, body, n, F, kd, pf, tr):
    """Orrun metal is scrap: armour and helmet are recut into plates, boots and knee pads only get the material."""
    if n not in ('light_armor', 'heavy_armor', 'helmet', 'boots', 'pants'): return n, F, kd, pf, tr
    q = scrap.Scrap(s, n, body, dict(heavy_armor=.135, light_armor=.110, helmet=.085).get(n, .09)); q.dk, q.ac = np.array(PAL['orrun']['dk'], 'f'), np.array(PAL['orrun']['ac'], 'f')
    if n in ('light_armor', 'heavy_armor', 'helmet'): F.scrap = q
    def pants(P, N):
        col, ro, me, em, msk = [np.array(x, 'f') for x in pf(P, N)]; k = me > .05; v = nz(P, 60)+.6*nz(P, 170, 3); col[k] = np.where((v[k] > .55)[:, None], (.075, .070, .066), np.where((v[k] > -.1)[:, None], (.125, .050, .024), (.055, .024, .014))); ro[k] = .85; return col, ro, me, em, msk
    return n, F, 'cloth' if n == 'pants' else 'scrap', pants if n == 'pants' else q.paint(pf), {'heavy_armor': 36000, 'light_armor': 24000, 'helmet': 9000}.get(n, tr)
def ruin(s, n, F, kd, pf, tr):
    myxil.tear(s, F, n) if n != 'heavy_armor' else None; return n, F, kd, myxil.rot(s, pf), int(tr*1.3)
def fungus(s, obs, draft, g=None):
    """the parasite is its own mesh and material, so its colour can be changed without touching the host"""
    o, at = (g or myxil.host(s, obs)).object(s.name+'_fungus'); setattrs(o, *at); m = cmat(o.name, 'fungus'); m['emit'] = [1, 1, 1]; m['emit_s'] = 3.; o.data.materials.append(m)
    if not draft: unwrap(o, .002, 80); bake(o, 2048, os.path.join(OUT, 'characters', 'textures', s.name), samples=(8, 16, 8))
    return o
def hairdo(s, lk, draft, tag='hair'):
    V_, F_, col, ro, me_, lc = lk; me = bpy.data.meshes.new(s.name+'_'+tag); me.from_pydata(V_.tolist(), [], F_); o = bpy.data.objects.new(s.name+'_'+tag, me); bpy.context.scene.collection.objects.link(o); n = len(V_)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); setattrs(o, col, ro, me_, np.zeros((n, 3)), np.zeros(n)); me.attributes.new('lc', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', lc.astype('f').ravel()); me.materials.append(cmat(o.name, 'lock'))
    if not draft: unwrap(o, .002, 80); bake(o, 1024, os.path.join(OUT, 'characters', 'textures', s.name), samples=(8, 16, 8)); [me.attributes.remove(me.attributes[a]) for a in ('col', 'orm', 'emi', 'lc') if a in me.attributes]
    return o
def hands_free(armt, S, mx):
    e = None
    for tag, (a, b) in armt.items(): t2, r2, L2 = b; q = mx(.95*L2-t2, r2-.13*S); e = q if e is None else np.minimum(e, q)
    return e

def build(*a, **k):
    for _ in build_steps(*a, **k): pass
def build_steps(sp, sex, draft=False, parts=None, myx=False):
    """Generator: one piece per step, so an open Blender stays responsive between steps."""
    t0 = time.time(); reset(); s = Spec(sp, sex); s.myx = myx; s.name = f'myxil_{sp}'+('_female' if sex == 'female' else '') if myx else s.name; sp = s.sp; hv = dict(human=.0023, korrath=.0027, orrun=.0034, vexari=.0027, pyrran=.0027)[sp]*(1.6 if draft else 1); sp_ = 20 if draft else 64; rs_ = 640 if draft else 1000; B, H = sculpt(s, hv); S = s.S
    zc = dict(human=1.520, korrath=1.562, orrun=1.580, vexari=1.430, pyrran=1.565)[sp]*S+(.050*S if s.race == 'grumdar' else 0); vx_ = sp == 'vexari'; fh = (.0021 if draft else .00125 if not vx_ else .0014)*S; Bh, Hh = sculpt(s, fh, ((-.23*S, -.27*S, zc-.02*S), (.23*S, .24*S, 1.98*S)) if not vx_ else ((-.52*S, -.36*S, zc-.02*S), (.52*S, .37*S, 1.86*S)))      # the carapace and the shoulders reach above the cut
    if myx: myxil.infect(s, B); myxil.infect(s, Bh)
    raw = B.copy()
    if sp == 'korrath': raw.d = s.bare; s.bare = None; myxil.infect(s, raw) if myx else None
    if sp == 'vexari': raw.d = s.bare; s.bare = None      # clothes know nothing of carapace and thorns: they are cut open for them
    if sp == 'pyrran': raw.d = np.minimum(raw.d, (s.bare-.0115*S).astype('f')); s.bare = None
    X, Y, Z = B.grid(); G = np.stack(np.broadcast_arrays(X, Y, Z), -1) if 0 else None
    ax = np.abs(X)/S/s.W; z = Z/S; u = ((z < 1.015)*(z > .80)*(ax < .215)*(sp != 'vexari')); B.d = B.d-np.where(u, .0028*S, 0).astype('f')
    if s.f and sp != 'vexari': u = (z > 1.245)*(z < 1.395)*(ax < .172); B.d = B.d-np.where(u, .0028*S, 0).astype('f')
    if sp == 'korrath':   # belly scutes
        k = np.where((Y < -.02*S) & (ax < .10) & (z > 1.02) & (z < 1.45), 1, 0); B.d = (B.d+k*.0022*S*(np.abs(np.sin(Z*(np.pi/.036/S))) < .22)).astype('f')
    arm = rig(s); kind = races.KINDS.get(s.race) or dict(human='skin', korrath='scales', orrun='hide')[sp]; jobs = [('body', B, kind, myxil.rot(s, lambda P, N: paint_body(s, P, N), True) if myx else lambda P, N: paint_body(s, P, N), 30000 if sp == 'human' else 42000)]
    lk = {}; mn_ = races.manes(s) if s.race in races.R else ['hair'] if sp != 'korrath' else []
    if mn_: t_ = Bh.mesh('scalp'); vt_ = verts(t_); ok_ = np.linalg.norm(vt_-np.array((.075*s.hq, -.020*s.hq, s.hc+.065*s.hq)), axis=1) > (.092*s.hq if myx else -1); nt_ = normals(t_); lk = {k_: (setattr(s, 'mane', k_), locks.grow(s, Hh, Bh, vt_[ok_], nt_[ok_]))[1] for k_ in mn_}; m_ = t_.data; bpy.data.objects.remove(t_); bpy.data.meshes.remove(m_)      # the colony has eaten the hair on its side
    hr = None; parts = (('pants', 'boots', 'heavy_armor') if sp == 'orrun' else ('worn_top', 'pants', 'boots')) if myx else parts
    if hr is not None:
        hc = dict(human=(.045, .026, .015) if not s.f else (.10, .035, .016), orrun=(.16, .085, .040) if not s.f else (.30, .26, .20))[sp]
        def phr(P, N, hc=hc):
            n = len(P); a = np.arctan2(P[:, 0], P[:, 1]); col = np.array(hc)*(1+.35*np.sin(a*46+(P[:, 2]-s.hc)/s.hq*60)+.25*nz(P, 60))[:, None]; em = np.zeros((n, 3)); ro = np.full(n, .62); me = np.zeros(n)
            if sp == 'orrun': b = (P[:, 2] < s.hc-.226*s.hq)*(P[:, 1] > 0); col[b] = (.60, .36, .12); me[b] = .9; ro[b] = .4
            return np.clip(col, 0, 1), ro, me, em, np.zeros(n)
        hr.d = np.maximum(hr.d, -(H.d+.004*S)).astype('f'); jobs.append(('hair', hr, 'hair', phr, 5000))
    del H, Hh, hr, B; obs = {}; todo = None; late = True   # clothes are computed only after the body has been baked and freed
    while jobs or late:
        if not jobs:
            if todo is None: todo = [k for k in ('worn_top', 'pants', 'boots', 'light_armor', 'heavy_armor', 'helmet', 'backpack') if not parts or k in parts]
            if not todo: late = False; continue
            yield todo[0]; k_ = todo.pop(0); jobs = [(k, *v) for k, v in garments_lean(s, raw, raw, 24, names=(k_,)).items() if k == k_]; jobs = [ruin(s, *j) for j in jobs] if myx else jobs; continue
        yield 'mesh'
        n, F, kd, pf, tr = jobs.pop(0)
        if sp == 'vexari' and n != 'body': import vexari; vexari.cover(s, F, n != 'helmet')
        if hasattr(F, 'scrap'): F.scrap.carve(F)
        hi = F.mesh(f'{s.name}_{n}_hi'); F.d = None; mod(hi, 'SMOOTH', factor=.5, iterations=8 if n == 'hair' else 2); lo0 = None
        if n == 'body':
            if not draft: lo0 = hi.data.copy()
            top = Bh.mesh('top'); mod(top, 'SMOOTH', factor=.5, iterations=2); trim(top, zc-max(.002*S, hv*1.25), 1); trim(hi, zc, -1); hi = join([hi, top], hi.name); Bh = None
        P = verts(hi)
        if len(P) == 0: print('[EMPTY]', s.name, n, flush=True); continue
        N = normals(hi); at = pf(P, N); setattrs(hi, *at); mt = cmat(f'{s.name}_{n}', kd); mt['emit'] = [1, 1, 1]; mt['emit_s'] = 3.; hi.data.materials.append(mt)
        if not at[3].any(): del mt['emit']; 
        # drop loose crumbs
        if draft: hi.name = f'{s.name}_{n}'; obs[n] = hi; continue
        lo = bpy.data.objects.new(f'{s.name}_{n}', lo0 or hi.data.copy()); lo.data.name = lo.name; bpy.context.scene.collection.objects.link(lo); mod(lo, 'DECIMATE', ratio=min(1, 4*tr/tris(lo))); crumbs(lo); mod(lo, 'DECIMATE', ratio=min(1, tr/tris(lo))); crumbs(lo)
        if lo0 or n in ('light_armor', 'heavy_armor'): mod(lo, 'SHRINKWRAP', target=hi, wrap_method='NEAREST_SURFACEPOINT')
        for a in ('col', 'orm', 'emi'):
            if a in lo.data.attributes: lo.data.attributes.remove(lo.data.attributes[a])
        for pg in lo.data.polygons: pg.use_smooth = True
        yield 'bake'
        unwrap(lo, .003, 72, (zc, 2.3) if n == 'body' else None); bake(lo, 2048 if n in ('body', 'heavy_armor') or (kd == 'scrap' and n in ('light_armor', 'helmet')) else 1024, os.path.join(OUT, 'characters', 'textures', s.name), high=hi, ext=(.004 if n in ('body', 'heavy_armor', 'light_armor') else .006)*S, samples=(8, 16, 8)); hm = hi.data; bpy.data.objects.remove(hi); bpy.data.meshes.remove(hm)
        skin(s, lo, arm, {'helmet': ('head',), 'hair': ('head',)}.get(n), on=obs.get('body') if n in ('worn_top', 'pants', 'boots', 'light_armor', 'heavy_armor') else None); obs[n] = lo
        if sp == 'vexari' and n == 'body': import vexari; vexari.stiff(s, lo)
        if n in ('light_armor', 'heavy_armor'): q_ = pf(verts(lo), normals(lo)); print('  rigid plates', (lambda g: rigid(lo, g > 0, s, g))(hard_of(F.wear, F, verts(lo))) if hasattr(F, 'wear') else rigid(lo, (np.asarray(q_[2]) > .3) | (np.asarray(q_[4]) > .9), s), flush=True)
        print(f'  {s.name} {n} tris={tris(lo)} {time.time()-t0:.0f}s', flush=True)
    for k_, l_ in lk.items(): obs[k_] = hairdo(s, l_, draft, k_); None if draft else skin(s, obs[k_], arm, ('head',)); print(f'  {s.name} {k_} tris={tris(obs[k_])}', flush=True)
    if myx: obs['fungus'] = fungus(s, obs, draft); None if draft else skin(s, obs['fungus'], arm); print(f'  {s.name} fungus tris={tris(obs["fungus"])} {time.time()-t0:.0f}s', flush=True)
    yield 'export'
    if s.race in races.R: races.reshape(s, obs, arm)
    base = ['body', 'hair', 'beard']; sets = {'host': list(obs)} if myx else {'base': base, 'worn': base+['worn_top', 'pants', 'boots'], 'light': base+['pants', 'boots', 'light_armor', 'backpack'], 'heavy': ['body', 'beard', 'pants', 'boots', 'heavy_armor', 'helmet']}
    dd = os.environ.get('PM_DRAFT', OUT) if draft else os.path.join(OUT, '_previews', 'characters')
    if not draft:
        export_glb([arm]+list(obs.values()), os.path.join(OUT, 'characters', s.name+'.glb')); import weights; print('  cloth weights eased', weights.patch(os.path.join(OUT, 'characters', s.name+'.glb')), flush=True); d = verts(obs['body']); json.dump(dict(name=s.name, category='characters', tris={k: tris(o) for k, o in obs.items()}, texture='2048 body/heavy_armor, 1024 rest', size_m=[round(float(x), 3) for x in d.max(0)-d.min(0)], bones=len(arm.data.bones), parts=list(obs)), open(os.path.join(SRC, 'info', s.name+'.json'), 'w'))
    for k, l in sets.items():
        l = [obs[x] for x in l if x in obs]; studio(l, os.path.join(dd, f'{s.name}_{k}.jpg'), res=rs_, az=-28, el=13, samples=sp_, lens=85)
    studio([obs[x] for x in ('body', 'hair') if x in obs], os.path.join(dd, f'{s.name}_face.jpg'), res=900, az=-28, el=4, samples=48, lens=85) if 0 else face(s, obs, os.path.join(dd, f'{s.name}_face.jpg'))
    studio([obs[x] for x in sets.get('light', sets.get('host')) if x in obs], os.path.join(dd, f'{s.name}_back.jpg'), res=rs_, az=150, el=14, samples=sp_, lens=85); print(f'[char] {s.name} {time.time()-t0:.0f}s', flush=True)
def crumbs(o, keep=.004):
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); isl = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); g = []
        while st:
            a = st.pop(); g.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        isl.append(g)
    vol = lambda g: sum(f.calc_center_median().dot(f.normal)*f.calc_area() for f in {f for v in g for f in v.link_faces})      # < 0: a bubble inside the material, never visible
    bm.normal_update(); big = max(len(g) for g in isl); bad = [v for g in isl if len(g) < max(12, big*keep) or (len(g) < big*.2 and all(not e.is_boundary for v in g for e in v.link_edges) and vol(g) < 0) for v in g]; bmesh.ops.delete(bm, geom=bad, context='VERTS'); bm.to_mesh(o.data); bm.free()
def trim(o, z, side):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.z-z)*side < 0], context='VERTS'); bm.to_mesh(o.data); bm.free()
def facetest(sp, sex, h=.00125):
    reset(); s = Spec(sp, sex); S = s.S; zc = dict(human=1.520, korrath=1.562, orrun=1.580)[sp]*S; B, H = sculpt(s, h*S, ((-.23*S, -.27*S, zc-.02*S), (.23*S, .24*S, 1.98*S))); o = B.mesh('head'); mod(o, 'SMOOTH', factor=.5, iterations=2); trim(o, zc, 1); P = verts(o); setattrs(o, *paint_body(s, P, normals(o))); m = cmat('h', dict(human='skin', korrath='scales', orrun='hide')[sp]); m['emit'] = [1, 1, 1]; o.data.materials.append(m)
    for az in (0, -38, -90): studio([o], os.path.join(os.environ['PM_DRAFT'], f'{s.name}_f{abs(az)}.jpg'), res=800, az=az, el=4, samples=32, lens=85, ground=False)
    print('[char]', s.name, flush=True)
def face(s, obs, path):
    vx_ = s.sp == 'vexari'; zf_ = 1.50*s.S if s.race not in races.R else float(races.deform(s, [(0, 0, 1.50*s.S)])[0, 2])-(.17*s.S if vx_ else 0)
    c = []
    for n in ('body', 'hair', 'beard', 'fungus'):
        if n not in obs: continue
        o = obs[n]; me = o.data.copy(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < zf_ or abs(v.co.x) > (.20 if not vx_ else .30)*s.S or v.co.y > .24*s.S], context='VERTS'); bm.to_mesh(me); bm.free(); k = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(k); c.append(k)
    studio(c, path, res=900, az=-32, el=6, samples=48, lens=85, ground=False); [bpy.data.objects.remove(k) for k in c]
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:]; dr = 'draft' in a
    for x in a:
        if x == 'draft': continue
        if 'facetest' in a:
            if x != 'facetest': facetest(*x.split('_')[:2])
            continue
        try:
            if x == 'myxil': import myxil_core; myxil_core.build(dr); continue
            if x.startswith('myxil_'): build(x.split('_')[1], 'female' if x.endswith('_female') else 'male', draft=dr, myx=True); continue
            build(*x.split('_')[:2], draft=dr)
        except Exception: import traceback; traceback.print_exc(); print('[FAIL]', x, flush=True)
