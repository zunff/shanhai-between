# M4 发布物料清单 / Release Materials

> **项目**：《山海之间 · 中国公路模拟》（英文名暂定 *Shanhai Between: China Trucking*）｜ M4「连续世界重构」｜ **0.9.0 原型版**｜ Windows PC · Unreal Engine 5.9
> **事实基线**：`main` @ `5f4b4ac`（代码/内容定稿）+ r26 打包（`pkg-dev.log`/`pkg-ship.log`）+ 本轮 release docs patch（2026-12-22 06:05 HKT；三城 XL-A + 19/19 地标 + 玩法 v4 + 两走廊扩容 + highway 终版 bench + r26 打包/校验/冒烟 均已完成）
> **状态**：**非商业原型 / 试玩阶段，未发售、暂不售卖（No-Go，未达可上架）**。本清单是**内部盘点 + 待做清单**，不是对外 Press Kit 成品；r26 打包/校验/冒烟数据已定稿（Dev 55 文件/2,523.9 MiB；Shipping 39 文件/2,312.2 MiB；`verify_brand` 各 2/2 OK）。
> **配套**：[`STORE_PAGE.md`](STORE_PAGE.md)、[`CHANGELOG.md`](CHANGELOG.md)、[`QA_CHECKLIST.md`](QA_CHECKLIST.md)、[`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md)、[`CORRIDOR_M4.md`](CORRIDOR_M4.md)、[`landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md)
> **旧版**：M3 发布物料已归档 [`docs/legacy/RELEASE_MATERIALS.md`](legacy/RELEASE_MATERIALS.md)（tag `legacy-shanhai-r25`）。

---

## 0. 一页总览（截至 2026-12-22 06:05 HKT）

| 物料 | 状态 | 现有 / 待做 |
|---|---|---|
| README（M4） | ✅ 终版已同步 | [`README.md`](../README.md)（`5b714e1`，05:55 HKT）：顶部进度表 + 地标章 19/19 + 实机图 + 三城/走廊/bench/r26 包/No-Go 状态 |
| 实机截图 1440×900 | ✅ **51 张已入库** | `docs/screenshots/114–164`（详见 §2）；≥40 张达标；1440×900（16:10） |
| 地图/地标对比图 `_compare.png` | ✅ **22 张** | 重庆 6、西安 8（含 `xa_muslim_street`/`xa_terracotta`/`xa_drum_tower` 别名与独立卡）、成都 8；覆盖 19/19 PASS 地标 |
| 地标 GLB + previews + manifest/SOURCES | ✅ 19/19 | 26 个 GLB 文件（20 个唯一模型 + 6 个别名；含 1 组钟鼓楼 2 件、兵马俑 1 件）；74 张 previews；三城 manifest/SOURCES 终版 |
| 地标参考图 / plan / review | ✅ 19/19 | 每件 `docs/landmark_refs/<city>/`：`*_ref*` + SOURCES + `_plan.md` + `_review.md` PASS + `_compare.png`；`SOP_STATUS.md` 05:24 = 19/19 |
| 应用图标（`.ico` + 16–256 px） | ✅ 已有 | `unreal/art_src/app_icon/app.ico`（148,000 B）+ `app_16…256.png` + `preview_sheet.png`；打包后 `verify_brand.ps1` 校验（r26 待跑） |
| Logo / 字标 / 胶囊 / Key Art | ⬜ 待做 | 暂无商店用 Logo、胶囊图（Steam 460×215 等）、16:9 Key Art、页眉横幅 |
| 16:9 商店截图（1920×1080） | ⬜ **未制作** | 现有 51 张为 1440×900（16:10）；商店用 16:9 需重拍/裁切 |
| 预告片 / GIF / 短视频 | ⬜ **暂无** | 待录制/剪辑（见 §7）；仅有截图 + Blender 预览 |
| Press Kit（Fact Sheet / Credits / 联系方式） | ⬜ 待做 | 本文 §6 为 Fact Sheet 终稿底稿；联系人/邮箱**未定**（原型阶段不对外） |
| 硬件 / bench 数据 | ✅ 已实测 | city 3 档 × 2 轮（`wc-bench-clean.log`）+ highway 扩容后 3 档 × 2 轮（`wc-bench-highway-final.log`，17.04 km 布局）全过门槛（§5） |
| 版本 / 定价 / 发售日 | ✅ 版本 / ⬜ 价格日期 | **版本 0.9.0**（M4 原型版，非 1.0 正式发售）；定价**未定**（原型阶段不售卖）；发售日**未定**（原型阶段不公布） |
| 打包产物 / 体积 | ✅ 已打包 | **Dev** `artifacts\package_r26_dev\Windows`：55 文件 / 2,646,506,088 B = 2,523.9 MiB（≈2.65 GB；Engine 27 + Shanhai 19 + Licenses 5 + 根 4；3 分 36 秒）；**Shipping** `artifacts\package_r26_ship\Windows`：39 文件 / 2,424,494,856 B = 2,312.2 MiB（≈2.42 GB；Engine 11 + Shanhai 19 + Licenses 5 + 根 4；3 分 59 秒）；`verify_brand` 各 2/2 OK；冒烟 Dev `chongqing` PASS / Shipping `world` 15 图；详见 QA R-01..R-06 |
| 法务 / Credits / 许可 | 🟡 台账齐全 / 未法务复核 | `ASSET_SOURCES.md`、`FAB_SCANS.md`、各城 `SOURCES.md` 齐全；CC-BY 署名（Pixol3d）、真实建筑/商标复核、EULA/隐私政策待商业发行前完成 |

