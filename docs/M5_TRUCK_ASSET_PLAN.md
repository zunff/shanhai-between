# M5 车头 / 挂车素材线计划与选型（truck-source）

> 版本：2026-12-22 · owner：`truck-source`（task-4）· 范围：M5 规格 §3「写实车头 + 完整内饰 + 三类可区分挂车」的素材检索、许可核实、下载件检验、Plan B 改造与接入建议。
> **本文件不改游戏源码/内容；所有新资产在 `artifacts/m5_assets/`（不入库），`public/` 与 UE 源码零改动，未 commit。**
> 原始下载：`artifacts/m5_assets/raw/`；规整候选：`artifacts/m5_assets/prepared/`（[README](../artifacts/m5_assets/prepared/README.md)）；Plan B 变体：`artifacts/m5_assets/variants/`；预览：`artifacts/m5_assets/previews/`。

---

## 0. TL;DR、推荐交付路径、最终可交给集成线的文件清单

> **纠正一处误认**：`previews/box_combo.png` / `flatbed_combo.png` 里那台深蓝「SHANHAI 山海物流」牵引车 **不是 Shacman，是现自建 `public/models/truck/tractor.glb`**（组合图 = 现 tractor + Plan B 挂车）。真正的国产 Shacman 改造件是 `prepared/shacman_tractor.glb`，预览见 `previews/prep_shacman_fl/rl/side.png`、`previews/prep_combo_shacman_{box,flatbed,reefer}.png`（藏蓝漆+山海徽标+门贴+拆轮）。

### 0.1 最终可交给集成线的文件（2026-12-22 定稿）

| 用途 | 文件（`artifacts/m5_assets/`） | 说明 / 契约 | 状态 |
|---|---|---|---|
| **三挂车（P0 集成用；定稿不再改）** | `variants/trailer_box.glb`（3.33 MiB / 60,910 tris）、`variants/trailer_reefer.glb`（3.87 MiB / 63,744）、`variants/trailer_flatbed.glb`（3.37 MiB / 54,274） | root `trailer`；原点=牵引销（离地 1.36m，地面 y=-1.36）；前 +Z；`WHEEL_trailer_L1..R3` 六个轮节点同现 trailer.glb（±1.08, y=-0.86, z=-8.95/-10.05/-11.15，R0.50），可复用现 `AddWheelRig`；贴图全≤1024；山海涂装三型可区分 | ✅ 定稿（`truck-visual` P0 已采用） |
| **国产车头外观（首选；truck-visual P1 已接）** | `prepared/shacman_tractor.glb`（6.72 MiB / 207,261 tris）＋可选 `shacman_tractor_merged.glb`（8.39 MiB / 9 节点性能版） | 4×2；root `tractor`；车底 y=0；鞍座 (0, 1.36, -1.05)；前轴 z=+1.930、后轴 z=-1.478（轴距 3.408m）；**已拆 4 轮** `WHEEL_steer_L/R` + `WHEEL_drive_L/R`（hub/半径见 §7.4/`contract_shacman.json`）；藏蓝漆+山海门贴+前徽标；原厂 SHACMAN/X6000 字标几何已删；贴图 2 张≤1024 | ✅ 可用；**需集成线把 6 轮表换成 4 轮表** + 第一人称继续用 `cab_interior.glb` |
| 车头内饰（继续用） | `public/models/truck/cab_interior.glb`（现 public，未改） | 36 模块 / 215,796 tris；眼位/镜位/雨刷建议见 §7.5 | ✅ 不改 |
| Scania 外观（备选，不推荐本轮主线） | `prepared/scania_tractor.glb`（7.19 MiB / 204,832 tris） | 4×2；鞍座 (0,1.356,-1.05)；**轮组未拆**、SCANIA 标/车牌未去；内饰低模（§4） | ⚠️ 备选；用前需拆轮+4×2 轮表+去标 |
| CC-BY 写实挂车（可选升级） | `prepared/trailer_{reefer,flatbed,box}.glb`（6.58 / 3.20 / 6.26 MiB；184,236 / 13,994 / 89,180 tris） | 同挂接契约（root=牵引销@1.36m、前 +Z）；贴图≤1024；**无 WHEEL_ 节点→静态轮**；品牌涂装未换 | ⚠️ 可选；轮组需拆（0.5–1 人日）；**box 建议仍用 Plan B** |
| 许可 / 署名 / 契约 | `docs/M5_TRUCK_ASSET_PLAN.md` §9 + `prepared/README.md` + `prepared/contract_*.json` + `previews/` | 全部作者/URL/CC BY 4.0/改动说明；bbox/轴距/鞍座/轮毂/材质/贴图 | ✅ |

### 0.2 路径对比与推荐（结合 lead 的「国产优先」倾向）

| 路径 | 内容 | 状态 | 建议 |
|---|---|---|---|
| **A. 国产 Shacman 外观 + 自建内饰 + Plan B 三挂车**（lead 倾向） | `prepared/shacman_tractor.glb` 替换 `tractor.glb` 外观；`cab_interior.glb` 不动；`variants/trailer_{box,reefer,flatbed}.glb` | ✅ 资产齐；Shacman 已去字标/藏蓝涂装/拆 4 轮/鞍座对齐/落地/贴图≤1024；⚠️ 集成线需换 4 轮表、实机验证（第三人称/车头比例/挂车/性能） | **推荐**：满足「优先国产 + 写实外观 + 完整内饰 + 三挂车」；工作量集中在集成（轮表 + 导入，0.5 人日内）；不阻塞已到的 P0 挂车 |
| B. 纯 Plan P：现自建 tractor + 自建内饰 + Plan B 三挂车 | 现 public 不动 + `variants/` 三挂车 | ✅ 零新依赖、最低风险 | **保底**：如 Shacman 集成出现意外（轮/接缝/比例），退回此路径即可交付 M5 §3 |
| C. Scania 外观 + 自建内饰 + CC-BY reefer/flatbed | `prepared/scania_tractor.glb` + `prepared/trailer_{reefer,flatbed}.glb`（box 用 Plan B） | ⚠️ Scania 更写实但**轮未拆**、白车+SCANIA 标需去标/配色统一（现内饰深蓝）；挂车轮静态或拆轮 | 次选：质感更写实，但工作量/风险更高、且非国产 |
| D. 全 CC-BY（Scania + 3 挂车） | 四件 prepared | ⚠️ 轮全静态、box 素灰、品牌未换 | 不推荐本轮 |

> 许可底线：Plan B = 项目原创（木地板纹理为 CC0 Poly Haven `brown_planks_03`，Rob Tuytel）；CC-BY 件必须署名（§9），商业发行前须复核并换掉 SHACAN/SCANIA/NOBLECAT/Thermo King/HAMMOTH 等商标与车牌（Shacman 原厂字标已删除，剩余中文车牌可换）。
> **`TrailerRoot` 高度**：lead 已核实 `ShanhaiTruck.cpp:349` 仅 `HG`；集成线修 `+136cm`（挂车 root 在 1.36m 牵引销高度）。Shacman 鞍座 1.36m / Scania 1.356m / Plan B 挂车 1.36m 均与之相符。

---

## 1. 现状与本地既有资产（baseline，2026-12-22 实测）

