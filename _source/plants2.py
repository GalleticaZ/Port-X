"""Second half of the plants: Oceanic, Volcanic, Industrial, Alien. See plants.py."""
from plants import *
import scrap
# ================================================================== OCEANIC
oc = 'Oceanic'
@T(oc)
def red_mangrove():
    base('#8a6a56', '#45342c', moss='#5f8a78', scars='#6a4a3c'); T0 = tree(5.2, .20, first=.40, forks=(9, 5), ang=(64, 46), ratio=(.52, .48), umbrella=.3, root=0); leaves(twig(L_('#4f8a5a', gloss=.24, tip='#a8b860'), .42, 8, (.12, .058), 'spoon', spread=60), 4, 1.05)
    for i in range(20): a = i*GA; h = R.uniform(.7, 1.9); d = .7+.9*(i/20); [tube([(math.cos(a)*.10, math.sin(a)*.10, h), (math.cos(a)*d*.55, math.sin(a)*d*.55, h*.86), (math.cos(a+.15)*d*.9, math.sin(a+.15)*d*.9, h*.35), (math.cos(a+.2)*d, math.sin(a+.2)*d, -.15)], [.038, .042, .036, .030], 'bark', 6, n=4)]
@T(oc)
def leaning_coconut(): base('#a08c74', '#5c4c3c', scars='#4a3a2c'); mat('nut', pattern='grain', a='#8a9a3c', b='#5a5a28', rough=(.35, .55), dirt_amt=.1); palm(7.4, .17, frond(L_('#5f9440', stripe=0, tip='#c0b050'), 2.7, .95, 26, .75, leaf_w=.055, r=.024), 20, .42, lo=-42, hi=72, nuts=('nut', .11, 7))
@T(oc)
def screw_pine():
    base('#a09078', '#5f5242', scars='#6d5c48', bump=.5); T0 = tree(3.8, .15, first=.55, forks=(5, 2), ang=(55, 45), ratio=(.48, .55), wig=.18, grav=(-.5, -.5), root=0, seg=(9, 8, 7)); ids = blades(L_('#5c9a6a', stripe=0, tip='#b8b060'), 1.15, .075, 'sword', 0, .85, 7, .7); [rosette(ids, 26, p, -5, 82, R.uniform(.85, 1.05), twist=.25, grow=.35) for p, d, l in T0 if l and p.z > 1.6]
    [tube([(math.cos(a)*.05, math.sin(a)*.05, 1.0+.12*(i % 4)), (math.cos(a)*.35, math.sin(a)*.35, .55), (math.cos(a)*.62, math.sin(a)*.62, -.1)], [.030, .036, .038], 'bark', 6, n=3) for i, a in enumerate([j*GA for j in range(13)])]; mat('hala', pattern='scales', a='#d8762c', b='#a8481c', scale=3, rough=(.4, .6), dirt_amt=.1); [ico_(.13, T0[k][0]-UP*.28+Vector((.12, 0, 0)), 'hala', (1, 1, 1.15), 2, .1) for k in (1, 5, 9) if k < len(T0)]
@T(oc)
def sea_almond():
    base('#7a6a58', '#3e342a'); Q, rr = limb((0, 0, -.1), (.05, 0, 1), 7., .20, .03, 'bark', 11, 10, .04, 0, .8); roots(.20, 7); TT = []
    for w in range(5): # flat tiers, one above the other
        q, e = at(Q, .36+.60*w/4); a0 = w*.7
        for i in range(6): a = a0+i*1.047; S, _ = limb(q, (math.cos(a), math.sin(a), .10), 2.7*(1-.17*w)*R.uniform(.9, 1.1), .055*(1-.12*w), .012, 'bark', 5, 5, .12, -.10); TT += [at(S, t)+(1,) for t in (.35, .55, .75, .9, 1.)]
    P_().tips = TT; ids = twig(L_('#5a9a50', vein='#c8d890', tip='#c4502c', gloss=.28), .24, 8, (.24, .13), 'spoon', tuft=True, n=3); [put(ids, aim(p, Vector((d.x*.35, d.y*.35, 1)), R.uniform(0, 6), R.uniform(.9, 1.3)), Vector((p.x*.3, p.y*.3, 1)), i % 2) for i, (p, d, l) in enumerate(TT) for _ in range(2)]
@T(oc)
def beach_casuarina(): base('#6a5a4c', '#332a24'); T0 = tree(8.6, .19, first=.25, forks=(13, 5), ang=(52, 44), ratio=(.30, .5), grav=(-.1, .7), root=6); ids = proto(lambda i, c=L_('#5f8a7c', stripe=0): [stalk([(0, 0, 0), (.25, math.cos(j*GA)*.06, math.sin(j*GA)*.06), (.50, math.cos(j*GA)*.13, math.sin(j*GA)*.13-.03)], [.006, .0045, .0015], c[i], 3) for j in range(11)], 3); leaves(ids, 5, 1.1, droop=.75, up=.1)
@T(oc)
def windswept_heliotrope(): base('#9a8874', '#5a4c3e', moss='#7f9a8c'); tree(3.4, .26, first=.22, forks=(8, 5), ang=(66, 48), ratio=(.72, .48), lean=(.75, .1), wig=.2, umbrella=.6, split=2, grav=(-.15, -.2), root=7, knots=.16); leaves(twig(L_('#9ab8a0', gloss=.55, vein='#dfeadb'), .16, 11, (.15, .050), 'spoon', tuft=True), 4, 1.25, up=.6)
@T(oc)
def coral_tree(): base('#9a7a64', '#5a4236', bump=.6); T0 = tree(5.6, .22, first=.38, forks=(7, 5), ang=(58, 50), ratio=(.52, .48), split=2, wig=.16, root=6); leaves(twig(L_('#6aa070'), .32, 6, (.13, .11), 'heart', n=3), 1, 1., keep=.6); F = F_('#f0604c', 2, stripe=0, tip='#ffb08a'); fl = proto(lambda i: [leaf(.11*(1-.5*j/16), .030, 'sword', F[j % 2], .5, -.4, 2, M=aim((.015*j, 0, 0), (.45+.05*j, math.cos(j*GA), math.sin(j*GA)))) for j in range(16)], 2); [put(fl, aim(p, Vector(d)+UP*.9+Vector([R.uniform(-.5, .5) for _ in range(3)]), 0, R.uniform(1.1, 1.7))) for p, d, l in T0 for _ in range(3)]
@T(oc)
def lagoon_fan_palm():
    base('#7d6a54', '#40342a', kind='fur', scale=1.6); ids = fanleaf(L_('#5a9a84', stripe=0, tip='#b0b870'), .75, .62, 15, 270, w=.075, droop=.5)
    for i in range(6): a = i*GA; q = .16+.42*math.sqrt(i/6); palm([4.6, 3.7, 3.0, 2.4, 1.7, 1.1][i], .062, ids, [17, 15, 14, 13, 11, 10][i], .07, False, lo=-45, hi=78, s=.98, p=(math.cos(a)*q, math.sin(a)*q, 0), d=(math.cos(a)*.13, math.sin(a)*.13, 1))