---

## 1. 品牌素材（Brand）

### 1.1 已有

| 物料 | 位置 | 说明 |
|---|---|---|
| 应用图标 | `unreal/art_src/app_icon/app.ico`（148,000 B，16–256 px 多尺寸）+ `app_{16,20,24,32,40,48,64,128,256}.png`、`preview_sheet.png` | 「山海之间」图标资源；r26 打包后写入 exe 并 `verify_brand.ps1` 回读 |
| 品牌名 / 产品行 | `ProjectDisplayedTitle="山海之间 · 中国公路模拟"`；`ProjectName="Shanhai Between"`；`CompanyName="Shanhai Workshop"`；版权 `© 2026 Shanhai Workshop` | 英文名暂定 *Shanhai Between: China Trucking* |
| 版本 | **0.9.0**（`unreal/Config/DefaultGame.ini ProjectVersion=0.9.0`） | M4 原型版；不是 1.0 正式发售 |
| 主视觉基调 | 参考 `STORE_PAGE.md` §1.3 与 51 张实机图：山城夜景暖橙 + 古都砖红/灰绿 + 蓉城青绿；卡车与地标 | 未做统一 Key Art |
| 字体 | Noto Sans SC（OFL 1.1）、霞鹜文楷 LXGW WenKai（OFL 1.1）；运行时与包内已含 | 商店图/物料可用同款或另行授权字体 |

### 1.2 待做（商店 / 发行用）

| 物料 | 规格建议 | 状态 / 依赖 | 负责人 |
|---|---|---|---|
| Logo（横版 + 方版 + 单色） | 矢量 SVG/PNG 透明底；中英文组合 | ⬜ 待设计；需先定英文名 | 美术·物料 |
| 字标 / 标题字 | 「山海之间」书法/宋体风格 + 英文副标 | ⬜ 待设计 | 美术·物料 |
| 胶囊图 Capsule | 平台常见尺寸（如 Steam 460×215、616×353、1232×706 等；平台/尺寸未定） | ⬜ 待做 | 美术·物料 |
| Key Art / 页眉主视觉 | 1920×1080 / 3840×2160；三城地标 + 卡车 + 路线氛围 | ⬜ 待做（可用实机 + 地标预览合成） | 美术·物料 |
| 16:9 商店截图 | 1920×1080，5–8 张；含三城/走廊/市场/探索/经营/地标 | ⬜ **未制作**；待终版实拍重拍/裁切 | lead + 美术 |
| 商店短/长描述、特性列表 | 见 `STORE_PAGE.md` §1.2–§2 | ✅ 已 FINAL 化（定价/发售日除外） | lead |
| 社媒头像 / 横幅 / 帖子模板 | 1:1、16:9、9:16 | ⬜ 待做 | 美术·物料 |
| 预告片 / 30–60 s 短片 / GIF | 见 §7 | ⬜ **暂无** | lead + 美术 |
| Press Kit 包（zip） | Fact Sheet + Logo + 截图 + 地标对比 + 更新日志 + Credits + 联系人 | ⬜ 待汇总（本文为底稿） | lead |
| 联系人 / 邮箱 / 社媒 | — | **未定**（原型阶段不对外） | lead |

