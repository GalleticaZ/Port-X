"""Clothes and armour with a tailor's and an armourer's logic.
Every part has a reason to stay on: undersuit closes neck, armpits and elbows; plates sit on it and are held by straps, hinges or the belt;
joints are left free to bend; cloth folds only where the body compresses it. Each part writes a label, so paint follows the real pieces."""
import numpy as np, math
mx, mn = np.maximum, np.minimum
V = lambda *a: np.array(a, 'f')
PAL = dict(
    human=dict(cl=(.105, .125, .140), cl2=(.27, .235, .165), pt=(.090, .085, .072), lt=(.080, .050, .030), su=(.030, .033, .038), ar=(.60, .60, .585), a2=(.115, .122, .135), ac=(.040, .150, .300), dk=(.045, .048, .055), mt=(.42, .43, .45), gl=(.05, .62, .95), am=.10, soft=(.23, .20, .15)),
    korrath=dict(cl=(.215, .030, .020), cl2=(.26, .17, .085), pt=(.070, .050, .038), lt=(.070, .036, .021), su=(.032, .026, .024), ar=(.46, .37, .22), a2=(.075, .068, .064), ac=(.36, .150, .060), dk=(.040, .035, .032), mt=(.36, .33, .30), gl=(1., .10, .015), am=.35, soft=(.25, .035, .022)),
    orrun=dict(cl=(.150, .092, .055), cl2=(.29, .23, .15), pt=(.105, .078, .054), lt=(.105, .060, .032), su=(.045, .036, .030), ar=(.20, .16, .13), a2=(.09, .075, .06), ac=(.30, .022, .014), dk=(.050, .040, .032), mt=(.30, .26, .23), gl=(1., .38, .03), am=.5, soft=(.22, .16, .10)))
HARD = ('plate', 'accent', 'band', 'dark', 'metal', 'glow')
class Wear:
    def __init__(w, B): w.F = B.like(); w.F.lab = np.zeros(w.F.d.shape, np.uint8); w.names = ['none']; w.F.pid = np.zeros(w.F.d.shape, np.uint8); w.sg = 1; w.hard = w.prev = None; w.gap = 0.
    def id(w, n):
        if n not in w.names: w.names.append(n)
        return w.names.index(n)
    def seg(w, k, gap):
        """Start another rigid part (cop, greave, pauldron...). It keeps a real clearance to the parts already there, so a joint can turn without tearing metal."""
        w.sg = k; w.gap = gap; w.prev = w.hard; return w
    def put(w, e, n):
        e = np.broadcast_to(e, w.F.d.shape); hd = n in HARD
        if (hd or n == 'strap') and w.prev is not None: e = mx(e, w.gap-w.prev)      # a strap would bridge the joint as well
        if hd: w.hard = e.astype('f') if w.hard is None else mn(w.hard, e).astype('f')
        m = e < w.F.d; w.F.lab[m] = w.id(n); w.F.pid[m] = w.sg if hd else 0; w.F.d = mn(w.F.d, e).astype('f'); return w
    def cut(w, e): w.F.d = mx(w.F.d, -e).astype('f'); return w
    def clip(w, e): w.F.d = mx(w.F.d, e).astype('f'); return w