| 资产 | 文件 | 字节 | tris（实例化） | 节点/材质/贴图 | 实测 bbox（glTF m） | 评价 |
|---|---|---:|---:|---|---|---|
| 牵引车外观 | `public/models/truck/tractor.glb` | 4,591,016 (4.38 MiB) | 69,342 | 24 / 39 / 13 | 3.235 × 4.861 × 7.156；胎底 y≈-0.001；前轴 z=+1.80，驱动 -1.00 / -2.10；后视镜 ±1.6175 | 自建 6×4 高顶平头（蓝），6 轮节点齐、可转可转向；**写实度中上、已接入**。旧贴图 `cab_decal` 1440×560 超 1024 指导线（新资产全部≤1024） |
| 牵引车驾驶室 | `public/models/truck/cab_interior.glb` | 15,625,128 (14.90 MiB) | 215,796 | 37 / 40 / 25（≤1024） | 3.029 × 2.320 × 3.333 | 自建旗舰：36 模块、40 材质、双屏 UI/仪表、中控 Console、氛围灯、座椅、后视镜、雨刮、真实窗洞；**M5 第一人称继续用它** |
| 冷藏半挂 | `public/models/truck/trailer.glb` | 4,658,192 (4.44 MiB) | 63,744 | 24 / 31 / 12 | 2.935 × 4.301 × 13.870；胎底 y=-1.361；root=鞍座牵引销（y=1.36 上方）；WHEEL_trailer_L1..R3 轮心 (±1.08,-0.86,-8.95/-10.05/-11.15) | 自建 13.2m 三轴冷藏；livery 4096×880、rear brand 1280×240 超 1024（本次变体已降到 1024） |
| 单独备选 | `raw/scania/.../scania_r440.glb` | 10,802,984 | 204,840 | 33 / 13 / 7（1 张 2048 + 6 张小图） | raw 40.19 × 54.74 × 82.46（非米制，×0.08323 后 3.35×4.54×6.86m） | CC-BY；外观好、**内饰低模** |

**评测结论**：现有 tractor + cab_interior 已满足「写实平头 + 完整内饰」的**功能**要求（自建、零许可风险、已接入 F4 座椅/眼点/实时后视镜/转向轮）；弱项是外观原创度与照片级质感。M5 §3 原文「优先国产平头重卡；找不到则 CC-BY/CC0 国际平头重卡…**素材不达标继续精修**」——因此本轮将 **Plan B（自建精修）** 作为保底主线，同时把 CC-BY 候选全部核实/规整好供 lead 选择升级。

---

## 2. 选型与许可核实（Sketchfab 官方 API + 真实下载件）

核实方式：Sketchfab v3 搜索/详情 API（`https://api.sketchfab.com/v3/search?type=models&downloadable=true…`、`/v3/models/<uid>`），原始结果保存在 `artifacts/m5_assets/research/sketchfab_search_cc.json`、`…_cc2.json`、`detail/*.json`、`thumbs/*.jpg`。

| # | 标题 | 作者 | 许可 | 面数 | API GLB / 实际下载 | 贴图 | 下载状态 | 结论 |
|---|---|---|---|---|---:|---|---|---|
| 1 | **Scania Truck+Interior** | **r34maxpro**（username `unitygtt34`） | **CC BY 4.0** | 204,840 | 13,920,952 B / 10,802,984 B | 7 张（1×2048 图集 + 6 小图） | ✅ 已下（zip → `raw/scania/`） | 外观可用；内饰低模（§4）→ 只做外观 |
| 2 | VOLVO-FH12- Intercooler | Alien1974555 | CC BY 4.0 | 1,485,069 | 112,269,652 B / 未下 | 15 张，4K | ❌ 未下 | 超 80MB、需大降面；备选不再追 |
| 3 | **Semi Trailer** | **NoblecatSoft** | **CC BY 4.0** | 184,236 | 8,021,412 B / 8,021,412 B | 12 张 jpeg/png ≤1024 | ✅ 已下（`raw/semi_trailer.glb`） | 冷藏（Thermo King 冷机）→ prepared reefer |
| 4 | **Flatbed Trailer** | **Arsen Ismailov** | **CC BY 4.0** | 13,994 | 3,688,676 B / 3,688,676 B | 3 张 1024 | ✅ 已下（`raw/flatbed_trailer.glb`） | 写实木地板平板（2 轴、无栏栅）→ prepared flatbed |
| 5 | **Truck Trailer FREE** | **NLM** | **CC BY 4.0** | 637,301 | 34,613,580 B / 34,613,580 B | 2 张 1024 | ✅ 已下（`raw/truck_trailer_free.glb`） | 灰色干厢半挂，6.37 万→减面 8.9 万 → prepared box（不推荐优于 Plan B） |
| 6 | shacman x6000 Highpoly | mormphy | CC BY 4.0 | 211,667 | 8,087,656 B / 8,087,656 B | **0 张**（纯材质） | ✅ 已下（`raw/shacman_x6000_highpoly.glb`） | 国产 **4×2** 外观完整（前+后各 1 轴）；无贴图、raw 前向 +X，需重做贴图 → 已改造为 `prepared/shacman_tractor.glb` |
| 7 | Container Trailer | Dead_Pixels | CC BY 4.0 | 858,484 | 38.9 MiB | — | ❌ 未下 | 集装箱骨架车，非三型必需；备选 |

**来源 URL**（Sketchfab；`/models/<uid>` 会跳 canonical）
- Scania：https://sketchfab.com/3d-models/scania-truckinterior-61fb8e301ea34f92a0b7e8bfc38ed7b4 （uid `61fb8e301ea34f92a0b7e8bfc38ed7b4`）
- Volvo：https://sketchfab.com/3d-models/volvo-fh12-intercooler-5da23008dd4b400a924a74da76c2725f
- Semi Trailer：https://sketchfab.com/models/f507a422e9344e76934c5fbf06eb81d7
- Flatbed Trailer：https://sketchfab.com/models/76998b4d82604bb7996768835dcaa276
- Truck Trailer FREE：https://sketchfab.com/models/575958a53e3d4e9f8bcfb1ee2cef67bf
- shacman x6000 Highpoly：https://sketchfab.com/models/86b9646fe142444fa259bd4594018f7b
- Container Trailer：https://sketchfab.com/models/1217660eb48847cab9bacb439cb4dd16
- CC BY 4.0：https://creativecommons.org/licenses/by/4.0/

**国产优先核实**：Sketchfab 公开可下载的 CC-BY/CC0 里，未找到「国产平头重卡 + 完整内饰 + 贴图齐全」的整件；国产候选仅 shacman X6000（外观完整、零贴图）、FAW 轻卡/东风军卡等（非目标车型）。因此按 M5 §3 回落到 CC-BY 国际平头（Scania / Volvo）与自建精修。

**下载门槛记录（保留证据）**
- `GET https://api.sketchfab.com/v3/models/<uid>/download` 未认证 → **HTTP 401** `{"detail":"Authentication credentials were not provided."}`（Scania uid 实测）。
- 2026-12-22 13:10 左右 lead 用 Edge 打开 Scania 页点 Download，Sketchfab 弹出 **“Log in to Sketchfab”**（Edge 当时未登录），无法提交凭证 → 记为阻塞；之后 lead 通过登录/下载拿到 `raw/scania-truckinterior.zip` 等 5 件（来源同上，均 CC BY 4.0、`isDownloadable=true`）。
- 未使用任何盗版/游戏解包/破解直链；未绕过登录；未使用盗版 mod（搜索结果中的 `SCANIA S730 V8 - RICK MODDING` 等未采用）。

---

## 3. 下载件检验（raw，`inspect_glb.py` + Blender 导入 + 预览）

| raw 文件 | 字节 | tris | 节点/材质/贴图 | raw bbox（glTF 单位） | 朝向 / 单位 | 关键发现 |
|---|---:|---:|---|---|---|---|
| `scania/source/scania_r440.glb` | 10,802,984 | 204,840 | 33 / 13 / 7（含 2048 图集） | x ±20.10, y 0.04…54.78, z -41.33…41.13 | **前 +Z、左 +X 已对**；非米制（×0.08323 → 鞍座 1.36m / 高 4.54m / 长 6.86m） | 4×2 高顶牵引车，外观+低模内饰烘焙同一图集；无 WHEEL_ 命名；前轮 `Object_25/26/32`、后轮 `Object_21..24/27..30`；后视镜自带 |
| `semi_trailer.glb` | 8,021,412 | 184,236 | 28 / 24 / 12 | 0.539 × 0.847 × 2.935 | **前 -Z**（需 180°）；×4.634 | 白箱金边+Thermo King 冷机+NOBLECAT 涂装；三轴；轮子融在 24 个材质批次里 |
| `flatbed_trailer.glb` | 3,688,676 | 13,994 | 5（1 mesh）/ 1 / 3 | 2.019 × 1.109 × 10.931 | 前 +Z 已对；×1.2442 | 写实旧木地板+红白反光带+2 轴+HAMMOTH 尾牌；单网格（轮子、支腿都在同一 mesh） |
| `truck_trailer_free.glb` | 34,613,580 | 637,301 | 86 / 55 mesh / 9 / 2 | 7.069 × 12.841 × 40.677 | 前 +Z；×0.33435 | 干厢、三轴、带尾门；**素灰、无涂装**；含 1 条动画；密度过高（637k） |
| `shacman_x6000_highpoly.glb` | 8,087,656 | 211,667 | 217 / 103 / 22 / 0 | 4.284 × 2.426 × 1.847 | **前向 +X**（需 -90° 转）；×1.4705（鞍座 1.36m） | 陕汽 X6000 **4×2** 白模+简化内饰；**零贴图**；raw 带 1 动画 |

