"""15 raw materials + 4 refined ones as carryable stacks, and the world nodes they are gathered from."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pmcore import *
from items import leaf, meat_extra

def pile(n, r, s, m, h=.55, facet=6, sub=3, var=.45, disp=.18, rough=.05, sq=(1, 1, .8)):
    """Heap of chunks laid on a cone, big ones at the base, over a solid core."""
    ico((0, 0, r*h*.22), (r*.80, r*.80, r*h*.72), (0, 0, 0), m, 4, .25, 2.6, 0, smooth=28, rough=.06)
    for i in range(n):
        t = i/n; rr = r*(1-t)**.75*(.75+.25*R.random()); a = i*2.39996+R.uniform(-.3, .3); k = s*(1+var*R.uniform(-1, 1))*(1.1-.35*t)
        z = (1-rr/r)*r*h+k*.45
        ico((math.cos(a)*rr, math.sin(a)*rr, z), (k*sq[0], k*sq[1]*R.uniform(.75, 1.1), k*sq[2]), [R.uniform(0, 360) for _ in range(3)], m, sub, disp, 1.3, facet, smooth=28, rough=rough)

def log(p, q, r, bark=True, cut='endgrain'):
    p, q = Vector(p), Vector(q); d = (q-p).normalized(); L = (q-p).length
    sd = R.uniform(0, 99); side = d.orthogonal().normalized()
    n = 6; pts = [p+(q-p)*i/n+side*mnoise.noise(Vector((i*.6+sd, 0, 0)))*r*.35 for i in range(n+1)]
    tube(pts, [r*1.06, r, r*.97, r*.95], 'bark', 18, n=4)
    for e, s in ((pts[0], -1), (pts[-1], 1)):
        M = Matrix.Translation(e+d*s*.002) @ (d*s).to_track_quat('Z', 'Y').to_matrix().to_4x4(); rr = r*(1.0 if s < 0 else .9)
        rings(M, rr)
def ringmat():
    def f(N, c, col, ro, me, h):
        n = N.node('ShaderNodeAttribute', attribute_name='rad').outputs['Fac']
        w = N.math('SINE', N.mul(N.add(n, N.mul(c['med'], .012)), 900)); col = N.mix(N.ramp(w, -.6, .9), srgb('#a87c4a'), srgb('#d4ae78')); return col, .85, 0.0, N.mul(w, .3)
    return mat('rings', bump=.3, bdist=.002, dirt_amt=.3, extra=f)
def rings(M, r):
    o = lathe([(0, .004), (r*.3, .004), (r*.6, .004), (r*.92, .003), (r*.97, -.004)], 24, m=ringmat(), M=M, wob=.03); a = o.data.attributes.new('rad', 'FLOAT', 'POINT')
    iv = M.inverted(); a.data.foreach_set('value', [(iv @ v.co).xy.length for v in o.data.vertices])

def wood():
    r = .075
    for z, xs in ((r, (-.16, 0, .16)), (r+.13, (-.08, .08)), (r+.26, (0,))):
        for x in xs: log((x+R.uniform(-.01, .01), -.48+R.uniform(-.05, .05), z), (x+R.uniform(-.01, .01), .48+R.uniform(-.05, .05), z), r*R.uniform(.92, 1.05))
    for y in (-.27, .27):
        tube([(-.25, y, .06), (-.235, y, .14), (-.15, y, .25), (-.075, y, .375), (0, y, .425), (.075, y, .375), (.15, y, .25), (.235, y, .14), (.25, y, .06), (.17, y, -.004), (0, y, -.006), (-.17, y, -.004)], .02, 'graphite', 8, closed=True, flat=.35, up=(0, 1, 0)); box((.11, .05, .05), (0, y, .43), m='orange', b=.012); box((.05, .054, .012), (0, y, .44), m='cyan', b=.002)
def plant_fiber():
    fb = mat('fiber', 'grain', '#a9a862', '#6d7038', 6, (.75, .9), bump=.4, bdist=.001, isl=.3)
    for k in range(170):
        a = R.uniform(0, 6.28); r = .055*math.sqrt(R.random()); y0, y1 = -.33+R.uniform(-.05, .04), .33+R.uniform(-.04, .06); f = 1.75
        p = lambda t, e: (math.cos(a)*r*e+R.uniform(-.006, .006), t, .068+math.sin(a)*r*e)
        tube([p(y0, f), p(-.17, 1), p(0, 1.18), p(.17, 1), p(y1, f)], [.0022, .004, .0042, .004, .0014], fb, 5, n=3)
    for y in (-.17, .17):
        for i in range(4): tube([(math.cos(t*.5236)*.066, y-.015+i*.01, .068+math.sin(t*.5236)*.064) for t in range(12)], .0055, 'rope', 6, closed=True, n=2)
    for i in range(8): leaf((R.uniform(-.05, .05), -.30+R.uniform(-.05, .05), .05+R.random()*.08), -90+R.uniform(-45, 45), .13, .035, pitch=R.uniform(-15, 20))
def leather():
    for i in range(4):
        z = .012+i*.02; sd = R.uniform(0, 99); w, l = .34-.015*i, .46-.02*i
        def f(u, v, z=z, sd=sd, w=w, l=l):
            a = u*6.2832; e = v; r = 1+.10*mnoise.noise(Vector((math.cos(a)*1.6+sd, math.sin(a)*1.6, 0)))+.07*math.cos(4*a); x, y = math.cos(a)*r*e*w, math.sin(a)*r*e*l
            return (x, y, z+.010*mnoise.noise(Vector((x*7+sd, y*7, 1)))-.012*max(0, e-.8)*4*(i > 0))
        sheet(f, 56, 12, .007, ('leather', 'hide', 'leather_dark', 'leather')[i])
    with track() as g:
        sheet(lambda u, v: (math.cos(u*6.2832*2.6)*(.022+.034*u), (v-.5)*.6, math.sin(u*6.2832*2.6)*(.022+.034*u)), 90, 14, .0065, 'hide')
    group_xf(g.o, TRS((.02, 0, .15), (0, 0, 14)))
    for y in (-.15, .15): 
        with track() as g: tube([(math.cos(t*.5236)*.066, y, math.sin(t*.5236)*.064) for t in range(12)], .006, 'rope', 6, closed=True, n=2)
        group_xf(g.o, TRS((.02, 0, .15), (0, 0, 14)))
def longbone(L, r, M):
    with track() as g:
        tube([(-L/2, 0, 0), (-L*.3, 0, .01*L), (0, 0, .03*L), (L*.3, 0, .01*L), (L/2, 0, 0)], [r*1.35, r*.85, r*.7, r*.85, r*1.4], 'bone', 14)
        for s in (-1, 1):
            for t in (-1, 1): ico((s*L*.5, t*r*.95, 0), (r*1.25, r*1.15, r*1.25), m='bone', sub=3, disp=.12, smooth=80)
    group_xf(g.o, M)
def bone():
    for i in range(9): longbone(R.uniform(.34, .48), R.uniform(.016, .024), TRS((R.uniform(-.06, .06), R.uniform(-.08, .08), .03+(i//3)*.045), (R.uniform(-6, 6), R.uniform(-6, 6), (i % 3)*58+R.uniform(-15, 15))))
    for i in range(5):
        a = 1.2*i; 
        with track() as g: tube([(0, 0, 0), (.08, .02, .08), (.2, .02, .11), (.31, 0, .05)], [.013, .012, .010, .005], 'bone', 10, flat=.6)
        group_xf(g.o, TRS((R.uniform(-.1, .0), R.uniform(-.1, .1), .10), (R.uniform(-20, 20), 0, a*57)))
    skull(TRS((.02, -.06, .225), (0, 0, -25), 1.0))
def skull(M, horns=True):
    """Grazing-beast skull facing -Y, ~0.35 m long."""
    with track() as g:
        ico((0, .03, .02), (.066, .085, .06), m='bone', sub=4, disp=.06, smooth=80); tube([(0, -.02, .02), (0, -.10, .0), (0, -.18, -.022), (0, -.225, -.034)], [.057, .045, .034, .026], 'bone', 18, flat=.85, up=(0, 0, 1))
        for s in (-1, 1):
            ico((s*.050, -.035, .022), (.024, .024, .022), m='soil', sub=3, disp=0); lathe([(.021, 0), (.03, .003), (.03, .009), (.022, .013)], 20, (s*.052, -.036, .022), (0, s*90, -s*18), 'bone')
            ico((s*.012, -.226, -.026), (.0075, .012, .008), m='soil', sub=2, disp=0); tube([(s*.055, .0, -.02), (s*.052, -.08, -.045), (s*.033, -.17, -.058)], [.013, .010, .008], 'bone', 10)
            for k in range(6): box((.007, .011, .016), (s*(.045-.0035*k), -.075-.017*k, -.057-.001*k), m='bone', b=.002)
            if horns: tube([(s*.045, .05, .055), (s*.10, .07, .09), (s*.16, .05, .13), (s*.18, -.01, .175)], [.024, .021, .014, .003], 'bone', 14)
    return group_xf(g.o, M)
def meat():
    rm = mat('rawmeat', scale=6, bump=.4, bdist=.003, dirt='#3a0a08', dirt_amt=.5, extra=meat_extra('#7d1a18', '#b8393a', '#ecd0bd')); fat = mat('fat', 'noise', '#ecd9c2', '#d3ad92', 9, (.3, .5), bump=.3, bdist=.003, dirt='#8a3a30')
    sheet(lambda u, v: ((u-.5)*.62+.02*math.sin(v*9), (v-.5)*.46+.015*math.sin(u*11), .004+.004*mnoise.noise(Vector((u*5, v*5, 0)))), 30, 22, .004, 'burlap')
    for p, s, r in (((-.12, .03, .055), (.13, .095, .05), 15), ((.12, -.05, .05), (.115, .085, .045), -30), ((.05, .10, .05), (.10, .075, .045), 70)):
        ico(p, s, (0, 0, r), rm, 5, .28, 1.5, rough=.02, smooth=80); a = math.radians(r); ico((p[0]-math.sin(a)*s[1]*.62, p[1]+math.cos(a)*s[1]*.62, p[2]+.004), (s[0]*.86, s[1]*.44, s[2]*.86), (0, 0, r), fat, 4, .3, 1.8, smooth=80)
    with track() as g:
        tube([(-.10, 0, 0), (-.04, 0, .01), (.03, 0, .01), (.1, 0, 0)], [.045, .066, .05, .022], rm, 22, n=10); tube([(.08, 0, 0), (.15, 0, 0), (.2, 0, .004)], [.014, .011, .014], 'bone', 12); ico((-.103, 0, 0), (.012, .04, .04), m=fat, sub=3, disp=.1); lathe([(0, 0), (.016, 0), (.016, .012), (0, .012)], 14, (-.108, 0, 0), (0, -90, 0), 'bone', b=.002)
    group_xf(g.o, TRS((.0, .0, .145), (4, -6, -24)))
def sack(loc, r=.14, h=.34, m='burlap', fill=None, fz=.9, rot=0):
    with track() as g:
        def f(u, v):
            a = u*6.2832; t = v; w = r*(1+.10*math.sin(t*3.1)-.10*(t > .85)*(t-.85)/.15)*(.86+.14*min(1, t*8)); k = 1+.035*mnoise.noise(Vector((math.cos(a)*2.4, math.sin(a)*2.4, t*3.5+r*70)))+.02*math.sin(a*9+t*4)*t
            return (math.cos(a)*w*k, math.sin(a)*w*k, t*h+.008*math.sin(a*3)*t)
        sheet(f, 48, 18, .005, m); lathe([(0, .002), (r*.86, .004), (r*.88, .02)], 32, m=m)
        tube([(math.cos(t*.3927)*r*.93, math.sin(t*.3927)*r*.93, h+.004+.008*math.sin(t*1.178)) for t in range(16)], .015, m, 8, closed=True, n=3)
        if fill: fill(r*.86, h*fz)
    return group_xf(g.o, TRS(loc, (0, 0, rot)))
def grains(m, n=420, L=.0062, w=.0034):
    def f(r, z):
        lathe([(0, z+.035), (r*.4, z+.027), (r*.8, z+.007), (r, z-.005)], 28, m=m, wob=.05)
        for _ in range(n):
            a = R.uniform(0, 6.28); q = r*.97*math.sqrt(R.random()); ico((math.cos(a)*q, math.sin(a)*q, z+.036-.040*(q/r)**1.6), (L*1.5, w*1.5, w*1.5), [R.uniform(0, 360) for _ in range(3)], m, 1, 0)
    return f
def ear(M, m='grain', L=.10):
    with track() as g:
        for i in range(9):
            for s in range(3): a = s*2.094+i*.5; ico((math.cos(a)*.0065, math.sin(a)*.0065, i*L/9), (.0052, .0052, .0095), (math.degrees(-math.sin(a)*.4), math.degrees(math.cos(a)*.4), 0), m, 1, 0, smooth=80); 
            if i % 2 == 0: tube([(0, 0, i*L/9), (math.cos(i)*.02, math.sin(i)*.02, i*L/9+.07)], [.0009, .0003], m, 4, n=2)
    return group_xf(g.o, M)
def canister(r=.15, h=.34, m='white', acc='orange', gl='amber', open_=True):
    lathe([(0, .0), (r*.9, 0), (r, .015), (r, .05), (r*.93, .06), (r*.93, h-.06), (r, h-.05), (r, h-.01), (r*.96, h), (r*.86, h), (r*.86, h-.05), (0, h-.05)] if open_ else [(0, 0), (r*.9, 0), (r, .015), (r, .05), (r*.93, .06), (r*.93, h-.06), (r, h-.05), (r, h-.01), (r*.9, h+.01), (0, h+.01)], 32, m=m, b=.002)
    for i in range(8): a = i*.7854; box((.045, .020, h-.10), (math.cos(a)*r*.94, math.sin(a)*r*.94, h/2), (0, 0, math.degrees(a)+90), acc if i % 2 else 'graphite', b=.006)
    lathe([(r*.92, h*.5-.006), (r*.955, h*.5-.006), (r*.955, h*.5+.006), (r*.92, h*.5+.006)], 32, m=gl)
def grain():
    canister(.16, .32); grains('grain')(.14, .28)
    for i in range(7):
        x = .24+i*.012; y = -.10+i*.02; tube([(x-.05, y-.22, .012+.004*i), (x, y-.05, .016+.004*i), (x+.02, y+.09, .02+.004*i)], .0022, 'grain', 6); ear(TRS((x+.02, y+.09, .02+.004*i), (-88, 0, -8+R.uniform(-9, 9))))
    lathe([(0, .012), (.03, .009), (.075, .002), (.09, 0)], 20, (-.17, -.17, 0), m='grain', wob=.25)
    for _ in range(90): a = R.uniform(0, 6.28); q = .12*math.sqrt(R.random()); ico((-.17+math.cos(a)*q, -.17+math.sin(a)*q, .004+.011*max(0, 1-q/.08)), (.0085, .005, .005), [R.uniform(0, 360) for _ in range(3)], 'grain', 1, 0)
def herbplant(M, n=9, h=.3, fl='#b06fc0'):
    fm = mat('petal'+fl, 'noise', fl, '#6d3b86', 10, (.5, .7), bump=.1, dirt_amt=.1); st = 'leaf'
    with track() as g:
        for i in range(n):
            a = i*2.4; b = R.uniform(.25, .6); H = h*R.uniform(.7, 1.1); top = Vector((math.cos(a)*b*H*.7, math.sin(a)*b*H*.7, H)); tube([(0, 0, 0), top*.45+Vector((0, 0, .02)), top], [.0045, .0035, .002], st, 6, n=4)
            for k in range(6):
                t = .22+k*.13; p = top*t+Vector((0, 0, .02*math.sin(t*3))); leaf(p, math.degrees(a)+k*137, .075*(1.15-t*.55), .034*(1.15-t*.5), pitch=28)
            if i % 2 == 0:
                for k in range(16): f = k/16; q = top+Vector((math.cos(k*2.4)*.011*(1-f), math.sin(k*2.4)*.011*(1-f), f*.055)); ico(q, (.0062*(1.1-f*.5),)*3, m=fm, sub=1, disp=0, smooth=80)
    return group_xf(g.o, M)
def medicinal_herbs():
    for i in range(3): herbplant(TRS((-.05+.05*i, -.18, .035+.012*(i == 1)), (-84+3*i, 0, R.uniform(-9, 9))), 6, .36)
    for i in range(3): tube([(math.cos(t*.5236)*(.055), -.12+.011*i, .045+math.sin(t*.5236)*.032) for t in range(12)], .0055, 'rope', 6, closed=True, n=2)
def stone(): pile(17, .30, .115, 'stone', .7, 7, rough=.06)
def coal(): pile(38, .27, .066, 'coal', .72, 8, 3, rough=.05)
def sulfur():
    pile(26, .24, .062, 'sulfur', .7, 6, rough=.08)
    for i in range(26): a = R.uniform(0, 6.28); q = .2*math.sqrt(R.random()); crystal((math.cos(a)*q, math.sin(a)*q, .15*(1-q/.24)+.05), R.uniform(.035, .06), .011, 'sulfur', (R.uniform(-45, 45), R.uniform(-45, 45), 0))
def crystal(p, L, r, m, rot=(0, 0, 0), seg=6): lathe([(r*.8, -L*.4), (r, 0), (r*.92, L*.62), (0, L)], seg, p, rot, m, b=r*.06, smooth=10)
def saltpeter():
    pile(20, .23, .065, 'saltpeter', .7, 5, rough=.1)
    for i in range(80): a = R.uniform(0, 6.28); q = .22*math.sqrt(R.random()); crystal((math.cos(a)*q, math.sin(a)*q, .15*(1-q/.24)+.045), R.uniform(.03, .06), R.uniform(.003, .006), 'saltpeter', (R.uniform(-60, 60), R.uniform(-60, 60), 0))
def oremat(k, vein, vein2, metal=.9, rock=('#6f665c', '#3c362f'), th=(.52, .6), ro=.35):
    def f(N, c, col, r, me, h):
        n = N.noise(c['lp'], 7, 10, .68, 1.6); v = N.ramp(n, *th); cc = N.mix(N.noise(c['lp'], 60, 5), srgb(vein), srgb(vein2)); return N.mix(v, col, cc), N.mixf(v, r, ro), N.mul(v, metal), N.add(h, N.mul(v, .6))
    return mat('ore_'+k, 'stone', *rock, scale=5, rough=(.8, .95), bump=.7, bdist=.012, edge='#a39a8c', edge_amt=.35, extra=f)
ORE = {'iron': dict(vein='#9b4a26', vein2='#6e6a68', metal=.55, rock=('#6b5a50', '#3b2d27'), ro=.5), 'copper': dict(vein='#d07f4c', vein2='#3f9079', metal=.6, rock=('#76706a', '#443f3a'), ro=.4), 'aluminum': dict(vein='#d9dde0', vein2='#b8a79a', metal=.85, rock=('#a6694a', '#6d3b28'), th=(.56, .63), ro=.35)}
def ore(k): return oremat(k, **ORE[k])
def crust(m, r0, k, sink=.62, spread=.95):          # half-sunk bubbles lying on the surface
    def f(p, n):
        t = Vector(n).orthogonal().normalized(); b = Vector(n).cross(t)
        for i in range(k): a = i*2.4; q = r0*.62*math.sqrt(i); s_ = r0*R.uniform(.8, 1.2)*(1-.045*i); ico(Vector(p)+(t*math.cos(a)+b*math.sin(a))*q*spread-Vector(n)*s_*sink, s_, (0, 0, 0), m, 2, .06, 1.2, smooth=60)
    return f
def haem(): return mat('haematite', 'noise', '#3a3234', '#1a1517', 9, (.22, .42), metal=.85, bump=.25, bdist=.004, edge='#7d6f70', edge_amt=.5)
def silver(): return mat('silverore', 'noise', '#dfe4e8', '#aab2ba', 7, (.18, .34), metal=.95, bump=.15, bdist=.003, edge='#ffffff', edge_amt=.6)
def malach(): return mat('malachite', 'noise', '#2fae8a', '#12604f', 8, (.45, .75), bump=.6, bdist=.008, edge='#8fe0c4', edge_amt=.6)
def iron(): pile(17, .27, .10, ore('iron'), .6, 8, rough=.05, sq=(1.15, 1, .42)); stud(haem(), crust(haem(), .016, 9), 20, .27)
def copper():
    pile(18, .27, .09, 'darkstone', .7, 7, rough=.06); stud(malach(), lambda p, n: ico(Vector(p)-Vector(n)*.008, (R.uniform(.034, .055), R.uniform(.030, .050), .020), lie(n), malach(), 3, .22, 3.4, rough=.12, smooth=60), 16, .27)
    def twig(p, n):
        for k in range(4): d = (n+Vector([R.uniform(-.7, .7) for _ in range(3)])).normalized(); a = Vector(p); b = a+d*R.uniform(.03, .055); c = b+(d+Vector([R.uniform(-.6, .6) for _ in range(3)])).normalized()*.03; tube([a-d*.012, (a+b)/2, b, c], [.010, .008, .006, .002], 'copper', 6, n=3)
    stud('copper', twig, 15, .27)
def aluminum():
    pile(17, .27, .09, 'sandpale', .7, 5, rough=.07)
    def cubes(p, n):
        for k in range(4): s_ = R.uniform(.018, .046); box((s_, s_, s_*R.uniform(.8, 1.3)), Vector(p)+Vector([R.uniform(-.03, .03), R.uniform(-.03, .03), R.uniform(-.01, .006)])-Vector(n)*s_*.25, (R.uniform(-28, 28), R.uniform(-28, 28), R.uniform(0, 90)), silver(), b=s_*.05)
    stud(silver(), cubes, 18, .27)
def barrel(loc=(0, 0, 0), m='paint_mustard', r=.29, h=.88, rot=(0, 0, 0), open_=None):
    with track() as g:
        p = [(0, .012), (r*.95, .012), (r*.97, 0), (r*1.02, .006), (r, .022)]
        for z in (.33, .66): p += [(r, h*z-.03), (r*1.035, h*z-.012), (r*1.035, h*z+.012), (r, h*z+.03)]
        p += [(r, h-.022), (r*1.02, h-.006), (r*.97, h), (r*.95, h-.014)]; p += [(r*.95, h-.1), (0, h-.1)] if open_ else [(0, h-.014)]
        lathe(p, 40, m=m, smooth=32)
        if open_: lathe([(0, h-.035), (r*.94, h-.035)], 40, m=open_)
        else: lathe([(.035, 0), (.035, .016), (.02, .018), (0, .018)], 10, (r*.6, 0, h-.014), m='iron_dark', b=.002); lathe([(.02, 0), (.02, .014), (0, .014)], 10, (-r*.55, .1, h-.014), m='iron_dark', b=.002)
    return group_xf(g.o, TRS(loc, rot))
def crude_oil():
    r, h = .30, .86
    lathe([(0, 0), (r*.95, 0), (r*1.05, .02), (r*1.05, .10), (r*.92, .13), (0, .13)], 32, m='graphite', b=.004); lathe([(0, h-.13), (r*.92, h-.13), (r*1.05, h-.10), (r*1.05, h-.02), (r*.95, h), (r*.3, h), (r*.3, h+.05), (0, h+.05)], 32, m='graphite', b=.004)
    cyl(r*.86, h-.26, (0, 0, h/2), m='oil', seg=36, b=0)
    for i in range(6): a = i*1.0472; box((.05, .035, h-.20), (math.cos(a)*r*.96, math.sin(a)*r*.96, h/2), (0, 0, math.degrees(a)+90), 'orange', b=.008); box((.012, .012, h*.4), (math.cos(a)*r*1.02, math.sin(a)*r*1.02, h/2), (0, 0, math.degrees(a)+90), 'amber', b=.002)
    lathe([(r*.86, h*.5-.02), (r*.93, h*.5-.02), (r*.93, h*.5+.02), (r*.86, h*.5+.02)], 36, m='graphite', b=.003); tube([(0, 0, h+.03), (0, -.10, h+.06), (0, -.26, h+.02), (0, -.35, h-.08)], .022, 'copper', 12)
    lathe([(0, .005), (.12, .004), (.17, 0)], 30, (.05, -.42, 0), m='oil', wob=.25)
def ingotish(M, m='iron'): 
    return box((.40, .24, .014), m=m, b=.004, jit=.0015, M=M)
def iron_plate():
    for i in range(7): ingotish(TRS((R.uniform(-.012, .012), R.uniform(-.012, .012), .007+i*.0155), (0, 0, R.uniform(-4, 4))), 'iron' if i % 3 else 'iron_dark')
    M = TRS((.02, -.15, .078), (58, 0, 5)); ingotish(M)
    for x in (-.17, .17):
        for y in (-.09, .09): cyl(.011, .004, (x, y, .1085), m='rubber', seg=14, b=.001)
def fabric():
    for i, (m, z) in enumerate((('fabric', .075), ('fabric_blue', .075), ('fabric_red', .20))):
        x = (-.075, .075, .0)[i]
        with track() as g:
            sheet(lambda u, v: (math.cos(u*6.2832*3.4)*(.018+.040*u), (v-.5)*.50, math.sin(u*6.2832*3.4)*(.018+.040*u)), 110, 12, .0055, m); cyl(.014, .62, rot=(90, 0, 0), m='alu', seg=14)
            for s in (1, -1): lathe([(0, 0), (.072, 0), (.075, .004), (.072, .014), (.03, .018), (0, .018)], 8, (0, s*.262, 0), (s*-90, 0, 0), 'graphite', b=.002, smooth=20); lathe([(.034, .013), (.046, .013), (.046, .0185), (.034, .0185)], 24, (0, s*.262, 0), (s*-90, 0, 0), 'cyan')
        group_xf(g.o, TRS((x, 0, z)))
    for i in range(4): pillow((.25-.01*i, .30, .024), (.30, 0, .013+i*.022), (0, 0, R.uniform(-3, 3)), ('fabric', 'fabric_ochre', 'fabric', 'fabric_blue')[i], n=6, wr=.03, sub=4)
def powderheap(r, z): 
    lathe([(0, z+.05), (r*.35, z+.036), (r*.75, z+.008), (r, z-.004)], 36, m='powder', wob=.08)
def keg(loc, r=.13, h=.33, rot=(0, 0, 0)):
    with track() as g:
        n = 16
        for i in range(n):
            a0 = 6.2832*i/n
            def f(u, v, a0=a0): a = a0+u*6.2832/n*.965; q = r*(1+.16*math.sin(v*3.1416)); return (math.cos(a)*q, math.sin(a)*q, v*h)
            sheet(f, 3, 8, .012, 'wood_dark', smooth=40)
        for z in (.08, .27, .73, .92): q = r*(1+.16*math.sin(z*3.1416))+.0035; lathe([(q, -.011), (q+.002, -.010), (q+.002, .010), (q, .011)], 32, (0, 0, h*z), m='iron_dark')
        cyl(r*.93, .012, (0, 0, .02), m='wood', seg=32); cyl(r*.93, .012, (0, 0, h-.02), m='wood', seg=32); cyl(.016, .02, (0, 0, h-.01), m='bone', seg=12)
    return group_xf(g.o, TRS(loc, rot))
def gunpowder():
    canister(.15, .36, 'graphite', 'crimson', 'redglow', False); lathe([(.05, 0), (.06, .01), (.06, .03), (.045, .04), (0, .04)], 8, (0, 0, .37), m='iron', b=.003, smooth=20)
    with track() as g: canister(.10, .16, 'graphite', 'crimson', 'redglow'); powderheap(.086, .125)
    group_xf(g.o, TRS((.30, -.05, 0))); lathe([(0, .03), (.04, .02), (.09, .003), (.11, 0)], 28, (.10, -.25, 0), m='powder', wob=.15)
def fuel():
    # twin plasma-fuel cells in a carry frame
    for x in (-.12, .12):
        lathe([(0, .02), (.085, .02), (.10, .035), (.10, .09), (.085, .10), (0, .10)], 24, (x, 0, 0), m='graphite', b=.003); lathe([(0, .36), (.085, .36), (.10, .37), (.10, .42), (.08, .445), (.035, .45), (.035, .48), (0, .48)], 24, (x, 0, 0), m='graphite', b=.003); cyl(.080, .27, (x, 0, .23), m='plasma', seg=28, b=0)
        for i in range(6): a = i*1.0472; box((.022, .014, .29), (x+math.cos(a)*.087, math.sin(a)*.087, .23), (0, 0, math.degrees(a)+90), 'iron_dark', b=.004)
        plateY(.11, .10, .012, (x, -.098, .23), m='crimson', c=.02)
    box((.50, .24, .03), (0, 0, .015), m='graphite', b=.008)
    for s in (1, -1): beam((s*.245, 0, .02), (s*.245, 0, .52), .05, .025, 'crimson', b=.006)
    tube([(-.245, 0, .50), (-.22, 0, .55), (.22, 0, .55), (.245, 0, .50)], .016, 'rubber', 12)

# ---------------- world nodes
def ground(r=1.0, m='earth'): lathe([(0, .05), (r*.7, .04), (r*1.3, .015), (r*1.6, -.03)], 40, m=m, wob=.15)
def lie(n): return [math.degrees(q) for q in Vector(n).to_track_quat('Z', 'Y').to_euler()]
def rubble(m, r=1.0, n=16):
    for i in range(n): a = R.uniform(0, 6.28); q = r*R.uniform(.85, 1.45); k = R.uniform(.05, .13)*r; ico((math.cos(a)*q, math.sin(a)*q, k*.3), k, [R.uniform(0, 360) for _ in range(3)], m, 2, .2, 1.3, 6, smooth=30)
def outcrop(m, inner=None, n=9, r=1.0):
    for i in range(n):
        a = i*2.4; q = r*(.15+.75*i/n); k = r*(.72-.42*i/n); ico((math.cos(a)*q, math.sin(a)*q, k*.32), (k, k*.85, k*R.uniform(.8, 1.15)), (R.uniform(-15, 15), R.uniform(-15, 15), R.uniform(0, 360)), m, 4, .28, 1.2, 9, smooth=30, rough=.05)
    for i in range(16): a = R.uniform(0, 6.28); q = r*R.uniform(.85, 1.45); k = R.uniform(.05, .13)*r; ico((math.cos(a)*q, math.sin(a)*q, k*.3), k, [R.uniform(0, 360) for _ in range(3)], m, 3, .2, 1.3, 6, smooth=30)
    lathe([(0, .05), (r*.7, .04), (r*1.3, .015), (r*1.6, -.03)], 40, m='earth', wob=.15)
def stud(m, fn, n=26, r=1.0):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); sc = bpy.context.scene
    for i in range(n):
        a = R.uniform(0, 6.28); q = r*.95*math.sqrt(R.random()); hit, loc, nr, *_ = sc.ray_cast(dg, Vector((math.cos(a)*q, math.sin(a)*q, 5)), Vector((0, 0, -1)))
        if hit and loc.z > .12*r: fn(loc, nr)
def node_stone():
    """basalt: a stand of six-sided columns, broken at different heights"""
    k = .235
    for i in range(-4, 5):
        for j in range(-4, 5):
            x, y = k*(i+.5*(j % 2))*1.0, k*.866*j; q = math.hypot(x, y)
            if q > .98 or R.random() < .06*q: continue
            h = (1.35-1.05*q**1.4)*R.uniform(.72, 1.12); lean = .10; lathe([(k*.60, -.05), (k*.575, h*.5), (k*.56, h-.03), (k*.50, h), (0, h+R.uniform(-.01, .02))], 6, (x, y, 0), (math.degrees(-y*lean)+R.uniform(-2, 2), math.degrees(x*lean)+R.uniform(-2, 2), 30+R.uniform(-4, 4)), 'stone', b=.012, smooth=20, wob=.05)
    rubble('stone'); ground()
def node_iron():
    """banded ironstone: tilted red slabs with black, bubble-shaped haematite pressed out of the seams"""
    m = ore('iron'); z = .02; hm = haem()
    for i in range(8):
        w = 1.02*(1-.075*i)*R.uniform(.88, 1.08); h = R.uniform(.12, .20); a = R.uniform(0, 360); ico((.045*i-.12+R.uniform(-.05, .05), R.uniform(-.06, .06), z+h*.42), (w, w*.86, h*.95), (6+R.uniform(-3, 3), -9+R.uniform(-3, 3), a), m, 4, .16, 1.6, 10, smooth=28, rough=.04); z += h*.72
    def kidney(p, n):          # a crust of half-sunk bubbles, flattened against the rock
        t = Vector(n).orthogonal().normalized(); b = Vector(n).cross(t)
        for k in range(9): a = k*2.4; q = .027*math.sqrt(k); s_ = R.uniform(.040, .062)*(1-.045*k); ico(Vector(p)+t*math.cos(a)*q*1.2+b*math.sin(a)*q*1.2-Vector(n)*s_*.65, s_, (0, 0, 0), hm, 2, .06, 1.2, smooth=60)
    stud(hm, kidney, 20); rubble(m); ground()
def node_copper():
    """dark rock crusted with green malachite, with branching native copper"""
    outcrop('darkstone', n=7); gr = malach()
    stud(gr, lambda p, n: ico(Vector(p)-Vector(n)*.030, (R.uniform(.12, .20), R.uniform(.11, .18), R.uniform(.055, .080)), lie(n), gr, 3, .22, 3.4, rough=.12, smooth=60), 30)
    def branch(p, n):
        for k in range(4): d = (n+Vector([R.uniform(-.7, .7) for _ in range(3)])).normalized(); a = Vector(p); b = a+d*R.uniform(.10, .19); c = b+(d+Vector([R.uniform(-.6, .6) for _ in range(3)])).normalized()*.10; tube([a-d*.03, (a+b)/2, b, c], [.032, .026, .020, .006], 'copper', 6, n=3)
    stud('copper', branch, 18)
def node_aluminum():
    """pale rock split open by bright silver cubes"""
    outcrop('sandpale', n=7); al = silver()
    def cubes(p, n):
        for k in range(5): s_ = R.uniform(.055, .17)*(1 if k else 1.35); q = Vector(p)+Vector([R.uniform(-.10, .10), R.uniform(-.10, .10), R.uniform(-.04, .02)])-Vector(n)*s_*.25; box((s_, s_, s_*R.uniform(.8, 1.3)), q, (R.uniform(-28, 28), R.uniform(-28, 28), R.uniform(0, 90)), al, b=s_*.05)
    stud(al, cubes, 24)
def node_coal(): 
    outcrop('darkstone', n=6); stud('coal', lambda p, n: ico(p, (R.uniform(.12, .24),)*2+(.13,), [R.uniform(-30, 30), R.uniform(-30, 30), R.uniform(0, 360)], 'coal', 4, .2, 1.5, 9, smooth=26, rough=.05), 46)
def cluster(m, r0, L0):
    def f(p, n):
        for k in range(7): d = (n+Vector([R.uniform(-.55, .55) for _ in range(3)])).normalized(); L = L0*R.uniform(.5, 1.2); M = Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); lathe([(r0*.8, -L*.3), (r0, 0), (r0*.9, L*.65), (0, L)], 6, m=m, M=M, b=r0*.05, smooth=10)
    return f
def node_sulfur(): outcrop('darkstone', n=7); stud('sulfur', cluster('sulfur', .035, .17), 34); stud('sulfur', lambda p, n: ico(p, (.16, .13, .06), (0, 0, R.uniform(0, 360)), 'sulfur', 4, .4, 2, rough=.1), 14)
def node_saltpeter(): outcrop('sandstone', n=7); stud('saltpeter', cluster('saltpeter', .016, .15), 46); stud('saltpeter', lambda p, n: ico(p, (.19, .15, .05), (0, 0, R.uniform(0, 360)), 'saltpeter', 4, .4, 2, rough=.1), 16)
def node_crude_oil():
    lathe([(0, .02), (.75, .02), (.9, .03)], 56, m='oil', wob=.12); lathe([(.78, .0), (.88, .06), (1.05, .10), (1.35, .04), (1.6, -.03)], 56, m='soil', wob=.12)
    for i in range(18): a = i*.349+R.uniform(-.1, .1); q = R.uniform(.95, 1.35); k = R.uniform(.08, .22); ico((math.cos(a)*q, math.sin(a)*q, k*.35), k, [R.uniform(0, 360) for _ in range(3)], 'darkstone', 4, .2, 1.3, 7, smooth=30, rough=.04)
    for i in range(7): a = i*2.4; q = R.uniform(.05, .6); k = R.uniform(.05, .13); lathe([(k*math.cos(t*.26), k*.75*math.sin(t*.26)) for t in range(7)], 20, (math.cos(a)*q, math.sin(a)*q, .02), m='oil', smooth=80)
def node_plant_fiber():
    fb = mat('fiberleaf', 'grain', '#9aa24e', '#586327', 4, (.6, .8), bump=.4, bdist=.002, isl=.3)
    for i in range(64):
        a = i*2.4; t = i/64; L = R.uniform(.75, 1.1)*(1.1-.35*t); sp = .75*(1-t)+.12
        sheet(lambda u, v: (math.cos(a)*(sp*L*(u**1.3)+.04)-math.sin(a)*(v-.5)*.05*(1-u**2.5), math.sin(a)*(sp*L*(u**1.3)+.04)+math.cos(a)*(v-.5)*.05*(1-u**2.5), L*(u-.55*sp*u**2.6)+abs(v-.5)*.02), 9, 2, .003, fb)
    for i in range(5): a = i*1.3; tube([(0, 0, .1), (math.cos(a)*.1, math.sin(a)*.1, .8), (math.cos(a)*.2, math.sin(a)*.2, 1.35)], [.011, .009, .005], 'leaf_dry', 7); ear(TRS((math.cos(a)*.2, math.sin(a)*.2, 1.33), (0, 0, 0), 2.6), 'thatch')
    lathe([(0, .05), (.15, .035), (.35, -.02)], 24, m='earth', wob=.15)
def node_medicinal_herbs():
    for i in range(6): a = i*1.047; herbplant(TRS((math.cos(a)*.17*(i > 0), math.sin(a)*.17*(i > 0), .02), (0, 0, i*50)), 9, .36)
    lathe([(0, .04), (.2, .03), (.42, -.02)], 28, m='soil', wob=.15); 
    for i in range(5): a = i*1.3+.4; ico((math.cos(a)*.3, math.sin(a)*.3, .015), .045, m='stone', sub=3, facet=5, smooth=30)
def node_tree():
    # wind-bent desert acacia
    def br(p, d, L, r, dep):
        n = 4; pts = [Vector(p)]; dd = Vector(d)
        for i in range(n): dd = (dd+Vector((R.uniform(-.22, .22), R.uniform(-.22, .22), R.uniform(-.05, .16)))).normalized(); pts.append(pts[-1]+dd*L/n)
        tube(pts, [r, r*.62], 'bark', max(6, 16-dep*3), n=4); e = pts[-1]
        if dep >= 3: tips.append((e, dd)); return
        k = 3 if dep < 2 else 2+(R.random() < .5); a0 = R.uniform(0, 6.28)
        for i in range(k): a = a0+6.2832*i/k; u = dd.orthogonal().normalized(); w = dd.cross(u); br(e, (dd*.62+(u*math.cos(a)+w*math.sin(a))*.72+Vector((0, 0, .12))).normalized(), L*R.uniform(.6, .78), r*.6, dep+1)
    tips = []; br((0, 0, 0), (.12, 0, 1), 1.9, .2, 0)
    for i in range(6): a = i*1.05; tube([(math.cos(a)*.08, math.sin(a)*.08, .32), (math.cos(a)*.24, math.sin(a)*.24, .08), (math.cos(a)*.5, math.sin(a)*.5, -.05)], [.13, .09, .03], 'bark', 10)
    vs, fs = [], []
    for e, d in tips:
        for _ in range(150):
            p = e+Vector((R.gauss(0, .30), R.gauss(0, .30), R.gauss(.08, .11))); a, b, L, w = R.uniform(0, 6.28), R.uniform(-.5, .7), R.uniform(.10, .17), R.uniform(.035, .055)
            t = Vector((math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b))); s = t.cross(Vector((R.uniform(-.4, .4), R.uniform(-.4, .4), 1))).normalized(); u = s.cross(t); i = len(vs)
            vs += [p, p+t*L*.45+s*w+u*w*.35, p+t*L, p+t*L*.45-s*w+u*w*.35]; fs += [(i, i+1, i+2), (i, i+2, i+3)]
    me = bpy.data.meshes.new('leaves'); me.from_pydata(vs, [], fs); link(me, 'leaves', 'leaf'); lathe([(0, .06), (.5, .04), (.95, -.03)], 32, m='earth', wob=.15)

RES = {k: (globals()[k], 1024, dict(k=.4, gz=0)) for k in 'wood plant_fiber leather bone meat grain medicinal_herbs stone coal sulfur saltpeter iron copper aluminum crude_oil iron_plate fabric gunpowder fuel'.split()}
NODES = {k: (globals()[k], 2048, dict(gz=0)) for k in 'node_stone node_iron node_copper node_aluminum node_coal node_sulfur node_saltpeter node_crude_oil node_plant_fiber node_medicinal_herbs node_tree'.split()}
if __name__ == '__main__': run(RES, 'materials'); run(NODES, 'resource_nodes')