---

## 2. 截图（`docs/screenshots/`，**51 张 · 114–164 · 1440×900**）

> 全部实机截图，由 lead 统一编号；≥40 张达标。**16:9（1920×1080）商店截图未制作**。114–128/123–125/129–139/150–164 可能由 world-core 收尾时再刷，**总数仍 51**。

### 2.1 连续世界 / 主菜单 / 旅程（114–128，15 张；world 终版重拍：`cb-world` 05:35–05:37 走廊扩容后）

| 编号 | 文件 | 内容 |
|---|---|---|
| 114–116 | `114-world-menu-chongqing.png`、`115-world-menu-xian.png`、`116-world-menu-routes.png` | 主菜单城市选择（重庆/西安/城际线路） |
| 117–122 | `117-world-chongqing-jiefangbei.png`、`118-world-chongqing-hongyadong.png`、`119-world-xian-yongningmen.png`、`120-world-xian-dayanta.png`、`121-world-chengdu-kuanzhai.png`、`122-world-chengdu-chunxi.png` | 三城地标实机 |
| 123–125 | `123-world-corridor-bridge.png`、`124-world-corridor-tunnel.png`、`125-world-corridor-lintong.png` | 渝陕走廊（扩容后：大桥 280 m / 华蓥山隧道 260 m / 临潼服务区） |
| 126–128 | `126-world-journey-leaving-chongqing.png`、`127-world-journey-on-corridor.png`、`128-world-journey-xian-arrival.png` | 连续旅程（出城 → 走廊 → 抵西安） |

### 2.2 跨城 / 新地标 / 夜景（129–139，11 张）

| 编号 | 文件 | 内容 |
|---|---|---|
| 129–131 | `129-chongqing-libazi-monorail.png`、`130-chongqing-ciqikou-oldstreet.png`、`131-chongqing-chaotianmen-dock.png` | 重庆：李子坝 / 磁器口老街 / 朝天门码头 |
| 132 | `132-xian-zhonglou-street.png` | 西安：钟楼街景 |
| 133–135 | `133-chengdu-caotang-thatch.png`、`134-chengdu-dufu-oldstreet.png`、`135-chengdu-global-center.png` | 成都：草堂茅屋 / 杜甫老街 / 环球中心 |
| 136–137 | `136-corridor-lintong-terracotta.png`、`137-corridor-chengyu-bridge.png` | 走廊：临潼兵马俑 / 成渝大桥 |
| 138–139 | `138-chengdu-kuanzhai-alley.png`、`139-chongqing-panlong-street.png` | 成都宽窄巷 / 重庆盘龙街景 |

### 2.3 玩法 UI（140–149，10 张）

| 编号 | 文件 | 内容 |
|---|---|---|
| 140–142 | `140-freight-market-16-offers.png`、`141-market-daily-challenge.png`、`142-market-featured-contracts.png` | 货运市场 16 单 / 每日挑战 / 特色合同 |
| 143–145 | `143-multistop-stop1-done.png`、`144-multistop-stop3-ready.png`、`145-multistop-result.png` | 多停靠 ①完成 / ③就绪 / 结算 |
| 146–147 | `146-explore-city-cards-mastery.png`、`147-explore-achievements-23.png` | 城市名片 mastery / 23 成就 |
| 148–149 | `148-garage-ops-trucks-garages.png`、`149-garage-finance-loans.png` | 车库经营 / 财务贷款 |

### 2.4 三城 XL-A 实机（150–164，15 张：重庆 5 / 西安 5 / 成都 5）

| 编号 | 文件 | 内容 |
|---|---|---|
| 150–154 | `150-chongqing-jiefangbei.png`、`151-chongqing-hongyadong.png`、`152-chongqing-chaotianmen-raffles.png`、`153-chongqing-suodao-bridge.png`、`154-chongqing-panlong-interchange.png` | 重庆：解放碑 / 洪崖洞 / 来福士·朝天门 / 索道·东水门大桥 / 盘龙立交 |
| 155–159 | `155-xian-yongningmen.png`、`156-xian-zhonglou.png`、`157-xian-gulou.png`、`158-xian-huiminjie.png`、`159-xian-dayanta.png` | 西安：永宁门 / 钟楼 / 鼓楼 / 回民街 / 大雁塔 |
| 160–164 | `160-chengdu-panda-base.png`、`161-chengdu-chunxi-ifs.png`、`162-chengdu-tianfu-square.png`、`163-chengdu-jinli.png`、`164-chengdu-anshun-bridge.png` | 成都：熊猫基地 / 春熙路 IFS / 天府广场 / 锦里 / 安顺廊桥 |

