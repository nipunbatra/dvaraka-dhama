# Creatures and citizens

`assets_raw/creatures.glb`: 30 figures, each as `<name>_LOD0`, `_LOD1`, `_LOD2` (90 nodes, about 20 MB, no textures).
All figures are original procedural sculpture made for this project. Ordinary townspeople and animals only: no deity, queen or sage is depicted.

Units are metres, Y up, facing +Z, origin at ground centre. Materials: `creature` (dielectric) and `creature_metal` (gold, silver, brass, steel).

## Vertex data

| Attribute | Type | Meaning |
|---|---|---|
| `COLOR_0` | vec4, normalised 16-bit | RGB linear albedo, A ambient occlusion |
| `_LIMB` | vec4 float | x part id, y weight 0..1, z pivot Y, w pivot Z |
| `_TINT` | float 0..1 | 1 on the main garment |

Tint: `albedo = mix(COLOR_0.rgb, COLOR_0.rgb * tint, _TINT)`. The garment is a near-white cloth, so `tint` is roughly the final linear colour. Borders, shawls, sashes and skin are not tinted.

Swing about X: `y' = pY + (y-pY)cos a - (z-pZ)sin a`, `z' = pZ + (y-pY)sin a + (z-pZ)cos a`, with `a = angle * weight`. Rotate the normal by the same angle.
Dove wings (10, 11) rotate about Z through X = 0, Y = pivot Y, with opposite signs.
Part ids: 0 body, 1/2 front (or only) left/right leg, 3/4 back left/right, 5 head and neck, 6 tail, 7 trunk, 8/9 left/right arm, 10/11 left/right wing.

Suggested limits: people 18 degrees (25 has no tearing, but the back of a long dhoti creases), horse, cow and elephant 25, head 8, trunk 12.
Skirted legs carry a maximum weight of 0.62, so the cloth moves less than the feet would. Arms holding a prop have weight 0, and the props stay rigid.
Elephant heads have weight 0 because trunk, tusks and head would separate; only the trunk swings.

## Animals

| Node | Height | Length (Z) | Width (X) | Tris LOD0/1/2 | Moving parts (`_LIMB.x`) | Tinted cloth, notes |
|---|---|---|---|---|---|---|
| `elephant_royal` | 4.57 | 4.61 | 1.87 | 23980 / 4520 / 884 | 1, 2, 3, 4, 6, 7 | caparison and canopy |
| `elephant_calf` | 1.30 | 1.93 | 0.71 | 16000 / 2999 / 700 | 1, 2, 3, 4, 6, 7 | none |
| `horse_white` | 2.27 | 2.41 | 0.62 | 19968 / 3979 / 796 | 1, 2, 3, 4, 5, 6 | saddle cloth |
| `horse_dark` | 2.27 | 2.41 | 0.62 | 19964 / 3975 / 794 | 1, 2, 3, 4, 5, 6 | saddle cloth |
| `cow_white` | 1.94 | 2.24 | 0.66 | 17976 / 3597 / 744 | 1, 2, 3, 4, 5, 6 | back cloth |
| `calf` | 1.07 | 1.25 | 0.44 | 12979 / 2786 / 599 | 1, 2, 3, 4, 5, 6 | none |
| `peacock_open` | 1.80 | 0.58 | 2.66 | 37111 / 7000 / 1303 | 5 | none |
| `peacock_closed` | 1.09 | 2.08 | 0.35 | 18237 / 2695 / 538 | 1, 2, 5 | none |
| `swan` | 0.91 | 1.32 | 0.47 | 8997 / 1798 / 400 | 5 | none; Y=0 is the water line |
| `crane` | 1.56 | 1.05 | 0.31 | 8998 / 1800 / 419 | 1, 2, 5 | none |
| `dove` | 0.08 | 0.37 | 0.67 | 3199 / 900 / 219 | 10, 11 | none; wings spread, centred on the origin |

`horse_dark` is a deep blue-black, after the horses in SB 10.50.55. The gold horns, silver hooves and cloth of `cow_white` follow SB 10.70.7-9. The canopy seat, painted lotus and textile patterns are artistic interpretation.
`peacock_open` is a real eye-spotted fan and therefore dense; use LOD1 beyond about 12 m.

## Citizens