**关键核对**
- Scania 原始文件名 `scania_r440.glb`；下载 zip 17.1MB 含 `source/scania_r440.glb` + `textures/`（另带 `Highway_Road_S.jpg` 预览用路贴图，不入 GLB）。
- 三挂车/车头 GB 均为 Sketchfab glTF 导出（generator `Sketchfab-16.x/12.x`），**贴图全部嵌入**（无外部 URI），无相机/灯光。
- `truck_trailer_free` 与 `shacman` 带 1 条动画（非必需；prepared 导出关闭动画）。

---

## 4. Scania 内饰专项结论（回答 lead：有没有完整内饰节点？能否当第一人称？）

**答案：有内饰几何，但不完整/不达标，只能当外观用。**

- **有的**：方向盘（`Object_6`，3,130 tris，raw 中心约 (7.92, 30.14, 29.37)）、仪表台/仪表罩（`Object_18` 等）、门板与升窗开关、A 柱、座椅（2 座）、内后视镜；都烘在同一张 2048 图集（`gltf_embedded_0.png`）里。
- **没有/不够**：无独立可转方向盘轴心/节点契约；无发光仪表/中控屏 UI（材质无 `KHR_materials_emissive_strength`，无 emissive 贴图）；无中央通道、Console、杯架、手机充、顶置控制台、氛围灯；无按模块命名的 `MOD_*`；方向盘/仪表是低模白塑料，仪表盘是暗面。
- **证据**：`previews/prep_scania_interior.png`（定稿视角）与 `previews/raw_scania_interior_a.png` 仅见白色 Scania 标方向盘 + 黑仪表 + 门板开关；对比 `previews/cabcheck_A_authored.png`（自建驾驶室：数字仪表 33/D4、中控导航/电台屏、Console 换挡/杯架、氛围灯、出风口、顶灯）差距明显。`cabcheck_B_m5wip.png`（当前 M5 眼位）同样完整可用。
- **结论/建议**：**采 Option A** —— 若采用 Scania，则 **外观 = Scania（去标+山海涂装/配色）**，**第一人称 = 现自建 `cab_interior.glb`**（`TruckExtGroup` 第一人称本就 `SetVisibility(false)`，Scania 自带内饰不会穿帮）。不建议花时间再下 Volvo（内饰同类风险 + 1.49M tris/107MB/4K 超预算）。
- 采用 Scania 外观的前置工作（未做，估算）：
  1) 拆轮/命名 `WHEEL_steer_L/R`、`WHEEL_drive_L/R` 并改 4×2 轮表（前轴 z+2.165、后轴 -1.980、轮心高 0.598/0.581、R 0.578、x ±1.154/±1.010）——**约 0.5 人日**；
  2) 去标 + 山海蓝涂装 / 或改内饰配色统一（改 2048 图集白车身区域；补 SHANHAI 门贴）；  
  3) 眼点 F4 重调（现自建眼位针对自建驾驶室；Scania 外观的驾驶室几何与自建不同，但第一人称只用自建内饰 → 眼点无需按 Scania 改；只需保证第三人称相机/驾驶室不穿模）；  
  4) 铰接点/挂车/后视镜/轮距在游戏中实测。
- 若时间不允许：**直接不换车头**（现自建 tractor + cab_interior 已完整、已接入），挂车用 Plan B 三款 → M5 §3 的 4 车头共基础 + 3 挂车仍成立，风险最低。

### 4.5 国产 Shacman X6000 改造件（`prepared/shacman_tractor.glb`）与 Shacman vs Scania 对比

**来源/许可**：`shacman x6000 Highpoly` by **mormphy** — https://sketchfab.com/models/86b9646fe142444fa259bd4594018f7b — **CC BY 4.0**；raw `raw/shacman_x6000_highpoly.glb`（8,087,656 B；211,667 tris；217 节点/103 mesh；22 材质；0 贴图；1 动画）。
**prepared 实测**：`prepared/shacman_tractor.glb` 7,042,956 B（6.72 MiB）；**207,261 tris**；98 节点 / 24 材质 / 2 贴图（`badge_front` 768×256、`shacman_door_decal` 1024×400，均≤1024）；bbox **2.709 × 3.568 × 5.498 m**（glTF x ±1.355、y 0.000…3.568、z -2.450…+3.048）；root `tractor`；**车底 y=0**（轮胎触地 0.000–0.002）；**鞍座中心 (0,1.36,-1.05)**；前轴 z=+1.930，后轴 z=-1.478（**4×2**，轴距 3.408 m）；轮毂（见 `contract_shacman.json`）：
- `WHEEL_steer_L` (0.938, 0.616, 1.930) → UE (93.8, 193.0, 61.6) cm，R=0.614 m，2,107 tris
- `WHEEL_steer_R` (-0.921, 0.616, 1.930) → UE (-92.1, 193.0, 61.6) cm，R=0.614 m，2,107 tris
- `WHEEL_drive_L` (0.814, 0.616, -1.478) → UE (81.4, -147.8, 61.6) cm，R=0.616 m，1,974 tris
- `WHEEL_drive_R` (-0.798, 0.616, -1.478) → UE (-79.8, -147.8, 61.6) cm，R=0.616 m，1,974 tris
左右 hub 有 ~1.7 cm 源模型不对称，建议按上表逐侧填轮表。

**做了什么**（`tools/blender/m5_truck/prep_shacman.py`，可复现）：
1. 清动画；清父级/空物体；绕竖轴 -90°（raw 前向 +X → 前 +Z）；×1.4705（鞍座 0.84→1.36 m）；中心线/落地/鞍座 z=-1.05。
2. **拆轮**：前轮（tire `Object_184/197` + rim `Object_188/192`）各成 `WHEEL_steer_L/R`；后轮双胎 `Object_211/214` 按横向中面分左右 + rim `Object_202/206` 成 `WHEEL_drive_L/R`；轮组绕包围盒中心放大 1.20 至 R≈0.615 并下移触地；节点平移=轮毂、几何在轮心（同现自建 tractor 的 WHEEL_ 契约）。
3. **山海化**：`Procedural_Car_paint` 车身漆 → 藏蓝（linear 0.004/0.024/0.065，metallic 0.25，rough 0.33，coat 0.42，去 sheen）；新绘 1024×400 门贴（SHANHAI 山海物流 / 物流干线 / 准时必达）左右各一；前脸覆盖 `badge_front` 768×256 山海徽标（0.88×0.32m，位于前脸 z=3.01、y 1.40–1.72，盖住原厂圆标）。
4. **去标**：删除原厂字标几何 `Object_61`（SHACMAN 字母，6,738 tris）与 `Object_93/95/97/99`（X6000，1,318 tris）→ tris 211,667→207,261；**残留**：前保险杠中文车牌（陕A 临牌样式）未换、原厂圆标在徽标下方（被盖住）、前脸小铭牌细节；商业前可再清。
5. 贴图全内嵌 ≤1024（无 2048）；alphaMode MASK 已补；无相机/灯/动画。

**Shacman vs Scania（质量 / 工作量）**

