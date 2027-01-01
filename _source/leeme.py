"""Writes LEEME.md from the data every build leaves behind (info/*.json, physics.json). Plain Python."""
import json, os, glob
S = os.path.dirname(os.path.abspath(__file__)); O = os.path.dirname(S); P = os.path.join(O, 'physics.json'); F = json.load(open(P)) if os.path.exists(P) else {}
CAT = [('items', 'Objetos y armas'), ('materials', 'Materiales'), ('resource_nodes', 'Vetas de recursos'), ('cover', 'Coberturas'), ('buildings', 'Edificios'), ('characters', 'Personajes'), ('trees', 'Árboles'), ('bushes', 'Arbustos')]
ENV = ['Frozen', 'Desert', 'Jungle', 'Oceanic', 'Volcanic', 'Industrial', 'Alien']; I = {}
for f in glob.glob(os.path.join(S, 'info', '*.json')):
    j = json.load(open(f))
    if os.path.exists(os.path.join(O, j['category'], j['name']+'.glb')): I.setdefault(j['category'], []).append(j)
n = sum(map(len, I.values())); L = [f'''# Modelos de Port Meridian

{n} modelos en GLB con texturas PBR incluidas (color, ORM, normales y emisión). También están en PNG en la carpeta `textures/` de cada categoría.

- Medidas en metros, eje Y hacia arriba, origen en el suelo (las armas apuntan a +X y tienen el origen junto a la guarda; `grip_m` en `physics.json` dice dónde va el puño).
- ORM: oclusión en rojo, rugosidad en verde, metal en azul.
- Vistas generales en `_previews/_overview/`. El código que los genera está en `_source/`; este archivo lo escribe `_source/leeme.py`.
- `physics.json` guarda, para cada objeto, la masa, el centro de masa, el material, la fricción, el rebote, las cajas de colisión y si se sostiene de pie. En los personajes, el peso del cuerpo y el de cada prenda.
- `lods/` tiene dos versiones más ligeras de cada modelo. Las plantas llevan sus tres niveles dentro del mismo GLB.

## Personajes

Nueve especies: humanos, Korrath, Orrun, Aelun, Thalassi, Grumdar, Vexari, Pyrran y Skarn, además de los Myxil.

- Cada prenda es una malla aparte sobre el mismo esqueleto: muestra solo las que lleve puestas. `worn_top`, `light_armor` y `heavy_armor` se excluyen entre sí.
- Los Skarn son máquinas: un solo cuerpo, sin sexo ni ropa. Cada placa va fija a un hueso y solo se doblan los haces de metal vivo.
- `myxil` es la criatura sin huésped, con dos animaciones incluidas (`idle` y `crawl`). `myxil_human`, `myxil_korrath` y `myxil_orrun` son huéspedes masculinos parasitados: usan el esqueleto de su especie y llevan el hongo en una pieza aparte (`fungus`), que se puede ocultar. Al Orrun le falta el antebrazo inferior derecho.
- Las cabezas humanas, Orrun, Aelun, Thalassi y Grumdar parten de la malla base de MakeHuman, de uso libre (CC0).

## Armas

Cada especie tiene sus propias armas cuerpo a cuerpo: espada, maza y lanza con el nombre de la especie al final. Las armas sin ese final son las humanas. Lo Orrun es de chatarra oxidada.

## Plantas

Diez árboles y diez arbustos para cada entorno con vegetación. Los mundos áridos (Barren) no llevan plantas, como dicen las notas.

Faltan los huéspedes Myxil femeninos, las naves, los implantes, las monturas y los enemigos de zonas de alto riesgo.
''']
sz = lambda j: ' × '.join(f'{x:g}' for x in j['size_m']); tr = lambda j: sum(j['tris'].values()) if isinstance(j['tris'], dict) else j['tris']
for c, t in CAT:
    q = sorted(I.get(c, []), key=lambda j: j['name'])
    if not q: continue
    L.append(f'## {t} ({len(q)})\n')
    if c in ('trees', 'bushes'):
        L.append('| Modelo | Entorno | Triángulos | Tamaño (m) |\n|---|---|---|---|'); L += [f"| `{j['name']}` | {e} | {tr(j)} | {sz(j)} |" for e in ENV for j in q if j['environment'] == e]
    else:
        L.append('| Modelo | Triángulos | Tamaño (m) | Masa (kg) | Piezas |\n|---|---|---|---|---|'); L += [f"| `{j['name']}` | {tr(j)} | {sz(j)} | {F.get(j['name'], {}).get('mass_kg', '')} | {', '.join(p.replace(j['name']+'_', '') for p in j['parts'])} |" for j in q]
    L.append('')
open(os.path.join(O, 'LEEME.md'), 'w', encoding='utf8').write('\n'.join(L)); print(n, {c: len(q) for c, q in I.items()})
