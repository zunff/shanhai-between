# 「枫桥号」 exterior — MANIFEST

Canal-flagship hero asset for 《山海之间》. A motorised Jiangnan canal cargo houseboat (内河货运画舫):
deep-teal riveted hull, cream sheer/boot stripes, teak deck, timber-framed cream deckhouse with 10 glowing
lattice windows + carved double door + hanging 「枫桥号」 plaque, two **real-geometry Chinese hip roofs**
(half-round tube tiles 筒瓦, pan-tile bed 板瓦, ridges 正脊/垂脊, ridge beasts, gilded flying-eave horns,
dougong brackets, rafters, corner beams), glazed funnel, radar mast, stern swallow-tail 「漕」 flag, 9 red
lanterns, two tarped cargo hatches, crates, wine jars, rope coils, lifebuoys, fenders, mooring lines, punt pole,
bucket, bow searchlight + carved prow, ship's eyes, name & draft decals.

Built procedurally with Blender 4.5.10 LTS + numpy/Pillow by `tools/blender/ship-exterior/*` (nothing in
`src/**`, `index.html`, `package.json`, `dist/**` was touched; `wheelhouse.glb` and `interior/` belong to another agent).

---

## 1. Files

| File | Size | What |
| --- | --- | --- |
| `public/models/ship/boat.glb` | **15.69 MB** (16,452,028 bytes) | GLB, 71 kit nodes + root empty, 44 materials, 44 embedded images (5.33 MB), **315,407 tris** / 283,995 glTF verts |
| `public/models/ship/exterior/boat_rear_34.png` | 1440×900 Cycles | **Hero rear 3/4** (follow-camera direction; port-aft high, 38 mm) |
| `public/models/ship/exterior/boat_side.png` | 1440×900 Cycles | **Side-front 3/4** (port bow, 41 mm) — full profile, eye/name/draft marks |
| `public/models/ship/exterior/boat_top_rear.png` | 1440×900 Cycles | **High rear overview** (high-camera direction, 35 mm) — roofs & cargo |
| `public/models/ship/exterior/boat_front.png` | 1440×900 Cycles | Front 3/4 from starboard-bow, 43 mm — wheelhouse interior & foredeck life |
| `public/models/ship/exterior/boat_detail_rear.png` | 1440×900 Cycles | Close-up of roof, plaque, door, windows, lanterns, flag (52 mm) |
| `tools/blender/ship-exterior/REPORT.md` | — | External CC0 sources & licences, kit list + assembly guide, iteration log, audit, known issues |
| `tools/blender/ship-exterior/glb_report.json` / `build_stats.json` | — | Independent GLB audit / build stats (machine-readable) |
| `tools/blender/ship-exterior/*.py` | — | Reproducible pipeline: `fetch_cc0.py`, `make_textures.py`, `boat_geo.py`, `preview_scene.py`, `build_boat_exterior.py`, `verify_glb.py` (see `README.md`) |
| `tools/blender/ship-exterior/textures/`, `external/` | 11.4 MB / 47 MB | Generated maps + raw CC0 downloads & `sources.json` |

Previews: Cycles (OptiX GPU), 72 spp, AgX Medium High Contrast, warm afternoon sun (port-aft, ~31° elevation),
procedural canal water / sunset sky / Jiangnan backdrop. **Preview objects live in the Blender "Preview" collection
and are NOT in the GLB** (no lights, cameras, water, backdrop, animation or sprites are exported).

---

## 2. Coordinates, scale & bounds

* **glTF space** (as exported, Y-up): **`+X` = port / 左舷**, **`+Y` = up**, **`+Z` = bow / 船头**. Units = metres.
* **Waterline `y = 0`**; root `FengqiaoHao` origin = `(0, 0, 0)` = midship centre at the waterline.
* Blender was authored Z-up with bow = `-Y`, port = `+X`; `realize()` converts `(x,y,z)_gltf → (x,−z,y)_Blender`
  and the exporter converts back, so the shipped GLB is directly in the space above.

