"""Bodies of the peoples that are not human, each sculpted on its own plan (units: fractions of S, not of a human).
Korrath: deep-chested desert reptile, 1.95 m, thick neck, long toothed muzzle, tail. Orrun: four-armed giant, 2.30 m, barrel trunk, no waist, huge hands."""
import numpy as np, math
from pmcore import *
import races
def smooth(F, H, k): a, b = F.d, H.d; F.d = np.minimum(a, b)-(np.maximum(k-np.abs(a-b), 0)/k)**2*k*.25
def sculpt(s, h, bd=None):
    from characters import Field, V, nz, head
    J, S, T, f = s.J, s.S, s.T, s.f; kor = s.sp == 'korrath'; reach = J['wrist'][0]+.27*S; s.bones = []
    F = Field((-reach, -.38*S, -.012), (reach, (1.12 if kor else .38)*S, 1.99*S), h) if bd is None else Field(*bd, h); r = lambda x: x*S*T
    E = lambda x, y, z, a, b, c, k=.035, rot=(0, 0, 0), mode='add': F.ell((x*S, y*S, z*S), (a*S, b*S, c*S), k*S, rot, mode)
    C = lambda a, b, ra, rb, k=.03, mode='add', mir=True: F.cap(tuple(v*S for v in a), tuple(v*S for v in b), ra*S, rb*S, k*S, mode=mode, mir=mir)
    if s.sp in races.OWN: races.torso(s, F, E, C)
    elif kor:
        g = .90 if f else 1.
        E(0, .018, 1.315, .162*g, .134, .185); E(0, .002, 1.12, .128*g, .108, .16); E(0, .018, .965, .124*(1.08 if f else 1), .108, .11, .06)
        C((.118*g, .055, 1.40), (.092*g, .040, 1.13), .070, .042, .05)                                                       # lats
        E(.070*g, -.070, 1.385, .092*g, .044, .066, .045, (0, 12, 0)); C((0, -.130, 1.45), (0, -.112, 1.22), .010, .008, .03, 'sub', False)                    # keeled breast
        C((0, .062, 1.590), (.185*g, .030, 1.480), .054, .052, .05); E(.085*g, .112, 1.395, .060, .034, .085, .03); E(.078, .078, .925, .080, .075, .085)
        for i in range(3): E(.034*g, -.098+.004*i, 1.215-.062*i, .036, .018, .030, .022)
        C((0, .172, 1.42), (0, .130, 1.06), .012, .010, .03, 'sub', False)
        C((0, .038, 1.46), (0, .022, 1.640), .086*(.88 if f else 1), .064*(.92 if f else 1), .05, mir=False); C((.046, .020, 1.640), (.075, -.030, 1.470), .020, .024, .03); C((.030, -.036, 1.610), (.022, -.060, 1.455), .020, .020, .03)                 # neck cords
    else:
        g = .88 if f else 1.
        E(0, .020, 1.310, .212*g, .162*g, .200, .05); E(0, -.010, 1.105, .182*(.90 if f else 1), .150*(.86 if f else 1), .165, .05); E(0, .012, .955, .182*(1.02 if f else 1), .134, .105, .05)
        C((.150*g, .060, 1.38), (.135*g, .050, 1.12), .092, .062, .06); C((0, .070, 1.605), (.225*g, .035, 1.500), .074, .072, .06)                       # lats, traps up to the ears
        E(.098*g, -.098*g, 1.390, .120*g, .052, .076, .038, (0, 10, 0)); E(.092*g, -.112*g, 1.262, .098*g, .040, .050, .034, (0, 14, 0))                         # one breast muscle for each pair of arms
        if f: E(.082, -.128, 1.335, .080, .066, .070, .03)
        E(.112*g, .140*g, 1.405, .078, .044, .090, .03); E(.098*g, .132*g, 1.235, .066, .036, .062, .03); E(.095, .082, .915, .098, .086, .092, .04)
        for i, z in enumerate((1.165, 1.095, 1.025)): E(.044, -.146*(.88 if f else 1)+.002*i, z, .044, .020, .032, .018)
        C((0, .212*g, 1.43), (0, .176, 1.04), .016, .012, .035, 'sub', False)
        C((0, .052, 1.48), (0, .036, 1.600), .112*(.86 if f else 1), .082*(.90 if f else 1), .05, mir=False)
    # legs: thick quadriceps, calf high on the shin
    HP, K, A, B, TO = (np.array(J[k]) for k in ('hip', 'knee', 'ankle', 'ball', 'toe')); L = lambda t, dx=0, dy=0: tuple(HP*(1-t)+K*t+np.array((dx*S*T, dy*S*T, 0))); M = lambda t, dx=0, dy=0: tuple(K*(1-t)+A*t+np.array((dx*S*T, dy*S*T, 0))); c = lambda a, b, ra, rb, k=.03: F.cap(a, b, r(ra), r(rb), k*S)
    c(tuple(HP), tuple(K), .080, .047); c(L(.10, .012, -.020), L(.70, .008, -.018), .058, .042); c(L(.30, -.018, -.016), L(.86, -.018, -.020), .042, .027, .02); c(L(.10, 0, .026), L(.80, 0, .016), .056, .036); F.ell((K[0], K[1]-r(.034), K[2]+.004*S), (r(.028), r(.018), .036*S), .018*S)
    c(tuple(K), tuple(A), .044, .032); c(M(.12, .016, .024), M(.42, .010, .020), .042, .028, .025); c(M(.14, -.018, .022), M(.48, -.010, .018), .041, .026, .025); c(M(.08, 0, -.018), M(.82, 0, -.010), .024, .020, .025); c(M(.6, 0, .018), (A[0], A[1]+.036*S, .046*S), .016, .020, .02)
    c((A[0], A[1]+.034*S, .040*S), (B[0], B[1]+.01*S, .036*S), .036, .036); c((A[0], A[1]-.006*S, .085*S), (B[0]-.004*S, B[1]+.02*S, .044*S), .032, .029)
    for i in range(3):
        u = (i-1)*.5; x = B[0]+u*.088*S*T; x1 = B[0]+u*.112*S*T; y1 = TO[1]+.020*abs(u)*S; F.cap((x, B[1]+.015*S, .030*S), (x1, y1, .022*S), r(.0185), r(.0165), .010*S); F.ell((x1, y1+.004*S, .024*S), r(.0185), .006*S)
        a0, a1 = (x1, y1-.008*S, .026*S), (x1+u*.012*S, y1-.052*S, .007*S); F.cap(a0, a1, .0125*S*(1.15 if kor else 1), .0020*S, .003*S); s.bones.append((a0, a1, .0125*S*1.15, .003*S, 'claw'))
    # arms
    for tag, a, b, c_ in s.arms:
        q = 1. if tag == '' else .84; X_, Y_, Z_ = (np.array(J[k]) for k in (a, b, c_)); ud = (Y_-X_)/np.linalg.norm(Y_-X_); out = np.array((-ud[2], 0, ud[0])); out = out if out[2] > 0 else -out; off = lambda P, o, y: tuple(P+out*o*S*T*q+np.array((0, y*S*T*q, 0))); U = lambda t, o=0, y=0: off(X_*(1-t)+Y_*t, o, y); G = lambda t, o=0, y=0: off(Y_*(1-t)+Z_*t, o, y); cc = lambda p0, p1, ra, rb, k=.022: F.cap(p0, p1, r(ra)*q, r(rb)*q, k*S)
        cc(tuple(X_), tuple(Y_), .044, .036, .03); cc(U(-.02, .010, 0), U(.30, .014, 0), .056, .038, .028); cc(U(.0, 0, -.020), U(.28, .004, -.016), .044, .030, .02); cc(U(.0, 0, .022), U(.28, .004, .018), .044, .030, .02)           # three heads of the shoulder
        cc(U(.36, -.004, -.018), U(.72, -.004, -.017), .037, .034, .018); cc(U(.30, 0, .024), U(.66, 0, .020), .040, .034, .018); cc(U(.66, 0, .016), U(1, 0, .010), .028, .026, .02)
        t0 = (.105 if s.sp != 'orrun' else .150)*S; z0 = (1.36 if tag == '' else 1.19)*S; F.cap(U(.02, -.030, 0), (t0, .015*S, z0), r(.036)*q, r(.050)*q, .05*S)
        cc(tuple(Y_), tuple(Z_), .035, .027, .025); cc(G(.02, .006, -.014), G(.44, .004, -.008), .038, .030, .02); cc(G(.05, .0, .016), G(.52, 0, .010), .036, .028, .02); F.ell(U(1, 0, .022), r(.021)*q, .016*S)
        Wr, d, fw, n, gg = s.fing['palm'+tag]; fr = .0150*gg*(.90 if f else 1)
        F.cap(tuple(Wr), tuple(Wr+d*.050*gg), .024*gg, .028*gg, .016*gg)
        for b0, m0, e0 in s.fing['f'+tag]:
            F.cap(tuple(Wr+d*.030*gg+(b0-Wr-d*float((b0-Wr)@d))*.6), tuple(b0), .0195*gg, fr*1.20, .014*gg); F.ell(tuple(b0), fr*1.28, .004*gg); F.cap(tuple(b0), tuple(m0), fr*1.12, fr, .004*gg); F.ell(tuple(m0), fr*1.12, .003*gg); F.cap(tuple(m0), tuple(e0), fr*1.0, fr*.86, .004*gg)
        b0, m0, e0 = s.fing['t'+tag]; F.cap(tuple(Wr+d*.014*gg), tuple(b0), .021*gg, fr*1.5, .014*gg); F.cap(tuple(b0), tuple(m0), fr*1.42, fr*1.15, .008*gg); F.cap(tuple(m0), tuple(e0), fr*1.15, fr*.95, .004*gg)
        for b0, m0, e0 in s.fing['f'+tag]+[s.fing['t'+tag]]:
            dd = (e0-m0)/np.linalg.norm(e0-m0); kv = kor or s.sp == 'vexari'; L_ = .034 if kv else .017; a0, a1 = tuple(e0+dd*.004*gg), tuple(e0+dd*L_*gg+n*L_*.40*gg); F.cap(a0, a1, fr*(.66 if kv else .80), .0016 if kv else fr*.42, .003*gg); s.bones.append((a0, a1, fr*(.72 if kv else .86), .003 if kv else fr*.5, 'claw'))
    # hide: folds, and for the giant the cracked, stone-like plates of his people
    if s.sp == 'orrun':
        i = np.argwhere(np.abs(F.d) < .012*S)
        if len(i):
            P = F.lo+i.astype('f')*F.h; z = P[:, 2]/S; ax = np.abs(P[:, 0])/S; w = nz(P, 9/S, 3); lines = 1-np.minimum(np.abs(nz(P+.02*S*w[:, None], 15/S, 4)), np.abs(nz(P, 19/S, 31))); thick = np.clip((P[:, 1]/S-.02)/.10, 0, 1)*(z > .95)+np.clip((ax-.24)/.05, 0, 1)*(z > .9)+.35; thick = np.clip(thick, 0, 1)*(z < 1.56)
            v = .0038*S*np.clip((lines-.86)/.14, 0, 1)**1.5*thick-.0024*S*thick*np.clip(1-np.abs(nz(P, 15/S, 4))*0-.5, 0, 1)*0+.0016*S*nz(P, 26/S, 8)*thick; F.d[i[:, 0], i[:, 1], i[:, 2]] += v.astype('f')
    H = F.like(); head(s, H); smooth(F, H, (.030 if kor else .026)*S)
    if s.sp in races.OWN: races.finish(s, F, H)
    if kor:
        t = s.tail; R2 = [.098, .082, .064, .046, .029, .009]
        for i in range(5): F.cap(t[i], t[i+1], r(R2[i])*.95, r(R2[i+1])*.95, .035*S, mir=False)
        s.bare = F.d.copy() if bd is None else getattr(s, 'bare', None)                                # cloth is cut on the body without its spines
        for i in range(19):
            u = i/18*4.5; j = min(4, int(u)); c0 = np.array(t[j])*(1-u+j)+np.array(t[j+1])*(u-j); rr = r(R2[j]*(1-u+j)+R2[j+1]*(u-j))*.95; a0, a1 = tuple(c0+np.array((0, .25*rr, rr*.80))), tuple(c0+np.array((0, .8*rr+.028*S, rr*.95+.046*S*(1-u*.15)))); F.cap(a0, a1, .015*S*(1-u*.13), .0015, .006*S, mir=False); s.bones.append((a0, a1, .015*S*(1-u*.13), .002, 'spine'))
        for i in range(4): z = 1.60-.043*i; a0, a1 = (0, (.085+.013*i)*S, z*S), (0, (.128+.018*i)*S, (z+.020)*S); F.cap(a0, a1, .015*S, .002, .006*S, mir=False); s.bones.append((a0, a1, .015*S, .002, 'spine'))
    return F, H