### 2.5 补充：`artifacts/ue/` 中未入库的实拍（供选图）

- `ue-wc-corridor-01..14-*.png`（05:33–05:34，扩容后 corridors 14 个数据驱动机位：渝陕 8 + 成渝 6）；`ue-wc-chongqing-01..16/…`、`ue-wc-xian-*`、`ue-wc-chengdu-*`（各城巡拍）；`ue-wc-01..15-*.png`（`cb-world` 05:35–05:37 终拍，对应 `docs/screenshots/114–128`）。`artifacts/` 不入库；走廊 14 张不入 `docs/screenshots` 51 张名额。**机位/截图已定稿**：136 = `ue-wc-corridor-07-cor_lintong_terracotta`（S0−12 机位只见高速/松林——临潼地标在走廊服务区旁、此机位未入画；外景见 `world` 12 / 馆体被树挡一角；坑内军阵见 previews/compare）；137 = `ue-wc-corridor-11-cor_chengyu_bridge`。

---

## 3. 地标对比图与参考图（`docs/landmark_refs/`）

**规则**：每件地标必备参考图（`*_ref*.jpg/png`，hero ≥3 张）+ `SOURCES.md` + `*_plan.md` + GLB/previews/manifest + `*_review.md`（lead 看图 PASS）+ `*_compare.png`（左参考右复刻，带标题/来源/标注）+ README 收录。

**最终（05:24 `SOP_STATUS.md`）：19/19 条 lead 看图 PASS；22 张 `_compare.png`。**

| 城市 | `_compare.png`（22 张） | PASS 状态 |
|---|---|---|
| 重庆（6） | `cq_hongyadong_compare.png`、`cq_raffles_compare.png`、`cq_jiefangbei_compare.png`、`cq_liziba_compare.png`、`cq_cablecar_bridge_compare.png`、`cq_panlong_interchange_compare.png` | ✅ 6/6 PASS；已进 README |
| 西安（8） | `xa_giant_pagoda_compare.png`、`xa_citywall_compare.png`、`xa_bell_drum_tower_compare.png`、`xa_drum_tower_compare.png`、`xa_huiminjie_compare.png`、`xa_muslim_street_compare.png`、`xa_bingmayong_compare.png`、`xa_terracotta_compare.png` | ✅ 5/5 条目 PASS（大雁塔、城墙+永宁门、钟楼+鼓楼、回民街 R2、兵马俑 R2）；8 张含别名/独立卡；已进 README |
| 成都（8） | `cd_kuanzhai_compare.png`、`cd_panda_compare.png`、`cd_anlan_bridge_compare.png`、`cd_jinli_compare.png`、`cd_chunxi_compare.png`、`cd_tianfu_compare.png`、`cd_dufu_compare.png`、`cd_global_center_compare.png` | ✅ 8/8 PASS（R2）；已进 README |

- 多轮重做：来福士、大雁塔、钟鼓楼、城墙 compare、成都 8、回民街、兵马俑等均 2 轮+（R1 lead FAIL → 整改 → PASS），逐件记录在 review/SOURCES/README 备注；回民街/兵马俑 R2 已清 Alamy/NatGeo 水印参考（回民街 compare 左下 2 张 Alamy 参考待换 clean 图，已备注）。
- 参考图来源：`docs/landmark_refs/<city>/SOURCES.md`；**仅内部造型参考，不写入 GLB、不随游戏/Press Kit 分发**。
- 别名与清单：`xa_terracotta` = `xa_bingmayong` 别名同题；`xa_datangu` 未做、不在 19 条清单。

---

## 4. 地标 GLB 清单（`public/models/landmarks/<city>/`）

> 以各城 `manifest.json` 为准（当前文件大小取 05:38 工作区，四舍五入 0.1 MB）。规格：米制、底 z=0、正面 +Y、贴图 ≤1024²、单件 ≤80 MB（最大 `xa_bingmayong`/`xa_terracotta` 48.7 MB；成都 `cd_jinli` 30.6 MB）；previews 共 74 张；已导入 21 个 `landmark/*` 组（含别名）。

