"""Weight, balance and collision boxes of every finished model, plus lighter versions for far away.
Reads the exported GLBs; writes models/physics.json and models/lods/<category>/<name>_lod1|2.glb (geometry only: they use the textures of the full model, same UVs)."""
import json
from pmcore import *
# effective density of the whole object, kg per cubic metre of its outer volume (hollow things weigh far less than their material), friction, bounciness, what it is made of
STEEL, SCRAP, ROCK, WOOD, CLOTH, STONEWORK = (520, .55, .08, 'metal'), (430, .70, .05, 'scrap metal'), (2650, .85, .03, 'rock'), (420, .65, .10, 'wood'), (160, .80, .02, 'cloth'), (1750, .85, .02, 'masonry')
KIND = {'node_iron': (4300, .8, .03, 'iron ore'), 'node_copper': (3300, .8, .03, 'copper ore'), 'node_aluminum': (2750, .8, .03, 'aluminium ore'), 'node_coal': (1500, .75, .02, 'coal'), 'node_sulfur': (2300, .8, .02, 'sulphur'), 'node_saltpeter': (2200, .8, .02, 'saltpetre'), 'node_stone': ROCK,
        'node_tree': WOOD, 'node_plant_fiber': (25, .6, 0, 'plant'), 'node_medicinal_herbs': (25, .6, 0, 'plant'), 'node_crude_oil': (900, .05, 0, 'oil'), 'light_bush': (12, .5, 0, 'plant'), 'heavy_sandbags': (1500, .9, 0, 'sand'), 'heavy_ruined_wall': (2200, .85, .02, 'concrete'), 'heavy_barrier': (900, .7, .04, 'armoured plate'),
        'heavy_scrap_barricade': (700, .75, .03, 'scrap metal'), 'light_crates': (260, .6, .08, 'metal crates'), 'light_fence': (600, .55, .08, 'metal'), 'bed': CLOTH, 'farm': (900, .9, 0, 'soil'), 'wall_korrath': STONEWORK, 'gate_korrath': STONEWORK, 'shelter_korrath': (650, .85, .02, 'masonry'), 'unique_war_pit_korrath': (900, .85, .02, 'masonry'),
        'shelter_human': (180, .7, .03, 'metal panels'), 'shelter_orrun': (70, .8, .02, 'hide and scrap'), 'unique_caravan_camp_orrun': (90, .75, .02, 'hide and scrap'), 'unique_trade_hub_human': (180, .7, .03, 'metal panels'), 'wall_human': (850, .7, .03, 'armoured plate'), 'gate_human': (850, .7, .03, 'armoured plate')}
# things carried in the hand have a designed weight, like the real tools they come from (kg)
CARRY = dict(rifle=4.1, rifle_orrun=5.6, flamethrower=19., flamethrower_orrun=24., hand_cannon=3.4, sword=1.5, sword_orrun=2.4, mace=2.6, mace_orrun=5.2, spear=2.2, spear_orrun=3.1, sword_korrath=1.9, mace_korrath=3.4, spear_korrath=2.9, sword_vexari=0.9, mace_vexari=1.6, spear_vexari=1.7, sword_pyrran=2.9, mace_pyrran=5.8, spear_pyrran=4.2, sword_thalassi=1.3, mace_thalassi=2.7, spear_thalassi=2.3, sword_grumdar=3.2, mace_grumdar=5.6, spear_grumdar=3.6, sword_aelun=0.8, mace_aelun=1.4, spear_aelun=1.3, sword_skarn=3.1, mace_skarn=7.2, spear_skarn=5.4, sword_myxil=1.2, mace_myxil=2.4, spear_myxil=2, ammunition=7.5, bandage=.12, bread=.6, cooked_meat=.9, currency_credit=.05, currency_fang=.04, stew=1.1,
             wood=22., plant_fiber=2., leather=4., bone=6., meat=3., grain=12., medicinal_herbs=.4, stone=38., coal=20., sulfur=28., saltpeter=26., iron=55., copper=45., aluminum=36., crude_oil=30., iron_plate=32., fabric=5., gunpowder=14., fuel=18.)
