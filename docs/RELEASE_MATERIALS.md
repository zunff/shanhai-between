# M4 发布物料清单 / Release Materials

> **项目**：《山海之间 · 中国公路模拟》（英文名暂定 *Shanhai Between: China Trucking*）｜ M4「连续世界重构」｜ Windows PC · Unreal Engine 5.9
> **事实基线**：`main` @ `33f01b8`（2026-12-22 03:50 HKT；M4 进行中，后续以新 commit 为准）
> **状态**：**非商业原型 / 试玩阶段，未发售、暂不售卖**。本清单是**内部盘点 + 待做清单**，不是对外 Press Kit 成品。
> **配套**：[`STORE_PAGE.md`](STORE_PAGE.md)、[`CHANGELOG.md`](CHANGELOG.md)、[`QA_CHECKLIST.md`](QA_CHECKLIST.md)、[`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md)、[`landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md)
> **旧版**：M3 发布物料已归档 [`docs/legacy/RELEASE_MATERIALS.md`](legacy/RELEASE_MATERIALS.md)（tag `legacy-shanhai-r25`）。

---

## 0. 一页总览（截至 2026-12-22 03:50 HKT）

| 物料 | 状态 | 现有 / 待做 |
|---|---|---|
| README（M4） | 🟡 已有初版 | [`README.md`](../README.md) 已重写为 M4 连续世界 + 地标复刻 + 实机图；仍为约 02:30 快照，终版需同步 XL-A/新地标/新截图；`〔FINAL〕` |
| 实机截图 1440×900 | 🟡 15 张已入库 | `docs/screenshots/114–128`（world P1 原型）；终版 129+ 待拍/定号；`〔FINAL: 数量〕` |
| 玩法 UI 截图（1440×900） | 🟡 18 张已拍待定号 | `artifacts/ue/ue-gc-*.png`：market 5 / explore 4 / career 4 / multistop 5（multiple 轮次覆盖）；待 lead 选图/编号入 `docs/screenshots/`（建议 140+） |
| 地标对比图 `_compare.png` | 🟡 19 张已交 | 重庆 6、西安 5（含回民街 `2ac9b9d` 已提交、待 lead 审；钟鼓楼 2 张）、成都 8（第 1 轮旧版待重做）；`〔FINAL: compare/PASS 数〕` |
| 地标 GLB + previews + manifest/SOURCES | 🟡 进行中 | 重庆 6/6、西安 6 组（回民街 `2ac9b9d` 已交 GLB 待审；兵马俑未交）、成都 8（第 2 轮重做中）；`〔FINAL〕` |
| 地标参考图 / plan / review | 🟡 进行中 | 每件 `docs/landmark_refs/<city>/`；lead 审计 PASS 9/19；成都 8 review 待第 2 轮更新；回民街 review 已提交待审；兵马俑拼装中 |
| 应用图标（`.ico` + 16–256 px） | ✅ 已有 | `unreal/art_src/app_icon/app.ico`（148,000 B）+ `app_16/20/24/32/40/48/64/128/256.png` + `preview_sheet.png`；打包后由 `verify_brand.ps1` 校验 |
| Logo / 字标 / 胶囊 / Key Art | ⬜ 待做 | 暂无商店用 Logo、胶囊图（Steam 460×215 等）、16:9 Key Art、页眉横幅 |
| 16:9 商店截图（1920×1080） | ⬜ 待做 | 现有实机为 1440×900（16:10）；需重拍 16:9，`〔FINAL: 数量〕` |
| 预告片 / GIF / 短视频 | ⬜ **暂无** | 待脚本/录制/剪辑（见 §7） |
| Press Kit（Fact Sheet / Credits / 联系方式） | ⬜ 待做 | 本文 §6 为 Fact Sheet 底稿；联系人/邮箱 `〔FINAL〕` |
| 硬件 / bench 数据 | ⬜ 待测 | M4 bench 6 组合未跑；`〔FINAL: 机器配置 + 6 行数据〕` |
| 版本 / 定价 / 发售日 | ⬜ 待定 | `〔FINAL: 0.9.0 或 1.0.0〕`；`〔FINAL: 定价；原型阶段不售卖〕`；`〔FINAL: 发售日〕` |
| 法务 / Credits / 许可 | 🟡 台账已有 | `ASSET_SOURCES.md`、`FAB_SCANS.md`、各城 `SOURCES.md`；CC-BY 署名、真实建筑/商标复核、EULA/隐私政策待商业发行前完成 |

