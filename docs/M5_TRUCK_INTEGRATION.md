# M5 车头 / 挂车外观集成（truck-visual，task-6）

> 版本：2026-12-22 · owner：`truck-visual` · 范围：`docs/M5_SPEC.md` §3「写实车头 + 三类可区分挂车」的 UE 接入。
> 关联：`docs/M5_TRUCK_ASSET_PLAN.md`（truck-source 选型/资产契约）、`public/models/truck/m5/SOURCES.md`（成品来源/许可/署名）、`docs/screenshots/m5-truck/`（实拍归档）。
> **未 commit / 未 push / 未打包。**

## 0. TL;DR（最终实测 2026-12-22 14:53–14:54，`[Truck][Assert] ALL PASS (failures=0)`）

| 项 | 状态 | 说明 |
|---|---|---|
| **P0-1 `TrailerRoot` 高度修复** | ✅ | 挂车 root 在牵引销：`Z = 路面 + 0.24 m 路床 + 1.36 m 鞍座 + 怠速微动`（旧值只有路面 → 整辆挂车沉入地下 1.36 m，M4 截图看不到挂车的根因之一）。实测 `root − hitchRoad = 136.0 cm`（S=1600 与 S=9200 均 136.0；允许 ±0.6 cm，怠速 ±0.05 cm） |
| **P0-2 三类挂车导入 + 切换** | ✅ | 新增 `truck/trailer_box` / `truck/trailer_reefer` / `truck/trailer_flatbed` 三组（Plan B 山海涂装，各 6 个 `WHEEL_trailer_*` pivot，共 18 个）；按 `ShanhaiCompany::CurrentTrailerType(Career)` 只显示当前类型（实测 visible=21/0/0、0/23/0、0/0/26）；无当前挂车 → 全隐藏（0/0/0）；旧 `truck/trailer` 自动后备 |
| **P0-3 挂车随路面坡度俯仰** | ✅ | 牵引销 vs 后轴组（后 10 m）路面高差求俯仰（±5° 限幅 + 低通）；S=9200（李子坝 3.0% 上坡）实测 `gradePitch=1.81°`，后轮贴地不穿不浮；`TrailerWheels` 随 `WheelSpin` 滚动 |
| **P0-4 默认第三人称整车追尾（Chase）** | ✅（lead 批准改 Chase） | 旧 Chase（车后 2.6 m / 高 7.6 m）看不到挂车；先试 23.5 m 正后（`05b-chase-behind-23m-before.png`）只看到挂车尾——**Shacman 驾驶室 3.57 m 高 / 2.71 m 宽 < 挂车 4.30 m 高 / 2.94 m 宽，正后任何高度车头都被挡**。最终 **左后 3/4 整车追尾**：车后 **13.5 m**、左 **9.0 m**、高 **8.6 m**、看车头前 7 m、FOV 88–93，沿路中线跟车（分支环路 fallback 12.5 m / 4.2 m / 7.8 m 留在 2 车道内）→ 车头（门贴+前轮）+ 挂车前 ~10 m（涂装+后轮）+ 前方路同框；`Close` 侧后近景 / `Cockpit` 不变 |
| **P1 写实牵引车外观（Shacman X6000 4×2）** | ✅ | `truck/tractor_shacman` 组（CC BY 4.0，山海藏蓝，merged 8-mesh：207,261 tris / 8.39 MiB / 12 可见组件）；4 轮表按实测 hub；鞍座 (0,1.36,−1.05) 对齐挂车；**第一人称仍自建 `cab_interior.glb`**（外饰隐藏；**0.10.1 已重调眼点/FOV/实体后视镜，见 [`M5_FIRST_PERSON.md`](M5_FIRST_PERSON.md)**；内饰/雨刷结构未改）；旧 6×4 `truck/tractor` 自动后备 |
| **P1 4 车头涂装区分** | ✅ | 取 Shacman 车身 `Procedural_Car_paint` 槽（Interchange MIC → `MI_ClearCoat_Opaque_DS`，参数 `BaseColorFactor`）包成 MID，按当前车头 model 换色：`sh_light` 海蓝 / `sh_mid` 赤橙 / `sh_eco` 青绿 / `sh_heavy` 玄铁；`UpdateTruckVisuals` 每帧跟随 `CurrentTractor`（公司页换车即变）；4 张实拍 + `[Truck][Paint] … PASS` |
| 性能 | ⚠️ 待 bench | Shacman 207k tris / 24 材质槽 vs 旧自建 69k / 39 材质；挂车三组常驻（仅一组可见，60.9k/63.7k/54.3k tris）。需 lead 最终 bench 验证 High ≥60fps；不达标可回退旧 `truck/tractor`（不导入 `tractor_shacman` 即自动回退，代码无需改）或换低面数版 |

