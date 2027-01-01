"""Vexari: hunched, armoured brute of an insect (guias/referencias_especies/vexari.jpg). Domed carapace with thorns over the back, head low and
forward, iridescent plates over bare reddish sinew, burning eyes, hooked jaws. Units: fractions of S; head in units of s.hq."""
import numpy as np, math
def sm(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def smin(a, b, k): return np.minimum(a, b)-(np.maximum(k-np.abs(a-b), 0)/k)**2*k*.25
G = lambda s: .90 if s.f else 1.
# ------------------------------------------------------------------ carapace
def shell(s, x, y, z):
    """signed distance to the carapace, x y z in units of S; three great plates, each lying over the next"""
    g = G(s); ax = np.abs(x); lobe = .010*np.abs(np.sin(ax*24.)); out = None
    for (cy, cz, rx, ry, rz) in ((.128, 1.530, .262, .158, .158), (.126, 1.385, .246, .132, .135), (.104, 1.235, .186, .102, .125), (.045, 1.525, .205, .130, .140)):
        rx = rx*g; u, v, w = ax/rx, (y-cy)/ry, (z-cz)/rz; k0 = np.sqrt(u*u+v*v+w*w); k1 = np.sqrt((u/rx)**2+(v/ry)**2+(w/rz)**2)+1e-6; e = k0*(k0-1)/k1
        e = np.maximum(e, (cz-rz*.62)-z-lobe+.10*ax)                                             # lower rim, scalloped
        out = e if out is None else smin(out, e, .004)
    return np.maximum(out, .040-.100*sm(z, 1.485, 1.575)+(.16+.25*sm(z, 1.485, 1.575))*ax-lobe*.8-y)                    # front rim
def hit(s, d, c=(0, .105, 1.42)):
    """point of the carapace in direction d from its middle"""
    d = np.array(d, 'f'); d /= np.linalg.norm(d); t = np.linspace(.45, 0, 451); P = np.array(c)+t[:, None]*d; i = int(np.argmax(shell(s, P[:, 0], P[:, 1], P[:, 2]) < 0)); return P[i], d
THORN = [((.0, .62, 1.), .098, .024), ((.55, .62, .95), .092, .025), ((.28, .75, .95), .050, .016), ((1., .50, .62), .074, .021), ((1., .55, .25), .046, .015), ((.85, .75, .62), .040, .014), ((1., .55, -.12), .040, .014), ((.95, .62, -.50), .032, .012)]
# ------------------------------------------------------------------ body
def torso(s, F, E, C):
    g = G(s); f = s.f; J, S = s.J, s.S
    E(0, .020, 1.335, .212*g, .152, .174, .05); E(0, -.002, 1.125, .146*g, .112, .150, .05); E(0, .012, .955, .150*g*(1.06 if f else 1), .106, .092, .05)
    E(.098*g, -.090, 1.352, .116*g, .066, .090, .020, (0, 12, 0)); C((0, .070, 1.560), (.205*g, .035, 1.480), .076, .080, .05); C((.138*g, .060, 1.38), (.085*g, .036, 1.12), .074, .044, .045)
    for i, z in enumerate((1.212, 1.150, 1.088, 1.028)): E(.038*g, -.082+.004*i, z, .038, .024, .033, .010)
    E(.080, .074, .925, .078, .072, .084); C((0, .050, 1.470), (0, -.095, 1.560), .094*g, .066, .04, mir=False)
    P = lambda k: np.array(J[k], 'f')/S; M = lambda a, b, t, dx=0, dy=0, dz=0: tuple(P(a)*(1-t)+P(b)*t+np.array((dx, dy, dz))); t_ = 1. if not f else .87
    H, K, A, B, T_ = (P(k) for k in ('hip', 'knee', 'ankle', 'ball', 'toe')); Sh, El, Wr = (P(k) for k in ('shoulder', 'elbow', 'wrist'))
    E(Sh[0]+.012, Sh[1]+.004, Sh[2]+.006, .092*t_, .098*t_, .104*t_, .012, (0, 30, 0))                                          # domed shoulder
    C(M('shoulder', 'elbow', .42, .006, -.006), M('shoulder', 'elbow', .80, .006, -.004), .064*t_, .056*t_, .014); C(M('elbow', 'wrist', .10, .010, .006), M('elbow', 'wrist', .52, .012, .004), .060*t_, .066*t_, .016); C(M('elbow', 'wrist', .52, .012, .004), M('elbow', 'wrist', .90, .004, 0), .066*t_, .047*t_, .02)
    C(M('hip', 'knee', .10, .016, -.014), M('hip', 'knee', .46, .014, -.022), .112*t_, .106*t_, .016); C(M('hip', 'knee', .46, .014, -.022), M('hip', 'knee', .80, .002, -.016), .106*t_, .070*t_, .02)
    E(K[0], K[1]-.040, K[2]+.002, .056*t_, .044*t_, .064*t_, .010)
    C(M('knee', 'ankle', .16, .004, .006), M('knee', 'ankle', .42, .006, .010), .080*t_, .096*t_, .016); C(M('knee', 'ankle', .42, .006, .010), M('knee', 'ankle', .84, .0, .006), .096*t_, .072*t_, .02); C(M('knee', 'ankle', .84, 0, .004), (A[0], A[1]-.004, .070), .072*t_, .084*t_, .02)
    C((A[0], A[1]+.030, .050), (B[0], B[1]+.020, .046), .066*t_, .060*t_, .03)                                                     # block of a foot, three hooves
    for i in range(3):
        u = (i-1)*.5; x0, x1 = B[0]+u*.100*t_, B[0]+u*.140*t_; r = (.040 if i == 1 else .035)*t_; a0, a1 = (x0, B[1]+.030, .046), (x1, T_[1]+.034+.024*abs(u), .036); C(a0, a1, r*1.05, r, .010); p0, p1 = (x1, a1[1]-.004, .038), (x1+u*.010, a1[1]-.058, .012); C(p0, p1, r*.84, .006, .003); s.bones.append((tuple(np.array(p0)*S), tuple(np.array(p1)*S), r*.90*S, .008*S, 'hoof'))
def thorns(s, F):
    S, J = s.S, s.J; k_ = .8 if s.f else 1.
    def add(p, q, r, k=.010): p, q = tuple(np.array(p, 'f')*S), tuple(np.array(q, 'f')*S); F.cap(p, q, r*S, .0014*S, k*S, mir=abs(p[0]) > 1e-4); s.bones.append((p, q, r*S, .002*S, 'thorn'))
    for d, l, r in THORN:
        p, n = hit(s, d); n = n+np.array((0, .10, .45)); n /= np.linalg.norm(n); m = p+n*l*k_*.55; add(p-n*.012, m, r*k_); s.bones[-1] = s.bones[-1][:4]+('spike',); q = m+(n+np.array((0, .30, .12)))*l*k_*.42; F.cap(tuple((p+n*l*k_*.30)*S), tuple(q*S), r*.62*k_*S, .0012*S, .004*S, mir=abs(p[0]) > 1e-4); s.bones.append((tuple(p*S), tuple(q*S), r*k_*S, .002*S, 'spike'))
    P = lambda k: np.array(J[k], 'f')/S; Sh, El, Wr = P('shoulder'), P('elbow'), P('wrist'); c = Sh+np.array((.012, .004, .006)); t_ = 1. if not s.f else .87
    for d in ((.8, -.35, .8), (1., .25, .55), (.55, .55, .9), (.95, -.55, .20), (1., .60, .0)): d = np.array(d)/np.linalg.norm(d); add(c+d*.088*t_, c+d*.116*t_, .0095, .006)
    u = (Wr-El)/np.linalg.norm(Wr-El); o = np.array((-u[2], 0, u[0])); o = o*np.sign(o[0]); o = o*.75+np.array((0, .66, 0)); o /= np.linalg.norm(o)
    for t, l in ((.10, .034), (.34, .030), (.58, .026), (.80, .020)): p = El*(1-t)+Wr*t; add(p+o*.052*t_, p+o*(.066+l)*t_-u*.018, .0135, .008)
def head(s, F, P, E, C):
    q, f = s.hq, s.f
    E(0, .014, .040, .080, .108, .074); C((0, .040, .040), (0, .078, .012), .062, .046, .03, mir=False); E(0, -.050, .004, .066, .060, .056)
    C((0, -.066, .040), (0, -.124, -.020), .042, .020, .016, mir=False); C((0, -.120, -.026), (.060, -.052, -.038), .0135, .0170, .008)                   # beak and upper lip
    C((0, -.020, -.082), (0, -.088, -.092), .050, .032, .02, .62, mir=False); C((.022, -.088, -.088), (.058, -.030, -.074), .0140, .0180, .010)                                   # jaw
    E(0, -.096, -.058, .043, .048, .0165, .004, mode='sub')                                                                                                                                # open mouth
    for i in range(6):
        x = .0050+.0082*i; y = -.1255+.0011*i+.00030*i*i*4.2; l = (.022, .017, .024, .016, .020, .013)[i]; a, b = (x, y+.004, -.034), (x*.98, y-.001, -.036-l); C(a, b, .0042, .0007, .001); s.bones.append((P(*a), P(*b), .0044*q, .001*q, 'tooth'))
        if i < 5: x = .0090+.0082*i; y = -.1130+.0011*i+.0012*i*i; l = (.017, .021, .014, .017, .012)[i]; a, b = (x, y+.004, -.080), (x, y-.002, -.078+l); C(a, b, .0040, .0007, .001); s.bones.append((P(*a), P(*b), .0042*q, .001*q, 'tooth'))
    for a, b, c, r in (((.060, -.050, -.074), (.062, -.104, -.100), (.040, -.134, -.120), .0135), ((.022, -.100, -.094), (.026, -.128, -.112), (.018, -.136, -.134), .0105)):       # hooked mandibles
        C(a, b, r, r*.72, .004); C(b, c, r*.72, .0010, .002); s.bones += [(P(*a), P(*b), r*q, r*.76*q, 'hook'), (P(*b), P(*c), r*.76*q, .002*q, 'hook')]
    for a, b, ra, rb in (((.074, .010, .020), (.078, -.052, -.040), .030, .022), ((.078, -.052, -.040), (.070, -.092, -.074), .022, .004), ((.078, .030, -.010), (.080, -.012, -.078), .024, .006)): C(a, b, ra, rb, .003, .34, up=(1, -.25, 0))           # cheek flanges
    C((.006, -.108, .034), (.052, -.082, .032), .0150, .0145, .004); C((.052, -.082, .032), (.090, -.022, .058), .0145, .0070, .004)                              # frowning brow
    e = (.0415, -.0890, .0065); rt = (0, -24, 26); r = (.0225*q, .0150*q, .0088*q); F.ell(P(*e), tuple(v*1.30 for v in r), .003*q, rt, 'sub'); F.ell(P(e[0], e[1]+.0040, e[2]), r, .0006*q, rt); s.eye = (P(e[0], e[1]+.0040, e[2]), .0225*q); s.gem = [(s.eye[0], r, rt)]; s.ant = []
    for y, z, l in ((-.030, .108, .020), (.030, .110, .026), (.074, .088, .022)): a, b = (0, y, z), (0, y+l*1.1, z+l); C(a, b, .0125, .0014, .008, mir=False); s.bones.append((P(*a), P(*b), .012*q, .002*q, 'thorn'))
# ------------------------------------------------------------------ plates and sinew: one map for relief and paint
SEG = (('shoulder', 'elbow', ((-.60, .34), (.44, .86))), ('elbow', 'wrist', ((.06, .93),)), ('hip', 'knee', ((-.10, .84),)), ('knee', 'ankle', ((-.17, .15), (.22, .86), (.90, 1.5))))
def plates(s, P):
    """-> m: distance inside a plate (S units, negative = between plates), cord: 0..1 across each sinew, k: 1 on the head, h: 1 on the carapace"""
    from characters import segd, nz
    S, J, g = s.S, s.J, G(s); Q = np.c_[np.abs(P[:, 0]), P[:, 1:]]/S; x, y, z = Q.T; n = len(P); wv = nz(P, 11/S, 5)
    b_ = np.where(y < .0, 1., 0.)*0; m = np.full(n, -.05)
    fr = y < .012; x_ = x/g                                                                                                    # trunk: breast plates, belly plates, basin
    m = np.maximum(m, np.where(fr, np.minimum.reduce([x-.0040, z-1.252-.22*x_-.6*np.maximum(.045-x_, 0), 1.500-.24*x_-z, .186-x_]), -.05))
    for i, zc in enumerate((1.212, 1.150, 1.088, 1.028)): m = np.maximum(m, np.where(fr, np.minimum.reduce([x-.0028, .074-.006*i-x_, .0265-np.abs(z-zc-.16*x_)]), -.05))
    m = np.maximum(m, np.where(fr, np.minimum.reduce([z-.862-.62*x_, .992+.30*x_-z, .150-x_]), -.05))
    for i, zc in enumerate((1.095, 1.030, .965)): m = np.maximum(m, np.where(y > .035, np.minimum.reduce([.062+.008*i-x, .0290-np.abs(z-zc+.25*x)]), -.05))
    m = np.maximum(m, np.where(y > .050, .066-np.hypot(x-.088, (z-.915)*.9), -.05)); fb = nz(P*np.array((1, 1, .30)), 26/S, 14); cord = np.abs(np.sin(np.arctan2(x, .02-y)*(9.5 if not s.f else 8.5)+z*5+1.7*fb+.9*wv))
    D = np.stack([segd(Q, np.array(J[a])/S, np.array(J[b])/S)[0] for a, b, _ in SEG], 1); near = D.argmin(1); lim = np.array((.135, .125, .150, .150))
    for i, (a, b, T_) in enumerate(SEG):
        A, B = np.array(J[a])/S, np.array(J[b])/S; L = np.linalg.norm(B-A); u = (B-A)/L; w = Q-A; t = w@u; w = w-t[:, None]*u; r = np.linalg.norm(w, axis=1); o = np.array((0., -1, 0)) if i > 1 else np.array((-u[2], 0, u[0]))*np.sign(-u[2]); o = o-u*(o@u); o /= np.linalg.norm(o); v = np.cross(u, o); an = np.arctan2(w@v, w@o)
        on = (near == i) & ((D[:, i] < lim[i]) | ((i == 1) & (t > L*.9)) | ((i == 3) & (z < .12))) & ((x > .178*g) & (z > .70) if i < 2 else (z < .90+.30*(x-.09)) & (x < .40)); mi = np.full(n, -.05)
        for k, (t0, t1) in enumerate(T_):
            c = np.cos(an); rg_ = .0045*nz(P, 40/S, 17); lo, hi = t0*L-.020*np.maximum(c, 0)**2*(t0 > 0)+(.010 if (i, k) != (2, 0) else .075)*(1-c)*.5+rg_, rg_+t1*L+(.026 if i != 2 else .010)*np.maximum(c, 0)**3-.022*(1-c)*.5; e = np.minimum(t-lo, hi-t)
            if not (i == 0 and k == 0) and not (i == 3 and k == 2): e = np.minimum(e, r*(np.pi-np.abs(an))-(.016 if i != 3 else .010))
            mi = np.maximum(mi, e)
        if i == 1:                                                                                                                # hand: one plate for each phalanx
            j = np.where(on & (t > L*1.02))[0]; mh = np.full(len(j), .010)
            if len(j):
                ph = [p_ for f_ in s.fing['f']+[s.fing['t']] for p_ in ((f_[0], f_[1]), (f_[1], f_[2]+(f_[2]-f_[1])*.5))]; dd = [segd(Q[j], np.array(p0)/S, np.array(p1)/S) for p0, p1 in ph]; dm = np.stack([v_[0] for v_ in dd], 1); a_ = dm.argmin(1); tt = np.stack([v_[1] for v_ in dd], 1)[np.arange(len(j)), a_]; ln = np.array([np.linalg.norm(np.array(p1)-np.array(p0))/S for p0, p1 in ph])[a_]; mh = np.where((tt > .001), np.minimum(tt, 1-tt+.2)*ln-.0030, .0100-.0*tt)
            mi[j] = mh
        if i == 3: mi = np.where(z < .085, np.minimum(.03, np.where(y < B[1]-.045, B[1]-.052-y, y-B[1]+.036)), mi)
        co = np.abs(np.sin(an*(5.5 if i < 2 else 7)+t*9+1.3*fb+.8*wv)); m = np.where(on, mi, m); cord = np.where(on, co, cord)
    h = (s.sh_(P) if hasattr(s, 'sh_') else shell(s, x, y, z)) < .006; q = s.hq; hz = (P[:, 2]-s.hc)/q; hy = (P[:, 1]-s.hy)/q; hx = np.abs(P[:, 0])/q
    k = (hx < .115) & (hy < .105) & (hz > -.112-.10*np.minimum(hy, 0)+.55*np.maximum(hy-.02, 0)) & ~h | (y < -.172) & (z > 1.405) & (x < .13)
    e = np.minimum(np.abs(hx-.0), 9.); m = np.where(k, .02, m); m = np.where(h, .02, m); return m, cord, k, h
def cracks(s, P, k, h):
    """seams across skull and carapace: 0..1"""
    from races import cells
    S, q = s.S, s.hq; c = np.zeros(len(P)); i = np.where(h)[0]
    if len(i): e = cells(np.c_[np.abs(P[i, 0]), P[i, 1:]], 7.5/S, 2.); c[i] = np.exp(-((e[:, 1]-e[:, 0])/.050)**2)
    i = np.where(k)[0]
    if len(i):
        Q = np.c_[np.abs(P[i, 0]), P[i, 1:]]; y, z = (Q[:, 1]-s.hy)/q, (Q[:, 2]-s.hc)/q; e = cells(Q, 19./q, 7.); c[i] = np.exp(-((e[:, 1]-e[:, 0])/.055)**2)*sm(z+.35*y, .030, .050)
    return c
def finish(s, F):
    """relief on the finest skin, then carapace and thorns (F.d without them is kept in s.bare for the clothes)"""
    from characters import nz
    S = s.S; s.bones = getattr(s, 'bones', [])
    def relief(only=None):
        i = np.argwhere(np.abs(F.d) < .022*S)
        for j in np.array_split(i, max(1, len(i)//1500000)):
            P = F.lo+j.astype('f')*F.h; m, cord, k, h = plates(s, P); w = np.where(k | h, 0., 1.); lift = sm(m, -.0015, .0025); d = -w*(.0100*lift+.0034*np.exp(-(np.maximum(m, 0)/.0045)**2)*(m > 0))-w*(1-lift)*(.0085*np.sqrt(cord)-.0052)+.0042*cracks(s, P, k, h)
            st = P*np.array((1, 1, .42)); d += (.0048*np.clip(1-np.abs(nz(st, 15/S, 3))*4.2, 0, 1)**1.5-.0028*nz(st, 11/S, 23)+.0020*np.clip(1-np.abs(nz(P, 34/S, 9))*3.4, 0, 1))*np.where(k, .25, 1.)*lift*sm(m, .002, .014); F.d[j[:, 0], j[:, 1], j[:, 2]] += (d*S).astype('f')
    tall = F.d.shape[2]*F.h > 1.5*S; b0 = list(s.bones); X, Y, Z = F.grid()
    if tall: s.bare = F.d-np.float32(.0125*S); s.sh_ = lambda P: np.full(len(P), 1.); relief(); del s.sh_                       # cloth is cut on the smooth body, as thick as the plates
    K = np.empty_like(F.d)
    for a in range(0, F.d.shape[0], 32): K[a:a+32] = shell(s, X[a:a+32]/S, Y/S, Z/S)*S
    if tall:
        F.d = smin(F.d, K, .006*S).astype('f'); del K; i = np.argwhere(np.abs(F.d) < .016*S); P = F.lo+i.astype('f')*F.h; h = shell(s, P[:, 0]/S, P[:, 1]/S, P[:, 2]/S) < .006; i, P = i[h], P[h]; F.d[i[:, 0], i[:, 1], i[:, 2]] += (.0042*S*cracks(s, P, np.zeros(len(P), bool), np.ones(len(P), bool))).astype('f')
    else: F.d = smin(F.d, K, .006*S).astype('f'); del K; relief()
    thorns(s, F)
def cover(s, F, neck=True):
    """clothes stop at the rim of the carapace and leave the low jaws free"""
    S = s.S; X, Y, Z = F.grid()
    if F.d.dtype == np.float16: F.d = F.d.astype('f'); F.d *= F.h                                             # garments travel in half precision, counted in voxels
    if neck: ax = np.abs(X)/S; F.d = np.maximum(F.d, np.minimum(np.minimum(Z/S-1.392-.75*np.maximum(ax-.095, 0), .050-Y/S), .168-ax)*S).astype('f')
    for a in range(0, F.d.shape[0], 32): F.d[a:a+32] = np.maximum(F.d[a:a+32], (.0015-shell(s, X[a:a+32]/S, Y/S, Z/S))*S).astype('f')
def stiff(s, o):
    """carapace and its spikes are one solid piece on the chest"""
    from characters import verts, segd
    P = verts(o); S = s.S; on = shell(s, P[:, 0]/S, P[:, 1]/S, P[:, 2]/S) < .007; Q = np.c_[np.abs(P[:, 0]), P[:, 1:]]
    for a, b, ra, rb, k in s.bones:
        if k == 'spike': d, t = segd(Q, a, b); on |= (d < ra*1.5) & (t > .02)
    i = np.where(on)[0].tolist(); [g.remove(i) for g in o.vertex_groups]; o.vertex_groups['chest'].add(i, 1., 'REPLACE'); return len(i)
# ------------------------------------------------------------------ colour
def paint(s, P, N):
    from characters import nz, segd
    from mathutils import Euler
    S, q = s.S, s.hq; n = len(P); m, cord, k, h = plates(s, P); lift = np.where(k | h, 1., sm(m, -.0012, .0020)); cr = cracks(s, P, k, h); Q = np.c_[np.abs(P[:, 0]), P[:, 1:]]
    col = np.zeros((n, 3), 'f'); ro = np.zeros(n, 'f'); me = np.zeros(n, 'f'); em = np.zeros((n, 3), 'f')
    a = nz(P, 5/S, 3)+.45*nz(P, 13/S, 8); b = N[:, 2]*.9+N[:, 1]*-.35+.5*nz(P, 8/S, 11); hue = np.mod(.5+.30*a+.34*b, 1.)[:, None]*4                         # mother-of-pearl: the tone runs with the curve of the plate
    T = np.array(((.058, .057, .050), (.066, .092, .080), (.128, .108, .066), (.092, .064, .080), (.058, .057, .050)), 'f'); i = np.minimum(hue.astype(int), 3)[:, 0]; f_ = hue-i[:, None]; f_ = f_*f_*(3-2*f_); pl = T[i]*(1-f_)+T[i+1]*f_; pl *= (1+.22*nz(P, 38/S, 2))[:, None]
    sn = np.array((.125, .044, .030))*(.28+.95*cord[:, None]**1.5)*(1+.25*nz(P, 30/S, 6))[:, None]; w = lift[:, None]; col[:] = sn*(1-w)+pl*w; ro[:] = .50*(1-lift)+.30*lift; me[:] = .50*lift
    def mix(w, c, r=None, m_=None, g_=None):
        w = np.clip(w, 0, 1).astype('f'); col[:] = col*(1-w[:, None])+np.array(c, 'f')*w[:, None]
        for v, u in ((ro, r), (me, m_)):
            if u is not None: v[:] = v*(1-w)+u*w
        em[:] = em*(1-w[:, None])+(np.array(g_, 'f') if g_ is not None else 0)*w[:, None]
    body = ~(k | h); mix(.75*body*lift*np.exp(-(np.maximum(m-.001, 0)/.0045)**2), (.145, .088, .055), .42, .1); mix(.45*lift*sm(nz(P, 9/S, 21)+.4*nz(P, 33/S, 4), .35, .9), (.105, .050, .038), .45, .15)          # horny brown rims, rust-red stain
    st = P*np.array((1, 1, .42)); mix(.70*lift*(~k)*np.clip(1-np.abs(nz(st, 15/S, 3))*4.2, 0, 1)**1.5*sm(m, .002, .014), (.030, .018, .015), .5, .1); mix(.85*cr, (.026, .016, .015), .6, 0.); K = shell(s, P[:, 0]/S, P[:, 1]/S, P[:, 2]/S); 
    for a_, b_, ra, rb, kd in s.bones:
        lo, hi = np.minimum(a_, b_)-ra*1.6, np.maximum(a_, b_)+ra*1.6; i = np.where(((Q > lo) & (Q < hi)).all(1))[0]
        if not len(i): continue
        d, t = segd(Q[i], a_, b_); v = np.zeros(n); t_ = np.zeros(n); t_[i] = t; tol = (.0030*S if kd in ('thorn', 'spike', 'hoof', 'claw') else .0010*q); v[i] = 1-sm(d-(ra*(1-t)+rb*t), tol*.2, tol)
        if kd == 'tooth': mix(v*sm(t, .0, .1) if 0 else v, (.42, .34, .23), .28, 0.)
        elif kd == 'hook': mix(v, (.24, .145, .075), .30, 0.); mix(v*sm(t_, .4, 1)*.7, (.46, .33, .19), .26, 0.)
        else: mix(v*sm(t_, .05, .35), (.115, .070, .048), .40, .05); mix(v*sm(t_, .55, 1.)*.75, (.27, .185, .120), .32, 0.)
    y, z, x = (P[:, 1]-s.hy)/q, (P[:, 2]-s.hc)/q, Q[:, 0]/q; mix(k*(y > -.112)*(z < -.043)*(z > -.078)*(x < .043)*(y < -.040)*sm(-N[:, 1], -2, -1.5)*1.*(~np.isclose(col[:, 0], .42, atol=.12)), (.060, .012, .010), .35, 0.)     # throat
    c, r, rt = s.gem[0]; M = np.array(Euler([math.radians(v) for v in rt]).to_matrix().transposed()); u = (Q-np.array(c))@M.T/np.array(r); d = np.linalg.norm(u, axis=1); on = d < 1.10
    mix(np.exp(-(np.maximum(d-1.08, 0)/.42)**2)*.75*k*(~on), (.30, .075, .015), None, None, (.10, .018, .001)); mix(on*1., (1., .32, .03), .15, 0., (1.0, .23, .012)); core = 1-sm(np.hypot(u[:, 0]*.9, u[:, 2]*1.0), .15, .75); mix(on*core, (1., .78, .30), .12, 0., (1.6, .85, .20))
    return col, np.clip(ro, .1, 1), me, em, np.where(on, 0., lift*.6)
# ------------------------------------------------------------------ stance
_z = np.linspace(1.02, 2.20, 237); _t = .48*sm(_z, 1.02, 1.38); _cy = -np.r_[0, np.cumsum(np.sin(_t[1:])*np.diff(_z))]; _cz = 1.02+np.r_[0, np.cumsum(np.cos(_t[1:])*np.diff(_z))]
def stance(s, x, y, z):
    """upright build pose -> hunched, wide-legged (units of S)"""
    ax = np.abs(x); sg = np.sign(x); Sh, El = np.array(s.J['shoulder'])/s.S, np.array(s.J['elbow'])/s.S; line = Sh[0]+(Sh[2]-z)*(El[0]-Sh[0])/(Sh[2]-El[2]); w = sm(ax-line, -.150, -.055)*sm(ax, .19, .25)                  # arms hang from the shoulder, they do not bend with the back
    zb = z*(1-w)+Sh[2]*w; th = np.interp(zb, _z, _t)*(1-.55*w); cy, cz = np.interp(zb, _z, _cy), np.where(zb < 1.02, zb, np.interp(zb, _z, _cz)); u = z-zb; y1, z1 = cy+y*np.cos(th)-u*np.sin(th), cz+y*np.sin(th)+u*np.cos(th)
    h = sm(.35*(z-1.60)-y, .020, .105)*np.maximum(sm(z, 1.415, 1.475), sm(-y, .175, .200)*sm(z, 1.395, 1.420))*(1-sm(ax, .098, .145)); oy, oz = np.interp(1.54, _z, _cy)-.05, np.interp(1.54, _z, _cz)-.03; a = -.34*h; dy, dz = y1-oy, z1-oz; y1, z1 = oy+dy*np.cos(a)-dz*np.sin(a), oz+dy*np.sin(a)+dz*np.cos(a)      # the head looks ahead, not at the ground
    leg = np.clip((.90-z)/.90, 0, 1)*(1-w); return x+sg*np.minimum(ax/.05, 1)*.095*leg, y1, z1
