"""Hair as solid tapered locks that grow from the scalp, fall with gravity and rest on the head (no transparency needed)."""
import numpy as np
un = lambda v: v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def scalp(s, P):
    """0..1: how much of a scalp point carries hair. Head units: eyes at z 0, front is -y."""
    x, y, z = P[:, 0]/s.hq, P[:, 1]/s.hq, (P[:, 2]-s.eye[0][2])/s.hq; a = np.abs(x); st = lambda v, lo, hi: np.clip((v-lo)/(hi-lo), 0, 1)
    line = np.where(y < .0, .062-.55*np.clip(a-.030, 0, 1)*0+.0*a, .0); front = st(z-(.066-.30*np.clip(a-.028, 0, .05)), -.004, .004)
    side = st(y+.030-.35*np.clip(z, -1, .06), -.004, .006)*st(z, -.012, .004); back = st(y-.020, -.004, .008)*st(z, -.062, -.050); ear = np.clip((np.sqrt(((y-.110)/.026)**2+((z+.012)/.040)**2)-1)/.25, 0, 1)*(a > .055)+(a <= .055)
    return np.clip(np.maximum(np.maximum(front*(y < .10), side), back), 0, 1)*ear
def styles(s):
    import races
    if s.race in races.R: return races.styles(s)
    if s.sp == 'human' and not s.f:
        def comb(p, r): x, y, z = p; t = np.clip((y-.045)/.050, 0, 1); return np.array([.28*(1-t)+.24*x/.07+.55*t*(1-t)*2, -.55*(1-t)+.34*t, .10-.85*np.clip((.066-z)/.02, 0, 1)-.45*t])
        return dict(n=500, top=.0135, keep=lambda x, y, z: z > .050+.012*(y > .06), long=lambda x, y, z: .040+.016*np.clip(-y/.06, -.6, 1), w=.0080, lift=.38, grav=.35, comb=comb, seg=5, off=(.001, .008), col=(.050, .029, .017), shave=lambda x, y, z: 1.)
    if s.sp == 'human':
        def comb(p, r):
            x, y, z = p; q = 1. if x > .022 else -1.
            fr = y < .035; return np.array([q*.80 if z > .055 else .16*np.sign(x)*fr, (.42 if fr else .30) if z > .02 else .10, -.20 if z > .065 else -1.20])
        return dict(n=440, top=.0120, keep=lambda x, y, z: not (x > .046 and z < .050 and y < .13) and not (y < -.010 and z < .060), long=lambda x, y, z: (.215 if x < .022 else .120)-.35*max(0, .06-z)*(z < .06)-.03*(y > .06), w=.0112, lift=.05, grav=1.25, comb=comb, seg=8, off=(.002, .011), col=(.032, .019, .014), shave=lambda x, y, z: 1.)
    if s.sp == 'orrun':
        def comb(p, r): x, y, z = p; return np.array([.25*np.sign(x)*(abs(x) > .02), 1.15, .15 if y < .06 else -1.5])
        return dict(n=74 if not s.f else 110, top=.0140, keep=lambda x, y, z: z > .040 and y > -.052 and not (abs(x) > .036 and y < .055 and z > .035) and not (abs(x) > .043 and z > .018), long=lambda x, y, z: .19+(.05 if s.f else 0)-.55*max(0, y)*.5, w=.0150, lift=.25, grav=.8, comb=comb, seg=8, off=(.004, .016), col=(.060, .040, .028) if not s.f else (.17, .15, .13), shave=lambda x, y, z: 1., dread=True)
