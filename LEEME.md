# Modelos de Port Meridian

118 modelos en GLB con texturas PBR incluidas (color, ORM, normales y emisión). Las mismas texturas están en PNG en la carpeta `textures/` de cada categoría.

**Trabajo en curso (30-12-2026).**

- Versión nueva: personajes de esta lista, armas, materiales sueltos regenerados y vetas de recursos.
- Versión anterior, pendiente de rehacer: edificios, coberturas y algunos objetos y materiales.
- Todavía no están: Aelun femenina, Thalassi, Grumdar, Pyrran, Skarn y las plantas de cada entorno.

## Cómo usarlos

- Medidas en metros, eje Y hacia arriba, origen en el suelo (las armas, en su cuerpo).
- ORM: oclusión en rojo, rugosidad en verde, metal en azul.
- En los personajes, cada prenda es una malla aparte sobre el mismo esqueleto: muestra solo las que lleve puestas. `worn_top`, `light_armor` y `heavy_armor` se excluyen entre sí. Oculta `hair` cuando lleve `helmet`.
- `myxil` es la criatura sin huésped. `myxil_human`, `myxil_korrath` y `myxil_orrun` son huéspedes parasitados.
- Las armas acabadas en el nombre de una especie son las suyas; las que no lo llevan son las humanas.
- Las cabezas humanas, Orrun y Aelun parten de la malla base de MakeHuman, de uso libre (CC0).
- Imágenes de muestra en `_previews/`.

## Objetos y armas (42)

| Modelo | Triángulos | Tamaño (m) | Masa (kg) | Piezas |
|---|---|---|---|---|
| `ammunition` | 17096 | 0.361 × 0.387 × 0.29 |  | ammunition |
| `bandage` | 5160 | 0.222 × 0.174 × 0.078 |  | bandage |
| `bread` | 21792 | 0.447 × 0.24 × 0.102 |  | bread |
| `cooked_meat` | 7820 | 0.281 × 0.228 × 0.083 |  | cooked_meat |
| `currency_credit` | 31696 | 0.08 × 0.064 × 0.026 |  | currency_credit |
| `currency_fang` | 4240 | 0.08 × 0.077 × 0.01 |  | currency_fang |
| `flamethrower` | 52946 | 0.969 × 0.66 × 0.357 |  | flamethrower |
| `flamethrower_orrun` | 61040 | 0.969 × 0.675 × 0.357 |  | flamethrower_orrun |
| `hand_cannon` | 17540 | 0.522 × 0.115 × 0.348 |  | hand_cannon |
| `mace` | 14566 | 0.745 × 0.175 × 0.186 |  | mace |
| `mace_aelun` | 5760 | 0.859 × 0.19 × 0.19 |  | mace_aelun |
| `mace_grumdar` | 8750 | 0.727 × 0.11 × 0.3 |  | mace_grumdar |
| `mace_korrath` | 8378 | 0.769 × 0.243 × 0.231 |  | mace_korrath |
| `mace_myxil` | 10940 | 0.753 × 0.25 × 0.234 |  | mace_myxil |
| `mace_orrun` | 12202 | 0.824 × 0.222 × 0.173 |  | mace_orrun |
| `mace_pyrran` | 7666 | 0.762 × 0.208 × 0.216 |  | mace_pyrran |
| `mace_skarn` | 10256 | 0.722 × 0.14 × 0.14 |  | mace_skarn |
| `mace_thalassi` | 8874 | 0.797 × 0.201 × 0.202 |  | mace_thalassi |
| `mace_vexari` | 6256 | 0.82 × 0.156 × 0.156 |  | mace_vexari |
| `rifle` | 41462 | 1.247 × 0.066 × 0.279 |  | rifle |
| `rifle_orrun` | 54720 | 1.303 × 0.086 × 0.279 |  | rifle_orrun |
| `spear` | 12424 | 2.233 × 0.038 × 0.156 |  | spear |
| `spear_aelun` | 5610 | 2.372 × 0.038 × 0.22 |  | spear_aelun |
| `spear_grumdar` | 8350 | 0.999 × 0.06 × 0.395 |  | spear_grumdar |
| `spear_korrath` | 12316 | 2.223 × 0.078 × 0.273 |  | spear_korrath |
| `spear_myxil` | 16114 | 2.198 × 0.098 × 0.211 |  | spear_myxil |
| `spear_orrun` | 13598 | 2.362 × 0.085 × 0.246 |  | spear_orrun |
| `spear_pyrran` | 8434 | 2.294 × 0.06 × 0.193 |  | spear_pyrran |
| `spear_skarn` | 13088 | 2.258 × 0.073 × 0.084 |  | spear_skarn |
| `spear_thalassi` | 16444 | 2.287 × 0.042 × 0.15 |  | spear_thalassi |
| `spear_vexari` | 9962 | 2.287 × 0.036 × 0.113 |  | spear_vexari |
| `stew` | 7062 | 0.279 × 0.2 × 0.141 |  | stew |
| `sword` | 9318 | 1.004 × 0.04 × 0.112 |  | sword |
| `sword_aelun` | 8118 | 1.143 × 0.033 × 0.184 |  | sword_aelun |
| `sword_grumdar` | 7110 | 0.751 × 0.052 × 0.29 |  | sword_grumdar |
| `sword_korrath` | 8708 | 1.015 × 0.052 × 0.145 |  | sword_korrath |
| `sword_myxil` | 9576 | 0.885 × 0.093 × 0.211 |  | sword_myxil |
| `sword_orrun` | 10392 | 1.057 × 0.056 × 0.257 |  | sword_orrun |
| `sword_pyrran` | 5670 | 1.081 × 0.065 × 0.153 |  | sword_pyrran |
| `sword_skarn` | 9564 | 1.01 × 0.04 × 0.082 |  | sword_skarn |
| `sword_thalassi` | 13606 | 0.986 × 0.064 × 0.114 |  | sword_thalassi |
| `sword_vexari` | 9230 | 1.078 × 0.042 × 0.165 |  | sword_vexari |