def korrath_head(s, F, P, E, C, eye):
    """long muzzle, real gape with interlocking teeth, brow running into horns swept back"""
    q, f = s.hq, s.f; m = 0 if f else 1
    def B(a, b, ra, rb, k=.004, kind='horn', mir=True): C(a, b, ra, rb, k, mir=mir); s.bones.append((P(*a), P(*b), ra*q, rb*q, kind))
    E(0, .028, .022, .064, .086, .062); E(.030, .010, -.022, .040, .060, .045, .03); C((0, -.010, .010), (0, -.158, -.022), .050, .0285, .03, .86, mir=False); C((.012, -.050, .020), (.010, -.150, -.006), .024, .016, .015)
    C((.034, .010, -.050), (.011, -.140, -.058), .026, .0165, .02, .80); C((0, -.040, -.056), (0, -.146, -.060), .030, .0170, .02, .70, mir=False); E(.052, .008, -.030, .024, .044, .036, .02)      # lower jaw and its muscle
    C((0, -.050, -.0405), (0, -.210, -.0475), .062, .050, .0015, .034, mode='sub', mir=False)                                                               # the gape
    for i in range(7):
        y = -.072-.0145*i; t = i/6; x = .0445*(1-t)+.0200*t; L = (.0125 if i in (1, 5) else .0085); B((x, y, -.0375-.001*i*.5), (x*.97, y-.001, -.0405-L), .0033, .0005, .0008, 'tooth')
        if i < 6: B((x*.93, y-.0072, -.0500), (x*.95, y-.0080, -.0470+L*.62), .0030, .0005, .0008, 'tooth')
    C((.040, -.070, .036), (.054, .012, .046), .0125+.002*m, .0125, .012); eye(.0405, -.0560, .0170, .0130, .56, 10, .0022)
    E(.0135, -.1740, -.0085, .0050, .0060, .0040, .003, mode='sub'); C((.008, -.150, .010), (.013, -.176, .000), .0070, .0050, .006)
    B((.050, .016, .050), (.066, .078, .074), .0165, .0125, .008); B((.066, .078, .074), (.070, .150*(1 if m else .85), .078), .0125, .0016, .002); B((.062, .030, .012), (.090, .092, .014), .0110, .0014, .006); B((.058, .026, -.030), (.082, .072, -.046), .0090, .0012, .006)
    for i in range(4): B((0, -.012+.030*i, .078+.004*math.sin(i)), (0, .016+.033*i, .106-.006*i), .0095, .0012, .006, 'horn', False)
    for i in range(3): B((.020+.007*i, -.112+.040*i, -.068), (.024+.010*i, -.104+.044*i, -.090), .0058, .0009, .004)
    for i in range(3): B((.030+.008*i, -.066+.026*i, .046), (.034+.009*i, -.050+.028*i, .060), .0050, .0009, .003)