| 维度 | **Shacman X6000（prepared）** | **Scania R440（prepared）** |
|---|---|---|
| 国产身份 | ✅ 陕汽 X6000（国产平头，M5 优先国产） | ❌ 瑞典 Scania |
| 外观质感 | 中上：**无贴图**，纯材质色+clearcoat；漆面干净但缺照片级细节/污渍/logo 细字；原厂比例偏敦实（车高 3.57m、长 5.50m、宽 2.71m，轮径 1.23m 略大） | **优**：2048 烘焙图集（降 1024 后仍有格栅、灯、内饰、贴花细节），比例贴近实车（高 4.54m 含高顶，长 6.86m，宽 3.35m 含镜） |
| 内饰 | 简化（2 座椅/方向盘/仪表台/门板，同一材质色）→ 同样**只做外观**，内饰用自建 `cab_interior` | 低模白塑料（§4）→ 只做外观，内饰用自建 `cab_interior` |
| 与自建内饰协调 | 藏蓝外观 + 深蓝皮革内饰色系一致 ✅（门贴/徽标同为山海体系） | 白车 + 深蓝内饰：需改色/换标，否则内外割裂 |
| 轮组/轮表 | **已拆 4 轮**（WHEEL_steer_L/R、WHEEL_drive_L/R），给出精确 hub/半径；集成线把 6 轮表换 4 轮即可 | **未拆**（轮子散在按材质合并的 `Object_20..32`），需再拆；同样 4×2 |
| 去标 | 原厂字母/车型字标几何已删；圆标被山海徽标盖住；仅剩中文车牌/极细铭牌 | SCANIA 格栅标、R440、荷兰牌 AD DD 911 全在贴图里，需改图集（较费工） |
| 额外工作 | 集成线换 4 轮表（~10 行）+ UE 导入/实机验证；可选：换车牌/再清小铭牌 | 拆轮 + 4×2 轮表 + 改图集去标/涂装 + 与内饰配色统一 → 约 1 人日 |
| 体量 | 6.72 MiB / 207k tris / 24 材质 / 98 节点（材质偏多，draw call 高；按材质可合并优先后续做） | 7.19 MiB / 205k tris / 13 材质 / 32 节点（更干净） |
| 结论 | **推荐作本轮外观**（国产+山海涂装+已拆轮+鞍座/落地/尺寸齐），需集成线 4 轮表 | 备选（更写实但非国产、轮未拆、标未去） |

> Shacman 预览：`previews/prep_shacman_fl.png`、`prep_shacman_rl.png`、`prep_shacman_side.png`、`prep_combo_shacman_box.png`、`prep_combo_shacman_flatbed.png`、`prep_combo_shacman_reefer.png`（合体姿态：挂车 root 放 (0,+1.05,+1.36)，与 Scania 相同）。
> 注意：Shacman 的 4 个 WHEEL 节点与现自建 tractor 的 6 个 WHEEL 节点**不同名不同位置**；若接入，`ShanhaiWorldGen.cpp` 轮表需按车头分表（现自建 6 轮 / Shacman 4 轮），`TruckWheels` 按当前车型重建；`CabSteerPivot`/内饰仍用 `cab_interior` 不动。

---

## 5. Plan B：基于现 `trailer.glb` 的原创三挂车（已交付，即插即用候选）

**做法**（脚本 `tools/blender/m5_truck/build_m5_trailers.py` + 贴图 `make_m5_textures.py`）：以现 `public/models/truck/trailer.glb` 为底（项目原创几何/材质/轮组/底盘），按类型删/加件并换山海涂装：

| 类型 | 做法 | 文件 | 字节 | tris | 贴图（全部≤1024） |
|---|---|---|---:|---:|---|
| **box 厢式** | 去冷机 `trailer_reefer_unit` + 冷机油箱 `trailer_reefer_tank`；新青绿波浪「BOX EXPRESS 厢式快运」侧板 1024×220 + 尾标 1024×192「SH-BOX 01」 | `variants/trailer_box.glb` | 3,493,340 (3.33 MiB) | 60,910 | 10 张：livery_box 1024×220、rear_brand_box 1024×192、原其余 ≤1024 |
| **reefer 冷藏** | 保留冷机/油箱/尾门；原 4096×880 livery 降采样 1024×220「COLD CHAIN EXPRESS −18℃」、尾标 1280×240→1024×192「SH-0427」 | `variants/trailer_reefer.glb` | 4,059,208 (3.87 MiB) | 63,744 | 12 张，全部≤1024 |
| **flatbed 平板** | 保留底盘/三轴/支腿/侧防护/工具箱/备胎/尾灯/后防钻；新增木地板（104 条横板+凹槽，1024 木纹+法线，CC0 Poly Haven `brown_planks_03` 调色）、深蓝边梁、**前挡板**（钢栏+灯+山海字标 1024×160）、**栏栅**（9 对立柱 + 2 道横杆/侧 + 绳钩 + 栏座）、侧梁反光带/侧字标、角件、尾梁 | `variants/trailer_flatbed.glb` | 3,533,600 (3.37 MiB) | 54,274 | 12 张：wood_deck 1024²、wood_deck_normal 1024²、flatbed_headboard 1024×160、flatbed_side_decal 1024×96、其余≤1024 |

- **契约与现 `trailer.glb` 完全一致**：root `trailer`；原点=牵引销（地面 y=-1.36）；前 +Z / 左 +X；`WHEEL_trailer_L1..R3` 6 个轮节点、位置/半径不变；节点命名沿用（`trailer_body`、`trailer_undercarriage`…）；`M_*` 材质名沿用；新增 `M_FlatbedNavy` / `M_DeckWood` / `M_FlatbedSideDecal` / `M_FlatbedHeadDecal`（字标 alphaMode=MASK 已在导出后补丁）。
- 实测 bbox：box 2.935×4.301×13.446（前 z=+1.03、后 -12.416）；reefer 2.935×4.301×13.870（前 +1.454、后 -12.416）；flatbed 2.935×3.173×13.516（前 +1.10、后 -12.416，前挡板顶 y=1.812）。
- 可区分性：box=青绿带「厢式快运」、无冷机；reefer=藏蓝带+冷机+−18℃；flatbed=深蓝钢+木地板+栏栅+前挡板+橙色反光。剪影/配色/文字三层区分（见 `previews/box_*`、`reefer_*`、`flatbed_*`）。
- 贴图超 1024 的问题在变体里已修（原 `trailer.glb` 的 4096×880 / 1280×240 被替换为 1024 版本）。
- 预算：≤3.9MB、≤64k tris，远低于 80MB/单件面数上限；23 个节点（flatbed 21），扁平结构。
- 生成日志：`artifacts/m5_assets/research/`；贴图源：`artifacts/m5_assets/textures/`（可复现）。

---

## 6. prepared/（CC-BY 车头 + 三挂车，已规整）

详见 `artifacts/m5_assets/prepared/README.md`（含逐件 sha256、变换参数、许可、作者、Shacman 轮毂表）。核心表：

