# 「枫桥号」exterior asset pipeline (`tools/blender/ship-exterior/`)

Blender 4.5 LTS headless build of the canal-flagship hero exterior kit. Everything is reproducible from the
scripts in this folder; nothing in `src/**`, `index.html`, `package.json` or `dist/**` was modified.

## Deliverables

| Output | Path |
| --- | --- |
| GLB (PBR embedded, 71 kit nodes under `FengqiaoHao`) | `public/models/ship/boat.glb` |
| Cycles previews + manifest | `public/models/ship/exterior/` (`boat_rear_34.png`, `boat_side.png`, `boat_top_rear.png`, `boat_front.png`, `boat_detail_rear.png`, `MANIFEST.md`) |
| Build report (sources, licences, kit list, assembly guide, audit) | `tools/blender/ship-exterior/REPORT.md` |
| Independent GLB audit table | `tools/blender/ship-exterior/glb_report.json` |
| Build stats | `tools/blender/ship-exterior/build_stats.json` |
| Embedded-texture provenance | `tools/blender/ship-exterior/external/sources.json` |

## Scripts (run in this order for a clean rebuild)

```powershell
$py = "C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"   # numpy + Pillow

# 1) CC0 source materials (Poly Haven + ambientCG) -> external/ raw, textures/cc_* derived maps
& $py tools/blender/ship-exterior/fetch_cc0.py

# 2) procedural graphics / painted / glazed maps + right-sizing (textures/*.jpg|png)
& $py tools/blender/ship-exterior/make_textures.py

# 3) Blender build: geometry -> GLB export -> Cycles previews (Preview collection is NEVER exported)
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' --background --factory-startup `
  --python tools/blender/ship-exterior/build_boat_exterior.py -- --only all --samples 72 --res 1440x900

# 4) independent GLB audit (stdlib only)
& $py tools/blender/ship-exterior/verify_glb.py
```

`make_textures.py` depends on `textures/cc_canvas_*` (tarps are derived from the CC0 canvas), so run `fetch_cc0.py` first
when starting from a clean `textures/` folder.

### Build options (`build_boat_exterior.py -- ...`)

| flag | meaning |
| --- | --- |
| `--no-render` | build + export GLB only |
| `--no-export` | preview only (faster look-dev) |
| `--only rear,side,top_rear,front,detail` | subset of previews (`all` = default set) |
| `--fast` | 960x600 / 40 spp quick look-dev preset |
| `--samples N`, `--res WxH` | Cycles samples / output size (previews only) |
| `--device GPU|CPU` | OptiX GPU by default (RTX 3050 here), silent fallback to CPU |
| `--out-tag TAG` | suffix for iteration renders (`boat_rear_34_<tag>.png`) |
| env `BOAT_PREVIEW_ONLY=KIT_Hull,...` | hide other boat parts when debugging geometry |
| env `BOAT_CAM_OVERRIDE=x,y,z,tx,ty,tz[,lens]` | override preview camera (glTF coords) |

## Files

| file | role |
| --- | --- |
| `boat_geo.py` | pure-geometry kit (no bpy imports except `mathutils`): hull loft from station table, `HipRoof` parametric tiled roof, lattice windows, prop generators, `build_boat()` assembly |
| `build_boat_exterior.py` | materials (Principled PBR → glTF), Blender realization (glTF Y-up → Blender Z-up), export, stats |
| `preview_scene.py` | Preview-only water, sunset sky, sun/fill lamps, Jiangnan canal backdrop (banks, houses, willows, stone arch bridge, hills), cameras, Cycles settings |
| `fetch_cc0.py` | downloads & re-packs CC0 PBR sets (Poly Haven API, ambientCG API) |
| `make_textures.py` | numpy/Pillow procedural maps: hull paint, deck, roof glaze, glowing windows, lanterns, flag, plaque, transom name, decals, tarps over CC0 canvas; also right-sizes secondary maps |
| `verify_glb.py` | stdlib GLB parser: nodes, pivots, bounds, materials, images, contract checks |

## Coordinate conventions

* Scripts/geometry are authored in **glTF space**: `+X = port (左舷)`, `+Y = up`, `+Z = bow (船头)`, metres, waterline `y = 0`.
* `realize()` maps to Blender Z-up as `(x, y, z)_gltf → (x, -z, y)_Blender` and reverses face winding; the glTF exporter
  converts back to Y-up, so the shipped GLB is in the documented space directly.
* `boat_geo` UVs follow Blender's convention (v up); the same winding reversal is applied to per-corner UVs, so text on
  name boards, plaque, flag and hull decals reads correctly in the exported GLB.
