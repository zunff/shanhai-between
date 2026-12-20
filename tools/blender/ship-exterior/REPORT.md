# 「枫桥号」exterior — BUILD REPORT

**Asset:** canal flagship cargo houseboat exterior, `public/models/ship/boat.glb`
**Pipeline:** Blender 4.5.10 LTS headless (Cycles OptiX for previews) + Python 3.11 / numpy 2.3 / Pillow 12.3
**Status:** complete, reproducible, independently audited (`glb_report.json`)
**Final numbers:** GLB **15.69 MB** (≤ 22 MB budget), **315,407 tris**, 283,995 glTF vertices, **71 kit mesh nodes** +
root empty `FengqiaoHao`, **44 materials**, **44 embedded images (5.33 MB)**, AABB `(−2.981, −0.554, −11.303) …
(+2.993, +6.900, +11.872)` → **5.97 × 7.45 × 23.18 m**.
Deliverables: `boat.glb`, 5 Cycles previews (1440×900) + `MANIFEST.md` under `public/models/ship/exterior/`, scripts +
textures + sources here. Nothing in `src/**`, `index.html`, `package.json`, `dist/**` or another agent's files was modified.

---

## 1. Direction: assets first, kit-of-parts second

The user asked to (a) search for free/open assets before modelling and record URLs & licences, and (b) build even
custom pieces as reusable, independently named kits with shared pivots / material slots. Both shaped this delivery:
external **CC0 PBR texture sets** are embedded for wood, plaster, roof slate, rope and canvas, while *all geometry* is
self-built as a 71-node kit because no free model fit the brief and node contract.

### 1.1 Free / open model survey (FAB, Sketchfab, CC0 catalogues)

Searched FAB.com, Sketchfab, Open3DModel and CC0 galleries for: Chinese junk / wooden canal boat / sampan / Jiangnan
architecture / Chinese tiled roof kits. Findings (retrieved 2026-12-20):

| Candidate | Source URL | Licence / price | Verdict |
| --- | --- | --- | --- |
| “Chinese Junk Boat — Traditional Asian Sailing Ship” (FBX/GLB/USDZ, detailed wood, multi-panel sails) | https://www.fab.com/listings/2242fcdf-e0f0-4c10-bc65-1c737b43236b | FAB listing; free/paid status and licence not verifiable without account; sailing junk with sails, not a motorised canal houseboat | **Not reused** — licence unclear, wrong vessel class, no tiled pavilion / radar / flag / helm nodes |
| “Chinese Junk Inspired Boat with Sails, Paddles” by zorinda (10.4k tris, CC BY 4.0) | https://sketchfab.com/3d-models/chinese-junk-inspired-boat-with-sails-paddles-683ba5a442ae43ebbe041fe69327ad7e | CC Attribution 4.0 (attribution required), 10.4k tris | **Not reused** — westernised stylised sail junk, wrong topology/scale, attribution strings would ship with the asset |
| “Chinese boat” by local.yany (54.1k tris, CC BY) | https://sketchfab.com/3d-models/chinese-boat-df5de16d9aa249eda96e9efa4944b69a | CC Attribution | **Not reused** — historical open boat, no superstructure, wrong scale |
| “Old Chinese Wood Boat” / “Chinese Junk Ship & Boat” | https://open3dmodel.com/3d-models/3d-model-chinese-junk-ship-boat_109646.html | “Personal use or education”, .max/.c4d only | **Excluded** — non-commercial licence |
| “Chinese Junk Ship” (18,984 tris, 1 mesh, 2.4 MB GLB) | https://mint.gg/free-3d-models/chinese-junk-ship | CC0 1.0 | **Not reused** — stylised low-poly sail junk with pagoda stern, incompatible art direction and single-mesh structure |
| FAB “free” Chinese architecture / roof-tile / Jiangnan house kits | FAB search | Mixed licences, mostly paid or engine-specific packs | **Not reused** — none matched a 22.4 m steel-wood cargo houseboat; kit approach implemented procedurally instead |