| Quantity | Value (glTF) |
| --- | --- |
| AABB min → max | `(−2.981, −0.554, −11.303)` → `(+2.993, +6.900, +11.872)` |
| AABB dims (X beam, Y height, Z length) | `5.973 × 7.454 × 23.175 m` |
| Hull loft (KIT_Hull) | `z −11.10 … +11.25` (22.35 m), `y −0.554 … +2.46` (sheer at bow), beam `x ±2.624` (5.248 m) |
| Gunwale cap / rub rail extents (KIT_Hull_Trim) | `x ±2.784` (5.57 m), `z −11.195 … +11.249`, `y 0.352 … 2.441` |
| Overall length incl. carved bow stem/scroll & transom name board | `−11.303 … +11.872` (23.175 m) |
| Overall beam incl. fenders | `±2.993` (5.973 m) |
| Deck at midship | `y ≈ 1.02` (sheer 1.12 − 0.105 + camber) |
| Deckhouse | `z −8.68 … −2.55`, `x ±1.84`, wall top `y 3.00`; plinth `y 1.02 … 1.50` |
| Main hip roof | eave rect `x ±2.34`, `z −9.14 … −4.26`, eave `y 2.98`, ridge `y 3.68`, ridge `z −7.76 … −5.64`; gilded corner tips rise to `y ≈ 3.52`, `x ≈ ±2.73`, `z ≈ −9.45 / −3.94`; 宝顶 finial top `y ≈ 4.44` |
| Wheelhouse | `z −4.50 … −2.06`, `x ±1.53`, `y 3.00 … 4.52`; forward overhang 0.49 m on 4 carved corbels |
| Bridge hip roof | eave rect `x ±1.98`, `z −4.92 … −1.64`, eave `y 4.56`, ridge `y 5.06`, ridge `z −3.86 … −2.70`; corner tips to `y ≈ 4.98`; spire finial top `y ≈ 5.61` |
| Mast + RADAR | mast base `y 5.04` (ridge) → yaw pivot `y 5.90`; scanner bar `y ≈ 6.15`, top beacon `y ≈ 6.43`; whip antennas to `y ≈ 6.90` |
| Funnel | axis base `(0, 3.36, −5.50)`, top ring `y ≈ 5.42`, crowned radius 0.465 m, 5° aft rake; top of pipes `y ≈ 5.54` |
| Flagpole | base deck `y 1.309`, top finial `y ≈ 5.72`, at `z = −10.35` |
| Bow post + searchlight + lantern arm | base `(0, 1.908, 10.52)`; post top `y ≈ 4.08`, lantern arm tip `z 11.01`; prow scroll tip `z 11.872` |
| Cargo hatches | `KIT_Hatch_01` centre `(0, 1.074, 2.35)`, tarp footprint `2.72 × 3.00 m`; `KIT_Hatch_02` centre `(0, 1.142, 5.15)`, `2.54 × 2.64 m` |
| Draft marks | waterline stripes: red anti-fouling `y < 0.075`, cream boot stripe `0.075 … 0.205`, gilded line `0.205 … 0.245`, teal topsides `0.245 … sheer−0.215`, cream sheer stripe `sheer−0.215 … sheer` |

### Mapping to the legacy `src/ship/model.ts` (read-only reference)

| Legacy (`model.ts`) | New `boat.glb` | Note |
| --- | --- | --- |
| hull stations `z −11.1 … 11.25`, `w 0.05 … 2.62`, sheer `1.12 … 2.45`, bottom `−0.55 … 0.72` | same envelope, Catmull-Rom smoothed control stations (13 → 121 stations), superellipse bilge, full underwater body, bulging transom | smoother, 5 material bands, 2 teak strakes + 100 brass bolts |
| deck `y ≈ sheer − 0.10` | `sheer − 0.105 + 0.045` camber | teak planks + caulk + nails + margin planks |
| deckhouse `z −8.65 … −2.55`, `w 3.65`, top `3.02` | `z −8.68 … −2.55`, `x ±1.84`, top `3.00` | + plinth, timber frame, fretwork, real lattice windows, carved door |
| wheelhouse `z −5.05 … −2.25`, `w 3.05`, `y 3.12 … 4.62` | `z −4.50 … −2.06`, `x ±1.53`, `y 3.00 … 4.52` | moved 0.2–0.5 m forward so it sits on the forward flat roof and clears the main tiled roof; top 4.52 then tiled roof to 5.06 |
| funnel `z −6.45`, top `5.1` | `z −5.50` (through forward hip slope of main roof), top `5.54` | moved forward to keep clear of the wheelhouse and sit on the main roof |
| flagpole `z −10.35`, finial `y 5.77` | `z −10.35`, top `y ≈ 5.72` | same spot; taller carved footer; flag at `y 4.87` |
| radar `(0, 5.84, −3.65)` | `RADAR` origin `(0, 5.90, −3.28)` | follows the new wheelhouse/ridge centre |
| `HELM` `(0, 3.9, −3.08)` | `HELM` origin `(0, 4.02, −2.95)` | hub centre; wheel radius ≈ 0.32 m (handles to 0.48 m) |
| hatches `z 2.35` (`w 2.55, d 3.0`) & `z 5.05` (`w 2.85, d 2.45`) | `z 2.35` (`2.30 × 2.65`) & `z 5.15` (`2.12 × 2.30`) | narrower to leave 1.25 m walkways both sides with real railings |
| first-person eye `(0, 4.13, −4.25)` | n/a — exterior is hidden in first person (`wheelhouse.glb` takes over) | `HELM` & `KIT_Bridge_Interior` are still in the GLB as silhouette/interior for the exterior views |
| `canal-boat` root, children `radar`, flag mesh, `helm` | root empty **`FengqiaoHao`**; children **`RADAR`**, **`FLAG`**, **`HELM`** plus 68 `KIT_*` nodes | see §3 |