def grow(s, H, B, pts, nrm, seed=5):
    """-> verts, faces, colour, roughness, metal, lock coordinates. H/B: fields the locks may not enter."""
    S = styles(s); rg = np.random.default_rng(seed); q = s.hq; e = np.array([0, 0, s.eye[0][2]]); L = (pts-e)/q; ok = (S['mask'](*L.T) if 'mask' in S else scalp(s, pts) > .6) & np.array([bool(S['keep'](*p)) for p in L]); idx = np.where(ok)[0]; rg.shuffle(idx)
    A = pts[idx]; r = .9*np.sqrt(max(len(idx), 1)); lo, hi = .002*q, .03*q; best = []
    for _ in range(14):        # blue-noise roots: the spacing that yields the wanted number
        d = (lo+hi)/2; cell = {}; keep = []
        for i, p in zip(idx, A):
            c = tuple((p/d).astype(int)); near = [j for a in (-1, 0, 1) for b in (-1, 0, 1) for g in (-1, 0, 1) for j in cell.get((c[0]+a, c[1]+b, c[2]+g), ())]
            if near and (np.linalg.norm(pts[near]-p, axis=1) < d).any(): continue
            cell.setdefault(c, []).append(i); keep.append(i)
            if len(keep) > S['n']*1.6: break
        if len(keep) > S['n']: lo = d
        else: hi = d
        best = keep if abs(len(keep)-S['n']) < abs(len(best)-S['n']) or not best else best
    def dist(P): return np.minimum(H.sample(P), B.sample(P))
    n = len(best); P = pts[best].copy(); N = nrm[best]; l = (P-e)/q; ln = np.array([S['long'](*p) for p in l])*q*rg.uniform(.78, 1.18, n); w = S['w']*q*rg.uniform(.75, 1.30, n); off = rg.uniform(*S['off'], n)*q; k = S['seg']; tw = rg.normal(0, .16 if S.get('dread') else .10, (n, 3)); path = [P-N*.0025*q]; C = np.array([S['comb'](p, rg) for p in l]); dr = un(N*S['lift']+un(C)*(1-S['lift']*.5)+tw)
    for i in range(1, k+1):
        l = (P-e)/q; C = un(np.array([S['comb'](p, rg) for p in l])+tw*.8); h = .002*q; G = un(np.stack([dist(P+np.eye(3)[a]*h)-dist(P-np.eye(3)[a]*h) for a in range(3)], 1)); C = un(C-G*(C*G).sum(1, keepdims=True)*.9)
        dr = un(dr*.45+C*.55+np.array([0, 0, -1.])*S['grav']*.42*(i/k)); near = dist(P) < .014*q; dr = np.where(near[:, None], un(dr-G*np.maximum((dr*G).sum(1, keepdims=True)-(S['lift']*.55 if i == 1 else .04), 0)), dr); P = P+dr*(ln/k)[:, None]
        for _ in range(3):
            d = dist(P); h = .0015*q; G = un(np.stack([dist(P+np.eye(3)[a]*h)-dist(P-np.eye(3)[a]*h) for a in range(3)], 1)); push = np.clip(off*min(1, .35+i/k)+.0012*q-d, 0, .012*q); pull = np.where(d < .0145*q, np.clip(d-S['top']*q*min(1, .4+i/k), 0, .012*q), 0); P = P+G*(push-pull)[:, None]
        path.append(P)
    path = np.stack(path, 1); V, F, col, ro, me, lc = [], [], [], [], [], []; base = np.array(S['col']); dread = S.get('dread'); m = 6 if dread else 4
    for j in range(n):
        p = path[j]; t = un(np.gradient(p, axis=0)); up = []; 
        for i in range(k+1):
            h = .002*q; d0 = [float(dist(p[i:i+1]+np.eye(3)[a]*h)[0]-dist(p[i:i+1]-np.eye(3)[a]*h)[0]) for a in range(3)]; g = np.array(d0); g = g if np.linalg.norm(g) > 1e-7 else (up[-1] if up else N[j]); g = g-t[i]*(g@t[i]); g = un(g); g = un(g*.5+up[-1]*.5) if up else g; up.append(g)
        up = np.array(up); sd = np.cross(t, up); vb = len(V); shade = rg.uniform(.84, 1.20); hue = rg.uniform(-.06, .06)
        for i in range(k+1):
            u = i/k; W = w[j]*((1-.45*u) if dread else (.75+.55*np.sin(min(u*1.6, 1)*np.pi/2))*(1-u**2.6)+.03); W = W*(1+.13*np.sin(i*2.6+j)) if dread else W; T_ = W*(.95 if dread else .42)
            if i == 0: W *= .45; T_ *= .45                                          # the root sinks into the scalp
            if i == k: W *= .35 if dread else .12; T_ *= .35 if dread else .2
            for a in range(m):
                an = 2*np.pi*a/m+(0 if dread else 0); V.append(p[i]+sd[i]*W*np.cos(an)*.5+up[i]*T_*np.sin(an)*.5); c = base*shade*(.62+.62*u)*(1+np.array([hue, 0, -hue])); ring = dread and j % 5 == 0 and i == k-1
                col.append((.42, .25, .10) if ring else c); ro.append(.38 if ring else .50); me.append(.9 if ring else 0.); lc.append((np.cos(an)*.5*W/q*60+j*3.1, np.sin(an)*.6+j*1.7, u*ln[j]/q*9))
        for i in range(k):
            for a in range(m): b = (a+1) % m; F.append((vb+i*m+a, vb+i*m+b, vb+(i+1)*m+b, vb+(i+1)*m+a))
        F.append(tuple(vb+k*m+a for a in range(m))); F.append(tuple(vb+m-1-a for a in range(m)))
    return np.array(V), F, np.clip(np.array(col), 0, 1), np.array(ro), np.array(me), np.array(lc)