---

## 1. 品牌素材（Brand）

### 1.1 已有

| 物料 | 位置 | 说明 |
|---|---|---|
| 应用图标 | `unreal/art_src/app_icon/app.ico`（148,000 B，含 16–256 px 多尺寸）+ `app_{16,20,24,32,40,48,64,128,256}.png`、`preview_sheet.png` | 已有「山海之间」图标资源；打包脚本会写入 exe 并回读校验（`tools/win/verify_brand.ps1`） |
| 品牌名 / 产品行 | 工程：`ProjectDisplayedTitle="山海之间 · 中国公路模拟"`；`ProjectName="Shanhai Between"`；`CompanyName="Shanhai Workshop"`；版权 `© 2026 Shanhai Workshop` | 英文名暂定 *Shanhai Between: China Trucking*；`〔FINAL: 英文名/公司/版权行〕` |
| 主视觉基调 | 参考 `STORE_PAGE.md` §1.3 与现有实机图：山城夜景暖橙 + 古都砖红/灰绿 + 蓉城青绿；卡车与地标 | 未做统一 Key Art |
| 字体 | Noto Sans SC（OFL 1.1）、霞鹜文楷 LXGW WenKai（OFL 1.1）；运行时与包内已含 | 商店图/物料可用同款或另行授权字体 |

### 1.2 待做（商店 / 发行用）

| 物料 | 规格建议 | 状态 / 依赖 | 负责人 |
|---|---|---|---|
| Logo（横版 + 方版 + 单色） | 矢量 SVG/PNG 透明底；中英文组合 | ⬜ 待设计；需先定英文名 | 美术·物料 |
| 字标 / 标题字 | 「山海之间」书法/宋体风格 + 英文副标 | ⬜ 待设计 | 美术·物料 |
| 胶囊图 Capsule | 平台常见尺寸（如 Steam 460×215、616×353、1232×706 等，`〔FINAL: 平台与尺寸〕`） | ⬜ 待做 | 美术·物料 |
| Key Art / 页眉主视觉 | 1920×1080 / 3840×2160；三城地标 + 卡车 + 路线氛围 | ⬜ 待做（可用实机 + 地标预览合成） | 美术·物料 |
| 16:9 商店截图 | 1920×1080，≥5–8 张；无 HUD 或轻 HUD；含三城、走廊、市场/探索/经营、地标 | ⬜ 待终版实跑重拍/裁切 | lead + 美术 |
| 商店短/长描述、特性列表 | 见 `STORE_PAGE.md` §1.2–§2 | 🟡 草案已有；`〔FINAL〕` 待替换 | lead |
| 社媒头像 / 横幅 / 帖子模板 | 1:1、16:9、9:16 | ⬜ 待做 | 美术·物料 |
| 预告片 / 30s 短片 / GIF | 见 §7 | ⬜ 暂无 | lead + 美术 |
| Press Kit 包（zip） | Fact Sheet + Logo + 截图 + 地标对比 + 更新日志 + Credits + 联系人 | ⬜ 待汇总（本文为底稿） | lead |

---

## 2. 截图（`docs/screenshots/`）

### 2.1 已入库：114–128（15 张，1440×900，world P1 原型）

