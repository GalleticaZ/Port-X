"""Buildings of section 46 + the unique buildings of the first-version species (section 10).
Species kits - Humans: white modular prefabs. Korrath: basalt fortresses. Orrun: tensile caravan camps.
Separate nodes: *_roof (hide to look inside), *_door*, *_head (turrets)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pmcore import *
import scrap
from resources import grains, ear, leaf, herbplant, skull, canister, ore, pile
from cover import sandbags
RZ = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')
T = lambda x, y, z=0: Matrix.Translation((x, y, z))

# ============================== HUMANS
def h_wall(M, w=2., h=2.7, kind='solid', acc='white'):
    """Prefab wall module centred on x, outside faces -Y."""
    with track() as g:
        t = .16; hw = w/2
        def core(x0, x1, z0, z1): box((x1-x0, t*.6, z1-z0), ((x0+x1)/2, 0, (z0+z1)/2), m='graphite', b=.01)
        def skin(x0, x1, z0, z1, m='white', c=.09):
            plateY(x1-x0-.05, z1-z0-.05, .05, ((x0+x1)/2, -t*.42, (z0+z1)/2), m=m, c=min(c, (x1-x0)*.2, (z1-z0)*.2), b=.012); plateY(x1-x0-.05, z1-z0-.05, .03, ((x0+x1)/2, t*.38, (z0+z1)/2), m='white', c=.05, b=.008)
        if kind == 'solid':
            core(-hw, hw, 0, h); skin(-hw, hw, .1, .95, 'graphite'); skin(-hw, hw, .95, h-.35, acc); skin(-hw, hw, h-.35, h-.02, 'white')
            if R.random() < .6: vent(w*.4, .28, (0, -t*.75, .5))
        elif kind == 'window':
            core(-hw, hw, 0, 1.1); core(-hw, hw, 2.0, h); core(-hw, -hw+.28, 1.1, 2.); core(hw-.28, hw, 1.1, 2.); skin(-hw, hw, .1, 1.08, 'graphite'); skin(-hw, hw, 2.02, h-.02, acc)
            box((w-.5, .03, .92), (0, 0, 1.55), m='glass', b=.004)
            extrude(chamf(w-.40, 1.02, .16), .05, (0, -.075, 1.55), m='graphite', b=.012) if 0 else None
            for z in (1.10, 2.0): box((w-.42, .22, .06), (0, -.02, z), m='graphite', b=.015)
            for s in (1, -1): box((.06, .22, .95), (s*(w-.48)/2, -.02, 1.55), m='graphite', b=.015)
            beam((-.0, -.04, 1.12), (0, -.04, 1.98), .03, .04, 'graphite'); box((w-.5, .20, .04), (0, -.14, 2.06), (18, 0, 0), 'blue', b=.01)
        elif kind == 'door':
            core(-hw, -.62, 0, h); core(.62, hw, 0, h); core(-.62, .62, 2.2, h); 
            if hw > .75: skin(-hw, -.68, .1, h-.02, acc); skin(.68, hw, .1, h-.02, acc)
            skin(-.62, .62, 2.26, h-.02, 'blue')
            for s in (1, -1): box((.12, .30, 2.26), (s*.64, -.02, 1.13), m='graphite', b=.025); glow((s*.64, -.18, .3), (s*.64, -.18, 1.95), .03, 'cyan')
            box((1.40, .30, .12), (0, -.02, 2.24), m='graphite', b=.025); box((.5, .02, .05), (0, -.18, 2.24), m='whiteglow', b=.004); screen(.14, .2, (.80 if hw > .95 else .64, -.14, 1.3))
        box((w, .20, .12), (0, 0, .05), m='graphite', b=.02); box((w, .20, .08), (0, 0, h), m='graphite', b=.02)
        for s in (1, -1): box((.05, .20, h), (s*(hw-.02), 0, h/2), m='graphite', b=.012)
    return group_xf(g.o, M)
def h_door(M):
    with track() as g:
        box((1.16, .07, 2.16), (0, 0, 1.10), m='graphite', b=.015)
        for s in (1, -1): plateY(1.02, .95, .03, (0, s*-.045, .58), m='white', c=.14); plateY(1.02, .85, .03, (0, s*-.045, 1.56), m='blue', c=.14); box((.55, .015, .10), (0, s*-.062, 1.68), m='glass', b=.004); box((.7, .012, .03), (0, s*-.052, 1.08), m='cyan', b=.003)
    group_xf(g.o, M); return g.o
def post(M, h, m='graphite', w=.26, gl='cyan'):
    with track() as g: extrude(chamf(w, w, w*.25), h, (0, 0, h/2), (90, 0, 0), m, b=.015); box((w+.10, w+.10, .16), (0, 0, .08), m='iron_dark', b=.03); box((w*.25, w+.012, h*.35), (0, 0, h*.62), m=gl, b=.004); box((w+.012, w*.25, h*.35), (0, 0, h*.62), m=gl, b=.004)
    return group_xf(g.o, M)
def solar(M, w=1.6, d=1.):
    with track() as g:
        box((w, d, .05), (0, 0, .42), (28, 0, 0), 'graphite', b=.01); box((w-.08, d-.08, .012), (0, -.013, .447), (28, 0, 0), 'solar', b=.002)
        for s in (1, -1): beam((s*w*.35, d*.33, 0), (s*w*.35, d*.33, .58), .05, .05, 'iron'); beam((s*w*.35, -d*.35, 0), (s*w*.35, -d*.35, .22), .05, .05, 'iron')
    return group_xf(g.o, M)
def dish(M, r=.5):
    with track() as g:
        cyl(.05, .6, (0, 0, .3), m='iron'); 
        with track() as q: lathe([(0, 0), (r*.5, r*.09), (r, r*.36), (r*1.02, r*.38), (r*.98, r*.40), (r*.5, r*.13), (0, r*.04)], 32, m='white'); rod((0, 0, 0), (0, 0, r*.7), .012, 'iron'); lathe([(0, 0), (.04, .02), (.05, .07), (0, .08)], 12, (0, 0, r*.65), m='orange')
        group_xf(q.o, TRS((0, 0, .62), (48, 0, 0)))
    return group_xf(g.o, M)
def antenna(M, h=2.):
    with track() as g:
        rod((0, 0, 0), (0, 0, h), .03, 'iron', r2=.012)
        for i in range(4): rod((-.22+.04*i, 0, h*(.5+.12*i)), (.22-.04*i, 0, h*(.5+.12*i)), .008, 'iron', seg=6)
        cyl(.03, .06, (0, 0, h), m='redglow', seg=12); box((.16, .14, .24), (0, 0, .14), m='graphite', b=.02)
    return group_xf(g.o, M)
def hvac(M):
    with track() as g:
        box((1.1, .8, .6), (0, 0, .34), m='white', b=.04); [box((.1, .7, .08), (s*.4, 0, .03), m='graphite', b=.01) for s in (1, -1)]; vent(.75, .34, (0, -.41, .34), n=7); lathe([(.28, 0), (.32, .02), (.32, .10), (.27, .10), (.27, .03), (0, .03)], 28, (0, 0, .63), m='graphite')
        for i in range(5): M2 = TRS((0, 0, .70), (0, 0, i*72)); box((.25, .08, .012), (.13, 0, 0), (20, 0, 0), 'iron', M=M2)
        cyl(.06, .06, (0, 0, .70), m='orange', seg=16)
    return group_xf(g.o, M)
def deck(w, d, h=.3, m='graphite', acc='iron_dark'):
    box((w, d, h*.55), (0, 0, h*.72), m=m, b=.03)
    nx, ny = max(2, round(w/1.)), max(2, round(d/1.))
    for i in range(nx):
        for j in range(ny): box((w/nx-.04, d/ny-.04, .03), ((i+.5)*w/nx-w/2, (j+.5)*d/ny-d/2, h), m=acc, b=.008)
    for sx in (-1, 1):
        for sy in (-1, 1): lathe([(0, 0), (.24, 0), (.22, .07), (.10, .11), (.10, h*.6), (0, h*.6)], 8, (sx*(w/2-.35), sy*(d/2-.35), 0), m='iron', smooth=20)

def shelter_human():
    W, D, H, z = 6., 4., 2.7, .3
    deck(W+.3, D+.3, z)
    kinds = ['window', 'door', 'solid']
    for i in range(3): h_wall(T(-2+2*i, -D/2, z), 2, H, kinds[i], ('white', 'white', 'blue')[i]); h_wall(T(-2+2*i, D/2, z) @ RZ(180), 2, H, ('solid', 'window', 'solid')[i])
    for j in range(2): h_wall(T(-W/2, -1+2*j, z) @ RZ(-90), 2, H, ('solid', 'window')[j]); h_wall(T(W/2, -1+2*j, z) @ RZ(90), 2, H, ('window', 'solid')[j], ('white', 'blue')[j])
    for sx in (-1, 1):
        for sy in (-1, 1): post(T(sx*W/2, sy*D/2, z-.05), H+.12)
    part(h_door(T(0, -D/2, z)), 'door', (0, -D/2, z))
    for i in range(2): box((1.5-.0*i, .32, .15), (0, -D/2-.32-.3*i, .225-.12*i), m='iron_dark', b=.015)
    with track() as g:
        zt = z+H+.08; box((W+.35, D+.35, .16), (0, 0, zt+.08), m='graphite', b=.04)
        for i in range(3):
            for j in range(2): plateY(1.92, 2.0, .08, (-2+2*i, -1.02+2.04*j, zt+.18), (90, 0, 0), 'white' if (i+j) % 3 else 'blue', c=.25, b=.02)
        solar(T(-2, .8, zt+.2)); solar(T(-2, -.6, zt+.2)); hvac(T(.4, .7, zt+.2)); dish(T(2.2, .9, zt+.2)); antenna(T(2.7, -1.3, zt+.2), 1.9)
        tube([(.9, .7, zt+.35), (1.4, .7, zt+.35), (1.6, .3, zt+.3), (1.6, -1.7, zt+.3), (1.6, -2.2, zt+.1)], .05, 'iron', 10)
        for s in (-1, 1): glow((-W/2+.3, s*(D/2+.18), zt+.08), (W/2-.3, s*(D/2+.18), zt+.08), .05, 'whiteglow')
    part(g.o, 'roof', (0, 0, z+H))
    cargo(T(2.4, -2.75), (.9, .6, .55)); 
    with track() as g: canister(.24, .8, 'blue', 'graphite', 'cyan', False)
    group_xf(g.o, T(-2.6, -2.6)); box((2.0, .9, .22), (-1.9, 1.2, z+.22), m='graphite', b=.03); pillow((1.9, .85, .2), (-1.9, 1.2, z+.42), m='fabric_blue', n=6, wr=.02); box((1.2, .55, .8), (1.9, 1.5, z+.4), m='white', b=.03); screen(.7, .4, (1.9, 1.7, z+1.2), (0, 0, 0))

def wall_human():
    L, H = 4., 3.2
    box((L, .55, .4), (0, 0, .2), m='concrete', b=.05); box((L-.1, .22, H-.4), (0, 0, H/2+.1), m='graphite', b=.02)
    for i in range(3):
        x = -4/3+i*4/3
        for s in (1, -1): plateY(1.24, 1.1, .10, (x, s*.16, 1.0), m='white', c=.18, b=.02); plateY(1.24, 1.0, .10, (x, s*.16, 2.12), m='white' if i != 1 else 'blue', c=.18, b=.02); box((.8, .03, .05), (x, s*.21, 1.60), m='cyan', b=.008)
        vent(.5, .22, (x, -.225, .85))
    for x in (-L/2+.12, L/2-.12): extrude([(-.42, 0), (.42, 0), (.36, .3), (.24, .55), (.20, H), (-.20, H), (-.24, .55), (-.36, .3)], .24, (x, 0, 0), (0, 0, 90), 'graphite', b=.03); [cyl(.045, .08, (x, s*.36, .2), m='iron', seg=6) for s in (1, -1)]; box((.10, .43, .5), (x, 0, 2.6), m='orange', b=.01)
    box((L, .5, .10), (0, 0, H), m='graphite', b=.025); box((L-.2, .06, .05), (0, -.24, H-.07), m='whiteglow', b=.008); [rod((x, 0, H), (x, 0, H+.35), .02, 'iron') for x in (-1.9, -.65, .65, 1.9)]
    for z in (.18, .33): cyl(.009, L-.1, (0, 0, H+z), (0, 90, 0), 'cyan', seg=8, b=0)
def gate_human():
    W, H = 6., 3.2; op = 4.
    for s in (-1, 1):
        x = s*(op/2+.5); extrude(chamf(1.0, 1.0, .22), 4.1, (x, 0, 2.05), (90, 0, 0), 'graphite', b=.03); box((1.2, 1.2, .4), (x, 0, .2), m='concrete', b=.06)
        for q in (1, -1): plateY(.72, 1.4, .10, (x, q*.52, 1.2), m='white', c=.14); plateY(.72, 1.1, .10, (x, q*.52, 2.6), m='blue', c=.14); box((.10, .03, 1.0), (x, q*.585, 2.6), m='cyan', b=.01)
        screen(.3, .42, (x, -.60, 1.35)); box((1.1, 1.1, .16), (x, 0, 4.12), m='white', b=.03); lathe([(.12, 0), (.16, .03), (.16, .18), (.1, .24), (0, .25)], 20, (x, 0, 4.2), m='amber')
    box((W, .7, .5), (0, 0, 3.75), m='graphite', b=.05); [plateY(1.2, .36, .06, (x, q*.36, 3.75), m='white' if abs(x) > .1 else 'orange', c=.08) for x in (-1.25, 0, 1.25) for q in (1, -1)]; box((3.6, .12, .05), (0, 0, 3.49), m='whiteglow', b=.01); box((op, .5, .06), (0, 0, .03), m='iron_dark', b=.01)
    for s in (-1, 1):
        with track() as g:
            x = s*op/4; box((op/2-.02, .20, 3.36), (x, 0, 1.76), m='graphite', b=.02)
            for q in (1, -1):
                plateY(op/2-.2, 1.25, .07, (x, q*.12, .85), m='white', c=.3); plateY(op/2-.2, 1.1, .07, (x, q*.12, 2.65), m='white', c=.3); plateY(op/2-.2, .42, .07, (x, q*.12, 1.78), m='orange', c=.08)
                for k in range(5): box((.13, .02, .40), (x-.7*s+k*.34*s, q*.158, 1.78), (0, 30, 0), 'black', b=.004)
            box((.05, .24, 3.2), (s*.03, 0, 1.76), m='cyan', b=.008)
        part(g.o, 'door_left' if s < 0 else 'door_right', (s*op/2, 0, 0))
def turret_base(m='white', gl='cyan'):
    lathe([(0, 0), (1.05, 0), (1.05, .15), (.85, .30), (.62, .36), (.55, .95), (.62, 1.05), (0, 1.05)], 8, m='graphite', b=.03, smooth=20)
    for i in range(8):
        M = RZ(i*45+22.5); 
        if i % 2 == 0: extrude([(.55, .1), (1.15, .0), (1.25, .0), (1.25, .12), (.75, .85), (.55, .95)], .16, m=m, b=.02, M=M)
        else: plateY(.34, .42, .05, (0, -.62, .68), m=m, c=.07, M=M); box((.2, .02, .04), (0, -.655, .70), m=gl, b=.004, M=M)
def turret_human():
    turret_base(); part(objs()[:0], 'x') if 0 else None
    with track() as g:
        lathe([(0, 1.06), (.52, 1.06), (.52, 1.20), (.40, 1.26), (0, 1.26)], 28, m='iron_dark', b=.01)
        for s in (-1, 1): extrude([(-.30, 1.22), (.32, 1.22), (.36, 1.75), (.12, 2.0), (-.18, 1.98), (-.36, 1.6)], .12, (s*.46, 0, 0), (0, 0, 90), 'white', b=.02); cyl(.17, .16, (s*.46, 0, 1.70), (0, 90, 0), 'graphite', seg=24); cyl(.09, .18, (s*.46, 0, 1.70), (0, 90, 0), 'cyan', seg=24)
        extrude([(-.62, 1.52), (.45, 1.46), (.66, 1.60), (.62, 1.90), (.30, 2.02), (-.45, 1.98), (-.66, 1.80)], .62, m='graphite', b=.03, M=RZ(90)); extrude([(-.40, 1.93), (.28, 1.99), (.10, 2.10), (-.32, 2.08)], .50, m='white', b=.02, M=RZ(90))
        for s in (-1, 1):
            x = s*.17; cyl(.075, 1.1, (x, -1.0, 1.72), (90, 0, 0), 'iron_dark', seg=20); lathe([(.05, 0), (.10, .02), (.10, .24), (.05, .26)], 20, (x, -1.42, 1.72), (90, 0, 0), 'iron'); cyl(.045, .02, (x, -1.68, 1.72), (90, 0, 0), 'cyan', seg=16)
            for k in range(4): lathe([(.075, -.02), (.105, -.015), (.105, .015), (.075, .02)], 20, (x, -.80-.15*k, 1.72), (90, 0, 0), 'copper')
        box((.32, .42, .36), (.52, .28, 1.45), m='orange', b=.03); cable((.52, .25, 1.6), (.25, .1, 1.85), .05, .03); cyl(.07, .10, (0, -.62, 1.93), (90, 0, 0), 'redglow', seg=20); cyl(.10, .08, (0, -.58, 1.93), (90, 0, 0), 'black', seg=20); antenna(TRS((-.2, .45, 2.0), (0, 0, 0), .35), 1.6)
    part(g.o, 'head', (0, 0, 1.06))

# ============================== KORRATH
def slab(pts_w, pts_d, z0, z1, loc=(0, 0), m='basalt', b=.05, M=None, jit=0):
    """Battered block: (bottom,top) widths and depths."""
    (w0, w1), (d0, d1) = pts_w, pts_d; return box((w0, d0, z1-z0), (loc[0], loc[1], (z0+z1)/2), m=m, b=b, taper=(w1/w0, d1/d0), M=M, jit=jit)
def spike(p, q, r=.07, m='gunmetal'): return rod(p, q, r, m, r2=.006, seg=5, b=0)
def k_plate(w, h, loc, rot=(0, 0, 0), m='gunmetal', gl=True, M=None):
    """Angular fang-cut armour plate facing -Y."""
    with track() as g:
        extrude([(-w/2, h*.42), (-w*.36, h/2), (w*.36, h/2), (w/2, h*.42), (w/2, -h*.18), (w*.14, -h/2), (-w*.14, -h/2), (-w/2, -h*.18)], .10, m=m, b=.02)
        if gl: extrude([(-w*.05, h*.30), (w*.05, h*.30), (w*.022, -h*.32), (-w*.022, -h*.32)], .02, (0, -.056, 0), m='redglow', b=.004)
        for s in (1, -1): cyl(.035, .05, (s*w*.38, -.055, h*.34), (90, 0, 0), 'iron_dark', seg=6)
    return group_xf(g.o, (M @ TRS(loc, rot)) if M is not None else TRS(loc, rot))
def k_wallseg(M, L, H, th=.8, crest=True, door=0):
    with track() as g:
        segs = [(-L/2, L/2)] if not door else [(-L/2, -door/2), (door/2, L/2)]
        for a, b in segs:
            w = b-a; c = (a+b)/2; n = max(1, round(w/1.5)); 
            for r, (z0, z1) in enumerate(((0, H*.36), (H*.36, H*.70), (H*.70, H))):
                k = n if r % 2 == 0 else n+1
                for i in range(k):
                    t0, t1 = th*(1-.12*r), th*(1-.12*(r+1)); 
                    x0 = a+w*(i/k); x1 = a+w*((i+1)/k); box((x1-x0-.02, t0, z1-z0-.02), ((x0+x1)/2, 0, (z0+z1)/2), m='basalt', b=.05, taper=(1, t1/t0), jit=.012)
        if door: box((door+.3, th*.75, H-2.7), (0, 0, (H+2.7)/2), m='basalt', b=.05); 
        if crest:
            n = max(2, round(L/1.)); 
            for i in range(n): x = -L/2+(i+.5)*L/n; slab((L/n*.62, L/n*.42), (th*.62, th*.40), H-.02, H+.42, (x, 0)); 
            box((L, th*.70, .10), (0, 0, H), m='gunmetal', b=.02)
    return group_xf(g.o, M)
def banner(M, w=.8, h=2., m='fabric_red'):
    with track() as g:
        sheet(lambda u, v: ((u-.5)*w, -.04*math.sin(v*5+u*2)*v-.02, -v*h*(1-.16*abs(u-.5)*2*(v > .85)*1.)), 10, 18, .012, m); cyl(.03, w+.2, (0, 0, .02), (0, 90, 0), 'gunmetal', seg=10)
        extrude([(-.16, .22), (0, .30), (.16, .22), (.10, -.02), (.02, -.30), (-.03, -.05), (-.12, .02)], .012, (0, -.060, -h*.42), m='bone', b=.002)
    return group_xf(g.o, M)
def brazier(p, s=1.):
    with track() as g:
        lathe([(0, 0), (.30, 0), (.24, .10), (.10, .2), (.09, .62), (.30, .78), (.42, 1.02), (.36, 1.02), (.25, .84), (0, .84)], 6, m='gunmetal', b=.015, smooth=15); [ico((math.cos(i*2.4)*.13*(i > 0), math.sin(i*2.4)*.13*(i > 0), .95), .12, m='ember', sub=2, facet=5, smooth=20) for i in range(7)]
        for i in range(6): a = i*1.047+.52; spike((math.cos(a)*.36, math.sin(a)*.36, .92), (math.cos(a)*.52, math.sin(a)*.52, 1.32), .035)
    return group_xf(g.o, TRS((p[0], p[1], p[2]), (0, 0, 0), s))
def k_doorleaf(w, h, s=1):
    box((w, .16, h), (s*w/2, 0, h/2), m='gunmetal', b=.02)
    for q in (1, -1):
        for z in (.2, .5, .8): box((w-.06, .06, h*.10), (s*w/2, q*.09, h*z), m='crimson', b=.015)
        for i in range(3):
            for z in (.35, .65): spike((s*w*(.2+.3*i), q*.08, h*z), (s*w*(.2+.3*i), q*.26, h*z), .05, 'iron_dark')
    glow((s*.03, -.09, .2), (s*.03, -.09, h-.2), .03, 'redglow')
def shelter_korrath():
    W, D, H = 6.4, 6., 3.3
    box((W+.6, D+.6, .22), (0, 0, .11), m='basalt', b=.06); [box((1.02, 1.02, .04), (-2.1+1.05*i, -2.1+1.05*j, .23), m='darkstone', b=.02, jit=.006) for i in range(5) for j in range(5)]
    k_wallseg(T(0, -D/2, .2), W, H, .8, door=1.7); k_wallseg(T(0, D/2, .2) @ RZ(180), W, H, .8); k_wallseg(T(-W/2, 0, .2) @ RZ(-90), D-.8, H, .8); k_wallseg(T(W/2, 0, .2) @ RZ(90), D-.8, H, .8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx*(W/2), sy*(D/2); slab((1.35, .85), (1.35, .85), 0, H+.95, (x, y), b=.08); slab((1.0, .72), (1.0, .72), H+.95, H+1.15, (x, y), 'gunmetal', b=.03); [spike((x+a*.25, y+b*.25, H+1.1), (x+a*.42, y+b*.42, H+1.8), .09) for a in (-1, 1) for b in (-1, 1)]; k_plate(.62, 1.7, (x, y+sy*.60, 2.3), (sy*4.0, 0, 0 if sy < 0 else 180))
    for s in (-1, 1): k_plate(1.1, 1.8, (s*2.0, -D/2-.42, 1.7), (-4, 0, 0)); banner(T(s*1.18, -D/2-.55, 3.1), .5, 1.9); brazier((s*1.5, -D/2-1.15, 0))
    for s in (-1, 1): k_plate(1.4, 1.7, (s*(W/2+.42), 0, 1.8), (-4, 0, s*90)); vent(.9, .3, (s*(W/2+.40), 1.6, 2.6), (0, 0, s*90), 4, 'gunmetal', 'redglow')
    extrude([(-1.15, 0), (-.85, 0), (-.85, 2.35), (-.45, 2.72), (.45, 2.72), (.85, 2.35), (.85, 0), (1.15, 0), (1.15, 2.5), (.62, 3.05), (-.62, 3.05), (-1.15, 2.5)], 1.05, (0, -D/2, .2), m='gunmetal', b=.03); box((1.0, .06, .06), (0, -D/2-.53, 3.10), m='redglow', b=.01)
    with track() as g: k_doorleaf(1.7, 2.5)
    group_xf(g.o, T(-.85, -D/2, .22)); part(g.o, 'door', (-.85, -D/2, .22))
    box((1.9, .5, .16), (0, -D/2-.75, .08), m='basalt', b=.03)
    with track() as g:
        z = H+.2; box((W-.6, D-.6, .24), (0, 0, z-.06), m='basalt', b=.04); [box((.16, D-.7, .12), (-2.4+1.2*i, 0, z+.10), m='gunmetal', b=.02) for i in range(5)]
        slab((2.0, 1.4), (2.0, 1.4), z, z+.55, (.6, .6), 'gunmetal', b=.05); box((1.0, 1.0, .06), (.6, .6, z+.56), m='ember', b=.01); [box((1.3, .07, .08), (.6, .2+.2*i, z+.60), m='iron_dark', b=.015) for i in range(5)]
        for i in range(3): lathe([(.0, 0), (.16, 0), (.16, .9), (.22, 1.0), (.22, 1.1), (.13, 1.1), (.13, .9), (0, .9)], 6, (-1.8+.5*i, 1.6, z), m='gunmetal', b=.01, smooth=20)
    part(g.o, 'roof', (0, 0, H+.2))
    box((2.4, 1.2, .4), (-1.6, 1.7, .42), m='basalt', b=.05); pillow((2.2, 1.1, .16), (-1.6, 1.7, .68), m='hide_red', n=5, wr=.03); box((1.4, .7, .8), (1.7, 1.8, .62), m='gunmetal', b=.04)
def wall_korrath():
    k_wallseg(Matrix(), 4, 3.8, 1.1)
    for i in range(2): x = -1+2*i; k_plate(1.2, 2.1, (x, -.54, 2.0), (-4, 0, 0)); k_plate(1.2, 2.1, (x, .54, 2.0), (4, 0, 180), gl=False)
    for x in (-1.8, 0, 1.8): extrude([(-.75, 0), (-.40, 0), (-.30, 3.4), (-.42, 3.6), (-.48, 3.2)], .3, (x, 0, 0), (0, 0, 90), 'gunmetal', b=.03); spike((x, -.40, 3.3), (x, -1.0, 4.0), .09)
    box((3.9, .05, .05), (0, -.44, 3.70), m='redglow', b=.01)
def gate_korrath():
    op = 4.2
    for s in (-1, 1):
        x = s*(op/2+.75); slab((1.7, 1.15), (2.0, 1.35), 0, 5.2, (x, 0), b=.1); slab((1.35, 1.0), (1.6, 1.1), 5.2, 5.5, (x, 0), 'gunmetal', b=.04); [k_plate(1.0, 2.8, (x, q*.86, 2.6), (q*3.6, 0, 0 if q < 0 else 180)) for q in (-1, 1)]
        tube([(x, 0, 5.4), (x+s*.2, -.2, 6.2), (x-s*.1, -.7, 7.0), (x-s*.6, -1.0, 7.4)], [.26, .22, .13, .015], 'bone', 14); brazier((x+s*.1, -1.45, 0), 1.1)
    extrude([(-op/2-.3, 4.1), (-op/2-.3, 5.0), (-.9, 5.4), (.9, 5.4), (op/2+.3, 5.0), (op/2+.3, 4.1), (.7, 3.85), (-.7, 3.85)], .9, m='basalt', b=.06)
    for q in (-1, 1): k_plate(1.8, 1.2, (0, q*.50, 4.7), (0, 0, 0 if q < 0 else 180)); 
    for i in range(7): spike((-1.5+.5*i, -.3, 4.0-.0*i), (-1.5+.5*i, -.38, 3.45), .08, 'iron_dark')
    box((op, .9, .08), (0, 0, .04), m='gunmetal', b=.02)
    for s in (-1, 1):
        with track() as g: k_doorleaf(op/2-.02, 3.8, -s)
        group_xf(g.o, T(s*op/2, 0, .08)); part(g.o, 'door_left' if s < 0 else 'door_right', (s*op/2, 0, .08))
def turret_korrath():
    lathe([(0, 0), (1.25, 0), (1.2, .3), (.85, 1.3), (.85, 1.45), (0, 1.45)], 6, m='basalt', b=.06, smooth=20); lathe([(.82, 1.30), (.98, 1.34), (.98, 1.48), (.82, 1.52), (0, 1.52)], 6, m='gunmetal', b=.03, smooth=20)
    for i in range(6): M = RZ(i*60+30); k_plate(.62, .95, (0, -.96, .72), (-19, 0, 0), gl=i % 2 == 0, M=M); M = RZ(i*60); extrude([(.95, 0), (1.45, 0), (1.05, 1.2), (.85, 1.35)], .16, m='gunmetal', b=.02, M=M)
    with track() as g:
        lathe([(0, 1.52), (.62, 1.52), (.55, 1.68), (0, 1.68)], 24, m='iron_dark', b=.01)
        for s in (-1, 1): extrude([(-.42, 1.62), (.40, 1.62), (.30, 2.35), (.0, 2.55), (-.30, 2.35)], .16, (s*.52, 0, 0), (0, 0, 90), 'crimson', b=.03); cyl(.15, .22, (s*.52, 0, 2.12), (0, 90, 0), 'iron_dark', seg=6); spike((s*.55, .2, 2.4), (s*.95, .5, 2.9), .08)
        lathe([(0, .75), (.28, .72), (.36, .5), (.36, -.1), (.30, -.25), (.20, -.35), (.20, -1.05), (.27, -1.1), (.33, -1.45), (.26, -1.45), (.17, -1.12), (0, -1.12)], 8, (0, 0, 2.12), (-90, 0, 0), 'gunmetal', b=.012, smooth=20)
        cyl(.18, .05, (0, -1.16, 2.12), (90, 0, 0), 'plasma', seg=20); [lathe([(.20, -.02), (.29, -.015), (.29, .015), (.20, .02)], 20, (0, -.5-.12*i, 2.12), (90, 0, 0), 'copper') for i in range(4)]
        for i in range(5): a = -1.0+i*.5; tube([(math.sin(a)*.27, -1.35, 2.12+math.cos(a)*.27), (math.sin(a)*.36, -1.55, 2.12+math.cos(a)*.36), (math.sin(a)*.33, -1.80, 2.12+math.cos(a)*.30)], [.05, .04, .005], 'bone', 8)
        for s in (-1, 1): lathe([(0, 0), (.15, .03), (.18, .1), (.18, .75), (.15, .82), (0, .85)], 18, (s*.24, .55, 1.72), m='crimson'); lathe([(.181, .3), (.19, .3), (.19, .5), (.181, .5)], 18, (s*.24, .55, 1.72), m='plasma'); tube([(s*.24, .55, 2.57), (s*.2, .5, 2.75), (s*.08, .4, 2.6), (0, .3, 2.45)], .035, 'copper', 10)
        extrude([(-.6, 2.45), (.6, 2.45), (.45, 2.72), (0, 2.86), (-.45, 2.72)], .10, (0, -.12, 0), (-15, 0, 0), 'crimson', b=.02); box((.34, .03, .06), (0, -.30, 2.62), (-15, 0, 0), 'redglow', b=.01)
    part(g.o, 'head', (0, 0, 1.52))
def war_pit():
    # sunken fighting arena: octagonal, tiered stands, champion gate
    n = 8; Ri = 5.2
    lathe([(0, .02), (Ri+.4, .02), (Ri+.4, 0)], 48, m=mat('pitsand', 'noise', '#c09a68', '#8b6238', 3, (.93, 1.), bump=1., bdist=.03, dirt='#5c1c12', dirt_amt=.5), wob=.0)
    for i in range(n):
        M = RZ(i*45+22.5); ap = Ri*math.cos(math.pi/n); L = lambda r: 2*r*math.tan(math.pi/n)
        gate = i in (0, 4) and 0
        for t in range(3):
            r0 = Ri+.2+t*1.0; z = 1.7+t*.55
            box((L(r0+.5)+.12, 1.02, z), (0, -(r0+.5), z/2), m='basalt', b=.05, M=M); box((L(r0+.5)*.92, .5, .07), (0, -(r0+.6), z+.035), m='gunmetal', b=.015, M=M)
        r0 = Ri+3.35; box((L(r0)+.1, .55, 3.9), (0, -r0, 1.95), m='basalt', b=.06, taper=(1, .7), M=M); k_plate(1.5, 2.1, (0, -r0-.27, 2.3), (-2, 0, 0), M=M); k_plate(1.2, 1.9, (-1.9, -r0-.27, 2.2), (-2, 0, 0), 'crimson', False, M=M); k_plate(1.2, 1.9, (1.9, -r0-.27, 2.2), (-2, 0, 0), 'crimson', False, M=M)
        k_plate(1.1, 1.3, (0, -(Ri+.14), 1.0), (0, 0, 180), M=M); [spike(M @ Vector((x, -(Ri+.2), 1.7)), M @ Vector((x, -(Ri-.45), 2.05)), .07) for x in (-1.8, -1.2, -.6, 0, .6, 1.2, 1.8)]; glow(M @ Vector((-1.9, -(Ri+.17), 1.60)), M @ Vector((1.9, -(Ri+.17), 1.60)), .05, 'redglow')
    for i in range(n):
        a = math.radians(i*45); r0 = (Ri+3.45)/math.cos(math.pi/n); x, y = math.sin(a)*r0, -math.cos(a)*r0
        with track() as g: slab((1.3, .8), (1.3, .8), 0, 5.6, b=.08); slab((.95, .7), (.95, .7), 5.6, 5.85, m='gunmetal', b=.03); tube([(0, 0, 5.8), (0, -.1, 6.7), (0, .7, 7.6), (0, 1.9, 8.0)], [.24, .20, .12, .012], 'bone', 12); box((.4, .3, .22), (0, .55, 5.4), (30, 0, 0), 'gunmetal', b=.03); box((.32, .05, .14), (0, .70, 5.33), (30, 0, 0), 'whiteglow', b=.01); banner(T(0, -.62, 4.9), .7, 2.4)
        group_xf(g.o, T(x, y) @ RZ(i*45))
    # front gatehouse
    M = RZ(22.5)
    for s in (-1, 1): slab((1.4, 1.0), (2.2, 1.6), 0, 4.8, (s*1.75, -Ri-3.6), b=.08, M=M); brazier(M @ Vector((s*2.1, -Ri-5.4, 0)), 1.2)
    extrude([(-1.1, 0), (-.95, 2.4), (-.5, 2.9), (.5, 2.9), (.95, 2.4), (1.1, 0), (-1.1, 0)][:-1], .25, (0, -Ri-4.55, 0), m='gunmetal', b=.03, M=M); extrude([(-2.3, 4.5), (-2.0, 5.3), (0, 5.9), (2.0, 5.3), (2.3, 4.5), (0, 4.1)], 1.4, (0, -Ri-3.8, 0), m='crimson', b=.05, M=M); 
    with track() as g: skull(Matrix.Scale(5.2, 4))
    group_xf(g.o, M @ T(0, -Ri-4.75, 5.0)); extrude([(-.7, .2), (-.6, 2.2), (0, 2.6), (.6, 2.2), (.7, .2)], .06, (0, -Ri-4.70, 0), m='redglow', b=.01, M=M); extrude([(-.62, .1), (-.54, 2.15), (0, 2.5), (.54, 2.15), (.62, .1)], .08, (0, -Ri-4.72, 0), m='iron_dark', b=.01, M=M)
    # pit furniture
    for i in range(3): a = i*2.094+.6; slab((.7, .5), (.7, .5), 0, 1.6, (math.cos(a)*3, math.sin(a)*3), b=.05); [spike((math.cos(a)*3, math.sin(a)*3, 1.2-.3*k), (math.cos(a)*3+.7*math.cos(a+k*2.1), math.sin(a)*3+.7*math.sin(a+k*2.1), 1.4-.3*k), .06) for k in range(3)]
    lathe([(1.5, .02), (1.6, .05), (1.75, .05), (1.85, .02)], 48, m='redglow')

# ============================== ORRUN
def arch(M, w, h, r=.12, m='bone', n=9):
    """Bone-composite arch in the XZ plane with metal sleeves."""
    with track() as g:
        pts = [Vector((-w/2*math.cos(math.pi*i/n)*(1 if 1 else 0), 0, h*math.sin(math.pi*i/n)**.75)) for i in range(n+1)]; tube(pts, [r*1.25, r, r*.85, r, r*1.25], m, 14, n=5)
        for i in (0, 3, 6, 9): p = pts[min(i, n)]; lathe([(r*1.0, -.12), (r*1.45, -.09), (r*1.45, .09), (r*1.0, .12)], 14, m='teal', M=Matrix.Translation(p) @ ((pts[min(n, i+1)]-pts[max(0, i-1)]).to_track_quat('Z', 'Y').to_matrix().to_4x4()), smooth=30)
    return group_xf(g.o, M)
def lantern(p, m='amber', s=1., L=.4):
    x, y, z = p; rod((x, y, z), (x, y, z-L), .008, 'rope', seg=6); lathe([(0, 0), (.05, .01), (.09, .06), (.10, .10), (.10, .26), (.09, .30), (.04, .34), (0, .34)], 14, (x, y, z-L-.34*s), sc=s, m=m); 
    for i in range(5): a = i*1.2566; box((.018, .018, .36*s), (x+math.cos(a)*.10*s, y+math.sin(a)*.10*s, z-L-.16*s), (0, 0, math.degrees(a)), 'teal', b=.004)
def tent(L, w, h, m='hide', m2='fabric_ochre', ribs=4, sag=.12, open0=True, seg=28):
    """Tensile membrane over arches along Y; returns objects (roof)."""
    with track() as g:
        def f(u, v):
            a = math.pi*(.03+.94*u); t = v*(ribs-1); fr = t-math.floor(t); k = 1-sag*math.sin(fr*math.pi)*.8
            hw = 1+.05*mnoise.noise(Vector((u*4, v*6, 1))); return (-w/2*math.cos(a)*k*1.03, -L/2+v*L, h*max(0, math.sin(a))**.75*k*1.035*hw+.02)
        sheet(f, seg, (ribs-1)*10, .03, m)
        for i in range(ribs): arch(T(0, -L/2+L*i/(ribs-1)), w, h)
        # accent bands
        for q in range(ribs-1):
            v0 = (q+.38)/(ribs-1); v1 = (q+.62)/(ribs-1); sheet(lambda u, v, v0=v0, v1=v1: tuple(Vector(f(u, v0+(v1-v0)*v))*1.0+Vector((0, 0, .045))+Vector((-.045*math.cos(math.pi*u), 0, 0))), seg, 5, .015, m2)
    return g.o
def stake(p, q): rod(p, q, .014, 'rope', seg=6); q = Vector(q); rod(q+Vector((0, 0, .18)), q-Vector((0, 0, .15)), .04, 'iron', r2=.01, seg=6); cyl(.03, .05, q+Vector((0, 0, .2)), m='amber', seg=10)
def shelter_orrun():
    L, w, h = 7., 6.4, 4.0
    lathe([(0, .10), (3.6, .10), (3.75, .05), (3.8, 0)], 12, m='wood_grey', smooth=20); 
    for i in range(9): box((.78, 6.6*math.sqrt(max(.1, 1-((i-4)/4.6)**2)), .06), (-3.2+i*.8, 0, .13), m='wood', b=.012, jit=.004)
    sheet(lambda u, v: ((u-.5)*3.6, (v-.5)*4.6, .175+.012*mnoise.noise(Vector((u*6, v*6, 0)))), 20, 24, .02, 'fabric_red'); sheet(lambda u, v: ((u-.5)*3.0, (v-.5)*4.0, .20+.012*mnoise.noise(Vector((u*6, v*6, 0)))), 20, 24, .015, 'fabric_ochre')
    # side skirts stay, membrane is the roof part
    r = tent(L, w, h, ribs=4)
    with track() as g:
        for y in (-2.3, 0, 2.3): lathe([(.28, 0), (.36, .02), (.36, .16), (.28, .18), (.28, 0)], 20, (0, y*.5, h+.02), m='teal')
        solar(TRS((1.5, 1.2, 3.35), (0, 32, 0)), 1.4, 1.); antenna(TRS((-.9, 2.5, 3.6)), 1.7)
        sheet(lambda u, v: ((u-.5)*3.6, -L/2-v*1.9, 3.1+.55*(1-v)-.28*math.sin(math.pi*u)*math.sin(math.pi*v)-.25*abs(u-.5)), 16, 10, .025, 'fabric_ochre')
    part(r+g.o, 'roof', (0, 0, 0))
    for s in (-1, 1): rod((s*1.75, -L/2-1.85, 0), (s*1.8, -L/2-1.9, 3.1), .07, 'wood', r2=.05); lantern((s*1.75, -L/2-1.9, 2.95)); stake((s*1.8, -L/2-1.9, 3.05), (s*2.6, -L/2-3.0, 0))
    # salvage cladding: low corrugated walls, hull plates, a stove pipe
    for s in (-1, 1):
        for i in range(5): scrap.corr(1.45, 1.35+R.uniform(-.2, .25), TRS((s*(w/2+.16), -2.75+1.38*i, .70), (R.uniform(-2, 2), R.uniform(-3, 3), s*90)), None, .13, .022, .014)
        [scrap.patch(R.uniform(.6, .9), R.uniform(.5, .7), TRS((s*(w/2+.24), y, z), (0, R.uniform(-14, 14), s*90)), .035, b=.008) for y, z in ((-2.0, .75), (.6, .55), (2.3, .9))]; scrap.pipe((s*(w/2+.20), -L/2, 1.42), (s*(w/2+.20), L/2, 1.36), .05)
        scrap.corr(1.25, 2.1, TRS((s*2.15, -L/2-.10, 1.05), (0, s*3, 0)), None, .13, .022, .014); scrap.patch(.75, .7, TRS((s*2.2, -L/2-.17, 1.2), (0, s*9, 0)), .035, b=.008); scrap.corr(1.5, 2.2, TRS((s*1.3, L/2+.14, 1.1), (0, s*3, 180)), None, .13, .022, .014)
    scrap.pipe((w/2+.35, 1.9, .1), (w/2+.35, 1.9, 4.6), .12, 's_rust'); lathe([(.24, 0), (.02, .16), (0, .16)], 10, (w/2+.35, 1.9, 4.68), m='s_iron', smooth=20); scrap.cog(.34, .06, TRS((-2.2, -L/2-.20, 1.95)), 12)
    # back wall + front flaps
    for y, op in ((L/2-.05, 0), (-L/2+.05, 1.35)):
        for s in ((-1, 1)):
            sheet(lambda u, v, s=s, y=y, op=op: (lambda x: (s*x, y+.06*math.sin(x*7+v*2)*(.4+.6*v), max(.05, v*h*max(0, math.sin(math.acos(min(1, x/(w/2)))))**.75*.99)))(op+(w/2*.985-op)*u), 22, 14, .025, 'hide' if op else 'hide')
    for s in (-1, 1):
        for y in (-2.2, 0, 2.2): stake((s*2.9, y, 1.9), (s*4.4, y+.2*s, 0))
        tube([(s*1.32, -L/2, .1), (s*1.32, -L/2, 1.6), (s*1.3, -L/2, 3.5)], [.10, .085, .07], 'bone', 12); [box((.24, .24, .16), (s*1.32, -L/2, z), m='teal', b=.03) for z in (.5, 2.0)]; box((.05, .26, .6), (s*1.32, -L/2, 1.25), m='amber', b=.01)
    with track() as g: skull(Matrix.Scale(3., 4))
    group_xf(g.o, T(0, -L/2-.2, 3.62)); lantern((0, .6, 3.7), s=1.3, L=.6)
    box((2.0, 3.0, .35), (-1.7, 1.4, .33), m='wood', b=.04); pillow((1.9, 2.9, .26), (-1.7, 1.4, .6), m='fur', n=5, wr=.05); cargo(T(2.0, 1.9, .16), (1.1, .8, .7), 'teal', 'orange', 'amber', 'wood_dark'); cargo(TRS((2.0, .7, .16), (0, 0, 80)), (.9, .7, .55), 'teal', 'orange', 'amber', 'wood_dark')
def wall_orrun():
    # driven posts of whatever was at hand, clad with corrugated sheet and hull plates
    n = 11
    for i in range(n):
        x = -2+(i+.5)*4/n; H = 3.7+R.uniform(-.35, .4); y = R.uniform(-.03, .03)
        if i % 5 == 0: tube([(x, 0, 0), (x, .02, H*.5), (x, -.12, H), (x, -.45, H+.75)], [.20, .17, .13, .012], 'bone', 14); [lathe([(.17, -.07), (.215, -.06), (.215, .06), (.17, .07)], 10, (x, 0, z), m='s_iron', smooth=20) for z in (1.1, 2.3)]
        elif i in (2, 8): scrap.ibeam((x, y, 0), (x+R.uniform(-.05, .05), y, H+.25), .26, 's_rust')
        elif i in (3, 7): scrap.pipe((x, y, 0), (x, y, H), .15, R.choice(('s_rust', 's_teal'))); lathe([(.10, 0), (.15, 0), (.15, .02), (.10, .02), (.10, 0)], 14, (x, y, H), m='s_iron')
        elif i == 6: scrap.pipe((x, y, 0), (x, y, H-.3), .16, 's_mustard'); lathe([(.15, 0), (.10, .25), (.012, .75), (0, .76)], 5, (x, y, H-.3), m='s_iron', smooth=10)
        else: lathe([(.18, 0), (.17, H*.5), (.155, H-.35), (.015, H+.1)], 12, (x, y, 0), (R.uniform(-1, 1), R.uniform(-1, 1), 0), 'wood', wob=.04, axis=2); lathe([(.167, 0), (.19, .02), (.19, .16), (.163, .18)], 8, (x, y, H-.52), m='s_iron', smooth=20)
    for x, z, w, h, r, m in ((-1.32, 1.35, 1.25, 2.3, 2, 's_rust'), (.02, 1.55, 1.3, 2.1, -3, 's_cream'), (1.33, 1.3, 1.25, 2.35, 2.5, 's_rust')): scrap.corr(w, h, TRS((x, -.27, z), (0, r, 0)), m, .13, .022, .012)
    for x, z, w, h, r in ((-1.5, .55, .85, .7, 5), (-.62, 2.05, .8, .6, -8), (.55, .75, .95, .75, 4), (1.45, 1.95, .7, .9, 9), (-.15, 1.35, .5, .45, 20)): scrap.patch(w, h, TRS((x, -.325, z), (R.uniform(-3, 3), r, 0)), .035, b=.008)
    for i in range(3): scrap.corr(1.3, 2.4, TRS((-1.33+1.33*i, .26, 1.4), (0, R.uniform(-3, 3), 180)), None, .13, .022, .012)
    for z in (.32, 2.62):
        for s in (-1, 1): box((4, .10, .22), (0, s*.33, z), (0, R.uniform(-.6, .6), 0), m='s_iron', b=.015); [cyl(.045, .04, (-1.8+.6*i, s*.39, z), (90, 0, 0), 's_iron', seg=6) for i in range(7)]
    sheet(lambda u, v: (.0+(u-.5)*1.1, -.40-.04*math.sin(u*9+v*3)*v, 2.55-v*1.2-.10*math.sin(math.pi*u)), 14, 14, .02, 'fabric_ochre'); scrap.cog(.42, .07, TRS((1.35, -.40, .85)), 14, 's_rust'); lathe([(.20, -.03), (.23, -.03), (.23, .03), (.20, .03), (.20, -.03)], 20, (1.35, -.44, .85), (90, 0, 0), m='amber')
    box((1.7, .04, .05), (-1.05, -.40, 2.78), m='amber', b=.01); box((.6, .04, .05), (1.3, -.40, 2.76), (0, 5, 0), m='amber', b=.01); cable((-1.9, -.40, 2.9), (0, -.40, 2.95), .10, .02); cable((0, -.40, 2.95), (1.9, -.40, 2.9), .14, .02)
    for s in (-1, 1): scrap.ibeam((s*1.4, .30, 2.6), (s*1.4, 1.5, .05), .14, 's_rust')
    [scrap.weld((x, -.36, z), (x+.02, -.36, z+.7), .018) for x, z in ((-.70, .5), (.68, 1.4))]
    [lathe([(0, 0), (.09, .02), (.1, .2), (0, .24)], 12, (x, -.35, 2.76), m='amber') for x in (-1.88, 1.88)]
def gate_orrun():
    op = 4.4
    for s in (-1, 1):
        x = s*(op/2+.45); tube([(x+s*.2, 0, -.05), (x+s*.35, 0, 2.0), (x+s*.1, 0, 4.2), (x-s*.9, 0, 5.8), (x-s*2.35, 0, 6.5)], [.42, .36, .30, .20, .03], 'bone', 18)
        for z, dx, r, m in ((.7, .27, 5, 's_rust'), (1.45, .31, 1, 's_iron'), (2.2, .34, -2, 's_teal'), (3.8, .15, -16, 's_rust')): lathe([(.36, -.18), (.48, -.14), (.48, .14), (.36, .18)], 8, (x+s*dx, 0, z), (0, s*r, 0), m, b=.02, smooth=20)
        [scrap.patch(.62, .8, TRS((x+s*.30, -.46, z), (0, R.uniform(-12, 12), 0)), .05, b=.01) for z in (1.1, 2.75)]
        lathe([(0, 0), (.95, 0), (.9, .25), (.6, .45), (0, .45)], 8, (x+s*.22, 0, 0), m='s_iron', b=.03, smooth=20); [scrap.patch(.55, .3, RZ_(x+s*.22, a) @ TRS((0, -.88, .16)), .04, b=.008) for a in (-50, 0, 45)]
        box((.10, .98, .7), (x+s*.34, 0, 2.95), m='amber', b=.02); lantern((x-s*.75, -.1, 5.55), s=1.6); scrap.ibeam((x+s*.4, .1, 2.6), (x+s*.6, 2.4, 0), .22, 's_rust'); banner(T(x+s*.35, -.54, 3.55), .75, 1.7, 'fabric_ochre')
    tube([(-1.8, 0, 6.35), (-.6, 0, 6.1), (.6, 0, 6.1), (1.8, 0, 6.35)], .09, 'rope', 10); scrap.pipe((-1.9, .1, 6.2), (1.9, .1, 6.2), .08, 's_rust')
    with track() as g: skull(Matrix.Scale(4.5, 4))
    group_xf(g.o, T(0, -.1, 5.75))
    for s in (-1, 1):
        with track() as g:
            w = op/2-.12; xc = -s*(op/4); top = 3.35
            for i in range(3): X = -s*(.40+i*.70); scrap.corr(.78, top-.1+R.uniform(-.2, .35), TRS((X, .0, top/2+.12), (0, R.uniform(-1.5, 1.5), 0)), ('s_rust', 's_teal', 's_rust', 's_cream', 's_rust', 's_iron')[i+(3 if s > 0 else 0)], .13, .024, .02)
            for z in (.45, 1.9, 3.1): [box((w, .08, .22), (xc, q*.12, z), m='s_iron', b=.015) for q in (-1, 1)]
            for X in (-s*.16, -s*(op/2-.18)): scrap.ibeam((X, 0, .08), (X, 0, top+.12), .18, 's_rust')
            scrap.ibeam((-s*.25, -.20, .6), (-s*(op/2-.25), -.20, 2.95), .13, 's_iron')
            for X, z, W, H, r in ((.7, 2.45, .8, .7, 7), (1.5, 1.2, .85, .75, -8), (.55, 1.0, .55, .5, 14)): scrap.patch(W, H, TRS((-s*X, -.185, z), (0, r*s, 0)), .035, b=.008); scrap.patch(W, H, TRS((-s*X, .185, z), (0, r*s, 180)), .035, b=.008)
            for i in range(6): X = -s*(.3+.32*i); lathe([(.07, 0), (.045, .25), (.006, .55), (0, .56)], 5, (X, -.12, top-.22), (R.uniform(-6, 6), R.uniform(-8, 8), 0), 's_rust', smooth=10)
            [box((w*.45, .03, .05), (xc-s*.35, q*.18, 1.9), m='amber', b=.008) for q in (-1, 1)]
            if s > 0: scrap.cog(.48, .09, TRS((-1.0, -.27, 1.9)), 16, 's_rust')
        group_xf(g.o, T(s*op/2, 0)); part(g.o, 'door_left' if s < 0 else 'door_right', (s*op/2, 0, 0))
def RZ_(x, a): return T(x, 0) @ RZ(a)
def turret_orrun():
    # siege pipe on a cart of girders
    for i in range(4):
        M = RZ(45+90*i); scrap.ibeam(M @ Vector((.2, 0, .95)), M @ Vector((1.45, 0, .08)), .22, ('s_rust', 's_mustard', 's_rust', 's_iron')[i]); lathe([(0, 0), (.30, 0), (.26, .10), (0, .14)], 8, M @ Vector((1.45, 0, 0)), m='s_iron', b=.015, smooth=20); scrap.pipe(M @ Vector((.45, 0, .3)), M @ Vector((1.2, 0, .32)), .05); tube([M @ Vector(v) for v in ((.45, 0, .2), (.95, 0, .75), (1.0, 0, 1.3), (.8, 0, 1.75))], [.08, .06, .045, .006], 's_rust', 8)
    lathe([(0, .55), (.45, .55), (.62, .75), (.62, 1.0), (.5, 1.1), (0, 1.1)], 8, m='s_iron', b=.02, smooth=20); lathe([(.60, .82), (.65, .82), (.65, .92), (.60, .92)], 8, m='amber'); [scrap.patch(.42, .34, RZ(22.5+a) @ TRS((0, -.60, .84), (0, R.uniform(-10, 10), 0)), .04, b=.008) for a in (0, 90, 135, 225, 315)]
    with track() as g:
        scrap.cog(.62, .14, TRS((0, 0, 1.17), (90, 0, 0)), 20, 's_rust')
        for s in (-1, 1):
            extrude([(-.42, 1.2), (.40, 1.2), (.24, 2.02), (-.20, 1.96)], .10, (s*.60, 0, 0), (0, 0, 90), 's_iron', b=.01, seg=1); scrap.patch(.6, .5, TRS((s*.665, .02, 1.5), (0, R.uniform(-9, 9), s*90)), .03, b=.006); cyl(.18, .24, (s*.62, 0, 1.85), (0, 90, 0), 's_rust', seg=8); scrap.cog(.17, .05, TRS((s*.77, 0, 1.85), (0, 0, 90)), 10, 's_iron')
        with track() as q:
            lathe([(0, -.95), (.30, -.92), (.44, -.75), (.46, -.2), (.40, -.1), (.40, .36), (.43, .38), (.43, .44), (.38, .46), (.38, .9), (.50, 1.0), (.54, 1.2), (.52, 1.40), (.37, 1.36), (.30, 1.2), (.30, .2), (0, .2)], 22, m='s_rust', b=.008); [lathe([(.42, -.05), (.49, -.03), (.49, .03), (.42, .05)], 18, (0, 0, z), m=m) for z, m in ((-.45, 's_steel'), (.1, 's_iron'), (.62, 's_steel'))]
            cyl(.28, .05, (0, 0, .3), m='amber', seg=24); [box((.05, .10, .30), (math.cos(a)*.40, math.sin(a)*.40, .24), (0, 0, math.degrees(a)), 'amber', b=.01) for a in [i*1.0472 for i in range(6) if i != 2]]
            for a, z, w, h in ((-1.9, -.35, .5, .5), (-1.2, .75, .4, .36), (.4, -.3, .5, .55), (1.7, .72, .45, .3), (2.8, -.35, .5, .5), (-2.7, .76, .4, .34)): scrap.patch(w, h, RZ(math.degrees(a)+90) @ TRS((0, -.455 if z < 0 else -.405, z), (0, R.uniform(-12, 12), 0)), .035, b=.006)
            for a in (.6, 2.54, -.6, -2.54): rod((math.cos(a)*.47, math.sin(a)*.47, .95), (math.cos(a)*.66, math.sin(a)*.66, 1.62), .045, 's_rust', r2=.006, seg=6)
            for a in (.2, 1.9, 3.6): scrap.weld((math.cos(a)*.40, math.sin(a)*.40, -.08), (math.cos(a+.1)*.39, math.sin(a+.1)*.39, .9), .018)
            tube([(.25, .40, -.6), (.42, .48, -.2), (.42, .46, .5), (.36, .30, .85)], .04, 's_copper', 10)
        group_xf(q.o, TRS((0, -.1, 1.85), (72, 0, 0)))
        for s in (-1, 1): ico((s*.75, .55, 1.35), .16, m='s_iron', sub=3, disp=0)
        box((1.5, .5, .06), (0, .75, 1.2), m='s_rust', b=.01); box((1.5, .04, .16), (0, 1.0, 1.28), (0, 2, 0), m='s_teal', b=.008); [ico((-.5+.33*i, .75, 1.38), .155, m='s_iron', sub=3, disp=0, smooth=80) for i in range(4)]; [cyl(.05, .02, (-.5+.33*i, .75, 1.53), m='amber', seg=12) for i in range(4)]
    part(g.o, 'head', (0, 0, 1.1))
def caravan_camp():
    # walking hauler platform with two tents, awning and hearth
    def runner(x, y, a):
        with track() as g: lathe([(0, 0), (.75, .0), (.9, .12), (.9, .3), (.6, .5), (0, .55)], 8, m='teal', b=.03, smooth=20); lathe([(.35, .02), (.62, .02), (.62, -.03), (.35, -.03)], 24, m='amber'); beam((0, 0, .4), (0, 1.1, 1.0), .3, .3, 'wood_dark', b=.03)
        group_xf(g.o, T(x, y, .12) @ RZ(a))
    for sx in (-1, 1): [runner(sx*3.9, y, sx*90) for y in (-3, 0, 3)]
    box((6.4, 9., .35), (0, 0, 1.05), m='wood_dark', b=.04); [box((.60, 9.1, .08), (-2.88+.64*i, 0, 1.26), m='wood', b=.015, jit=.004) for i in range(10)]; [box((.16, 9.2, .40), (s*3.2, 0, 1.12), m='teal', b=.04) for s in (-1, 1)]; [box((.03, 8.6, .06), (s*3.29, 0, 1.12), m='amber', b=.01) for s in (-1, 1)]
    r = tent(4.4, 5.6, 3.5, ribs=3); group_xf(r, T(0, 2.1, 1.3)); part(r, 'roof', (0, 2.1, 1.3))
    sheet(lambda u, v: (lambda x: (x, 4.25, 1.3+max(.02, v*3.45*max(0, math.sin(math.acos(max(-1, min(1, x/2.8)))))**.75)))((u-.5)*5.5), 30, 12, .025, 'hide')
    for s in (-1, 1): tube([(s*2.9, -4.2, 1.3), (s*3.05, -4.2, 3.0), (s*2.6, -4.0, 4.4)], [.14, .11, .07], 'bone', 12)
    sheet(lambda u, v: ((u-.5)*5.4, -4.05+v*4.0, 4.45-.55*math.sin(math.pi*u)*math.sin(math.pi*v)+.25*v), 22, 18, .025, 'fabric_ochre'); [lantern((x, -3.9, 4.25), s=1.1) for x in (-2.2, 0, 2.2)]
    # ramp, prow with skull, mast
    box((2.4, 2.4, .12), (0, -5.55, .66), (30, 0, 0), 'wood', b=.02); [box((2.4, .08, .05), (0, -4.7-.42*i, 1.17-.24*i), (30, 0, 0), 'teal', b=.01) for i in range(5)]
    with track() as g: skull(Matrix.Scale(6, 4))
    group_xf(g.o, T(0, 4.9, 1.3) @ RZ(180)); [tube([(s*1.4, 4.4, 1.0), (s*1.9, 5.4, 1.2), (s*1.3, 6.4, 2.0)], [.2, .16, .02], 'bone', 12) for s in (-1, 1)]
    rod((2.6, -.4, 1.2), (2.6, -.4, 7.2), .13, 'wood', r2=.07); sheet(lambda u, v: (2.6+.1+u*1.9*(1-.5*v), -.4+.12*math.sin(u*6)*u, 7.0-v*1.1), 16, 8, .015, 'fabric_red'); solar(T(-2.1, -.35, 4.75) if 0 else TRS((2.6, -.4, 5.2), (0, 0, 0), .8)); lathe([(0, 0), (.15, .02), (.17, .3), (0, .35)], 14, (2.6, -.4, 7.2), m='amber')
    # goods + hearth on deck, benches
    lathe([(0, 0), (.55, 0), (.6, .1), (.5, .25), (.38, .25), (.34, .12), (0, .12)], 8, (0, -1.9, 1.3), m='teal', b=.02, smooth=20); [ico((math.cos(i*2.4)*.17*(i > 0), -1.9+math.sin(i*2.4)*.17*(i > 0), 1.5), .12, m='ember', sub=2, facet=5, smooth=20) for i in range(6)]
    [pillow((.8, .7, .3), (math.cos(a)*1.4, -1.9+math.sin(a)*1.3, 1.45), (0, 0, math.degrees(a)+90), m, n=4) for a, m in ((.2, 'fabric_red'), (1.7, 'fur'), (2.9, 'fabric_ochre'), (4.4, 'hide'))]
    cargo(TRS((-2.3, -3.2, 1.3), (0, 0, 90)), (1.2, .9, .8), 'teal', 'orange', 'amber', 'wood_dark'); cargo(TRS((-2.3, -3.2, 2.12), (0, 0, 80)), (.9, .7, .55), 'white', 'blue'); [group_xf([o], T(2.4, -3.3+.6*i, 1.3)) for i in range(2) for o in (lambda t: t)(mk(canister, .26, .8, 'teal', 'orange', 'amber', False))]
    pillow((2.2, 1.5, .3), (-1.3, 3., 1.45), m='fur', n=5); pillow((2.2, 1.5, .3), (1.3, 3., 1.45), m='hide_red', n=5); camp_scrap()
def camp_scrap():
    for s in (-1, 1):
        for i in range(6): scrap.patch(R.uniform(1.2, 1.55), R.uniform(.5, .68), TRS((s*3.32, -3.75+1.5*i, 1.06), (0, R.uniform(-5, 5), s*90)), .05, b=.01)
        for i in range(3): scrap.corr(1.4, 1.2, TRS((s*2.95, .3+1.4*i, 1.9), (0, R.uniform(-3, 3), s*90)), None, .13, .022, .014)
        for y in (-3, 0, 3): scrap.ibeam((s*2.6, y, .95), (s*3.7, y, .62), .18, 's_rust'); scrap.cog(.30, .07, TRS((s*3.42, y+.75, 1.02), (0, 0, 90)), 12)
        scrap.pipe((s*3.05, -4.4, 1.55), (s*3.05, -1.0, 1.55), .05); [scrap.pipe((s*3.05, y, 1.25), (s*3.05, y, 1.95), .04, 's_iron') for y in (-3.2, -2.1, -1.0)]; scrap.pipe((s*3.05, -4.4, 1.95), (s*3.05, -1.0, 1.93), .04)
    for i in range(4): scrap.patch(1.5, .55, TRS((-2.3+1.55*i, -4.58, 1.05), (0, R.uniform(-4, 4), 0)), .05, b=.01)
    scrap.corr(5.2, 1.5, TRS((0, 4.52, 1.95), (0, 1, 180)), 's_rust', .13, .022, .014); [scrap.patch(.9, .8, TRS((x, 4.62, 2.0), (0, r_, 180)), .04, b=.01) for x, r_ in ((-1.6, 8), (1.5, -10))]
    for x in (-.8, .8): scrap.patch(1.0, 1.5, T(x, -5.55, .75) @ Matrix.Rotation(math.radians(-60), 4, 'X'), .03, b=.008)
def mk(fn, *a, **k):
    with track() as g: fn(*a, **k)
    return g.o

# ============================== TRADE HUB (Humans)
def trade_hub():
    W, D, z = 12., 8., .35; deck(W+1.2, D+1.2, z)
    for i in range(6):
        x = -5+2*i; h_wall(T(x, D/2, z) @ RZ(180), 2, 3., 'solid' if i % 2 else 'window', 'white' if i != 3 else 'blue')
    for s in (-1, 1):
        for j in range(4): h_wall(T(s*W/2, -3+2*j, z) @ RZ(s*90), 2, 3., ('window', 'solid')[j % 2], ('white', 'orange')[j == 2])
    h_wall(T(-5, -D/2, z), 2, 3., 'solid', 'orange'); h_wall(T(5, -D/2, z), 2, 3., 'solid', 'orange'); h_wall(T(-3, -D/2, z), 2, 3., 'window'); h_wall(T(3, -D/2, z), 2, 3., 'window')
    for sx in (-1, 1):
        for sy in (-1, 1): post(T(sx*W/2, sy*D/2, z), 3.3, w=.42)
        post(T(sx*2, -D/2, z), 3.3, w=.36)
    # portal
    extrude([(-2.1, 0), (-1.7, 0), (-1.7, 2.6), (-1.2, 3.0), (1.2, 3.0), (1.7, 2.6), (1.7, 0), (2.1, 0), (2.1, 2.9), (1.4, 3.5), (-1.4, 3.5), (-2.1, 2.9)], .9, (0, -D/2-.1, z), m='orange', b=.03); box((2.2, .05, .07), (0, -D/2-.57, z+3.1), m='whiteglow', b=.01); [box((3.6, .45, .13), (0, -D/2-.75-.42*i, .24-.14*i), m='iron_dark', b=.015) for i in range(2)]
    # interior: exchange counters + holo pillar
    for s in (-1, 1): extrude([(-.5, 0), (.4, 0), (.5, 1.0), (.35, 1.1), (-.5, 1.1)], 4.4, (s*3.2, .4, z), (0, 0, 90 if s < 0 else -90), 'white', b=.03) if 0 else box((.8, 4.2, 1.05), (s*3.2, .6, z+.52), m='white', b=.05); box((.9, 4.4, .07), (s*3.2, .6, z+1.08), m='graphite', b=.02); box((.03, 3.8, .06), (s*2.78, .6, z+.6), m='cyan', b=.008); [screen(.55, .36, (s*3.25, -.8+1.3*k, z+1.35), (0, 0, s*90)) for k in range(3)]
    lathe([(0, 0), (.9, 0), (.8, .3), (.5, .5), (.5, .8), (.7, .95), (0, .95)], 8, (0, .8, z), m='graphite', b=.03, smooth=20); lathe([(.35, 1.0), (.45, 1.6), (.35, 2.3)], 24, (0, .8, z), m='cyan'); [cargo(TRS((x, 3., z), (0, 0, a)), (1., .7, .6), m, 'orange', 'amber') for x, a, m in ((-4.8, 4, 'white'), (-3.4, -6, 'graphite'), (4.6, 8, 'white'))]
    with track() as g:
        zt = z+3.08; box((W+.6, D+.6, .2), (0, 0, zt+.1), m='graphite', b=.05); [plateY(1.92, 1.92, .08, (-5+2*i, -3+2*j, zt+.23), (90, 0, 0), ('white', 'white', 'white', 'blue')[(i*3+j*2) % 4], c=.22, b=.02) for i in range(6) for j in range(4)]
        box((5., 4., 1.7), (0, .8, zt+1.1), m='graphite', b=.06)
        for q in range(4):
            M = T(0, .8, zt+1.1) @ RZ(90*q); L, off = ((5., 2.) if q % 2 == 0 else (4., 2.5)); [plateY(L/2-.15, 1.4, .08, (s*L/4, -off-.02, 0), m='white', c=.2, M=M) for s in (-1, 1)]; box((L*.8, .05, .30), (0, -off-.07, .2), m='glass', b=.01, M=M); box((L*.8, .04, .04), (0, -off-.08, -.1), m='cyan', b=.006, M=M)
        plateY(5.2, 4.2, .14, (0, .8, zt+2.0), (90, 0, 0), 'blue', c=.5, b=.03); solar(T(-4.6, 2.2, zt+.25), 2., 1.4); solar(T(-4.6, .4, zt+.25), 2., 1.4); solar(T(-4.6, -1.4, zt+.25), 2., 1.4); hvac(T(4.4, 2.2, zt+.25)); hvac(T(4.4, .8, zt+.25)); dish(T(4.6, -1.6, zt+.25), 1.1); antenna(T(-1.8, 2., zt+2.05), 3.6); antenna(T(-1.2, 2.3, zt+2.05), 2.4); dish(T(1.5, 1.8, zt+2.05), .7)
        # signage: exchange glyph ring
        with track() as q:
            lathe([(.78, -.08), (1., -.08), (1., .08), (.78, .08), (.78, -.08)], 40, rot=(90, 0, 0), m='graphite', b=.01); lathe([(.82, -.10), (.94, -.10), (.94, -.085), (.82, -.085)], 40, rot=(90, 0, 0), m='amber'); st = [(math.sin(6.2832*i/8)*(.62 if i % 2 == 0 else .2), math.cos(6.2832*i/8)*(.62 if i % 2 == 0 else .2)) for i in range(8)]; extrude(st, .10, m='amber', b=.01); [beam((s*.7, 0, -.7), (s*.7, .5, -1.4), .08, .08, 'graphite') for s in (-1, 1)]
        group_xf(q.o, T(0, -D/2-.1, zt+1.45)); [glow((-W/2+.4, s*(D/2+.31), zt+.1), (W/2-.4, s*(D/2+.31), zt+.1), .07, 'whiteglow') for s in (-1, 1)]
    part(g.o, 'roof', (0, 0, z+3))
    # street stalls
    for s in (-1, 1):
        x = s*4.2; y = -D/2-1.8; box((2.6, .9, .9), (x, y, .45), m='graphite', b=.04); box((2.7, 1.0, .06), (x, y, .93), m='alu', b=.015); [plateY(.75, .6, .05, (x-.85+.85*i, y-.46, .45), m=('orange', 'white', 'orange')[i], c=.1) for i in range(3)]; [rod((x+q*1.25, y+.4, 0), (x+q*1.25, y+.4, 2.5), .035, 'iron') for q in (-1, 1)]
        sheet(lambda u, v, x=x, y=y: (x+(u-.5)*2.9, y+.5-v*1.7, 2.5-.35*v-.10*math.sin(math.pi*u)*math.sin(math.pi*v)), 16, 10, .02, 'fabric_blue'); [cargo(TRS((x-.8+.8*i, y, .96), (0, 0, R.uniform(-15, 15))), (.42, .32, .28), ('white', 'orange', 'graphite')[i], 'blue') for i in range(3)]; box((2.3, .04, .04), (x, y-.3, 2.12), m='whiteglow', b=.008)

# ============================== FUNCTIONAL BUILDINGS (shared frontier tech)
def bed():
    extrude([(-1.08, .10), (1.08, .10), (1.15, .30), (1.08, .42), (-1.08, .42), (-1.15, .30)], .98, m='graphite', b=.03); [box((.2, 1.0, .12), (s*.8, 0, .06), m='iron_dark', b=.02) for s in (-1, 1)]; [plateY(1.5, .20, .04, (0, s*.49, .26), m='white', c=.05) for s in (-1, 1)]; [box((1.2, .02, .025), (0, s*.515, .37), m='cyan', b=.004) for s in (-1, 1)]
    pillow((2.05, .90, .20), (0, 0, .50), m='fabric', n=6, wr=.015); pillow((.36, .66, .14), (-.78, 0, .64), m='white' if 0 else 'fabric', n=3.4, wr=.05)
    sheet(lambda u, v: (-.38+u*1.42, (v-.5)*1.10*(1-.02*math.sin(u*12)), .625+.022*mnoise.noise(Vector((u*7, v*5, 2)))+.012*math.sin(u*17+v*6)-(.20 if abs(v-.5) > .44 else 0)*(abs(v-.5)-.44)/.06*1.), 46, 34, .018, 'fabric_blue'); sheet(lambda u, v: (-.44+u*.24, (v-.5)*1.08, .655+.01*math.sin(v*14)-(.16 if abs(v-.5) > .44 else 0)*(abs(v-.5)-.44)/.06), 8, 34, .02, 'fabric')
    extrude([(-.50, .1), (.50, .1), (.50, .95), (.34, 1.12), (-.34, 1.12), (-.50, .95)], .12, (-1.12, 0, 0), (0, 0, 90), 'white', b=.025); box((.03, .6, .05), (-1.05, 0, .98), m='whiteglow', b=.008); beam((-1.10, .42, 1.0), (-.85, .42, 1.25), .04, .04, 'iron'); box((.24, .10, .05), (-.76, .42, 1.25), m='graphite', b=.015); box((.18, .06, .01), (-.76, .42, 1.222), m='whiteglow', b=.002); screen(.22, .15, (-.98, -.40, .86), (0, 0, 90))
def bench_body(w, d, h, m='white', acc='orange'):
    box((w, d, .07), (0, 0, h-.035), m='alu', b=.015); 
    for s in (-1, 1): extrude([(-d/2+.04, 0), (d/2-.04, 0), (d/2-.04, h-.07), (-d/2+.04, h-.07)], w*.24, (s*w*.36, 0, 0), (0, 0, 90), 'graphite', b=.02); [plateY(w*.20, (h-.2)/3-.02, .03, (s*w*.36, -d/2+.03, .10+(h-.2)/3*(i+.5)), m=(m, acc, m)[i], c=.03) for i in range(3)]; [box((w*.09, .03, .018), (s*w*.36, -d/2+.0, .10+(h-.2)/3*(i+.72)), m='iron', b=.004) for i in range(3)]
    box((w*.5, .05, h*.6), (0, d/2-.1, h*.5), m='graphite', b=.01)
def robot_arm(p, pose, m='orange', s=1., tip='cyan'):
    """pose = list of (dx,dz) joints in the XZ plane rotated by yaw."""
    yaw, J = pose; 
    with track() as g:
        lathe([(0, 0), (.16, 0), (.15, .06), (.10, .10), (.10, .20), (0, .20)], 20, m='graphite', b=.008); P_ = [Vector((0, 0, .2))]
        for dx, dz in J: P_.append(P_[-1]+Vector((dx, 0, dz)))
        for i, (a, b) in enumerate(zip(P_, P_[1:])): r = .075-.014*i; beam(a, b, r*1.5, r*1.7, m, b=.015); beam(a+Vector((0, r, 0)), b+Vector((0, r, 0)), .012, .03, 'graphite'); cyl(r*1.05, r*2.6, a, (90, 0, 0), 'graphite', seg=20); cyl(r*.5, r*2.7, a, (90, 0, 0), tip, seg=16)
        e = P_[-1]; cyl(.045, .08, e, (90, 0, 0), 'graphite', seg=16); rod(e, e+Vector((0, 0, -.13)), .025, 'iron', r2=.012); cyl(.010, .03, e+Vector((0, 0, -.14)), m=tip, seg=10)
        tube([P_[0]+Vector((-.05, .08, 0)), P_[1]+Vector((-.08, .08, .08)), P_[-1]+Vector((0, .05, .05))], .012, 'rubber', 8)
    return group_xf(g.o, TRS(p, (0, 0, yaw), s))
def workbench():
    bench_body(2.2, .95, .95); extrude(chamf(2.2, .8, .1), .06, (0, .42, 1.42), m='graphite', b=.012); box((1.9, .10, .06), (0, .36, 1.86), m='graphite', b=.015); box((1.8, .06, .012), (0, .34, 1.825), m='whiteglow', b=.003)
    robot_arm((.75, .15, .95), (160, [(.18, .38), (.42, .05), (.14, -.22)])); 
    [box((.03, .02, .26-.03*(i % 3)), (-.85+.14*i, .37, 1.45), m=('steel', 'iron', 'copper')[i % 3], b=.006) for i in range(6)]; [box((.05, .035, .10), (-.85+.14*i, .37, 1.30), m=('orange', 'rubber')[i % 2], b=.01) for i in range(6)]; screen(.42, .28, (.35, .37, 1.45))
    box((.34, .20, .06), (-.72, -.05, .98), m='iron_dark', b=.012); box((.10, .20, .14), (-.82, -.05, 1.07), m='iron', b=.015); box((.06, .18, .12), (-.64, -.05, 1.06), m='iron', b=.015); rod((-.64, -.05, 1.05), (-.42, -.05, 1.05), .015, 'steel'); rod((-.42, -.13, 1.05), (-.42, .03, 1.05), .010, 'steel')
    extrude([(-.20, .0), (.12, .0), (.20, .03), (.12, .07), (-.20, .06)], .045, (.12, -.12, .985), (90, 0, 12), 'graphite', b=.006); [cyl(.03, .012, (.05+.07*i, -.3, .956), m='copper', seg=16) for i in range(3)]; box((.34, .26, .012), (-.2, -.18, .957), (0, 0, 8), 'iron', b=.003); cell((.95, -.3, .99), r=.035, h=.12)
def research_bench():
    bench_body(2.2, 1.0, .92, 'white', 'blue'); lathe([(0, 0), (.36, 0), (.36, .04), (.30, .07), (0, .07)], 8, (0, -.02, .92), m='graphite', b=.008, smooth=20); lathe([(.24, .07), (.28, .07), (.28, .085), (.24, .085)], 32, (0, -.02, .92), m='cyan')
    # hologram: wireframe planet
    for i in range(6): lathe([(.20, -.0022), (.2044, 0), (.20, .0022), (.1965, 0), (.20, -.0022)], 40, (0, -.02, 1.28), (90, 0, i*30), 'cyan')
    for z in (-.12, 0, .12): r = math.sqrt(.04-z*z); lathe([(r, -.0022), (r+.004, 0), (r, .0022), (r-.004, 0), (r, -.0022)], 40, (0, -.02, 1.28+z), m='cyan')
    ico((0, -.02, 1.28), .07, m='cyan', sub=3, disp=.1); [screen(.62, .42, (x, .40, 1.45), (0, 0, -a)) for x, a in ((-.70, -14), (0, 0), (.70, 14))]; [rod((x, .43, .92), (x, .43, 1.25), .02, 'iron') for x in (-.7, 0, .7)]
    for i in range(5): cyl(.022, .14, (.62+.07*i, .05, 1.0), m=('green', 'amber', 'cyan', 'green', 'redglow')[i], seg=14); cyl(.026, .02, (.62+.07*i, .05, 1.075), m='graphite', seg=14)
    box((.42, .10, .04), (.76, .05, .94), m='graphite', b=.01); box((.24, .22, .08), (-.78, -.05, .96), m='graphite', b=.015); cyl(.035, .24, (-.78, .0, 1.12), (20, 0, 0), 'white', seg=16); cyl(.022, .10, (-.78, .05, 1.27), (20, 0, 0), 'black', seg=14); box((.30, .21, .008), (.35, -.32, .925), (0, 0, 14), 'glass', b=.003); box((.26, .17, .003), (.35, -.32, .930), (0, 0, 14), 'screen', b=0); ico((-.42, -.3, .96), (.07, .06, .05), m=ore('copper'), sub=3, facet=7, smooth=28)
def medical_station():
    lathe([(0, 0), (.42, 0), (.40, .10), (.20, .18), (.18, .62), (0, .62)], 8, (0, 0, 0), m='graphite', b=.02, smooth=20); extrude([(-1.05, .62), (1.05, .62), (1.08, .72), (-1.08, .72)], .78, m='white', b=.025); pillow((1.95, .70, .12), (0, 0, .77), m='rubber' if 0 else 'fabric_blue', n=7, wr=.01); pillow((.32, .5, .10), (-.78, 0, .87), m='fabric', n=3.5, wr=.03); [box((1.6, .02, .03), (0, s*.40, .67), m='green', b=.005) for s in (-1, 1)]
    extrude([(-.55, 0), (.55, 0), (.55, 1.5), (.38, 1.75), (-.38, 1.75), (-.55, 1.5)], .30, (0, .80, 0), m='white', b=.03); screen(.62, .42, (0, .63, 1.40)); box((.30, .02, .09), (0, .64, .98), m='green', b=.005); box((.09, .02, .30), (0, .64, .98), m='green', b=.005)
    robot_arm((-.62, .74, 1.1), (-52, [(.15, .55), (.55, .12), (.12, -.30)]), 'white', .9, 'green'); robot_arm((.62, .74, 1.1), (-128, [(.12, .50), (.42, .10), (.10, -.25)]), 'white', .9, 'green')
    lathe([(0, 0), (.30, 0), (.33, .04), (.24, .09), (0, .10)], 28, (0, .05, 2.05), m='white'); lathe([(.10, -.004), (.27, -.004), (.27, .004), (.10, .004)], 28, (0, .05, 2.045), m='whiteglow'); tube([(0, .80, 1.7), (0, .75, 2.25), (0, .3, 2.35), (0, .05, 2.14)], .035, 'graphite', 12)
    rod((1.2, .45, 0), (1.2, .45, 1.9), .018, 'steel'); lathe([(0, 0), (.22, 0), (.20, .03), (0, .05)], 5, (1.2, .45, 0), m='graphite'); [cyl(.045, .18, (1.2+s*.11, .45, 1.70), m='green' if s > 0 else 'redglow', seg=16) for s in (-1, 1)]; rod((1.07, .45, 1.86), (1.33, .45, 1.86), .01, 'steel'); cable((1.09, .45, 1.6), (.5, .2, .80), .25, .006, 'rubber'); cargo(T(-1.3, .5), (.6, .5, .7), 'white', 'white', 'green')
def training_dummy():
    lathe([(0, 0), (.60, 0), (.56, .10), (.30, .16), (.12, .20), (.09, .75), (0, .75)], 8, m='graphite', b=.02, smooth=20); lathe([(.42, .125), (.47, .118), (.47, .13), (.42, .14)], 40, m='amber'); [box((.34, .10, .05), (math.cos(a)*.62, math.sin(a)*.62, .025), (0, 0, math.degrees(a)), 'iron_dark', b=.01) for a in (.785, 2.356, 3.927, 5.498)]
    cyl(.06, .3, (0, 0, .82), m='iron', seg=16); [lathe([(.06, -.012), (.085, 0), (.06, .012)], 18, (0, 0, .75+.045*i), m='rubber') for i in range(5)]
    extrude([(-.17, .92), (.17, .92), (.20, 1.05), (.27, 1.42), (.20, 1.56), (-.20, 1.56), (-.27, 1.42), (-.20, 1.05)], .26, m='rubber', b=.05, seg=4); extrude([(-.13, 1.18), (.13, 1.18), (.22, 1.36), (.19, 1.50), (-.19, 1.50), (-.22, 1.36)], .05, (0, -.135, 0), m='white', b=.012); extrude([(-.12, .96), (.12, .96), (.14, 1.14), (-.14, 1.14)], .05, (0, -.130, 0), m='white', b=.012)
    lathe([(.055, 0), (.085, 0), (.085, .008), (.055, .008)], 32, (0, -.160, 1.35), (90, 0, 0), 'redglow'); cyl(.025, .01, (0, -.163, 1.35), (90, 0, 0), 'redglow', seg=20); cyl(.05, .12, (0, 0, 1.60), m='iron', seg=14); extrude([(-.085, 1.64), (.085, 1.64), (.11, 1.74), (.10, 1.87), (.05, 1.92), (-.05, 1.92), (-.10, 1.87), (-.11, 1.74)], .19, m='graphite', b=.03, seg=3); box((.15, .02, .03), (0, -.098, 1.79), m='amber', b=.005)
    for s in (-1, 1): cyl(.07, .12, (s*.29, 0, 1.45), (0, 90, 0), 'graphite', seg=18); rod((s*.34, 0, 1.45), (s*.66, -.12, 1.40), .042, 'iron'); [lathe([(.045, -.03), (.068, -.025), (.068, .025), (.045, .03)], 16, Vector((s*.34, 0, 1.45)).lerp(Vector((s*.66, -.12, 1.40)), t), (0, 90, 0), 'rubber', b=.004) for t in (.35, .65)]; pillow((.16, .14, .14), (s*.70, -.13, 1.39), m='fabric_red', n=3)
    screen(.20, .14, (.0, .36, .95), (-20, 0, 180)); rod((0, .30, .12), (0, .38, .9), .018, 'iron')
def storage():
    W, D, H = 3.0, 1.1, 2.4
    for x in (-W/2, 0, W/2):
        for y in (-D/2, D/2): box((.09, .09, H), (x, y, H/2), m='orange', b=.012); box((.18, .18, .03), (x, y, .015), m='iron_dark', b=.006); [box((.035, .096, .05), (x, y, .3+.25*k), m='black', b=.004) for k in range(8)]
        beam((x, -D/2, .3), (x, D/2, 1.2), .03, .05, 'graphite'); beam((x, D/2, 1.3), (x, -D/2, 2.2), .03, .05, 'graphite')
    for z in (.18, .98, 1.78): [box((W, .06, .11), (0, s*D/2, z), m='graphite', b=.012) for s in (-1, 1)]; [box((W/9-.02, D, .025), (-W/2+(i+.5)*W/9, 0, z+.06), m='iron', b=.005) for i in range(9)]; box((W-.2, .02, .02), (0, -D/2-.035, z), m='amber', b=.003)
    L = [(-1.02, .25, .75, .8, .62, 'white', 'blue', 'cyan'), (-.33, .25, .55, .8, .5, 'graphite', 'orange', 'amber'), (.45, .25, .7, .8, .66, 'white', 'white', 'cyan'), (1.1, .25, .5, .7, .45, 'orange', 'graphite', 'amber'), (-.75, 1.05, 1.2, .8, .52, 'graphite', 'blue', 'cyan'), (.45, 1.05, .6, .7, .5, 'white', 'orange', 'amber'), (1.05, 1.05, .5, .6, .4, 'white', 'blue', 'cyan'), (-1., 1.85, .7, .7, .45, 'white', 'orange', 'amber'), (.85, 1.85, .95, .75, .5, 'graphite', 'white', 'cyan')]
    [cargo(TRS((x, 0, z), (0, 0, R.uniform(-3, 3))), (w, d, h), a, b, c) for x, z, w, d, h, a, b, c in L]; [group_xf(mk(canister, .15, .42, 'blue', 'graphite', 'cyan', False), T(-.2+.36*i, .1, 1.85)) for i in range(2)]; box((W+.2, D+.2, .06), (0, 0, H+.02), m='graphite', b=.02); plateY(W, D, .04, (0, 0, H+.07), (90, 0, 0), 'white', c=.2)
def kitchen():
    bench_body(2.4, .9, .92); box((2.4, .16, 1.0), (0, .40, 1.40), m='white', b=.03); extrude([(-.42, 2.0), (.42, 2.0), (.30, 2.35), (-.30, 2.35)], .75, (-.55, .08, 0), m='graphite', b=.03); box((.6, .5, .02), (-.55, .05, 1.995), m='whiteglow', b=.004); lathe([(0, 2.3), (.12, 2.3), (.12, 2.9), (.18, 2.95), (.18, 3.0), (0, 3.02)], 16, (-.55, .2, 0), m='iron')
    [(lathe([(0, 0), (.17, 0), (.17, .015), (0, .015)], 28, (x, -.05, .92), m='black'), lathe([(.06, .015), (.075, .015), (.075, .019), (.06, .019)], 28, (x, -.05, .92), m='plasma'), lathe([(.11, .015), (.135, .015), (.135, .019), (.11, .019)], 28, (x, -.05, .92), m='plasma')) for x in (-.78, -.34)]
    lathe([(0, 0), (.13, 0), (.15, .02), (.15, .18), (.16, .19), (.14, .19), (.135, .03), (0, .03)], 28, (-.78, -.05, .94), m='steel'); cyl(.134, .005, (-.78, -.05, 1.08), m=mat('soup', 'noise', '#8a4818', '#5a2a0e', 14, (.1, .25), bump=.3, bdist=.003), seg=28); tube([(-.70, -.05, 1.07), (-.60, -.02, 1.22), (-.52, .02, 1.30)], .008, 'steel', 8); [tube([(-.78+s*.15, -.08, 1.10), (-.78+s*.20, -.05, 1.11), (-.78+s*.15, -.02, 1.10)], .009, 'rubber', 8) for s in (-1, 1)]
    box((.55, .42, .02), (.45, -.02, .925), m='black', b=.004); lathe([(0, .0), (.17, .0), (.20, .012), (.20, .02), (.165, .01), (0, .008)], 4, (.45, -.02, .925), m='steel') if 0 else None; tube([(.45, .22, .92), (.45, .22, 1.18), (.45, .10, 1.24), (.45, .02, 1.14)], .016, 'steel', 12); box((.36, .26, .02), (.95, -.08, .93), (0, 0, 6), 'wood', b=.006); ico((.92, -.08, .98), (.09, .06, .045), m='crust_' if 0 else 'hide', sub=3, disp=.1); extrude([(-.10, -.014), (.06, -.016), (.10, .010), (-.10, .014)], .003, (1.06, -.12, .943), (90, 0, 70), 'steel', b=.0005)
    screen(.32, .2, (.18, .30, 1.62)); [cyl(.045, .16, (.55+.12*i, .28, 1.62), m=('grain', 'leaf', 'cyan', 'amber')[i], seg=16) for i in range(4)]; [cyl(.049, .025, (.55+.12*i, .28, 1.71), m='graphite', seg=16) for i in range(4)]; box((.62, .16, .025), (.74, .27, 1.53), m='graphite', b=.006); plateY(.5, .5, .03, (0, -.44, .45), m='black', c=.06); box((.34, .02, .24), (0, -.46, .47), m='ember', b=.005); [box((.36, .015, .012), (0, -.475, .38+.06*i), m='iron', b=.002) for i in range(4)]
def loom():
    # fabricator loom: fibre in, woven cloth out
    for s in (-1, 1): extrude([(-.75, 0), (.75, 0), (.68, .3), (.45, .5), (.45, 1.55), (.25, 1.8), (-.35, 1.8), (-.50, 1.5), (-.50, .5), (-.70, .3)], .14, (s*.95, 0, 0), (0, 0, 90), 'white', b=.03); plateY(.4, .6, .03, (s*1.03, -.02, 1.15), (0, 0, s*90), 'blue', c=.08); box((.02, .04, .7), (s*1.027, .32, 1.1), m='cyan', b=.005)
    with track() as g: lathe([(.24, -.80), (.24, .80)], 28, m='fabric_red'); [lathe([(0, 0), (.31, 0), (.31, .03), (0, .03)], 28, (0, 0, s*.81-(.03 if s < 0 else 0)), m='graphite', b=.005) for s in (-1, 1)]
    group_xf(g.o, TRS((0, -.52, .42), (0, 90, 0))); cyl(.09, 1.76, (0, .34, 1.62), (0, 90, 0), 'alu', seg=20); cyl(.07, 1.76, (0, -.44, 1.02), (0, 90, 0), 'alu', seg=20)
    [tube([(-.78+i*.026, .34, 1.71), (-.78+i*.026, .0, 1.42), (-.78+i*.026, -.20, 1.23)], .0035, 'fabric', 4, n=2) for i in range(61)]; sheet(lambda u, v: ((u-.5)*1.56, -.20-.24*min(1, v*2.2)-.06*max(0, v-.45), 1.23-.14*min(1, v*2.2)-.45*max(0, v-.45)/.55), 8, 14, .008, 'fabric_red')
    box((1.76, .14, .10), (0, -.02, 1.52), m='graphite', b=.02); box((1.66, .05, .16), (0, -.12, 1.30), m='graphite', b=.015); box((1.6, .02, .02), (0, -.155, 1.30), m='cyan', b=.004); box((.26, .16, .14), (.30, -.02, 1.63), m='orange', b=.025); [cyl(.012, .16, (.22+.05*i, -.04, 1.50), m='steel', seg=8) for i in range(4)]
    for i in range(6): x = -.70+.28*i; lathe([(0, 0), (.05, 0), (.05, .01), (.075, .02), (.075, .15), (.05, .16), (.05, .17), (0, .17)], 18, (x, .30, 1.80), m=('fabric', 'fabric_ochre', 'fabric_blue', 'fabric', 'fabric_red', 'fabric')[i]); cyl(.018, .24, (x, .30, 1.90), m='iron', seg=10)
    box((1.8, .4, .06), (0, .3, 1.77), m='graphite', b=.015); box((1.76, .5, .35), (0, .15, .25), m='graphite', b=.03); vent(.6, .18, (0, -.11, .27)); screen(.28, .2, (.95, -.60, 1.35), (0, 0, 0)); rod((.95, -.56, .5), (.95, -.56, 1.3), .02, 'iron')
def smelter():
    # induction smelter with pouring channel
    lathe([(0, 0), (1.5, 0), (1.5, .18), (1.35, .28), (0, .28)], 8, m='concrete', b=.05, smooth=20); lathe([(0, .25), (1.05, .25), (1.12, .5), (1.12, 1.0), (.98, 1.15), (.98, 1.75), (1.1, 1.9), (1.1, 2.2), (.75, 2.75), (.55, 2.85), (.5, 2.85), (.5, 2.55), (0, 2.55)], 24, m='gunmetal', b=.02); cyl(.5, .05, (0, 0, 2.62), m='ember', seg=28)
    for i in range(12): a = i*.5236+.26; box((.10, .16, .62), (math.cos(a)*1.0, math.sin(a)*1.0, 1.45), (0, 0, math.degrees(a)+90), 'white' if i % 3 else 'orange', b=.02)
    lathe([(.985, 1.22), (1.03, 1.22), (1.03, 1.68), (.985, 1.68)], 40, m='plasma'); [lathe([(1.12, -.04), (1.20, -.03), (1.20, .03), (1.12, .04)], 32, (0, 0, z), m='copper') for z in (.58, .70, .82, .94)]
    box((.8, .5, .7), (0, -1.05, .75), m='graphite', b=.04); extrude(chamf(.5, .42, .1), .08, (0, -1.32, .80), m='ember', b=.01); extrude([(-.36, -.30), (.36, -.30), (.36, .30), (-.36, .30)], .06, (0, -1.31, .8), m='iron_dark', b=.01) if 0 else None; box((.42, 1.0, .12), (0, -1.75, .45), (10, 0, 0), 'graphite', b=.02); box((.24, 1.0, .03), (0, -1.76, .51), (10, 0, 0), 'ember', b=.005)
    [box((.62, .32, .16), (0, -2.35-.36*i, .10), m='iron_dark', b=.02) for i in range(2)]; [box((.50, .20, .02), (0, -2.35-.36*i, .185), m='ember' if i == 0 else 'iron', b=.004) for i in range(2)]
    lathe([(0, 0), (.26, 0), (.26, 1.5), (.34, 1.6), (.34, 1.75), (.24, 1.75), (.24, 1.5), (0, 1.5)], 20, (1.25, .75, 1.8), m='iron'); tube([(.75, .45, 2.4), (1.05, .62, 2.3), (1.25, .75, 1.9)], .2, 'iron', 16); lathe([(0, 0), (.42, 0), (.45, .1), (.45, 1.5), (.35, 1.75), (0, 1.8)], 22, (-1.45, .85, .1), m='white', b=.01); lathe([(.452, .7), (.47, .7), (.47, .85), (.452, .85)], 22, (-1.45, .85, .1), m='amber'); tube([(-1.45, .85, 1.9), (-1.4, .8, 2.15), (-.9, .5, 2.15), (-.8, .45, 2.1)], .06, 'copper', 12)
    beam((1.5, -.6, .3), (1.5, -.6, 1.3), .08, .08, 'graphite'); screen(.36, .26, (1.5, -.66, 1.35)); [beam((-.9, .8+.3*i-.15, 0), (-.55, .4+.3*i, 2.7), .05, .05, 'iron') for i in range(2)]; [rod((-1.0+.04*k, .7, .3+.26*k), (-.95+.04*k, 1.0, .3+.26*k), .018, 'iron') for k in range(9)] if 0 else None
def farm():
    # climate-controlled soil bed 6x4, wheat + herbs, light booms
    W, D = 6., 4.
    for s in (-1, 1): box((W+.2, .14, .42), (0, s*D/2, .21), m='white', b=.03); box((.14, D, .42), (s*W/2, 0, .21), m='white', b=.03); box((W-.6, .02, .03), (0, s*(D/2+.075), .30), m='green', b=.004)
    for sx in (-1, 1):
        for sy in (-1, 1): box((.3, .3, .5), (sx*W/2, sy*D/2, .25), m='graphite', b=.04)
    sheet(lambda u, v: ((u-.5)*(W-.1), (v-.5)*(D-.1), .28+.055*math.cos(v*math.pi*2*7)+.02*mnoise.noise(Vector((u*16, v*12, 0)))), 30, 70, .02, 'soil')
    for r in range(7):
        y = -1.68+r*.56
        if r in (3,): [herbplant(TRS((-2.6+i*.58, y, .30), (0, 0, R.uniform(0, 360)), .8), 5, .34) for i in range(10)]; continue
        for i in range(44):
            x = -2.75+i*.128+R.uniform(-.03, .03); h = R.uniform(.62, .82); dx, dy = R.uniform(-.07, .07), R.uniform(-.07, .07); yy = y+R.uniform(-.05, .05); tube([(x, yy, .28), (x+dx*.3, yy+dy*.3, .28+h*.6), (x+dx, yy+dy, .28+h)], [.005, .003], 'grain', 4, n=2)
            for k in range(5): a = k*2.2; ico((x+dx+math.cos(a)*.010, yy+dy+math.sin(a)*.010, .28+h+k*.028), (.024, .024, .036), m='grain', sub=1, disp=0, smooth=80)
            for k in range(2): a = R.uniform(0, 6.28); b = .28+h*(.25+.3*k); vs = [Vector((x, yy, b)), Vector((x+math.cos(a)*.10-math.sin(a)*.008, yy+math.sin(a)*.10+math.cos(a)*.008, b+.14)), Vector((x+math.cos(a)*.24, yy+math.sin(a)*.24, b+.06))]; me = bpy.data.meshes.new('l'); me.from_pydata(vs, [], [(0, 1, 2)]); link(me, 'l', 'leaf_dry')
    for x in (-W/2-.02, W/2+.02):
        rod((x, 0, .3), (x, 0, 2.3), .05, 'graphite'); box((.16, .3, .2), (x, 0, 2.3), m='white', b=.03)
    [box((W+.1, .10, .08), (0, y, 2.32), m='graphite', b=.02) for y in (-.9, 0, .9)]; [box((W-.6, .06, .015), (0, y, 2.272), m='whiteglow', b=.003) for y in (-.9, .9)]; [box((.08, 1.9, .06), (s*(W/2-.1), 0, 2.32), m='graphite', b=.015) for s in (-1, 1)]; [lathe([(0, 0), (.03, .02), (.015, .06), (.015, .12)], 10, (-2.5+i, 0, 2.17), m='copper') for i in range(6)]
    group_xf(mk(canister, .38, 1.3, 'blue', 'graphite', 'cyan', False), T(-W/2-.62, -1.2)); tube([(-W/2-.62, -1.2, 1.32), (-W/2-.6, -1.1, 1.7), (-W/2-.2, -.5, 1.9), (-W/2, -.05, 2.1)], .035, 'rubber', 10); beam((W/2+.35, -1.4, 0), (W/2+.35, -1.4, 1.1), .08, .08, 'graphite'); screen(.34, .24, (W/2+.35, -1.46, 1.2))
def mine():
    # autonomous drill rig over a shaft, with conveyor and ore bin
    lathe([(1.0, -.02), (1.25, .16), (1.7, .12), (2.5, .0)], 28, m='earth', wob=.12); lathe([(0, -.0), (1.05, -.0)], 28, m='black') if 0 else cyl(1.1, .04, (0, 0, .0), m='soil', seg=28)
    lathe([(1.0, .0), (1.3, .0), (1.3, .35), (1.18, .45), (1.0, .45), (1.0, 0)], 8, m='concrete', b=.03, smooth=20); [box((.34, .10, .06), (math.cos(a)*1.12, math.sin(a)*1.12, .46), (0, 0, math.degrees(a)+90), 'amber' if i % 2 else 'black', b=.01) for i, a in enumerate([k*.7854 for k in range(8)])]
    for sx in (-1, 1):
        for sy in (-1, 1): beam((sx*1.75, sy*1.75, .1), (sx*.42, sy*.42, 4.6), .20, .20, 'orange', b=.03); lathe([(0, 0), (.38, 0), (.34, .12), (0, .2)], 8, (sx*1.78, sy*1.78, 0), m='graphite', b=.02, smooth=20)
    for z, k in ((1.6, 1.32), (3.0, .90)):
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): beam((a[0]*k, a[1]*k, z), (b[0]*k, b[1]*k, z), .10, .12, 'graphite', b=.015)
    for a, b in (((-1, -1), (1, -1)), ((1, 1), (-1, 1))): beam((a[0]*1.32, a[1]*1.32, 1.6), (b[0]*.9, b[1]*.9, 3.0), .06, .06, 'graphite'); beam((b[0]*1.32, b[1]*1.32, 1.6), (a[0]*.9, a[1]*.9, 3.0), .06, .06, 'graphite')
    box((1.15, 1.15, .5), (0, 0, 4.7), m='graphite', b=.05); [plateY(.8, .34, .05, (0, -.59, 4.7), m='white', c=.07, M=RZ(90*i)) for i in range(4)]; box((.7, .7, .9), (0, 0, 3.75), m='white', b=.06); [box((.04, .72, .5), (s*.2, 0, 3.8), m='amber', b=.008) for s in (-1, 1)]; cyl(.14, 2.6, (0, 0, 2.2), m='steel', seg=20); lathe([(.2, -.1), (.26, -.05), (.26, .05), (.2, .1)], 20, (0, 0, 3.2), m='iron')
    tube([(math.cos(t*.5)*.36, math.sin(t*.5)*.36, .15+t*.036) for t in range(50)], .055, 'iron', 8, raw=True, flat=.35, up=(0, 0, 1)); lathe([(.36, 0), (.30, -.2), (0, -.6)], 16, (0, 0, .25), m='iron_dark')
    # conveyor
    a, b = Vector((1.1, 0, .45)), Vector((3.7, 0, 1.75)); [beam(a+Vector((0, s*.34, 0)), b+Vector((0, s*.34, 0)), .07, .16, 'orange', b=.012) for s in (-1, 1)]; beam(a+Vector((0, 0, .04)), b+Vector((0, 0, .04)), .58, .04, 'rubber', b=.01); [cyl(.05, .62, a.lerp(b, (i+.5)/9)-Vector((0, 0, .04)), (90, 0, 0), 'iron', seg=12) for i in range(9)]; [beam((2.9, s*.34, 0), (2.9, s*.34, 1.3), .07, .07, 'graphite') for s in (-1, 1)]
    for i in range(17): p = a.lerp(b, R.uniform(.05, .97)); ico(p+Vector((0, R.uniform(-.18, .18), .11)), R.uniform(.06, .12), [R.uniform(0, 360) for _ in range(3)], ore(('iron', 'copper')[i % 2]), 3, .15, 1.3, 6, smooth=28)
    with track() as g:
        for s in (-1, 1): box((1.5, .08, .85), (0, s*.6, .55), m='white', b=.02); plateY(1.1, .5, .04, (0, s*.65, .55), m='blue', c=.1); box((.08, 1.2, .85), (s*.72, 0, .55), m='white', b=.02)
        box((1.5, 1.25, .12), (0, 0, .10), m='graphite', b=.02); box((1.4, 1.1, .5), (0, 0, .5), m='soil', b=.02)
        for i in range(26): ico((R.uniform(-.55, .55), R.uniform(-.42, .42), .82+R.uniform(0, .16)), R.uniform(.11, .19), [R.uniform(0, 360) for _ in range(3)], ore(('iron', 'copper', 'iron')[i % 3]), 3, .15, 1.3, 7, smooth=28)
    group_xf(g.o, T(4.15, 0)); beam((-1.9, -1.0, 0), (-1.9, -1.0, 1.1), .08, .08, 'graphite'); screen(.42, .3, (-1.9, -1.06, 1.25)); cable((-1.85, -1., .3), (-.5, -.5, 4.45), .2, .03); lathe([(0, 0), (.07, .01), (.08, .15), (0, .2)], 14, (0, 0, 4.95), m='redglow')
B = {'bed': (bed, 2048), 'kitchen': (kitchen, 2048), 'storage': (storage, 2048), 'mine': (mine, 4096), 'farm': (farm, 4096, dict(el=38)), 'smelter': (smelter, 4096), 'loom': (loom, 2048), 'workbench': (workbench, 2048), 'research_bench': (research_bench, 2048), 'medical_station': (medical_station, 2048), 'training_dummy': (training_dummy, 2048)}
for sp in ('human', 'korrath', 'orrun'):
    for k in ('shelter', 'wall', 'gate', 'turret'): B[f'{k}_{sp}'] = (globals()[f'{k}_{sp}'], 2048 if k in ('wall', 'turret') else 4096)
B.update(unique_trade_hub_human=(trade_hub, 4096, dict(el=36)), unique_war_pit_korrath=(war_pit, 4096, dict(el=42)), unique_caravan_camp_orrun=(caravan_camp, 4096))
for k in list(B):
    if k.endswith('_orrun'): B[k] = (B[k][0], B[k][1], {**(B[k][2] if len(B[k]) > 2 else {}), 'swap': scrap.SWAP})
if __name__ == '__main__': run(B, 'buildings')
