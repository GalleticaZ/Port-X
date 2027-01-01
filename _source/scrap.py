"""Orrun gear is built from salvage: mismatched rusted plates, weld beads, rivets, rust holes and welded-on junk.
Voxel part (armour) + mesh part (weapons, buildings). The rust itself is a shader shared by both (pmcore.rust_nodes)."""
from pmcore import *
nrm_ = lambda v: np.asarray(v, 'f')/np.linalg.norm(v)
def hsh(a, b=0): return np.modf(np.abs(np.sin(np.asarray(a)*12.9898+np.asarray(b)*78.233+3.1)*43758.5453))[0]
def _nz(P, f, sd=0):
    x, y, z = P[..., 0]*f+sd, P[..., 1]*f+sd*1.7, P[..., 2]*f-sd; return (np.sin(x*1.3+2*np.sin(y*.9+z*.4))+np.sin(y*1.7+2*np.sin(z*1.1+x*.3))+np.sin(z*1.5+2*np.sin(x*.8+y*.5)))/3
def thin(P, r, rng, cap=4000):
    """greedy point thinning with spacing r"""
    P = P[rng.permutation(len(P))[:60000]]; out = []
    while len(P) and len(out) < cap: p = P[0]; out.append(p); P = P[((P-p)**2).sum(1) > r*r]
    return np.array(out, 'f').reshape(-1, 3)
# col, metal, roughness, rust amount
MATC = [((.23, .085, .034), .25, .85, 1.0), ((.105, .095, .090), .9, .55, .56), ((.33, .028, .018), .1, .6, .52), ((.46, .43, .38), .1, .65, .52), ((.42, .23, .045), .1, .62, .54), ((.27, .27, .265), .95, .5, .42)]
PROB = np.cumsum([.33, .37, .12, .07, .06, .05])

