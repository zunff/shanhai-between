# 更新日志 / Changelog — M4

> **项目**：《山海之间 · 中国公路模拟》 / *Shanhai Between: China Trucking*（暂定英文名）｜ Windows PC · Unreal Engine 5.9 原生版
> **当前条目**：M4「连续世界重构」——**0.9.0 原型版（非商业原型，未发布、暂不售卖；No-Go 未达可上架）** ｜ 版本号：**0.9.0**（`DefaultGame.ini ProjectVersion=0.9.0`）
> **事实基线**：`main` @ `5f4b4ac`（代码/内容定稿）+ r26 打包（`pkg-dev.log`/`pkg-ship.log`）+ 本轮 release docs patch（2026-12-22 06:05 HKT；三城/走廊/19 地标/玩法/bench/r26 打包/校验/冒烟 均已完成）
> **口径**：只有已进入源码/仓库、并有实跑或审计证据的内容才写「已完成」。三城/走廊/19 地标/玩法/bench/截图/r26 打包与校验均已定稿。**当前为 No-Go（0.9.0 非商业原型，未达可上架；暂不售卖）**。
> **旧版**：M3 及以前（0.9.0 RC，山海城 / 山路 / 高速 / 海岸 / 运河 + Web 原型）完整历史见 git tag **`legacy-shanhai-r25`**（`95d1ac3`）与 [`docs/legacy/CHANGELOG.md`](legacy/CHANGELOG.md)。

---

### 2026-12-22 反馈优化轮（未打包；r26 包仍对应旧版）

- **中国地图**：主菜单换为 Natural Earth 公有领域数据烘焙的全国公路网（省界、河流、海岸线、三城节点、G65/G85 示意线路）+ 川渝陕区域放大图；点击地图城市/标签可选中并进入。图源/投影/限制见 [`FEEDBACK_OPTIMIZATION.md`](FEEDBACK_OPTIMIZATION.md) §1；G65/G85 为游戏路线示意，不是实测线形。
- **第一人称**：眼点前移 18 cm / 抬高 14 cm（保持左舵 +58 cm）；默认 FOV 86°、俯仰 −3.5°，F4 显示=实际；碰撞震动降低约 80%；后视镜改为贴屏两侧、避开 HUD 的小幅 4:3 实时镜面；新增 `-ShanhaiScript=cockpit` 截 3 张第一人称。
- **街景**：`BuildCityDepth` 增加第二排 CC0 楼、天际线、成组灌木/花境、小吃亭/垃圾桶，并以占地圆和地标视廊保护防压路压河；河带改 8 m 分段填岸/水面/堤岸（消除白洞）；移除整窗发光块；人行道加铺装缝、雨水篦子、路口盲道；行道树按组同树种。扫描茶铺 `S4_MarketHouse`（山海茶铺，13.15 MB / 210,572 tris）由既有 5 件 Megascans + 4 件扫描小道具拼装并导入（`docs/FAB_SCANS.md`、`public/models/scanned/SOURCES.md`）。
- **验证**：`wc-chongqing-feedback.log` / `wc-xian-feedback.log` / `wc-chengdu-feedback.log` 三城均 `PASS (XL-A)`；`feedback-round2-world.log` 15 图并走廊 PASS；`feedback-cockpit-final.log` 3 图；截图归档 `docs/screenshots/165–177`。**r27 Dev 包已打**（`artifacts/package_r27_dev`，55 文件 / 2,547.0 MiB，品牌 2/2 OK，根启动器 `-ShanhaiScript=cockpit` 冒烟 3 图且 `s4Registered=1`，`pkg-r27-dev-smoke.log`）。**未做**：r27 Shipping、bench 重测、16:9 物料、人工 QA；当前仍为 0.9.0 非商业原型（No-Go）。

## M4 — 连续世界重构（**0.9.0 原型版** · 2026-12-22）

**主题**：推倒 M3 的「场景切换式」山海城，重做为一个 **truck-only 的同一无缝连续 World**——重庆、西安、成都三城 + 渝陕（G65）、成渝（G85）两条城际走廊；同步重做地标复刻 SOP、玩法 v4（动态运单市场 / 每日挑战 / 多停靠 / 探索·mastery·23 成就 / 经营）与全新存档 v4。旧内容不迁移，归档到 `legacy-shanhai-r25`。