## 1. 改动文件

| 文件 | 改动 |
|---|---|
| `public/models/truck/m5/trailer_box.glb`、`trailer_reefer.glb`、`trailer_flatbed.glb` | 新增（Plan B 三挂车，项目原创；从 `artifacts/m5_assets/variants/` 入库，**未改**） |
| `public/models/truck/m5/shacman_tractor.glb` | 新增（Shacman X6000 4×2，CC BY 4.0，merged 8-mesh 版；从 `artifacts/m5_assets/prepared/shacman_tractor_merged.glb` 入库，**未改**） |
| `public/models/truck/m5/SOURCES.md` | 新增：来源/作者/许可/改动/署名、契约、轮毂表、导入说明 |
| `docs/ASSET_SOURCES.md` §9 | 追加 M5 车头/挂车外观条目（CC BY 4.0 署名 + Plan B） |
| `unreal/scripts/import_assets.py` | `ITEMS` 增 4 个组：`truck/tractor_shacman`、`truck/trailer_box`、`truck/trailer_reefer`、`truck/trailer_flatbed`（旧 `truck/tractor`、`truck/trailer` 保留） |
| `unreal/Source/Shanhai/ShanhaiAssets.generated.inl` + `unreal/scripts/imported_assets.json` | 由 `import_assets.py` 增量合并重写：**264 组 / 3782 网格 → 268 组 / 3854 网格**（仅新增 4 组 / 72 网格） |
| `unreal/Source/Shanhai/ShanhaiWorldGen.cpp::BuildWorldTruckAndTraffic()` | 牵引车：`tractor_shacman` 已导入 → Shacman + 4 轮表 + 取 `Procedural_Car_paint` 建 paint MID；否则旧 `tractor` + 6 轮表。挂车：`TrailerRoots[0..2]` 三组 + 各 6 个轮 pivot；否则单组 `truck/trailer` 后备 |
| `unreal/Source/Shanhai/ShanhaiTruck.cpp::UpdateTruckVisuals()` | ① 挂车 root `+136 cm`；② 路面坡度俯仰；③ 按 `CurrentTrailerType` 切换显示/隐藏；④ 挂车在第一人称保持可见（后视镜用）且不再把三组一起 `SetVisibility(true)`；⑤ 按当前车头 model 给 `TractorPaintMID` 设 `BaseColorFactor` |
| `unreal/Source/Shanhai/ShanhaiTruck.cpp::UpdateTruckCamera()` | `Chase` 改左后 3/4 整车追尾（沿路中线跟车 + 分支路 heading 后备）；`Close` / `First` 不变 |
| `unreal/Source/Shanhai/ShanhaiGameMode.h` | 新增 `TArray<USceneComponent*> TrailerRoots;`、`float TrailerGradeSmoothed;`、`UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> TractorPaintMID;`、`FString TractorPaintModel;` |
| `unreal/Source/Shanhai/ShanhaiGameMode.cpp` | `ClearStage()` 清 `TrailerRoots`/`TrailerGradeSmoothed`；`bWorldScript` 增 `truck`（auto 脚本白名单）——**仅必要 hook** |
| `unreal/Source/Shanhai/ShanhaiWorldAuto.cpp` | 新增 `-ShanhaiScript=truck` 实拍/断言脚本（见 §4） |
| `docs/screenshots/m5-truck/` | 12 张实拍 + `README.md` + 3 份日志（import/build/run） |