WORN = dict(human=dict(worn_top=1.6, pants=1.2, boots=1.8, light_armor=8.5, heavy_armor=27., helmet=1.7, backpack=6., body=78.), korrath=dict(worn_top=1.5, pants=1.6, boots=2.4, light_armor=11., heavy_armor=38., helmet=2.6, backpack=7., body=112.), orrun=dict(worn_top=2.4, pants=2.2, boots=3.0, light_armor=18., heavy_armor=58., helmet=4.5, backpack=11., body=165.), aelun=dict(worn_top=1.7, pants=1.3, boots=1.8, light_armor=8, heavy_armor=26, helmet=1.7, backpack=6, body=86.), thalassi=dict(worn_top=1.3, pants=1, boots=1.5, light_armor=7.5, heavy_armor=24, helmet=1.6, backpack=5.5, body=70.), grumdar=dict(worn_top=1.7, pants=1.3, boots=2.6, light_armor=12, heavy_armor=40, helmet=2.8, backpack=7, body=82.), vexari=dict(worn_top=1.5, pants=1.6, boots=2.4, light_armor=11., heavy_armor=37., helmet=2.2, backpack=7., body=128.), pyrran=dict(worn_top=2.2, pants=1.8, boots=3, light_armor=14, heavy_armor=46, helmet=3.2, backpack=8, body=190.), skarn=dict(body=240.))
GRIP = dict(sword=[-.14, 0, 0], mace=[-.17, 0, 0], spear=[0, 0, 0])      # middle of the fist along the weapon, which points to +X
def cloud(obs, step):
    """points on every surface, close enough together to leave no hole of that size"""
    out = []; rg = np.random.default_rng(1)
    for o in obs:
        me = o.data; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles)*3, 'i4'); me.loop_triangles.foreach_get('vertices', t); V = verts(o); mw = np.array(o.matrix_world); V = V@mw[:3, :3].T+mw[:3, 3]; T = V[t.reshape(-1, 3)]
        a = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2; k = np.ceil(a/(step*step*.16)).astype(int).clip(1, 4000); i = np.repeat(np.arange(len(T)), k); u, v = rg.random(len(i)), rg.random(len(i)); f = u+v > 1; u[f], v[f] = 1-u[f], 1-v[f]
        out.append(T[i, 0]+(T[i, 1]-T[i, 0])*u[:, None]+(T[i, 2]-T[i, 0])*v[:, None]); out.append(V)
    return np.concatenate(out)
def cells(P, h, seal=True):
    lo = P.min(0)-h*1.01; n = np.ceil((P.max(0)-lo)/h).astype(int)+2; g = np.zeros(n, bool); i = ((P-lo)/h).astype(int); g[i[:, 0], i[:, 1], i[:, 2]] = True
    if not seal: return g, lo
    o = np.zeros(n, bool); o[0] = o[-1] = True; o[:, 0] = o[:, -1] = True; o[:, :, -1] = True      # the outside, spread through every opening; the floor counts as closed
    while True:
        q = o.copy()
        for a in range(3): s0 = [slice(None)]*3; s1 = [slice(None)]*3; s0[a], s1[a] = slice(1, None), slice(None, -1); q[tuple(s0)] |= o[tuple(s1)]; q[tuple(s1)] |= o[tuple(s0)]
        q &= ~g
        if (q == o).all(): return ~o, lo
        o = q