**Conclusion:** nothing from FAB/Sketchfab/Open3DModel was embedded or copied. No paid or unlicensed asset was used.
The final boat is an original design (motorised canal cargo houseboat with double tiled hip roofs), so third-party
model geometry would not have matched either the silhouette or the `RADAR`/`FLAG`/`HELM` contract anyway.

### 1.2 External CC0 texture sets actually embedded (all CC0 1.0 Universal — no attribution required)

Raw files are kept in `external/` with the exact download URLs, and the provenance table is `external/sources.json`.

| Asset (provider) | Author(s) | URL | Licence | Where it is used | Modification |
| --- | --- | --- | --- | --- | --- |
| **Rosewood Veneer1** (Poly Haven) | Jenelle van Heerden | https://polyhaven.com/a/rosewood_veneer1 | CC0 1.0 | `M_Teak` — gunwale cap, rails, posts, bars, window sills, furniture | 2K diffuse/normal-GL/ARM → 1024², warm honey tint, ORM kept, roughness slightly tuned in material |
| **Dark Wood** (Poly Haven) | Dario Barresi, Dimitrios Savva, Rico Cilliers | https://polyhaven.com/a/dark_wood | CC0 1.0 | `M_DarkWood` — structural posts/beams, lattice, window casings, door stiles, coamings, crates | 2K → 1024² (ORM 512), slightly darkened/warmed |
| **Lacquered Cherry Wood** (Poly Haven) | Jenelle van Heerden, Rico Cilliers | https://polyhaven.com/a/lacquered_cherry_wood | CC0 1.0 | `M_RedLacquer` — doors, plaque board, fretwork, fascia boards, corbels, crate braces, barrel head | 1K → 1024² (normal/ORM 512), shifted toward oxblood-red |
| **Grey Roof Tiles 02** (Poly Haven) | Rob Tuytel | https://polyhaven.com/a/grey_roof_tiles_02 | CC0 1.0 | `M_RoofTile` — pan-tile bed under the geometric tube-tile rows | 2K → 1024², cooled toward blue slate, ORM → 512 |
| **White Plaster 02** (Poly Haven) | Rob Tuytel | https://polyhaven.com/a/white_plaster_02 | CC0 1.0 | `M_Plaster` — cream deckhouse walls | 2K → 1024², warmed to cream, normal/ORM → 512 |
| **Rope 001** (ambientCG) | ambientCG | https://ambientcg.com/view?id=Rope001 | CC0 1.0 | `M_Rope` — mooring lines, coils, fenders, lashings, mast stays, halyards, jar ties, bucket handle | 1K zip → 512² tiling, warm tint, AO+roughness → ORM, NormalGL kept |
| **Fabric 028** (ambientCG) | ambientCG | https://ambientcg.com/view?id=Fabric028 | CC0 1.0 | `M_TarpOlive`, `M_TarpBrown` — cargo tarps (canvas weave base, normal, roughness) | 1K → 1024², tinted olive/brown, procedural stains/seams/stencils composited in `make_textures.py` |

Poly Haven licence: https://polyhaven.com/license · ambientCG licence: https://docs.ambientcg.com/license/ — both CC0
1.0 Universal (public domain dedication, commercial use allowed, no attribution required; credits given here voluntarily).

### 1.3 Self-built procedural maps (`make_textures.py`, deterministic seeds)