### 4.1 重庆（6 件，SOP 6/6 PASS）

| 文件 | 地标 | 当前大小 | 世界 slug / 别名 |
|---|---|---|---|
| `cq_hongyadong.glb` | 洪崖洞（吊脚楼夜景群） | 26.3 MB / 422,610 tris | `cq_hongyadong` |
| `cq_raffles.glb` | 来福士 / 朝天门 | 6.9 MB / 133,952 tris | `cq_chaotianmen` ≈ `cq_raffles` |
| `cq_jiefangbei.glb` | 解放碑 / 观音桥商圈 | 11.1 MB / 166,003 tris | `cq_jiefangbei` |
| `cq_liziba.glb` | 李子坝轻轨穿楼 | 8.7 MB / 160,054 tris | `cq_liziba` |
| `cq_cablecar_bridge.glb` | 长江索道 / 东水门大桥 | 2.7 MB / 41,504 tris | `cq_suodao` ≈ `cq_cablecar` |
| `cq_panlong_interchange.glb` | 盘龙 / 黄桷湾立交 | 15.2 MB / 334,519 tris | `cq_panlong` ≈ `cq_huangjuewan` |

### 4.2 西安（5/5 PASS；6 个唯一模型 + 别名）

| 文件 | 地标 | 当前大小 | 状态 / 世界 slug |
|---|---|---|---|
| `xa_giant_pagoda.glb`（别名 `xa_dayanta.glb`） | 大雁塔 | 7.2 MB / 65,958 tris | ✅ PASS；`xa_dayanta` ≈ `xa_giant_pagoda` |
| `xa_citywall.glb`（别名 `xa_yongningmen.glb`） | 城墙 / 永宁门 | 7.1 MB / 92,474 tris | ✅ PASS；`xa_yongningmen` |
| `xa_bell_drum_tower.glb`（别名 `xa_zhonglou.glb`） | 钟楼 | 8.5 MB / 101,238 tris | ✅ PASS（R2）；`xa_zhonglou` |
| `xa_drum_tower.glb`（别名 `xa_gulou.glb`） | 鼓楼 | 9.1 MB / 113,326 tris | ✅ PASS（R2）；`xa_gulou` |
| `xa_huiminjie.glb`（别名 `xa_muslim_street.glb`） | 回民街夜市 | 28.2 MB / 385,282 tris | ✅ PASS（R2 `7c640d4`）；`xa_huiminjie` |
| `xa_bingmayong.glb`（别名 `xa_terracotta.glb`） | 兵马俑（临潼，渝陕走廊 S=13700） | 48.7 MB / 382,591 tris / 116×82×18.46 m | ✅ PASS（R2 `d985ac4`）；`xa_bingmayong` ≈ `xa_terracotta`；走廊已落位 |

### 4.3 成都（8 件，8/8 PASS，R2）

`cd_kuanzhai.glb`（宽窄巷子，25.7 MB）、`cd_panda.glb`（熊猫基地，25.2 MB）、`cd_anlan_bridge.glb`（安顺廊桥，19.6 MB）、`cd_jinli.glb`（锦里/武侯祠，30.6 MB）、`cd_chunxi.glb`（春熙路/太古里，22.3 MB）、`cd_tianfu.glb`（天府广场/双子塔，16.1 MB）、`cd_dufu.glb`（杜甫草堂/浣花溪，20.5 MB）、`cd_global_center.glb`（环球中心，13.7 MB）。
- 世界 slug：`cd_kuanzhai`、`cd_panda`、`cd_anshun`≈`cd_anlan`、`cd_jinli`、`cd_chunxi`、`cd_tianfu`、`cd_caotang`≈`cd_dufu`、`cd_global`≈`cd_global_center`。
- 状态：✅ 8/8 PASS（R2 `cdba091` + `d6ff7e8`）；R1 `d26e2d0` 全部 lead FAIL 的记录保留在 review/SOP 审计。

### 4.4 导入状态

- `unreal/scripts/imported_assets.json`：**21 个 `landmark/*` 组**（CQ 6：cq_hongyadong / cq_jiefangbei / cq_raffles / cq_liziba / cq_cablecar_bridge / cq_panlong_interchange；CD 8：全部；XA 7：xa_bingmayong / xa_dayanta / xa_giant_pagoda / xa_gulou / xa_huiminjie / xa_yongningmen / xa_zhonglou）。
- `xa_bingmayong` R2（48.7 MB）已重导（`wc-import-bingmayong2.log` 05:29）；三城 `placed` = 6/6、5/5、8/8（missing=0）；走廊 `placed xa_bingmayong`。