**最终状态（06:05 HKT）**：三城 XL-A 全部 `PASS (XL-A)`（路网/街区/楼数/塔/停靠/地标落位均达标，0 缺件）；两走廊扩容 `PASS (full corridor)`（渝陕 17.04 km / 成渝 16.38 km，`5f4b4ac`）；**19/19 地标条 lead 看图 PASS**（22 张 compare）；玩法 4 脚本 `RESULT: ALL PASS`；`docs/screenshots` **51 张**（114–164）；bench city 全过门槛、highway 扩容后复测（`wc-bench-highway-final.log`，17.04 km 布局）3 档 × 2 轮全过门槛；**r26 Dev/Shipping 打包 + `verify_brand`（各 2/2 OK）+ 新包冒烟均已通过**（Dev 55 文件/2,523.9 MiB；Shipping 39 文件/2,312.2 MiB；源 `5f4b4ac`+docs `091e718`）。**仍未完成（非阻断/发布前）**：16:9 商店物料、人工 QA、安装器/签名/法务、普通 Win10 干净机。README 已同步终版（`5b714e1`，05:55 HKT）。**仍为 0.9.0 非商业原型，No-Go（未达可上架；暂不售卖）**。

### ⚠️ 不兼容变更 / 移除

- **旧世界整体下线**：`4bf9f01` truck-only 连续世界——删除船 / 运河（`ShanhaiCanal.cpp`、船与运河资产/工具/UE 资产）、旧山海城（`ShanhaiCity.cpp`）、旧山路 / 高速 / 海岸 / 高速旧场景与旧菜单、旧自动脚本（`shots`/`cockpit`/`highway`/`weather`/`coast`/`city`/`cargo`/`cruise` 等）；`EShanhaiMode` 只剩 `Truck`。旧 M3 代码/内容完整留在 tag `legacy-shanhai-r25`（`95d1ac3`）。
- **去 Web 原型**：移除 Three.js r187 + TypeScript + Vite 版本的源码/依赖/脚本/构建产物（`6250f0d`、`9a79445`）。
- **存档 v4 不迁移**：旧 `version < 4` 存档（v1/v2/v3）自动归档为 `shanhai_career_legacy_v{1|2|3}.json` 后弃用，以全新 v4 新档开始（`¥17,156` 起步）；旧档不崩溃、不覆盖原文件；损坏档 `→ .corrupt`；合法 v4 `.bak` 可恢复。旧 `artifacts/ue/orig-save/` 原档保留不动。
- **旧 24 单 / 运河成就下线**：`canal_tea` 合同、`RouteCanal`、`canal_clean` 成就随运河移除；旧 23 单保留为 `LegacyContracts()` 仅作数据回归；旧 11 成就保留 + 新增 12 = **23 成就**。
- **旧 M3 发布文档归档**：`docs/STORE_PAGE.md`、`CHANGELOG.md`、`QA_CHECKLIST.md`、`RELEASE_CHECKLIST.md`、`RELEASE_MATERIALS.md`、`ROADMAP_V2.md`、`PERF_*`、`DESIGN_M3_CARGO.md`、`FONT_PLAN.md`、`CONTENT_PLAN.md` 等 13 份 M3 文档移入 `docs/legacy/`；旧截图 01–113 移除，新截图从 `docs/screenshots/114-…` 起。

### 连续世界与三城（最终）

- **同一 World 连续世界**（`0221732`、`0ec9444`、`e4911b2`、`4bf9f01`）：`ShanhaiWorld.*` + `ShanhaiWorldGen.cpp` 通用生成器 + 三城配方 `ShanhaiCityRecipe_{Chongqing,Xian,Chengdu}.inl` + `ShanhaiCorridors.inl`；单条 `TruckRoute` 由「A 城干道 + 城际走廊 + B 城入口干道」拼接，按 `Truck.S` 预建/卸载 zone（320 m 预建 / 离开 130 m 卸载），同一 `/Engine/Maps/Entry`，**无 LoadMap、无传送、无加载屏**；主菜单城市选择（重庆 / 西安 / 成都 / 两条城际线路 / 每日挑战 / 继续 / 车库 / 设置）。
- **三城 XL-A 最终实测（同一二进制 05:06/05:18 + 最终 inl；0 Fatal/Ensure/Save failed）**：