> 未改 `ShanhaiUI.*`、`ShanhaiCareer.*`、`ShanhaiCompany.*`、`ShanhaiWeather.*`、`ShanhaiAuto.cpp`。`ShanhaiGameMode.*` 仅上述 2 处小改。
> `ShanhaiTruck.cpp` / `ShanhaiWorldGen.cpp` 中 world-nav-core 的 M5 高程/支路/导航改动全部保留（改前已与 world-nav-core 确认分工，只动 trailer/tractor 组装与相机段）。

## 2. 契约

### 2.1 挂车（三件一致，与旧 `trailer.glb` 相同）
- 根 `trailer`；原点 = **牵引销**；轮底/地面 = root 下 **1.36 m**；前 +Z / 左 +X。
- `WHEEL_trailer_L1..L3` / `R1..R3`，轮心 UE cm `(±108, −895/−1005/−1115, −86)`，R=50 cm；`AddWheelRig` 三组各建 6 个 pivot，共 18 个（`TrailerWheels`）。
- 位置：`Hitch = Truck.Pos + F * (−1.05 m)`；`TrailerRoot` 位置 = `(Hitch.X*100, Hitch.Y*100, (TerrainHeight(Hitch)+0.24)*100 + 136 + Idle*0.6)`。
- 坡度：`GradePitch = clamp(atan2(TerrainHeight(Hitch) − TerrainHeight(Hitch − 10 m·FTr), 10), ±5°)`，低通 `FInterpTo(..., 5)`；`QTr = Yaw * Pitch(BodyPitch + GradePitch) * Roll`。后轴组在牵引销后 8.95–11.15 m，取 10 m 采样点。
- 可见性（每帧，`UpdateTruckVisuals`）：
  - `TrailerRoots.Num() == 3`：`TrailerRoots[i]->SetVisibility(i == CurrentTrailerType, true)`；`CurrentTrailerType == −1` → 全隐藏。
  - 后备单组：`TrailerRoots[0] == TrailerRoot`（旧 `truck/trailer`）→ `CurrentTrailerType >= 0` 时显示（任意类型都显示旧挂车）。
  - `TrailerRoot` 本身只 `SetVisibility(true, false)`（不向子组传播），避免三组同时显示；第一人称仍保持可见供实时后视镜。
- 资产实测（`tools/blender/m5_truck/inspect_glb.py`）：box 60,910 tris / 3.33 MiB / 13.446 m；reefer 63,744 / 3.87 MiB / 13.870 m；flatbed 54,274 / 3.37 MiB / 13.516 m；贴图全部 ≤1024²。高度：box/reefer 顶 4.30 m、flatbed 顶 3.17 m（含前挡板）。

### 2.2 牵引车（Shacman X6000 4×2）
- 根 `tractor`；原点 = 纵向中心线 × 地面；车底 y=0；前 +Z / 左 +X；鞍座 (0, 1.36, −1.05)；bbox 2.709 × 3.568 × 5.498 m。
- 4 轮（UE cm）：`WHEEL_steer_L (93.8, 193.0, 61.6)`、`WHEEL_steer_R (−92.1, 193.0, 61.6)`（转向）；`WHEEL_drive_L (81.4, −147.8, 61.6)`、`WHEEL_drive_R (−79.8, −147.8, 61.6)`；R=61.5 cm。
- 组件：`shacman_body`（1 个 StaticMesh，24 材质槽）+ `shacman_decal_L/R` + `shacman_badge_front` + 4 轮 → 12 个可见组件（4 车身 + 4 轮 mesh + 4 pivot）。未用 97 节点分件版（101 组件）。
- 第一人称：`TruckExtGroup` 隐藏（`UpdateTruckVisuals`），`TruckIntGroup`（`cab_interior.glb`）显示，`MirrorPods` 显示，挂车保持可见供实时后视镜；**0.10.0 时未改眼点/后视镜/雨刷/内饰；0.10.1 已按欧卡2对照重调眼点 `(58,195,278)`、FOV 96°、实体后视镜位置并保留自建内饰/雨刷，详见 [`M5_FIRST_PERSON.md`](M5_FIRST_PERSON.md)**。
- 旧 `truck/tractor`（6×4，6 轮）在 `tractor_shacman` 未导入时自动后备。