---

## 3. Animated-node contract (JS / UE)

All three are **direct children of the root `FengqiaoHao`** (path `FengqiaoHao/<NAME>`), single mesh nodes, their
mesh vertices are in node-local space and the node origin sits at the pivot below (glTF space). No rest rotation or
scale is stored on any node — rotations are baked into vertices, so node rotation = rotation about the stated axis.

| Node | Origin (glTF) | Local geometry | Animation axis / notes |
| --- | --- | --- | --- |
| **`RADAR`** | `(0, 5.90, −3.28)` | rotating pedestal drum + **scanner bar along local X** (1.22 m long, 0.215 m deep), teal waist stripes, brass end caps, red top beacon, 2 whip antennas up local Y to `+0.96`. Tris 1,428. | **Rotate about Y** (yaw). Origin is the yaw axis at the mast top; bar sweeps the XZ plane. Static mast/stays/lamp are in `KIT_Mast` (pivot `(0, 5.04, −3.28)`). `radar.rotation.y = ω·t` works as-is. Tip radius ≈ 0.70 m, height 5.90 → 6.90. |
| **`FLAG`** | `(0, 4.8688, −10.35)` | swallow-tail cloth, hoist at local origin, **flies toward `(+0.80, 0, +0.60)` (port-bow)** with length ≈ 1.28 m, height 0.72 m, wavy/scalloped surface 26×10 grid, double-sided `M_Flag` (「漕」 emblem, gold ring/clouds/border, vermilion field). Tris 520. | The cloth's front face normal ≈ `(0.60, 0, −0.80)` (aft-port), i.e. it reads face-on from the follow & hub cameras. **Rest pose is already flying**; JS should only add small sway: `rotation.y = sin(t·2.6)·0.10 + 0.05`, `rotation.x = sin(t·4.1)·0.06` (keep |y| ≤ 0.35 rad to avoid clipping the roof/flagpole). No rest rotation is applied to the node. |
| **`HELM`** | `(0, 4.02, −2.95)` | 8-spoke teak wheel, brass hub & turned handles, rim radius 0.32 m (handles to 0.48 m), brass axle towards the console, **local Z = axle**, wheel tilted 0.20 rad about X in the mesh (top leans to bow). Tris 3,636. | **Rotate about local Z**: `helm.rotation.z = steerVis · k` (matches legacy `this.boat.helm.rotation.z = st.steerVis * 4.6`). Local Z is the axle normal, so the tilt is preserved while spinning. Sits in front of the console inside the bridge glass; visible through the windshield/rear/side panes. |
| optional | | `KIT_Bridge_Interior` (console, gauges, compass, telegraph, chart, ceiling lamp) and `KIT_Wheelhouse` glass can be hidden together with `RADAR`/`HELM` in first-person mode. Glass = `M_Glass` (`alphaMode: BLEND`, opacity 0.34). | |

Emissive materials (Principled emission, exported via `KHR_materials_emissive_strength`): `M_WindowGlow` (2.3,
window paper), `M_Lantern` (2.4, lantern silk with 「福」), `M_LampGlow` (5.0, bridge lamp / searchlight lens /
masthead light), `M_Beacon` (4.0, radar beacon), `M_InteriorWarm` (1.05, bridge rear bulkhead). JS/UE can add
sprites/point lights at the lantern positions listed below (world = node pivot + local offset; lantern body centre
is ≈ `0.49 × scale` below the pivot, scale in parentheses):
`KIT_Lantern_01 (−1.93, 2.965, −9.03) 0.98`, `02 (+1.93, 2.965, −9.03) 0.98`, `03 (−2.05, 2.955, −7.05) 0.86`,
`04 (+2.05, 2.955, −7.05) 0.86`, `05 (−2.05, 2.955, −4.45) 0.86`, `06 (+2.05, 2.955, −4.45) 0.86`,
`07 (−1.72, 4.54, −1.77) 0.72`, `08 (+1.72, 4.54, −1.77) 0.72`, `09 (0, 3.435, 11.01) 0.94`.
Warm window light sources for optional sprites: 10 deckhouse windows (5 per side at `x ±1.84`, `y 2.12`, `z −7.91 /
−6.41 / −4.91 / −3.36`), 2 rear (`x ±1.13, y 2.12, z −8.68`), 2 front (`x ±1.05, z −2.55`), 2 door lights
(`x ±0.208, y 2.34, z −8.73`).

---

## 4. Kit-of-parts node manifest (71 mesh nodes, all direct children of `FengqiaoHao`)

Every piece is an independently named node with its own pivot (mostly at its ground/attach point), local-space
geometry and shared material slots (44 materials total for the whole ship). Pieces of the same family share the same
generator and material palette and can be re-instanced / hidden / swapped. `pivot` = node translation in glTF space;
`tris` are uncompressed triangle counts.