| 文件 | 来源/作者/许可 | 字节 | tris | 材质/贴图 | bbox（m, glTF） | 朝向/轴心 | 轮组 |
|---|---|---:|---:|---|---|---|---|
| **`shacman_tractor.glb`** | **shacman x6000 Highpoly · mormphy · CC BY 4.0** | **7,042,956** | **207,261** | **24 / 2（≤1024）** | **2.709 × 3.568 × 5.498** | root=ground；鞍座 (0,1.36,-1.05)；前轴 z+1.930，后轴 z-1.478 | **4×2，已拆 4 轮**（`WHEEL_steer_L/R`、`WHEEL_drive_L/R`；详见 §4.5） |
| `scania_tractor.glb` | Scania Truck+Interior · r34maxpro · CC BY 4.0 | 7,541,004 | 204,832 | 13 / 7（≤1024） | 3.345 × 4.540 × 6.857 | root=ground；鞍座 (0,1.356,-1.05)；前轴 z+2.165，后轴 z-1.980 | 4×2，未拆（散在 Object_21..32） |
| `trailer_reefer.glb` | Semi Trailer · NoblecatSoft · CC BY 4.0 | 6,897,120 | 184,236 | 24 / 12（≤1024） | 2.499 × 3.927 × 13.602 | 前 +Z；root=kingpin@1.36m；前 z+2.45，后 -11.15 | 三轴，**无 WHEEL_ 节点**（融在网格） |
| `trailer_flatbed.glb` | Flatbed Trailer · Arsen Ismailov · CC BY 4.0 | 3,356,264 | 13,994 | 1 / 3（≤1024） | 2.511 × 1.380 × 13.599 | root=kingpin；前 z+2.20，后 -11.40 | **2 轴**，单网格，无 WHEEL_ |
| `trailer_box.glb` | Truck Trailer FREE · NLM · CC BY 4.0 | 6,567,396 | 89,180 | 9 / 2（≤1024） | 2.411 × 4.294 × 13.621 | root=kingpin；前 z+2.60，后 -11.00 | 三轴，无 WHEEL_ |

- 五件均 **贴图内嵌 ≤1024**；每件给出 `contract_*.json`（实测 bbox/sha256/tris/变换）。
- 挂车 root 语义与 Plan B/现 `trailer.glb` 相同（root=牵引销，地面 y=-1.36，前 +Z）；与 Shacman/Scania 鞍座（z=-1.05、高 1.36/1.356）对齐：**合体姿态 = 挂车 root 放 (0, +1.05, +1.36)**（预览 `prep_combo_flatbed.png`、`prep_combo_shacman_*.png` 已按此拼装，贴合正常）。
- **轮组限制**：四件 CC-BY 的轮子均未独立成节点 → 接入后轮子静态（不转/不随速度滚动）；游戏 `AddWheelRig` 找不到 `WHEEL_trailer_*` 时只会建空 pivot，不报错也不显示额外轮子。若要转轮需拆轮：reefer 按连通域/材质分轮、flatbed 单 mesh 分连通域、box 已有轮组 group（`Rear Wheels.*`）可整理；Scania 需 4×2 轮表。**估算合计 0.5–1 人日**（未做）。
- box 的 NLM 素模无涂装且原 637k tris（已减到 89k）；观感/可识别性不如 Plan B box；若采用 CC-BY 方案，建议 box 继续用 `variants/trailer_box.glb`（同为 +Z/kingpin 契约，可混用）。
- **商标/标识**：Scania 的 SCANIA 格栅标/R440/车牌 `AD DD 911`、NOBLECAT 猫标、Thermo King 冷机标、HAMMOTH 尾牌均在图集中；本轮未去标（原型阶段保留并署名；商业发行前处理）。

---

## 7. 接入方案：4 车头共用基础 + 3 挂车

### 7.1 落地组合（按推荐顺序）

- **组合 A（推荐；lead 倾向）**：`prepared/shacman_tractor.glb` 替换 `tractor.glb` 外观（**内饰继续 `cab_interior.glb`**）+ 变体三挂车 `variants/trailer_{box,reefer,flatbed}.glb`。工作：集成线（`truck-visual` P0 已接挂车）把 `ShanhaiWorldGen.cpp` 的 6 轮表改成 **Shacman 4 轮表**（hub/半径见 §4.5、§7.4）、导入 `truck/tractor` 组替换、`TrailerRoot` +136cm（lead 已确认修）、实机验证第三人称/挂接/性能 → 约 0.5 人日内。国产+写实外观+完整自建内饰+三挂车均满足。
- **组合 B（保底；零新风险）**：现 `tractor.glb` + `cab_interior.glb` 不动 + 变体三挂车。只做挂车导入/切换 + `TrailerRoot` +136cm → 0.5 人日。
- **组合 C（可选升级）**：`prepared/scania_tractor.glb` 外观 + 自建内饰 + `prepared/trailer_{reefer,flatbed}.glb`（box 用 Plan B）。需 Scania 拆轮+4×2 轮表+改图集去标/与深蓝内饰统一 + 挂车静态轮或拆轮 → 1–1.5 人日。
- **组合 D**：全 CC-BY（四件 prepared）→ 不推荐（轮全静态、box 素灰、品牌未换）。

### 7.2 4 车头共用基础（M5 §3）

- 4 款（`sh_light/sh_mid/sh_eco/sh_heavy`）共用同一 `tractor` 外观 + `cab_interior.glb`，以涂装/配置/名称/性能区分。
- **若采用 Shacman 外观**（`prepared/shacman_tractor.glb`）：车身漆已是 SHANHAI 藏蓝、门贴/徽标统一；4 款区分建议：① 运行时改 `Procedural_Car_paint` 基色（海蓝/赤橙/青绿/玄铁）+ 门贴换 4 版 `shacman_door_decal`（1024×400，纯贴图变体，低成本）；或 ② 保持藏蓝 + 仅换门贴车名/编号（更省）。`cab_interior` 的深蓝皮革+橙与藏蓝车身协调；若用赤橙/青绿涂装需注意与内饰色系搭配。
- **若用现自建外观**：`generate_textures.py` 的 `cab_decal`/`M_PaintSeaBlue` 做 4 套配色；`cab_decal` 现 1440×560 超 1024，建议新变体降到 ≤1024×398。
- **若用 Scania**：需改 2048 图集或叠 decal 做 4 色，且白车与深蓝内饰割裂，建议先统一配色/去标。

### 7.3 挂车接入（代码级清单，供 dev/lead 采用）

现状（2026-12-22 最新源码）：
- `ShanhaiWorldGen.cpp:2144–2158`：`AddGroupTo("truck/trailer", TrailerRoot, …, skip {"WHEEL_"})`；轮组 `AddWheelRig("truck/trailer", "WHEEL_trailer_L/R"+1..3, TrailerRoot, FVector(±108, -895/-1005/-1115, -86), 50, false, TrailerWheels)`。挂车组名写死 `truck/trailer`。
- `ShanhaiTruck.cpp:349–351`：`Hitch = T.Pos + F*(-1.05)`；`HG = (TerrainHeight+0.24)*100`；`TrailerRoot->SetRelativeLocationAndRotation(FVector(Hitch.X*100, Hitch.Y*100, HG+Idle*0.6), QTr)`。

**必须修的 1 个现网问题**：`TrailerRoot` 的 Z 直接放在**路面高度 HG**，但 `trailer.glb`（及 Plan B/prepared 挂车）的 root 在**牵引销（离地 1.36 m）**、轮底在 root 下 1.36m → 现状会把挂车整体压到路面下 1.36m（第五轮与牵引销错开 1.36m）。建议：
```cpp
// ShanhaiTruck.cpp:349-351 —— 把挂车 root（牵引销）放到 1.36m 鞍座高度
const float SaddleCm = 136.f;   // = 现 tractor 第五轮顶 1.352 / Scania prepared 1.356
TrailerRoot->SetRelativeLocationAndRotation(FVector(Hitch.X * 100.f, Hitch.Y * 100.f, HG + SaddleCm + Idle * 0.6f), QTr);
```
（若不想改 Z，则需把 3 个挂车 GLB 全部重定轴到底面 y=0；但现 `trailer.glb` 与 `WHEEL_trailer_*` 配套是按 root=牵引销设计的，改 Z 最省事、且与 Scania 预览一致。）
另外：M4 截图 `docs/screenshots/127-world-journey-on-corridor.png` 里看不到挂车（只有车头）；请在 UE 中确认 `truck/trailer` 组是否已导入/可见（`imported_assets.json` 有 23 个 mesh；如无显示需查 `AddGroupTo` / 可见性 / 合同状态）。