---

## 5. 硬件 / bench 数据

**测试机（干净机）**：Intel Core i3-14100F（4 核）/ **16 GB** / NVIDIA GeForce RTX 3050（独显，D3D12）/ Windows Server 2022 26H2（10.0.26300.10253）。
**采集**：`city` = `wc-bench-clean.log`（05:21–05:28，仅 bench 单进程）；`highway` = `wc-bench-highway-final.log`（05:45–05:48，走廊扩容后 17.04 km 渝陕走廊布局、最终二进制、单进程）；`-ShanhaiScript=bench`；1440×900 窗口；25 s × 2 repeats；warm-up 4.5 s；固定天气 0、追尾视角；不截图不存档。
**门槛**（`MULTICITY_MASTER_PLAN.md` §2.7）：High avg≥60 / 1% low≥30 / p99≤40 ms；Medium avg≥90；Low avg≥120。

| 场景 / 档位 | run | 平均 fps | 1% low fps | p99 ms | 判定 |
|---|---|---|---|---|---|
| city / High | run1 / run2 | **99.3 / 96.2** | **60.6 / 50.3** | **14.35 / 15.68** | ✅ / ✅ |
| city / Medium | run1 / run2 | **106.2 / 105.8** | **60.9 / 67.6** | **13.85 / 13.13** | ✅ / ✅ |
| city / Low | run1 / run2 | **133.7 / 128.3** | **59.2 / 69.3** | **11.58 / 11.86** | ✅ / ✅ |
| highway / High | run1 / run2 | **114.1 / 106.3** | **99.8 / 55.3** | **9.77 / 14.28** | ✅ / ✅ |
| highway / Medium | run1 / run2 | **110.0 / 115.0** | **44.0 / 71.2** | **16.78 / 12.26** | ✅ / ✅ |
| highway / Low | run1 / run2 | **137.9 / 140.8** | **66.2 / 57.4** | **11.64 / 12.30** | ✅ / ✅ |