def boxes(g, lo, h, most=24):
    """greedy: the biggest solid block first, until what is left is crumbs"""
    g = g.copy(); tot = g.sum(); out = []
    while g.any() and len(out) < most and g.sum() > tot*.04:
        best = (0,)
        for p in np.argwhere(g)[::max(1, int(g.sum()/160))]:
            a = p.copy(); b = p+1; go = True
            while go:
                go = False
                for ax in range(3):
                    for sd in (0, 1):
                        a2, b2 = a.copy(), b.copy(); (b2 if sd else a2)[ax] += 1 if sd else -1
                        if a2[ax] < 0 or b2[ax] > g.shape[ax]: continue
                        s = [slice(a2[k], b2[k]) for k in range(3)]; s[ax] = slice(b[ax], b2[ax]) if sd else slice(a2[ax], a[ax])
                        if g[tuple(s)].mean() > .86: a, b = a2, b2; go = True
            v = g[a[0]:b[0], a[1]:b[1], a[2]:b[2]].sum()
            if v > best[0]: best = (v, a, b)
        _, a, b = best; g[a[0]:b[0], a[1]:b[1], a[2]:b[2]] = False; c = lo+(a+b)/2*h; out.append(dict(centre=[round(float(x), 3) for x in c], size=[round(float(x), 3) for x in (b-a)*h]))
    return out
def one(cat, name, lods=True):
    reset(); import_glb(os.path.join(OUT, cat, name+'.glb')); obs = [o for o in bpy.context.scene.objects if o.type == 'MESH' and o.data.materials]; bpy.context.view_layer.update(); r = dict(category=cat)
    if cat == 'characters':
        sp = next(k for k in WORN if k in name); r['mass_kg'] = WORN[sp]['body']*(.82 if 'female' in name else .7 if 'myxil' in name else 1); r['worn_kg'] = {k: v for k, v in WORN[sp].items() if k != 'body' and any(o.name.endswith('_'+k) for o in obs)}
    else:
        P = cloud(obs, .02*max(o.dimensions.length for o in obs)); ext = float((P.max(0)-P.min(0)).max()); h = ext/44; Q = cloud(obs, h); g, lo = cells(Q, h); s, _ = cells(Q, h, False); vol = float((g.sum()-.5*s.sum())*h**3); c = lo+(np.argwhere(g).mean(0)+.5)*h
        rho, fr, bo, what = KIND.get(name, SCRAP if 'orrun' in name else STEEL); r.update(material=what, friction=fr, bounce=bo); r['mass_kg'] = CARRY[name] if name in CARRY else float(f'{vol*rho:.3g}'); r['volume_m3'] = round(vol, 5); r['centre_of_mass'] = [round(float(x), 3) for x in c]
        k = P[P[:, 2] < P[:, 2].min()+ext*.03]; r.update(grip_m=GRIP[name.split('_')[0]]) if cat == 'items' and name.split('_')[0] in GRIP else None; r['stands_alone'] = bool((c[:2] > k[:, :2].min(0)).all() and (c[:2] < k[:, :2].max(0)).all()); H = ext/20; G, L = cells(cloud(obs, H), H); r['collision_boxes'] = boxes(G, L, H)
    if lods:
        arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE']
        for o in obs: m = bpy.data.materials.new('M_'+o.data.materials[0].name.replace('M_', '')); o.data.materials.clear(); o.data.materials.append(m)
        n0 = sum(tris(o) for o in obs); r['tris'] = [n0]
        for k, ratio in ((1, .35), (2, .30)):
            for o in obs:
                if tris(o) > 120: d = o.modifiers.new('lod', 'DECIMATE'); d.ratio = ratio; d.use_collapse_triangulate = True; sel([o]); (bpy.ops.object.modifier_move_to_index(modifier='lod', index=0) if len(o.modifiers) > 1 else None); bpy.ops.object.modifier_apply(modifier='lod')
            export_glb(arm+obs, os.path.join(OUT, 'lods', cat, f'{name}_lod{k}.glb')); r['tris'].append(sum(tris(o) for o in obs))
    p = os.path.join(OUT, 'physics.json'); J = json.load(open(p)) if os.path.exists(p) else {}; J[name] = r; json.dump(dict(sorted(J.items())), open(p, 'w'), indent=1); return r