class Scrap:
    def __init__(s, sp, key, body, spacing):
        s.sp, s.key, s.body, s.r = sp, key, body, spacing*sp.S; s.rng = np.random.default_rng(sum(map(ord, key))+(7 if sp.f else 0)); s.riv = np.zeros((0, 3), 'f')
    def near(s, P):
        n = len(P); i1 = np.empty(n, 'i4'); i2 = np.empty(n, 'i4'); e = np.empty(n, 'f'); C = s.C      # box metric: straight sheet-metal cuts instead of organic cells
        for a in range(0, n, 40000):
            Q = P[a:a+40000]; D = np.abs(Q[:, 0:1]-C[:, 0]); np.maximum(D, np.abs(Q[:, 1:2]-C[:, 1]), out=D); np.maximum(D, np.abs(Q[:, 2:3]-C[:, 2])*.8, out=D); r = np.arange(len(Q)); k = D.argmin(1); d1 = D[r, k].copy(); D[r, k] = 9e9; j = D.argmin(1)
            i1[a:a+len(Q)], i2[a:a+len(Q)] = k, j; e[a:a+len(Q)] = (D[r, j]-d1)*.5
        return i1, i2, e
    def pair(s, i, j): return hsh(np.minimum(i, j), np.maximum(i, j))
    def surf(s, F, x, z, side=-1):
        """y of the outer surface at (x, z), seen from the front (-1) or the back (+1)"""
        i, k = int((x-F.lo[0])/F.h), int((z-F.lo[2])/F.h); w = np.where(F.d[i, :, k] < 0)[0]; return None if not len(w) else float(F.ax[1][w[0] if side < 0 else w[-1]])
    def disc(s, F, c, n, r, th, teeth=0, hole=0.):
        c, n = np.array(c, 'f'), nrm_(n); u = nrm_(np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0))); v = np.cross(n, u); sl, X, Y, Z = F.block(c-r*1.25, c+r*1.25, .03); x, y, z = X-c[0], Y-c[1], Z-c[2]
        a, b, w = (x*q[0]+y*q[1]+z*q[2] for q in (u, v, n)); rr = np.sqrt(a*a+b*b); R_ = r*(1+(.09*np.clip(3*np.cos(np.arctan2(b, a)*teeth), -1, 1) if teeth else 0)); e = np.maximum(rr-R_, np.abs(w)-th)
        if hole: e = np.maximum(e, hole*r-rr)
        F.op(sl, e, 0, 'add')
    def carve(s, F):
        """cut the armour into salvage plates"""
        sp, S, h, rng = s.sp, s.sp.S, F.h, s.rng; F.d = F.d.astype('f'); F.d *= h
        s.junk(F); idx = np.argwhere(np.abs(F.d) < 2.9*h).astype('i4'); P = F.lo+idx.astype('f')*h; v = F.d[idx[:, 0], idx[:, 1], idx[:, 2]]
        joint = np.zeros(len(P), bool); v0 = v.copy()      # clearance between two rigid parts: no bead, bent sheet or rivet may weld it shut again
        if hasattr(F, 'wear'):
            pid = F.wear.pid; g0 = pid[idx[:, 0], idx[:, 1], idx[:, 2]]; top = np.array(pid.shape)-1
            for a in range(3):
                for q in (-5, -3, -1, 1, 3, 5): J_ = idx.copy(); J_[:, a] = np.clip(J_[:, a]+q, 0, top[a]); g1 = pid[J_[:, 0], J_[:, 1], J_[:, 2]]; joint |= (g1 != g0) & (g1 > 0) & (g0 > 0)
        s.C = thin(P[np.abs(v) < h*.6], s.r, rng); i, j, e = s.near(P); lim = {'heavy_armor': (.022, .026), 'light_armor': (.0165, .0215)}.get(s.key, (-9, -8)); bd = s.body.sample(P)/S if lim[0] > 0 else 1.; m = np.clip((bd-lim[0])/(lim[1]-lim[0]), 0, 1); q = s.pair(i, j)
        off = (hsh(np.arange(len(s.C)), 5)*(2.9 if s.key != 'helmet' else 1.8)-(1.2 if s.key != 'helmet' else 0))*h; v = v-off[i]*m*np.clip(e/(.004*S), 0, 1)
        gap = q < .68; v = v+m*np.where(gap, (2.0 if s.key != 'helmet' else 1.0)*h*np.clip(1-e/(.0042*S), 0, 1), -(1.1+.7*_nz(P, 230/S))*h*np.exp(-(e/(.0040*S))**2)); v = v+m*1.3*h*np.clip(_nz(P, 26/S, 3)-.42, 0, 1)*2
        out = P[(np.abs(v) < h*.7)*(m > .95)]; H = thin(out, .10*S, rng)
        for k in range(0, len(H), 7 if s.key != 'helmet' else 99):     # rust-through holes: a cluster of ragged bites
            for _ in range(4): c = H[k]+rng.normal(0, .010*S, 3); r = rng.uniform(.005, .011)*S; dd = np.linalg.norm(P-c, axis=1)+.003*S*_nz(P, 200/S); v = np.maximum(v, r-dd)
        v = np.where(joint, np.maximum(v, v0), v); F.d[idx[:, 0], idx[:, 1], idx[:, 2]] = v; c = (~joint)*(np.abs(v) < h*.6)*(m > .95)*(np.abs(e-.0135*S) < h*.6)*(q > .22); s.riv = thin(P[c], .031*S, rng)
        for p in s.riv: F.ell(tuple(p), .0060*S, 0, mir=False)
    def junk(s, F):
        sp, S, J, rng = s.sp, s.sp.S, s.sp.J, s.rng; W = sp.W; T = sp.T; f = lambda x, z, d=-1: s.surf(F, x, z, d)
        def patch(x, z, w, h, rot, d=-1):
            y = f(x, z, d)
            if y is None: return
            e = .012*S; ya, yb = f(x+e, z, d), f(x-e, z, d); yaw = math.degrees(math.atan2((ya or y)-(yb or y), 2*e)); F.box((x, y-.001*S*-d, z), (w*S, .013*S, h*S), .002*S, 0, rot=(rng.uniform(-6, 6), rot, yaw), mir=False)
        if s.key == 'heavy_armor':
            a = np.array(J['shoulder']); r = .094*S*T; n = nrm_((.55, -.50, .62)); s.disc(F, a+n*(r+.004*S), n, .062*S, .010*S, 11); s.disc(F, a+n*(r+.014*S), n, .026*S, .010*S); s.disc(F, a+n*(r+.024*S), n, .012*S, .008*S, 0)
            for k in range(4): b = np.array(J['shoulder'])*(-1, 1, 1)+np.array((-.03-.022*k, -.05+.03*k, .10))*S; F.cap(tuple(b), tuple(b+np.array((-.030-.012*k, -.02+.012*k, .105-.012*k))*S), .0075*S, .0060*S, 0, mir=False)     # rebar
            for x, z, w, h, t in ((-.085, 1.385, .10, .07, 14), (.095, 1.285, .085, .075, -22), (-.055, 1.135, .11, .05, 8), (.03, 1.02, .07, .05, -12)): patch(x*S*W, z*S, w, h, t)
            for x, z, w, h, t in ((.10, 1.40, .11, .09, 10), (-.09, 1.19, .12, .08, -15)): patch(x*S*W, z*S, w, h, t, 1)
            for k, x in enumerate((-.105, -.066)):           # exhaust stacks on the back
                y = (f(x*S*W, 1.32*S, 1) or .15*S)+.014*S; F.cap((x*S*W, y, 1.16*S), (x*S*W, y+.012*S, (1.60+.05*k)*S), .0155*S, .0155*S, 0, mir=False); F.ell((x*S*W, y+.012*S, (1.605+.05*k)*S), .0115*S, 0, mode='sub', mir=False); [s.disc(F, (x*S*W, y+.004*S, z*S), (0, 0, 1), .021*S, .006*S) for z in (1.22, 1.40, 1.53)]
            kn = J['knee']; hp = J['hip']; x = (kn[0]+hp[0])/2; zt = kn[2]*.45+hp[2]*.55; [patch(q*x+.01*S, zt+dz*S, .085, .07, 12*q) for q, dz in ((1, .02), (-1, -.04))]; y = f(-x, zt-.06*S)
        elif s.key == 'light_armor':
            for x, z, w, h, t in ((-.07, 1.37, .085, .06, 16), (.075, 1.27, .09, .06, -14), (.0, 1.12, .10, .045, 6)): patch(x*S*W, z*S, w, h, t)
            a = np.array(J['shoulder']); n = nrm_((.55, -.50, .62)); s.disc(F, a+n*(.071*S*T+.006*S), n, .042*S, .009*S, 9); s.disc(F, a+n*(.071*S*T+.014*S), n, .016*S, .008*S)
        elif s.key == 'helmet':
            q, z0 = sp.hq, sp.hc
            for x in (-.054, -.018, .018, .054):          # welded cage in front of the visor
                y0, y1 = f(x*q, z0+.036*q), f(x*q, z0-.030*q)
                if y0 and y1: ym = min(y0, y1); F.cap((x*q, y0, z0+.040*q), (x*q, ym-.006*q, z0+.004*q), .0042*q, None, 0, mir=False); F.cap((x*q, ym-.006*q, z0+.004*q), (x*q, y1, z0-.034*q), .0042*q, None, 0, mir=False)
            s.disc(F, (.104*q, .012*q, z0+.004*q), (1, 0, .1), .036*q, .012*q, 8); s.disc(F, (-.106*q, .012*q, z0+.004*q), (1, 0, 0), .030*q, .012*q); y = f(-.045*q, z0+.075*q); F.box((-.045*q, (y or -.08*q), z0+.075*q), (.055*q, .014*q, .040*q), .002*q, 0, rot=(-38, 14, -18), mir=False)
    def paint(s, pf):
        def fn(P, N):
            S = s.sp.S; col, ro, me, em, msk = [np.array(x, 'f') for x in pf(P, N)]; c = s.dk; gl = em.sum(1) > 0; zz = P[:, 2]/S; under = (np.abs(col-c).sum(1) < .004)*(np.abs(me-.2) < .02); bone = np.zeros(len(P), bool)
            if s.key == 'heavy_armor': bone = (zz > 1.565)*(np.abs(P[:, 0]) > .15*S)
            if s.key == 'helmet': bone = me == 0
            metal = ((me > .05)*(~under)+bone+(np.abs(col-s.ac).sum(1) < .01)) > 0; metal &= ~gl
            if s.key == 'heavy_armor': metal |= under*(s.body.sample(P)/S > .024)
            i, j, e = s.near(P) if hasattr(s, 'C') else s.grid(P); h1, h2 = hsh(i, 1), hsh(i, 2); k = np.searchsorted(PROB, h1).clip(0, 5); T = [np.array([m[a] for m in MATC], 'f') for a in range(4)]; var = (.78+.44*h2)[:, None]
            col = np.where(metal[:, None], T[0][k]*var, col); me = np.where(metal, T[1][k], me); ro = np.where(metal, T[2][k], ro); rust = np.where(metal, T[3][k], 0.)
            if hasattr(s, 'C'):
                q = s.pair(i, j); w = metal*(q >= .68)*(e < .0040*S); hz = metal*np.isin(k, (4,))*(h2 > .35); st = np.modf(np.abs((P[:, 0]+P[:, 2])/(.034*S)))[0] > .5; col = np.where((hz*st)[:, None] > 0, .022, col)
                col = np.where(w[:, None], np.array((.085, .076, .072))*(1+.35*_nz(P, 120/S))[:, None], col); me = np.where(w, .85, me); ro = np.where(w, .45, ro); rust = np.where(w, .50, rust)
                for a in range(0, len(P), 100000):
                    if len(s.riv): Q = P[a:a+100000]; d = ((Q*Q).sum(1)[:, None]+(s.riv**2).sum(1)-2*Q@s.riv.T).min(1); o = metal[a:a+100000]*(d < (.0072*S)**2); col[a:a+100000][o] = (.13, .115, .105); me[a:a+100000][o] = .9; rust[a:a+100000][o] = .46
            if s.key != 'helmet':          # most light strips are dead; the chest core survives
                core = (np.abs(P[:, 0]) < .03*S)*(zz > 1.30)*(zz < 1.39); dead = gl*(h2 < .6)*(~core); em[dead] = 0; col[dead] = (.03, .026, .022); ro[dead] = .35
            return np.clip(col, 0, 1), ro, me, em, rust.astype('f')
        return fn
    def grid(s, P): g = np.floor(P/(.09*s.sp.S)).astype(int); i = np.abs(g[:, 0]*7+g[:, 1]*13+g[:, 2]*29); return i, i, np.ones(len(P), 'f')