- **highway 终版**：走廊扩容后（渝陕 17.04 km / 成渝 16.38 km）的 17.04 km 渝陕走廊布局、最终二进制、单进程，3 档 × 2 轮全部过门槛（`wc-bench-highway-final.log`，05:45–05:48）。旧 `wc-bench-clean.log` 的 highway 数据为扩容前布局（run1 又受外部并发污染无效），**不再计入终版**，仅历史参考。
- **包体/安装空间（r26 终版）**：Dev **55 文件 / 2,646,506,088 B = 2,523.9 MiB（≈2.65 GB 十进制）**；Shipping **39 文件 / 2,424,494,856 B = 2,312.2 MiB（≈2.42 GB）**；两包均在清 `Windows\artifacts\` 与 `Windows\Shanhai\Saved\` 后计数；`verify_brand` OK（各 2/2 exe，version 0.9.0）；新包冒烟 Dev `chongqing` PASS / Shipping `world` 15 图，0 critical；运行产物已清。系统需求存储建议按 Dev 包 ≈2.6 GB + 余量。

---

## 6. Press Facts（Fact Sheet · 终稿底稿）

| 项 | 事实 |
|---|---|
| 游戏名 | **山海之间 · 中国公路模拟**（英文名暂定 *Shanhai Between: China Trucking*） |
| 类型 | 单人 · 休闲卡车驾驶模拟 + 动态运单市场 / 每日挑战 + 多停靠装卸 + 探索收集 + 轻度联运经营 |
| 引擎 | **Unreal Engine 5.9**（原生 C++ + Slate UI） |
| 平台 | **PC · Windows 10/11 64 位**（当前仅 Windows；实测 Windows Server 2022 26H2） |
| 模式 | **单机 · 离线**（无联机/Co-op） |
| 语言 | 简体中文界面；英文文案待定稿、英文 UI 未实装 |
| 开发 / 发行 | **Shanhai Workshop**（`© 2026 Shanhai Workshop`） |
| 版本 / 发售状态 | **0.9.0 原型版**；**非商业原型 · 试玩阶段，未发售、暂不售卖（No-Go）** |
| 定价 / 发售日 | **未定**（原型阶段不售卖）/ **未定**（原型阶段不公布） |
| 世界 | **同一无缝连续 World**：重庆、西安、成都 + 渝陕（G65，17.04 km）、成渝（G85，16.38 km）两条城际走廊；连续旅程，无传送无加载屏 |
| 三城实测规模 | 重庆 **23.27 km / 8 街区 / 616 栋 / 121 塔 / 6 地标 / 35 停靠**；西安 **24.77 km / 8 街区 / 556 栋 / 98 塔 / 5 城内+临潼地标 / 32 停靠**；成都 **26.89 km / 8 街区 / 642 栋 / 130 塔 / 8 地标 / 32 停靠**（三城合计 74.93 km） |
| 地标数 | **19/19 条 PASS**（重庆 6、西安 5[大雁塔/城墙+永宁门/钟楼+鼓楼/回民街/兵马俑]、成都 8）；22 张「参考 vs 复刻」对比图；`xa_datangu` 未做不在清单 |
| 地标复刻 SOP | 真实参考图 → 扫描件/CC0 选材 → 规划 → Blender 拼装 → 逐项验收（FAIL 重做，2 轮+）→ 参考 vs 复刻对比图 → README |
| 运单 | 16 条动态单 / 3 条每日挑战（日期 seed）/ 15 张特色合同；12 货类；1–3 站多停靠；三星/货损/时限 |
| 成就 / 探索 | 23 成就；每城四维探索度 0–100%；城市 mastery 铜/银/金；3 城到访 |
| 经营 | 4 款卡车 / 3 城车库（可购可升级）/ 6 名司机 / 贷款与信用 / 公司 Lv.1–10 / 声望 0–1000 / 品牌 |
| 每城 3 独有机制 | 重庆：山城坡道、两江夜景急送、火锅生鲜冷链；西安：古城墙环线、文物易碎专运、文旅夜游线；成都：川西平原绿道环线、川味美食专送、熊猫文旅线 |
| 存档 | 全新 **v4**；旧 v1/v2/v3 自动归档 `shanhai_career_legacy_v{1,2,3}.json` 不迁移、不崩；损坏→`.corrupt`；v4 `.bak` 可恢复 |
| 输入 | 键盘 + 鼠标（WASD/方向键、`E` 装卸、`F` 巡航、`C` 视角、`H` 鸣笛、`Esc` 暂停等）；无手柄/方向盘 |
| 画面 / 性能 | 1440×900 设计基准；目标 1080p；bench：city High 99.3/96.2 avg、1% low 60.6/50.3、p99 14.35/15.68 ms，Medium 106.2/105.8、Low 133.7/128.3；highway（扩容后 17.04 km 布局）High 114.1/106.3 avg、99.8/55.3 1% low、9.77/14.28 ms p99，Medium 110.0/115.0、Low 137.9/140.8（`wc-bench-highway-final.log`；3 档 × 2 轮全过门槛） |
| 素材许可 | Megascans/Fab Standard（旧 19 件 + M4 11 件中采用 3 件）、mint.gg CC0、Poly Haven CC0、Pixol3d CC-BY（需署名）、项目自建/OFL 字体；详见 `ASSET_SOURCES.md` / `FAB_SCANS.md` / 各城 `SOURCES.md` |
| 真实地标提示 | 真实城市名与真实地标仅用于原型；商业发行前需复核图像/建筑/商标；参考图不入 GLB、不随包 |
| 联系方式 / 社媒 | **未定**（原型阶段不对外） |

**M4 Fab 11 件中最终采用 3 件**（按各城 `SOURCES.md` / lead 确认）：`terracotta_warrior_pixol3d`（Pixol3d，CC-BY；兵马俑 1 尊主俑原模）、`chinese_kneeling_archer_qin_raw_scan`（JordanFry3D；兵马俑 2 尊跪射俑）、`stone_carved_lion_tingtingyang`（tingting Yang；石狮）。其余 8 件（Qianlong 香炉、Arched Wooden Bridge、Komainu、Bazaar Kettle/Basket/Sack、Bamboo Stick、Bamboo Plant）已下载入 `artifacts/fab_m4/` 候选池，**最终未采用/仅备选**。

---

## 7. 预告片 / 视频（暂无 → 待做）

- **现状**：**暂无预告片、无 GIF/短视频、无实机录制成片**。已有 51 张 1440×900 实机截图 + 22 张地标对比图 + 74 张 Blender 预览 + 14 张 corridor 机位实拍（`artifacts/ue/`）。
- **建议 60–90 s 预告片节拍（待拍）**：
  1. 0–5 s：黑底 →「山海之间」字标 + 卡车引擎/鸣笛声；重庆夜景/洪崖洞灯光；
  2. 5–20 s：重庆——解放碑 → 李子坝 → 盘龙立交 → 长江/东水门大桥；山城坡道；
  3. 20–35 s：渝陕走廊（17.04 km）——嘉陵江特大桥、华蓥山隧道、渝北/华蓥山/临潼服务区，临潼兵马俑；路牌指向西安；
  4. 35–50 s：西安——永宁门城墙、钟鼓楼、回民街夜市、大雁塔；
  5. 50–65 s：成都——宽窄巷子、熊猫基地、锦里、安顺廊桥、春熙路/太古里、天府广场、环球中心、草堂；
  6. 65–80 s：玩法蒙太奇——16 单市场、每日挑战、多停靠 E 装/卸、探索/23 成就、车库经营；
  7. 80–90 s：logo + 「0.9.0 非商业原型 · 暂不售卖」。
- **待做**：录制工具/脚本（`-ShanhaiScript=world` 等 + 录屏）、BGM/音效授权或原创、剪辑、字幕（中/英）、封面图、竖版短视频 1–2 条；依赖终版画面（含 16:9 重拍）。

---

## 8. 待做清单（按优先级）

| 优先级 | 物料 | 依赖 | 负责人 |
|---|---|---|---|
| ✅ 完成 | r26 Dev/Shipping 打包 + `verify_brand` + 新包冒烟（Dev 55 文件/2,523.9 MiB、Shipping 39 文件/2,312.2 MiB；`verify` 各 2/2 OK；Dev `chongqing` PASS / Shipping `world` 15 图） | 代码/内容冻结 | lead |
| ✅ 完成 | README 终版同步（`5b714e1`，05:55 HKT） | 文档 | lead |
| P1 | 16:9 商店截图（1920×1080）+ Key Art/页眉 | 终版实拍 | 美术·物料 + lead |
| P1 | Logo / 字标 / 胶囊图 | 英文名定稿 + 品牌设计 | 美术·物料 |
| P2 | 走廊机位可选再打磨（兵马俑入镜） | 机位调整（可选；当前已定稿，S0−12 未入画已如实注明） | world-core + lead |
| P2 | 预告片 60–90 s + GIF/短视频 | 终版画面 + 录制/剪辑 | lead + 美术 |
| P2 | Press Kit zip（Fact Sheet/Logo/截图/对比图/Credits/联系） | 以上齐备 + 联系人确定 | lead |
| P2 | 法务/Credits：Pixol3d CC-BY 署名、Fab Standard、真实建筑/商标、EULA/隐私 | 商业发行前 | 发布负责人 + 法务 |

---

## 9. 口径红线（物料/对外文案）

- **不得**出现：「已上架」「已商业发行」「1.0 正式版」「可购买 / 立即购买 / 售价 ¥…」「已商业发行」「已支持联机」「已支持手柄 / 英文 / 主机」「全地标已导入」（现为 19/19 已 PASS 并已导入，但勿写「全 20 件」——`xa_datangu` 未做不在清单）。
- **必须**保留：**0.9.0 非商业原型 · 试玩阶段 · 暂不售卖 · No-Go 未达可上架**；定价/发售日**未定**；真实地标/参考图仅内部原型、商业发行前复核；CC-BY 署名（Pixol3d，公开发行时）。
- 不得宣传已删/未做内容：船 / 运河 / 枫桥号 / 旧山海城 / 山路 / 海岸 / 多地貌 / 联机 / 英文 UI / 手柄 / `xa_datangu`。
- 所有数字以最终 `[World][Assert]`、`wc-bench-clean.log`（city）、`wc-bench-highway-final.log`（highway）、`pkg-dev.log` / `pkg-ship.log` / `verify-dev.log` / `verify-ship.log`、GLB `manifest.json`、`SOP_STATUS.md`、`docs/CORRIDOR_M4.md` 为准；所有占位已清零。对外文案仍需 lead 与用户确认（当前非商业原型、暂不售卖）。