**三挂车导入/切换建议**（组名不与现网冲突，保留 `truck/trailer` 兼容现网）：
- `public/models/truck/trailer.glb` 保持（或替换为 Plan B reefer：契约相同，二选一）。
- 新增 `trailer_box.glb`、`trailer_flatbed.glb`（Plan B）→ `import_assets.py` 里增加 3 个 group key：`truck/trailer`（reefer，兼容）、`truck/trailer_box`、`truck/trailer_flatbed`；或统一 `truck/trailer_reefer` 等（需同步改 `AddGroupTo`/`AddWheelRig` 的组名）。
- 运行时：`BuildWorldTruckAndTraffic()` 里按当前挂车类型建 `TrailerRoot` 的 3 组之一（或三组都建、切 `SetVisibility`）；`TrailerWheels` 轮组表三挂车相同（`WHEEL_trailer_L1..R3`，同一轮心参数），可复用；切换/挂接时重建 `TrailerWheels`（或建 3 套 pivot）。Plan B 三挂车节点命名完全一致 → 同一套 `AddWheelRig` 可重复用于任意组。
- 若用 CC-BY prepared 挂车：组名同上，但**不要**给它们跑 `AddWheelRig`（无 WHEEL_ 节点；跑了也只产生空 pivot，无副作用但浪费）→ 建议传空轮表；挂车 root 契约相同（≥1.36m 高度）；`TrailerRoot` Z 修复照用。
- 换挂/购车/卖车逻辑：`Career` 已有 `TrailerType`（`box/reefer/flatbed`）时，按类型选组即可；仅展示一个挂车组，HQ/车库展示可选同组缩略图。

### 7.4 坐标与尺寸契约（供接入核对；glTF 米；UE 车局部 cm = (x·100, z·100, y·100)）

| 项 | 现自建 tractor + Plan B 挂车 | **Shacman prepared（推荐外观）** | Scania prepared / CC-BY 挂车 |
|---|---|---|---|
| 单位/轴 | 米；glTF +X左/+Y上/+Z前（Blender +X左/+Y后/+Z上） | 同 | 同 |
| tractor root | 纵向中心线与地面交点；胎底 y≈0 | 同（车底 y=0.000；bbox x ±1.355, y 0…3.568, z -2.450…+3.048） | Scania：车底 y=0.006；bbox 3.345×4.540×6.857 |
| 第五轮/鞍座 | 顶 y=1.352，z=-1.05（UE (0,-105,135.2) cm） | 中心 **(0, 1.36, -1.05)**（UE (0,-105,136) cm） | Scania 顶 y≈1.356，z=-1.05（UE (0,-105,135.6) cm） |
| 挂车 root | 牵引销；地面 y=-1.36；前 +Z；前 z=box +1.03 / reefer +1.454 / flatbed +1.10（Plan B 含冷机/挡板凸出）；后 -12.416 | 同左（挂车侧不变） | 前 z：reefer +2.45 / flatbed +2.20 / box +2.60；后 -11.15/-11.40/-11.00 |
| tractor 轮心（UE cm, x左 y前 z上） | steer (±109, 180, 52) R52；drive (±107, -100, 52) + (±107, -210, 52) R52（**6 轮**） | **steer L (93.8, 193.0, 61.6) / R (-92.1, 193.0, 61.6) R61.4；drive L (81.4, -147.8, 61.6) / R (-79.8, -147.8, 61.6) R61.6（4 轮；前轴 z=+1.93，后轴 -1.478；轴距 3.408 m）** | Scania（4 轮，未拆）：steer (±115.4, 216.5, 59.8) R57.8；drive (±100.9, -198.0, 58.1) R57.8 |
| trailer 轮心（UE cm） | (±108, -895/-1005/-1115, -86) R50（`WHEEL_trailer_L1..R3`，可转） | 同左 | 无 `WHEEL_` 节点（静态轮） |
| 挂车类型 | box：青绿「厢式快运」无冷机；reefer：冷机+−18℃；flatbed：木地板+栏栅+前挡板 | 同左 | reefer（Thermo King）、flatbed（2 轴无栏栅）、box（素灰） |

### 7.5 第一人称眼点 / 后视镜 / 雨刷（实测与建议）

当前 M5 WIP（读自最新 `ShanhaiTruck.cpp`）：
- 眼位 `LocalEye(40+SeatLateral, 150-SeatForward, 290+SeatHeight)` cm（默认 (40,150,290)），HFOV 92°、俯仰 -2.5°；`MirrorC = {(160,305,266), (-122,362,266)}` cm、`DriverEye(40,150,290)`。
- `cab_interior.glb` 设计眼位：`(0.58, 2.76, 1.72)` glTF = **UE 车局部 (58,172,276) cm**（HFOV≈93.3°）。
- 本次用只读导入 `cab_interior.glb` 渲染三眼位对照（`previews/cabcheck_A_authored.png` / `cabcheck_B_m5wip.png` / `cabcheck_C_m4.png`）：
  - A（自建设计眼位 58,172,276）：**最佳**——方向盘/液晶仪表/中控屏/Console/遮阳板/顶置都在画面内，座椅不挡视线。
  - B（当前 WIP 40,150,290）：可用，但眼位偏高偏后：更多顶棚/天窗，方向盘与仪表显小、下方 Console 被裁，画面重心偏低偏空。**建议改回 A**。
  - C（M4 旧眼位 58,222,306）：被顶梁/遮阳板挡掉上半屏，**不可用**（已修）。
- **建议**：`LocalEye(58 + SeatLateral, 172 - SeatForward, 276 + SeatHeight)`；`SeatFov` 默认 92–93°；`SeatPitch` 默认 -2.5°。改后需同步后视镜 pods（它们按旧眼位调过）。
- **0.10.1 落地记录（2026-12-22 晚，lead 实拍调参）**：最终默认取 **`LocalEye(58,195,278)`、FOV 96°、pitch −2.5°**（比上述建议再前移 23 cm、抬高 2 cm；对照 ETS2 官方 s04 后实测顶棚遮挡 32%→10%）；实体后视镜重调为左 C=(150,330,263)、右 C=(−128,390,263)，MountTop/Low 与 DriverEye 同步，详见 [`M5_FIRST_PERSON.md`](M5_FIRST_PERSON.md)。历史 WIP 值 `(40,150,290)/92°` 已废弃。
- 后视镜：游戏实时镜面 pods 是独立 ProceduralMesh，不来自 GLB；`cab_interior.glb` 的 `MOD_Mirror_L/R` 在 `AddGroupTo` 里已被 skip。现 pods 位置（160,305,266）/（-122,362,266）cm → 若改回 A 眼位，建议按"司机眼旁、镜壳与门窗角对齐"重调并实拍：左 (150–160, 295–305, 250–266)、右 (-135…-150, 350–362, 250–266) cm；验证 92° 视野内左右镜均可见、雨天不穿帮。现 GLB 镜壳中心（±143.5, 270.5, 240.5）cm 可作参考（虽不渲染）。
- 雨刷：`MOD_Wipers`（848 tris，静止）在挡风下沿；bbox（glTF）x[-0.853,0.95]、y[2.479,2.584]、z[3.094,3.212]；两条雨刮臂（连通域分析）杠杆支点约在 **glTF (-0.84, 2.56, 3.15)** 与 **(-0.11, 2.56, 3.15)**（=UE 车局部 (-84,315,256) / (-11,315,256) cm），刀条 x 分别 -0.353…0.202 与 0.377…0.932。当前是**单个合并 mesh**，无法单独摆动。
  - **M5 雨刷动画建议**：把 `MOD_Wipers` 拆成 `MOD_Wiper_L`（司机侧，x 0.377..0.932 刀条）与 `MOD_Wiper_R`（副驾侧，x -0.353..0.202），各自 pivot 放到上两处支点；绕挡风玻璃法线（≈glTF +Z 偏上 20–25°）左右摆：司机 0→+68°、副驾 0→+60°，周期 1.2–1.6 Hz（可参考 `T.Shake`/雨量强度）；不动时回到 0°。若不想改 GLB：至少做玻璃雨痕 shader + 用 `MOD_Wipers` 整件小角度摆动（观感一般，不推荐）。
  - 雨痕/雨滴层：挡风玻璃洞口约 x ±1.093、y 2.484…3.172、z 2.652…3.10（gasket）；建议雨痕透明面片四角 glTF (±1.09, 2.52, 2.70) → (±1.09, 3.14, 3.04)。**第一人称雨刷/雨痕与镜位细节请 `mirror-realism` 以最终实机为准**；本文件只给素材几何证据。