| Node | Pivot `(x, y, z)` | Tris | Material slots used |
| --- | --- | --- | --- |
| `KIT_Hull` | (0, 0, 0) | 13007 | HullRed, Cream, BrassTrim, HullTeal |
| `KIT_Hull_Trim` | (0, 0, 0) | 14968 | Teak, Brass, BrassAged, BrassTrim |
| `KIT_Hull_Decals` | (0, 0, 0) | 1770 | SideName, Draft, Eye, Brass, Teak, RedLacquer, BrassAged, TransomName |
| `KIT_Deck` | (0, 0, 0) | 5392 | Deck, Teak |
| `KIT_Bow_Stem` | (0, 0, 0) | 2708 | DarkWood, Brass, BrassAged, HullRed |
| `KIT_Bow_Post` | (0, 1.9082, 10.52) | 2914 | Teak, RedLacquer, Brass, BrassAged, LampGlow |
| `KIT_Rail_Side_Port` | (0, 0, 0) | 13504 | Teak, BrassAged, DarkWood, Brass |
| `KIT_Rail_Side_Stbd` | (0, 0, 0) | 13504 | Teak, BrassAged, DarkWood, Brass |
| `KIT_Rail_Aft` | (0, 0, 0) | 3736 | Teak, BrassAged, DarkWood, Brass |
| `KIT_Deckhouse_Shell` | (0, 0, 0) | 1624 | Teak, DarkWood, Plaster |
| `KIT_Deckhouse_Frame` | (0, 0, 0) | 6120 | DarkWood, RedLacquer, BrassAged |
| `KIT_WindowSet_Deckhouse` | (0, 0, 0) | 7032 | WindowGlow, DarkWood, RedLacquer, BrassAged, Teak, Brass |
| `KIT_Door_Rear` | (0, 1.02, −8.73) | 2544 | RedLacquer, Brass, Teak, DarkWood, WindowGlow, BrassAged |
| `KIT_Plaque` | (0, 2.60, −8.83) | 566 | RedLacquer, Plaque, DarkWood, Brass, BrassAged |
| `KIT_Roof_Main_Tiles` | (0, 0, 0) | 27876 | RoofTile, TileGlaze, TileEnd, BrassAged |
| `KIT_Roof_Main_Ridge` | (0, 0, 0) | 6910 | TileGlaze, BrassAged, CeramicDark, Brass |
| `KIT_Roof_Main_Eaves` | (0, 0, 0) | 17600 | RedLacquer, Brass, BrassAged |
| `KIT_Roof_Bridge_Tiles` | (0, 0, 0) | 24252 | RoofTile, TileGlaze, TileEnd, BrassAged |
| `KIT_Roof_Bridge_Ridge` | (0, 0, 0) | 6486 | TileGlaze, BrassAged, CeramicDark, Brass |
| `KIT_Roof_Bridge_Eaves` | (0, 0, 0) | 15488 | RedLacquer, Brass, BrassAged |
| `KIT_Wheelhouse` | (0, 0, 0) | 6502 | Teak, DarkWood, Cream, RedLacquer, BrassAged, Glass, Brass |
| `KIT_Bridge_Interior` | (0, 0, 0) | 3234 | Teak, InteriorWarm, DarkWood, RedLacquer, Cream, Brass, Iron, LampGlow |
| `KIT_Mast` | (0, 5.04, −3.28) | 1790 | BrassAged, DarkWood, Brass, Teak, Rope, LampGlow |
| `KIT_Funnel` | (0, 3.36, −5.50) | 6088 | TealPaint, Brass, Cream, CreamDark, BrassAged, Soot |
| `KIT_Flagpole` | (0, 1.3088, −10.35) | 1460 | Teak, RedLacquer, Brass, Rope, BrassAged |
| `KIT_Hatch_01` | (0, 1.074, 2.35) | 13582 | DarkWood, Teak, BrassAged, Brass, TarpOlive, Rope |
| `KIT_Hatch_02` | (0, 1.1417, 5.15) | 13582 | DarkWood, Teak, BrassAged, Brass, TarpBrown, Rope |
| `KIT_Lantern_01` | (−1.93, 2.965, −9.03) | 2626 | ClothRed, Brass, Lantern, BrassAged |
| `KIT_Lantern_02` | (1.93, 2.965, −9.03) | 2626 | ClothRed, Brass, Lantern, BrassAged |
| `KIT_Lantern_03` | (−2.05, 2.955, −7.05) | 2626 | ClothRed, Brass, Lantern, BrassAged |
| `KIT_Lantern_04` | (2.05, 2.955, −7.05) | 2626 | ClothRed, Brass, Lantern, BrassAged |
| `KIT_Lantern_05` | (−2.05, 2.955, −4.45) | 2626 | ClothRed, Brass, Lantern, BrassAged |
| `KIT_Lantern_06` | (2.05, 2.955, −4.45) | 2626 | ClothRed, Brass, Lantern, BrassAged |
| `KIT_Lantern_07` | (−1.72, 4.54, −1.77) | 2626 | ClothRed, Brass, Lantern, BrassAged |
| `KIT_Lantern_08` | (1.72, 4.54, −1.77) | 2626 | ClothRed, Brass, Lantern, BrassAged |
| `KIT_Lantern_09` | (0, 3.435, 11.01) | 2626 | ClothRed, Brass, Lantern, BrassAged |
| `KIT_Lifebuoy_01` | (1.972, 2.24, −5.66) | 2944 | LifeOrange, LifeCream, Rope, Brass |
| `KIT_Lifebuoy_02` | (−1.972, 2.24, −5.66) | 2944 | LifeOrange, LifeCream, Rope, Brass |
| `KIT_Lifebuoy_03` | (0.88, 1.955, −11.065) | 2944 | LifeOrange, LifeCream, Rope, Brass |
| `KIT_Bollard_01` | (1.17, 1.2492, −9.98) | 2294 | Iron, BrassAged, Brass, Rope |
| `KIT_Bollard_02` | (−1.17, 1.2492, −9.98) | 2294 | Iron, BrassAged, Brass, Rope |
| `KIT_Bollard_03` | (2.33, 1.0265, −0.95) | 2294 | Iron, BrassAged, Brass, Rope |
| `KIT_Bollard_04` | (−2.33, 1.0265, −0.95) | 2294 | Iron, BrassAged, Brass, Rope |
| `KIT_Bollard_05` | (2.08, 1.1902, 6.62) | 2294 | Iron, BrassAged, Brass, Rope |
| `KIT_Bollard_06` | (−2.08, 1.1902, 6.62) | 2294 | Iron, BrassAged, Brass, Rope |
| `KIT_Bollard_07` | (1.3, 1.4447, 8.78) | 2294 | Iron, BrassAged, Brass, Rope |
| `KIT_Bollard_08` | (−1.3, 1.4447, 8.78) | 2294 | Iron, BrassAged, Brass, Rope |
| `KIT_Fender_01` | (2.683, 1.5325, −2.25) | 1688 | Rope, Tire (tyre fender) |
| `KIT_Fender_02` | (2.6767, 1.5336, 0.85) | 708 | Rope (rope-wrapped fender) |
| `KIT_Fender_03` | (2.6253, 1.5808, 3.95) | 708 | Rope |
| `KIT_Fender_04` | (−2.6838, 1.5298, −1.55) | 708 | Rope |
| `KIT_Fender_05` | (−2.672, 1.5404, 1.65) | 1688 | Rope, Tire |
| `KIT_Fender_06` | (−2.6038, 1.5971, 4.55) | 708 | Rope |
| `KIT_MooringLine_01` | (1.3, 1.7619, 8.72) | 1132 | Rope |
| `KIT_MooringLine_02` | (−1.3, 1.7619, 8.72) | 1132 | Rope |
| `KIT_Crate_01` | (−1.07, 1.2424, 7.02) | 860 | Teak, DarkWood, BrassAged, RedLacquer, Brass |
| `KIT_Crate_02` | (−1.05, 1.8274, 7.05) | 860 | Teak, DarkWood, BrassAged, RedLacquer, Brass |
| `KIT_Crate_03` | (1.22, 1.2565, 7.22) | 860 | Teak, DarkWood, BrassAged, RedLacquer, Brass |
| `KIT_Crate_04` | (−1.22, 1.1663, −9.02) | 860 | Teak, DarkWood, BrassAged, RedLacquer, Brass |
| `KIT_Jar_01` | (1.02, 1.4242, 8.62) | 1130 | CeramicBrown, CeramicCream, ClothRed, BrassTrim, Rope |
| `KIT_Jar_02` | (1.34, 1.3661, 8.27) | 1130 | CeramicCream, ClothRed, BrassTrim, ClothBlue, Rope |
| `KIT_Jar_03` | (−1.16, 1.43, 8.68) | 1130 | CeramicTeal, CeramicCream, ClothRed, BrassTrim, Rope |
| `KIT_Jar_04` | (1.38, 1.16, −8.95) | 1130 | CeramicBrown, CeramicCream, ClothRed, BrassTrim, Rope |
| `KIT_RopeCoil_01` | (0.66, 1.3305, 7.82) | 2424 | Rope |
| `KIT_RopeCoil_02` | (−0.6, 1.501, 8.98) | 2008 | Rope |
| `KIT_RopeCoil_03` | (0.7, 1.2019, −9.42) | 2216 | Rope |
| `KIT_Bucket_01` | (−0.94, 1.1949, −9.36) | 1070 | Teak, Iron, Soot, Rope |
| `KIT_Punt_Pole_01` | (2.14, 1.0821, 0.55) | 616 | Bamboo, BrassAged |
| **`RADAR`** | (0, 5.9, −3.28) | 1428 | DarkWood, Brass, Cream, TealPaint, Steel, BrassAged, Beacon |
| **`FLAG`** | (0, 4.8688, −10.35) | 520 | Flag |
| **`HELM`** | (0, 4.02, −2.95) | 3636 | DarkWood, RedLacquer, Brass, BrassAged |