| 编号 | 文件 | 内容 |
|---|---|---|
| 114 | `114-world-menu-chongqing.png` | 主菜单 · 城市选择（重庆夜景） |
| 115 | `115-world-menu-xian.png` | 主菜单 · 西安选中 |
| 116 | `116-world-menu-routes.png` | 主菜单 · 城际线路 |
| 117 | `117-world-chongqing-jiefangbei.png` | 重庆 · 解放碑 |
| 118 | `118-world-chongqing-hongyadong.png` | 重庆 · 洪崖洞 |
| 119 | `119-world-xian-yongningmen.png` | 西安 · 永宁门 |
| 120 | `120-world-xian-dayanta.png` | 西安 · 大雁塔 |
| 121 | `121-world-chengdu-kuanzhai.png` | 成都 · 宽窄巷子 |
| 122 | `122-world-chengdu-chunxi.png` | 成都 · 春熙路 |
| 123 | `123-world-corridor-bridge.png` | 渝陕走廊 · 嘉陵江特大桥 |
| 124 | `124-world-corridor-tunnel.png` | 渝陕走廊 · 隧道 |
| 125 | `125-world-corridor-lintong.png` | 渝陕走廊 · 临潼 |
| 126 | `126-world-journey-leaving-chongqing.png` | 连续旅程 · 离开重庆 |
| 127 | `127-world-journey-on-corridor.png` | 连续旅程 · 走廊上 |
| 128 | `128-world-journey-xian-arrival.png` | 连续旅程 · 抵达西安 |

- 来源：`-ShanhaiScript=world` P1 实跑（`artifacts/ue/wc-world2.log`，03:13；15 张，0 Fatal/Assertion/Ensure/Save failed）；1440×900。
- **注意**：均为 P1 原型（旧 1.2–1.8 km 城市、旧地标占位/缺件状态）；**不能当作 M4 终版商店图**。

### 2.2 已拍待定号：玩法 UI（18 张，`artifacts/ue/ue-gc-*.png`）

| 脚本 | 文件（`artifacts/ue/`） | 张数 | 最新证据 |
|---|---|---|---|
| market | `ue-gc-market-01-list.png`、`02-daily.png`、`03-featured.png`、`04-filter-chengdu.png`、`05-daily-progress.png` | 5 | `gc-market4.log`（03:38）ALL PASS |
| explore | `ue-gc-explore-01-citycards.png`、`02-achievements.png`、`03-achievements-scrolled.png`、`04-citycards-chengdu.png` | 4 | `gc-explore2.log`（03:18）ALL PASS |
| career | `ue-gc-career-01-garageops.png`、`02-garage-xian-trucks.png`、`03-garage-chengdu-drivers.png`、`04-finance.png` | 4 | `gc-career2.log`（03:24）ALL PASS |
| multistop | `ue-gc-multistop-01-stop1-ready.png`、`02-stop1-done.png`、`03-stop2-ready.png`、`04-stop3-ready.png`、`05-result.png` | 5 | `gc-multistop4.log`（03:47）ALL PASS（截图 03:46–47 覆盖） |

- 待 lead 选图/统一编号进 `docs/screenshots/`（设计文档建议 **140–** 起）；`〔FINAL: 最终编号/张数〕`。

### 2.3 待补：终版 / 商店截图

| 类别 | 建议编号或规格 | 内容 | 状态 |
|---|---|---|---|
| XL-A 三城实拍 | `129–〔FINAL〕` | 重庆 8 街区/6 地标（含盘龙/索道/李子坝落位后）、西安 8 街区/城墙/钟鼓楼/回民街/大雁塔、成都 8 街区/8 地标 | 🟡 重庆/成都 XL-A 首跑已出 `artifacts/ue/` 实拍（`ue-wc-chongqing-*` 11 张 03:46–47；成都首跑 03:49 截图待查），**均含地标缺件**（placed 3/6、3/8），待导入/校准后重拍 |
| 双走廊 | 同上 | 渝陕/成渝全段：服务区、隧道、大桥、龙门架、临潼兵马俑 | ⬜ 待全段 |
| 玩法/UI | 140–`〔FINAL〕` | 市场 3 tabs/筛选、每日完成、城市名片、成就滚动、车库 3 城/财务、多停靠 HUD/结算 | 🟡 18 张已拍待定号 |
| 地标实机 | 同上 | 三城地标落位后的实拍（非 Blender 预览） | 🟡 部分（117–122、新重庆） |
| 16:9 商店版 | 1920×1080 | 无水印、无开发 HUD 或轻 HUD；含标题安全区 | ⬜ 待重拍/裁切，`〔FINAL: 数量〕` |
| 目标 | — | M4 新增 **≥40 张** 1440×900（`MULTICITY_MASTER_PLAN.md` §2）；`〔FINAL: 新增/总数〕` | ⬜ 当前 114–128 共 15 张 |