### 2.3 4 车头涂装（运行时 MID）
| 车头 model | 名称 | 漆色（linear `BaseColorFactor`） | 实拍 |
|---|---|---|---|
| `sh_light` | 山城轻骑 · 4×2 | 海蓝 (0.004, 0.024, 0.065)（资产默认 SHANHAI 藏蓝） | `08-paint-sh_light.png` |
| `sh_mid` | 秦川中继 · 6×2 | 赤橙 (0.420, 0.085, 0.018) | `09-paint-sh_mid.png` |
| `sh_eco` | 雾都电驱 · 4×2 电动 | 青绿 (0.006, 0.105, 0.075) | `10-paint-sh_eco.png` |
| `sh_heavy` | 成渝重卡 · 6×4 | 玄铁 (0.024, 0.027, 0.032) | `11-paint-sh_heavy.png` |

- 实现：`ShanhaiWorldGen.cpp` 在 `shacman_body` 的材质槽里找 `Procedural_Car_paint`（日志 `[Truck] M5 tractor paint slot 2 = Procedural_Car_paint -> MID ok`），`UMaterialInstanceDynamic::Create` 后 `SetMaterial`；`UpdateTruckVisuals` 读 `ShanhaiCompany::CurrentTractorUid/FindTractor` 的 `ModelId`，变化时 `SetVectorParameterValue("BaseColorFactor", Paint)`（日志 `[Truck] M5 tractor paint -> model=… color=…`）。门贴/徽标不变。
- 注：4 车头的**配置/性能/名称**区分仍由既有 `ShanhaiCareer::TruckCatalog()`（LoadT/FuelFactor/SpeedFactor/Price/Desc）与公司 UI 承担；旧版 4 车头亦共用同一 `tractor.glb`。HUD 底部“山海重卡 · 6×4 牵引车”文案属 UI 侧（lead 已交 company-ui/lead 改，未动 UI）。

## 3. 导入 / 构建实测

| 步骤 | 命令 | 结果 |
|---|---|---|
| 导入 | `SHANHAI_IMPORT_ONLY=truck/tractor_shacman,truck/trailer_box,truck/trailer_reefer,truck/trailer_flatbed` + `UnrealEditor-Cmd.exe Shanhai.uproject -run=pythonscript -script=unreal/scripts/import_assets.py -unattended -nosplash -nopause` | `truck/tractor_shacman` meshes=8 assets=34 (9.6s)；`trailer_box` 21/57 (3.5s)；`trailer_reefer` 23/66 (1.8s)；`trailer_flatbed` 20/58 (1.4s)；`wrote …inl entries 3854 groups 268 (kept 264, imported 4)`；ALL DONE 16.3s（总 35s）→ `artifacts/ue/truck-import.log` |
| 构建（导入后） | `Build.bat ShanhaiEditor Win64 Development -Project=unreal/Shanhai.uproject -WaitMutex -FromMsBuild` | 编译 `ShanhaiAssets.cpp` + 链接，7s，**Result: Succeeded** |
| 构建（Chase/断言修改后） | 同上 | 编译 `ShanhaiTruck.cpp`、`ShanhaiWorldAuto.cpp` + 链接，13s，**Result: Succeeded** → `artifacts/ue/truck-build.log` |
| 实跑 | `UnrealEditor.exe Shanhai.uproject -game -windowed -ResX=1440 -ResY=900 -nosplash -log -abslog=…/truck-run.log -ShanhaiScript=truck -DisableAllScreenMessages -ShanhaiQuality=high` | 66s；11 shots；**fatal=0，otherErrorLines=0**；`[Truck][Assert] ALL PASS (failures=0) | trailer roots=3 wheel pivots=18` → `artifacts/ue/truck-run.log` |
| Saved | 运行前后备份/还原 `unreal/Saved`（`artifacts/ue/truck-save-backup`） | 共享 auto 存档未被污染（`truck` 脚本的临时挂车/车头单位只在内存中） |

**第 1 次实跑（14:39）**：功能/画面全部正确，但 4 条断言 FAIL——原因不是类型映射，而是 `root−road` 拿 **truck 原点** 的路面比：挂车 root 在牵引销（truck 后 1.05 m），S=1600 是 0.57% 坡 → 134.9 cm，超出当时 ±1.0 cm 容差。已改为与 **Hitch 处路面** 比 + ±0.6 cm（实测 136.0）。第 1 次日志保留 `artifacts/ue/truck-run1.log`。