- 若采用 Scania 外观：其挡风玻璃自带黑边与雨刷几何（外饰组，第一人称隐藏）→ 不影响自建内饰雨刷；但第三人称看车时 Scania 的雨刷是静止的（若做外部雨刷动画需另拆）。前挡视线/驾驶室外形与自建内饰窗口不完全一致（第一人称看不到外饰，不会有穿帮；第三人称看不到内饰）。

---

## 8. 风险 / 未完成项（不假装完成）

**已实测完成**
- ✅ 候选许可/作者/面数/大小 API 核实；CC-BY 4.0；下载门槛（401/登录）留档。
- ✅ 下载件 raw 导入+结构/面数/贴图/bbox 检查；Scania 内饰专项结论（低模→只做外观）。
- ✅ Plan B 三挂车：建模/贴图/导出/实测（tris、字节、bbox、根节点、轮节点、贴图≤1024）+ Cycles 预览（单车+合体）。
- ✅ prepared：**Shacman（藏蓝涂装/去字标/拆 4 轮/鞍座对齐/落地/贴图≤1024）+ Scania + 三 CC-BY 挂车** 规整 + `contract_*.json` + 预览；Shacman 可选合并性能版 `shacman_tractor_merged.glb`（98→9 节点）。
- ✅ 眼位/雨刷/镜位几何测量与建议（只读渲染对照）；§0.1 交付清单与集成线契约。

**已由 truck-visual / lead 接手（不在本线范围）**
- `truck-visual`（task-6）已 claim P0：`TrailerRoot` +136cm、三挂车组切换（用 `variants/`）；P1 按新建 `truck/tractor_shacman` 组接入 Shacman 4 轮表（hub 见 §4.5/§7.4），旧 `truck/tractor` 留后备；第一人称继续 `cab_interior` 并隐藏外饰。实机/性能/bench 结果以他们与 lead 为准（本文件不宣称已过 UE 验收）。

**未完成 / 风险（明确列出）**
- ⚠️ **未改 public / 未改 UE 源码 / 未 commit**（按要求）；导入、轮表、TrailerRoot、眼点/镜位/雨刷代码均为 dev 侧。
- ⚠️ **Shacman**：4 轮 + 97 mesh 组件/24 材质（未合并版 98 节点；merged 版 9 节点但 body 仍 24 材质段）→ draw call 偏高，P1 需 bench；若过不了线，可换 `shacman_tractor_merged.glb` 或再按材质合批（可进一步降材质数：把少见材质并入近似色，0.5 人日）。模型原为无贴图（纯材质+clearcoat），观感不及 Scania 照片级；比例偏敦实（高 3.57m、长 5.50m、轮径 1.23m）。**4 车头涂装变体未做**（当前 4 款共用同一藏蓝外观，仅 UI/性能/名称区分——与旧版共用 tractor.glb 的做法一致）；如需 4 套涂装/门贴需另做（~0.5 人日）。残留：前保险杠中文车牌（陕A 临牌样式）未换、原厂圆标被山海徽标覆盖、前脸小铭牌未清、`X6000`/`SHACMAN` 字标几何已删（如仍见请反馈）。未做第三人称/挂接/后视镜实拍验证（truck-visual 做）。
- ⚠️ **Scania**：轮未拆/4×2 轮表未改；SCANIA/R440/车牌 AD DD 911 未去标；白车与深蓝内饰不协调；内饰低模（结论：只做外观）。本轮未采用 → 采用需 ~1 人日。
- ⚠️ **CC-BY 三挂车**：轮子烘焙在网格 → 静态轮（未拆轮）；未换标/未统一山海涂装；box 素模；reefer 24 材质/184k tris；flatbed 2 轴无栏栅。若采用需 0.5–1 人日拆轮+复测。
- ⚠️ **Plan B 三挂车**：尚未 UE 实机验证帧率/挂接/后视镜视野；`TrailerRoot` Z（已确认修）与可见性（M4 截图未见挂车）需实机验证；变体材质 26–31 个（沿用原 trailer.glb 的材质粒度，未合并）→ draw call 与原 trailer 相当。
- ⚠️ 眼点/镜位/雨刷为几何+离线渲染建议，最终以 `mirror-realism`/集成线实机调参为准；`cab_interior` 的 `MOD_Wipers` 仍是静态单 mesh（拆两臂+摆动未做）。
- ⚠️ 现 `tractor.glb` 的 `cab_decal` 1440×560 > 1024（旧资产，未改）；新涂装建议 ≤1024。
- ⚠️ Volvo FH12 未下载（API 已核实）；不建议再追（重/内饰同类风险）。

**估算（供 lead 排期）**
- 组合 A（Shacman 外观 + 自建内饰 + Plan B 三挂车）：集成线 4 轮表 + 导入切换 + `TrailerRoot` + 实机验证 ≈ 0.5 人日；4 车头涂装 +0.5 人日（可选）。
- 组合 B（现自建 + Plan B 三挂车）：≈ 0.5 人日（仅挂车）。
- 组合 C（Scania + CC-BY reefer/flatbed）：拆轮/轮表/去标配色/实测 1–1.5 人日。
- CC-BY 三挂车拆轮：0.5–1 人日。

---

## 9. 署名 / 许可（必须随成品/README/CREDITS 保留）

**CC BY 4.0**（https://creativecommons.org/licenses/by/4.0/；作者署名 + 注明改动 + 不暗示背书）
- “shacman x6000 Highpoly” by **mormphy** — https://sketchfab.com/models/86b9646fe142444fa259bd4594018f7b — CC BY 4.0. Modified: re-oriented (raw +X→+Z) & scaled to metric (saddle 1.36 m), re-pivoted, wheels split into WHEEL_steer_L/R + WHEEL_drive_L/R, navy body paint, added SHANHAI door decals (project-original 1024×400) & front badge (project-original `badge_front`), removed original SHACMAN/X6000 wordmark geometry. `prepared/shacman_tractor.glb`（+ 可选 merged 版）。
- “Scania Truck+Interior” by **r34maxpro** — https://sketchfab.com/3d-models/scania-truckinterior-61fb8e301ea34f92a0b7e8bfc38ed7b4 — CC BY 4.0. Modified: uniformly scaled to 1.36 m saddle height, re-pivoted to ground/center line, main atlas downscaled 2048→1024 & re-encoded, packed as `scania_tractor.glb`. （仅当采用 prepared Scania 时）
- “Semi Trailer” by **NoblecatSoft** — https://sketchfab.com/models/f507a422e9344e76934c5fbf06eb81d7 — CC BY 4.0. Modified: yawed 180°, scaled to 13.6 m, re-pivoted to kingpin, re-encoded (`trailer_reefer.glb`).
- “Flatbed Trailer” by **Arsen Ismailov** — https://sketchfab.com/models/76998b4d82604bb7996768835dcaa276 — CC BY 4.0. Modified: scaled to 13.6 m, re-pivoted (`trailer_flatbed.glb`).
- “Truck Trailer FREE” by **NLM** — https://sketchfab.com/models/575958a53e3d4e9f8bcfb1ee2cef67bf — CC BY 4.0. Modified: scaled to 13.6 m, decimated (collapse 0.14; 637,301→89,180 tris), re-pivoted, re-encoded (`trailer_box.glb`).
- 未采用的候选（仅检索记录）：VOLVO-FH12- Intercooler by Alien1974555（CC BY 4.0）；Container Trailer by Dead_Pixels（CC BY 4.0）。
- 商标：SHACMAN / X6000（原厂字标几何已从 prepared Shacman 删除，仅剩极细铭牌/中文车牌待清）、SCANIA / R440 / NOBLECAT / Thermo King / HAMMOTH 等为各自权利人商标；本轮非商业原型保留并署名，**商业发行前换标或取得许可**。
- 贴图来源：Shacman prepared 的 2 张贴图均为项目原创/现成（`shacman_door_decal` 1024×400 新绘；`badge_front` 768×256 沿用项目 `tools/blender/truck-exterior/tex/`）；CC-BY 挂车与 Scania 的贴图为原作者资产（降采样/重编码）。