> 截图入 `docs/screenshots/` 的编号由 **lead 统一分配**；agent 只出 `artifacts/ue/` 自检图（AGENTS §3）。终版需把 `artifacts/` 的玩法截图移入并去掉旧 P1 图或明确标注。

---

## 3. 地标对比图与参考图（`docs/landmark_refs/`）

**规则**：每件地标必须有参考图（`*_ref*.jpg/png`，hero ≥3 张，含全景/近景/夜景）+ `SOURCES.md` 来源/作者/许可 + `*_plan.md` + GLB/previews/manifest + `*_review.md`（lead 看图 PASS）+ `*_compare.png`（左参考右复刻，带标题/来源/标注）+ README 收录。**没 PASS 的不进 README**。

**当前（03:50 HKT）**：19 张 `*_compare.png` 已交；**lead 审计 PASS 9/19 个地标条目**（重庆 6/6 + 西安 3 项：大雁塔、城墙、钟鼓楼）；回民街 `2ac9b9d` 已提交（`xa_huiminjie.glb` + review 自评 PASS + `xa_huiminjie_compare.png`，**待 lead 看图审计**）；兵马俑拼装中；成都 8 张 compare 仍为第 1 轮旧版（lead 全部 FAIL，第 2 轮重做中）。

| 城市 | `_compare.png`（当前 19 张） | PASS 状态 |
|---|---|---|
| 重庆（6） | `cq_hongyadong_compare.png`、`cq_raffles_compare.png`、`cq_jiefangbei_compare.png`、`cq_liziba_compare.png`、`cq_cablecar_bridge_compare.png`、`cq_panlong_interchange_compare.png` | ✅ 6/6 PASS，已进 README |
| 西安（5） | `xa_giant_pagoda_compare.png`、`xa_citywall_compare.png`、`xa_bell_drum_tower_compare.png`、`xa_drum_tower_compare.png`、`xa_huiminjie_compare.png`（`2ac9b9d` 已提交，待 lead 审） | ✅ 大雁塔/城墙/钟鼓楼（3 项 PASS，已进 README）；🟡 回民街待审；❌ 兵马俑未交（`xa_terracotta_compare.png` 不在库） |
| 成都（8） | `cd_kuanzhai_compare.png`、`cd_panda_compare.png`、`cd_anlan_bridge_compare.png`、`cd_jinli_compare.png`、`cd_chunxi_compare.png`、`cd_tianfu_compare.png`、`cd_dufu_compare.png`、`cd_global_center_compare.png` | ❌ 第 1 轮 8/8 FAIL；第 2 轮重做中（compare/review 未更新；不以旧图计 PASS） |

- 参考图与来源：各城 `docs/landmark_refs/<city>/SOURCES.md`；**仅内部造型参考，不写入 GLB、不随游戏分发**（部分带水印图仅内部参考）。`〔FINAL: 最终 PASS 数 / 19；compare 张数以 PASS 后实际为准〕`
- 对比图清单最终会同步进 README「地标复刻：参考图 vs 复刻」。

---

## 4. 地标 GLB 清单（`public/models/landmarks/<city>/`）

> 以各城 `manifest.json` 为准（当前文件大小取 03:47 工作区；成都在第 2 轮重做中会变）。规格：米制、底 z=0、正面 +Y、贴图 ≤1024²、单件 ≤80 MB（已交付均 ≤28.6 MB）。别名由 `ShanhaiWorld.cpp::LandmarkAliases()` 解析。

### 4.1 重庆（6 件，SOP 6/6 PASS）