| 城市 | 路网 | 街区 | 建筑 | 塔 | 地标 | 停靠点 | 证据 |
|---|---|---|---|---|---|---|---|
| **重庆** | **23.27 km** | **8** | **616 栋**（246 扫描 + 370 mint） | 121 | 6（placed 6/6） | **35**（9 旧 + 26 新） | `cc-chongqing2.log`、`wc-chongqing-v3.log` 均 `PASS (XL-A)`（另 `cc-chongqing.log` 首跑 PENDING 仅因地标未导入） |
| **西安** | **24.77 km** | **8** | **556 栋**（147 扫描） | 98 | 5 城内（placed 5/5）+ 临潼兵马俑 | **32**（8 旧 + 24 新；`xa_linTong` 为走廊宿主） | `cx-xian2.log`、`cx-xian3.log` 均 `PASS (XL-A)`；最终源码 = 大雁塔 −62 版 `924f2b0`（revert `c1ed1e2`），与 `cx-xian3` 一致；`d577d0f` 冻结说明 |
| **成都** | **26.89 km** | **8** | **642 栋**（197 扫描） | 130 | 8（placed 8/8） | **32**（10 旧 + 22 新） | `cc-chengdu-final.log`、`cc-chengdu-final2.log` 均 `PASS (XL-A)` |

  - 每城 3 独有机制（数据/文案已入配方与特色单）：重庆 山城坡道 / 两江夜景急送 / 火锅生鲜冷链；西安 古城墙环线 / 文物易碎专运 / 文旅夜游线；成都 川西平原绿道环线 / 川味美食专送 / 熊猫文旅线。`docs/CITY_{CHONGQING,XIAN,CHENGDU}_M4.md` 记录路线/街区/地标/停靠/验收。
  - **走廊（`5f4b4ac`；`docs/CORRIDOR_M4.md`）**：渝陕 G65 **17.04 km**（17,043.5 m / 299 控制点 / 3 区；3 服务区：渝北/华蓥山/临潼；华蓥山隧道 260 m；嘉陵江特大桥 280 m；2 龙门架；临潼兵马俑地标位 S=13700 Lat=24；3 停靠）与成渝 G85 **16.38 km**（16,382.6 m / 287 控制点 / 3 区；2 服务区：大足/内江；缙云山隧道 260 m；沱江特大桥 280 m；2 龙门架；2 停靠）均 `PASS (full corridor)`；journey 合成 52,628.4 m / 17 zones。注：仍为 15–25 km「压缩连续走廊」（大回环/蛇形展线），成渝 minR≈97 m、渝陕 127 m；空域/高程/写实里程非测绘复刻。
  - 规模目标（`MULTICITY_MASTER_PLAN.md` §2 最终口径）：每城 ≥20 km、≥6 街区、250–650 栋、25–40 停靠点、地标 6/5/8；test 目标当前按 500–650 栋（重庆/成都）与 250–650（西安）执行。

### 地标复刻 SOP — **19/19 PASS**