**项目原创 / CC0（Plan B）**
- Plan B 三挂车几何与涂装：基于项目原创 `public/models/truck/trailer.glb`（`tools/blender/truck-exterior/`，项目原创）派生；新涂装/字标 `artifacts/m5_assets/textures/*` 由 `tools/blender/m5_truck/make_m5_textures.py` 原创绘制（字体为 Windows 系统字体光栅化，不嵌入字体文件）。
- 木地板：Poly Haven **`brown_planks_03`** by **Rob Tuytel**, CC0 1.0 — https://polyhaven.com/a/brown_planks_03（经项目 `tools/blender/architecture/textures/1024/plank_base.jpg` 再调色 + 法线）。
- 预览用 HDRI：`belfast_sunset_puresky_1k.hdr`（Poly Haven CC0，仅预览，不进 GLB）；沥青贴图同项目既有 CC0 素材。
- 现 `tractor.glb` / `cab_interior.glb` / `trailer.glb`：项目原创（ambientCG CC0 材质：Metal009/Rubber004/Leather037/Leather030/Fabric036/Carpet016/Asphalt033 等，详见各自 MANIFEST/REPORT）。

---

## 10. 复现命令与文件索引

```powershell
$b  = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
$py = 'C:\Program Files\Blender Foundation\Blender 4.5\4.5\python\bin\python.exe'
# 0) Pillow 到 artifacts/m5_assets/_pylibs（仅本机；不入库）
& $py -m pip install --target artifacts/m5_assets/_pylibs pillow
# 1) 读 GLB 统计（raw / prepared / variants）
& $py tools/blender/m5_truck/inspect_glb.py artifacts/m5_assets/prepared/*.glb
# 2) Plan B 贴图 + 三挂车 + 预览
& $py tools/blender/m5_truck/make_m5_textures.py
& $b -b --factory-startup -P tools/blender/m5_truck/build_m5_trailers.py -- --only box,reefer,flatbed
& $b -b --factory-startup -P tools/blender/m5_truck/render_m5_previews.py
# 3) CC-BY 规整 + 预览（Scania / 三挂车 / Shacman）
& $b -b --factory-startup -P tools/blender/m5_truck/prep_m5_assets.py -- --only scania,reefer,flatbed,box
& $b -b --factory-startup -P tools/blender/m5_truck/prep_shacman.py
& $b -b --factory-startup -P tools/blender/m5_truck/merge_shacman.py      # 可选性能版
& $b -b --factory-startup -P tools/blender/m5_truck/render_prepared_previews.py
# 4) 驾驶室眼位对照（只读） / raw 预览 / 联络表
& $b -b --factory-startup -P tools/blender/m5_truck/render_cab_eyecheck.py
& $b -b --factory-startup -P tools/blender/m5_truck/render_raw_previews.py -- --glb artifacts/m5_assets/raw/scania/source/scania_r440.glb --out artifacts/m5_assets/previews/raw_scania_fl.png
& $py tools/blender/m5_truck/make_sheets.py
```

**脚本**（`tools/blender/m5_truck/`）
- `inspect_glb.py` — GLB 解析：tris/节点/bbox/贴图尺寸/材质/扩展（纯 Python）
- `make_m5_textures.py` — Plan B 新涂装/字标/木地板（Pillow）；Plan B 贴图 → `artifacts/m5_assets/textures/`
- `build_m5_trailers.py` — 现 trailer.glb → box/reefer/flatbed 三变体；`render_m5_previews.py` — Plan B 预览（Cycles CPU）
- `prep_m5_assets.py` + `glb_tex_patch.py` — Scania/三挂车 raw → prepared（规整/减面/贴图≤1024）
- `prep_shacman.py` — Shacman → `shacman_tractor.glb`（去字标/藏蓝涂装/门贴/徽标/拆 4 轮/落地/贴图≤1024）；`merge_shacman.py` — 可选合并性能版
- `render_prepared_previews.py` / `render_raw_previews.py` — prepared（Scania/Shacman/三挂车/合体）与 raw 预览；`render_cab_eyecheck.py` — 现 `cab_interior` 三眼位对照；`make_sheets.py` — 联络表拼图

**产物**（`artifacts/m5_assets/`，不入库）
- `raw/`：`scania-truckinterior.zip`、`scania/source/scania_r440.glb`、`semi_trailer.glb`、`flatbed_trailer.glb`、`truck_trailer_free.glb`、`shacman_x6000_highpoly.glb`
- `variants/`：`trailer_box.glb`、`trailer_reefer.glb`、`trailer_flatbed.glb`（Plan B，P0 定稿）
- `prepared/`：**`shacman_tractor.glb`**、`shacman_tractor_merged.glb`（可选）、`scania_tractor.glb`、`trailer_box.glb`、`trailer_reefer.glb`、`trailer_flatbed.glb`、`contract_*.json`（含 `contract_shacman.json`）、`README.md`
- `textures/`：`livery_box_side.jpg`、`livery_reefer_side.jpg`、`rear_brand_box.png`、`rear_brand_reefer.png`、`flatbed_headboard.png`、`flatbed_side_decal.png`、`wood_deck.jpg`、`wood_deck_normal.jpg`、**`shacman_door_decal.png`**
- `research/`：候选搜索 JSON、详情、缩略图、raw/prepared/variants 核对文本、Shacman 对象/踏面探测
- `previews/`：
  - Plan B 合体：`box_combo.png`、`reefer_combo.png`、`flatbed_combo.png`；单车：`box_front/rear`、`reefer_front/rear`、`flatbed_front/rear/side`
  - **Shacman（推荐外观）**：`prep_shacman_fl.png`、`prep_shacman_rl.png`、`prep_shacman_side.png`、`prep_combo_shacman_box.png`、`prep_combo_shacman_flatbed.png`、`prep_combo_shacman_reefer.png`
  - Scania / CC-BY：`prep_scania_fl/rl/side/interior.png`、`prep_reefer_fl/rl.png`、`prep_flatbed_fl/rl.png`、`prep_box_fl/rl.png`、`prep_combo_reefer/flatbed/box.png`、`prep_combo_flatbed_rl.png`
  - raw 核实：`raw_scania_fl/side/rear.png`、`raw_scania_interior_a/b.png`、`raw_semi_trailer_fl/other.png`、`raw_flatbed_trailer_fl/other.png`、`raw_truck_trailer_free_fl/other.png`、`raw_shacman_fl.png`
  - 驾驶室眼位：`cabcheck_A_authored.png`、`cabcheck_B_m5wip.png`、`cabcheck_C_m4.png`
  - 联络表：`sheet_planB_trailers.png`、`sheet_cab_interior_compare.png`、`sheet_candidates_sketchfab.png`、`sheet_prepared_ccby.png`、`sheet_shacman_choice.png`
  - 候选缩略图：`research/thumbs/*.jpg`（13 张）

**给 lead / 集成线的最终决策点**
1. 推荐 **组合 A**：`prepared/shacman_tractor.glb`（已定稿 sha `6aa4ccc3…`）作 `truck/tractor_shacman` + `cab_interior.glb` + `variants/` 三挂车；`truck-visual` 已按 4 轮表接入。若 P1 bench 组件偏多，换 `shacman_tractor_merged.glb`（9 节点，同名轮节点/同 hub）。
2. 保底 **组合 B**：若 Shacman 实机有问题，保留现 `tractor.glb` + `cab_interior.glb` + `variants/` 三挂车（P0 已到）。
3. 4 车头涂装变体（藏蓝共用 → 4 色/4 门贴）与雨刷拆分/眼点(58,172,276) 为后续增强项，未做，勿写成已完成。
