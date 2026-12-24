# Both stages remodelled in Blender

## Why

The new fighters are detailed; the stages were flat-coloured boxes and stood out against them. The courtyard
was also drawn as some 800 separate pieces. Same two places, modelled properly, and cheaper to draw.

## Goals (approved 2026-12-24)

Measured at 1280x720 from four sides with two fighters (Mo, Belal; 42,000 triangles by themselves), shadows not counted:

| | draws before | draws target | triangles before | triangles target |
|---|---|---|---|---|
| Temple Courtyard | 372-413 | under 80 | 50,000-53,000 | no more than before |
| Brawl Arena | 66-75 | no more than before | 183,000-191,000 | about half |

- Courtyard: sunset, gate, bell tower, pagodas, cherry trees, lanterns, walls stay where they are. Curved tiled
  roofs, wood grain, worn plaster, carved stone, blossom clusters.
- Arena: closer to the main menu picture. Bevelled posts, wrapped ropes, floor grates, round trusses and lamps,
  worn metal and concrete. 3D people in the front rows, pictures of them behind. Moving screens stay.
- One Blender file per stage that can be opened, edited and exported again.
- Not changed: fighting area, camera, rules, lights that turn with the view, hiding what is in the way.

## Approaches

1. **Simple shapes, baked textures (chosen).** Detail costs memory, not triangles or draws.
2. Everything modelled: too many polygons.
3. Only merge today's pieces: fast, looks the same.

Shadows are not baked, because the lights turn with the camera; the soft shading of corners is.

## Parts

- `tools/stages/kit.py`: shapes, materials, unwrapping into one atlas, baking, export.
- `tools/stages/surfaces.py`: tiling ground pictures, blossom and crowd cut-outs, rendered in Blender.
- `tools/stages/courtyard.py`, `arena.py`: build `courtyard.blend`, `arena.blend` and the files the game uses.
- `tools/stages/export.py`: exports a `.blend` that was edited by hand, without rebuilding it.
- `assets/3d/courtyard`, `assets/3d/cage`: `.glb`, pictures and materials. Each stage's props share one atlas
  (colour + glow mask in alpha, normal, occlusion/roughness/metal), so a prop is one draw.
- The scenes use the `.glb` itself as the `yard` of `Arena3D`: its top-level objects are the props.

## Steps

- [x] Test part `stages` in the smoke test: triangle and prop budgets, no prop without its material, a floor. Fails first.
- [x] Kit and ground pictures; look at them.
- [x] Courtyard: model, bake, export, scene, look from all sides, measure.
- [x] Arena: the same; `cage_3d.gd` keeps only the crowd, `shape_builder.gd` goes.
- [x] Stage pictures for character select, `CLAUDE.md`, full smoke test, hitches.