- **SOP**（用户 2026-12-22 指定）：参考图（≥1–2，hero ≥3）→ 选扫描件/CC0 → `_plan.md` → Blender 拼装（贴图 ≤1024²、米制、底 z=0、+Y）→ `_review.md` 逐项 PASS/FAIL（FAIL 重做）→ `_compare.png` → README。审计 [`docs/landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md)（lead 看图才计 PASS）。
- **最终：19/19 条 lead 看图 PASS，22 张 compare**（重庆 6、西安 8 含 `xa_muslim_street`/`xa_terracotta`/`xa_drum_tower` 别名与独立卡、成都 8）：
  - **重庆 6/6**：洪崖洞、来福士/朝天门（R1 lead FAIL → R2 暖橙夜景 PASS）、解放碑、李子坝、长江索道/东水门大桥、盘龙/黄桷湾立交。
  - **西安 5/5**：大雁塔（R1 FAIL → R2 PASS）、城墙/永宁门（compare 重排修正）、钟楼+鼓楼（R1 FAIL → R2 PASS；2 GLB + 别名）、回民街（R2 `7c640d4`：夜景近景重做；36×98×12.28 m、385,282 tris/29.6 MB）、兵马俑/临潼（R2 `d985ac4`：坑内密集军阵，118 尊 = Fab Pixol3d 立俑 1 尊原模 + Fab 跪射俑 2 + 115 mint 陶土重着色；51.1 MB / 382,591 tris / 116×82×18.46 m）。`xa_datangu` 未做、不在清单；`xa_terracotta` 为 `xa_bingmayong` 别名。
  - **成都 8/8**：宽窄巷子、熊猫基地、锦里/武侯祠、春熙路/太古里、天府广场/双子塔、环球中心、杜甫草堂/浣花溪、安顺廊桥（R1 `d26e2d0` 全部 lead FAIL → R2 `cdba091`/`d6ff7e8` 重做 PASS；`cd_anlan_bridge` 曾 0 meshes，因 webp 扩展 → 改 JPEG 修复）。
  - 复刻多轮：来福士/大雁塔/钟鼓楼/成都 8/回民街/兵马俑等均 2 轮+（R1 FAIL → 整改 → PASS），局限逐件记入 review/SOURCES/README 备注。
- **M4 Fab 素材（`artifacts/fab_m4/`，11 件 / 735,955,685 B ≈ 701.9 MiB，raw 不入库；台账 `FAB_SCANS.md` M4 批次）**：**确认用于最终 GLB 的 3 件**——`terracotta_warrior_pixol3d`（Pixol3d，CC-BY；兵马俑 1 尊主俑原模）、`chinese_kneeling_archer_qin_raw_scan`（JordanFry3D；兵马俑 2 尊跪射俑）、`stone_carved_lion_tingtingyang`（tingting Yang；石狮）——以各城 `SOURCES.md` 为准；**其余 8 件（Qianlong 香炉、Arched Wooden Bridge、Komainu、Bazaar Kettle/Basket/Sack、Bamboo Stick、Bamboo Plant）已下载入候选池，最终未采用/仅备选**。
- M4 新下素材另含 mint.gg CC0 池（低模，拼装材/远景）、Poly Haven CC0 PBR（灰砖/石板/瓦/木/黄土等）与旧自建套件、旧 19 件 Megascans（S1–S3 老街楼、C1 茶棚、B2 游客中心、P_* 道具）；参考图仅内部参考、不入 GLB。

### 玩法 v4（`1dce3c5`、`eb8decc`、`afa9aba`、`c0b3731`、`7f78407`、`fb0d137`、`596d0da`；设计 [`GAMEPLAY_M4_DESIGN.md`](GAMEPLAY_M4_DESIGN.md)）

- **动态运单市场**：每批 16 条动态单（城市袋 Lv1–2 6/5/5，Lv3+ 5/4/4/3；12 货类；1/2/3 站；城内 4.6–9.1 km / 走廊 18.5–21.9 km；普通/加急/特急；早/暮/夜班）；完成 1 单只补位 1 条（其余 15 条不变）；全量刷新（10 分钟 / 新的一天 / 回车库 ≥120 s）；筛选/排序/滚动/详情。
- **每日挑战**：按日期 seed 固定 3 单（全城急件 / 高值专送 / 跨城长途；+30–40%）；同日固定、跨日不同；连签/断签、每日全清奖励（¥1,200 + 300×min(streak,5)、声望 +20、XP +300）；额外奖励每天每单只发一次。
- **特色合同 15 张**：常驻可重复刷星（1–3 站、12 货类），含洪崖洞夜景急送、兵马俑·临潼专线、成渝冷链·双城直达等；三城 XL-A 停靠/距离/限时已对齐（重庆 35、西安 31 城停靠 + 走廊宿主 `xa_linTong`、成都 32；`CityPoiOrder+CityPoiS`）。
- **多停靠点**（1–3 站，E 装/卸）：取货 → 中转 → 卸货；停靠圈内且 ≤1.8 m/s 按 `E`；顺序强制、跳站/未到圈/高速按 E 无效；HUD 站点条 ①→②→③；货损/时限跨站累计；最后一站结算；多站奖励（2 站 6% / 3 站 15% 量级）；2 站/1 站兼容。
- **探索 / 城市 mastery / 23 成就**：每城探索度 = 道路 20% + 地标 35% + 停靠点 20% + 合同 25%；到访城市；铜 ≥25 / 银 ≥55 / 金 ≥80；23 成就（旧 11 + 新 12，5 组）；`canal_clean` 随运河移除。
- **经营深化**：4 款卡车（`sh_light` / `sh_mid` ¥26,000 / `sh_eco` ¥38,000 / `sh_heavy` ¥46,000）；3 城车库（山城初始、长安 ¥32,000、蓉城 ¥36,000；Lv1→3 升级 ¥12,000/¥20,000）；6 名司机（¥6,000–¥18,000，可派城市/走廊，被动收入）；贷款/信用（300–850、额度、1.5%/2.0% 计息、借还）；公司 Lv1–10、声望 0–1000、品牌/公司名；结算页新行。
- **存档 v4**：`version=4`，探索/成就/车库/司机/贷款/市场刷新等新字段；旧 v1/v2/v3 归档 `shanhai_career_legacy_v{1,2,3}.json` 不迁移；损坏档 → `.corrupt`；v4 `.bak` 可恢复；原档 SHA-256 `72ABABD9…` 不动。
- **UI**：货运市场（市场/每日/特色 tabs）、探索城市名片 + 成就页、车库经营页（3 城车库/4 车/6 司机/财务/公司）、多停靠 HUD、结算新行；1440×900 基准。

### 截图 / 验证 / 工具

- **截图 `docs/screenshots/`：51 张 1440×900（114–164）**——114–128 连续世界/菜单/旅程（world-v4 重拍）；129–139 跨城/新地标/夜景；140–149 玩法 UI（市场 3 / 多停靠 3 / 探索成就 2 / 车库 2）；150–164 三城 XL-A 实机（重庆 5 / 西安 5 / 成都 5）。
- **bench**（干净机 i3-14100F / 16 GB / RTX 3050 / Windows Server 2022 26H2；1440×900 窗口、25 s × 2 repeats、warm-up 4.5 s）：
  - **city**（`wc-bench-clean.log`，05:21–05:28）：3 档 × run1/run2 全过门槛——High 99.3/96.2 avg、60.6/50.3 1% low、14.35/15.68 ms p99；Medium 106.2/105.8、60.9/67.6、13.85/13.13；Low 133.7/128.3、59.2/69.3、11.58/11.86。
  - **highway**（`wc-bench-highway-final.log`，05:45–05:48；走廊扩容后 17.04 km 渝陕走廊布局、最终二进制、单进程）：3 档 × run1/run2 全过门槛——High **114.1/106.3** avg、**99.8/55.3** 1% low、**9.77/14.28** ms p99；Medium **110.0/115.0**、**44.0/71.2**、**16.78/12.26**；Low **137.9/140.8**、**66.2/57.4**、**11.64/12.30**。
  - 旧 `wc-bench-clean.log` 的 highway 数据为扩容前布局（run1 又受外部并发污染无效），不再计入终版、仅历史参考。门槛：High avg≥60 / 1% low≥30 / p99≤40 ms；Med≥90；Low≥120。
- **导入**：21 个 landmark 组（含别名）已导入 `unreal/Content/Shanhai/landmark/` 并合并进 `imported_assets.json` / `ShanhaiAssets.generated.inl`；三城首跑 `placed` 3/6、3/8 已在最终二进制补齐为 6/6、5/5、8/8（missing=0）。
- 自检脚本：`world` / `chongqing` / `xian` / `chengdu` / `corridor`、`market` / `explore` / `career` / `multistop`、`bench`（`-ShanhaiBenchScene/-Preset/-Repeats/-SampleSeconds`）；`tools/win/verify_brand.ps1` 沿用。
- 资产台账：`docs/FAB_SCANS.md` M4 批次（11 件，3 件最终采用 / 8 件候选未采用）；`docs/ASSET_SOURCES.md` 顶部 M4 概览（旧 M3 段落保留为历史）；`docs/ASSET_CANDIDATES_M4.md`。

### 测试结果（截至 2026-12-22 06:05 HKT）

| 脚本 / 项 | 证据 | 结果 |
|---|---|---|
| `market` | `artifacts/ue/gc-market5.log`（04:04，39 s） | ✅ `RESULT: ALL PASS`，43 PASS / 0 FAIL，0 critical |
| `explore` | `artifacts/ue/gc-explore3.log`（04:11，72 s） | ✅ `RESULT: ALL PASS`，47 PASS / 0 FAIL，0 critical |
| `career` | `artifacts/ue/gc-career3.log`（04:13，104 s） | ✅ `RESULT: ALL PASS`，50 PASS / 0 FAIL，0 critical |
| `multistop` | `artifacts/ue/gc-multistop5.log`（04:05，61 s） | ✅ `RESULT: ALL PASS`，22 PASS / 0 FAIL，0 critical |
| 重庆 XL-A | `cc-chongqing2.log`（04:41）、`wc-chongqing-v3.log`（05:13） | ✅ `PASS (XL-A)`：23.27 km / 8 区 / 616 栋 / 121 塔 / 6 地标（6/6）/ 35 停靠 / 8 zones；0 critical |
| 西安 XL-A | `cx-xian2.log`（04:58）、`cx-xian3.log`（05:13） | ✅ `PASS (XL-A)`：24.77 km / 8 区 / 556 栋 / 98 塔 / 5 地标（5/5，另兵马俑在走廊）/ 32 停靠 / 8 zones；0 critical |
| 成都 XL-A | `cc-chengdu-final.log`（04:51）、`cc-chengdu-final2.log`（05:13） | ✅ `PASS (XL-A)`：26.89 km / 8 区 / 642 栋 / 130 塔 / 8 地标（8/8）/ 32 停靠 / 8 zones；0 critical |
| `world` 连续世界 | `wc-world-v4.log`（05:08） | ✅ 15 张（114–128），0 critical；screenshots 114–128 / 129–139 已重拍 |
| `corridor` 扩容 | `cb-world.log`（05:37，渝陕）、`cb-corridor.log`（05:34，成渝） | ✅ `PASS (full corridor)`：渝陕 17.04 km / 8 features（3 服务区/1 隧道 260 m/1 大桥 280 m/2 龙门架/1 地标）/ 3 停靠；成渝 16.38 km / 6 features（2 服务区/1 隧道 260 m/1 大桥 280 m/2 龙门架）/ 2 停靠；0 critical |
| `bench` | `wc-bench-clean.log`（05:21–05:28，city）+ `wc-bench-highway-final.log`（05:45–05:48，走廊扩容后 highway） | ✅ city 3 档 × run1/run2 + highway（17.04 km 布局）3 档 × run1/run2 全过门槛；旧扩容前 highway 数据不再计入 |
| Dev/Shipping 打包 + `verify_brand` + 新包实跑 | `pkg-dev.log`（05:51:10–05:54:46）、`pkg-ship.log`（05:55:10–05:59:09）、`verify-dev.log`/`verify-ship.log`、包内冒烟 | ✅ **Dev** 55 文件 / 2,646,506,088 B = 2,523.9 MiB（Engine 27 + Shanhai 19 + Licenses 5 + 根 4；启动器 ~298 KB + 游戏体 352 MB；3 分 36 秒）；**Shipping** 39 文件 / 2,424,494,856 B = 2,312.2 MiB（Engine 11 + Shanhai 19 + Licenses 5 + 根 4；启动器 + `Shanhai-Win64-Shipping.exe` 179.7 MB；3 分 59 秒）；`verify_brand` 两包各 **OK（2/2 exe，版本 0.9.0、图标 9 帧与 `app.ico` 逐字节一致）**；冒烟：Dev 根启动器 `chongqing` → `PASS (XL-A)`（616 栋…，14 图）/ Shipping 根启动器 `world` → 15 图（含抵西安），0 critical，产物已清；两包 `Licenses\Fonts` 5 文件、`Content\Fonts` 8 文件、`NOTICES.txt` 11,971 B 含 OFL |
| 截图 | `docs/screenshots/` 114–164 | ✅ **51 张** 1440×900（≥40 达标）；16:9 商店图未制作 |

### 已知问题 / 未完成（如实）

- **走廊**：扩容已落库并 `PASS (full corridor)`（渝陕 17.04 km / 成渝 16.38 km，`5f4b4ac`）；已知局限：成渝 minR≈97 m（未达 120 m 目标，渝陕 127 m 达标）、无高程（z=0 平路）、大回环/蛇形展线为压缩示意、桥/隧段行道树未屏蔽；临潼兵马俑在走廊服务区旁——`136-corridor-lintong-terracotta.png`（`ue-wc-corridor-07`，S0−12 机位）只见高速/松林、**兵马俑未入画**（外景见 `world` 12，馆体被树挡一角；坑内军阵见 previews/compare）；走廊 14 张 `ue-wc-corridor-01..14` / 15 张 world 终拍在 `artifacts/ue/`；114–128 已定稿为扩容后 `cb-world` 终拍（05:35–05:37），136=`ue-wc-corridor-07-cor_lintong_terracotta`、137=`ue-wc-corridor-11-cor_chengyu_bridge`。
- **发布工程（r26 已通过）**：Dev 55 文件 / 2,523.9 MiB、Shipping 39 文件 / 2,312.2 MiB（源 `5f4b4ac`+docs `091e718`；`pkg-dev.log`/`pkg-ship.log`）；`verify_brand` 两包 OK（2/2 exe）；新包冒烟 Dev `chongqing` PASS / Shipping `world` 15 图；两包 `Licenses\Fonts` 5 / `Content\Fonts` 8 / `NOTICES.txt` 11,971 B 含 OFL；已清 `artifacts/`、`Saved/`、`Engine/Saved/` 后计文件。**仍未做（非本轮）**：安装器、代码签名、普通 Win10 干净机验证、法律复核；无联机/英文 UI/手柄。工具注意：`package.ps1` 在 Windows PowerShell 5.1 下需 UTF-8 BOM 才能解析，本次打包时临时加 BOM、入库已恢复（或在发布说明注明）。
- **玩法/体验**：三城独有机制（坡道物理/时段/货损等）仅有数据/文案/特色单，未做独立脚本验收；真实键鼠人工 QA 未做；多停靠进行中左上角卡片仍显示旧 `DropStopId` 的「剩余 km」（HUD 多站条独立显示下一站，不影响判定）；大雁塔（`xa_dayanta`）街景机位受左上 HUD 遮挡（round-3 +62 实验已 revert，未重拍，记为已知问题）。
- **文档**：README 已同步 M4 终版（`5b714e1`，05:55 HKT：三城 XL-A / 17.04+16.38 km 走廊 / 19-19 地标 / 4 玩法 PASS / bench 6-6 / r26 包与冒烟 / 如实 No-Go）；`CITY_*_M4.md` 以各城最终文档为准；所有占位已清零（r26 打包/校验/冒烟与 bench 均已填入真实值）。
- **旧版 M3**：0.9.0 RC 曾产出 Dev/Shipping 包，随 M4 重构全部废弃/清理；旧内容只在 tag `legacy-shanhai-r25`。

### M3 简史（一行）

**M3.x / 0.9.0 RC**：山海城、山路、高速、海岸、四类卡车场景 + 6 合同、水乡运河支线、AI 车流 v1、货物完好度、新手引导与设置、OFL 字体与首次 Shipping 候选包；完整记录见 tag **`legacy-shanhai-r25`**（`95d1ac3`）与 [`docs/legacy/CHANGELOG.md`](legacy/CHANGELOG.md)。

---

## 版本号说明

- **M4 = 0.9.0 原型版**（`DefaultGame.ini ProjectVersion=0.9.0`）；**不是 1.0 正式发售**。`0.9.0` 需与主菜单页脚、`STORE_PAGE.md`、`RELEASE_MATERIALS.md`、`verify_brand.ps1 -Version`、打包 exe 资源一致；`CHANGELOG` 条目日期以最终发布 commit 为准。
- 1.0 正式版与商业发行须在 M4 收尾（走廊/打包/复测）、法务复核、商店物料与用户同意可售卖之后另行立项。
