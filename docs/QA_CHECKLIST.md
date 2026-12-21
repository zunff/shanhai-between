# M4 QA 矩阵与验收清单（QA_CHECKLIST）

> **项目**：《山海之间 · 中国公路模拟》M4「连续世界重构」｜ **状态：开发中（No-Go）**，非商业原型，暂不售卖
> **事实基线**：`main` @ `33f01b8`（2026-12-22 03:50 HKT；M4 进行中，后续以新 commit 为准）
> **配套**：[`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md)、[`CHANGELOG.md`](CHANGELOG.md)、[`STORE_PAGE.md`](STORE_PAGE.md)、[`GAMEPLAY_M4_DESIGN.md`](GAMEPLAY_M4_DESIGN.md)、[`WORLD_CORE_NOTES.md`](WORLD_CORE_NOTES.md)、[`landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md)
> **旧版**：M3 QA 清单已归档 [`docs/legacy/QA_CHECKLIST.md`](legacy/QA_CHECKLIST.md)（tag `legacy-shanhai-r25`），不适用于 M4。
> **图例**：✅ 已执行且通过（有证据）｜ 🟡 进行中/部分证据 ｜ ⬜ 未执行/待验 ｜ ❌ 不通过 ｜ `〔FINAL:…〕` 待 lead 终版替换

---

## 1. 环境、命令与脚本

### 1.1 构建 / 运行（同一时间只允许一个 UE 构建或一个 UnrealEditor 实例；先 `Get-Process UnrealEditor,UnrealEditor-Cmd,cl`）

```powershell
# 1) 构建编辑器（含 -game 实跑）
& 'C:\Users\zunff\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' ShanhaiEditor Win64 Development `
  -Project='C:\code\driver\unreal\Shanhai.uproject' -WaitMutex -FromMsBuild
# 期望最后一行：Result: Succeeded；日志 artifacts/ue/<name>-build.log（当前最新证据 gc-build-17.log 03:35、cc-build.log 03:39）

# 2) 运行自动脚本（通用模板）
& 'C:\Users\zunff\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' 'C:\code\driver\unreal\Shanhai.uproject' `
  -game -windowed -ResX=1440 -ResY=900 -nosplash -log `
  -abslog=C:\code\driver\artifacts\ue\<name>.log -ShanhaiScript=<script> -DisableAllScreenMessages