| 文件 | 地标 | 大小（当前） | 世界 slug / 别名 |
|---|---|---|---|
| `cq_hongyadong.glb` | 洪崖洞（吊脚楼夜景群） | 26.3 MB / 422,610 tris | `cq_hongyadong` |
| `cq_raffles.glb` | 来福士 / 朝天门 | 6.9 MB / 133,952 tris | `cq_chaotianmen` ≈ `cq_raffles` |
| `cq_jiefangbei.glb` | 解放碑 / 观音桥商圈 | 11.1 MB / 166,003 tris | `cq_jiefangbei` |
| `cq_liziba.glb` | 李子坝轻轨穿楼 | 8.7 MB / 160,054 tris | `cq_liziba` |
| `cq_cablecar_bridge.glb` | 长江索道 / 东水门大桥 | 2.7 MB / 41,504 tris | `cq_suodao` ≈ `cq_cablecar` |
| `cq_panlong_interchange.glb` | 盘龙 / 黄桷湾立交 | 15.2 MB / 334,519 tris | `cq_panlong` ≈ `cq_huangjuewan` |

### 4.2 西安（6 组条目；已交 5 组 GLB，兵马俑未交）

| 文件 | 地标 | 大小（当前） | 状态 / 世界 slug |
|---|---|---|---|
| `xa_giant_pagoda.glb`（别名 `xa_dayanta.glb`） | 大雁塔 | 7.2 MB / 65,958 tris | ✅ PASS；`xa_dayanta` ≈ `xa_giant_pagoda` |
| `xa_citywall.glb`（别名 `xa_yongningmen.glb`） | 城墙 / 永宁门 | 7.1 MB / 92,474 tris | ✅ PASS；`xa_yongningmen` ≈ `xa_citywall` |
| `xa_bell_drum_tower.glb`（别名 `xa_zhonglou.glb`） | 钟楼 | 8.5 MB / 101,238 tris | ✅ PASS（第 2 轮）；`xa_zhonglou` |
| `xa_drum_tower.glb`（别名 `xa_gulou.glb`） | 鼓楼 | 9.1 MB / 113,326 tris | ✅ PASS（第 2 轮）；`xa_gulou` |
| `xa_huiminjie.glb`（别名 `xa_muslim_street.glb`） | 回民街夜市 | 24.8 MB | 🟡 `2ac9b9d` 已提交 GLB + 3 预览 + review 自评 PASS + compare，**待 lead 看图审计**；`xa_huiminjie` |
| `xa_bingmayong.glb`（计划） | 兵马俑（临潼，渝陕走廊） | — | ⬜ 拼装中；Fab 陶俑/跪射俑已就绪；`xa_bingmayong` ≈ `xa_terracotta` |

### 4.3 成都（8 件；第 1 轮 FAIL，第 2 轮重做中）

`cd_kuanzhai.glb`（宽窄巷子，25.7 MB 工作区）、`cd_panda.glb`（熊猫基地，25.2 MB）、`cd_anlan_bridge.glb`（安顺廊桥，19.5 MB）、`cd_jinli.glb`（锦里/武侯祠，28.6 MB）、`cd_chunxi.glb`（春熙路/太古里，21.3 MB）、`cd_tianfu.glb`（天府广场/双子塔，16.1 MB）、`cd_dufu.glb`（杜甫草堂/浣花溪，18.8 MB）、`cd_global_center.glb`（环球中心，12.8 MB）。
- 世界 slug：`cd_kuanzhai`、`cd_panda`、`cd_anshun`≈`cd_anlan`、`cd_jinli`、`cd_chunxi`、`cd_tianfu`、`cd_caotang`≈`cd_dufu`、`cd_global`≈`cd_global_center`。
- 状态：❌ 第 1 轮 8/8 lead FAIL；第 2 轮重做中（03:45 工作区全部 8 个 GLB/preview 在更新）；**不得列为已 PASS**。
- previews：各城 `public/models/landmarks/<city>/previews/*_{front,f34,night}.png`（成都另有 `_closeup`）；当前共 65 张 preview PNG。

### 4.4 导入状态（重要）

- `unreal/scripts/imported_assets.json`（02:52）目前仅 **7 个 landmark 组**（`cq_hongyadong`、`cq_jiefangbei`、`cq_raffles`、`xa_giant_pagoda`、`cd_kuanzhai`、`cd_jinli`、`cd_panda`）；`wc-import-landmark4.log` 03:29、`wc-import-landmark5.log` 03:52 仍在进行/收尾（已见 `cq_cablecar_bridge` 导入完成）；**其余导入未完成**。
- 重庆 XL-A 首跑（`cc-chongqing.log` 03:47）：`landmarks=6 (GLB placed=3 missing=3, need 6)` → `PENDING`（gaps: landmarks=TODO）；成都 XL-A 首跑（`cc-chengdu.log` 03:49）：`landmarks=8 (GLB placed=3 missing=5, need 8)` → `PENDING`（gaps: landmarks=TODO）。**不得宣称「全地标已导入/落位」**。