`hull_teal_*` (2048×1024 painted steel: 4 plate seams + 2 strakes, rivets, run-off drips, salt bloom, chalking),
`hull_red_*` (anti-fouling red-brown, algae, barnacle speckle), `deck_*` (2048×1024: 24 planks tile, caulk grooves,
staggered butt joints, nails, grain, damp/foot-wear), `rooftile_*` (fallback, unused), `tileglaze_*` (glazed slate-blue
ceramic tube tiles with 4 overlap joints, lime wear), `tileend_base` (瓦当 coin/cloud motif), `flag_base` (vermilion
silk, gold ring, 漕, gold clouds, borders, grime), `plaque_fengqiao` (rosewood, gold key-fret frame, embossed 枫桥号
in KaiTi, red seal 漕, latin caption), `transom_name` (vermilion board, gold border, 枫桥号 + seal + wave scrolls),
`side_name.png` (bow name / FENGQIAO HAO / 苏州·漕运 017 / seal, alpha), `draftmarks.png` (2.0…1.0, alpha),
`eye.png` (ship's eye, alpha), `window_glow` (warm paper gradient + faint interior silhouettes), `lantern_base`
(ribbed red silk, gold bands, 福), `bamboo_base`. Fonts: `simkai.ttf` (calligraphy), `simhei.ttf`, `georgiab.ttf`,
`arialbd.ttf`. Then `optimize_sizes()` right-sizes secondary maps so the GLB stays far below 22 MB.

---

## 2. Self-built kit inventory & assembly guide

The whole ship is generated by `boat_geo.py` as **71 independent nodes** under the root empty `FengqiaoHao`.
Each node is a complete kit piece: local-space mesh, pivot at its practical attach/base/rotation point, shared
materials. `MANIFEST.md §4` lists every node with pivot, triangle count and material slots. Generator map:

| Kit family | Nodes | Generator (`boat_geo.py`) | Pivot / axis | Reuse & assembly notes |
| --- | --- | --- | --- | --- |
| Hull shell | `KIT_Hull` | `build_hull`, `build_transom`, `HULL_CTRL`, `hull_at/hull_pt/theta_for_y` | root origin | 13 control stations → 121 Catmull-Rom stations × 5 paint bands. Change `HULL_CTRL` to re-proportion; bands stay glued to y / sheer. Includes full underwater body to keel `y = −0.554`. |
| Hull trim | `KIT_Hull_Trim` | `build_gunwale_and_trim` | root origin | gunwale caps, tapered teak belting with brass finials, 92 brass bolt heads, gilded sheer moulding. |
| Hull graphics | `KIT_Hull_Decals` | `build_hull_decals` | root origin | name, draft marks, ship's eyes + brass eyebrows on both bows; transom name board 2.26×0.83 m with frame, beads, bosses & cloud brackets. Decals conform to the hull surface analytically. |
| Deck | `KIT_Deck` | `build_deck` | root origin | cambered plank field + teak margin planks + king planks. |
| Prow / bow | `KIT_Bow_Stem`, `KIT_Bow_Post` | `build_bow_stem`, `build_bow_post` | stem root-origin; post at deck `(0,1.908,10.52)` | carved dark-wood cutwater with brass leading strip, gilded cloud volute, keel strip; red-lacquer bow post with ruyi finial, forward lantern bracket, brass searchlight + yoke. |
| Railings | `KIT_Rail_Side_Port`, `KIT_Rail_Side_Stbd`, `KIT_Rail_Aft` | `build_rail_side`, `build_rail_aft`, `turned_post` | root origin | reusable segment generators: handrail + mid rail sweeps, 24 turned balusters with brass collars, newel posts with brass urn finials, mortised aft rail + transom cap. |
| Deckhouse | `KIT_Deckhouse_Shell`, `KIT_Deckhouse_Frame` | `build_deckhouse` | root origin | raised-panel teak plinth, cream wall body, teak flat roof plate ahead of roof A, dark timber posts/top plates/sills/heads, red-lacquer inlays, 挂落 fretwork row (`fret_row`, 37 modules, 回纹). |
| Windows | `KIT_WindowSet_Deckhouse` | `add_lattice_window` | root origin | 12 applied lattice windows (4 per side, 2 rear, 2 front): teak casing, red-lacquer bead, glowing paper, real 3×3 bar lattice + centre 回纹 square + brass studs, sill, apron lozenge + boss. To reuse elsewhere call `add_lattice_window(mb, pos, facing, w, h)`. |
| Door | `KIT_Door_Rear` | inside `build_deckhouse` | threshold centre `(0,1.02,−8.73)` | double red-lacquer leaves with dark stiles/rails, glowing lattice tops, raised panels, brass ring handles, studs, kick strips, red architrave with 门簪, teak threshold & step. |
| Plaque | `KIT_Plaque` | inside `build_deckhouse` | board centre `(0,2.60,−8.83)`, baked tilt −0.24 rad | lacquer board, textured face, dark frame + gold pinstripes, brass bosses, suspension rods. Hung in front of door head/frieze under the eave. |
| Roofs (×2) | `KIT_Roof_Main_{Tiles,Ridge,Eaves}`, `KIT_Roof_Bridge_{Tiles,Ridge,Eaves}` | `HipRoof`, `build_roof`, `build_roofs` | root origin (kit assembled in place) | **main:** eave 4.68×4.88 m, ridge 2.12 m, eave y 2.98, ridge y 3.68, lift 0.42, overhang 0.24. **bridge:** eave 3.96×3.28 m, ridge 1.16 m, eave 4.56, ridge 5.06, lift 0.34. Tiles = hyperbolic-paraboloid-like 4-face curved pan bed + 80/72 individual half-round tube-tile rows with 瓦当 caps, drip tiles. Ridge = 正脊 sweep with brass banding, 2 curled 鸱吻 horn finials, 宝顶/brass spire finial, 8 hip ridges (垂脊) each with 3 ridge beasts + gilded flying-eave horn. Eaves = closed-loop lacquer fascia + brass bead, ~170 tapered rafters with gilded tips, 8 curved corner beams with brass finials, 36 simplified dougong bracket sets. Reuse: instantiate `HipRoof(cz,hw,hl,rl,y_eave,y_ridge,lift,ext)` and call `build_roof(tag, roof, tile_pitch=…)`. |
| Wheelhouse | `KIT_Wheelhouse` | `build_wheelhouse` | root origin | teak floor slab & sill/header beams, cream panels, dark mullions & posts, red-lacquer lower panels with brass vent rosettes, 11 glass panes (3 front, 3 rear, 4 side + centre), brass crest, 4 carved corbels with brass scrolls. |
| Bridge interior | `KIT_Bridge_Interior` | `build_bridge_interior` | root origin | console cabinet + red-lacquer top, raked gauge board with 5 brass gauges, compass binnacle, engine telegraph, chart, ceiling beams + warm brass lamp, rear bulkhead with raised panels. |
| Helm | `HELM` | end of `build_bridge_interior` | hub centre `(0,4.02,−2.95)`; local Z = axle | 8-spoke wheel, brass hub, turned handles, axle. Animate `rotation.z`. |
| Mast / radar | `KIT_Mast`, `RADAR` | `build_mast_and_radar` | mast base `(0,5.04,−3.28)`; RADAR yaw axis `(0,5.90,−3.28)` | static mast with brass collars, yard, 4 rope stays with brass eyes, masthead lamp; rotating pedestal + scanner bar (local X) + teal stripes + brass ends + whips + red beacon. Animate `RADAR.rotation.y`. |
| Funnel | `KIT_Funnel` | `build_funnel` | `(0,3.36,−5.50)` on the roof, baked 5° rake | teal collar skirt with brass bands, cream body with 20 flutes per section, deep-teal waist band + brass builder's plate, brass hoops, soot-black crown with bore, 3 brass steam pipes with goosenecks, steam whistle. |
| Flagpole / flag | `KIT_Flagpole`, `FLAG` | `build_flagpole_and_flag` | pole base `(0,1.309,−10.35)`; flag hoist `(0,4.869,−10.35)` | turned brass/teak footer, red-lacquer pole with 5 brass bands, gilded ball + spear finial, halyard, cleat; swallow-tail wavy flag 26×10. Animate `FLAG` small sway only. |
| Cargo hatches | `KIT_Hatch_01`, `KIT_Hatch_02` | `make_hatch` | deck centre `(0,1.074,2.35)` / `(0,1.142,5.15)` | beveled dark coaming + teak cap & stile, brass corner irons with rivets, 40×40 parametric draped tarp (dome, folds, skirt, pooled corners, clamp at deck) with CC0 canvas PBR, 5 tied ropes with knots, 24 brass grommets + lashing tails. Olive tarp has 漕/枫桥 stencils, brown 枫桥. `tarp_mat`/`seed`/`w`/`l` are parameters. |
| Lanterns ×9 | `KIT_Lantern_01…09` | `make_lantern`, `LANTERN_POS` | hanging point (cord top) | cord, brass cap, 24-seg glowing silk body with 「福」, 16 bamboo-silk ribs, lower cap, brass bead and 9-strand tassel. Scale varies 0.72–0.98. Change `LANTERN_POS` and call `build_lanterns()`. |
| Lifebuoys ×3 | `KIT_Lifebuoy_01…03` | `make_lifebuoy` | ring centre | 8 alternating orange/cream arcs, 4 rope lashings + grab loops, brass hook. Two on deckhouse sides, one on aft rail. |
| Bollards ×8 | `KIT_Bollard_01…08` | `make_bollard` | base centre on deck, local +X = rope tail side | iron base plate, two turned bitts with brass bolt covers, crossbar with brass urn caps, 4 rope turns, rope tail arcing over the gunwale. |
| Fenders ×6 | `KIT_Fender_01…06` | `make_fender` | rail attach point | rope-wrapped fenders (4) & treaded tyre fenders with rope lashings (2), gooseneck lines. |
| Ropes | `KIT_MooringLine_01/02`, `KIT_RopeCoil_01…03` | `build_mooring_lines`, `make_rope_coil` | line start at bow bollard; coil base centre | catenary lines draped from bow bollards over the rail along the hull to the midship bollards (2 sides); 4–5-turn coils with loose tails. |
| Crates ×4 | `KIT_Crate_01…04` | `make_crate` | base centre, euler rot allowed | teak body, dark corner battens, rails, red-lacquer diagonal braces on all 4 faces, brass corner straps & plate. |
| Wine jars ×4 | `KIT_Jar_01…04` | `make_jar` | base centre | three glazed colours (brown/cream/teal), cream shoulder band, red cloth cap tied with rope, diamond label lozenge. |
| Daily life | `KIT_Bucket_01`, `KIT_Punt_Pole_01` | `make_bucket`, `make_punt_pole` | base centre | cooper-style bucket with iron hoops & rope handle; 6.35 m bamboo punt pole with brass ferrules lying along the port walkway. |

### Assembly recipe (current layout)

1. Hull → trim → deck → rail segments (port, stbd, aft) → bow stem, bow post.
2. Deckhouse shell → frame/fretwork → window set → door → plaque → roofs (main first, then bridge on the wheelhouse).
3. Wheelhouse → bridge interior → HELM → mast + RADAR → funnel → flagpole + FLAG.
4. Decals, then cargo (hatches, crates, jars, coils, bucket, pole) and loose props (lanterns, lifebuoys, bollards,
   fenders, mooring lines).

To build a variant: edit the dimension constants at the top of `boat_geo.py` (`HULL_CTRL`, `ROOF_A`, `ROOF_B`,
`DS_*`, `WH_*`, `LANTERN_POS`, prop lists in `build_cargo` / `build_props`), or instantiate individual props with
`make_bollard(i, pivot, rot)` / `make_lantern(i, pivot, scale)` / `make_crate(...)` on any deck. For UE:
import the GLB, keep its node hierarchy; the kit names make it straightforward to convert to Blueprint/Static Mesh
pieces later.

---

## 3. Verification (independent GLB audit — `verify_glb.py`, stdlib only)

```
GLB AUDIT  public/models/ship/boat.glb
  size: 15.69 MB | nodes 72 (mesh nodes 71) | materials 44 | images 44 | tris 315407 | verts 283995
  embedded images: 5.33 MB | extensions: KHR_materials_clearcoat, KHR_materials_emissive_strength
  bounds glTF (x port, y up, z bow): min=[-2.981, -0.554, -11.303] max=[2.993, 6.9, 11.872] dims=[5.973, 7.454, 23.175]
  root 'FengqiaoHao' present: True | direct children: 71
  contract RADAR  -> origin=[0, 5.9, -3.28] tris=1428 path=FengqiaoHao/RADAR
  contract FLAG   -> origin=[0, 4.8688, -10.35] tris=520 path=FengqiaoHao/FLAG
  contract HELM   -> origin=[0, 4.02, -2.95] tris=3636 path=FengqiaoHao/HELM
```

* Orientation check: hull extends `z = −11.10 … +11.25` (bow `+Z`), max width `x = ±2.624` (port `+X`), keel
  `y = −0.554`, waterline at `y = 0`. Radar top `y = 6.90`, wheelhouse roof ridge `y = 5.06`, funnel top `y = 5.54`.
* Alpha modes: `M_Glass`, `M_SideName`, `M_Draft`, `M_Eye` = `BLEND`; all others `OPAQUE`. All 44 materials `doubleSided: true`.
* Texture binding verified for every material (baseColor / normal / metallicRoughness / occlusion / emissive) — see
  `glb_report.json → materials[]` and `images[]` (mime, WxH, bytes, SHA-1). No unused images are embedded
  (`unused_images: []`).
* No cameras, lights, animation, preview meshes or sprites in the GLB (only nodes listed in §4 of MANIFEST).
* Preview geometry lives in the Blender `Preview` collection and is never selected for export.

---

## 4. Iteration log (what the renders taught us)

| Round | What we saw | What changed |
| --- | --- | --- |
| **R0 — first assembly** (`t1`, 24 spp) | Roof tiles, lanterns, glowing windows and silhouette already worked. But brass bracket blocks floated above the roofs and scattered into the sky; the helm, flag and plaque were missing from their places (found as stray objects on the midship deck); the rear plaque was hidden; transom text was mirrored; a tree blocked the side camera; GLB was 23.88 MB. | Root causes: (1) `flat_box` rotated about the world origin instead of its centre → all rotated bracket boxes flew off (fixed to rotate about `c`); (2) `finish_part` subtracted the pivot from parts already modelled in local space (`KIT_Plaque`, `HELM`, `FLAG` ended up near the origin) → switched to direct `register()`; (3) face vertices were reversed for the Y-up→Z-up mirror without reversing per-corner UVs → text mirrored; fixed in both `realize` and `realize_preview`; (4) plaque moved down/forward and shrunk 0.92× so it hangs in front of the frieze, clear of the eave; (5) far bank widened (half-width 12.2 → 18.6 m), houses/trees pushed back; (6) textures right-sized (`optimize_sizes`: secondary normals/ORM to 512–1024, tarp normal 512) → GLB 23.88 → **15.69 MB**. |
| **R1 — layout & lighting** (`v3`) | Boat read well but was small and high in the rear frame; the teal topsides were under-represented; the sky was pale; the backdrop trees were in the side camera's path and the bank too close, making houses look like toys; top view cropped the stern; plaque hidden under eave. | Rear camera lowered/closer (elevation ≈ 13°), sun raised to 8.4 and warmed, sky ramp warmed, exposure +0.55, more varied 7-blob tree crowns, more trees along both banks, near rows moved to |x| ≈ 22, houses to |x| ≈ 29–34, bridge widened to cross the 37 m canal, DOF opened to f3.6–4.2, plaque repositioned (visible under eave). |
| **R2 — final composition** (`v4/v5`, 72 spp @ 1440×900) | Rear hero: transom name board fully in frame with bottom margin, name readable; side hero: bow lantern/post fully in frame; top view: whole boat + transom + bridge; warm sunset gradient & lush banks. | Rear cam `(8.6,7.9,−21.4)→(0.15,2.02,−0.8)` 38 mm; side `(19.8,5.7,17.2)→(−0.1,2.0,1.0)` 41 mm; top `(5.8,22.4,27.8)→(0,0.85,0.75)` 35 mm; front `(−12.9,4.6,16.0)→(0.1,2.35,1.2)` 43 mm; detail `(6.0,5.7,−14.8)→(0.15,2.55,−6.5)` 52 mm. Bridge interior bulkhead emission 1.05 → warm wheelhouse windows from outside. |
| **R3 — audit fix** | Audit showed `KIT_Hull` bottom at `y = 0` (the first paint band started at the waterline instead of the keel), leaving the hull open underwater. | `build_hull` first band now starts at the keel centreline (`theta = 0`, 9 sub-segments) and skips zero-width rows at bow/stern; keel at `y = −0.554`; triangle count 314,031 → **315,407**; GLB 15.69 MB. Final previews re-rendered from the final geometry. |

Look-dev renders (`_t1/_t2/_v3/_v4/_v5/_dbg*`) were removed after the final pass; only the five final 1440×900 previews
plus `MANIFEST.md` remain in `public/models/ship/exterior/`.

---

## 5. Deviations from the reference layout (`src/ship/model.ts`) and brief

* **Wheelhouse** moved forward to `z −4.50 … −2.06` (was `−5.05 … −2.25`) and its base lowered to `y 3.00`, top 4.52,
  so that it stands on the forward flat roof plate and just kisses the forward slope of the main tiled roof, instead
  of penetrating a flat slab. The tiled bridge roof rises to `y 5.06`.
* **Funnel** at `z = −5.50` (was −6.45) so that it emerges from the forward hip slope of the main roof and clears the
  wheelhouse; it is raked 5° aft. Top at `y ≈ 5.54` (was 5.1), radar origin `(0, 5.90, −3.28)` (was `(0, ~5.84, −3.65)`).
* **Roofs are real hipped tile roofs** rather than the reference slab + pyramid: the main roof spans `z −9.14 … −4.26`
  and covers ~63 % of the deckhouse; the forward ~1.5 m of the deckhouse top is a teak flat roof plate under the
  wheelhouse, with the forward overhang carried on four carved corbels.
* **Hatches** narrowed to 2.30 m / 2.12 m (from 2.55 / 2.85) to guarantee 1.2 m side walkways inside the new railings.
* **Draft scale** decal `2.0 … 1.0` is stylistic (see MANIFEST §7).
* **Overall length** hull loft 22.35 m (`−11.10 … +11.25`); with the carved prow volute and the transom name board
  the AABB is 23.18 m (`−11.303 … +11.872`). Hull beam 5.25 m; 5.57 m over gunwale caps; 5.97 m including fenders.
* **`FLAG` orientation**: flies toward port-bow `(+0.80, 0, +0.60)` instead of starboard so its face reads from the
  follow / hub cameras at port-aft; origin is at the hoist on the pole as requested.

---

## 6. Performance notes (Three.js / UE5)

* 315k tris, 44 materials, 71 nodes, one 15.69 MB GLB — loads directly with `GLTFLoader` / UE Interchange (no external
  texture files, no Draco/KTX2 requirement, no required extensions). First paint embeds ~5.3 MB of JPEG/PNG.
* Draw calls ≈ 180 primitives (material groups per node) unless meshes are merged; the kit structure prioritises
  modularity over minimal draw calls. For a lower draw-call budget, merge static `KIT_*` pieces by material at import
  while keeping `RADAR`, `FLAG`, `HELM` separate.
* Transparent materials: `M_Glass` (10 panes in one node), three hull decal families. Glass sorting is stable because
  all panes live in one mesh.
* Emissive materials use `KHR_materials_emissive_strength` (2.3 / 2.4 / 5.0 / 4.0 / 1.05). Three.js ≥ r150 reads it;
  older loaders need `emissiveIntensity` set manually. Add point lights / sprites at the lantern pivots and behind
  the windows for the intended bloom look.
* Shadows: `castShadow` on hull, houses, roofs, funnel, rails, props; `receiveShadow` on all; `FLAG` wants
  `shadowSide = DoubleSide`.

---

## 7. Rebuild

```powershell
$py = "C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
& $py tools/blender/ship-exterior/fetch_cc0.py            # CC0 downloads -> external/, derived cc_* maps
& $py tools/blender/ship-exterior/make_textures.py        # procedural maps + right-sizing
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' --background --factory-startup `
    --python tools/blender/ship-exterior/build_boat_exterior.py -- --only all --samples 72 --res 1440x900
& $py tools/blender/ship-exterior/verify_glb.py           # audit -> glb_report.json
```

Total on this machine (i3-14100F + RTX 3050 4 GB): ~2 min build + export + five 1440×900 Cycles previews; texture
generation ~1.5 min; CC0 download ~20 s. Deterministic seeds everywhere — no random state varies between runs.

---

## 8. Known issues

See `public/models/ship/exterior/MANIFEST.md §7` (glass alpha sorting, simplified bridge interior, decal draft scale,
no LODs, stylised preview backdrop, baked rotations, etc.). None affect the exterior hero use in follow / high / hub
cameras or the `RADAR` / `FLAG` / `HELM` animation contract.
