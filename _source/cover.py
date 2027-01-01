"""Cover system (section 6). Heavy: sandbags, ruined wall, scrap barricade. Light: fence, bush, crates."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pmcore import *
from resources import barrel, leaf
def barrier():
    # deployable heavy barrier, 2.4 m, armour both sides, emitter line on top
    box((2.36, .30, .98), (0, 0, .52), m='graphite', b=.03, taper=(1, .62))
    for i in range(3):
        x = -.79+i*.79
        for s in (1, -1): plateY(.74, .50, .07, (x, s*.175, .34), (s*4, 0, 0), 'white', c=.10); plateY(.74, .28, .06, (x, s*.135, .80), (s*8, 0, 0), 'blue' if i == 1 else 'white', c=.07); vent(.26, .10, (x, s*.215, .30), (0, 0, 0 if s < 0 else 180), 4); box((.40, .02, .022), (x, s*.182, .615), m='cyan', b=.004)
    for x in (-1.17, -.395, .395, 1.17):
        extrude([(-.34, 0), (.34, 0), (.30, .10), (.17, .20), (.13, 1.06), (-.13, 1.06), (-.17, .20), (-.30, .10)], .09, (x, 0, 0), (0, 0, 90), 'graphite', b=.014); box((.095, .16, .03), (x, 0, 1.065), m='orange', b=.006)
        for s in (1, -1): cyl(.03, .05, (x, s*.27, .10), m='iron', seg=6)
    box((2.3, .05, .03), (0, 0, 1.03), m='cyan', b=.006)
def sandbags(L=2.4, rows=6, M=None, curve=.18):
    with track() as g:
        n = round(L/.48)
        for r in range(rows):
            for ln in range(2 if r < 2 else 1):
                for i in range(n+(r % 2)):
                    x = (i-(n-1+(r % 2))/2)*L/n; pillow((.53, .31, .185), (x, (ln-.5)*.29*(r < 2)+curve*(x/L*2)**2+R.uniform(-.015, .015), .075+r*.142), (R.uniform(-4, 4), R.uniform(-3, 3), R.uniform(-5, 5)+math.degrees(curve*4*x/L**2*2)*.5), 'burlap', sub=3, wr=.05)
    if M: group_xf(g.o, M)
def ruined_wall():
    # broken composite wall panel: concrete core, armour skin, dead conduit
    def top(x): return 1.28-.30*abs(mnoise.noise(Vector((x*2.1, 3.3, 0))))-.62*max(0, x-.25)
    xs = [-1.2+i*.12 for i in range(21)]
    extrude([(x, 0) for x in (-1.2, 1.2)]+[(x, max(.2, top(x)+R.uniform(-.05, .05))) for x in xs[::-1]], .26, m='concrete', b=.012)
    for s in (1, -1):
        for i in range(4):
            x0 = -1.17+i*.59; h0 = min(top(x0), top(x0+.5))-.12
            if (s, i) in ((1, 2), (-1, 3)): continue
            plateY(.55, max(.25, h0*.62), .05, (x0+.275, s*.15, h0*.31+.06), (R.uniform(-3, 3), R.uniform(-2, 2), 0), 'white' if i != 1 else 'orange', c=.07); 
            if h0 > .75: plateY(.55, h0*.28, .05, (x0+.275, s*.15, h0*.80+.04), (R.uniform(-6, 6), R.uniform(-3, 3), 0), 'graphite', c=.06)
        glow((-1.15, s*.18, .06), (-.1, s*.18, .06), .03, 'amber')
    for i in range(9): x = -1.05+i*.25; z = top(x); tube([(x, 0, z-.1), (x+.01, .01, z+.12), (x+R.uniform(-.12, .12), R.uniform(-.1, .1), z+R.uniform(.2, .38))], .009, 'rusty', 7)
    cable((.55, -.16, .7), (1.15, -.35, .02), .1); cable((.5, -.15, .6), (.95, -.5, .015), .06, .010, 'copper')
    for i in range(22): k = R.uniform(.04, .14); ico((R.uniform(-1.1, 1.5), R.choice((-1, 1))*R.uniform(.28, .62), k*.35), k, [R.uniform(0, 360) for _ in range(3)], 'concrete', 3, .15, 1.2, 8, smooth=30)
    plateY(.55, .5, .05, (.85, -.52, .06), (84, 8, 20), 'white', c=.07)
def scrap_barricade():
    for i in range(3):
        x = -.85+i*.85
        for s in (1, -1): beam((x, s*.42, 0), (x, -s*.06, 1.2), .09, .09, 'graphite')
    beam((-1.25, -.02, 1.0), (1.25, -.02, 1.03), .1, .08, 'graphite')
    glow((-1.2, -.07, 1.0), (1.2, -.07, 1.03), .02, 'redglow')
    for i, (m, w) in enumerate((('rusty', .62), ('paint_blue', .56), ('white', .66), ('orange', .5))):
        x = -.92+i*.61; cr = i % 2 == 0
        with track() as g: sheet(lambda u, v: ((u-.5)*w, .016*math.sin(u*w*85) if cr else .01*math.sin(v*5+i), v*(1.12+.07*i)), 44 if cr else 8, 6, .005, m)
        group_xf(g.o, TRS((x, -.13, .02), (-20, R.uniform(-6, 6), 0))); 
    for k in range(9): rod((-1.1+k*.27, -.05, 1.02), (-1.1+k*.27+R.uniform(-.08, .08), -.42, 1.36+R.uniform(-.1, .1)), .014, 'rusty', r2=.004, seg=8)
    with track() as g:
        lathe([(.17, -.10), (.27, -.105), (.315, -.07), (.33, -.03), (.33, .03), (.315, .07), (.27, .105), (.17, .10), (.2, .06), (.2, -.06), (.17, -.10)], 36, m='rubber'); [box((.03, .10, .012), (.331*math.cos(a), .331*math.sin(a), 0), (90, 0, math.degrees(a)+90), 'rubber', b=.004) for a in [i*.2618 for i in range(24)]]
    group_xf(g.o, TRS((.78, -.52, .30), (72, 0, 14))); sandbags(1.45, 2, TRS((-.45, -.62, 0)), .05)
def fence():
    # light perimeter fence: slim pylons, mesh, two projected lines
    for i in range(4):
        x = -1.2+i*.8; extrude([(-.12, 0), (.12, 0), (.09, .08), (.045, .14), (.035, 1.22), (-.035, 1.22), (-.045, .14), (-.09, .08)], .07, (x, 0, 0), (0, 0, 90), 'white', b=.010); box((.08, .09, .07), (x, 0, 1.24), m='graphite', b=.012); cyl(.022, .05, (x, 0, 1.29), m='amber', seg=16)
        for z in (.55, .95): box((.085, .10, .10), (x, 0, z), m='graphite', b=.012)
    for i in range(3):
        x = -.8+i*.8
        for z in (.55, .95): cyl(.008, .72, (x, 0, z), (0, 90, 0), 'amber', seg=10, b=0)
        for z in (.16, .46): beam((x-.36, 0, z), (x+.36, 0, z), .03, .03, 'graphite', b=.006)
        for k in range(12): rod((x-.36+k*.06, 0, .16), (x-.30+k*.06, 0, .46), .0055, 'iron', seg=6, b=0); rod((x-.30+k*.06, 0, .16), (x-.36+k*.06, 0, .46), .0055, 'iron', seg=6, b=0)
def bush():
    vs, fs = [], []; tips = []
    for i in range(26):
        a = i*2.4; e = Vector((math.cos(a)*R.uniform(.2, .62), math.sin(a)*R.uniform(.2, .5), R.uniform(.4, .98))); tube([(math.cos(a)*.05, math.sin(a)*.05, 0), e*.5+Vector((0, 0, .12)), e], [.018, .012, .005], 'bark', 6, n=4); tips += [e, e*.72+Vector((0, 0, .06)), e*.88]
    for e in tips:
        for _ in range(40):
            g_ = lambda s_: max(-1.5, min(1.5, R.gauss(0, 1)))*s_; p = e+Vector((g_(.105), g_(.105), g_(.09))); p.z = max(.04, p.z); a, b, L, w = R.uniform(0, 6.28), R.uniform(-.4, .8), R.uniform(.055, .095), R.uniform(.014, .021)
            t = (Vector((math.cos(a)*math.cos(b), math.sin(a)*math.cos(b), math.sin(b)))+(p-Vector((0, 0, .35))).normalized()*.9).normalized(); s = t.cross(Vector((R.uniform(-.4, .4), R.uniform(-.4, .4), 1))).normalized(); u = s.cross(t); i = len(vs)      # leaves reach outwards, for the light
            vs += [p, p+t*L*.28+s*w*.9+u*w*.35, p+t*L*.62+s*w*.75+u*w*.25, p+t*L-u*w*.5, p+t*L*.62-s*w*.75+u*w*.25, p+t*L*.28-s*w*.9+u*w*.35]; fs += [(i, i+1, i+2, i+3), (i, i+3, i+4, i+5)]
    me = bpy.data.meshes.new('leaves'); me.from_pydata(vs, [], fs); link(me, 'leaves', 'leaf_dry'); lathe([(0, .05), (.35, .03), (.7, -.02)], 28, m='earth', wob=.2)
def crate(M, s=(.9, .6, .6), m='wood', fr='wood_dark'):
    x, y, z = s; t = .022
    with track() as g:
        for a in (1, -1):
            n = round(z/.15)
            for i in range(n):
                h = z/n; box((x-.02, t, h-.006), (0, a*(y/2-t/2-.012), h*(i+.5)), m=m, b=.004, jit=.0015); box((t, y-.05, h-.006), (a*(x/2-t/2-.012), 0, h*(i+.5)), m=m, b=.004, jit=.0015)
            for b in (1, -1): box((.07, .07, z+.01), (a*(x/2-.033), b*(y/2-.033), z/2), m=fr, b=.006); box((x, .03, .07), (0, a*(y/2-.008), .035 if b < 0 else z-.035), m=fr, b=.005); box((.03, y, .07), (a*(x/2-.008), 0, .035 if b < 0 else z-.035), m=fr, b=.005)
            beam((-x/2+.07, a*(y/2-.008), .07), (x/2-.07, a*(y/2-.008), z-.07), .022, .065, fr, b=.004)
        n = round(y/.15)
        for i in range(n): box((x+.01, y/n-.006, t), (0, (i+.5)*y/n-y/2, z+.004), m=m, b=.004, jit=.0015)
        for a in (1, -1): box((.075, y+.01, .02), (a*(x/2-.09), 0, z+.022), m=fr, b=.004)
        rivets([(a*(x/2-.033), -y/2-.024*0-.0005, h) for a in (1, -1) for h in (.035, z-.035)], .008, 'iron_dark')
    return group_xf(g.o, M)
def crates():
    cargo(TRS((-.45, 0, 0), (0, 0, 4)), (1.0, .7, .62)); cargo(TRS((.62, .05, 0), (0, 0, -7)), (.9, .66, .58), 'graphite', 'orange', 'amber'); cargo(TRS((-.15, .03, .63), (0, 0, 12)), (.74, .52, .46), 'white', 'orange', 'amber')
    with track() as g: lathe([(0, 0), (.26, 0), (.30, .03), (.30, .14), (.26, .18), (.26, .70), (.30, .74), (.30, .85), (.26, .88), (0, .88)], 28, m='blue', b=.004); lathe([(.25, .42), (.275, .42), (.275, .46), (.25, .46)], 28, m='cyan'); [box((.05, .03, .5), (math.cos(a)*.27, math.sin(a)*.27, .44), (0, 0, math.degrees(a)+90), 'graphite', b=.006) for a in [i*1.0472 for i in range(6)]]
    group_xf(g.o, TRS((1.42, -.04, 0)))
COVER = {'heavy_barrier': (barrier, 2048), 'heavy_sandbags': (sandbags, 2048), 'heavy_ruined_wall': (ruined_wall, 2048), 'heavy_scrap_barricade': (scrap_barricade, 2048), 'light_fence': (fence, 2048), 'light_bush': (bush, 2048, dict(gz=0)), 'light_crates': (crates, 2048)}
if __name__ == '__main__': run(COVER, 'cover')
