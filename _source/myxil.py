"""Myxil: parasitic fungal colony, after guias/referencia_infectados: fine mycelium, orange caps and tiered shelves, lit bulbs, rotten clothes.
CAPS = False removes every mushroom cap and leaves mycelium, shelves and bulbs.
infect()/tear()/rot() ruin a host sculpted by characters.py; Growth builds the fungus itself as one separate mesh, so its colour can be changed."""
from pmcore import *
from mathutils.bvhtree import BVHTree
from scrap import _nz as nz
CAPS = True
PALE, PLUM, FLESH, GLOW = np.array((.47, .345, .195)), np.array((.105, .062, .032)), np.array((.30, .070, .050)), np.array((1., .33, .030))      # root ochre, bark, raw muscle, amber light
V3 = lambda a: np.asarray(a, 'f')
def unit(v): v = np.asarray(v, float); return v/(np.linalg.norm(v)+1e-9)
def sg(P, a, b): a, b = V3(a), V3(b); ab = b-a; t = np.clip((P-a)@ab/float(ab@ab), 0, 1); return np.linalg.norm(P-a-t[:, None]*ab, axis=1), t

# ------------------------------------------------------------------ host body
def centres(s):
    """growth centres: (point, radius of influence), asymmetric on purpose; metres"""
    J, S, q, z0 = s.J, s.S, s.hq, s.hc; m = lambda k, sx=1, d=(0, 0, 0): V3(J[k])*(sx, 1, 1)+V3(d)*S
    L = [(V3((.055*q, -.055*q, z0+.045*q)), .13*S), (m('shoulder', 1, (.0, -.01, .05)), .15*S), (m('chest', 1, (-.05, -.10, .02)), .15*S), (V3((.045*S, -.03*S, 1.50*S)), .09*S), (m('wrist', 1, (-.06, .0, .06)), .09*S), (m('chest', 1, (.03, .11, .02)), .19*S), (m('elbow', -1, (0, 0, .02)), .10*S), (m('knee', 1, (.0, -.04, .10)), .11*S), (m('waist', -1, (-.11, -.02, .0)), .09*S)]
    if s.sp == 'orrun': L.append((V3(J['shoulder2'])*(-1, 1, 1)*.58+V3(J['elbow2'])*(-1, 1, 1)*.42, .12*S))
    if s.sp == 'korrath': L.append((V3(s.tail[2])+(0, 0, .06*S), .16*S))
    return L
def infl(s, P, k=1.): w = np.zeros(len(P), 'f'); [np.maximum(w, np.exp(-((P-c)**2).sum(1)/(r*k)**2), out=w) for c, r in centres(s)]; return w
def strands(s, P):
    """exposed muscle: (where 0..1, fibre height 0..1). The whole left arm is flayed, plus patches around the growths"""
    J, S = s.J, s.S; A, B, C = (V3(J[k]) for k in ('shoulder', 'elbow', 'wrist')); d1, t1 = sg(P, A, B); d2, t2 = sg(P, B, C+(C-B)*.75); lo = d2 < d1; ax = np.where(lo[:, None], unit(C-B), unit(B-A)); Q = P-np.where(lo[:, None], B, A); Q = Q-(Q*ax).sum(1)[:, None]*ax; n = nz(P, 11/S, 17)
    ang = np.arctan2(Q[:, 1], Q[:, 2]); t = np.where(lo, 1+t2, t1); f1 = np.sin(ang*9+t*5+2.2*n); arm = (np.minimum(d1, d2) < .10*S)*np.clip((t-.10)/.22, 0, 1)*np.clip((1.62-t)/.25, 0, 1)*(P[:, 0] > .17*S)
    f2 = np.sin((P[:, 0]*.75-P[:, 2]*.62+P[:, 1]*.3)*np.where(P[:, 2] > 1.50*S, 430, 190)/S+3.2*n+1.5*nz(P, 40/S, 3)); w = np.maximum(np.clip(arm*(.10+1.5*nz(P, 13/S, 29)), 0, 1), np.clip((infl(s, P, 1.15)-.30+.30*nz(P, 24/S, 41))*3.2, 0, 1)); w = w*np.clip((P[:, 2]/S-.12)/.1, 0, 1); hd_ = np.clip((P[:, 2]-s.hc+.115*s.hq)/(.03*s.hq), 0, 1); sd_ = np.clip((P[:, 0]/s.hq-.028+.014*nz(P, 60/S, 6))/.016, 0, 1)*np.clip(1.25-np.linalg.norm(P-V3((.078*s.hq, -.035*s.hq, s.hc+.020*s.hq)), axis=1)/(.092*s.hq), 0, 1)*1.6; w = w*(1-hd_)+np.clip(sd_, 0, .85)*hd_; f = np.where(arm > .05, f1, f2); return w.astype('f'), (.5+.5*f+.12*nz(P, 160/S)).clip(0, 1)
def cutarm(s, P):
    """signed distance to the lost lower right arm of the Orrun (negative = gone)"""
    J = {k: V3(J_)*(-1, 1, 1) for k, J_ in s.J.items()}; S = s.S; a, b, c = J['shoulder2'], J['elbow2'], J['wrist2']; u = unit(b-a); L = np.linalg.norm(b-a); t = (P-a)@u; d1, _ = sg(P, a, b); d2, _ = sg(P, b, c+(c-b)*.9)
    return np.minimum(np.maximum(d1-.12*S, .46*L-t+.010*S*nz(P, 60/S)), d2-.15*S)
def slabs(F, test, n=16):
    """indices of the selected voxels, a few planes at a time, so memory stays low"""
    for a in range(0, F.n[0], n):
        i = np.argwhere(test(F.d[a:a+n]))
        if len(i): i[:, 0] += a; yield i.astype('i4')