Total 315,407 tris. Heaviest groups: roofs 97,606 tris (6 nodes, real tile geometry), hatches 27,164, railings 30,744,
hull + trim + decals 29,745, windows/door/plaque 10,142, funnel 6,088, lanterns 23,634, lifebuoys 8,832.

Local frames for the reusable hero pieces: `KIT_Funnel` local +Y = funnel axis (node has baked 5° aft rake, pivot at the
roof penetration), `KIT_Flagpole` local +Y = pole axis (pivot on deck), `KIT_Bow_Post` local +Y = post axis,
`KIT_Lantern_*` local origin = hanging point, body hangs along −Y; `KIT_Bollard_*` / `KIT_Crate_*` / `KIT_Jar_*` /
`KIT_RopeCoil_*` / `KIT_Bucket_*` local origin = base centre on the deck; `KIT_Hatch_*` local origin = deck centre of
the hatch footprint; `KIT_Door_Rear` pivot = threshold centre; `KIT_Plaque` pivot = board centre.

---

## 5. Materials (44) & textures (44 embedded images, 5.33 MB)

All materials are double-sided Principled BSDFs (`doubleSided: true`; thin cloth, lattice, decals and petals need it).
PBR convention: base color sRGB JPEG/PNG; tangent-space normal maps (OpenGL, +Y); packed **ORM** (R = AO,
G = roughness, B = metallic) exported as `metallicRoughnessTexture` + `occlusionTexture`.
Extensions used: `KHR_materials_clearcoat`, `KHR_materials_emissive_strength` (no required extensions).