# ------------------------------------------------------------------ mesh kit for weapons and buildings
SWAP = dict(teal=['s_rust', 's_rust', 's_iron', 's_teal', 's_rust', 's_mustard'], white=['s_rust', 's_iron', 's_cream', 's_rust'], graphite=['s_iron', 's_rust'], iron=['s_iron', 's_rust'], iron_dark=['s_iron'], alu=['s_iron', 's_rust', 's_cream'], blue=['s_teal', 's_rust'],
            orange=['s_mustard', 's_rust'], carbon=['s_iron', 's_rust'], steel=['s_steel'], copper=['s_copper'], gunmetal=['s_iron'], cyan=['amber'], redglow=['amber'], plasma=['amber'])
def weld(p, q, r=.012, m='s_weld', wob=.25):
    p, q = Vector(p), Vector(q); n = max(4, int((q-p).length/(r*.9))); return tube([p.lerp(q, i/n)+Vector([R.uniform(-1, 1)*r*wob for _ in range(3)]) for i in range(n+1)], [r*(1 if i % 2 else .72) for i in range(n+1)], m, 6, raw=True)
def jag(w, h, k=.12):
    """irregular hand-cut plate outline"""
    j = lambda: R.uniform(-k, k)*min(w, h); c = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]; o = []
    for i, (a, b) in enumerate(zip(c, c[1:]+c[:1])):
        o.append((a[0]+j(), a[1]+j()))
        if R.random() < .5: t = R.uniform(.35, .65); o.append((a[0]+(b[0]-a[0])*t+j()*.4, a[1]+(b[1]-a[1])*t+j()*.4))
    return o