def infect(s, F):
    """starved, collapsed host: hollow ribs and limbs, open wounds, a lost arm on the Orrun"""
    J, S = s.J, s.S
    for i in slabs(F, lambda d: (d < .06*S) & (d > -.05*S)):
        P = F.lo+i.astype('f')*F.h; v = F.d[i[:, 0], i[:, 1], i[:, 2]]; z = P[:, 2]/S; ax = np.abs(P[:, 0])/S/s.W; Q = np.c_[np.abs(P[:, 0]), P[:, 1:]]; keep = np.ones(len(P), 'f')
        for t, *_, w in s.arms: keep = np.minimum(keep, np.clip((np.linalg.norm(Q-V3(J[w]), axis=1)/S-.02)/.10, 0, 1) if 1 else 1); keep *= ~((ax > J[w][0]/S/s.W-.005)*(np.linalg.norm(Q-V3(J[w]), axis=1) < .26*S))
        keep *= np.clip((z-.10)/.12, 0, 1); head = z > 1.50; keep = np.where(head, .45*keep, keep); n = nz(P, 13/S, 2); v = v+keep*S*(.0058+.0040*n)
        tors = (z > 1.12)*(z < 1.42)*(ax < .15)*(~head); v = v+tors*S*.0050*np.clip(np.sin((z+.30*ax)*(2*np.pi/.040)), 0, 1)*np.clip((ax-.015)/.03, 0, 1); v = v+(z > 1.02)*(z < 1.15)*(P[:, 1] < 0)*(ax < .10)*S*.012*(1-(ax/.10)**2)
        for c, r in centres(s)[1:]: d = np.linalg.norm(P-c, axis=1); w = np.exp(-(d/(r*.55))**2); v = v+w*S*.010*np.clip(nz(P, 38/S, 7)+.15, 0, 1)
        w, f = strands(s, P); v = v+w*S*(.0015+.0058*(1-f)**1.5)*np.where(z > 1.50, .38, .8)
        if s.sp == 'orrun': v = np.maximum(v, -cutarm(s, P))
        F.d[i[:, 0], i[:, 1], i[:, 2]] = v
    if s.sp == 'orrun':       # bone in the stump
        a, b = (V3(J[k])*(-1, 1, 1) for k in ('shoulder2', 'elbow2')); F.cap(tuple(a+(b-a)*.30), tuple(a+(b-a)*.60), .017*S, .012*S, .004*S, mir=False)
def tear(s, F, key):
    """rotten cloth: ragged holes, worse near the growths and along the hems"""
    S, h = s.S, F.h
    for i in slabs(F, lambda d: np.abs(d) < 2.95):
        P = F.lo+i.astype('f')*h; z = P[:, 2]/S; n = .62*nz(P, 12/S)+.36*nz(P, 33/S, 5)+.16*nz(P, 95/S, 1); th = .50-.72*infl(s, P, .95)
        if key == 'pants': th = th-.75*np.clip((.42-z)/.22, 0, 1); th = np.where(z > .90, 2., th)
        if key == 'worn_top': th = th-.45*np.clip((1.10-z)/.10, 0, 1)-.35*np.clip((np.abs(P[:, 0])/S-.36)/.12, 0, 1)
        if key == 'worn_top' and s.sp == 'human': th = th-.10*np.clip((P[:, 0]/S-.20)/.03, 0, 1)
        if key == 'boots': th = th+.25
        v = F.d[i[:, 0], i[:, 1], i[:, 2]]; F.d[i[:, 0], i[:, 1], i[:, 2]] = np.maximum(v, np.clip((n-th)*S/22/h, -3, 3))