@T(oc)
def salt_tamarisk(): base('#6f5546', '#35271f'); T0 = tree(4.4, .15, first=.18, forks=(9, 6), ang=(50, 46), ratio=(.55, .5), split=3, grav=(-.1, .55), wig=.18, root=6); ids = proto(lambda i, c=L_('#8ab0a4', stripe=0), f=F_('#e8a0a8', 3, stripe=0): (comb((0, 0, 0), (.42, 0, -.05), 14, .045, c[i], .2), comb((.05, .02, 0), (.30, .16, .02), 9, .04, c[i], .2), comb((.05, -.02, 0), (.30, -.16, .02), 9, .04, c[i], .2), comb((.30, 0, -.02), (.62, .03, -.12), 14, .035, f[i], .6), comb((.24, .10, 0), (.46, .24, -.04), 10, .03, f[i], .6)), 3); leaves(ids, 4, 1.05, droop=.2)
@T(oc)
def tidewater_cypress(): base('#8a7566', '#4a3c34', moss='#5a9088'); mat('moss_', pattern='fur', a='#a8b8a4', b='#6f8478', scale=4, rough=(.9, 1.), dirt_amt=0); Q, rr = limb((0, 0, -.2), (0, 0, 1), 8.6, .28, .04, 'bark', 16, 12, .03, 0, 1.6); roots(.42, 9, 1.0, h=.6); [lathe([(.075, -.1), (.065, .15), (.045, .32), (.02, .42), (0, .44)], 8, (math.cos(i*GA)*(.75+.12*i), math.sin(i*GA)*(.75+.12*i), 0), m='bark', smooth=70, wob=.4, sc=R.uniform(.7, 1.2)) for i in range(8)]; TT = []; [(lambda S: TT.extend([at(S, .5)+(1,), at(S, .8)+(1,), at(S, 1.)+(1,)]))(limb(at(Q, .38+.6*i/22)[0], (math.cos(i*GA), math.sin(i*GA), .25), 1.9*(1.15-.03*i)*R.uniform(.85, 1.1), .05, .010, 'bark', 5, 5, .15, .05)[0]) for i in range(22)]; P_().tips = TT; leaves(needles(L_('#6fa88c', stripe=0), .50, .26, 13, nl=.07, droop=.25), 4, 1.05); [hang(p, R.uniform(.6, 1.3), .022, 'moss_', .1) for p, d, l in TT[::4]]
@S(oc)
def sea_grape(): base('#8f7058', '#4a382c'); mat('grape', pattern='smooth', a='#7a4a8a', b='#4c2c5c', rough=(.2, .35), dirt_amt=.1); T0 = shrub(9, 1.05, .022, .85, 4, wig=.2); leaves(twig(L_('#6aa870', vein='#d86a58', vk=.7, gloss=.28), .26, 5, (.15, .16), 'round', n=4, spread=60), 3, 1.); [[ico_(.017, p+Vector((R.uniform(-.03, .03), R.uniform(-.03, .03), -.06-.024*j)), 'grape') for j in range(9)] for p, d, l in T0[::4]]
@S(oc)
def beach_naupaka(): base('#8a7a64', '#4c4034'); shrub(11, .75, .018, .9, 4); leaves(twig(L_('#7fbf6a', gloss=.25), .10, 10, (.13, .050), 'spoon', tuft=True), 2, 1.05, up=.55); fl = bloom(F_('#f4f4ee', 1), .030, 5, 'lance', .2); [put(fl, aim(p+Vector(d)*.05+Vector([R.uniform(-.05, .05) for _ in range(3)]), Vector(d)+UP)) for p, d, l in P_().tips[::2]]
@S(oc)
def silver_saltbush(): base('#9a8f80', '#5c544a'); shrub(13, .60, .014, 1.0, 4, wig=.22); leaves(twig(L_('#b4ccc4', stripe=0, gloss=.6), .18, 11, (.040, .026), 'ovate', spread=62), 4, 1.05)
@S(oc)
def sea_lavender():
    base(stem='#7fa08a'); rosette(blades(L_('#5f9a80', gloss=.35), .24, .065, 'spoon', 0, .25, 4, .2), 18, lo=8, hi=50); F = F_('#9a8ae0', 2, stripe=0)
    def f(i): stalk([(0, 0, 0), (.30, 0, .0), (.50, 0, 0)], [.004, .003, .002], 'stem', 4); [(stalk([(.24+.03*j, 0, 0), (.32+.035*j, math.cos(j*GA)*.10, math.sin(j*GA)*.10)], [.002, .001], 'stem', 3), [ico_(.010, (.30+.035*j+.014*k, math.cos(j*GA)*(.075+.022*k), math.sin(j*GA)*(.075+.022*k)), F[(j+k) % 2], (1.2, 1, 1)) for k in range(4)]) for j in range(8)]
    clump(proto(f, 3), 17, .07, .75)
@S(oc)
def cordgrass(): base(); clump(blades(L_('#7fae6a', stripe=0, tip='#c8b070'), 1.15, .020, 'sword', 0, .45, 5), 130, .26, .55); mat('seed', pattern='fur', a='#c8b078', b='#8a7444', scale=8, dirt_amt=0); clump(proto(lambda i: (stalk([(0, 0, 0), (.7, 0, .0), (1.25, 0, -.03)], [.004, .003, .002], 'stem', 3), comb((1.0, 0, -.01), (1.38, 0, -.06), 12, .030, 'seed', .4, .9)), 2), 16, .2, .4)
@S(oc)
def ice_plant():
    base('#8f6a50', '#54382a'); ids = proto(lambda i, c=L_('#6fb08a', stripe=0, tip='#d86a50', gloss=.2): (stalk([(0, 0, 0), (.16, 0, .01)], [.007, .005], 'stem', 4), [leaf(.075, .016, 'strap', c[i], .8, -.35, 3, M=aim((.03+.014*j, 0, .005), (.35, (-1)**j, .75)), th=.9) for j in range(10)]), 3); mound(ids, .62, .16, 85, 1.15, 1.3, .1); fl = bloom(F_('#e85aa0', 2, tip='#f8b0d0'), .042, 16, 'strap', .25, w=.16, layers=2, hr=.3); [put(fl, aim((math.cos(i*GA)*.52*math.sqrt(i/15), math.sin(i*GA)*.52*math.sqrt(i/15), .20-.10*(i/15)), (R.uniform(-.3, .3), R.uniform(-.3, .3), 1))) for i in range(15)]
@S(oc)
def beach_rose(): base('#7a5242', '#432a22'); mat('hip', pattern='smooth', a='#d84a28', b='#a02a18', rough=(.2, .35), dirt_amt=0); shrub(13, .95, .014, .65, 4, wig=.16); leaves(twig(L_('#4f8a5c', stripe=7., gloss=.35), .22, 9, (.060, .042), 'ovate', n=3, spread=70, flat=.9), 3, 1.1); fl = bloom(F_('#e86a94', 2, vein='#f8c8d4'), .060, 5, 'heart', .3, w=1.05, layers=2); [put(fl, aim(p+Vector((p.x, p.y, .2)).normalized()*.08, Vector((p.x, p.y, .7)))) for p, d, l in P_().tips[::4]]; [ico_(.018, p-UP*.03, 'hip', (1, 1, .9)) for p, d, l in P_().tips[1::5]]
@S(oc)
def sea_oats(): base(stem='#b8b070'); clump(blades(L_('#a0b46a', stripe=0, tip='#d0b878'), .72, .013, 'sword', 0, .7, 5), 80, .15, .7); mat('oat', pattern='grain', a='#d8bc78', b='#a08244', scale=6, dirt_amt=0); clump(proto(lambda i: (stalk([(0, 0, 0), (.8, 0, .02), (1.25, 0, -.04), (1.50, 0, -.22)], [.005, .004, .003, .002], 'stem', 4), [leaf(.055, .024, 'lance', 'oat', .2, .3, 2, M=aim(p, (.45, (-1)**j*.8, -.55))) for j in range(17) for t in [j/16] for p in [Vector((.92, 0, .006)).lerp(Vector((1.25, 0, -.04)), t*1.8) if t < .5555 else Vector((1.25, 0, -.04)).lerp(Vector((1.50, 0, -.22)), (t-.5555)*2.25)]]), 3), 13, .10, .32)
@S(oc)
def glasswort():
    base(stem='#7ab08a'); L = L_('#66b48c', stripe=0, tip='#e0524a', gloss=.2)
    def bead(p, q, r, m): stalk([Vector(p).lerp(Vector(q), k/5) for k in range(6)], [r, r*.72, r*.98, r*.70, r*.85, r*.25], m, 4)
    clump(proto(lambda i: (bead((0, 0, 0), (.24, 0, 0), .0072, L[i]), [bead((.05+.030*j, 0, 0), (.125+.028*j, math.cos(j*GA)*.050, math.sin(j*GA)*.050), .0056, L[i]) for j in range(5)]), 3), 46, .20, .9)
@S(oc)
def turquoise_kelpbush():
    base('#5a6a5c', '#2f3a34', stem='#4f9a94'); L = L_('#2fa8a0', stripe=0, vein='#a8f0e0', gloss=.16, tip='#f08a70')
    mat('blad', pattern='smooth', a='#e8a070', b='#b8604c', rough=(.12, .25), dirt_amt=0)
    ids = proto(lambda i: (stalk([(0, 0, 0), (.35, 0, .03), (.70, 0, -.02)], [.008, .006, .003], 'stem', 5), [(leaf(.24*(1.1-.05*j), .050, 'lance', L[i], .15, .35, 5, .16, M=aim((.10+.074*j, 0, .025-.006*max(0, j-3)), (.6, (-1)**j, .25))), ico_(.012, (.105+.074*j, (-1)**j*.018, .028-.006*max(0, j-3)), 'blad')) for j in range(9)]), 3); clump(ids, 22, .14, .85)