## 4. `-ShanhaiScript=truck` 实拍与自动断言（最终版，24 步）

`ShanhaiWorldAuto.cpp` 新增脚本：`EnterWorldCity("chongqing")` + 12:00 晴（`SetWeatherDebugClock(12*60,0)`）+ `Close` 侧后近景，同一位置（S=1600 解放碑）依次切三类挂车、无挂车、4 车头涂装、Chase、坡道、Cockpit。脚本自包含：共享 auto 存档若缺 reefer/flatbed 挂车或其它车头，会在**内存中临时补**（`tl_tour_<type>` / `tr_tour_<model>`），auto 脚本退出不落盘。

| 截图（`docs/screenshots/m5-truck/`） | 内容 | 关键实测/断言 |
|---|---|---|
| `01-box-3p-close.png` | 厢式挂车（青绿「SH-BOX 01 / 13.6m·32t / BOX EXPRESS 厢式快运」）+ 藏蓝 Shacman | visible 21/0/0；root−road 136.0 cm；外饰 12 组件 / 4 pivot → PASS |
| `02-reefer-3p-close.png` | 冷藏挂车（藏蓝「SH-0427 / 12.4t·−18℃ / COLD CHAIN EXPRESS」+ 冷机） | visible 0/23/0；PASS |
| `03-flatbed-3p-close.png` | 平板挂车（木地板 + 深蓝钢栏栅 + 前挡板 SHANHAI 字标） | visible 0/0/26；PASS |
| `04-no-trailer-3p-close.png` | 卸下挂车（`CurrentTrailer=""`） | visible 0/0/0；PASS |
| `05-box-3p-chase.png` | 默认第三人称 `Chase`（左后 3/4）：车头 + 挂车（SHANHAI 山海物流）+ 前方路 | visible 21/0/0；PASS |
| `06-box-slope-3p-close.png` | S=9200 李子坝 3.0% 上坡（坡道俯仰） | root−road 136.0 cm；`gradePitch=1.81°` → PASS |
| `07-cockpit-first.png` | 第一人称驾驶室回归（S=9200；自建内饰 + 实体后视镜/雨刷 + 镜中挂车） | interior=1 exteriorHidden=1 mirrorPods=1 trailerVisibleInMirrors=1 → PASS |
| `08-paint-sh_light.png` … `11-paint-sh_heavy.png` | 4 车头涂装：海蓝 / 赤橙 / 青绿 / 玄铁（同位置 Close，box 挂车） | `[Truck][Paint] sh_light/sh_mid/sh_eco/sh_heavy … PASS`（paintMID=1，appliedModel 跟随） |
| `05b-chase-behind-23m-before.png` | **对比/已废弃**：23.5 m 正后 Chase 只看到挂车尾（车头被 4.30 m 挂车完全遮挡） | 保留作选型证据 |

`[Truck][State]` 每次状态（type/roots/wheels/visible/rootZ/hitchRoadZ/root−road/gradePitch/S/view）与 `[Truck][Assert]` 逐项 PASS 均在 `truck-run.log`。

## 5. 未达项 / 风险 / 后续