# 日志 artifacts/ue/<name>.log；截图 artifacts/ue/ue-*.png（1440×900）；退出码 0
```

- **脚本清单**：`world`、`chongqing`、`xian`、`chengdu`、`corridor`（世界/城市/走廊，`ShanhaiWorldAuto.cpp`）；`market`、`explore`、`career`、`multistop`（玩法，`ShanhaiAutoGameplay.cpp`）；`bench`（性能）。未知脚本名 Warning 后进交互式世界菜单。
- **bench 参数**：`-ShanhaiScript=bench` + `-ShanhaiBenchScene=city|highway`、`-ShanhaiBenchPreset=high|medium|low`、`-ShanhaiBenchRepeats=N`（1–10，默认 2）、`-ShanhaiBenchSampleSeconds=N`（3–120，默认 25，2.5 s warm-up）；矩阵 = 2 scene × 3 preset × repeats = 6 tasks/repeat。
  - **bench 场景**：`city` = 重庆主城（`EnterWorldCity("chongqing")` + `WorldPlaceTruck(120, 1.85, 12)`，解放碑街区 S≈120–330）；`highway` = 渝陕走廊（`EnterWorldCorridor("chongqing_xian")` + `WorldPlaceTruck(2480, 2.15, 12)`，过桥后开放高速段 S≈2480–2850）。固定天气 0、追尾视角、不截图不存档；报告写 `artifacts/ue/`（`Bench.LogSummary/WriteReport`）。
- **存档保护**：玩法脚本前/后备份并恢复 `Saved/shanhai_career.json*`；原档备份在 `artifacts/ue/orig-save/`（`shanhai_career.json` 1,921 B、`shanhai_save.txt` 25 B；SHA-256 `72ABABD9…` 保持不变；`artifacts/` gitignore）。
- **品牌校验**：`.\tools\win\verify_brand.ps1 -Out artifacts\package, artifacts\package_shipping -ExtractDir artifacts\ue\brand-verify`（只读；校验 exe 版本资源/图标/PE；`-Version` 默认 0.9.0，随最终版本改）。打包：`.\package.ps1`（Dev，默认）与 `.\package.ps1 -Config Shipping -Out artifacts\package_shipping`；**本轮由 lead 统一执行，agent 不跑**。
- **验收口径**：每脚本 0 Fatal / 0 Assertion / 0 Ensure / 0 Save failed；断言行 `[World][Assert] ... => PASS/FAIL/PENDING` / `[GC][x] RESULT: ALL PASS` 与 `DONE fails=0`；结算/金额/进度与设计一致。

### 1.2 脚本 → 证据 → 状态速查（截至 2026-12-22 03:50 HKT）

| 脚本 | 最新日志 | 结果 | 状态 |
|---|---|---|---|
| `world` | `wc-world2.log`（03:13）；`ue-wc-01..15-*.png` | P1 原型：15 张，0 critical；三城断言 **PENDING**（P1 规模） | 🟡 终版待跑 |
| `chongqing` | `cc-chongqing.log`（03:47，XL-A 首跑） | `roadKm=23.27 districts=8 buildings=377 scanned=127 towers=208 landmarks=6 (GLB placed=3 missing=3, need 6) stops=35/35 zonesBuilt=8 => PENDING`；gaps: road/districts/buildings/stops=ok，landmarks=TODO；0 critical | 🟡 仅缺 3 个地标 GLB 导入，补齐后复跑 |
| `xian` | 无 M4 日志 | 配方 `2d9271b` + `33f01b8`（24.77 km/8 区/32 停靠/5 城内落位地标）已提交 | ⬜ 待实跑校准 |
| `chengdu` | `cc-chengdu.log`（03:49，XL-A 首跑） | `roadKm=26.89 districts=8 buildings=381 scanned=54 towers=130 landmarks=8 (GLB placed=3 missing=5, need 8) stops=32/32 zonesBuilt=8 maxBuildMs=1899 => PENDING`；gaps: road/districts/buildings/stops=ok，landmarks=TODO；0 critical | 🟡 缺 5 个地标 GLB 导入（chunxi/tianfu/anshun/caotang/global），补齐后复跑 |
| `corridor` | 无 M4 独立日志（`wc-world2` 含渝陕走廊 P1） | 渝陕 P1 4.59 km；成渝 7.2 km 未接旅程实跑 | ⬜ 待全段 |
| `market` | `gc-market4.log`（03:38） | **ALL PASS**，43 PASS / 0 FAIL，0 critical | ✅ |
| `explore` | `gc-explore2.log`（03:18） | **ALL PASS**，47 PASS / 0 FAIL，0 critical | ✅ |
| `career` | `gc-career2.log`（03:24） | **ALL PASS**，50 PASS / 0 FAIL，0 critical | ✅ |
| `multistop` | `gc-multistop4.log`（03:47） | **ALL PASS**，22 PASS / 0 FAIL，0 critical | ✅ |
| `bench` | 无 M4 结果 | — | ⬜ `〔FINAL: 6/6〕` |
| 打包 + `verify_brand` + 新包实跑 | 无 M4 结果（旧 r25 包废弃） | — | ⬜ `〔FINAL〕` |

---

## 2. M4 QA 矩阵

> 「状态」列除已标注的实跑结果外，均为 `〔FINAL: 终版验收结果〕`；证据列中的 commit/日志为 03:50 前最新事实。

### 2.1 构建与世界核心（W）

| ID | 检查项 | 执行方式 | 证据 / 期望 | 状态（03:50） |
|---|---|---|---|---|
| W-01 | 编辑器构建（Development） | §1.1 Build.bat | 末尾 `Result: Succeeded`；最新 `gc-build-17.log` / `cc-build.log` 03:39；`wc-build.log` 03:39（152 B，进行中） | 🟡 构建随改动持续；`〔FINAL: 终版 build〕` |
| W-02 | 连续世界 journey：同一会话 重庆→渝陕→西安 无加载屏、无传送 | `-ShanhaiScript=world`；日志 `BUILD/UNLOAD` 与 `journey boundary crossed` | `wc-world2.log`：`BUILD city:chongqing` → `BUILD corridor:chongqing_xian [1773..6364]` → `UNLOAD city:chongqing` → `BUILD city:xian [6364..7603]`；P1 合成 7,603 m；0 critical | ✅ P1；`〔FINAL: 终版〕` |
| W-03 | 主菜单 3 态 + 城市选择 + 两条线路入口 + 每日/继续/车库/设置入口 | `world` 脚本前 3 张 | `docs/screenshots/114–116`；`WC` 菜单命中盒 `FWorldMenuLayout` | ✅ P1；`〔FINAL: 终版〕` |
| W-04 | 多街区（district）zone 流式：≤2 相邻区活跃、预建 320 m / 离开 130 m 卸载、无重复统计 | `chongqing`/`xian`/`chengdu` 日志 `[World][Stream]`、`[World][Assert]` | 设计见 `WORLD_CORE_NOTES.md` §1b/§2；P1 已跑；XL-A 待跑（重庆 8 区/成都 8 区） | 🟡 `〔FINAL〕` |
| W-05 | 三城 + 双走廊 XL-A 断言（路网 ≥20 km、6–8 街区、250–400 栋、25–40 停靠点、地标 6/5(+兵马俑)/8、停靠 25–40） | `chongqing`、`xian`、`chengdu`、`corridor`、`world`；看 `[World][Assert] ... => PASS (XL-A)` | **重庆首跑 03:47**（`cc-chongqing.log`）：23.27 km/8 区/377 栋/35 停靠/8 zones 均已达标，仅 `landmarks=6 (GLB placed=3 missing=3)` → `PENDING`；**成都首跑 03:49**（`cc-chengdu.log`）：26.89 km/8 区/381 栋/32 停靠/8 zones 达标，仅 `landmarks=8 (GLB placed=3 missing=5)` → `PENDING`；西安 `2d9271b`+`33f01b8` 已提交未实跑；走廊 4.59/7.2 km 原型 | 🟡 `〔FINAL: 各城 Assert 行〕` |
| W-06 | 反向行驶 / 双向旅程（成渝→重庆、西安→重庆、成都作为出发城；城市作到达城） | `world`/`corridor` 或手工 | `ComposeWorldRoute` 支持反向，但 M4 只实跑重庆→西安；其余未实拍 | ⬜ `〔FINAL〕` |
| W-07 | 地标 GLB 落位（缺件跳过不崩、已导入项 placed 计数） | `chongqing`/`xian`/`chengdu`/`world` 日志 `[World][Landmark] placed/missing` | 03:47 `imported_assets.json`（02:52）仅 7 个 landmark 组（cq_hongyadong/jiefangbei/raffles、xa_giant_pagoda、cd_kuanzhai/jinli/panda）；`cc-chongqing.log`：placed=3（cq_jiefangbei/cq_hongyadong/cq_chaotianmen）missing=3（cq_libazi/cq_suodao/cq_panlong）；`wc-import-landmark4.log` 03:29 进行中 | 🟡 `〔FINAL: placed/need〕` |
| W-08 | 探索事件接线：`NotifyVisit/NotifyRoad/NotifyStop/NotifyLandmark` 写档 + toast | `world` 日志 + `docs/screenshots` | P1 已验（重庆/西安/成都/走廊）；XL-A 新停靠点/新地标端到端待验 | 🟡 `〔FINAL〕` |
| W-09 | 世界运行稳定性 | 全部 world 脚本 | `wc-world2.log`、`wc-chongqing2.log` 0 Fatal/Assertion/Ensure/Save failed；终版全量重跑 | 🟡 `〔FINAL〕` |
| W-10 | 旧世界/旧模式彻底下线（船/运河/山海城/旧场景不在菜单、脚本、资产引用中） | `git grep` + 运行菜单/脚本 | `4bf9f01` 删除 `ShanhaiCanal.cpp`、`ShanhaiCity.cpp`、旧 builders；`EShanhaiMode` 仅 `Truck`；`ShanhaiWorldAuto.cpp` 只留 world+play+bench 脚本；旧场景仅存于 tag | ✅ 代码/资产清理（`4bf9f01`）；`〔FINAL: 终验〕` |

### 2.2 城市：重庆 / 西安 / 成都（CQ / XA / CD）

| ID | 检查项 | 执行方式 / 证据 | 当前状态（03:50） |
|---|---|---|---|
| CQ-01 | 重庆 XL-A：≥20 km、6–8 区、250–400 栋、25–40 停靠点、6 地标、0 缺件 | `-ShanhaiScript=chongqing` → `[World][Assert] city=chongqing ... => PASS (XL-A)`；配方 `173483a`+`bf0ffce`（23.27 km / 8 区 / 35 停靠 / 6 地标 / 2 河带）；`docs/CITY_CHONGQING_M4.md` | 🟡 **首跑 03:47**（`cc-chongqing.log`）：`roadKm=23.27 districts=8 buildings=377 scanned=127 towers=208 landmarks=6 (GLB placed=3 missing=3, need 6) stops=35/35 people=3285 vehicles=905 lights=275 zonesBuilt=8 maxBuildMs=721 => PENDING`（仅 landmarks=TODO）；0 critical；补齐 3 个 GLB 后复跑 `〔FINAL〕` |
| CQ-02 | 重庆 6 地标落位/机位/夜景：洪崖洞、来福士/朝天门、解放碑、李子坝、长江索道/东水门大桥、盘龙/黄桷湾立交 | `chongqing` 巡拍（`BuildCityTourSpots` 自动机位）+ `[World][Landmark] placed`；GLB 见 `public/models/landmarks/chongqing/` | 🟡 6/6 GLB PASS（SOP）；首跑已落位 3/6（jiefangbei/hongyadong/chaotianmen）；`cq_libazi`/`cq_suodao`/`cq_panlong` 缺导入；11 张 XL-A 首跑图在 `artifacts/ue/ue-wc-chongqing-01..11-*.png`（03:46–47）；`〔FINAL〕` |
| CQ-03 | 重庆 3 独有机制：山城坡道 / 两江夜景急送 / 火锅生鲜冷链 | 手玩 + 特色单实跑；文案/数据见配方 `Mechanics`、`ShanhaiMarket` | ⬜ 机制玩法/经济终验；`〔FINAL〕` |
| XA-01 | 西安 XL-A：≥20 km、≥6 区、250–400 栋、25–40 停靠、6 探索地标（城内 5 + 临潼兵马俑） | `-ShanhaiScript=xian` → `[World][Assert] ... PASS (XL-A)`；配方 `2d9271b` + `33f01b8`：24.77 km / 138 控制点 / 8 区 / 32 停靠 / 5 城内落位地标 / 3 河带；预测 357 栋/103 扫描/87 塔；`docs/CITY_XIAN_M4.md` | 🟡 配方已提交、**未实跑校准**（此前 `wc-world2` P1 1.24 km 不适用）；`〔FINAL〕` |
| XA-02 | 西安地标：城墙/永宁门、钟楼、鼓楼、回民街、大雁塔（城内 5）+ 兵马俑（渝陕走廊临潼段） | 6 个探索 slug：`xa_yongningmen`、`xa_zhonglou`、`xa_gulou`、`xa_huiminjie`、`xa_dayanta`、`xa_bingmayong`；GLB 交付 3 项 PASS（4 GLB + 别名）；回民街 `2ac9b9d` 已提交（`xa_huiminjie.glb` 24.8 MB + 预览 + review 自评 PASS + compare，112 m 夜市街）——**待 lead 看图审计**；兵马俑拼装中 | 🟡 3 项 PASS + 回民街待审；兵马俑未交；GLB 落位/导入/实拍待终验 |
| XA-03 | 西安 3 独有机制：古城墙环线 / 文物易碎专运 / 文旅夜游线 | 手玩 + 特色单（`feat_xa_ruins` / `feat_xa_huimin` / `feat_xa_bingmayong` / `feat_xa_dayanta`） | ⬜ `〔FINAL〕` |
| CD-01 | 成都 XL-A：≥20 km、6–8 区、250–400 栋、25–40 停靠、8 地标 | `-ShanhaiScript=chengdu` → `[World][Assert] ... PASS (XL-A)`；配方 `7969cb1`：26.89 km / 130 控制点 / 8 区 / 32 停靠 / 8 地标 / 2 河带 / 16 路口 / 5 老街带（`docs/CITY_CHENGDU_M4.md`）；市场已对齐 32 站（`7f78407`） | 🟡 **首跑 03:49**（`cc-chengdu.log`）：`roadKm=26.89 districts=8 buildings=381 scanned=54 towers=130 landmarks=8 (GLB placed=3 missing=5, need 8) stops=32/32 ... zonesBuilt=8 maxBuildMs=1899 => PENDING`（仅 landmarks=TODO）；0 critical；缺 `cd_chunxi`/`cd_tianfu`/`cd_anshun`/`cd_caotang`/`cd_global` 5 个 GLB 导入；补齐后复跑 `〔FINAL〕` |
| CD-02 | 成都 8 地标：宽窄巷子、熊猫基地、安顺廊桥、锦里/武侯祠、春熙路/太古里、天府广场/双子塔、杜甫草堂/浣花溪、环球中心 | 8 个 slug：`cd_kuanzhai`、`cd_panda`、`cd_anlan_bridge`、`cd_jinli`、`cd_chunxi`、`cd_tianfu`、`cd_dufu`、`cd_global_center`；SOP 审计 | ❌ 初版 `d26e2d0` 首轮 **8/8 lead FAIL**；第 2 轮重做中（工作区 4 件新 GLB/preview 在改，review/compare 未更新）；`〔FINAL: PASS 数〕` |
| CD-03 | 成都 3 独有机制：川西平原绿道环线 / 川味美食专送 / 熊猫文旅线 | 手玩 + 特色单（`feat_cd_panda` / `feat_cd_hotpot` / `feat_cd_global` / `feat_cd_caotang`）+ 配方 `Mechanics` | ⬜ `〔FINAL〕` |
| CITY-UI | 城市 HUD（城名/街区/限速/下一站/距离/收入/星级）、新停靠位光带、河带/地标让位 | `chongqing`/`xian`/`chengdu` 巡拍 + 人工 | 🟡 P1 视觉已验；XL-A 新街区/河带/地标待实拍；`〔FINAL〕` |

### 2.3 城际走廊（COR）

| ID | 检查项 | 执行方式 / 证据 | 当前状态（03:50） |
|---|---|---|---|
| COR-01 | 渝陕走廊（G65）：15–25 km、双向、服务区 2–3、隧道、大桥、龙门架、临潼兵马俑地标位 | `-ShanhaiScript=corridor`；`[World][Assert] corridor=chongqing_xian ... => PASS (full corridor)`；配方 `ShanhaiCorridors.inl` | 🟡 原型 4.59 km（2 服务区/1 隧道 220 m/1 大桥 260 m/2 龙门架/1 地标位）；`wc-world2` P1 通过；目标 15–25 km 未达；`〔FINAL: km/features〕` |
| COR-02 | 成渝走廊（G85）：15–25 km、成都↔重庆、服务区/沱江特大桥/缙云山隧道/龙门架 | `corridor` 脚本（自动巡拍各 `Features[]`）；`EnterWorldJourney("chengdu","chongqing")` | 🟡 配方 7.2 km 原型（1 服务区/大桥 270 m/隧道 240 m/2 龙门架）；未接全旅程实跑；`〔FINAL: km〕` |
| COR-03 | 双向可开 + 跨城长途单 + 服务区停靠/时限/货损 | `corridor`、`market`（走廊单 `bLongHaul` 仅走廊）、`multistop` | `market` PASS 覆盖走廊单生成；双向/长途实跑未验；`〔FINAL〕` |
| COR-04 | 服务区/隧道/大桥视觉与机位（`corridor` 自动机位：service S0+70 / tunnel 中点 / bridge 中点+20 / gantry S0+8 / landmark S0−12） | `corridor` → `artifacts/ue/ue-wc-corridor-*.png` | 渝陕 P1 实拍：`docs/screenshots/123–125`；成渝/终版待拍；`〔FINAL〕` |

### 2.4 玩法（G：market / explore / career / multistop）

| ID | 检查项 | 执行方式 / 证据 | 当前状态（03:50） |
|---|---|---|---|
| G-M01 | 市场 16 条动态单：唯一、城市分布、12 货类、1/2/3 站、价格/等级/时限范围、确定性（同 seed 同列表） | `-ShanhaiScript=market` → `[GC][market]` 断言 + `DONE fails=0` | ✅ `gc-market4.log`（03:38）：43 PASS / 0 FAIL，`RESULT: ALL PASS` |
| G-M02 | 每日挑战：同日固定 3 单、跨日不同、+30–40% 奖励、连签/断签/全清、额外奖励每天每单仅一次、`SetDateOverride` | `market`（含 `daily` 段） | ✅ `gc-market3.log` / `gc-market4.log` 覆盖：`BestStreak=3 AllDone=3 DoneDays=3`、跳日清零等 PASS |
| G-M03 | 特色 15 张：1–3 站、12 货类、城市分布、`bLongHaul` 仅走廊、成都 32 站顺序（`CityPoiOrder+CityPoiS`） | `market` + 代码 `ShanhaiMarket.cpp::FeaturedContracts()` | ✅ `market4` 通过；`〔FINAL: 终版特色单数〕` |
| G-M04 | 刷新：完成一单只换 1 条（其余 15 条 id 不变）、回车库 ≥120 s 全量、10 分钟、新的一天 | `market`（`OnOfferCompleted`/`FullRefresh` 断言） | ✅ 覆盖 PASS |
| G-M05 | 筛选/排序/滚动/详情/接单（城市、货类、价格/距离/等级）与 UI 不溢出 | `market` 截图 + 人工 | ✅ 逻辑断言 PASS；UI 18 张实拍在 `artifacts/ue/ue-gc-market-*.png`；人工键盘 QA ⬜ |
| G-E01 | 探索度四维（道路 20/地标 35/停靠 20/合同 25）→ 100%；进入/发现事件幂等写档 | `-ShanhaiScript=explore` | ✅ `gc-explore2.log`：47 PASS / 0 FAIL，`RESULT: ALL PASS` |
| G-E02 | 城市 mastery 铜≥25 / 银≥55 / 金≥80 与城市名片四维/总览 | `explore` 断言 + 截图 `ue-gc-explore-01..04` | ✅ PASS；`〔FINAL: 终版阈值〕` |
| G-E03 | 23 成就全部可达（旧 11 + 新 12；5 组；`canal_clean` 已随运河移除） | `explore` + 源码 `ShanhaiExplore`/`ShanhaiCareer` | ✅ 47 PASS 覆盖；`〔FINAL: 终版 23/23〕` |
| G-E04 | 成就页 5 组 2 列滚动、进度条、解锁态；城市名片 3 卡 | `explore` 截图 + 人工 | ✅ 截图 4 张；人工滚动/溢出验收 ⬜ |
| G-C01 | 经营：4 车购买/切换/未拥有拒绝/重复购买拒绝、载重门槛、油耗/速度系数 | `-ShanhaiScript=career` | ✅ `gc-career2.log`：50 PASS / 0 FAIL，`RESULT: ALL PASS` |
| G-C02 | 3 城车库购入/升级；6 司机雇佣/指派/被动收入；贷款/信用额度/利息/还款；声望/公司等级；对应成就 | `career`（金额精确断言） | ✅ PASS |
| G-C03 | 车库经营页：3 城切换、卡车、司机、财务、公司；1440×900 不溢出 | `career` 截图 4 张（`ue-gc-career-01..04`） | ✅ 截图已拍；人工 QA/Ship 包 ⬜ |
| G-S01 | 多停靠 3 站实跑：① pickup E → ② transfer E → ③ dropoff E → 结算三星；HUD 站点条/下一站/E 胶囊 | `-ShanhaiScript=multistop`（`feat_cq_hyd_night`） | ✅ `gc-multistop3.log`：22 PASS / 0 FAIL，`RESULT: ALL PASS`；5 张截图 |
| G-S02 | 多停靠边界：跳站 E 无效、未到圈 E 无效、高速 E 无效、顺序强制、低速 ≤1.8 m/s；跨站货损/时限累计；最后一站才结算；2 站/1 站兼容 | `multistop` 断言 | ✅ PASS（`multistop3` 22 PASS / 0 FAIL；此前 1 条 HUD 文案断言 FAIL 已修并复跑） |
| G-S03 | 多站奖励（2 站 6% / 3 站 15%）、每日奖励只发一次、司机收入、利息 | `multistop` + `career` + `market` | ✅ 断言 PASS；`〔FINAL〕` |
| G-X01 | 三城独有机制（坡道/夜送/冷链；环线/文物/夜游；绿道/美食/熊猫）与 12 货类/三星/货损平衡 | 手玩 + 经济模拟 | ⬜ 未做正式验收；`〔FINAL〕` |

### 2.5 存档 v4 / 旧档不崩（S）

| ID | 检查项 | 执行方式 / 证据 | 当前状态（03:50） |
|---|---|---|---|
| S-01 | 新档 v4：`Money=17156, Level=1, XP=0, OwnedTrucks={sh_light}, CurrentTruck=sh_light, GaragesV4={chongqing\|1}, CreditScore=600, Reputation=0` | `market`/`explore`/`career` 起始断言 | ✅ 覆盖 PASS |
| S-02 | v4 写出 → 读回逐字段一致；探索/成就/车库/司机/贷款/市场刷新状态持久化 | `explore`（Save→LoadOrMigrate 一致）+ `career` | ✅ PASS |
| S-03 | 旧 v3 档：**不迁移**，归档 `shanhai_career_legacy_v3.json`、返回默认 v4 并保存、不崩；日志 `[Shanhai] Legacy save archived -> ...` | `explore` 写旧 v3 档 → 加载；看 `gc-explore2.log` 归档/加载断言与截图 `artifacts/ue/ue-gc-explore-04-citycards-chengdu.png` | ✅ PASS（`gc-explore2.log`）；v1/v2 未单独构造（按同逻辑，`〔FINAL〕`） |
| S-04 | 损坏主档：`.corrupt` 留存；`.bak` 为合法 v4 时恢复，否则新档；不写坏旧文件 | 手工/脚本探针（`ShanhaiCareer::LoadOrMigrate`） | ⬜ 本轮无 M4 探针日志；`〔FINAL〕` |
| S-05 | 原档 `artifacts/ue/orig-save/` 保护（SHA-256 `72ABABD9…` 不变）+ 脚本跑前/后还原 `Saved/shanhai_career.json*` | 跑脚本前后 `Get-FileHash` | 🟡 原档存在；终版核对 `〔FINAL〕` |

### 2.6 性能 / bench（P）

| ID | 检查项 | 执行方式 | 门槛 / 证据 | 状态 |
|---|---|---|---|---|
| P-01 | bench 矩阵 6 组合（city/highway × High/Medium/Low；repeats `〔FINAL〕`；每项 sample 秒数 `〔FINAL〕`） | `-ShanhaiScript=bench -ShanhaiBenchRepeats=N -ShanhaiBenchSampleSeconds=N`（可加 `-ShanhaiBenchScene` / `-ShanhaiBenchPreset` 过滤单跑） | 报告 `Bench.LogSummary/WriteReport` → `artifacts/ue/`；`〔FINAL: 6 行 csv〕` | ⬜ 未跑 |
| P-02 | 门槛：**High avg≥60 / 1% low≥30 / p99≤40 ms；Medium avg≥90；Low avg≥120** | 同上 | `〔FINAL: 各组合 fps/low/p99〕` | ⬜ `〔FINAL: 6/6〕` |
| P-03 | bench 场景 = 重庆主城（city S≈120）+ 渝陕走廊（highway S≈2480） | 代码 `ShanhaiAuto.cpp` bench 段 | 当前代码已接新场景（`WORLD_CORE_NOTES.md` §8）；走廊扩至 22 km 后 S=2480 仍在首段开放高速 | ✅ 代码就绪；⬜ 实跑 |
| P-04 | 稳定性/内存/加载：zone 构建耗时、同时活跃 zone、点光/塔楼预算；长时间驾驶无泄漏/崩溃 | 日志 `[World][Stream] BUILD ... ms`、`activeZones`；长跑 | P1：重庆 206–337 ms、西安 124–217 ms、成都 97–157 ms、走廊 58–83 ms（`WORLD_CORE_NOTES.md` §2）；XL-A 待测 | 🟡 `〔FINAL〕` |
| P-05 | 1080p（1440×900 窗口）实机帧率观感与高画质默认 | 手工 + bench | 依赖 P-01/P-02 | ⬜ `〔FINAL〕` |

### 2.7 UI / 截图 / 可读性（UI）

| ID | 检查项 | 执行方式 / 证据 | 状态（03:50） |
|---|---|---|---|
| UI-01 | 1440×900 下市场（列表/每日/特色/筛选/详情）、探索/成就、车库经营、多停靠 HUD、结算、世界菜单无溢出/重叠/截断 | 截图 + 人工；`artifacts/ue/ue-gc-*.png` 18 张（market 5 / explore 4 / career 4 / multistop 5） | 🟡 截图已拍；lead 人工审图与最终定号 `〔FINAL〕` |
| UI-02 | 中文字体（Noto Sans SC / LXGW WenKai，OFL）在 1440×900 与 1080p 可读；无旧系统字体 | 截图 + 打包检查 | 🟡 沿用 M3；M4 新页面待终验 |
| UI-03 | `docs/screenshots/` 新增 ≥40 张（1440×900）且终版编号连续 | 清点 `docs/screenshots/` | ⬜ 当前仅 114–128（15 张）；`〔FINAL: 新增/总数〕` |
| UI-04 | 16:9 商店截图 1920×1080（Key Art + 实机） | 重拍/裁切 | ⬜ `〔FINAL: 数量〕` |
| UI-05 | 鼠标/键盘交互（市场行点击、滚动、Tab/筛选、车库按钮、停靠 E）；无死键/错位 | 人工 QA | ⬜ 未执行（自动脚本仅数据/状态机） |

### 2.8 地标复刻 SOP（LM：参考图 / 规划 / 验收 / 对比 / README）

| ID | 检查项 | 执行方式 / 证据 | 状态（03:50） |
|---|---|---|---|
| LM-01 | 每件 6 项齐全：`*_ref*` 参考图（≥1–2，hero≥3）、`SOURCES.md`、`*_plan.md`、GLB + `previews/{front,f34,night}.png` + `manifest.json` + `SOURCES.md`、`*_review.md` PASS、`*_compare.png` | 逐目录清点 `docs/landmark_refs/<city>/` 与 `public/models/landmarks/<city>/`；`SOP_STATUS.md` | 重庆 6/6 ✅；西安 3 项 ✅（4 GLB/4 compare）；回民街 `2ac9b9d` 已提交 GLB+预览+review 自评 PASS+compare（待 lead 审）；兵马俑未交；成都 0/8（8 份初版 plan/review/compare 在，重做中）；compare 当前 19 张 |
| LM-02 | lead 看图核验 PASS 才计；FAIL → 重做并记录轮次（来福士、大雁塔、钟鼓楼、城墙 compare 等） | `SOP_STATUS.md`、各 `*_review.md` | ✅ 机制已执行；当前 **9/19 条目 PASS**（重庆 6 + 西安 3）；回民街已提交待 lead 审计（`SOP_STATUS.md` 仍 9/19，03:32 版）；`〔FINAL: PASS 数〕` |
| LM-03 | 规格：米制、底 z=0、正面 +Y、贴图 ≤1024²（hero 局部 2048 另说明）、单件 ≤80 MB、GLB 可被 Blender/UE 导入 | `manifest.json` / `SOP_STATUS.md` / `import_assets.py` | 已交付 GLB 均满足；`[World][Landmark] placed` 已验证可导入（cq_jiefangbei/hongyadong/chaotianmen、xa_giant_pagoda 等）；成都第 2 轮待复验 |
| LM-04 | 对比图质量：左参考右复刻、标题/来源/标注无重叠、无低模/沙盘/霓虹不符参考 | lead 看图 | 重庆 6 + 西安 4 ✅；回民街新交待审；成都 8 待重做后重审 |
| LM-05 | README「地标复刻：参考图 vs 复刻」：已 PASS 的逐件进；未 PASS 不进；19 条目标全部进 | 检查 `README.md` 章节与 compare 引用 | 🟡 已进 9 项（重庆 6 组 + 西安 3 组）；余 10 项待 PASS 后追加；`〔FINAL: 19/19〕` |
| LM-06 | UE 导入：`landmark/<city>/<slug>` 组齐全、清单合并进 `imported_assets.json`/`ShanhaiAssets.generated.inl`、`[World][Landmark] placed` = 目标数、missing=0 | `SHANHAI_IMPORT_ONLY=landmark` 导入日志 `wc-import-landmark*.log`；`chongqing`/`xian`/`chengdu` 断言 | 🟡 03:50 清单仅 7 组；导入进行中；`〔FINAL: placed/need〕` |
| LM-07 | 素材台账：`FAB_SCANS.md` M4 批次（11 件）、`ASSET_SOURCES.md` M4 概览；各城 `SOURCES.md` 逐件登记来源/作者/许可/用途；raw 不入库；参考图不进 GLB | `git status`/`git ls-files` 检查；文档审阅 | ✅ 本次已补；各城 SOURCES 随 agents 更新（截至 03:50 仅西安 SOURCES 登记 2 件 M4 Fab；余待补） |
| LM-08 | 真实地标/许可风险披露：原型暂不售卖、商业发行前复核图像/建筑/商标；CC-BY 署名 | `STORE_PAGE.md` §5、`SOURCES.md` | ✅ 已在文档中披露；终稿前法务复核 ⬜ |

### 2.9 发布工程 / 品牌（R）

| ID | 检查项 | 执行方式 / 证据 | 状态（03:50） |
|---|---|---|---|
| R-01 | Dev 包：`package.ps1` → `artifacts/package/Windows/Shanhai.exe`；文件数/体积/无 artifacts/Saved/旧字体 | lead 执行 + 清点 | ⬜ M4 未打包；`〔FINAL: 文件数/体积/耗时〕` |
| R-02 | Shipping 包：`package.ps1 -Config Shipping -Out artifacts\package_shipping` | lead 执行 + 清点 | ⬜ M4 未打包；`〔FINAL〕` |
| R-03 | `verify_brand.ps1`：版本资源/产品名/公司/版权/图标/PE 与 `app.ico` 一致 | `.\tools\win\verify_brand.ps1 -Out artifacts\package,artifacts\package_shipping -ExtractDir artifacts\ue\brand-verify` | ⬜ 待打包后跑；`〔FINAL: OK n/n〕` |
| R-04 | 新包实跑：Dev/Shipping 各跑核心脚本（world 或 chongqing + market/explore/career/multistop + bench 至少 1 组）0 critical，截图移出包、测试档清理 | 打包版 exe 实跑；日志 | ⬜ `〔FINAL: 包内实跑结果〕` |
| R-05 | 版本号统一（`ProjectVersion` / 菜单 / exe 资源 / STORE / CHANGELOG） | `DefaultGame.ini` + 菜单 + `verify_brand` | 🟡 当前 `0.9.0`；终版 `〔FINAL: 0.9.0/1.0.0〕` |
| R-06 | 许可/OFL 随包：`Content/Fonts` 8 文件、`Licenses/Fonts` 5 文件、`NOTICES.txt` 含 OFL；无旧中文字体 | 包内清点 | ⬜ M4 包未产出（沿用 M3 流程） |
| R-07 | 干净机（未装 VS/UE）启动与流程；安装器/签名/商店后台 | 干净 Win VM / 发布负责人 | ⬜ **不在本轮范围**（见 §3） |
| R-08 | git：只提交本人文档；无 `artifacts/`/`unreal/Content`/`Saved` 入库；push 后 `git ls-remote origin main` 核对 | `git status`、`git show --stat`、`git ls-remote` | `〔FINAL: 本文件提交 commit〕` |

---

## 3. 已知不通过 / 未验证 / 不在本轮范围（单独列出，**不得写成已通过**）

### 3.1 已知不通过 / 尚未达标

| 项 | 事实（截至 03:50） | 影响 | 关闭条件 |
|---|---|---|---|
| 成都 8 地标 | 第 1 轮 **8/8 lead FAIL**；第 2 轮重做中（工作区 4 件 GLB/preview 在改，review/compare 未更新） | 成都线不可作为已交付；README 未收 | 8 件第 2 轮逐件 lead 看图 PASS + compare + README |
| 西安回民街 / 兵马俑 | 回民街 `2ac9b9d` 已提交 `xa_huiminjie.glb`（24.8 MB）+ 3 预览 + review 自评 PASS + compare，**待 lead 看图审计进 `SOP_STATUS.md`**；兵马俑未交付 GLB | 西安 6 探索目标未齐（回民街待审 + 兵马俑缺交） | lead 审图 PASS（或打回重做）+ 收录 README；兵马俑 GLB + previews + review PASS + compare + manifest/SOURCES |
| 重庆 XL-A | 首跑 03:47：23.27 km / 8 区 / 377 栋 / 35 停靠 / 8 zones 达标；`landmarks=6 (GLB placed=3 missing=3)` → **PENDING**（landmarks=TODO）；0 critical | 地标 3 件未落位，未转 `PASS (XL-A)` | 导入 `cq_libazi`/`cq_suodao`/`cq_panlong` → 重跑 `chongqing` 断言 PASS；扫新街区机位/截图 |
| 成都 XL-A | 首跑 03:49：26.89 km / 8 区 / 381 栋 / 32 停靠 / 8 zones 达标；`landmarks=8 (GLB placed=3 missing=5)` → **PENDING**（landmarks=TODO）；0 critical；成都 8 地标仍在第 2 轮重做 | 5 个地标 GLB 未落位（chunxi/tianfu/anshun/caotang/global），未转 `PASS (XL-A)` | 导入缺件（并重导第 2 轮 GLB）→ 重跑 `chengdu` 断言 PASS；截图/机位校准 |
| 西安 XL-A | 配方 `2d9271b`+`33f01b8`（24.77 km / 8 区 / 32 停靠 / 5 城内落位地标，预测 357 栋）已入库；**未实跑校准** | 三城规模目标未达 | 实跑 `xian` → `PASS (XL-A)`；调密度/楼数/地标 Lat/预测量 |
| 城际走廊全长 | 渝陕 4.59 km、成渝 7.2 km 原型（目标 15–25 km/条）；成渝未接全旅程实跑 | 城际目标未达 | 全段配方 + `corridor`/`world` 实跑 PASS |
| UE 地标导入 | `imported_assets.json`（02:52）仅 7 个 landmark 组；导入进行中（`wc-import-landmark4.log` 03:29、`wc-import-landmark5.log` 03:52，已见 `cq_cablecar_bridge` 导入完成）；`cc-chongqing.log` placed=3/6、`cc-chengdu.log` placed=3/8 | 实机 placed 数不足（6/6、6/6、8/8） | 导入全部 GLB + 合并清单 + 重编 C++ + 断言 placed=need、missing=0 |
| M4 bench | 未执行（旧 M3 bench 数据不适用） | 性能门槛未验收；系统需求只能标占位 | 6 组合全达门槛，记录 CSV/机器配置 |
| M4 打包 / verify_brand / 新包实跑 | 未执行；旧 r25 包已废弃 | 无可交付包 | `package.ps1` Dev+Shipping → `verify_brand` OK → 新包实跑 → 截图移出包 |
| 终版全量复跑 | 最新：`market` 03:38（market4）、`multistop` 03:47（multistop4）、`explore` 03:18、`career` 03:24；world 仅 `cc-chongqing` XL-A 首跑（PENDING）与 P1 `world` | 终版构建上的全量绿灯未齐 | 最终源码上按 §1.2 全部重跑并归档日志（含 `world`/`xian`/`chengdu`/`corridor`） |
| 截图目标 | `docs/screenshots` 仅 114–128（15 张）；目标新增 ≥40 张；18 张玩法实拍在 `artifacts/ue/` 未定号 | 交付物料不足 | lead 定号入库 + 终版重拍 + 16:9 商店图 |
| README | 仍为约 02:30 快照（9/19 等）；未含成都第 2 轮/新截图/最终 XL-A 数字 | 文档与终版不一致 | lead 在终版验收后同步 README |

### 3.2 明确不在本轮 / 不做（M4 不验收，商店页不得宣传）

- **真机安装器 / 卸载器 / 代码签名 / SmartScreen / 商店后台**：不做事；仅为 Development / Shipping 便携包形态。
- **干净机（未装 VS/UE）验证、Windows 10 实机兼容、低端硬件兼容**：本轮不保证，列为发布后/商业发行前必做。
- **联机 / Co-op / 排行榜 / 云存档 / Steam 集成 / 创意工坊**：不做。
- **主机 / 移动端 / 手柄 / 方向盘**：不做（仅键盘 + 鼠标）。
- **英文 UI / 多语言 / 配音**：不做（仅简体中文界面；英文商店文案待定稿）。
- **船 / 运河 / 旧山海城 / 山路 / 海岸 / 多地貌（雪原/高原）/ 旧 Web 原型**：已删除或归档（`legacy-shanhai-r25`），不属于 M4。
- **人工 QA 全流程（真实键鼠手玩、长时间稳定性、人耳音频）**：未执行；自动脚本只覆盖数据/状态机/固定路线。
- **4K / 超宽屏 / 全屏切换 / 改键 / 辅助功能**：未验收。
- **商业发行法务复核 / CC-BY 最终署名页 / 隐私政策 / EULA / 年龄分级**：原型阶段不做，商业发行前必做。

---

## 4. 签收（待终版填写）

| 角色 | 签收项 | 结论 |
|---|---|---|
| lead（发布负责人） | 全部 P0 项实跑/审图/bench/打包/品牌校验通过 | `〔FINAL: Go / No-Go〕`（当前 **No-Go**） |
| QA | §2 矩阵逐项勾选、§3 已知问题确认无遗漏 | `〔FINAL〕` |
| 发布负责人 | `STORE_PAGE` / `CHANGELOG` / `RELEASE_*` 的 `〔FINAL〕` 全部替换；定价/发售日/版本号定稿 | `〔FINAL〕` |

**当前结论（2026-12-22 03:50 HKT）**：**No-Go（非商业原型，未达可上架；用户暂不售卖）**。本清单中 ✅ 项为开发态已实跑证据；⬜/🟡/❌ 项在关闭前不得对外宣称已通过。
