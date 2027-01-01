"""Recipes of section 46: weapons, gear, consumables. The weapons themselves are in weapons.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pmcore import *
import scrap

def wrap(x0, x1, r, m='leather_dark', n=None, rr=None, z=0):
    n = n or int((x1-x0)/(.012)); rr = rr or .0075
    pts = [Vector((x0+(x1-x0)*i/(n*12), math.cos(6.2832*i/12)*r, z+math.sin(6.2832*i/12)*r)) for i in range(n*12+1)]
    return tube(pts, rr, m, 6, raw=True)

def rebar(p, q, r=.006):
    p, q = Vector(p), Vector(q); n = int((q-p).length/(r*2.6)); d = (q-p).normalized(); rod(p, q, r, 's_rust', seg=8, b=0); [rod(p+(q-p)*(i+.5)/n-d*r*.35, p+(q-p)*(i+.5)/n+d*r*.35, r*1.22, 's_rust', seg=8, b=0) for i in range(n)]
def rags(x0, x1, r, z=0): wrap(x0, x1, r, 's_rag', rr=.0062, z=z); wrap(x0+(x1-x0)*.6, x0+(x1-x0)*.8, r+.003, 'leather_dark', rr=.006, z=z)
def ammunition():
    # open composite ammo case with tipped slugs in foam rows
    w, d, h = .28, .17, .13
    box((w, d, h), (0, 0, h/2), m='graphite', b=.012, seg=3); box((w-.03, d-.03, .004), (0, 0, h+.0005), m='black', b=.001)
    for s in (1, -1): plateY(w*.8, h*.62, .010, (0, s*d/2, h*.46), m='orange', c=.02, b=.003); glow((-w*.28, s*(d/2+.0055), h*.46), (w*.28, s*(d/2+.0055), h*.46), .007, 'cyan', .003); tube([(s*w/2, -.045, .08), (s*(w/2+.03), -.04, .08), (s*(w/2+.03), .04, .08), (s*w/2, .045, .08)], .007, 'rubber', 8)
    M = Matrix.Translation((0, d/2+.004, h)) @ Matrix.Rotation(math.radians(-108), 4, 'X') @ Matrix.Translation((0, -d/2, 0))
    box((w, d, .022), (0, 0, .011), m='graphite', b=.008, seg=3, M=M); box((w-.05, d-.05, .004), (0, 0, -.001), m='black', b=.002, M=M); box((w*.6, d*.5, .004), (0, 0, .023), m='orange', b=.001, M=M)
    def rnd(M, L=.078, r=.0072):
        lathe([(0, 0), (r*.8, 0), (r, .003), (r, L*.55), (r*.82, L*.60), (0, L*.60)], 10, m='copper', M=M, smooth=30); lathe([(r*.86, L*.20), (r*1.04, L*.20), (r*1.04, L*.26), (r*.86, L*.26)], 10, m='cyan', M=M); lathe([(r*.78, L*.58), (r*.78, L*.70), (r*.45, L*.92), (0, L)], 10, m='steel', M=M, smooth=40)
    for i in range(12):
        for j in range(6):
            if R.random() < .08: cyl(.0082, .003, (-.115+i*.021, -.055+j*.022, h+.002), m='rubber', seg=12); continue
            rnd(TRS((-.115+i*.021, -.055+j*.022, h-.036)))
    for p, a in (((-.17, -.13), 35), ((-.10, -.165), 75), ((.08, -.15), 12), ((.17, -.13), -40)): rnd(TRS((p[0], p[1], .0075), (90, 0, a)))

def bandage():
    # sealed injector-gel dressing: roll in a dispenser + sterile patches
    def fn(u, v): a = u*6.2832*5.5; r = .012+.024*u; return (math.cos(a)*r, math.sin(a)*r, v*.056+.006)
    sheet(fn, 130, 6, .0021, 'fabric'); sheet(lambda u, v: (-.036-.004*math.sin(u*3.1), -u*.075, v*.056+.006), 12, 5, .0021, 'fabric')
    for z in (.003, .066): lathe([(.008, 0), (.042, 0), (.044, .002), (.042, .005), (.008, .005)], 28, (0, 0, z), m='white', b=.001)
    cyl(.009, .076, (0, 0, .035), m='green', seg=16); extrude([(-.044, 0), (.0, 0), (.0, .075), (-.044, .075)], .006, (.040, .030, .0), (0, 0, -35), 'white', b=.002)
    for i, (x, y, a) in enumerate(((.075, -.045, 12), (.082, -.036, -8), (.07, .035, 40))):
        z = .003+.006*(i == 1); box((.075, .055, .004), (x, y, z), (0, 0, a), 'white', b=.0015); M = TRS((x, y, z+.0025), (0, 0, a)); box((.028, .008, .0015), m='green', b=0, M=M); box((.008, .028, .0015), m='green', b=0, M=M)
    leaf((-.055, .045, .004), 150, .05, .02); leaf((-.05, .055, .006), 100, .04, .018)

def leaf(p, yaw, L, w, m='leaf', curl=.25, pitch=0, roll=0, nu=6):
    with track() as g:
        sheet(lambda u, v: (u*L, (v-.5)*2*w*.5*(math.sin(min(1, u*1.02+.03)*3.05)**.8)*(1-.25*u), curl*L*u*(1-u)*1.6-.12*L*abs(v-.5)*0+abs(v-.5)*w*.35), nu, 2, .0009, m)
    return group_xf(g.o, TRS(p, (roll, -pitch, yaw)))

def tray(w, d):
    box((w, d, .012), (0, 0, -.006), m='graphite', b=.005); plateY(w*.92, d*.9, .004, (0, 0, .001), (90, 0, 0), 'white', c=.02, b=.0015)
    for s in (1, -1): glow((-w*.3, s*d*.47, .001), (w*.3, s*d*.47, .001), .004, 'amber', .003)
def plate(r=.115, m='alu', z=0):
    lathe([(0, z), (r*.62, z), (r*.95, z+.012), (r, z+.018), (r*.97, z+.021), (r*.60, z+.009), (0, z+.008)], 36, m=m, wob=.015)
def meat_extra(c1, c2, fat):
    def f(N, c, col, ro, me, h):
        n = N.noise(N.scale(c['lp'], (6, 26, 26)), 2.4, 9, .62, .5); marb = N.ramp(N.noise(N.scale(c['lp'], (8, 24, 24)), 3.2, 8, .7, 1.2), .56, .64)
        col = N.mix(N.ramp(n, .3, .7), srgb(c1), srgb(c2)); col = N.mix(N.mul(marb, .8), col, srgb(fat)); return col, N.mixf(marb, N.ramp(c['med'], .3, .7, .28, .5), .45), 0.0, N.add(N.mul(n, .7), N.mul(marb, .3))
    return f
def cooked_meat():
    plate()
    cm = mat('cooked', scale=8, bump=.6, bdist=.003, dirt='#1c0c05', dirt_amt=.7, extra=meat_extra('#3c190a', '#8a4520', '#b9793c'))
    ico((-.005, 0, .043), (.078, .055, .036), (0, 0, 12), cm, 5, .22, 1.6, rough=.03, smooth=70)
    tube([(.05, .01, .045), (.10, .02, .05), (.145, .028, .058)], [.012, .0085, .0095], 'bone', 12); ico((.152, .030, .064), .0125, m='bone', sub=2); ico((.150, .024, .053), .0115, m='bone', sub=2)
    for i in range(4): 
        x = -.045+i*.027; tube([(x+t*.014-.005, -.05+t*.02, .0445+.0365*math.sqrt(max(0, 1-((x)/.078)**2*.9))*math.cos((t-2.5)*.42)) for t in range(6)], .0022, 'coal', 6)
    for i in range(5): leaf((-.07+.012*i, -.055+.006*i, .02), 200+i*28, .035, .016, pitch=20)

def bread():
    def crust(N, c, col, ro, me, h):
        z = N.node('ShaderNodeSeparateXYZ', {0: c['geo'].outputs['Normal']}).outputs[2]
        n = N.noise(c['pos'], 45, 9, .65); t = N.add(N.ramp(z, -.2, 1), N.mul(N.math('SUBTRACT', n, .5), .9))
        col = N.mix(N.ramp(t, .1, .55), srgb('#d9a765'), srgb('#a5622a')); col = N.mix(N.ramp(t, .55, 1.15), col, srgb('#5e2f12'))
        fl = N.ramp(N.noise(c['pos'], 90, 8, .7), .55, .68); col = N.mix(N.mul(fl, N.ramp(z, .3, .95, 0, .55)), col, srgb('#efe3cb')); return col, N.ramp(n, .3, .7, .55, .85), 0.0, N.add(n, N.mul(fl, .3))
    cr = mat('crust', bump=.5, bdist=.004, dirt_amt=.25, extra=crust); cb = mat('crumb', 'noise', '#ecd7a8', '#c9a567', 26, (.85, .95), bump=1., bdist=.006, dirt_amt=.3)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); 
    for v in bm.verts:
        p = v.co; z = p.z*(.055 if p.z > 0 else .032); q = Vector((p.x*.135, p.y*.078*(1-.06*p.x**2), z))
        for k in range(4):
            cx = -.075+k*.05; d = (p.x*.135-cx)+p.y*.03
            if p.z > 0: q.z -= .010*math.exp(-(d/.006)**2)*max(0, 1-(p.y/.8)**2); q.z += .005*math.exp(-((d-.012)/.007)**2)*max(0, 1-(p.y/.8)**2)
        q *= 1+.05*mnoise.noise(q*18); v.co = q+Vector((0, 0, .03))
    frombm(bm, 'loaf', cr, smooth=80)
    for i in range(2):
        with track() as g:
            lathe([(0, 0), (.047, 0), (.05, .003), (.05, .013), (.047, .016), (0, .016)], 40, m=cr, wob=.05); lathe([(0, 0), (.0465, 0), (.0465, .0168), (0, .0168)], 40, m=cb, wob=.05); 
        group_xf(g.o, TRS((.165+i*.022, -.02-.01*i, .044-.012*i), (0, 68-i*22, 10)) @ Matrix.Diagonal((.85, 1.25, 1, 1)))
    tray(.44, .24)

def stew():
    lathe([(0, 0), (.05, 0), (.055, .008), (.082, .035), (.095, .07), (.098, .078), (.093, .08), (.088, .072), (.076, .04), (.045, .016), (0, .013)], 40, m='alu')
    lathe([(.0965, .050), (.1000, .052), (.1000, .058), (.0965, .060)], 40, m='amber'); lathe([(.05, 0), (.06, 0), (.06, .008), (.05, .012)], 40, m='black')
    br = mat('broth', 'noise', '#7d3f14', '#4e220a', 18, (.08, .22), bump=.25, bdist=.003, dirt_amt=.2)
    lathe([(0, .0605), (.03, .060), (.07, .0598), (.0875, .061)], 40, m=br, wob=.0); 
    ck = mat('chunk', scale=10, bump=.5, bdist=.003, dirt='#2a1206', extra=meat_extra('#4a2210', '#8f5230', '#a87444')); vg = mat('carrot', 'noise', '#d9761f', '#b4520f', 14, (.3, .5), bump=.2, bdist=.002); tb = mat('tuber', 'noise', '#e2c983', '#bd9a4c', 14, (.45, .65), bump=.3, bdist=.002)
    for i in range(22):
        a = R.uniform(0, 6.28); r = .07*math.sqrt(R.random()); k = i % 4; p = (math.cos(a)*r, math.sin(a)*r, .060+R.uniform(0, .006)); ro = [R.uniform(0, 360) for _ in range(3)]
        if k in (0, 3): ico(p, (.0145, .012, .0105), ro, ck, 3, .3, 1.8, facet=3)
        elif k == 1: cyl(.010, .007, p, (R.uniform(-30, 30), R.uniform(-30, 30), 0), vg, b=.0015, seg=14)
        else: box((.017, .015, .014), p, ro, tb, b=.004)
    for i in range(9): a = R.uniform(0, 6.28); r = R.uniform(.01, .07); leaf((math.cos(a)*r, math.sin(a)*r, .066), R.uniform(0, 360), .014, .008, nu=3)
    tube([(.045, .02, .058), (.085, .035, .088), (.13, .055, .115), (.175, .075, .135)], [.0055, .0045, .005, .007], 'steel', 10); ico((.035, .017, .056), (.024, .018, .007), (0, -20, 22), 'steel', 3, 0)

def credit():
    # Human currency, silver backed: milled coin with a harbour meridian star
    sv = mat('silver', 'brushed', '#d6d8db', '#a7abb0', 9, (.18, .38), 1., .1, .0004, edge='#ffffff', edge_metal=1., dirt='#1f1d1b', dirt_amt=.85)
    def coin():
        lathe([(0, .0010), (.0118, .0010), (.0122, .0017), (.0136, .0017), (.014, .0012), (.014, -.0012), (.0136, -.0017), (.0122, -.0017), (.0118, -.0010), (0, -.0010)], 64, m=sv, smooth=30)
        for i in range(48): M = Matrix.Rotation(6.2832*i/48, 4, 'Z'); box((.0006, .0008, .0024), (.0140, 0, 0), m=sv, b=.0001, seg=1, M=M)
        for s in (1, -1):
            st = [(math.sin(6.2832*i/16)*(.0085 if i % 4 == 0 else .0055 if i % 2 == 0 else .0024), math.cos(6.2832*i/16)*(.0085 if i % 4 == 0 else .0055 if i % 2 == 0 else .0024)) for i in range(16)]
            extrude(st, .0008, (0, 0, s*.0012), (90, 0, 0), sv, b=.0002); lathe([(.0095, -.0002), (.0101, -.0002), (.0101, .0002), (.0095, .0002)], 48, (0, 0, s*.0012), m=sv)
        lathe([(.0106, -.00115), (.0114, -.00115), (.0114, .00125), (.0106, .00125)], 48, m='cyan')
        for s in (1, -1): cyl(.0019, .0004, (0, 0, s*.0017), m='cyan', seg=16, b=0)
    P_ = [((0, 0, .0017), (0, 0, 0)), ((.003, .002, .0052), (0, 0, 20)), ((-.001, .003, .0087), (0, 0, 50)), ((.030, -.006, .0017), (0, 0, 10)), ((.022, .018, .0040), (0, 9, 30)), ((-.021, -.017, .0017), (0, 0, 70)), ((.012, -.017, .0122), (62, 0, 20))]
    for p, r in P_:
        with track() as g: coin()
        group_xf(g.o, TRS(p, r))

def fang():
    # Korrath currency, iron backed: fang-shaped pierced iron token
    out = [(-.009, .012), (-.0075, .0165), (0, .018), (.0085, .0165), (.0105, .012), (.0095, 0), (.0055, -.011), (-.002, -.020), (-.010, -.0245), (-.0055, -.0165), (-.0055, -.006)]
    ir = mat('fangiron', 'hammered', '#5b5c60', '#33343a', 14, (.35, .55), 1., .25, .0006, edge='#c0c3c8', edge_metal=1., dirt='#5a2a14', dirt_amt=.75)
    def tok():
        extrude(out, .0036, m=ir, b=.0009, seg=3); lathe([(.0022, -.0023), (.0036, -.0021), (.0036, .0021), (.0022, .0023), (.0022, -.0023)], 20, (0, 0, .0115), (90, 0, 0), 'redglow')
        for s in (1, -1):
            for k in range(3): box((.0085-.0018*k, .0006, .0011), (.0012-.0014*k, s*.0019, .003-.0045*k), (0, 24, 0), 'redglow', b=.0002)
    for p, r in [((0, 0, .0021), (90, 0, 0)), ((.022, .004, .0021), (90, 0, 65)), ((-.021, .008, .0021), (90, 0, -120)), ((.008, .012, .0062), (84, 0, 30)), ((-.008, -.022, .0021), (90, 0, 160))]:
        with track() as g: tok()
        group_xf(g.o, TRS(p, r))

ITEMS = {'ammunition': (ammunition, 2048, dict(k=.25)), 'bandage': (bandage, 1024, dict(k=.2)), 'cooked_meat': (cooked_meat, 1024, dict(k=.2)), 'bread': (bread, 1024, dict(k=.2)), 'stew': (stew, 1024, dict(k=.2, el=42)),
         'currency_credit': (credit, 1024, dict(k=.03, el=45)), 'currency_fang': (fang, 1024, dict(k=.03, el=45))}
if __name__ == '__main__': run(ITEMS, 'items')