def rot(s, pf, body=False):
    """dead skin with mycelium veins, or mouldy cloth and armour"""
    def fn(P, N):
        col, ro, me, em, msk = [np.array(x, 'f') for x in pf(P, N)]; S = s.S; w = infl(s, P, 1.25)[:, None]; g = col.mean(1, keepdims=True); n = nz(P, 16/S, 4)[:, None]
        if not body:
            k = np.clip(w*1.1+.45*nz(P, 40/S)[:, None]-.35, 0, 1); lit = em.sum(1) > 0; em[lit] *= .0; col[lit] = .02; c2 = (col*.40+g*.60)*np.array((1.22, 1.0, .66))*(.80+.26*n); mud = np.clip(.75*nz(P, 7/S, 12)+.5*nz(P, 23/S, 3)-.10, 0, 1)[:, None]; c2 = c2*(1-.6*mud)+np.array((.040, .032, .018))*.6*mud; mold = np.clip(nz(P, 11/S, 31)+.6*nz(P, 60/S, 8)-.65, 0, 1)[:, None]; c2 = c2*(1-.6*mold)+np.array((.075, .085, .036))*.6*mold; return c2*(1-.75*k)+np.array((.150, .128, .105))*(.7+.3*nz(P, 150/S)[:, None])*.75*k, np.clip(ro+.12, 0, 1), me*(1-k[:, 0]), em, msk*(1-k[:, 0]*.8)
        tint = np.array(dict(human=(.86, .70, .59), korrath=(.80, .88, .72), orrun=(.86, .98, .82))[s.sp]); col = (col*.22+g*.66)*tint*(1+.22*n); b1 = np.clip(nz(P, 9/S, 8)*1.6-.3, 0, 1)[:, None]; b2 = np.clip(nz(P, 14/S, 21)*1.7-.45, 0, 1)[:, None]; col = col*(1-.62*b1)+np.array((.085, .040, .075))*.62*b1; col = col*(1-.5*b2)+np.array((.10, .125, .065))*.5*b2; col = col*np.array((1.12, .98, .74)); r_, fb = strands(s, P); r_ = r_[:, None]; fb = fb[:, None]; rim = np.clip(1-np.abs(r_-.35)/.30, 0, 1)*(r_ > .02); col = col*(1-.65*rim)+np.array((.085, .035, .020))*.65*rim; meat = np.array((.060, .006, .008))*(1-fb)+(FLESH*.95+np.array((.10, .045, .02))*np.clip(fb*2-1.1, 0, 1))*fb; meat = meat*(1+.25*nz(P, 70/S, 5)[:, None]); k_ = np.clip(r_*1.5-.25, 0, .88); col = col*(1-k_)+meat*k_; ro = ro*(1-k_[:, 0])+(.36+.18*(1-fb[:, 0]))*k_[:, 0]; msk = msk*(1-k_[:, 0])
        v = 1-np.abs(nz(P, 21/S, 11)); v2 = 1-np.abs(nz(P, 47/S, 3)); vein = np.clip((v-.90)/.07, 0, 1)*np.clip(w[:, 0]*2.2+.10, 0, 1); vein = np.maximum(vein, np.clip((v2-.93)/.05, 0, 1)*np.clip(w[:, 0]*2-.3, 0, 1))[:, None]; col = col*(1-.8*vein)+PALE*.8*vein; em = em*0+GLOW*vein*(.012+.03*np.clip(w*1.6-.5, 0, 1))
        if s.sp == 'orrun': c = cutarm(s, P); r = np.clip(1-np.abs(c)/(.022*S), 0, 1)[:, None]; col = col*(1-r)+np.array((.085, .012, .014))*(.7+.5*nz(P, 120/S)[:, None])*r; ro = np.where(r[:, 0] > .4, .32, ro)
        ec, er = s.eye; Q = np.c_[np.abs(P[:, 0]), P[:, 1:]]-V3(ec); d = np.linalg.norm(Q, axis=1); e = d < er*1.035; pup = e*((Q@V3((.1, -1, 0)))/np.maximum(d, 1e-6) > .90); sock = np.clip(1.9-d/er, 0, 1)*(~e); col = col*(1-.62*sock[:, None])+np.array((.050, .012, .012))*.62*sock[:, None]; col[e] = (.36, .33, .24); em[e] = GLOW*.02; col[pup] = (.50, .20, .03); em[pup] = GLOW*.22; ro[e] = .15
        return np.clip(col, 0, 1), np.clip(ro+.06*n[:, 0], .1, 1), me, em, msk
    return fn