## Materiales (19)

| Modelo | Triángulos | Tamaño (m) | Masa (kg) | Piezas |
|---|---|---|---|---|
| `aluminum` | 7680 | 0.59 × 0.559 × 0.388 |  | aluminum |
| `bone` | 25608 | 0.616 × 0.633 × 0.408 |  | bone |
| `coal` | 13440 | 0.604 × 0.514 × 0.388 |  | coal |
| `copper` | 10560 | 0.503 × 0.513 × 0.407 |  | copper |
| `crude_oil` | 2934 | 0.63 × 0.885 × 0.942 |  | crude_oil |
| `fabric` | 31284 | 0.576 × 0.62 × 0.275 |  | fabric |
| `fuel` | 3304 | 0.551 × 0.24 × 0.572 |  | fuel |
| `grain` | 17788 | 0.656 × 0.59 × 0.328 |  | grain |
| `gunpowder` | 3834 | 0.555 × 0.5 × 0.41 |  | gunpowder |
| `iron` | 7680 | 0.572 × 0.548 × 0.388 |  | iron |
| `iron_plate` | 1072 | 0.444 × 0.377 × 0.208 |  | iron_plate |
| `leather` | 17872 | 0.731 × 0.983 × 0.214 |  | leather |
| `meat` | 24092 | 0.66 × 0.49 × 0.218 |  | meat |
| `medicinal_herbs` | 14256 | 0.286 × 0.424 × 0.262 |  | medicinal_herbs |
| `plant_fiber` | 24364 | 0.217 × 0.83 × 0.191 |  | plant_fiber |
| `saltpeter` | 10400 | 0.511 × 0.453 × 0.316 |  | saltpeter |
| `stone` | 6720 | 0.787 × 0.712 × 0.447 |  | stone |
| `sulfur` | 10484 | 0.456 × 0.489 × 0.324 |  | sulfur |
| `wood` | 10392 | 0.549 × 1.045 × 0.484 |  | wood |

## Vetas de recursos (11)

| Modelo | Triángulos | Tamaño (m) | Masa (kg) | Piezas |
|---|---|---|---|---|
| `node_aluminum` | 23498 | 3.174 × 3.298 × 1.541 |  | node_aluminum |
| `node_coal` | 60398 | 3.174 × 3.298 × 1.83 |  | node_coal |
| `node_copper` | 27854 | 3.174 × 3.298 × 1.682 |  | node_copper |
| `node_crude_oil` | 25782 | 3.175 × 3.275 × 0.441 |  | node_crude_oil |
| `node_iron` | 23998 | 3.174 × 3.298 × 1.196 |  | node_iron |
| `node_medicinal_herbs` | 42846 | 0.836 × 0.802 × 0.506 |  | node_medicinal_herbs |
| `node_plant_fiber` | 11608 | 1.884 × 1.861 × 1.763 |  | node_plant_fiber |
| `node_saltpeter` | 41372 | 3.174 × 3.298 × 1.672 |  | node_saltpeter |
| `node_stone` | 4232 | 3.174 × 3.298 × 1.399 |  | node_stone |
| `node_sulfur` | 33782 | 3.174 × 3.298 × 1.522 |  | node_sulfur |
| `node_tree` | 19356 | 5.904 × 5.442 × 5.015 |  | node_tree |

## Coberturas (7)

| Modelo | Triángulos | Tamaño (m) | Masa (kg) | Piezas |
|---|---|---|---|---|
| `heavy_barrier` | 7736 | 2.435 × 0.68 × 1.08 |  | heavy_barrier |
| `heavy_ruined_wall` | 9946 | 2.654 × 1.552 × 1.705 |  | heavy_ruined_wall |
| `heavy_sandbags` | 33792 | 2.943 × 0.798 × 0.903 |  | heavy_sandbags |
| `heavy_scrap_barricade` | 18188 | 2.697 × 1.391 × 1.481 |  | heavy_scrap_barricade |
| `light_bush` | 10926 | 1.778 × 1.567 × 1.339 |  | light_bush |
| `light_crates` | 9492 | 2.751 × 0.834 × 1.092 |  | light_crates |
| `light_fence` | 3952 | 2.485 × 0.24 × 1.315 |  | light_fence |