def patch(w, h, M=None, th=.02, m=None, riv=True, b=.004):
    """salvaged plate facing -Y with rivets or a weld bead; M places it"""
    m = m or R.choice(('s_rust', 's_rust', 's_iron', 's_teal', 's_cream', 's_mustard')); o = jag(w, h); s = min(w, h)
    with track() as g:
        extrude(o, th, m=m, b=b, seg=1)
        if riv: rivets([(x*.80, -th/2, z*.80) for x, z in o], s*.045, 's_iron')
        else: [weld((a[0], -th*.35, a[1]), (c[0], -th*.35, c[1]), s*.03) for a, c in zip(o, o[1:]+o[:1])]
    return group_xf(g.o, M) if M is not None else g.o
def corr(w, h, M=None, m=None, pitch=.09, amp=.018, th=.008):
    """corrugated sheet facing -Y, bent and torn at the edges"""
    m = m or R.choice(('s_rust', 's_rust', 's_iron', 's_teal', 's_cream')); sd = R.uniform(0, 99); n = max(8, int(w/pitch*6))
    def f(u, v): e = .035*mnoise.noise(Vector((u*9, sd, round(v)*5))) if v in (0, 1) else 0; return ((u-.5)*w, amp*math.sin(u*w/pitch*6.2832)+.05*w*mnoise.noise(Vector((u*1.5, v*1.5, sd))), (v-.5)*h+e)
    o = sheet(f, n, 6, th, m); return group_xf([o], M) if M is not None else [o]