---

## 5. 素材来源 / Credits 底稿（Press 用）

| 类别 | 来源 | 许可 / 署名要求 | 在 M4 的用途 |
|---|---|---|---|
| Megascans 扫描件（旧 19 件） | `artifacts/fab/`（Quixel / Fab）→ `public/models/scanned/`（S1–S3、B1/B2/C1/C2、P_*） | Fab Standard License（Free；非生成式 AI）；不得单独转售/再分发原始素材 | 三城 `old` 老街扫描楼、宽窄茶棚、熊猫基地游客中心、回民街/钟鼓楼/城墙街景道具 |
| Fab M4 新下 11 件 | `artifacts/fab_m4/`（约 701.9 MiB，raw 不入库） | Terracotta Warrior · **Pixol3d**（CC-BY）；Qianlong Incense Burner · **artfletch**（CC-BY）；Stone Carved Lion · **tingting Yang**、Bamboo Plant · **ProjectDot**、Chinese Kneeling Archer · **JordanFry3D**（Fab 免费 / Standard Personal）；其余 Megascans（Fab Standard，Free） | 兵马俑、回民街、钟鼓楼/祠庙、成都第 2 轮（实际采用以各城 `SOURCES.md` 为准；截至 03:47 仅西安 SOURCES 登记 2 件） |
| mint.gg | `artifacts/m4_pool/mint*` + 旧 `public/models/{vehicles,city_assets,people}/` | **CC0 1.0**（模型页标注）；可商用、无需署名（仍登记出处） | 街楼/塔楼、行人、车辆、地标拼装（庭院/牌坊/佛寺/廊桥/熊猫/竹林等低模拼装材与远景） |
| Poly Haven | `artifacts/m4_pool/ph/`、`assets/external/textures`、`assets/cc0_used/` | **CC0 1.0** | 砖/石/木/瓦/沥青/草地/水面等真实 PBR 贴图；Blender 预览 HDRI（仅预览） |
| 旧自建套件 | `public/models/architecture/kit/`（ARCH_*）、`bridges/`、`logistics/`、`truck/`、`vegetation/` 等 | 项目原创 | 塔刹、石狮、灯笼、栏杆、斗拱、台阶、货车、植被等；M4 地标复用 ARCH_Pagoda_Finial/ARCH_StoneLion/ARCH_Lantern_Red 等 |
| 字体 | Noto Sans SC、LXGW WenKai | **SIL OFL 1.1**（随包附 OFL 原文与 NOTICES） | 运行时 UI / 标题；商店图可用同款 |
| 程序化结构 / 招牌文字 | 各城 `tools/blender/landmarks/*.py`（Pillow + 系统字体栅格化为贴图） | 项目原创；仅文字/图形/结构件，不充当建筑体量 | 幕墙分格、桥缆/桁架、栏杆、灯带、喷泉、雕塑、匾额/店招/石碑、地面等 |
| 参考图 | `docs/landmark_refs/<city>/*_ref*` + `SOURCES.md` | 公开照片/网页图，**仅内部造型参考**；不入 GLB、不随包；部分有水印 | 造型对照与 compare 左图（内部/评审用） |
| 引擎 | Unreal Engine 5.9 | Epic Games EULA | 运行时 |
| 音效 | `tools/audio/make_audio.py`（纯 Python 合成，项目原创） | 项目原创 | 引擎/路噪/鸣笛/提示音等（沿用 M3；无音乐/电台） |

> **商业发行前**：① 落实 CC-BY 署名（Pixol3d、artfletch 等）与 Fab Standard 条款；② 复核真实建筑/城市名/商标/标识（IFS、环球中心、品牌店招等）的授权或替换；③ 参考图不得随包/随 Press Kit 分发（除非单独获授权）；④ 补 EULA/隐私政策/年龄分级；⑤ 第三方声明/Credits 汇总进 `NOTICES.txt`。