# ------------------------------------------------------------------ the fungus
class Growth:
    def __init__(g, obs, S, seed):
        g.S = S; g.r = np.random.default_rng(seed); g.v, g.f, g.c, g.e, g.o, g.m = [], [], [], [], [], []; g.n = 0
        if obs:
            dg = bpy.context.evaluated_depsgraph_get(); g.bvh = [BVHTree.FromObject(o, dg) for o in obs]
    def on(g, p):
        l, n, i, d = min((b.find_nearest(Vector(p)) for b in g.bvh), key=lambda x: x[3]); return np.array(l), np.array(n)
    def grid(g, P, C, E=None, ro=.6, close=True, me=0., capA=False, capB=False):
        """P: (rows, cols, 3) lattice, columns wrap when close"""
        a, b = P.shape[:2]; i = np.arange(a*b).reshape(a, b)+g.n; j = np.roll(i, -1, 1) if close else None; Q = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4) if close else np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
        g.v.append(P.reshape(-1, 3)); g.f += Q.tolist(); g.n += a*b; g.c.append(np.broadcast_to(C, P.shape).reshape(-1, 3)); g.e.append(np.broadcast_to(0. if E is None else E, P.shape).reshape(-1, 3)); g.o.append(np.full(a*b, ro)); g.m.append(np.full(a*b, me))
    def tube(g, pts, rad, col, seg=6, em=None, ro=.55):
        p = np.asarray(pts, float); n = len(p); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)+1e-9; u = unit(np.cross(t[0], (.3, .9, .2))); R_ = np.broadcast_to(rad, n); L = []; a = np.arange(seg)/seg*2*np.pi
        for i in range(n): u = unit(u-t[i]*(u@t[i])); w = np.cross(t[i], u); L.append(p[i]+R_[i]*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*w))
        c = np.asarray(col, float); c = c[:, None] if c.ndim == 2 else c; e = None if em is None else (np.asarray(em)[:, None] if np.ndim(em) == 2 else em); g.grid(np.array(L), c, e, ro)
    def blister(g, p, n, r, glow=1., st=1.15):
        """translucent bladder half sunk in the tissue; lit from inside, dark collar"""
        n = unit(n); u = unit(np.cross(n, (.31, .2, .9))); w = np.cross(n, u); m, k = 9, 6; a = np.arange(m)/m*2*np.pi; sd = g.r.uniform(0, 99); L, C, E = [], [], []
        for i in range(k):
            f = i/(k-1)*math.pi*.62; rr = math.sin(math.pi*.62-f+.0)*r if i < k-1 else r*.03; h = -math.cos(math.pi*.62-f+0.)*-1; h = math.cos(math.pi*.62-f)*r*st; q = p+n*(h+r*.10)+rr*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*w); L.append(q+n*0+.05*r*nz(q, 2.2/r, sd)[:, None]*n); s = i/(k-1); C.append(np.tile(PLUM*(1-s)+np.array((.62, .36, .10))*s, (m, 1))); E.append(np.tile(GLOW*glow*np.clip(s*1.5-.35, 0, 1)**1.5, (m, 1)))
        g.grid(np.array(L), np.array(C), np.array(E), .18)
    def mat(g, c, R_, h=.010, sd=0, col=None):
        """felt of mycelium draped on the surface, ragged outline"""
        c, n = g.on(c); u = unit(np.cross(n, (.2, .4, .9))); w = np.cross(n, u); m, k = 22, 6; L, C = [], []
        for i in range(k):
            t = i/(k-1); row, cr = [], []
            for j in range(m):
                a = j/m*2*math.pi; q = (math.cos(a), math.sin(a), sd); e = .72+.30*mnoise.noise(Vector(q)*1.6)+.26*mnoise.noise(Vector(q)*4.3); p, nn = g.on(c+(u*q[0]+w*q[1])*R_*e*max(t, .02)+n*R_*.25); x = h*g.S*(1-t**2)*(.6+.9*abs(mnoise.noise(Vector(p)*(34/g.S))))-(.0022*g.S if i == k-1 else 0); row.append(p+nn*x); s = .5+.5*mnoise.noise(Vector(p)*(60/g.S)); cr.append((PALE*(.55+.5*s)*(1-.35*t)) if col is None else col*(.7+.6*s))
            L.append(row); C.append(cr)
        g.grid(np.array(L), np.array(C), None, .9)
    def hypha(g, p, d, L, r, depth=2, glow=0.):
        """root-like strand crawling over the surface, branching"""
        st = .014*g.S; p, n = g.on(p); d = unit(d); pts, k = [p-n*r*.4], max(4, int(L/st))
        for i in range(k):
            d = d-n*(d@n); d = unit(unit(d)+g.r.normal(0, .30, 3)); q, n2 = g.on(p+d*st)
            if p[2] < .88*g.S and g.S > .9 and p[0]*q[0] < 0: break
            if np.linalg.norm(q-p) < st*.25 or n2@n < -.2: break
            p, n = q, n2; pts.append(p+n*r*.45*(1-i/k)); 
            if depth and i > 1 and g.r.random() < .15: g.hypha(p, unit(np.cross(n, d))*g.r.choice((-1, 1))+d*.8, L*(1-i/k)*.75, r*.68, depth-1, glow)
        if len(pts) > 3: t = np.linspace(0, 1, len(pts)); rr = r*(1-.82*t)*(1+.22*np.sin(np.arange(len(pts))*2.1)); g.tube(pts, rr, PALE*(.85-.25*t[:, None])*(1+.15*g.r.normal()), 5 if depth else 4, None if not glow else GLOW*glow*(np.sin(t*14)[:, None] > .75), .75)
    def frond(g, p, n, L, r, bend=(0, 0, .5), glow=1., seg=6):
        """tapering, knotted antler-like hypha with a lit tip; never ends in a cap"""
        p = np.asarray(p, float); d = unit(n); k = 9; pts, b = [p-d*r*1.2], unit(np.asarray(bend, float)+g.r.normal(0, .35, 3))
        for i in range(k): d = unit(d+b*.13+g.r.normal(0, .10, 3)); pts.append(pts[-1]+d*L/k)
        t = np.linspace(0, 1, k+1); rr = r*(1-t)**.75*(1+.28*np.abs(np.sin(t*15+g.r.uniform(0, 6))))+r*.05; c = PLUM[None]*(1-t[:, None])+(PALE*.9)[None]*t[:, None]; g.tube(pts, rr, c*1.1, seg, GLOW*glow*np.clip(t*3.2-2.2, 0, 1)[:, None], .5)
        for i in (3, 5, 6):
            if g.r.random() < .75 and L > .06*g.S: q = unit(unit(pts[i+1]-pts[i])+unit(g.r.normal(0, 1, 3))*.9); w = [pts[i]+q*L*.32*x+np.array((0, 0, 1))*L*.10*x*x for x in np.linspace(0, 1, 6)]; tt = np.linspace(0, 1, 6); g.tube(w, rr[i]*.62*(1-tt)**.8+r*.04, PLUM*(1-tt[:, None])+PALE*.9*tt[:, None], 5, GLOW*glow*np.clip(tt*3-2.1, 0, 1)[:, None], .5)
    def plate(g, p, n, d, R_, col=PLUM, th=.07):
        """leathery ruffled lobe, like overlapping bark, leaning away from the body"""
        n, d = unit(n), unit(d); d = unit(d-n*(d@n)*.4); f = unit(d*.80+n*.55); s_ = unit(np.cross(f, n)); up = np.cross(s_, f); up = up if up@n > 0 else -up; m, k = 11, 5; sd = g.r.uniform(0, 99); top, bot, C = [], [], []
        for i in range(k):
            v = i/(k-1); a = np.linspace(-1.35, 1.35, m); e = 1+.16*np.sin(a*4.3+sd)+.10*np.sin(a*9.1+sd*2); q = p-f*R_*.18+(np.cos(a)[:, None]*f*1.05+np.sin(a)[:, None]*s_*.92)*(R_*v*e)[:, None]+up*(R_*(.20*v*v*np.sin(a*5.2+sd)+.16*v*v))[:, None]; t = R_*th*(1-v)**.6+R_*.012; top.append(q+up*t); bot.append(q-up*t); b = .5+.5*np.sin(v*15+np.sin(a*3+sd)); c = (col[None]*(1.25-.5*b[:, None]))*(1-v**3)+PALE*.95*v**3; C.append(c)
        L = np.concatenate([np.array(top), np.array(bot)[:, ::-1]], 1); g.grid(L, np.concatenate([np.array(C), np.array(C)[:, ::-1]*.8], 1), None, .62)
    def ray(g, o, d, L):
        """surface point seen from outside, looking along d"""
        h = [x for x in (b.ray_cast(Vector(o), Vector(d), L) for b in g.bvh) if x[0] is not None]
        return (np.array(min(h, key=lambda x: x[3])[0])) if h else None
    def rope(g, joints, a0, turns, r, out=.11, minx=None):
        """thick knotted root wound around a limb"""
        J = [np.asarray(j, float) for j in joints]; k = 13*(len(J)-1); pts = []; ph = g.r.uniform(0, 6)
        for i in range(k+1):
            x = i/k*(len(J)-1); j = min(int(x), len(J)-2); q = J[j]+(J[j+1]-J[j])*(x-j); ax = unit(J[j+1]-J[j]); u = unit(np.cross(ax, (0, 1, .1))); w = np.cross(ax, u); a = a0+turns*2*math.pi*i/k+.35*math.sin(i*.55+ph); d = u*math.cos(a)+w*math.sin(a); h = g.ray(q+d*out*g.S, -d, out*g.S)
            if h is not None and (minx is None or h[0] > minx): pts.append(h+d*r*.40)      # minx: never jump to the other leg
        if len(pts) < 5: return
        p = np.array(pts); p[1:-1] = p[1:-1]*.5+(p[:-2]+p[2:])*.25; t = np.linspace(0, 1, len(p)); rr = r*(1-.55*t)*(1+.28*np.sin(np.arange(len(p))*1.7+ph)); rr[0] *= .4; rr[-1] *= .25; g.tube(p, rr, PALE*(.92+.25*np.sin(np.arange(len(p))*.9+ph)[:, None])*(1-.15*t[:, None]), 6, None, .6)
        for i in range(2, len(p)-2, 3): g.hypha(p[i], unit(p[i+1]-p[i])+g.r.normal(0, .7, 3), .09*g.S, r*.45, 1)
    def lace(g, c, n, R_, rings=3, dome=.55, spike=1.):
        """porous bony lattice, like the inside of a sponge, with thorns along the rim"""
        n = unit(n); u = unit(np.cross(n, (.2, .5, .8))); w = np.cross(n, u); V, E_ = {}, set()
        for a in range(-rings, rings+1):
            for b in range(max(-rings, -a-rings), min(rings, -a+rings)+1):
                x, y = 1.5*a, math.sqrt(3)*(b+a/2); ks = []
                for i in range(6): X, Y = x+math.cos(i*math.pi/3), y+math.sin(i*math.pi/3); key = (round(X*4), round(Y*4)); V.setdefault(key, (X, Y)); ks.append(key)
                for i in range(6): E_.add(tuple(sorted((ks[i], ks[i-1]))))
        mx = max(math.hypot(*v) for v in V.values()); pos, rho = {}, {}
        for k, (X, Y) in V.items(): X, Y = X/mx+g.r.normal(0, .035), Y/mx+g.r.normal(0, .035); q = math.hypot(X, Y); e = 1+.16*mnoise.noise(Vector((X*2, Y*2, c[0]*9))); rho[k] = q; pos[k] = np.asarray(c)+(u*X+w*Y)*R_*e+n*R_*(dome*(1-q*q)+.10*mnoise.noise(Vector((X*3, Y*3, 5.)))); 
        for k in E_:
            a, b = pos[k[0]], pos[k[1]]; m = (a+b)/2+g.r.normal(0, R_*.012, 3)-n*R_*.015; r = R_*(.052-.018*(rho[k[0]]+rho[k[1]])/2); t = np.array((0, .5, 1))[:, None]; q = np.array([a, m, b]); sh = .72+.30*g.r.random(); g.tube(q+(q-m)*.06, np.array((1.15, .62, 1.15))*r, PALE*sh*np.array((1., .80, 1.))[:, None], 5, None, .7)
        for k, q in rho.items():
            if q > .80 or g.r.random() < .13: d = unit((pos[k]-np.asarray(c))*(1 if q > .5 else .2)+n*R_*(.25 if q > .5 else 1)+g.r.normal(0, R_*.12, 3)); L = R_*g.r.uniform(.16, .42)*spike; t = np.linspace(0, 1, 5); g.tube(pos[k]+d*L*t[:, None]+n*L*.18*t[:, None]**2, R_*.040*(1-t)**.8+R_*.003, PALE*(.8+.45*t[:, None]), 5, None, .5)
    def shell(g, A, B, a0, a1, off=.012, col=(.150, .142, .092)):
        """worn metal plate of an old implant, half swallowed by the growth"""
        A, B = np.asarray(A, float), np.asarray(B, float); ax = unit(B-A); u = unit(np.cross(ax, (0, 1, .1))); w = np.cross(ax, u); m, k = 17, 13; L, C = [], []
        for i in range(k):
            row, cr = [], []
            for j in range(m):
                a = a0+(a1-a0)*j/(m-1); d = u*math.cos(a)+w*math.sin(a); q = A+(B-A)*i/(k-1); h = g.ray(q+d*.14*g.S, -d, .14*g.S); h = q+d*.05*g.S if h is None else h; e = min(i, k-1-i, j, m-1-j); o = (-.006, .85*off, off, off)[min(e, 3)]*g.S-(.0035*g.S if i == 6 and e > 1 else 0); row.append(h+d*o); s = mnoise.noise(Vector(h)*(38/g.S)); cr.append(np.array((.42, .36, .24)) if e == 1 and s > -.1 else np.array(col)*(1+.5*s) if s < .28 else np.array((.17, .070, .025)))
            L.append(row); C.append(cr)
        L = np.array(L); L[2:-2, 2:-2] = L[2:-2, 2:-2]*.4+.15*(L[1:-3, 2:-2]+L[3:-1, 2:-2]+L[2:-2, 1:-3]+L[2:-2, 3:-1]); g.grid(L, np.array(C), None, .42, close=False, me=.75)
        for i, j in ((2, 2), (2, m-3), (k-3, 2), (k-3, m-3)): d = unit(L[i, j]-(A+ax*((L[i, j]-A)@ax))); p = L[i, j]; g.tube([p-d*.002*g.S, p+d*.003*g.S, p+d*.0048*g.S, p+d*.005*g.S], np.array((.0062, .0062, .0045, .0002))*g.S, np.array((.30, .25, .16)), 8, None, .4); g.m[-1][:] = .8
    def cluster(g, c, R_, plates=5, blis=6, fronds=3, up=(0, 0, 1), size=1., lace=0):
        c, n = g.on(c); S = g.S; plates, blis, fronds = plates//5, int(blis*2.2), (fronds+1)//2
        if lace: g.lace(c+n*R_*.10, unit(n+np.asarray(up)*.25), R_*1.05, lace)
        S = g.S; g.mat(c, R_*.95, .012*size, g.r.uniform(0, 50)); u = unit(np.cross(n, (.2, .5, .8))); w = np.cross(n, u)
        def rnd(k): a = g.r.uniform(0, 2*math.pi); x = R_*k*math.sqrt(g.r.random()); return g.on(c+u*math.cos(a)*x+w*math.sin(a)*x+n*R_*.3)
        for i in range(7): a = i/7*2*math.pi+g.r.uniform(-.3, .3); d = u*math.cos(a)+w*math.sin(a); g.hypha(c+d*R_*.45, d, R_*g.r.uniform(1.1, 2.1), g.r.uniform(.0028, .0046)*S*size, 2, .25 if i % 3 == 0 else 0)
        for i in range(plates): q, m = rnd(.62); g.plate(q, m, unit(np.asarray(up)*.8+m*.3+g.r.normal(0, .35, 3)), R_*g.r.uniform(.26, .48)*size, PLUM if g.r.random() < .7 else FLESH*.7)
        for i in range(blis): q, m = rnd(.72); g.blister(q, m, S*size*g.r.choice((.007, .010, .014, .020), p=(.3, .35, .25, .1)), g.r.uniform(.5, 1.))
        for i in range(fronds): q, m = rnd(.40); g.frond(q, unit(m+np.asarray(up)*.35), S*size*g.r.uniform(.07, .15), S*size*g.r.uniform(.006, .0095), up)
    def drip(g, p, L, r):
        """hanging filaments under limbs"""
        q, n = g.on(p); k = 7; t = np.linspace(0, 1, k); a = g.r.uniform(0, 6); g.tube([q+n*r+np.array((math.sin(a+x*3)*.05*L, math.cos(a+x*2.6)*.05*L, -L*x)) for x in t], r*(1-.8*t), PALE*(1-.3*t[:, None]), 4, GLOW*.5*(t[:, None] > .9), .7)
    def object(g, name):
        P = np.concatenate(g.v).astype('f'); me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], g.f); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        for p in me.polygons: p.use_smooth = True
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return o, (np.clip(np.concatenate(g.c), 0, 1), np.concatenate(g.o), np.concatenate(g.m), np.concatenate(g.e), np.zeros(len(P)))
def centre_(C, i): return C[i][0]
CAP, RIM, GILL, STEM, IVORY = (np.array(c) for c in ((.44, .088, .010), (.62, .27, .065), (.50, .235, .080), (.50, .36, .20), (.52, .52, .36)))
class Bloom(Growth):
    def lathe(g, base, ax, prof, cols, ems=None, m=16, wave=.0, k=5, ro=.42):
        """profile (radius, height) turned round ax; wave ruffles the rim"""
        ax = unit(ax); u = unit(np.cross(ax, (.31, .22, .9))); w = np.cross(ax, u); a = np.arange(m)/m*2*np.pi; sd = g.r.uniform(0, 6); R_ = max(r for r, _ in prof); L, C, E = [], [], []
        for (r, h), c, e in zip(prof, cols, ems or [0.]*len(prof)): z = (r/R_)**2; rr = r*(1+wave*z*np.sin(a*k+sd)); L.append(base+ax*h+(np.cos(a)*rr)[:, None]*u+(np.sin(a)*rr)[:, None]*w+ax*(R_*wave*1.3*z*np.sin(a*k*.6//1+a*2+sd))[:, None]); cc = np.tile(np.asarray(c[:3] if len(c) > 3 else c, float), (m, 1)); cc *= (1-.42*(np.arange(m) % 2))[:, None] if len(c) > 3 else 1; C.append(cc); E.append(np.tile(GLOW*e, (m, 1)))
        g.grid(np.array(L), np.array(C), np.array(E), ro)
    def cap(g, p, d, R, L, pale=False):
        """chanterelle: bent stem flaring into gills, ruffled cap with a pale rim"""
        if not CAPS: return g.bulb(p, d, L, R*.42)
        d = unit(d); up = np.array((0, 0, 1.)); t = np.linspace(0, 1, 7); q = np.array([np.asarray(p)-d*R*.25+(d*(1-x*.5)+up*x*.5)*L*x for x in t]); ax = unit(unit(q[-1]-q[-2])+up*.5+g.r.normal(0, .12, 3)); top, gl, st = (CAP*g.r.uniform(.8, 1.25), GILL, STEM) if not pale else (IVORY, IVORY*.8, IVORY*.9)
        g.tube(q, R*np.linspace(.26, .17, 7)*(1.25 if pale else 1), st*(.70+.35*t[:, None]), 8, GLOW*.10*t[:, None] if pale else None, .5); G4 = lambda c: (*c, 1); b = q[-1]-ax*R*.05
        if pale: g.lathe(b, ax, [(.17*R, 0), (.55*R, .10*R), (.92*R, .22*R), (1.*R, .36*R), (.86*R, .66*R), (.50*R, .88*R), (.03*R, .97*R)], [st, G4(gl), G4(gl), top, top*1.08, top*1.1, top], [.05, .12, .14, .10, .06, .03, .02], 14, .03)
        else: g.lathe(b, ax, [(.17*R, 0), (.26*R, .16*R), (.52*R, .36*R), (.84*R, .47*R), (1.*R, .52*R), (1.*R, .57*R), (.80*R, .66*R), (.45*R, .66*R), (.18*R, .56*R), (.02*R, .52*R)], [st, G4(gl*1.05), G4(gl), G4(gl*.95), RIM, RIM*1.1, top*1.15, top, top*.72, top*.6], [0, .05, .07, .05, .03, 0, 0, 0, 0, 0], 20, .075)
    def shelf(g, p, n, R):
        """bracket fungus: half disc growing level out of the flesh, banded on top, gilled below"""
        n = unit(n); up = np.array((0, 0, 1.)); f = n-up*(n@up)*.85; f = unit(f) if np.linalg.norm(f) > .2 else unit(n+(.6, 0, 0)); f = unit(f+up*g.r.uniform(-.02, .16)); s_ = unit(np.cross(f, up)); u = np.cross(s_, f); u = u if u[2] > 0 else -u; m, k = 17, 6; sd = g.r.uniform(0, 99); top, bot, C, D_ = [], [], [], []
        for i in range(k):
            v = i/(k-1); a = np.linspace(-1.75, 1.75, m); e = 1+.07*np.sin(a*4.1+sd)+.045*np.sin(a*8.7+sd*2); q = np.asarray(p)-f*R*.30+(np.cos(a)[:, None]*f*1.0+np.sin(a)[:, None]*s_*1.05)*(R*(.06+.94*v)*e)[:, None]+u*(R*.10*v*v*np.sin(a*3.3+sd))[:, None]; h = R*(.30*(1-v)**.8+.035)
            top.append(q+u*h*.45); bot.append(q-u*h); b = .5+.5*math.sin(v*17+sd); C.append(np.tile((CAP*(.55+.75*b)*(1-v**4)+RIM*1.15*v**4)*g.r.uniform(.92, 1.08), (m, 1))); D_.append(GILL[None]*(1-.42*(np.arange(m) % 2))[:, None]*(.72+.3*v))
        L = np.concatenate([np.array(top), np.array(bot)[:, ::-1]], 1); g.grid(L, np.concatenate([np.array(C), np.array(D_)[:, ::-1]], 1), None, .50)
    def tier(g, p, n, R, k):
        """a ladder of shelves, the largest on top"""
        for i in range(k): x = np.asarray(p)+np.array((g.r.uniform(-.25, .25)*R, g.r.uniform(-.35, .35)*R, -R*.62*i)); q, m = g.on(x); g.shelf(q, unit(m+unit(n)*.5), R*(1-.14*i)*g.r.uniform(.82, 1.08)) if np.linalg.norm(q-x) < R*2.2 else None
    def bulb(g, p, d, L, r, glow=1.):
        """thin bent stalk with a lit bead"""
        d = unit(d); up = np.array((0, 0, 1.)); sd = g.r.normal(0, .35, 3); t = np.linspace(0, 1, 7); q = np.array([np.asarray(p)-d*r*.4+d*L*x*(1-.35*x)+(up+sd)*L*.42*x*x for x in t]); g.tube(q, r*np.linspace(.42, .20, 7), STEM*(.8+.5*t[:, None]), 5, GLOW*.25*np.clip(t*2-1, 0, 1)[:, None]*glow, .5); g.bead(q[-1], unit(q[-1]-q[-2]), r, glow)
    def bead(g, c, ax, r, glow=1.):
        k = 7; a = np.linspace(0, math.pi, k); g.lathe(np.asarray(c)+unit(ax)*r*.7, ax, [(max(math.sin(x), .03)*r, -math.cos(x)*r) for x in a], [np.array((.66, .27, .035))]*k, [glow*(.13+.15*math.sin(x)) for x in a], 10, 0, ro=.2)
    def patch(g, c, R_, caps=0, pale=0, bulbs=0, beads=0, tiers=(), up=(0, 0, 1), size=1., veins=11, reach=2.2):
        """one centre of the colony: a felt of mycelium, veins running out of it, then the fruit"""
        c, n = g.on(c); S = g.S*size; u = unit(np.cross(n, (.2, .5, .8))); w = np.cross(n, u); g.mat(c, R_*.62, .0065*size, g.r.uniform(0, 50))
        for i in range(veins): a = i/veins*2*math.pi+g.r.uniform(-.25, .25); d = u*math.cos(a)+w*math.sin(a); g.hypha(c+d*R_*.30, d, R_*g.r.uniform(1.0, reach), g.r.uniform(.0017, .0034)*S, 2, .18 if i % 3 == 0 else 0)
        def spots(k, spread):       # golden-angle spread, so the fruit never piles up on one point
            for i in range(k): a = i*2.4+g.r.uniform(-.3, .3); x = R_*spread*math.sqrt((i+.5)/max(k, 1)); yield (i, *g.on(c+(u*math.cos(a)+w*math.sin(a))*x+n*R_*.3))
        for i, q, m in spots(caps, .55): r = S*(.058, .042, .031, .036, .024, .027)[i % 6]*g.r.uniform(.9, 1.1); g.cap(q, unit(m*.7+np.asarray(up)*.8), r, r*g.r.uniform(1.1, 1.7))
        for i, q, m in spots(pale, .80): r = S*(.017, .012, .014)[i % 3]; g.cap(q, unit(m*.6+np.asarray(up)), r, r*g.r.uniform(2.6, 3.8), True)
        for i, q, m in spots(beads, .50): r = S*(.0165, .0105, .0125, .0075, .0090, .0060)[i % 6]; g.bead(q-m*r*.55, m, r, g.r.uniform(.7, 1.))
        for i, q, m in spots(bulbs, .85): g.bulb(q, unit(m+np.asarray(up)*.3), S*g.r.uniform(.035, .070), S*g.r.uniform(.0055, .0090))
        for k, r in tiers: r = r*1.35; g.tier(c+np.array((0, 0, r*S*.62*(k-1)/2)), n, r*S, k)
def host(s, obs):
    """the colony on its host: one side of the head, that shoulder and arm, the breast and the back; lighter elsewhere"""
    J, S, q, z0 = s.J, s.S, s.hq, s.hc; g = Bloom([o for k, o in obs.items() if k != 'hair'], S, dict(human=11, korrath=23, orrun=5)[s.sp]+(100 if s.f else 0)); C = centres(s); w = s.Ty; j = lambda k, sx=1, d=(0, 0, 0): V3(J[k])*(sx, 1, 1)+V3(d)*S; mid = lambda a, b, t, sx=1, d=(0, 0, 0): (V3(J[a])*(1-t)+V3(J[b])*t)*(sx, 1, 1)+V3(d)*S; hd = lambda x, y, z: V3((x*q, y*q, z0+z*q)); big = 1. if s.sp == 'human' else 1.12
    g.patch(hd(.075, -.020, .075), .070*q, 5, 2, 3, 6, up=(.45, .0, .9), size=.80, veins=14, reach=2.4); g.patch(hd(.060, -.085, .030), .030*q, beads=5, size=.62, veins=9, reach=3.); g.patch(hd(.085, .055, .030), .040*q, 2, 1, 1, 2, up=(.6, .3, .6), size=.62, veins=7)                 # temple, brow, behind the ear
    g.patch(j('shoulder', 1, (-.015, -.01, .07)), .095*S, 4, 3, 5, 5, up=(.25, 0, 1), size=1.15*big, veins=14); g.patch(mid('shoulder', 'elbow', .42, 1, (.07, 0, .02)), .070*S, bulbs=2, beads=2, tiers=((5, .050),), up=(1, 0, .2), size=big, veins=11)
    g.patch(V3((.065*S*s.W, -.13*S*w, 1.36*S)), .060*S, bulbs=3, beads=5, size=1.1*big, veins=16, reach=4.2); g.patch(V3((-.015*S, -.13*S*w, 1.22*S)), .030*S, beads=2, size=.8, veins=12, reach=5.5); g.patch(V3((.040*S, -.05*S, 1.52*S)), .030*S, beads=2, size=.6, veins=12, reach=3.6)       # breast, belly, throat
    g.patch(j('shoulder', -1, (0, 0, .06)), .065*S, 1, 4, 6, 3, up=(-.3, 0, 1), size=.9*big); g.patch(mid('shoulder', 'elbow', .72, -1, (-.05, 0, .03)), .040*S, bulbs=1, tiers=((3, .034),), up=(-1, 0, .2), size=big, veins=9)
    for sx, t in ((1, .55), (-1, .35)): g.patch(mid('elbow', 'wrist', t, sx, (sx*.04, -.01, .03)), .030*S, bulbs=3, beads=1, up=(sx*.5, -.2, .6), size=.9*big, veins=9, reach=3.)
    g.patch(V3((.075*S*s.W, .13*S*w, 1.42*S)), .100*S, 3, 1, 4, 4, tiers=((4, .058),), up=(0, .6, .8), size=1.1*big, veins=15); g.patch(V3((-.050*S, .13*S*w, 1.16*S)), .070*S, bulbs=3, beads=3, tiers=((3, .044),), up=(0, .8, .5), size=big, veins=12)
    g.patch(mid('hip', 'knee', .55, 1, (.06, -.03, 0)), .045*S, bulbs=2, beads=1, tiers=((3, .036),), up=(.8, 0, .4), size=big, veins=9); g.patch(mid('knee', 'ankle', .4, -1, (-.05, 0, 0)), .035*S, 1, 0, 2, 1, up=(-.6, 0, .6), size=.75*big, veins=9)
    if s.sp == 'orrun': g.patch(V3(J['shoulder2'])*(-1, 1, 1)*.55+V3(J['elbow2'])*(-1, 1, 1)*.45, .055*S, 2, 1, 4, 4, up=(-.8, 0, -.1), size=big, veins=12)
    if s.sp == 'korrath':
        for i in (1, 2, 3): a, b = V3(s.tail[i]), V3(s.tail[i+1]); g.patch((a+b)/2+(.05*S, 0, .08*S), .050*S*(1-.12*i), 2 if i < 3 else 1, 1, 2, 2, tiers=((2, .036),) if i == 2 else (), up=(.3, .1, 1), size=.95-.08*i, veins=9)
    for tag, a, b, c in s.arms:                                                      # veins down to the backs of the hands, as in the sheet
        for sx in (1, -1):
            if s.sp == 'orrun' and tag == '2' and sx < 0: continue
            W_ = V3(J[c])*(sx, 1, 1); A = V3(J[b])*(sx, 1, 1); d = unit(W_-A)
            for i in range(5): o = unit(np.cross(d, g.r.normal(0, 1, 3)))*.05*S; g.hypha(W_-d*.05*S+o, d, .17*S, .0021*S, 2, .12)
    for i in range(6): g.hypha(hd(g.r.uniform(.03, .085), g.r.uniform(-.09, .0), g.r.uniform(-.05, .02)), (-.15, -.1, -1), .16*S, .0019*S, 2, .12)
    for i in range(5): g.hypha((g.r.uniform(-.07, .09)*S, -.14*S*w, 1.40*S), (g.r.normal(0, .4), 0, -1), .30*S, .0024*S, 2, .2)
    return g