| Material | Role | Base color texture | Normal | ORM | Emissive / other |
| --- | --- | --- | --- | --- | --- |
| `M_HullTeal` | deep-teal painted steel topsides (plate seams, rivets, drips) | `hull_teal_base` (2048×1024, procedural) | `hull_teal_normal` | `hull_teal_orm` | — |
| `M_HullRed` | red-brown anti-fouling bottom | `hull_red_base` | `hull_red_normal` | `hull_red_orm` | — |
| `M_Deck` | teak deck planks (24 planks, caulk, butt joints, nails, wear) | `deck_base` (2048×1024, procedural) | `deck_normal` | `deck_orm` | — |
| `M_Plaster` | aged cream plaster walls | `cc_plaster_base` (Poly Haven white_plaster_02, warm-tinted) | `cc_plaster_normal` | `cc_plaster_orm` | — |
| `M_Teak` | varnished rosewood/teak rails, cap, furniture | `cc_teak_base` (Poly Haven rosewood_veneer1) | `cc_teak_normal` | `cc_teak_orm` | — |
| `M_DarkWood` | dark chestnut structural timber, lattice, casings | `cc_darkwood_base` (Poly Haven dark_wood) | `cc_darkwood_normal` | `cc_darkwood_orm` | — |
| `M_RedLacquer` | oxblood lacquered doors, fascia, fretwork, braces | `cc_redlacquer_base` (Poly Haven lacquered_cherry_wood, red-tinted) | `cc_redlacquer_normal` | `cc_redlacquer_orm` | clearcoat |
| `M_RoofTile` | slate-grey pan-tile bed under the tube rows | `cc_rooftile_base` (Poly Haven grey_roof_tiles_02, cool-tinted) | `cc_rooftile_normal` | `cc_rooftile_orm` | — |
| `M_TileGlaze` | glazed slate-blue half-round tube tiles, ridges, drip tiles, eave collars | `tileglaze_base` (256×1024, procedural: 4 tile segments, glaze crest, lime wear) | `tileglaze_normal` | `tileglaze_orm` | — |
| `M_TileEnd` | 瓦当 eave-end discs (coin/cloud motif, brass petals) | `tileend_base` (256², procedural) | — | — | metal 0.35, coat |
| `M_Flag` | swallow-tail 「漕」 flag | `flag_base` (768×448, procedural: silk, gold ring/clouds/border) | — | — | — |
| `M_Plaque` | 「枫桥号」 plaque face (gold on rosewood + seal 漕) | `plaque_fengqiao` (1024×384, procedural, KaiTi) | — | — | coat |
| `M_TransomName` | stern board 「枫桥号」 (gold on vermilion + seal) | `transom_name` (1024×320, procedural) | — | — | coat |
| `M_SideName` | bow hull name "枫桥号 / FENGQIAO HAO / 苏州·漕运017 / 漕" | `side_name.png` (1024×192 RGBA) | — | — | alpha BLEND |
| `M_Draft` | draft marks 2.0 … 1.0 m | `draftmarks.png` (192×512 RGBA) | — | — | alpha BLEND |
| `M_Eye` | traditional ship's eye (gold ring, sclera, pupil, hint of flame) | `eye.png` (256² RGBA) | — | — | alpha BLEND |
| `M_TarpOlive` | olive cargo tarp with 「漕」「枫桥」 stencil + damp stains | `tarp_olive_base` (1024², derived from ambientCG Fabric028 + procedural stencils/stains) | `tarp_normal` (CC0 canvas normal) | `tarp_orm` | — |
| `M_TarpBrown` | brown cargo tarp with 「枫桥」 stencil | `tarp_brown_base` | `tarp_normal` | `tarp_orm` | — |
| `M_Rope` | hemp rope: mooring lines, coils, fenders, lashings | `cc_rope_base` (ambientCG Rope001) | `cc_rope_normal` | `cc_rope_orm` | — |
| `M_WindowGlow` | warm lit window paper backing | `window_glow` (512², procedural gradient + faint interior silhouettes) | — | — | emission 2.3 (same texture) |
| `M_Lantern` | red silk lantern shade with ribs, gold bands, 「福」 | `lantern_base` (512×256, procedural) | — | — | emission 2.4 (same texture) |
| `M_Glass` | tinted reflective bridge glazing | flat (0.030, 0.085, 0.105) | — | — | alpha 0.34 BLEND, coat 0.5, metal 0.25 |
| `M_InteriorWarm` | warm-lit bridge bulkhead | flat (0.74, 0.62, 0.45) | — | — | emission 1.05 |
| `M_LampGlow` | bridge lamp, searchlight lens, masthead light | flat warm | — | — | emission 5.0 |
| `M_Beacon` | radar top beacon | flat red | — | — | emission 4.0 |
| `M_Cream` | cream painted trim (sheer/boot/gateway stripes, bridge panels, funnel body) | flat (0.80, 0.725, 0.575) | — | — | coat 0.2 |
| `M_CreamDark` | funnel flutes | flat | — | — | — |
| `M_Brass`, `M_BrassAged`, `M_BrassTrim` | polished brass finials/studs/eyebrows; aged brass clamps, collars, plates; gilded paint line | flat metal | — | — | metallic 0.92–1.0 |
| `M_Iron`, `M_Steel`, `M_Soot`, `M_Tire` | cast-iron bollards & bucket hoops; whip antennas; funnel crown; rubber tyres | flat | — | — | — |
| `M_TealPaint` | funnel waist band & base skirt, radar stripes | flat (0.018, 0.125, 0.145) | — | — | coat 0.45 |
| `M_CeramicBrown/Cream/Teal`, `M_CeramicDark` | wine jars' glazes; dark glazed ridge-end 鸱吻 horns & finial bases | flat | — | — | coat |
| `M_ClothRed/Blue` | lantern cords/tassels, jar cloth caps, door lanterns | flat | — | — | — |
| `M_LifeOrange/Cream` | lifebuoy segments | flat | — | — | coat 0.25 |
| `M_Bamboo` | punt pole (nodes, colour) | `bamboo_base` (256×512, procedural) | — | — | coat |
`MAT_SPECS` in `build_boat_exterior.py` defines 49 palette entries; five spares (`M_InteriorFloor`, `M_CanvasCream`,
`M_Cork`, `M_Leaf`, `M_WindowPaper`) are not used by any face and are therefore omitted by the exporter — the GLB
contains **44 materials**.