---

## 6. Press Facts（Fact Sheet 底稿 · 待 `〔FINAL〕` 定稿）

| 项 | 当前可写事实（带占位） |
|---|---|
| 游戏名 | 山海之间 · 中国公路模拟（英文名暂定 *Shanhai Between: China Trucking*） |
| 类型 | 单人 · 休闲卡车驾驶模拟 + 动态运单市场 / 每日挑战 + 多停靠装卸 + 探索收集 + 轻度联运经营 |
| 引擎 | **Unreal Engine 5.9**（原生 C++ + Slate UI） |
| 平台 | **PC · Windows 10/11 64 位**（当前仅 Windows；`〔FINAL: 平台范围〕`） |
| 模式 | **单机 · 离线**（无联机/Co-op） |
| 语言 | 简体中文界面；英文文案待定稿、英文 UI 未实装 |
| 开发 / 发行 | Shanhai Workshop `〔FINAL: 发行主体/版权行〕` |
| 版本 / 发售状态 | `〔FINAL: 0.9.0 / 1.0.0〕`；**非商业原型 · 试玩阶段，未发售、暂不售卖** |
| 定价 / 发售日 | `〔FINAL: 未定；原型阶段不售卖〕` / `〔FINAL: 未定〕` |
| 世界 | **同一无缝连续 World**：重庆、西安、成都 + 渝陕（G65）、成渝（G85）两条城际走廊；连续旅程，无传送无加载屏 |
| 每城规模（XL-A 目标） | 20–30 km 路网 / 6–8 街区 / 250–400 栋建筑 / 8–10 地标 / 25–40 停靠点；`〔FINAL: 每城实测 km / 街区 / 建筑 / 停靠点；走廊 km〕` |
| 地标数 | **19 组地标条目**（重庆 6、西安 5（钟鼓楼 1 组 2 GLB、含临潼兵马俑）、成都 8）；`〔FINAL: 已 PASS / 已导入数〕`（03:47：PASS 9/19；GLB 已交 19/20 个、兵马俑未交） |
| 地标复刻 SOP | 真实参考图 → 扫描件/CC0 选材 → 规划 → Blender 拼装 → 逐项验收（FAIL 重做）→ 参考 vs 复刻对比图 → README |
| 运单 | 16 条动态单 / 3 条每日挑战（日期 seed）/ 15 张特色合同；12 货类；1–3 站多停靠；三星/货损/时限 |
| 成就 / 探索 | 23 成就；每城四维探索度 0–100%；城市 mastery 铜/银/金；3 城到访 |
| 经营 | 4 款卡车 / 3 城车库（可购可升级）/ 6 名司机 / 贷款与信用 / 公司 Lv.1–10 / 声望 0–1000 / 品牌 |
| 每城 3 独有机制 | 重庆：山城坡道、两江夜景急送、火锅生鲜冷链；西安：古城墙环线、文物易碎专运、文旅夜游线；成都：川西平原绿道环线、川味美食专送、熊猫文旅线 |
| 存档 | 全新 v4；旧 v1/v2/v3 自动归档 `shanhai_career_legacy_v3.json` 不迁移、不崩 |
| 输入 | 键盘 + 鼠标（WASD/方向键、`E` 装卸、`F` 巡航、`C` 视角、`H` 鸣笛、`Esc` 暂停等）；无手柄/方向盘 |
| 画面 / 性能 | 1440×900 设计基准；目标 1080p；`〔FINAL: bench 6 组合结果；机器配置；系统需求〕` |
| 素材许可 | Megascans（Fab Standard）、mint.gg CC0、Poly Haven CC0、CC-BY（Pixol3d、artfletch）、项目自建/OFL 字体；详见 `ASSET_SOURCES.md` / `FAB_SCANS.md` / 各城 `SOURCES.md` |
| 真实地标提示 | 真实城市名与真实地标仅用于原型；商业发行前需复核图像/建筑/商标；参考图不入 GLB、不随包 |
| 联系方式 / 社媒 | `〔FINAL: 联系人/邮箱/链接〕` |

---

## 7. 预告片 / 视频（暂无 → 待做）