def ibeam(p, q, w=.16, m='s_rust'):
    p, q = Vector(p), Vector(q); d = q-p
    with track() as g: [box((w, w*.14, d.length), (0, s*w*.45, d.length/2), m=m, b=w*.02) for s in (-1, 1)]; box((w*.14, w*.9, d.length), (0, 0, d.length/2), m=m, b=w*.02)
    return group_xf(g.o, Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
def pipe(p, q, r=.07, m='s_rust'): d = Vector(q)-Vector(p); return [rod(p, q, r, m, seg=14)]+[rod(Vector(p)+d*t-d.normalized()*r*.3, Vector(p)+d*t+d.normalized()*r*.3, r*1.25, 's_iron', seg=10) for t in (.12, .88)]
def cog(r, th, M=None, n=12, m='s_rust'):
    pts = []
    for i in range(n): pts += [(math.cos((i+k)/n*6.2832)*r*q, math.sin((i+k)/n*6.2832)*r*q) for k, q in ((0, .84), (.22, 1.), (.5, 1.), (.72, .84))]
    with track() as g: extrude(pts, th, m=m, b=r*.02, seg=1); cyl(r*.34, th*1.8, rot=(90, 0, 0), m='s_iron', seg=8); [cyl(r*.07, th*1.4, (math.cos(a)*r*.6, 0, math.sin(a)*r*.6), (90, 0, 0), 's_iron', seg=6) for a in [i*1.2566 for i in range(5)]]
    return group_xf(g.o, M) if M is not None else g.o