| Node | Height | Length (Z) | Width (X) | Tris LOD0/1/2 | Moving parts (`_LIMB.x`) | Tinted cloth, notes |
|---|---|---|---|---|---|---|
| `man_a` | 1.76 | 0.41 | 0.57 | 13437 / 2452 / 586 | 1, 2, 5, 8, 9 | dhoti, turban |
| `man_b` | 1.78 | 0.30 | 0.57 | 13488 / 2471 / 598 | 1, 2, 5, 8, 9 | dhoti |
| `man_elder` | 1.72 | 0.44 | 0.63 | 13417 / 2447 / 591 | 1, 2, 5, 8 | dhoti; staff rigid |
| `man_brahmin` | 1.78 | 0.56 | 0.61 | 13442 / 2465 / 591 | 1, 2, 5, 8 | dhoti (keep it near white); water pot rigid |
| `guard` | 2.38 | 0.37 | 0.66 | 13482 / 2481 / 600 | 1, 2, 5, 8 | dhoti, turban; spear rigid |
| `woman_a` | 1.63 | 0.40 | 0.65 | 13461 / 2464 / 589 | 1, 2, 5, 9 | sari; basket rigid |
| `woman_b` | 1.95 | 0.40 | 0.60 | 13437 / 2462 / 596 | 1, 2, 9 | sari; pot rigid |
| `woman_c` | 1.64 | 0.68 | 0.50 | 13468 / 2481 / 595 | 1, 2 | sari and veil; tray rigid |
| `girl` | 1.20 | 0.38 | 0.35 | 10954 / 2269 / 554 | 1, 2, 5, 8 | skirt; lotus bud rigid |
| `boy` | 1.28 | 0.21 | 0.35 | 10983 / 2271 / 556 | 1, 2, 5, 8, 9 | dhoti |
| `musician_mridangam` | 0.99 | 0.63 | 0.83 | 12387 / 2463 / 592 | 5 | dhoti |
| `musician_vina` | 0.94 | 0.59 | 1.01 | 12418 / 2456 / 592 | static | dhoti |
| `musician_flute` | 1.76 | 0.41 | 0.83 | 13425 / 2448 / 591 | static | dhoti, turban |
| `musician_cymbals` | 1.78 | 0.62 | 0.61 | 13441 / 2436 / 590 | 5 | dhoti |
| `merchant_seated` | 1.04 | 0.67 | 0.84 | 12425 / 2481 / 580 | 5 | dhoti, turban |
| `flower_seller_seated` | 0.87 | 1.02 | 0.77 | 12478 / 2462 / 593 | 5 | sari |
| `devotee_folded_hands` | 1.78 | 0.43 | 0.61 | 13411 / 2455 / 598 | 5 | dhoti |
| `rower_seated` | 1.37 | 0.78 | 0.56 | 11987 / 2381 / 560 | 5 | dhoti, turban |
| `rower_oar` | 0.17 | 0.05 | 3.33 | 700 / 260 / 90 | static | none |

`rower_seated` sits on a thwart (supply one, top at about 0.40 m) with feet at Y = 0. Its hands close round a line parallel to X through (0, 0.755, 0.468); place `rower_oar` there. The oar has its origin at the grip and its blade toward +X.

## Rebuild

```
tools/creatures/run.sh build.py              # all figures, about 3 minutes on 28 processes; or name some
tools/creatures/run.sh check.py              # bounds and shape deviation of each LOD against LOD0
Blender -b --factory-startup -P blender/creatures.py -- --verify
tools/creatures/sheet.sh out.png guard --views 0,45 --lod 0,1,2 --tint 1 [--swing 25] [--mode limb]
```

`check.py` tests geometry only. Look at a sheet as well: colour faults in LOD2 pass it.

## Known limits

- Faces are simplified: lowered lids, painted brows and lips. They suit 3 m and beyond, not a portrait. Moustached men can read as slightly open-mouthed.
- Fingers are simple. The rower's hands look empty without the oar.
- LOD2 has no facial features, jewellery or fine borders, and gold hems can smear on some figures (notably the horses). Use it beyond about 40 m.
- `merchant_seated_LOD2` has a turban-coloured face. Hold him at LOD1 (2,481 triangles) if that shows.
- At LOD1 the drum loses its lacing and the elephant's cloth motifs become irregular.