All 44 embedded images are listed in `tools/blender/ship-exterior/glb_report.json` (`images[]`, with mime, pixel
dimensions, SHA-1 and byte size); the two PNG families are the RGBA decals (`side_name`, `draftmarks`, `eye`), everything
else is JPEG (q 86–92). Raw CC0 downloads are kept in `tools/blender/ship-exterior/external/` (47 MB) with `sources.json`.

### For Three.js / UE5 integration

* Load with `GLTFLoader` (three ≥ r150 for `KHR_materials_emissive_strength`; otherwise set `emissiveIntensity`
  manually on `M_WindowGlow` / `M_Lantern` / `M_LampGlow` / `M_Beacon` / `M_InteriorWarm`).
* Enable `castShadow` + `receiveShadow` on all meshes, **except** `FLAG` (double-sided thin cloth casts acne unless
  `shadowSide = DoubleSide`). For best performance merge nothing — node transforms are already identity translations.
* Translucent (`alphaMode: BLEND`): `M_Glass` (sort last), `M_SideName`, `M_Draft`, `M_Eye` decals (they hug the hull
  by 1.6–2.0 cm, so no z-fighting; set `depthWrite=false` only if you see halo edges).
* `M_HullTeal` is a painted metal look: keep an environment map (`envMapIntensity ≈ 1`) — in UE use a
  reflection capture / sky light so the clearcoat and brass read.
* Because every material is `doubleSided`, UE import should keep "Two Sided" on; if you need single-sided materials
  for performance, the closed hull/box parts can be made single-sided safely, but cloth/lattice/decals need two-sided.