## Edificios (26)

| Modelo | Triángulos | Tamaño (m) | Masa (kg) | Piezas |
|---|---|---|---|---|
| `bed` | 15168 | 2.33 × 1.122 × 1.275 |  | bed |
| `farm` | 88892 | 7.545 × 4.3 × 2.4 |  | farm |
| `gate_human` | 5488 | 6.2 × 1.217 × 4.45 |  | body, door_left, door_right |
| `gate_korrath` | 5832 | 7.389 × 3.029 × 7.413 |  | body, door_left, door_right |
| `gate_orrun` | 30190 | 7.64 × 3.664 × 6.637 |  | body, door_left, door_right |
| `kitchen` | 5988 | 2.4 × 0.962 × 3.02 |  | kitchen |
| `loom` | 7200 | 2.16 × 1.58 × 2.02 |  | loom |
| `medical_station` | 14224 | 3.071 × 1.37 × 2.391 |  | medical_station |
| `mine` | 21350 | 7.576 × 5.005 × 5.5 |  | mine |
| `research_bench` | 6892 | 2.2 × 1.027 × 1.685 |  | research_bench |
| `shelter_human` | 33158 | 6.477 × 5.314 × 5.21 |  | body, door, roof |
| `shelter_korrath` | 24016 | 7.741 × 8.398 × 5.102 |  | body, door, roof |
| `shelter_orrun` | 73314 | 8.88 × 10.335 × 5.48 |  | body, roof |
| `smelter` | 6144 | 3.625 × 4.37 × 3.553 |  | smelter |
| `storage` | 38932 | 3.2 × 1.3 × 2.49 |  | storage |
| `training_dummy` | 9168 | 1.56 × 1.2 × 1.92 |  | training_dummy |
| `turret_human` | 4072 | 2.371 × 2.875 × 2.57 |  | body, head |
| `turret_korrath` | 4158 | 2.9 × 3.097 × 2.904 |  | body, head |
| `turret_orrun` | 14964 | 2.651 × 3.083 × 2.785 |  | body, head |
| `unique_caravan_camp_orrun` | 83776 | 9.6 × 13.028 × 7.536 |  | body, roof |
| `unique_trade_hub_human` | 83592 | 13.2 × 11.604 × 9.11 |  | body, roof |
| `unique_war_pit_korrath` | 33162 | 20.097 × 21.276 × 8.012 |  | unique_war_pit_korrath |
| `wall_human` | 5240 | 4 × 0.84 × 3.55 |  | wall_human |
| `wall_korrath` | 2120 | 4.001 × 1.676 × 4.22 |  | wall_korrath |
| `wall_orrun` | 20320 | 4.066 × 2.035 × 4.711 |  | wall_orrun |
| `workbench` | 5856 | 2.2 × 0.965 × 1.89 |  | workbench |

## Personajes (13)

| Modelo | Triángulos | Tamaño (m) | Masa (kg) | Piezas |
|---|---|---|---|---|
| `aelun_male` | 164173 | 1.38 × 0.349 × 2.212 |  | body, worn_top, pants, boots, light_armor, heavy_armor, helmet, backpack, hair |
| `human_female` | 142410 | 1.121 × 0.29 × 1.701 |  | body, worn_top, pants, boots, light_armor, heavy_armor, helmet, backpack, hair |
| `human_male` | 134491 | 1.334 × 0.324 × 1.811 |  | body, worn_top, pants, boots, light_armor, heavy_armor, helmet, backpack, hair |
| `korrath_female` | 124492 | 1.511 × 1.351 × 1.88 |  | body, worn_top, pants, boots, light_armor, heavy_armor, helmet, backpack |
| `korrath_male` | 124496 | 1.83 × 1.419 × 1.982 |  | body, worn_top, pants, boots, light_armor, heavy_armor, helmet, backpack |
| `myxil` | 73046 | 0.637 × 0.586 × 0.178 |  | body, fungus |
| `myxil_human` | 128457 | 1.334 × 0.318 × 1.808 |  | body, worn_top, pants, boots, hair, fungus |
| `myxil_korrath` | 131009 | 1.83 × 1.415 × 1.971 |  | body, worn_top, pants, boots, fungus |
| `myxil_orrun` | 162087 | 1.971 × 0.525 × 2.294 |  | body, pants, boots, heavy_armor, hair, fungus |
| `orrun_female` | 135930 | 1.594 × 0.485 × 2.149 |  | body, worn_top, pants, boots, light_armor, heavy_armor, helmet, backpack, hair |
| `orrun_male` | 132179 | 1.971 × 0.532 × 2.296 |  | body, worn_top, pants, boots, light_armor, heavy_armor, helmet, backpack, hair |
| `vexari_female` | 124486 | 1.693 × 0.636 × 1.835 |  | body, worn_top, pants, boots, light_armor, heavy_armor, helmet, backpack |
| `vexari_male` | 124487 | 1.993 × 0.668 × 1.929 |  | body, worn_top, pants, boots, light_armor, heavy_armor, helmet, backpack |