1. **Chase 构图取舍**：Shacman 驾驶室（3.57 m / 2.71 m）比挂车（4.30 m / 2.94 m）更矮更窄 → 正后方（任何高度）车头被挂车完全遮挡；`Close` 能看见车头是因为相机在挂车前半段侧后。最终 Chase = 左后 3/4（13.5 m 后 / 9.0 m 左 / 8.6 m 高 / 看前 7 m / FOV 88–93）：车头 + 挂车前 ~10 m + 前方路同框，但**挂车尾部 ~3 m 出画**、`SH-BOX 01` 字样在挂车更后段不可见（`Close` 特写里可见）。若必须“整车含尾 + 车头同框”需改车头模型（高顶/加高）或接受车头仅露顶/细边；请 lead 以实拍定夺。
2. **Chase 改动的连带**：所有 `Chase` 截图构图变化（world / chongqing / nav / weather / 旧图）；需用最终 DLL 重拍（lead 统一排）。`Close` / `Cockpit` 不受影响。分支环路 fallback（12.5 m / 4.2 m / 7.8 m）留在 2 车道（半宽 6.2 m）内，但发卡弯/分叉处实际观感需 nav 重拍确认。
3. **性能待 bench**：Shacman 207,261 tris（旧 69,342，+138k）、24 材质槽、8 个 mesh 段（12 组件）；三挂车组常驻（只显示一组；60.9k/63.7k/54.3k tris）。需 lead 最终 bench 验证 High ≥60fps；若不达标：① 回退旧 6×4 `truck/tractor`（不导入 `tractor_shacman` 即自动回退，代码无需改）；② 或让 truck-source 出更低面数版。
4. **Shacman 低模内饰**：第三人称透过车窗可见简化座椅/方向盘（原模型自带）；第一人称隐藏外饰、用自建 `cab_interior`，不受影响。
5. **无游戏内正前方机位**：Shacman 前脸（`SHANHAI` 前徽标/格栅）在 Chase/Close/Cockpit 中看不到；前脸证据用资产预览 `artifacts/m5_assets/previews/prep_shacman_fl.png` / `prep_combo_shacman_*.png`。如需游戏内前脸截图需另加 photo 机位。
6. **CC BY 4.0 署名**：Shacman 源模型作者 mormphy 必须在 README/CREDITS/包内保留署名与改动说明（见 `public/models/truck/m5/SOURCES.md` §4、`docs/ASSET_SOURCES.md` §9）。商标/源模型少量细节在商业发行前复核。
7. **挂车坡度俯仰的边界**：仅按牵引销/后轴两点求坡；发卡弯处 `WorldElevationAtXY` 最近路点采样可能跳到相邻路段（已 ±5° 限幅 + 低通）；分支环路（`Truck.S` 钉在岔口）按 truck 位置采样 → 分支上坡度近似 0（分支 `ElevBumpM` 仅 2 m / 2.3 km，可忽略）。
8. **HUD 文案**：底部仍写“山海重卡 · 6×4 牵引车”（实际 Shacman 4×2）——UI 侧（company-ui/lead），未动。
9. **未 commit / 未 push / 未打包**（按要求）。

## 6. 协作备注

- **world-nav-core `nav5`（14:45–14:52）**：自测 PASS，但 `drive2` 从 14:45:48 起 `v=0.0 thr=1.00 brk=0.00`，Truck.S 21610 → 21612.9（7 分钟几乎不动，`road=''`，State 未变），未到 `JUNCTION TURN`；14:52 编辑器已退出、锁 stale 457s，被本流水线接管（`artifacts/ue/wc-nav5.log` 可查）。该现象在 23.5 m Chase 的 DLL 上、与挂车/车头外观无关，留给 world-nav-core 排查（`nav4` 也未见 JUNCTION TURN）。
- **最终 DLL（14:53）**：含 4 车头涂装 + 新 Chase + 全部最新源码（career build-16 之后 + 本任务 14:52 的 build）；`truck` ALL PASS 后已放锁（14:54:19）。
- 建议重拍顺序：`weather`（16 张，Chase 构图全变）→ `chongqing` / `nav`（若 nav 卡住先修）→ 其他用 Chase 的最终图；`cockpit` 第一人称不受影响，可只补 `truck` 已覆盖的回归。

## 7. 复现

```powershell
# 导入（已执行；重跑需先备份/还原 Saved）
$env:SHANHAI_IMPORT_ONLY='truck/tractor_shacman,truck/trailer_box,truck/trailer_reefer,truck/trailer_flatbed'
& 'C:\Users\zunff\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' 'C:\code\driver\unreal\Shanhai.uproject' -run=pythonscript -script='C:\code\driver\unreal\scripts\import_assets.py' -unattended -nosplash -nopause
# 构建
& 'C:\Users\zunff\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' ShanhaiEditor Win64 Development -Project='C:\code\driver\unreal\Shanhai.uproject' -WaitMutex -FromMsBuild
# 实拍（自动取锁/备份 Saved/还原/放锁：artifacts/ue/truck_pipeline.ps1）
& 'C:\code\driver\artifacts\ue\truck_pipeline.ps1' -Steps 'build,run'
```