* GLB size is comfortably under budget (15.69 MB vs 22 MB), 315k tris is within the 150–350k hero range.

---

## 6. Preview renders

| File | Camera (glTF) → target | Lens / f-stop | What it is for |
| --- | --- | --- | --- |
| `boat_rear_34.png` | `(8.6, 7.9, −21.4)` → `(0.15, 2.02, −0.8)` | 38 mm / f3.8 | **Hero rear 3/4** — direction of the follow camera (`src/ship/CanalWorld.ts`: behind 25.5 m, up 13.9 m); shows transom name board, flag, plaque, both roofs, funnel, radar, lanterns, lifebuoy, bridge |
| `boat_side.png` | `(19.8, 5.7, 17.2)` → `(−0.1, 2.0, 1.0)` | 41 mm / f3.6 | Side-front 3/4 hero — full hull profile, ship's eye, name, draft marks, all roofs, backdrop bank |
| `boat_top_rear.png` | `(5.8, 22.4, −27.8)` → `(0.0, 0.85, 0.75)` | 35 mm / f8 | High rear overview (high camera: behind 33 m, up 24 m) — tile rows, ridges, cargo hatch tarps, foredeck |
| `boat_front.png` | `(−12.9, 4.6, 16.0)` → `(0.1, 2.35, 1.2)` | 43 mm / f4 | Starboard-bow 3/4 — bridge glass & interior, deckhouse front, foredeck cargo & props |
| `boat_detail_rear.png` | `(6.0, 5.7, −14.8)` → `(0.15, 2.55, −6.5)` | 52 mm / f4 | Close-up of roof geometry, plaque, door, lattice windows, lanterns, flag, bucket |

Rendered 1440×900, Cycles, 72 spp + OIDN, AgX Medium High Contrast, exposure +0.55, OptiX GPU (~2 min for all five).
World: warm sunset gradient; sun 8.8 W/m² from port-aft at ≈31° elevation; cool sky fill; 3 preview-only interior
practical point lights (bridge, aft eave, bow lantern); camera-side soft fill area light. Water: 700 m procedural
ripple plane at `y = 0` (wave + two noises → bump, dark jade base, low roughness, coat). Backdrop: 2 stone quays,
15 white-wall dark-tile houses, 46 stylised trees/willows, a stone arch hump bridge at `z ≈ +37`, distant hills.
All of this is in the Blender `Preview` collection only.

---

## 7. Known issues / limitations

* **Wheelhouse is an exterior shell**: interior is a simplified silhouette (`KIT_Bridge_Interior` + `HELM`) with
  strongly emissive warm bulkhead (`M_InteriorWarm`) so it reads well through `M_Glass`; it is not a playable cabin —
  first-person uses `wheelhouse.glb` as agreed. The bridge's rear windows read as warm glowing panels rather than
  transparent glass over detailed furniture.
* **Glass is alpha-blended** (`M_Glass`, 0.34). Three.js sorts transparent meshes per object; the 10 separate panes
  are all part of `KIT_Wheelhouse`, so there is no double-pane sorting inside the GLB. In UE, switch that material to
  Translucent or a masked glass to avoid dithering.
* **Deckhouse / bridge roof tiles are one-piece kit meshes** (`*_Tiles`, `*_Ridge`, `*_Eaves`) — individual tube tiles
  are not separate nodes (too many nodes for no benefit); reuse at roof level, or copy the `HipRoof` class for new sizes.
* **All meshes are Y-up glTF with baked rotations** on `KIT_Funnel` / `KIT_Plaque` / `KIT_Bow_Stem` etc. — good for
  rendering/animation, but they are not watertight solids; the interior of the deckhouse is hollow (no floor/back walls
  behind opaque surfaces, no interior room) and omitted where never visible.
* **Wind / water feedback**: flag is static wavy cloth (JS must sway it), no wake, no bow spray, no anchor, no
  rigging beyond mast stays. The water shown in previews is not part of the asset.
* **`draftmarks.png`** reads top-to-bottom 2.0 → 1.0 m over `y 0.16 … 0.96`, i.e. it is a stylistic decal (true draft
  scale would start at the keel −0.554 m); visually placed like a bow draft column.
* **Fenders** hang at `y ≈ 0.18 … 0.52` body centres outside the belting — in very tight berths they protrude the
  overall beam to 5.97 m; hide `KIT_Fender_*` if collision uses the hull envelope.
* **No LODs** (single hero mesh set); 315k tris, 44 draw calls (one per material-group per node; ~180 primitives).
  Three.js runs this comfortably on desktop; for low-end targets, hide lanterns/fenders/rope coils or decimate roofs.
* **Preview backdrop is intentionally stylised** (low-poly trees/houses, no people or other boats); it is only for the
  shipped screenshots and never exported.
* Known minor: `KIT_Bollard_02/04/06` rope tails point outward to starboard by construction (`rot_y = π`), so the tail
  curves are mirrored relative to port ones — intentional.