# ================================================================== VOLCANIC
vo = 'Volcanic'
def emb(): mat('emb', pattern='stone', a='#ff7a1e', b='#c42a08', scale=6, rough=(.8, .95), dirt_amt=0, emit='#ff4a0c', emit_s=5.); mat('obs', pattern='smooth', a='#1b181f', b='#0a090c', rough=(.05, .18), bump=.1, bdist=.004, dirt_amt=.15)
def cracks(Q, rr, n=3, k=.92, w=.10): # glowing fissures along the wood
    for i in range(n): a = i*6.283/n+R.uniform(-.4, .4); P = []; [P.append(q+Vector((math.cos(a+.5*mnoise.noise(Vector((j*.9, i*3., 0)))), math.sin(a+.5*mnoise.noise(Vector((j*.9, i*3., 0)))), 0))*r*k) for j, (q, r) in enumerate(zip(Q, rr))]; m = len(P); s = R.randrange(0, max(1, m//3)); P = P[s:s+max(3, int(m*R.uniform(.45, .7)))]; tube(P, [rr[0]*w*.2]+[rr[0]*w]*max(1, len(P)-2)+[rr[0]*w*.15], 'emb', 5, n=2)
@T(vo)
def ember_snag(): base('#2f2a2a', '#0f0d0d', kind='stone', scale=2.4); emb(); tree(5.6, .28, first=.30, forks=(7, 5), ang=(58, 50), ratio=(.44, .5), wig=.30, grav=(-.3, -.1), knots=.2, root=8); L = [q for q in P_().limbs if q[1] == 1]; Q0 = [Vector((0, 0, z)) for z in np.linspace(0, 1.7, 7)]; cracks(Q0, [.33-.05*i/3 for i in range(7)], 5, .93, .055); [cracks(Q, [.075, .065, .055, .045, .036, .026, .015][:len(Q)], 1, .8, .30) for Q, l in L]
@T(vo)
def blood_oak(): base('#3a302e', '#171212'); twigtree(dict(cols=L_('#b0281c', tip='#f07a28', vein='#f0a040'), L=.42, leafs=8, lw=(.15, .10), shape='ovate', n=6, lobes=3, spread=60), 4, 1.05, H=6.6, r=.32, first=.34, forks=(9, 5), ang=(62, 48), ratio=(.56, .48), wig=.2, knots=.16, root=9)
@T(vo)
def basalt_pine(): base('#3d3a3c', '#18171a', kind='stone', scale=2.); T0 = tree(6.8, .22, first=.52, forks=(7, 5), ang=(62, 48), ratio=(.42, .48), umbrella=.7, wig=.18, root=7, grav=(-.4, -.2)); leaves(needles(L_('#7a2c24', stripe=0, tip='#e06a28'), .48, .26, 13, nl=.13, droop=-.05), 5, 1.05, up=.55)
@T(vo)
def obsidian_thorntree(): base('#232026', '#0c0a0f', kind='stone', scale=2.); emb(); T0 = tree(5.0, .20, first=.26, forks=(8, 5), ang=(56, 52), ratio=(.52, .5), wig=.34, grav=(-.2, 0), root=7); ids = proto(lambda i: [lathe([(0, 0), (.020, .012), (.024, .05), (.010, .16), (0, .26)], 4, m='obs', M=aim((.02*j, 0, 0), (.7, math.cos(j*GA), math.sin(j*GA))) @ TRS((0, 0, 0), (0, 90, 0)), smooth=5) for j in range(6)]+[ico_(.022, (.03, 0, 0), 'emb')], 3); leaves(ids, 3, 1.1)
@T(vo)
def ash_willow(): base('#7a7472', '#3a3534'); T0 = tree(6.0, .23, first=.36, forks=(9, 5), ang=(54, 50), ratio=(.46, .5), grav=(-.1, 1.5), root=7); ids = twig(L_('#8c8482', stripe=0, tip='#e8542a', gloss=.7), .85, 13, (.10, .022), 'lance', droop=.15, spread=30); [put(ids, aim(p, Vector((d.x*.25, d.y*.25, -1)), R.uniform(0, 6), R.uniform(.9, 1.5)), Vector((p.x*.4, p.y*.4, .5))) for p, d, _ in T0 for _ in range(4)]
@T(vo)
def firebrush_tree(): base('#5a4640', '#241a18'); T0 = tree(4.8, .19, first=.30, forks=(8, 5), ang=(54, 46), ratio=(.52, .5), split=2, root=6); leaves(twig(L_('#5a5a34', stripe=0), .30, 12, (.10, .016), 'lance', spread=38), 3, .95); F = F_('#e8341c', 2, stripe=0, tip='#ffb03c'); fl = proto(lambda i: [leaf(.075, .006, 'needle', F[j % 2], 0, .1, 1, M=aim((.006*j, 0, 0), (.35, math.cos(j*GA), math.sin(j*GA)))) for j in range(42)], 2); [put(fl, aim(p, Vector(d)+UP*.5, 0, R.uniform(1., 1.6))) for p, d, l in T0 for _ in range(1)]
@T(vo)
def cinder_palm(): base('#38302e', '#120f0f', scars='#c4401c'); palm(6.4, .21, frond(L_('#5a2420', stripe=0, tip='#e8662a'), 2.3, .80, 24, .6, leaf_w=.050, r=.024), 22, .12, lo=-40, hi=76)
@T(vo)
def magma_bottle():
    base('#4a3c38', '#1d1615', kind='stone', scale=1.8); emb(); H = [(0, -.2), (.62, -.15), (.72, .35), (.66, 1.1), (.46, 1.9), (.28, 2.6), (.20, 3.1), (0, 3.2)]; lathe(H, 24, m='bark', smooth=80, wob=.16); roots(.58, 8, 1.3)
    for i in range(9): a = i*.698; tube([(math.cos(a+.25*math.sin(z*4+i))*r*1.0, math.sin(a+.25*math.sin(z*4+i))*r*1.0, z) for z, r in ((.25, .70), (.55, .715), (.9, .69), (1.3, .605), (1.7, .505))], [.008, .034, .040, .028, .006], 'emb', 6, n=3)
    TT = []; [(lambda S: TT.extend([at(S, .7)+(1,), at(S, 1.)+(1,)]))(limb((0, 0, 2.85+.06*(i % 4)), (math.cos(i*GA), math.sin(i*GA), .75), R.uniform(1.0, 1.6), .070, .018, 'bark', 6, 6, .3, -.2)[0]) for i in range(13)]; P_().tips = TT; leaves(twig(L_('#8a2a1e', tip='#f08030', gloss=.3), .18, 11, (.17, .045), 'lance', tuft=True), 4, 1.05, up=.5)
@T(vo)
def giant_silversword(): base('#5a4c46', '#2a2220', kind='fur', scale=1.5); Q, rr = limb((0, 0, -.1), (.05, 0, 1), 3.0, .17, .13, 'bark', 11, 8, .05, 0, .4); ids = blades(L_('#b8b4b4', stripe=0, tip='#d85a38', gloss=.25), .95, .070, 'sword', .25, .12, 5); rosette(ids, 70, Q[-1], -45, 86, 1., grow=.3); dry = blades(shade('dry', '#4a3a34', 2, stripe=0), .75, .06, 'sword', 0, .5, 4); [put(dry, aim(at(Q, .75+.24*i/22)[0]+Vector((math.cos(i*GA), math.sin(i*GA), 0))*.12, (math.cos(i*GA)*.45, math.sin(i*GA)*.45, -1))) for i in range(22)]; F = F_('#d8482c', 2, tip='#f8b050'); fl = bloom(F, .055, 8, 'lance', .3, w=.4); tube([Q[-1], Q[-1]+UP*.9, Q[-1]+UP*1.8], [.055, .045, .012], 'stem', 8, n=3); [put(fl, aim(Q[-1]+UP*(.45+1.35*i/60)+Vector((math.cos(i*GA), math.sin(i*GA), 0))*(.12-.09*i/60), (math.cos(i*GA), math.sin(i*GA), .35), 0, 1.35-.5*i/60)) for i in range(60)]
@T(vo)
def scoria_cypress(): base('#4a2f2a', '#1d1210'); fir(7.8, .18, needles(L_('#4d3a38', stripe=0, tip='#d8502a'), .60, .28, 11, nl=.09, droop=-.15), 13, 6, .15, 1., .08, .55, .55, wig=.06)
@S(vo)
def silversword(): base(stem='#a88a80'); rosette(blades(L_('#c8c6c8', stripe=0, tip='#d86a4c', gloss=.22), .52, .040, 'sword', .3, -.10, 5), 70, lo=2, hi=86, grow=.35)
@S(vo)
def ember_fern(): base('#2f2826', '#120e0d', stem='#4a2420'); rosette(frond(L_('#6a201a', stripe=0, tip='#ff7a24', emit=None), .90, .36, 20, .8, leaf_w=.034, r=.007), 17, lo=18, hi=78)
@S(vo)
def ash_grass(): base(); clump(blades(L_('#8a8280', stripe=0, tip='#e0602c'), .60, .014, 'sword', 0, .65, 5), 150, .20, .85)
@S(vo)
def fire_lily():
    base(stem='#5a4a30'); rosette(blades(L_('#4d4a2c', stripe=0), .55, .060, 'strap', 0, .55, 6, .4), 15, lo=20, hi=75); F = F_('#f0481c', 3, vein='#ffd040', vk=.7, tip='#ffc23c'); fl = bloom(F, .17, 6, 'lance', .55, w=.36, hr=.09)
    for i in range(7): a = i*GA; b = Vector((math.cos(a)*.16, math.sin(a)*.16, .62+.09*(i % 3))); stalk([(0, 0, 0), b*.55, b], [.010, .008, .006], 'stem', 5); put(fl, aim(b, (math.cos(a), math.sin(a), .55)))
@S(vo)
def obsidian_bramble(): base('#29252b', '#0e0c10'); emb(); T0 = shrub(13, 1.0, .018, 1.2, 4, wig=.42, grav=.45); ids = proto(lambda i: [leaf(.075, .013, 'needle', 'obs', .6, .2, 1, M=aim((.02*j, 0, 0), (.3, math.cos(j*GA), math.sin(j*GA)))) for j in range(5)]+[leaf(.07, .045, 'ovate', 'leaf%d' % i, .3, .3, 3, M=aim((.06, 0, 0), (1, .5, .4))) for _ in L_('#7a2420', tip='#d8562c')], 3); leaves(ids, 4, 1.)
@S(vo)
def sulfur_moss(): base(); rockfoot(.45, 7, a='#3f3a3a', b='#1a1717'); mound(proto(lambda i, c=L_('#d8b82c', stripe=0, tip='#f4e27a'): [comb((0, 0, 0), (.10, math.cos(j*2.1)*.06, math.sin(j*2.1)*.06), 6, .022, c[i], .3) for j in range(4)], 3), .45, .26, 190, 1.2, core='footstone')
@S(vo)
def lava_cactus():
    base(); emb(); skin('#4d3a34', '#241a18'); st = star('thorn', .040)
    for i in range(11): a = i*GA; q = .34*math.sqrt(i/11); H = (.75-1.1*q)*R.uniform(.8, 1.15); b = Vector((math.cos(a)*q, math.sin(a)*q, 0)); u = Vector((math.cos(a), math.sin(a), 0)); W = ribs([b-UP*.05, b+u*.03+UP*H*.5, b+u*.07+UP*H], [.055, .075, .060], 9, dep=.24, sub=5); spines(W, st, 2, .8); fl = ico_(.030, b+u*.07+UP*(H+.05), 'emb', (1, 1, 1.3), 2)
@S(vo)
def smoke_bush(): base('#4a2f2c', '#1d1211'); shrub(11, 1.15, .018, .6, 4); leaves(twig(L_('#5c1f28', gloss=.4), .22, 7, (.080, .066), 'round', n=3), 3, 1.); F = F_('#d89a90', 2, stripe=0); ids = proto(lambda i: (stalk([(0, 0, 0), (.20, 0, 0)], [.003, .001], 'stem', 3), [leaf(.075, .0030, 'needle', F[(i+j) % 2], 0, .15, 1, M=aim((.012*j, 0, 0), (.55, math.cos(j*GA), math.sin(j*GA)))) for j in range(34)]), 2); [put(ids, aim(p, Vector(d)*.5+UP, 0, R.uniform(.9, 1.35)), Vector((p.x, p.y, .6))) for p, d, l in P_().tips for _ in range(2)]
@S(vo)
def cinder_heath(): base('#3a302e', '#161110'); shrub(18, .40, .008, 1.0, 3, m='stem'); L = L_('#5a4038', stripe=0); F = F_('#ff6a2c', 1, stripe=0); leaves(proto(lambda i: (comb((0, 0, 0), (.17, 0, .01), 13, .022, L[i], .4), comb((.02, 0, 0), (.16, .02, .05), 12, .02, L[i], .4), [leaf(.017, .015, 'ovate', F[0], .6, -.2, 2, M=aim((.07+.010*j, 0, 0), (.6, math.cos(j*GA), math.sin(j*GA)))) for j in range(10)]), 3), 4, 1.05)
@S(vo)
def magma_pods():
    base('#4a3a36', '#1f1716', stem='#5a2a22'); emb(); mat('husk', pattern='leather', a='#5a2c26', b='#2a1412', rough=(.5, .7), dirt_amt=.3)
    def f(i): stalk([(0, 0, 0), (.24, 0, .05), (.46, 0, .02)], [.014, .011, .012], 'stem', 6); M = Matrix.Translation((.45, 0, .02)) @ TRS((0, 0, 0), (0, 90, 0)); ico_(.062, (.53, 0, .02), 'emb', (1.15, 1, 1), 2); [leaf(.19, .098, 'ovate', 'husk', .5, -.38, 5, M=Matrix.Translation((.45, 0, .02)) @ Matrix.Rotation(j*1.2566, 4, 'X') @ aim((0, 0, .015), (1, 0, .42), up=(-.4, 0, 1))) for j in range(5)]
    rosette(proto(f, 3), 11, lo=28, hi=84); rosette(blades(L_('#6a2a22', tip='#e0602c'), .34, .070, 'lance', 0, .4, 5), 16, lo=6, hi=50)
# ================================================================== INDUSTRIAL
ind = 'Industrial'
@T(ind)
def rust_poplar(): base('#6d5a4a', '#332822', scars='#a0522a'); twigtree(dict(cols=L_('#b8862c', tip='#7a3a1c', spots='#5a2a18'), L=.34, leafs=8, lw=(.10, .090), shape='heart', n=3, droop=.4), 4, .95, H=9.2, r=.20, first=.18, forks=(17, 4), ang=(27, 32), ratio=(.24, .42), grav=(-.55, -.3), root=6)
@T(ind)
def soot_plane():
    base('#4a4642', '#1f1d1b', scars='#8a7a5c'); T0 = tree(5.4, .30, first=.52, forks=(7, 3), ang=(55, 48), ratio=(.42, .32), wig=.14, grav=(-.3, -.6), knots=.2, root=7); TT = []
    for p, d, l in T0[1::2]: ico_(.085, p, 'bark', (1, 1, 1), 2, .5); [TT.append(at(limb(p, Vector(d)*.4+Vector((math.cos(j*GA), math.sin(j*GA), 1.1)), R.uniform(.45, .8), .013, .005, 'stem', 4, 4, .1, -.2)[0], t)+(1,)) for j in range(5) for t in (.6, 1.)]
    P_().tips = TT; leaves(twig(L_('#7a8038', tip='#8a5a28'), .26, 6, (.15, .14), 'ovate', n=6, lobes=3), 2, .95)
@T(ind)
def wire_willow():
    base('#5a4c42', '#28201b'); T0 = tree(5.8, .24, first=.36, forks=(8, 4), ang=(54, 50), ratio=(.48, .5), grav=(-.1, 1.3), root=7); ids = twig(L_('#8a8f4c', stripe=0, tip='#7a4a24'), .8, 11, (.10, .022), 'lance', droop=.15, spread=30); [put(ids, aim(p, Vector((d.x*.25, d.y*.25, -1)), R.uniform(0, 6), R.uniform(.8, 1.3)), Vector((p.x*.4, p.y*.4, .5))) for p, d, _ in T0 for _ in range(2)]
    [hang(p, R.uniform(.8, 2.2), .014, ('rubber', 's_copper', 's_rust')[i % 3], .10, ('amber', .035) if i % 5 == 0 else None) for i, (p, d, l) in enumerate(T0[::3])]
@T(ind)
def pipe_fig():
    base('#8a7a66', '#463a2e', moss='#8a8a3c'); [lathe([(.34, -.1), (.34, 1.5), (.42, 1.5), (.42, 1.66), (.30, 1.66), (.28, .2)], 24, m='s_rust', b=.01, smooth=40)]; [bolt((math.cos(a)*.42, math.sin(a)*.42, 1.58), .030, 's_iron', (math.cos(a), math.sin(a), 0)) for a in [i*.785 for i in range(8)]]
    with track() as g: T0 = tree(4.6, .27, first=.32, forks=(8, 5), ang=(62, 48), ratio=(.56, .48), umbrella=.25, root=0)
    group_xf(g.o, Matrix.Translation((0, 0, 1.35))); P_().tips = [(p+UP*1.35, d, l) for p, d, l in T0]; [tube([(math.cos(a)*.18, math.sin(a)*.18, 1.95), (math.cos(a)*.40, math.sin(a)*.40, 1.74), (math.cos(a+.2)*.46, math.sin(a+.2)*.46, 1.1), (math.cos(a+.5)*.44, math.sin(a+.5)*.44, .5), (math.cos(a+.7)*.72, math.sin(a+.7)*.72, -.08)], [.08, .075, .05, .045, .03], 'bark', 6, n=4) for a in [i*1.05 for i in range(6)]]; leaves(twig(L_('#5d7434', gloss=.28, spots='#3a3a1c'), .42, 8, (.15, .075), 'ovate'), 4, 1.05)
@T(ind)
def scrap_birch(): base('#b8b0a2', '#7d7266', scars='#3a2a20', bump=.45, stem='#5a4232'); T0 = tree(7.4, .13, first=.36, forks=(11, 4), ang=(48, 42), ratio=(.28, .42), split=2, root=6, grav=(-.1, .3)); leaves(twig(L_('#c8a038', tip='#8a4a20'), .42, 9, (.085, .065), 'ovate', droop=.4), 3, .9); [scrap.patch(R.uniform(.16, .3), R.uniform(.14, .24), aim(p, (math.cos(i), math.sin(i), .1)) @ Matrix.Rotation(1.2, 4, 'Z'), .012) for i, (p, d, l) in enumerate(T0[::13])]
@T(ind)
def smog_pine(): base('#4d4038', '#201a16'); fir(7.4, .20, needles(L_('#6a6a3c', stripe=0, tip='#8a4a24'), .75, .36, 11, nl=.12, droop=.25), 10, 5, .27, 1., .22, .7, -.2, bare=.38, wig=.10, one=(1, .2, 0))
@T(ind)
def mustard_maple(): base('#5f5044', '#2a221c', moss='#a08a34'); twigtree(dict(cols=L_('#d0a024', vein='#7a5a18', tip='#a0481c'), L=.36, leafs=6, lw=(.17, .16), shape='ovate', n=6, lobes=3, spread=65), 4, 1.05, H=6.4, r=.25, first=.32, forks=(9, 5), ang=(56, 46), ratio=(.50, .48), root=7)
@T(ind)
def cable_elm():
    base('#6a625a', '#322d28'); T0 = tree(6.6, .25, first=.42, forks=(8, 5), ang=(46, 42), ratio=(.55, .5), wig=.24, grav=(-.3, 0), knots=.15, root=7); [tube([on_trunk(.1+t*3.4, t*9+k*2.1, 1.0)+Vector((math.cos(t*9+k*2.1), math.sin(t*9+k*2.1), 0))*.012 for t in np.linspace(0, 1, 40)], .017, m, 6, raw=True) for k, m in enumerate(('rubber', 's_copper', 'rubber'))]; b_ = on_trunk(1.7, -1.5708); box((.34, .18, .46), b_-Vector((0, .05, 0)), m='s_mustard', b=.02); box((.24, .02, .10), b_+Vector((0, -.145, .10)), m='amber', b=.005); [cable(T0[i][0], T0[i+7][0], .10, .010) for i in range(2, len(T0)-8, 9)]
@T(ind)
def tar_oak(): base('#2f2b28', '#0f0e0d'); mat('tar', pattern='smooth', a='#0d0b0a', b='#040303', rough=(.03, .10), dirt_amt=0); T0 = tree(5.6, .34, first=.34, forks=(8, 5), ang=(64, 50), ratio=(.58, .48), wig=.22, knots=.22, root=9); leaves(twig(L_('#4d5228', gloss=.3, tip='#5a3218'), .40, 8, (.14, .085), 'ovate', n=6, lobes=3), 3, 1.05); [hang(p, R.uniform(.12, .5), R.uniform(.015, .03), 'tar', 0, ('tar', .022)) for Q, l in P_().limbs if l == 1 for p in [at(Q, .35)[0], at(Q, .6)[0]]]; lathe([(0, .015), (.55, .014), (.85, .006), (.95, -.02)], 26, m='tar', wob=.7, smooth=80)
@T(ind)
def pylon_ivy():
    base('#6a5a3c', '#33291b'); H = 6.4; k = lambda z: .85*(1-z/H*.72); C4 = [(1, 1), (-1, 1), (-1, -1), (1, -1)]; Z = [0, 1.3, 2.5, 3.6, 4.6, 5.5, H]
    for a, b in C4: beam((a*k(-.1), b*k(-.1), -.1), (a*k(H), b*k(H), H), .075, .075, 's_rust', .006)
    for z, z2 in zip(Z, Z[1:]):
        for (a, b), (c, d) in zip(C4, C4[1:]+C4[:1]): beam((a*k(z), b*k(z), z), (c*k(z2), d*k(z2), z2), .035, .035, 's_iron', .003); beam((a*k(z2), b*k(z2), z2), (c*k(z2), d*k(z2), z2), .035, .035, 's_rust', .003)
    beam((-1.2, 0, 5.5), (1.2, 0, 5.5), .07, .07, 's_rust', .006); [lathe([(.03, 0), (.06, .02), (.03, .05), (.06, .07), (.03, .10), (.05, .12), (0, .14)], 12, (x, 0, 5.32), m='glass', smooth=50) for x in (-1.1, 1.1)]; TT = []
    for i in range(12): a, b = C4[i % 4]; h = R.uniform(2.5, 6.2); P = [Vector((a*k(z)*(1+.08*math.sin(z*3+i))+.10*math.sin(z*2.3+i*2), b*k(z)*(1+.08*math.cos(z*2.7+i))+.10*math.cos(z*1.9+i), z)) for z in np.linspace(-.05, h, 14)]; tube(P, [.032*(1-.75*j/13) for j in range(14)], 'bark', 5, n=2); TT += [(p, Vector((a, b, .4)).normalized(), 1) for p in P[1:]]
    P_().tips = TT; ids = twig(L_('#5f7430', tip='#a07028', gloss=.3), .34, 7, (.12, .105), 'heart', n=3, droop=.5, spread=65); [put(ids, aim(p, Vector((d.x*.5+R.uniform(-.8, .8), d.y*.5+R.uniform(-.8, .8), R.uniform(-.5, .6))), R.uniform(-.6, .6), R.uniform(.9, 1.5)), Vector((d.x, d.y, .3))) for p, d, l in TT for _ in range(5)]
@S(ind)
def ragweed(): base(stem='#7a7a3c'); clump(proto(lambda i, c=L_('#80883c', stripe=0, tip='#a07a30'): (stalk([(0, 0, 0), (.5, 0, .0), (1., 0, 0)], [.009, .007, .003], 'stem', 5), [leaf(.20*(1.1-.05*j), .10, 'ovate', c[i], .25, .4, 8, M=aim((.12+.075*j, 0, 0), (.6, math.cos(j*2.6), math.sin(j*2.6))), lobes=4) for j in range(11)], comb((.86, 0, 0), (1.14, 0, 0), 14, .016, 'pollen', .8)), 3), 17, .18, .5)
def _barrel(): base('#6a5646', '#33281f'); lathe([(.27, 0), (.285, .01), (.285, .28), (.30, .30), (.285, .32), (.285, .56), (.30, .58), (.285, .60), (.285, .84), (.295, .86), (.262, .86), (.26, .72), (0, .74)], 26, m='s_mustard', smooth=40, wob=.03); lathe([(0, .74), (.26, .75)], 20, m='soil', smooth=60)
@S(ind)
def drum_shrub():
    _barrel()
    with track() as g: shrub(9, .72, .016, .75, 4)
    group_xf(g.o, Matrix.Translation((0, 0, .72))); P_().tips = [(p+UP*.72, d, l) for p, d, l in P_().tips]; leaves(twig(L_('#7a8a3a', tip='#a8722c'), .24, 8, (.085, .050), 'ovate', spread=60), 3, 1.05); [hang((math.cos(a)*.29, math.sin(a)*.29, .87), R.uniform(.3, .6), .007, 'stem', .1) for a in (0.4, 1.5, 3.2, 4.4)]
@S(ind)
def razor_bramble():
    base('#5a3a2e', '#2a1a14'); T0 = shrub(11, 1.05, .015, 1.25, 3, wig=.4, grav=.6); leaves(twig(L_('#6a6a30', tip='#8a3a1c'), .20, 6, (.060, .045), 'ovate', n=3), 2, 1.)
    for k in range(3): a0 = k*2.1; P = [Vector((math.cos(a0+t*5)*(.42+.22*math.sin(t*9)), math.sin(a0+t*5)*(.42+.22*math.sin(t*9)), .22+.42*t+.10*math.sin(t*14))) for t in np.linspace(0, 1, 40)]; tube(P, .0055, 's_rust', 5, raw=True); [wedgeb(p, i) for i, p in enumerate(P[1::3])]
def wedgeb(p, i): [leaf(.055, .012, 'needle', 's_steel', 0, 0, 1, M=aim(p, (math.cos(i*1.3+q), math.sin(i*1.3+q), .5*math.cos(q*3)))) for q in (0, 1.57, 3.14, 4.71)]
@S(ind)
def buddleia(): base('#7a6650', '#3c3026'); shrub(9, 1.35, .017, .70, 4, grav=.15, sr=.45); leaves(twig(L_('#7f8c60', gloss=.6), .30, 9, (.13, .034), 'lance', spread=55), 3, 1.); F = F_('#7a5aa0', 2, stripe=0); fl = proto(lambda i: [ico_(.013*(1.25-j/60), (.0052*j, math.cos(j*GA)*.024*(1-j/62), math.sin(j*GA)*.024*(1-j/62)), F[j % 2]) for j in range(44)], 2); [put(fl, aim(p, Vector(d)+UP*.1, 0, R.uniform(1., 1.5))) for p, d, l in P_().tips[::2]]
@S(ind)
def tar_reed(): base(stem='#7a7038'); clump(blades(L_('#7a7a3a', stripe=0, tip='#4a2c18'), 1.35, .026, 'sword', 0, .3, 5), 60, .20, .42); mat('cat', pattern='fur', a='#4a2c1c', b='#22130c', scale=8, dirt_amt=0); mat('tar', pattern='smooth', a='#0d0b0a', b='#040303', rough=(.03, .10), dirt_amt=0); clump(proto(lambda i: (stalk([(0, 0, 0), (.8, 0, 0), (1.62, 0, 0)], [.007, .006, .003], 'stem', 5), tube([(1.25, 0, 0), (1.27, 0, 0), (1.45, 0, 0), (1.47, 0, 0)], [.008, .021, .021, .008], 'cat', 9, raw=True)), 2), 12, .16, .25); lathe([(0, .012), (.28, .011), (.42, .004), (.47, -.02)], 22, m='tar', wob=.6, smooth=80)
@S(ind)
def tire_fern():
    base(stem='#7a7a34'); P = [(.30, -.10), (.43, -.105), (.465, -.07), (.465, .07), (.43, .105), (.30, .10), (.27, .075), (.36, .055), (.36, -.055), (.27, -.075)]; M = TRS((0, 0, .10), (4, 3, 0)); lathe(P, 36, m='rubber', M=M, smooth=30, b=.006); [box((.028, .055, .165), m='rubber', b=.005, M=M @ Matrix.Rotation(i*6.283/30, 4, 'Z') @ Matrix.Translation((.462, 0, 0)) @ Matrix.Rotation(.35*(-1)**i, 4, 'X')) for i in range(30)]; lathe([(0, .10), (.30, .06)], 20, m='soil', smooth=60); rosette(frond(L_('#74862f', stripe=0, tip='#b0802c'), .78, .30, 19, .8, leaf_w=.030, r=.006), 17, (0, 0, .09), 20, 78)
@S(ind)
def knotweed(): base(stem='#8a4a34'); clump(proto(lambda i, c=L_('#6f8238', tip='#a08030'): (tube([(.08*k, 0, .02*math.sin(k)) for k in range(16)], [.013 if k % 2 else .010 for k in range(15)]+[.004], 'stem', 6, raw=True), [leaf(.15*(1.1-.04*j), .115, 'heart', c[i], .2, .4, 3, M=aim((.30+.075*j, 0, 0), (.45, (-1)**j, .15))) for j in range(12)]), 3), 21, .30, .42)
@S(ind)
def soot_hedge(): base('#4a4038', '#1f1a16'); shrub(14, .55, .014, .75, 3); mound(twig(L_('#4c5428', gloss=.3, tip='#2a2418'), .15, 11, (.040, .028), 'ovate', spread=66), .52, .72, 150, 1.05, 1., .34)
@S(ind)
def toxic_thistle(): base(stem='#8a8a4c'); rosette(blades(L_('#8a9460', stripe=5., vein='#d8d8a8', vk=.7), .48, .13, 'lance', 0, .3, 10, .35, 'thorn'), 14, lo=5, hi=55); F = F_('#c8d024', 2, stripe=0, emit=None); mat('burr', pattern='scales', a='#6a7a3c', b='#3c4a22', scale=4, dirt_amt=.1); clump(proto(lambda i: (stalk([(0, 0, 0), (.45, 0, .02), (.88, 0, 0)], [.013, .010, .008], 'stem', 6), [leaf(.17, .045, 'lance', 'leaf%d' % i, .4, .2, 6, M=aim((.15+.10*j, 0, 0), (.6, math.cos(j*GA), math.sin(j*GA))), lobes=3) for j in range(7)], ico_(.045, (.91, 0, 0), 'burr', (1.1, 1, 1), 2), [leaf(.075, .006, 'needle', F[j % 2], 0, .0, 1, M=aim((.94, math.cos(j*GA)*.018, math.sin(j*GA)*.018), (1, math.cos(j*GA)*.5, math.sin(j*GA)*.5))) for j in range(32)]), 2), 6, .06, .5)
@S(ind)
def rubble_ivy():
    base('#6a5a3c', '#33291b'); [box((R.uniform(.25, .55), R.uniform(.22, .4), R.uniform(.14, .26)), (math.cos(i*GA)*.36*(i > 0), math.sin(i*GA)*.36*(i > 0), .10+.12*(i == 0)), (R.uniform(-20, 20), R.uniform(-20, 20), R.uniform(0, 180)), 'concrete', .02, jit=.02) for i in range(6)]; [rebar_((-.2+.17*i, .05*i, .2), (-.35+.3*i, -.1+.12*i, .72+.10*(i % 2))) for i in range(4)]
    ids = twig(L_('#5f7a2c', gloss=.3, tip='#a88a34'), .26, 7, (.085, .080), 'ovate', n=6, lobes=2, droop=.5); [put(ids, aim((math.cos(i*GA)*.50*math.sqrt(i/70), math.sin(i*GA)*.50*math.sqrt(i/70), .36-.26*(i/70)), (math.cos(i*GA)*1., math.sin(i*GA)*1., R.uniform(-.2, .5)), R.uniform(-.4, .4), R.uniform(.8, 1.2)), Vector((math.cos(i*GA)*.6, math.sin(i*GA)*.6, .8))) for i in range(70)]
def rebar_(p, q): rod(p, q, .009, 's_rust', seg=7, b=0)
# ================================================================== ALIEN
al = 'Alien'
def ali(a='#5c4a78', b='#2a2040', **k):
    base(a, b, kind='leather', stem='#8a5aa8', scale=1.6, **k); mat('cap', pattern='noise', a='#9a4ac0', b='#5c2488', scale=5, rough=(.22, .42), bump=.35, bdist=.006, dirt_amt=0); mat('gill', pattern='smooth', a='#d8f078', b='#9ac83c', rough=(.5, .7), dirt_amt=0, emit='#a4e832', emit_s=1.2); mat('acid', pattern='smooth', a='#c4f43c', b='#8ad41c', rough=(.15, .3), dirt_amt=0, emit='#a8f020', emit_s=3.); mat('mag', pattern='smooth', a='#f03ca8', b='#b81c7c', rough=(.15, .3), dirt_amt=0, emit='#f02c9c', emit_s=2.2); mat('flesh', pattern='leather', a='#b05a90', b='#6c2c5c', rough=(.25, .45), dirt_amt=0)
@T(al)
def titan_mushroom():
    ali(); lathe([(0, -.2), (.62, -.15), (.48, .4), (.34, 1.6), (.31, 3.2), (.36, 4.6), (.42, 5.2), (0, 5.3)], 24, m='bark', smooth=80, wob=.12); roots(.46, 8, 1.2); shroomcap((0, 0, 5.1), 2.6, .52, 'cap', 'gill', (.08, .05), .14, .18, 40, ('acid', 26)); lathe([(.36, 3.9), (.62, 3.72), (.70, 3.62), (.66, 3.66), (.38, 4.02)], 24, m='flesh', smooth=80, wob=.2)
    for a, z, l, r in ((.6, 1.5, .9, .62), (2.9, 2.3, .8, .50), (4.6, 1.0, .75, .42)): e = Vector((math.cos(a)*l, math.sin(a)*l, z+.7)); tube([(math.cos(a)*.25, math.sin(a)*.25, z), (math.cos(a)*l*.75, math.sin(a)*l*.75, z+.18), e], [.11, .09, .08], 'bark', 8, n=4); shroomcap(e, r, .6, 'cap', 'gill', (0, 0), .12, .15, 22, ('acid', 9))
@T(al)
def spiral_tree():
    ali('#4a5a7a', '#1f2840'); P = [Vector((math.cos(t*11)*(.10+.95*t**1.3), math.sin(t*11)*(.10+.95*t**1.3), 5.6*t-.1)) for t in np.linspace(0, 1, 60)]; tube(P, [.26*(1-.82*i/59)*(1+.9*math.exp(-i/3)) for i in range(60)], 'bark', 11, raw=True, smooth=80); roots(.30, 7); ids = blades(L_('#7ae08a', stripe=0, tip='#e84cb0', gloss=.2), .72, .15, 'lance', 0, .5, 6, .3)
    for i in range(110): t = .22+.77*i/110; p = P[int(t*59)]; a = i*GA; d = Vector((math.cos(a), math.sin(a), .5)); put(ids, aim(p, d, 0, R.uniform(.7, 1.15)), Vector((d.x, d.y, t-.3)))
    [ico_(.10-.0005*i, P[i]+Vector((0, 0, -.17)), 'mag', sub=2) for i in range(18, 60, 5)]
@T(al)
def lantern_bulb_tree(): ali('#6a4a78', '#301f3c'); T0 = tree(6.0, .24, first=.40, forks=(8, 4), ang=(58, 50), ratio=(.52, .5), grav=(-.3, .7), wig=.24, root=8); leaves(twig(L_('#7a3ca0', gloss=.2, vein='#e080f0', tip='#f05ab8'), .30, 7, (.13, .060), 'ovate', n=3), 2, 1.); [hang(p, R.uniform(.3, .9), .011, 'stem', .05, (('acid', 'mag')[i % 2], R.uniform(.07, .13))) for i, (p, d, l) in enumerate(T0[::2])]
@T(al)
def tentacle_tree():
    ali('#7a3c6a', '#38183a'); mat('suck', pattern='smooth', a='#f0b0d8', b='#c070a8', rough=(.2, .35), dirt_amt=0); lathe([(0, -.2), (.70, -.12), (.50, .35), (.36, 1.1), (.34, 1.8), (.44, 2.3), (0, 2.5)], 22, m='bark', smooth=80, wob=.22); roots(.55, 9, 1.3)
    for i in range(13): a = i*GA; el = .35+.9*(i/13); Q = [Vector((math.cos(a)*.22, math.sin(a)*.22, 2.1))]; d = Vector((math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el))); L = R.uniform(2.2, 3.4); rr = []; s = (-1)**i; [(Q.append(Q[-1]+d*L/20), d.__iadd__(Vector((-math.sin(a)*s, math.cos(a)*s, 0))*.055*(j/8)+UP*(-.10 if j < 9 else .16)), d.normalize()) for j in range(20)]; tube(Q, [.115*(1-.9*(j/20)**.9) for j in range(21)], 'bark', 9, raw=True, smooth=80); [ico_(.030*(1-.75*j/20)+.004, Q[j]-UP*.095*(1-.9*(j/20)**.9), 'suck', (1, 1, .6), 1) for j in range(2, 20)]; ico_(.045, Q[-1], 'acid', sub=2)
@T(al)
def coral_fan_tree():
    ali('#b83c8c', '#6a1c58'); 
    def fan(p, d, r, lv, n): # everything grows in one plane
        if lv == 0: ico_(r*1.6, p, 'acid'); return
        for j in (-1, 1): e = Vector((d.x*math.cos(.36*j)-d.z*math.sin(.36*j), R.uniform(-.06, .06), d.x*math.sin(.36*j)+d.z*math.cos(.36*j))).normalized(); q = p+e*(.40+.12*lv)*R.uniform(.8, 1.15); tube([p, p.lerp(q, .5)+Vector((0, 0, .02)), q], [r, r*.85, r*.75], 'bark', 6 if lv > 3 else 4, n=2, smooth=80); fan(q, e, r*.74, lv-1, n)
    for k, a in enumerate((0, 1.05, 2.1)):
        with track() as g: tube([(0, 0, -.1), (.1*(k-1), 0, .5), (.25*(k-1), 0, 1.1)], [.20, .14, .11], 'bark', 8, n=3); fan(Vector((.25*(k-1), 0, 1.1)), Vector((.12*(k-1), 0, 1)), .10, 6, 0)
        group_xf(g.o, Matrix.Rotation(a, 4, 'Z'))
    roots(.22, 6)
@T(al)
def parasol_stack():
    ali('#7a6a9a', '#3a2c54'); Q, rr = limb((0, 0, -.1), (.03, .02, 1), 6.6, .19, .06, 'bark', 12, 12, .06, 0, .9); roots(.22, 7)
    for i in range(6): q, d = at(Q, .30+.69*i/5); shroomcap(q, 1.45*(1-.13*i), .24, 'cap', 'gill', (R.uniform(-.1, .1), R.uniform(-.1, .1)), .10, .10, 30, ('mag', 12))
@T(al)
def acid_weeper(): ali('#3c5a4a', '#16281f'); T0 = tree(6.2, .24, first=.38, forks=(8, 5), ang=(56, 50), ratio=(.48, .5), grav=(-.2, 1.2), wig=.2, root=8); ids = proto(lambda i, c=L_('#9adc34', stripe=0, tip='#e8ff8a', gloss=.16): (stalk([(0, 0, 0), (.45, 0, .02), (.95, 0, 0)], [.006, .005, .002], 'stem', 4), [leaf(.13, .030, 'spoon', c[i], .3, .3, 2, M=aim((.08+.058*j, 0, 0), (.9, math.cos(j*GA)*.7, math.sin(j*GA)*.7))) for j in range(14)], ico_(.022, (.97, 0, 0), 'acid', (1.5, 1, 1), 1)), 3); [put(ids, aim(p, Vector((d.x*.3, d.y*.3, -1)), R.uniform(0, 6), R.uniform(.8, 1.4)), Vector((p.x*.4, p.y*.4, .5))) for p, d, _ in T0 for _ in range(4)]
@T(al)
def helix_fern_tree():
    ali('#5a3c7a', '#24163a', scars='#c05ab0'); env = lambda t: (1-t)**.6*min(1, t*6+.3)
    L = L_('#8a5ad8', stripe=0, tip='#f070d0', gloss=.2)
    def f(i): # crozier: a frond that ends in a coil
        c = [Vector((1.5*t, 0, .9*math.sin(t*1.7))) for t in np.linspace(0, 1, 12)]; o = c[-1]+Vector((.02, 0, -.26)); c += [o+Vector((math.sin(a), 0, math.cos(a)))*.26*(1-a/15.) for a in np.linspace(.1, 12.5, 34)]; stalk(c, [.030*(1-.75*j/len(c)) for j in range(len(c))], 'stem', 6); [leaf(.34*(1.1-j/30), .055, 'lance', L[i], .3, .35, 2, M=aim(c[0].lerp(c[-34], 0)+Vector((1.5*t, 0, .9*math.sin(t*1.7))), (.35, q, .1))) for j in range(22) for t in [.12+.85*j/22] for q in (1, -1)]; ico_(.035, c[-1], 'acid', sub=2)
    palm(3.7, .19, proto(f, 3), 15, .10, lo=-12, hi=70)
@T(al)
def spore_tower():
    ali('#6a7a5a', '#2c3824'); lathe([(0, -.2), (.55, -.15), (.42, .3), (.46, .9), (.34, 1.5), (.40, 2.2), (.29, 2.9), (.34, 3.6), (.22, 4.3), (.26, 4.9), (.14, 5.5), (.10, 6.0), (0, 6.1)], 22, m='bark', smooth=80, wob=.18); roots(.46, 7)
    for i in range(34): a = i*GA; z = .5+5.1*i/34; r = .42-.30*(z/6); u = Vector((math.cos(a), math.sin(a), 0)); k = R.uniform(.22, .40)*(1.15-.6*i/34); M = aim(u*r*.8+UP*z, u) @ Matrix.Scale(k, 4); lathe([(0, .10), (.55, .06), (.98, -.10), (1., -.05), (.82, .20), (.4, .34), (0, .38)], 16, m='cap', M=M @ Matrix.Translation((.45, 0, 0)), smooth=70, wob=.15); lathe([(0, .07), (.55, .03), (.94, -.10)], 16, m='gill', M=M @ Matrix.Translation((.45, 0, -.02)), smooth=70)
    [ico_(R.uniform(.05, .11), (math.cos(i*GA)*.17, math.sin(i*GA)*.17, 5.5+.05*i), 'acid', sub=2) for i in range(12)]
@T(al)
def eyestalk_tree():
    ali('#8a4a7a', '#421c40'); mat('sclera', pattern='smooth', a='#e8f0c0', b='#c8d890', rough=(.06, .14), dirt_amt=0); mat('pupil', pattern='smooth', a='#1a0820', b='#08020c', rough=(.03, .08), dirt_amt=0); T0 = tree(5.0, .24, first=.38, forks=(7, 3), ang=(54, 48), ratio=(.52, .5), wig=.36, grav=(-.5, -.5), root=8)
    def e(i): stalk([(0, 0, 0), (.10, 0, .02), (.18, 0, .04)], [.020, .016, .030], 'stem', 6); ico_(.095, (.26, 0, .05), 'sclera', sub=3); lathe([(0, .010), (.050, .002), (.054, -.012)], 18, m=('mag', 'acid')[i % 2], M=aim((.350, 0, .05), (1, 0, 0)) @ TRS((0, 0, 0), (0, 90, 0)), smooth=70); lathe([(0, .012), (.012, .010), (.013, 0)], 10, m='pupil', M=aim((.352, 0, .05), (1, 0, 0)) @ TRS((0, 0, 0), (0, 90, 0)) @ Matrix.Scale(2.4, 4, (1, 0, 0)), smooth=60); [leaf(.17, .11, 'ovate', 'flesh', .5, -.45, 4, M=Matrix.Translation((.17, 0, .045)) @ Matrix.Rotation(q, 4, 'X') @ aim((0, 0, .03), (1, 0, .42), up=(-.4, 0, 1))) for q in (0, 2.09, 4.19)]
    leaves(proto(e, 2), 1, 1.0, keep=.75); leaves(twig(L_('#5c3c98', gloss=.2, vein='#c890f0'), .32, 7, (.14, .050), 'lance'), 2, 1.)
@S(al)
def glow_puffballs(): ali(); mat('puff', pattern='noise', a='#d8b0e8', b='#9a5ab8', scale=9, rough=(.4, .6), bump=.5, bdist=.004, dirt_amt=.1); [(lathe((lambda q_: [(max(0, v.x), v.y) for v in catmull([Vector((x, y, 0)) for x, y in q_], 4)])([(0, -.05), (r*.45, -.04), (r*.38, .02), (r*.80, r*.35), (r, r*.95), (r*.80, r*1.55), (r*.40, r*1.86), (r*.16, r*1.90), (0, r*1.86)]), 40, (math.cos(i*GA)*q, math.sin(i*GA)*q, 0), m='puff', smooth=80, wob=.12), [ico_(r*.085, Vector((math.cos(i*GA)*q, math.sin(i*GA)*q, r))+Vector((math.cos(j*GA)*math.sqrt(1-z*z), math.sin(j*GA)*math.sqrt(1-z*z), z))*r*.98, 'acid') for j in range(16) for z in [.95-1.3*j/16]]) for i, (r, q) in enumerate(((.26, 0.), (.17, .36), (.20, .40), (.12, .36), (.14, .46), (.10, .50), (.09, .30)))]
@S(al)
def anemone_bush(): ali(); lathe([(0, -.05), (.22, -.04), (.17, .10), (.20, .24), (.26, .30), (0, .34)], 20, m='bark', smooth=80, wob=.15); L = L_('#d84ca8', stripe=0, tip='#d8ff60', gloss=.16); ids = proto(lambda i: (tube([(0, 0, 0), (.18, 0, .05), (.36, .02, .03), (.52, 0, -.08)], [.022, .018, .013, .008], L[i], 7, n=3), ico_(.020, (.53, 0, -.085), 'acid', sub=1)), 3); rosette(ids, 64, (0, 0, .28), 0, 88, 1., grow=.25)
@S(al)
def orb_cluster(): ali(); clump(proto(lambda i: (tube([(0, 0, 0), (.25, 0, .03), (.50, 0, 0)], [.010, .008, .012], 'stem', 6, n=3), ico_(.075, (.57, 0, 0), ('acid', 'mag', 'acid')[i], sub=3), [leaf(.15, .045, 'lance', 'flesh', .5, -.42, 4, M=Matrix.Translation((.49, 0, 0)) @ Matrix.Rotation(j*1.5708, 4, 'X') @ aim((0, 0, .01), (1, 0, .55), up=(-.5, 0, 1))) for j in range(4)]), 3), 19, .14, 1.); rosette(blades(L_('#5a3c94', gloss=.2, vein='#d890f0'), .36, .10, 'lance', 0, .35, 5, .3), 15, lo=4, hi=45)
@S(al)
def trumpet_vase():
    ali(); L = L_('#7a48c0', stripe=8., vein='#f0a0e8', gloss=.2)
    for i in range(8): a = i*GA; q = .20*math.sqrt(i/8); H = R.uniform(.45, 1.05)*(1.1-q); M = aim((math.cos(a)*q, math.sin(a)*q, -.03), (math.cos(a)*q*2.2, math.sin(a)*q*2.2, 1)) @ TRS((0, 0, 0), (0, 90, 0)); lathe([(.030, 0), (.024, H*.3), (.038, H*.6), (.075, H*.85), (.150, H*.99), (.165, H), (.145, H*1.0), (.065, H*.86), (.026, H*.6), (0, H*.5)], 22, m='flesh', M=M, smooth=80, wob=.12); ico_(.028, M @ Vector((0, 0, H*.80)), 'acid', (1, 1, 2.2), 2)
    rosette(blades(L, .42, .13, 'ovate', 0, .3, 5, .25), 14, lo=5, hi=40)
@S(al)
def violet_sea_fan():
    ali('#a048c0', '#58207a')
    def fan(p, d, r, lv):
        if lv == 0: return
        for j in (-1, 0, 1) if lv == 5 else (-1, 1): e = Vector((d.x*math.cos(.34*j)-d.z*math.sin(.34*j), 0, d.x*math.sin(.34*j)+d.z*math.cos(.34*j))).normalized(); q = p+e*(.09+.030*lv)*R.uniform(.8, 1.2); tube([p, p.lerp(q, .5), q], [r, r*.85, r*.72], 'bark', 4, n=1, smooth=80); fan(q, e, r*.70, lv-1); ico_(r*.9, q, 'mag') if lv == 1 else 0
    for k in range(4):
        with track() as g: tube([(0, 0, -.05), (0, 0, .10)], [.035, .030], 'bark', 7, n=2); fan(Vector((0, 0, .10)), Vector((0, 0, 1)), .028, 5)
        group_xf(g.o, TRS((math.cos(k*1.57)*.16, math.sin(k*1.57)*.16, 0), (R.uniform(-14, 14), 0, k*47), R.uniform(.8, 1.1)))
@S(al)
def fiddlehead_bush():
    ali(); L = L_('#5cc46c', stripe=0, tip='#e85cc0', gloss=.2)
    def f(i): c = [Vector((.55*t, 0, .10*math.sin(t*3))) for t in np.linspace(0, 1, 8)]; o = c[-1]+Vector((.0, 0, -.10)); c += [o+Vector((math.sin(a), 0, math.cos(a)))*.10*(1-a/14.) for a in np.linspace(.1, 11.5, 26)]; stalk(c, [.013*(1-.7*j/len(c)) for j in range(len(c))], L[i], 6); [leaf(.10, .022, 'lance', L[i], .3, .3, 2, M=aim((.55*t, 0, .10*math.sin(t*3)), (.35, q, .1))) for t in np.linspace(.2, .95, 11) for q in (1, -1)]
    rosette(proto(f, 3), 24, lo=30, hi=84)
@S(al)
def tongue_leaf(): ali(); F = L_('#c8407c', stripe=0, vein='#ff9ad0', vk=.8, gloss=.10, spots='#f8b0dc'); rosette(blades(F, .80, .19, 'strap', .16, .75, 11, .35, curl=1.2), 16, lo=18, hi=80, grow=.4); [ico_(.022, (math.cos(i*GA)*.06, math.sin(i*GA)*.06, .10+.02*(i % 4)), 'acid') for i in range(12)]
@S(al)
def spore_crystals():
    ali(); mat('cry', pattern='smooth', a='#c060f0', b='#7a24b8', rough=(.04, .12), dirt_amt=0, emit='#8a2cd0', emit_s=.7); rockfoot(.30, 6, a='#59525c', b='#2c2732')
    for i in range(24): a = i*GA; q = .30*math.sqrt(i/24); H = R.uniform(.30, .85)*(1.15-1.9*q); r = H*.10; lathe([(0, 0), (r*.8, .0), (r, H*.25), (r*.92, H*.78), (0, H)], 6, m='cry' if i % 4 else 'acid', M=aim((math.cos(a)*q, math.sin(a)*q, -.03), (math.cos(a)*q*2.4, math.sin(a)*q*2.4, 1)) @ TRS((0, 0, 0), (0, 90, R.uniform(0, 60))), smooth=5)
@S(al)
def veiled_mushrooms():
    ali(); mat('veil', pattern='smooth', a='#e8c8f4', b='#b88ad0', rough=(.4, .6), dirt_amt=0)
    for i, (r, H, q) in enumerate(((.17, .78, 0), (.12, .55, .24), (.14, .62, .28), (.09, .40, .30), (.08, .30, .20))):
        b = Vector((math.cos(i*GA)*q, math.sin(i*GA)*q, 0)); tube([b-UP*.05, b+UP*H*.5+Vector((.02, 0, 0)), b+UP*H], [r*.28, r*.20, r*.18], 'bark', 9, n=3); shroomcap(b+UP*H, r, .95, 'cap', 'gill', (R.uniform(-.1, .1), R.uniform(-.1, .1)), .08, .25, 20, ('acid', 8))
        for k in range(15): # net skirt
            for s in (1, -1): tube([b+Vector((math.cos(k*.4189+s*t*1.3)*r*(.30+1.05*t**.7), math.sin(k*.4189+s*t*1.3)*r*(.30+1.05*t**.7), H*(.98-.62*t))) for t in np.linspace(0, 1, 7)], .0032, 'veil', 3, raw=True)
@S(al)
def magenta_spikefrond(): ali(); rosette(frond(L_('#d02c90', stripe=0, tip='#c8f850', gloss=.2), .95, .34, 15, .45, leaf_w=.050, shape='sword', r=.012, v=.8), 20, lo=20, hi=84); [ico_(.034, (math.cos(i*GA)*.07, math.sin(i*GA)*.07, .16+.02*i), 'acid', (1, 1, 1.4), 2) for i in range(6)]