- **现状**：**暂无预告片、无 GIF/短视频、无实机录制成片**。仅有 15 张 P1 实机截图 + 18 张玩法 UI 实拍 + 19 张地标对比图 + Blender 预览图。
- **建议 60–90 s 预告片节拍（待拍）**：
  1. 0–5 s：黑底 →「山海之间」字标 + 卡车引擎/鸣笛声；重庆夜景/洪崖洞灯光；
  2. 5–20 s：重庆——解放碑 → 李子坝 → 盘龙立交 → 长江/东水门；山城坡道；
  3. 20–35 s：渝陕走廊——大桥、隧道、服务区、临潼兵马俑；路牌指向西安；
  4. 35–50 s：西安——永宁门城墙、钟鼓楼、回民街夜市、大雁塔；
  5. 50–65 s：成都——宽窄巷子、熊猫基地、锦里、安顺廊桥、春熙路/太古里、环球中心；
  6. 65–80 s：玩法蒙太奇——市场选单、每日挑战、多停靠 E 装/卸、探索/成就、车库经营；
  7. 80–90 s：logo + 「非商业原型 · 暂不售卖 / `〔FINAL: 发售信息〕`」。
- **待做**：录制工具/脚本（`-ShanhaiScript=world` 等 + 录屏）、BGM/音效授权或原创、剪辑、字幕（中/英）、封面图、竖版短视频 1–2 条。
- **依赖**：终版 XL-A / 全地标 / 16:9 实拍完成之后，才有可用的最终画面。

---

## 8. 待做清单（按优先级）

| 优先级 | 物料 | 依赖 | 负责人 |
|---|---|---|---|
| P0 | 终版实机截图 ≥40 张（1440×900，129+）+ 玩法 18 张定号入 `docs/screenshots/` | XL-A/地标/导入收口 + 终版 world 脚本 | lead + world-core + gameplay-core |
| P0 | README 终版（进度/实机图/19 地标对比/数字） | 地标 19/19 PASS + 终版实跑 | lead |
| P0 | 地标对比图终版（19/19 PASS 后重做/补齐）；`SOP_STATUS.md` 终版 | 成都第 2 轮 + 回民街审图 + 兵马俑 | landmark agents + lead |
| P1 | 16:9 商店截图（1920×1080）+ Key Art/页眉 | 终版实拍 | 美术·物料 + lead |
| P1 | Logo / 字标 / 胶囊图 | 英文名定稿 + 品牌设计 | 美术·物料 |
| P1 | M4 bench 数据表 + 测试机配置；系统需求定稿 | bench 6/6 | lead |
| P1 | `STORE_PAGE` / `CHANGELOG` / `RELEASE_*` 的 `〔FINAL〕` 全部替换 | 全部验收与发布决定 | lead |
| P2 | 预告片 60–90 s + GIF/短视频 | 终版画面 + 录制/剪辑 | lead + 美术 |
| P2 | Press Kit zip（Fact Sheet/Logo/截图/对比图/Credits/联系） | 以上齐备 | lead |
| P2 | 法务/Credits：CC-BY 署名、Fab Standard、真实建筑/商标、EULA/隐私 | 商业发行前 | 发布负责人 + 法务 |

---

## 9. 口径红线（物料/对外文案）

- **不得**出现：「已上架」「已商业发行」「可购买 / 立即购买 / 售价 ¥…」「全地标已导入」「XL-A 已达标 / 已完成」「M4 bench 6/6 已过」「已支持联机」「已支持手柄 / 英文 / 主机」。
- **必须**保留：**非商业原型 · 试玩阶段 · 暂不售卖**；定价/发售日 `〔FINAL〕`；真实地标/参考图仅内部原型、商业发行前复核；CC-BY 署名（若分发）。
- 不得宣传已删/未做内容：船 / 运河 / 枫桥号 / 旧山海城 / 山路 / 海岸 / 多地貌 / 联机 / 多语言 / 创意工坊。
- 所有数字以最终 `[World][Assert]`、`bench` CSV、GLB `manifest.json`、`SOP_STATUS.md` 为准；本文 `〔FINAL:…〕` 由 lead 替换后再对外。