def cham(a, b, c): return mx(mx(a, b), (a+b+c)*.7071)
def garments(s, B, H, BF=None, SF=None, names=None):
    import characters as ch, races
    J, S, W, T, p, c = s.J, s.S, s.W, s.T, s.p, races.PAL.get(s.race) or PAL[s.sp]; X, Y, Z = B.grid(); aX = np.abs(X); sg = np.sign(X); d = B.d; BF = BF or B; x, y, z = aX/S/W, Y/S/s.Ty, Z/S; hum, kor, orr = (s.sp == k for k in ('human', 'korrath', 'orrun')); fem = s.f
    soft = B.copy(); soft.ell(p(0, .0, 1.15), (.137*S*W, .108*S*T, .200*S), .05*S); soft.ell(p(0, -.012, 1.33), (.150*S*W, .118*S*T*(.98 if fem else 1.), .130*S), .05*S); ds = soft.d; out = {}
    armt = {tag: (ch.tcoord(B, J[a], J[b]), ch.tcoord(B, J[b], J[w_])) for tag, a, b, w_ in s.arms}
    arms = None
    for tag in armt:
        t, r, L = armt[tag][0]; t2, r2, L2 = armt[tag][1]; e = mn(mx((.10 if hum else .04 if kor else .20)*L-t, r-(.13 if not orr else .092)*S*T), mx(-t2-.05*S, r2-.12*S*T)); arms = e if arms is None else mn(arms, e)
    hands = None
    for tag in armt: t2, r2, L2 = armt[tag][1]; q = mx(-t2, r2-.14*S); hands = q if hands is None else mn(hands, q)
    if kor:
        tt = np.full_like(d, 1.)                                                   # the root of the tail wears a sleeve of the same cloth, closed by a leather ring
        for a, b in zip(s.tail, s.tail[1:]): t, r, L = ch.tcoord(B, a, b, False); tt = mn(tt, np.where((t > -.02) & (t < L+.02), r, 1.))
        t1, r1_, L1 = ch.tcoord(B, s.tail[0], s.tail[1], False); cutt = mn(t1-.62*L1, .135*S-tt); ring = lambda off: cham(d-off*S, mx(np.abs(t1-.60*L1)-.0140*S, mx(r1_-.150*S, .10*S-Y)), .004*S); sf_ = B.like(); [sf_.cap(a_, tuple(np.array(b_)+(np.array(b_)-np.array(a_))*.4), ra+.0020*S, .0040*S, 0, mir=False) for a_, b_, ra, rb, k_ in s.bones if k_ == 'spine']; slit = -sf_.d; nota = lambda e: mx(mx(e, cutt), slit)      # the dorsal spines pass through slits in the cloth
    else: nota = lambda e: e
    ridge = lambda q: 1-2*np.abs(np.sin(q))**.75                                    # round crest, sharp valley: how cloth really folds
    wob = 1.3*np.sin(X*(23/S)+Y*(17/S))+1.1*np.sin(Z*(19/S)-Y*(29/S)); hole = mx(np.sqrt(X**2+(Y-.015*S)**2)-.072*S*T, 1.47*S-Z) if hum else mx(np.sqrt(X**2+(Y-(.040 if orr else .030)*S)**2)-(.142 if orr else .104)*(.9 if fem else 1)*S, (1.455+(0 if s.sp == 'vexari' else .21)*np.clip((Y/S+.010)/.075, 0, 1))*S-Z)      # round neckline, open to the front only; the great trapezius stays covered
    neckl = hole; ring_ = mx(np.sqrt(X**2+(Y-.030*S)**2)-.104*(.9 if fem else 1)*S, 1.455*S-Z) if kor else hole; hole = hole*0+9. if kor or s.sp == 'pyrran' else hole                                 # the thick neck wears its suit high: only the open jacket has a neckline
    def limb(t0, t1, L, th=0.): return mx(t0*L-t1[0], t1[0]-th*L)
    def frame(a, b):                                                               # outward / forward components around a limb
        a, b = V(*a), V(*b); u = (b-a)/np.linalg.norm(b-a); o = V(1, 0, 0) if abs(u[0]) < .5 else V(0, 0, 1); o = o-u*(o@u); o /= np.linalg.norm(o); f = np.cross(o, u); f = f*(-1 if f[1] > 0 else 1); q0, q1, q2 = aX-a[0], Y-a[1], Z-a[2]; return q0*o[0]+q1*o[1]+q2*o[2], q0*f[0]+q1*f[1]+q2*f[2]
    def facet(o, f, r): return mx(mx(r, 0) if not hum else mx(mx(np.abs(o), np.abs(f)), (np.abs(o)+np.abs(f))*.7071), 0)
    fold = np.zeros_like(d)
    for tag in armt:
        t, r, L = armt[tag][0]; t2, r2, L2 = armt[tag][1]; near = r2 < .13*S*T
        fold = fold+np.where((t > -.05*S) & (r < .15*S*T) & (t < L+.02*S), .0024*S*np.exp(-((t-L)/(.055*S))**2)*ridge(t/(.0125*S)+wob*.5)+.0022*S*np.exp(-((t-.03*S)/(.045*S))**2)*ridge((Y+.4*Z)/(.015*S)+wob*.4), 0)
        fold = fold+np.where((t2 > 0) & near, .0024*S*np.exp(-(t2/(.05*S))**2)*ridge(t2/(.0125*S)+wob*.5)+.0026*S*np.exp(-((t2-.66*L2)/(.045*S))**2)*ridge(t2/(.0105*S)+wob*.35), 0)
    body_f = np.where(arms > 0, .0030*S*np.exp(-((z-1.035)/.045)**2)*ridge(Z/(.017*S)+wob*.55)+.0020*S*np.exp(-((z-1.18)/.10)**2)*ridge((Z-.8*aX)/(.030*S)+wob*.6)+.0022*S*np.exp(-(((x-.15)/.05)**2+((z-1.38)/.08)**2))*ridge((aX*.7+Z)/(.016*S)+wob*.4), 0)
    # ------------------------------------------------------------ field jacket (human) / padded vest (Korrath, Orrun)
    def top():
        w = Wear(B); slv = .84 if hum else 0; reg = mx(mx(.945*S-Z, Z-1.560*S if hum else Z-1.615*S-.60*mn(Y, .045*S)), mx(aX-.24*S*W, -arms))
        if slv: t, r, L = armt[''][0]; t2, r2, L2 = armt[''][1]; reg = mn(reg, mx(mx(-t-.03*S, t2-slv*L2), mn(r-.155*S*T, r2-.13*S*T)))
        reg = mx(reg, -neckl); bl = .010*S*np.exp(-((z-1.045)/.035)**2)*(arms > 0); base = ds-.0135*S-fold-body_f-bl; op = mx(aX-(.006*S+mx(Z-1.33*S, 0)*.40), Y)          # open collar, closed front
        w.put(cham(base, mx(reg, -op), .004*S), 'cloth'); w.put(mx(ds-.0095*S, mx(mx(1.0*S-Z, Z-1.50*S), mx(aX-.10*S*W, Y+.02*S))), 'shirt')
        w.put(mx(np.abs(ds-.0175*S)-.0055*S, mx(mx(np.abs(aX-.0155*S-mx(Z-1.33*S, 0)*.40)-.0125*S, Y+.02*S), mx(.985*S-Z, Z-1.49*S))), 'trim'); w.put(mx(mx(np.abs(aX)-.0032*S, Y), mx(ds-.0190*S-.0012*S*np.sign(np.sin(Z/(.0022*S))), mx(.985*S-Z, Z-1.335*S))), 'metal')
        if not hum: nr_ = np.sqrt(X**2+(Y-(.040 if orr else .030)*S)**2)-(.150 if orr else .112)*(.9 if fem else 1)*S; w.put(cham(np.abs(nr_)-.0085*S, mx(mx(ds-.034*S, Z-1.600*S-.45*mn(Y, .08*S)), mx(1.44*S-Z, -mx(aX-.040*S, Y))), .004*S), 'trim')      # collar that rides over the shoulders
        co = np.sqrt(X**2+(Y-.020*S)**2)-(.090*S*T+mx(Z-1.50*S, 0)*.35)+(0 if hum else 9.); w.put(cham(np.abs(co)-.0060*S, mx(np.abs(Z-1.527*S-.22*(Y+.02*S))-.030*S, -(mx(aX-.034*S, Y))), .004*S), 'trim')                                   # stand collar
        if orr: w.clip(mn(mn(Z-1.525*S, -(Y+.045*S)), .150*S-aX))                                      # nothing floats at the throat
        w.put(cham(ds-.0215*S-bl*.5, mx(np.abs(Z-.965*S)-.024*S, aX-.24*S*W), .006*S), 'trim')
        if slv: t2, r2, L2 = armt[''][1]; w.put(cham(d-.0150*S, mx(np.abs(t2-(slv-.045)*L2)-.022*S, r2-.12*S*T), .005*S), 'trim')
        yk = mx(ds-.0195*S-fold, mx(mx(mx(1.425*S-Z-.10*aX, reg), aX-.185*S*W), -op)); w.put(yk, 'yoke')                                                       # shoulder yoke
        for x0, z0, ww, hh, n in ((.082, 1.300, .044, .042, 'pocket'), (.092, 1.085, .050, .050, 'pocket')):                                         # chest and hip pockets with flaps
            if fem and z0 > 1.2: z0 -= .035
            w.put(cham(ds-.0225*S, mx(np.abs(aX-x0*S*W)-ww*S*W, mx(np.abs(Z-z0*S)-hh*S, Y)), .008*S), n); w.put(cham(ds-.0265*S, mx(np.abs(aX-x0*S*W)-(ww+.004)*S*W, mx(np.abs(Z-(z0+hh-.006)*S+.12*np.abs(aX-x0*S*W)*-1)-.015*S, Y)), .004*S), 'flap'); w.put(mx(np.sqrt((aX-x0*S*W)**2+(Z-(z0+hh-.012)*S)**2)-.0052*S, mx(ds-.0290*S, Y)), 'metal')
        st = np.abs(X*.895+(Z-1.30*S)*.447); w.put(cham(ds-.0275*S, mx(st-.0185*S, mx(mx(.99*S-Z, Z-(1.56 if hum else 1.66)*S), mx(-arms, -hole))), .004*S), 'strap'); w.put(cham(ds-.0330*S, mx(mx(st-.0255*S, np.abs(-X*.447+(Z-1.30*S)*.895-.030*S)-.017*S), Y), .003*S), 'metal')      # sling and its buckle
        w.clip(-(d-.0030*S)); w.F.d = nota(w.F.d).astype('f'); return w
    # ------------------------------------------------------------ work trousers
    kn, hp, an = J['knee'], J['hip'], J['ankle']
    def pants():
        w = Wear(B); reg = mx(mx(.115*S-Z, Z-1.000*S), aX-.26*S*W); reg = mx(reg, -arms) if not orr else reg; k = np.clip((z-.27)/.05, 0, 1); back = np.clip((Y-kn[1])/(.05*S)+.5, 0, 1)
        f = .0034*S*np.exp(-((z-kn[2]/S)/.050)**2)*ridge(Z/(.0135*S)+wob*.45)*(.25+.75*back)+.0036*S*np.exp(-((z-.345)/.045)**2)*ridge(Z/(.0150*S)+wob*.5)+.0026*S*np.exp(-(((x-.05)/.06)**2+((z-.895)/.05)**2))*ridge((Z+.9*aX)/(.016*S)+wob*.3)+.0016*S*np.exp(-((z-.70)/.10)**2)*ridge((Z+.5*Y)/(.036*S)+wob*.6)
        loose = (.0065+.0085*k+.010*k*np.exp(-((z-.345)/.050)**2)+.004*np.exp(-((z-.80)/.12)**2))*S; w.put(cham(d-loose-f*k, reg, .004*S), 'cloth')
        inside = mx(-(d-loose-.0015*S), 0); sd = np.abs(Y-(hp[1]+(kn[1]-hp[1])*np.clip((hp[2]-Z)/(hp[2]-kn[2]), 0, 1))-.004*S); w.put(mx(d-loose-f*k-.0022*S, mx(mx(sd-.0045*S, .11*S*W-aX+.0*S), mx(.36*S-Z, Z-.96*S))), 'seam')
        w.put(cham(d-loose-.0065*S, mx(np.abs((aX-kn[0]))-.052*S*T, mx(np.abs(Z-kn[2]-.005*S)-.070*S, Y-kn[1]+.006*S)), .006*S), 'patch'); w.put(cham(d-loose-.0135*S, mx(mx((np.abs(aX-kn[0])+np.abs(Z-kn[2]-.008*S)*.55)-.050*S*T, np.abs(Z-kn[2]-.008*S)-.050*S), Y-kn[1]+.020*S), .007*S), 'pad')   # sewn patch, moulded pad
        for q in (.046, -.036): w.put(mx(d-loose-.0045*S, mx(np.abs(Z-kn[2]-q*S)-.0075*S, aX-.26*S*W)), 'strap')
        tz = hp[2]*.52+kn[2]*.48; ty = hp[1]*.52+kn[1]*.48; o = aX-(hp[0]*.52+kn[0]*.48); pk = mx(np.abs(Z-tz)-.068*S, mx(np.abs(Y-ty)-.052*S*T, -o)); w.put(cham(d-loose-.0170*S, pk, .012*S), 'pocket'); w.put(cham(d-loose-.0215*S, mx(np.abs(Z-tz-.056*S)-.019*S, mx(np.abs(Y-ty)-.056*S*T, -o)), .006*S), 'flap'); w.put(mx(d-loose-.0245*S, mx(np.sqrt((Z-tz-.047*S)**2+(Y-ty)**2)-.0055*S, -o)), 'metal')
        w.put(cham(d-.0185*S, mx(np.abs(Z-.982*S)-.0190*S, aX-.25*S*W), .005*S), 'belt'); w.put(cham(d-.0250*S, mx(mx(aX-.030*S, np.abs(Z-.982*S)-.0230*S), Y), .004*S), 'metal')
        for a in (.055, .125): w.put(mx(d-.0230*S, mx(np.abs(aX-a*S*W)-.0060*S, np.abs(Z-.982*S)-.0240*S)), 'cloth')
        if not orr:                                                                   # pouches ride on the belt
            for a, b_, ww, n in ((.092, -.105, .030, 'pouch'), (.158, .02, .030, 'pouch')): e = np.sqrt(mx(np.abs(aX-a*S*W)-ww*S*.6, 0)**2+mx(np.abs(Y-b_*S*T)-.034*S, 0)**2+mx(np.abs(Z-.950*S)-.026*S, 0)**2)-.012*S; w.put(mx(e, -hands-9 if 0 else e), n); w.put(mx(e-.0035*S, mx(.957*S-Z, Z-.99*S)), 'flap')
        if not hasattr(BF, 'legx'):                                                  # outer side of hip and thigh at each height, measured once on the whole body (this runs in slabs)
            gx, gy, gz = (np.asarray(q_) for q_ in BF.ax); q = np.clip((hp[2]-gz)/(hp[2]-kn[2]), 0, 1); lx, ly = hp[0]+(kn[0]-hp[0])*q, hp[1]+(kn[1]-hp[1])*q
            sd_ = np.flatnonzero(gx <= 0); ix = sd_[np.argsort(-gx[sd_])]; ax_ = -gx[ix]; js = np.flatnonzero(np.abs(gy-hp[1]) < .30*S); xs = np.full(len(gz), 9.)
            for k_ in np.flatnonzero((gz > kn[2]+.05*S) & (gz < 1.04*S)):
                jj = js[np.abs(gy[js]-ly[k_]) < .040*S]; o_ = (BF.d[ix[:, None], jj[None, :], k_].min(1) > 0) & (ax_ > lx[k_])
                if o_.any(): xs[k_] = ax_[o_.argmax()]
            BF.legx = xs
        xs = BF.legx[None, None, :]
        w.cut(mx(hands, Z-kn[2]-.05*S)); w.clip(aX-xs-np.where(Z > .93*S, .029, .046)*S); w.F.d = nota(w.F.d).astype('f'); w.put(ring(.0190), 'belt') if kor else None; w.clip(-(d-.0028*S)); return w
    # ------------------------------------------------------------ boots
    def boots():
        w = Wear(B); A, BL, TO = J['ankle'], J['ball'], J['toe']; claw = 0 if hum else .035; up = aX-.26*S*W; r_ = lambda v: v*S*T; f = .0022*S*np.exp(-((z-.135)/.030)**2)*ridge((Z+.35*Y)/(.0095*S)+wob*.3); of = .0040*S+.0110*S*np.clip((Y-BL[1])/(.045*S), 0, 1); w.put(cham(d-of-f, mx(Z-.318*S+.10*(Y-A[1]), up), .005*S), 'leather')
        q = B.like(); q.cap((A[0], A[1]+.032*S, .046*S), (BL[0], BL[1], .044*S), r_(.043), r_(.0455), .02*S); q.cap((BL[0], BL[1], .044*S), (TO[0]-.004*S, TO[1]-claw*S*.6, .036*S), r_(.0470), r_(.038)+claw*.15*S, .015*S); foot = mn(q.d, d-of); w.put(q.d, 'leather')
        w.put(cham(foot-.0050*S, mx(mx(Z-.082*S-.25*(Y-TO[1]), .026*S-Z), Y-BL[1]-.004*S), .004*S), 'cap'); w.put(cham(foot-.0045*S, mx(mx(Z-.095*S, .026*S-Z), A[1]+.030*S-Y), .004*S), 'cap')
        w.put(cham(foot-.0085*S, np.abs(Z-.0150*S)-.0150*S, .003*S), 'sole'); tr = mx(Z-.0085*S, np.abs(np.mod(Y, .030*S)-.015*S)-.0050*S); w.cut(tr)
        w.put(cham(d-.0225*S, mx(np.abs(Z-.300*S+.10*(Y-A[1]))-.0150*S, up), .004*S), 'cuff'); fr = mx(aX-A[0]-.0175*S, A[0]-aX-.0175*S)
        for zz in (.120, .150, .180, .210, .240, .268): w.put(mx(d-.0205*S, mx(mx(np.abs(Z-zz*S+.25*(Y-A[1]))-.0035*S, np.abs(aX-A[0])-.020*S), Y-A[1]+.018*S)), 'lace')
        for zz in (.255, .150): w.put(cham(d-.0205*S, mx(np.abs(Z-zz*S+.15*(Y-A[1]))-.0095*S, up), .003*S), 'strap'); w.put(cham(d-.0255*S, mx(mx(np.abs(Z-zz*S+.15*(Y-A[1]))-.0135*S, np.abs(Y-A[1])-.012*S), A[0]-aX), .003*S), 'metal')
        if not hum:                                                                 # open at the toes, with a rolled leather lip: no boot holds those claws
            yt = J['ball'][1]+.012*S; w.clip(yt-Y); w.put(cham(d-.0165*S, mx(np.abs(Y-yt)-.0085*S, Z-.13*S), .004*S), 'cuff')
        w.clip(Y-.34*S)                                                             # nothing of the boot out on the tail
        w.clip(-mx(d-.0030*S, .16*S-Z)); w.clip(-Z); w.F.d = nota(w.F.d).astype('f'); return w
    # ------------------------------------------------------------ armour
    neck = np.sqrt(X**2+(Y-.014*S)**2)
    def suit(w, arm=True, lo=.955):
        top_ = mx(Z-1.555*S if hum else Z-1.615*S-.60*mn(Y, .045*S), -hole if not hum else Z*0-1); reg = mx(mx(lo*S-Z, top_), aX-(.24*S*W)); reg = mx(reg, -arms) if not arm else mx(reg, 0*X-1); e = d-.0085*S
        if arm:
            rg = mx(lo*S-Z, top_); h_ = None
            for tag in armt: t2, r2, L2 = armt[tag][1]; q = mx(t2-.97*L2, mx(-t2, r2-.14*S)); h2 = mx(.97*L2-t2, r2-.15*S); h_ = h2 if h_ is None else mn(h_, h2); rg = mn(rg, mx(q, r2-.10*S*T))
            reg = mx(rg, -h_)
        rib = .0014*S*np.cos(Z*(2*np.pi/.0125/S))*np.exp(-((z-1.52)/.045)**2)
        for tag in armt: t, r, L = armt[tag][0]; t2, r2, L2 = armt[tag][1]; q = np.where((r < .10*S*T) & (t > .5*L), np.exp(-((t-L)/(.035*S))**2)*np.cos(t*(2*np.pi/.0125/S)), 0); q2 = np.where((r2 < .10*S*T) & (t2 > 0), np.exp(-(t2/(.035*S))**2)*np.cos(t2*(2*np.pi/.0125/S)), 0); rib = rib+.0016*S*np.where(t2 > 0, q2, q)
        w.put(cham(e-rib, reg, .003*S), 'suit')
    def chest_():
        """how far forward the breast reaches (measured once on the whole body), so that the plate always clears it"""
        if not hasattr(s, 'chest_y'):
            x_, y_, z_ = BF.grid(); m_ = (BF.d < 0) & (np.abs(x_) < .115*S*W) & (z_ > 1.24*S) & (z_ < 1.43*S); q_ = np.where(m_.any((0, 2)))[0]; s.chest_y = float(y_.ravel()[q_[0]])/S/s.Ty if len(q_) else -.10
        return s.chest_y
    def breast(w, big):
        w.seg(1, -9.)
        if s.sp == 'vexari':      # two breast shells cut low, so the jaws can close over them; the carapace is all the back plate they need
            o = .0310 if big else .0290; b_ = d if big else mn(d, ds-.0060*S); fr = mx(b_-o*S, -(d-.0110*S)); hi = Z-1.374*S-.45*mx(aX-.100*S, 0); lo = 1.232*S+.20*aX-.55*mx(.050*S-aX, 0)-Z; sd = aX-.166*S*(.9 if fem else 1); rg = mx(mx(mx(lo, hi), sd), Y+.012*S)
            F = cham(fr, rg, .008*S); F = mx(F, -mx(aX-.0036*S, -(fr+.0070*S))); w.put(F, 'plate')
            for e_ in (hi, lo): w.put(cham(b_-(o+.0045)*S, mx(mx(rg+.0025*S, np.abs(e_+.0120*S)-.0075*S), .0060*S-aX), .003*S), 'accent')
            w.put(cham(b_-(o+.0075)*S, mx(mx(np.abs(aX-.060*S)+np.abs(Z-1.305*S)*.55-.0230*S, rg+.004*S), 0*X-1), .003*S), 'dark'); w.put(cham(b_-(o-.0060)*S, mx(mx(np.abs(aX-.010*S)-.020*S, np.abs(Z-1.300*S)-.030*S), Y), .003*S), 'metal')
            for zz in (1.262, 1.318): w.put(cham(d-.0215*S, mx(mx(np.abs(Z-zz*S)-.0105*S, .150*S-aX), mx(Y-.110*S, mx(-Y-.045*S, -arms))), .003*S), 'strap')
            return
        k = 1. if big else 1.03; dy = 0. if big else -.014; dy = min(dy, chest_()+(.112 if s.sp == 'vexari' else .104 if fem else .118)) if s.race in races.R or fem else dy; bd = d-.058*S if big else ds-.040*S; pl = lambda n, q: ((x-q[0])*n[0]+(y-q[1])*n[1]+(z-q[2])*n[2])*S/math.sqrt(sum(v*v for v in n))
        fr = mx(mx(pl((0, -.95, .34), (0, -.152+dy, 1.360)), pl((0, -.975, -.16), (0, -.152+dy, 1.345))), mx(pl((.60, -.80, .05), (.080, -.152+dy, 1.35)), pl((.98, -.18, .0), (.170*k, 0, 1.3)))); swell = mx((d-.0235*S) if big else (ds-.0265*S), aX-max(.150*W, .148)*S); fr = mx(mn(fr, mx(swell, mx(aX-max(.164*W, .162)*S, Y+.028*S))), mx(bd, -(d-.012*S)))      # plates bulge over what is under them instead of being pierced
        rg = mx(mx(1.205*S+.32*aX*(1 if big else .7)-Z, Z-1.462*S+.22*aX), Y+.004*S); F = cham(fr, rg, .009*S); F = mx(F, -mx(np.abs(aX-.0165*S)-.0032*S, mx(-(fr+.0060*S), 1.24*S-Z))); F = mx(F, -mx(np.abs(Z-1.352*S-.42*aX)-.0030*S, mx(-(fr+.0055*S), .030*S-aX))); w.put(F, 'plate'); w.put(cham(fr-.0045*S, mx(rg+.010*S, mx(np.abs(Z-1.408*S+.05*aX)-.019*S, mx(.036*S-aX, aX-.118*S*W))), .004*S), 'accent')
        w.put(cham(fr-.0065*S, mx(aX-.0125*S, mx(1.262*S-Z, Z-1.415*S)), .003*S), 'dark')
        if kor:
            for zz in (1.255, 1.440): w.put(cham(fr-.0055*S, mx(rg-.002*S, np.abs(Z-zz*S-(.32 if zz < 1.3 else -.2)*aX)-.0095*S), .003*S), 'band')
        for a, zz in ((.060, 1.436), (.128, 1.420), (.060, 1.262), (.112, 1.290)): w.put(mx(np.sqrt((aX-a*S*W)**2+(Z-zz*S)**2)-.0062*S, mx(fr-.0095*S, Y)), 'metal')
        # back plate, spine housing and the side straps that close the two halves
        bk = mx(mx(pl((0, .96, .26), (0, .150-dy, 1.36)), pl((0, .97, -.22), (0, .150-dy, 1.32))), mx(pl((.55, .83, 0), (.090, .150-dy, 1.34)), pl((.98, .18, 0), (.166*k, 0, 1.3)))); bk = mx(mn(bk, mx(swell, mx(aX-.158*S*W, .040*S-Y))), mx(bd, -(d-.012*S))); rg = mx(mx(1.135*S+.12*aX-Z, Z-1.470*S+.15*aX), .012*S-Y); F = cham(bk, rg, .009*S)
        for zz in (1.215, 1.315): F = mx(F, -mx(np.abs(Z-zz*S+.35*aX)-.0030*S, -(bk+.0055*S)))
        w.put(F, 'plate'); w.put(cham(bk-.0100*S, mx(mx(aX-.026*S, .02*S-Y), mx(1.150*S-Z, Z-1.455*S)), .006*S), 'dark')
        for zz in (1.225, 1.290): w.put(cham(d-.0205*S, mx(mx(np.abs(Z-zz*S)-.0115*S, .10*S*W-aX), mx(np.abs(Y-.004*S)-.060*S, -arms*1)), .003*S), 'strap'); w.put(cham(d-.0250*S, mx(mx(np.abs(Z-zz*S)-.0155*S, .10*S*W-aX), mx(np.abs(Y-.004*S)-.012*S, -arms)), .003*S), 'metal')
        w.put(cham(d-.0245*S, mx(mx(np.abs(aX-(.100 if hum else .137 if kor and fem else .118)*S*W)-.0190*S, mx(1.41*S-Z, Z-(1.535 if hum else 1.60 if kor else 1.66)*S)), mx(np.abs(Y-.012*S)-.090*S, -ring_)), .004*S), 'strap')           # shoulder straps carry the weight
    GAP = (.0095 if orr else .0075)*S
    def pauldron(w, r1, n, big):
        w.seg(2, GAP)
        for tag, a, b, w_ in s.arms:
            q = 1 if tag == '' else .84; a0 = np.array(J[a]); u = (np.array(J[b])-a0)/np.linalg.norm(np.array(J[b])-a0); up = np.array((0, 0, 1.))-u*u[2]; up /= np.linalg.norm(up)
            for i in range(n):
                cc = a0+u*(.004+.034*i*q)*S+up*(.004-.003*i)*S; rr = (r1-.0075*i)*S*(max(T, 1.12 if s.sp == 'vexari' else 1.) if s.race in races.R else T)*q; P_ = (aX-cc[0], (Y-cc[1]), Z-cc[2]); r = np.sqrt(P_[0]**2+(P_[1]*.95)**2+P_[2]**2); h = P_[0]*up[0]+P_[1]*up[1]+P_[2]*up[2]; al = P_[0]*u[0]+P_[1]*u[1]+P_[2]*u[2]; e = r-rr
                if hum: e = mx(e, mx((h+np.abs(P_[1]))*.7071-rr*.90, h-rr*.90))
                e = mn(e, d-(.0150+.0020*(n-i)+(.0035 if s.race in races.R else 0.))*S); sh = mx(e, -(e+.0110*S)); rg = mx(-h-(.022 if big else .006)*S, mx(al-.044*S*q, -al-(.050 if i == 0 else .020)*S)); w.put(cham(sh, rg, .005*S), 'plate'); w.put(cham(mx(e-.0035*S, -(e+.0100*S)), mx(rg, np.abs(al-.036*S*q)-.0065*S), .002*S), 'band' if kor else ('accent' if i == 0 else 'plate'))
            if orr:                                                                   # spikes welded to the rim
                for i, (al_, dy_) in enumerate(((-.010, -.045), (.012, .000), (-.010, .045))): p0 = a0+up*(r1-.012)*S*T*q*.93+u*al_*S+np.array((0, dy_, 0))*S; p1 = p0+up*(.062 if i == 1 else .046)*S*q+np.array((.010, dy_*.45, 0))*S; f_ = B.like(); f_.cap(tuple(p0), tuple(p1), .0135*S*q, .0016*S, 0); w.put(f_.d, 'metal')
            k0 = a0*np.array((.80, 1, 1))+np.array((0, -.012, .046))*S; w.put(mx(np.sqrt((aX-k0[0])**2+(Z-k0[2])**2)-.0130*S, np.abs(Y-k0[1])-.048*S), 'metal') if big and tag == '' and orr else None      # hinge bar between breastplate and pauldron
            t, r, L = armt[tag][0]; w.put(cham(d-.0120*S, mx(np.abs(t-.40*L)-.0085*S, r-.11*S*T), .003*S), 'strap')                              # strap round the arm
    TL = T*1.10 if s.sp == 'vexari' else max(T, .99) if s.race in races.R else T      # slender limbs still need room for the padding under a plate
    def vambrace(w, big):
        w.seg(3, GAP)
        for tag, a, b, w_ in s.arms if big else ():
            q = 1 if tag == '' else .88; t, r, L = armt[tag][1]; e_ = np.array(J[b]); O, F_ = frame(J[a], J[b]); cop = np.sqrt((aX-e_[0])**2+((Y-e_[1])*.9)**2+(Z-e_[2])**2)-(.0640 if s.sp != 'vexari' else .0745)*S*TL*q; w.put(cham(mx(cop, -(cop+.0110*S)), -(O*.55-F_*.83)+.012*S, .005*S), 'plate')     # elbow cop: only behind and outside, the bend stays free
        w.seg(4, GAP)
        for tag, a, b, w_ in s.arms:
            q = 1 if tag == '' else .88; t, r, L = armt[tag][1]; o, f = frame(J[b], J[w_]); R = facet(o, f, r); ra, rb = (.0575, .0455) if big else (.0560, .0445); out_ = mn(R-(ra+(rb-ra)*np.clip(t/L, 0, 1))*S*TL*q, mx(d-.0170*S, r-.088*S*TL*q)); rg = mx((.15 if s.sp != 'vexari' else .25)*L-t, t-.90*L); F = cham(mx(out_, -(d-.0095*S)), rg, .006*S); F = mx(F, -mx(np.abs(f)-.0022*S, mx(-(out_+.005*S), o))); w.put(F, 'plate')
            w.put(cham(out_-.0060*S, mx(mx(np.abs(f)-.0215*S*TL, -o), mx((.24 if s.sp != 'vexari' else .32)*L-t, t-.80*L)), .005*S), 'accent' if hum else 'plate'); w.put(cham(out_-.0088*S, mx(mx(np.abs(f)-.0065*S, -o), mx(.40*L-t, t-.68*L)), .002*S), 'glow' if big and hum else 'dark')
            for tt_ in ((.20, .84) if kor else (.30, .74)): w.put(cham(out_-.0035*S, np.abs(t-tt_*L)-.0085*S, .003*S), 'band' if kor else 'strap')
    def glove(w):
        w.seg(9, 0.); h_ = None
        for tag in armt: t2, r2, L2 = armt[tag][1]; q = mx(.93*L2-t2, r2-.16*S); h_ = q if h_ is None else mn(h_, q)
        w.put(cham(d-.0068*S, h_, .002*S), 'glove')
        for tag, a, b, w_ in s.arms:
            Wr, dv, fw, n_, g = s.fing['palm'+tag]; q0, q1, q2 = aX-Wr[0], Y-Wr[1], Z-Wr[2]; al = q0*dv[0]+q1*dv[1]+q2*dv[2]; ac = q0*fw[0]+q1*fw[1]+q2*fw[2]; no = q0*n_[0]+q1*n_[1]+q2*n_[2]; w.put(cham(d-.0150*S, mx(mx(np.abs(al-.052*g)-.030*g, np.abs(ac)-.034*g), no+.004*S), .004*S), 'plate')
    def knee(w):
        kc = (aX-kn[0], Y-(kn[1]-.024*S*TL), Z-kn[2]-.008*S); cop = np.sqrt((kc[0]*1.0)**2+(kc[1]*.95)**2+(kc[2]*.82)**2)-(.0790 if hum and not fem else .0880 if hum else .0745)*S*TL; cop = mx(cop, (np.abs(kc[0])-kc[1])*.7071-(.0705 if not fem else .0790)*S*TL) if hum else cop; w.put(cham(mx(cop, -(cop+.0125*S)), kc[1]+.010*S, .006*S), 'plate'); w.put(mx(np.sqrt(kc[1]**2+kc[2]**2)-.0160*S, np.abs(np.abs(kc[0])-.0690*S*TL)-.0070*S), 'metal')      # knee cop on side pivots
    def legs(w, big):
        w.seg(5, GAP); knee(w); w.seg(6, GAP)
        t, r, L = ch.tcoord(B, hp, kn); o, f = aX-(hp[0]+(kn[0]-hp[0])*np.clip(t/L, 0, 1)), -(Y-(hp[1]+(kn[1]-hp[1])*np.clip(t/L, 0, 1))); cl = 0.
        R = mx(mx(np.abs(o), np.abs(f)), (np.abs(o)+np.abs(f))*.7071) if hum else r; out_ = mx(R-(.1230-.0330*np.clip(t/L, 0, 1))*S*TL*(1.14 if s.sp == 'vexari' else 1.), d-.050*S); rg = mx(mx(.20*L-t-.25*mx(o, 0), t-.80*L), mx(-(o*.62+f*.78)-.004*S, .012*S-aX)); F = cham(mx(out_, -(d-.0195*S)), rg, .007*S); F = mx(F, -mx(np.abs(t-.50*L-.18*f)-.0030*S, -(out_+.0055*S))); w.put(F, 'plate'); w.put(cham(out_-.0050*S, mx(rg+.012*S, np.abs(t-.33*L)-.0170*S), .004*S), 'band' if kor else 'accent')
        for q in (.36, .68): w.put(cham(d-.0215*S, mx(np.abs(t-q*L)-.0095*S, mx(r-.15*S*TL, .010*S-aX)), .003*S), 'strap')
        w.put(cham(d-.0235*S, mx(mx(np.abs(aX-hp[0]-.035*S)-.0120*S, Y-hp[1]), mx(hp[2]-.20*L-Z-.03*S, Z-.985*S)), .003*S), 'strap')                         # thigh plate hangs from the belt
        w.seg(7, GAP)
        t, r, L = ch.tcoord(B, kn, an); o, f = aX-(kn[0]+(an[0]-kn[0])*np.clip(t/L, 0, 1)), -(Y-(kn[1]+(an[1]-kn[1])*np.clip(t/L, 0, 1))); R = mx(mx(np.abs(o), np.abs(f)), (np.abs(o)+np.abs(f))*.7071) if hum else r; out_ = mn(R-(.0765-.0150*np.clip(t/L, 0, 1))*S*TL, mx(d-(.0285 if s.sp != 'vexari' else .0400)*S, r-.120*S*TL)); rg = mx(mx(.17*L-t, t-.80*L), -(f+.008*S)); F = cham(mx(out_, -(d-.0205*S)), rg, .007*S); F = mx(F, -mx(np.abs(np.abs(o)-.0195*S)-.0028*S, -(out_+.0055*S))); w.put(F, 'plate'); w.put(cham(out_-.0045*S, mx(mx(np.abs(o)-.0085*S, -f), mx(.30*L-t, t-.62*L)), .002*S), 'glow' if hum else 'band')
        for q in (.30, .66): w.put(cham(d-.0245*S, mx(np.abs(t-q*L)-.0095*S, r-.14*S*TL), .003*S), 'strap')
    def lames(w, off):
        w.seg(0, 0.)       # belly lames are a flexible stack: they follow the waist
        for i in range(3): z0 = 1.190-.056*i; w.put(cham(d-(off-.0035*i)*S, mx(np.abs(Z-z0*S-.26*aX)-.0305*S, mx(aX-(.126-.005*i)*S*W, Y+.006*S)), .006*S), 'dark' if hum else 'plate')
        w.put(cham(d-(off-.006)*S, mx(np.abs(Z-1.012*S)-.0230*S, aX-.24*S*W), .006*S), 'belt'); w.put(cham(d-(off+.004)*S, mx(mx(np.abs(aX)-.030*S, np.abs(Z-1.012*S)-.0280*S), Y), .005*S), 'metal')
    def light():
        w = Wear(B); suit(w, arm=False, lo=.96); w.put(cham(ds-.0165*S, mx(mx(mx(1.0*S-Z, Z-1.485*S if hum else Z-1.615*S-.60*mn(Y, .045*S)), mx(-arms, aX-.225*S*W)), -hole), .005*S), 'soft'); q = ds-.0185*S
        for a in (.045, .090, .135): w.put(mx(q, mx(mx(np.abs(aX-a*S*W)-.0022*S, -arms), mx(1.03*S-Z, Z-1.42*S))), 'seam')
        breast(w, False)
        for i in range(2): w.put(cham(ds-.0265*S, mx(np.abs(Z-(1.165-.060*i)*S-.26*aX)-.0270*S, mx(aX-.108*S*W, Y+.010*S)), .006*S), 'dark')
        pauldron(w, .0930, 2, False); vambrace(w, False); w.clip(-(d-(.0035 if hum else -.0240 if s.sp == 'vexari' else -.0100)*S)); w.F.d = nota(w.F.d).astype('f'); return w
    def heavy():
        w = Wear(B); suit(w); glove(w); lames(w, .0330); breast(w, True); pauldron(w, .1010, 3, True); vambrace(w, True); legs(w, True)
        w.seg(8, GAP)
        for tag, a, b, w_ in s.arms: t, r, L = armt[tag][0]; o, f = frame(J[a], J[b]); R = facet(o, f, r); out_ = mn(R-.0650*S*T*(1 if tag == "" else .88), mx(d-.0175*S, r-.098*S*T)); w.put(cham(mx(out_, -(d-.0100*S)), mx(mx(.46*L-t, t-.82*L), -(o+.014*S)), .005*S), 'plate'); w.put(cham(d-.0125*S, mx(np.abs(t-.66*L)-.0085*S, r-.10*S*T), .003*S), 'strap')
        w.seg(10, GAP)
        if kor or hum:                                                                # gorget: a shell that follows the neck, open at the throat
            gt_ = Z-(1.578 if kor else 1.530)*S-.42*(Y-.02*S*kor); rg = mx(mx(gt_, (1.487 if kor else 1.450)*S+.10*mx(-Y, 0)-Z), mx(np.sqrt(X**2+(Y-(.030 if kor else .015)*S)**2)-(.150 if kor else .128)*S, -mx(aX-.030*S, Y) if kor else .010*S-Y)); w.put(cham(d-.0290*S, rg, .004*S), 'plate'); w.put(cham(d-.0335*S, mx(rg, -gt_-.013*S), .003*S), 'band' if kor else 'accent')
        elif s.sp != 'vexari': nr_ = np.sqrt(X**2+(Y-(.040 if orr else .030)*S)**2)-(.150 if orr else .112)*(.9 if fem else 1)*S; gt_ = Z-(1.560 if orr else 1.575)*S-.30*(Y-.03*S); w.put(cham(np.abs(nr_)-.0105*S, mx(mx(d-.040*S, gt_), mx(1.46*S-Z, -mx(aX-.034*S, Y))), .005*S), 'plate'); w.put(cham(np.abs(nr_)-.0145*S, mx(mx(np.abs(gt_+.007*S)-.006*S, d-.040*S), mx(1.46*S-Z, -mx(aX-.034*S, Y))), .003*S), 'band' if kor else 'accent')      # standing gorget that rides over the shoulders
        g = neck+9.; w.put(cham(np.abs(g)-.0075*S, mx(mx(1.450*S-Z, Z-1.528*S-.42*(Y)), -mx(aX-.030*S, Y)), .005*S), 'plate'); w.put(cham(np.abs(g)-.0105*S, mx(np.abs(Z-1.520*S-.42*Y)-.0060*S, -mx(aX-.030*S, Y)), .002*S), 'band' if kor else 'accent')                 # gorget, open at the throat so the head can look down
        w.seg(1, -9.); by = .150*S*s.Ty if s.sp != 'vexari' else .240*S; bx = lambda cx, cz, sx, sy, sz, y0: mx(mx(np.abs(aX-cx*S)-sx*S, np.abs(Z-cz*S)-sz*S), np.abs(Y-by-y0*S)-sy*S); e = bx(0, 1.315, .066, .026, .092, .010); e = cham(e, (np.abs(aX)-.066*S+np.abs(Z-1.315*S)-.092*S)*.7071, .020*S); w.put(e, 'dark'); w.put(bx(.040, 1.315, .0085, .030, .060, .010), 'plate'); w.put(mx(np.sqrt(X**2+(Z-1.330*S)**2)-.0190*S, np.abs(Y-by-.034*S)-.006*S), 'glow'); w.put(mx(np.abs(np.sqrt(X**2+(Z-1.330*S)**2)-.0225*S)-.0045*S, np.abs(Y-by-.034*S)-.0085*S), 'metal')
        w.clip(-(d-(.0018 if hum else -.0240 if s.sp == 'vexari' else -.0100)*S)); w.F.d = nota(w.F.d).astype('f'); return w
    # ------------------------------------------------------------ paint: by label
    def painter(w, mats, over=None):
        def f(P, N, w=w):
            n = len(P); F = w.F; i = np.clip(np.round((P-F.lo)/F.h).astype(int), 0, np.array(F.n)-1); lab = w.lab[i[:, 0], i[:, 1], i[:, 2]]; col = np.zeros((n, 3), 'f'); ro = np.full(n, .8, 'f'); me = np.zeros(n, 'f'); em = np.zeros((n, 3), 'f'); msk = np.ones(n, 'f')
            for k, nm in enumerate(w.names):
                m = lab == k; q = mats.get(nm) or DEF[nm]; col[m] = q[0]; ro[m] = q[1]; me[m] = q[2]; msk[m] = 1. if q[2] > .05 or nm in ('plate', 'accent') else .15
                if orr and nm in ('plate', 'accent', 'band', 'dark'):
                    Q = P[m]; BL_ = [b_ for b_ in ch.bones(s) if b_[0].split('.')[0] in ('chest', 'spine', 'shoulder', 'shoulder2', 'upper_arm', 'upper_arm2', 'forearm', 'forearm2', 'hand', 'hand2', 'thigh', 'shin')]; id_ = np.stack([ch.segd(Q, b_[2], b_[3])[0]-b_[4]*S*T for b_ in BL_], 1).argmin(1); IR, RU, RE, YE, BO = (.105, .098, .092), (.150, .105, .075), (.230, .026, .018), (.31, .185, .030), (.30, .275, .235); TN = {'upper_arm.L': RE, 'shoulder.L': RE, 'forearm.R': YE, 'forearm2.L': RU, 'upper_arm2.R': RU, 'thigh.R': RU, 'shin.L': BO, 'upper_arm2.L': BO, 'forearm2.R': RE}; pc = np.array([TN.get(b_[0], IR) for b_ in BL_], 'f')[id_]; hz_ = np.array([b_[0] == 'forearm.R' for b_ in BL_])[id_]*(np.modf(np.abs((Q[:, 0]+Q[:, 2])/(.050*S)))[0] > .5); pc[hz_] = (.022, .020, .019)      # one paint per piece; hazard stripes on one forearm
                    pc = pc ; pc = pc if nm == 'plate' else np.tile(np.array(q[0], 'f'), (len(Q), 1))
                    nz_ = ch.nz(Q, 24/S, 5)+.6*ch.nz(Q, 70/S, 2)+.4*ch.nz(Q, 190/S, 9); rs = np.clip((nz_-.35)/.35, 0, 1)[:, None]; bare = np.clip((ch.nz(Q, 48/S, 13)+.5*ch.nz(Q, 150/S, 4)-.75)/.2, 0, 1)[:, None]; pc = pc*(1-bare)+np.array((.21, .20, .19), 'f')*bare; col[m] = pc*(1-rs)+np.array((.125, .046, .018), 'f')*(1+.4*ch.nz(Q, 260/S, 1))[:, None]*rs; ro[m] = .50+.36*rs[:, 0]-.08*bare[:, 0]; me[m] = .75*(1-rs[:, 0]*.85)
                if nm == 'glow': em[m] = c['gl']; msk[m] = 0
            col *= (1+.10*ch.nz(P, 9/S, 2)+.06*ch.nz(P, 38/S, 5))[:, None]; dirt = np.clip((.55-P[:, 2]/S)/.55, 0, 1)*(.45+.35*ch.nz(P, 26/S, 7)); col = col*(1-.45*dirt[:, None])+np.array((.13, .098, .062), 'f')*.45*dirt[:, None]; ro = ro*(1-.3*dirt)+.92*.3*dirt
            return col, ro, me, em, msk
        return f
    DEF = dict(none=(c['cl'], .9, 0.), cloth=(c['cl'], .90, 0.), shirt=(np.array(c['cl2'])*.55, .93, 0.), trim=(np.array(c['cl'])*.55, .85, 0.), yoke=(np.array(c['cl'])*.72, .86, 0.), pocket=(np.array(c['cl'])*1.12, .90, 0.), flap=(np.array(c['cl'])*.85, .86, 0.), seam=(np.array(c['cl'])*.45, .9, 0.), strap=(c['lt'], .58, 0.), belt=(np.array(c['lt'])*.75, .52, 0.), pouch=(np.array(c['lt'])*1.35, .62, 0.), metal=(c['mt'], .36, .95), pad=(c['dk'], .55, .15), patch=(np.array(c['pt'])*.62, .85, 0.),
               leather=(c['lt'], .55, 0.), cap=(np.array(c['dk'])*1.2, .50, .25), sole=(np.array(c['dk'])*.6, .88, 0.), cuff=(np.array(c['lt'])*.6, .72, 0.), lace=((.13, .11, .08), .85, 0.), suit=(c['su'], .72, 0.), soft=(c['soft'], .86, 0.), glove=(np.array(c['dk'])*.8, .66, 0.), plate=(c['ar'], .40, c['am']), accent=(c['ac'], .42, c['am']), dark=(c['a2'], .46, .55), band=(c['ac'], .36, .85), glow=(c['gl'], .3, 0.))
    P_ = {'cloth': (c['pt'], .92, 0.), 'pocket': (np.array(c['pt'])*1.18, .92, 0.), 'flap': (np.array(c['pt'])*.85, .9, 0.), 'seam': (np.array(c['pt'])*.45, .92, 0.)}
    for n, fn, kind, m, tr in (('worn_top', top, 'cloth', {}, 9000), ('pants', pants, 'cloth', P_, 9000), ('boots', boots, 'armour', {}, 7000), ('light_armor', light, 'armour', {}, 17000), ('heavy_armor', heavy, 'armour', {}, 30000)):
        if names and n not in names: continue
        w = fn(); w.lab = w.F.lab; out[n] = (w.F, kind, painter(w, m), tr, w)
    if not names or set(names) & {'helmet', 'backpack'}:
        want = {'helmet', 'backpack'}
        for n, q in ch.garments(s, B, H, BF, SF, old=True).items():
            if n in want and (not names or n in names):
                if n in ('light_armor', 'heavy_armor'): w = Wear(B); suit(w, arm=n == 'heavy_armor'); w.clip(-(d-.0028*S)); (q[0].pid.__setitem__(w.F.d < q[0].d, 0) if hasattr(q[0], 'pid') else None); q[0].d = mn(q[0].d, w.F.d).astype('f')          # padding under the scrap: no bare skin behind the plates
                out[n] = (*q, None)
    return out
