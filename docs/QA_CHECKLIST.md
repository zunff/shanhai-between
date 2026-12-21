# M4 QA 矩阵与验收清单（QA_CHECKLIST）

> **项目**：《山海之间 · 中国公路模拟》M4「连续世界重构」（**0.9.0 原型版**）｜ **状态：非商业原型，未达可上架（No-Go），暂不售卖**
> **事实基线**：`main` @ `5f4b4ac`（代码/内容定稿）+ r26 打包（`pkg-dev.log`/`pkg-ship.log`）+ 本轮 release docs patch；2026-12-22 06:05 HKT（三城 XL-A + 19/19 地标 + 玩法 v4 + 走廊扩容 + highway 终版 bench + r26 打包/校验/冒烟 均已完成）
> **配套**：[`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md)、[`CHANGELOG.md`](CHANGELOG.md)、[`STORE_PAGE.md`](STORE_PAGE.md)、[`GAMEPLAY_M4_DESIGN.md`](GAMEPLAY_M4_DESIGN.md)、[`WORLD_CORE_NOTES.md`](WORLD_CORE_NOTES.md)、[`CORRIDOR_M4.md`](CORRIDOR_M4.md)、[`landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md)
> **旧版**：M3 QA 清单已归档 [`docs/legacy/QA_CHECKLIST.md`](legacy/QA_CHECKLIST.md)（tag `legacy-shanhai-r25`），不适用于 M4。
> **图例**：✅ 已执行且通过（有证据）｜ 🟡 进行中/部分证据 ｜ ⬜ 未执行/未验证 ｜ ❌ 不通过 ｜ 全部占位已清零

---

## 1. 环境、命令与脚本

### 1.1 构建 / 运行（同一时间只允许一个 UE 构建或一个 UnrealEditor 实例；先 `Get-Process UnrealEditor,UnrealEditor-Cmd,cl`）

```powershell
# 1) 构建编辑器（含 -game 实跑）
& 'C:\Users\zunff\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' ShanhaiEditor Win64 Development `
  -Project='C:\code\driver\unreal\Shanhai.uproject' -WaitMutex -FromMsBuild
# 期望最后一行 Result: Succeeded；终版构建：wc-build.log（05:18）、cx-build3.log（05:20）、cb-build.log（05:32）均 Succeeded

# 2) 运行自动脚本（通用模板）
& 'C:\Users\zunff\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' 'C:\code\driver\unreal\Shanhai.uproject' `
  -game -windowed -ResX=1440 -ResY=900 -nosplash -log `
  -abslog=C:\code\driver\artifacts\ue\<name>.log -ShanhaiScript=<script> -DisableAllScreenMessages
# 日志 artifacts/ue/<name>.log；截图 artifacts/ue/ue-*.png（1440×900）；退出码 0
```

- **脚本**：`world`、`chongqing`、`xian`、`chengdu`、`corridor`；`market`、`explore`、`career`、`multistop`；`bench`。
- **bench 参数**：`-ShanhaiScript=bench` + `-ShanhaiBenchScene=city|highway`、`-ShanhaiBenchPreset=high|medium|low`、`-ShanhaiBenchRepeats=N`（1–10，默认 2）、`-ShanhaiBenchSampleSeconds=N`（3–120，默认 25，warm-up 4.5 s）；矩阵 = 2 scene × 3 preset × repeats = 6 tasks/repeat。终版实测：1440×900 窗口、25 s × 2 repeats。
  - **bench 场景**：`city` = 重庆主城（`EnterWorldCity("chongqing")` + `WorldPlaceTruck(120, 1.85, 12)`，解放碑街区 S≈120–330）；`highway` = 渝陕走廊（`EnterWorldCorridor("chongqing_xian")` + `WorldPlaceTruck(2480, 2.15, 12)`，S=2480 位于渝北服务区之后、华蓥山隧道之前的开放高速段）。固定天气 0、追尾视角、不截图不存档；报告写 `artifacts/ue/`。
- **存档保护**：玩法脚本前/后备份并恢复 `Saved/shanhai_career.json*`；原档备份 `artifacts/ue/orig-save/`（`shanhai_career.json` 1,921 B、`shanhai_save.txt` 25 B；SHA-256 `72ABABD9…` 不变；`artifacts/` gitignore）。
- **r26 打包与品牌校验（已通过）**：`.\package.ps1`（Dev → `artifacts\package_r26_dev\Windows`）与 `.\package.ps1 -Config Shipping -Out artifacts\package_r26_ship`（→ `artifacts\package_r26_ship\Windows`）；`.\tools\win\verify_brand.ps1 -Out artifacts\package_r26_dev, artifacts\package_r26_ship -ExtractDir artifacts\ue\brand-verify -Version 0.9.0`（只读；日志 `artifacts\ue\verify-dev.log` / `verify-ship.log`，**均 OK、各 2/2 exe**）。工具注意：`package.ps1` 在 Windows PowerShell 5.1 下需 UTF-8 BOM 才能解析；本次打包时临时加 BOM、入库已恢复（发布说明注明）。
- **验收口径**：每脚本 0 Fatal / 0 Assertion / 0 Ensure / 0 Save failed；`[World][Assert] ... => PASS` / `[GC][x] RESULT: ALL PASS` 与 `DONE fails=0`。

### 1.2 脚本 → 证据 → 状态速查（截至 2026-12-22 06:05 HKT）

| 脚本 | 最新日志 | 结果 | 状态 |
|---|---|---|---|
| `chongqing` | `cc-chongqing2.log`（04:41）、`wc-chongqing-v3.log`（05:13） | `PASS (XL-A)`：23.27 km / 8 区 / 616 栋 / 121 塔 / 6 地标 6/6 / 35 停靠 / 8 zones；0 critical | ✅ |
| `xian` | `cx-xian2.log`（04:58）、`cx-xian3.log`（05:13） | `PASS (XL-A)`：24.77 km / 8 区 / 556 栋 / 98 塔 / 5 地标 5/5 / 32 停靠 / 8 zones；0 critical | ✅ |
| `chengdu` | `cc-chengdu-final.log`（04:51）、`cc-chengdu-final2.log`（05:13） | `PASS (XL-A)`：26.89 km / 8 区 / 642 栋 / 130 塔 / 8 地标 8/8 / 32 停靠 / 8 zones；0 critical | ✅ |
| `corridor` | `cb-corridor.log`（05:34，成渝）、`cb-world.log`（05:37，渝陕） | 成渝 16.38 km / 2 服务区 / 1 隧道 260 m / 1 大桥 280 m / 2 龙门架 → `PASS (full corridor)`；渝陕 17.04 km / 3 服务区 / 1 隧道 260 m / 1 大桥 280 m / 2 龙门架 / 1 地标（兵马俑）→ `PASS (full corridor)`；0 critical | ✅ |
| `world` | `cb-world.log`（05:35–05:37，走廊扩容后）、`wc-world-v4.log`（05:08） | 15 张（114–128 终版重拍）；journey 合成 52,628.4 m / 17 zones；重庆→走廊边界跨越 + 西安入城；0 critical | ✅ |
| `market` | `gc-market5.log`（04:04，39 s） | **ALL PASS**，43 PASS / 0 FAIL，0 critical | ✅ |
| `explore` | `gc-explore3.log`（04:11，72 s） | **ALL PASS**，47 PASS / 0 FAIL，0 critical | ✅ |
| `career` | `gc-career3.log`（04:13，104 s） | **ALL PASS**，50 PASS / 0 FAIL，0 critical | ✅ |
| `multistop` | `gc-multistop5.log`（04:05，61 s） | **ALL PASS**，22 PASS / 0 FAIL，0 critical | ✅ |
| `bench` | `wc-bench-clean.log`（05:21–05:28，city）+ `wc-bench-highway-final.log`（05:45–05:48，走廊扩容后 highway） | city 3 档 × run1/run2 全过；highway（17.04 km 布局）3 档 × run1/run2 全过；旧扩容前 highway 数据不再计入 | ✅ |
| 打包 + `verify_brand` + 新包实跑 | `pkg-dev.log` / `pkg-ship.log`、`verify-dev.log` / `verify-ship.log`、包内冒烟 | **Dev**：55 文件 / 2,523.9 MiB，`verify_brand` OK（2/2 exe），根启动器 `chongqing` → `PASS (XL-A)`（616 栋/35 停靠/6 地标，14 图），0 critical；**Shipping**：39 文件 / 2,312.2 MiB，`verify_brand` OK（2/2 exe），根启动器 `world` → 15 图（含抵西安），0 critical；两包 `Licenses\Fonts` 5 / `Content\Fonts` 8 / `NOTICES.txt` 11,971 B 含 OFL；产物已清 | ✅ |

---

## 2. M4 QA 矩阵

### 2.1 构建与世界核心（W）

| ID | 检查项 | 执行方式 | 证据 / 结果 | 状态 |
|---|---|---|---|---|
| W-01 | 编辑器构建（Development） | Build.bat | `wc-build.log` 05:18、`cx-build3.log` 05:20、`cb-build.log` 05:32 均 `Result: Succeeded`；r26 打包构建亦通过（`pkg-dev.log` 05:51:10–05:54:46、`pkg-ship.log` 05:55:10–05:59:09：cook + stage/pak/archive + 品牌） | ✅ |
| W-02 | 连续世界 journey：同一会话 重庆→渝陕→西安、无加载屏；分区 BUILD/UNLOAD | `-ShanhaiScript=world`；`cb-world.log` | `route composed: kind=journey length=52628.4m ctrl=405 zones=17`（CQ 8 + 渝陕 3 + XA 8）；`BUILD corridor:chongqing_xian:s1/s2`、`journey boundary crossed: S=23445.0`、`UNLOAD city`、`BUILD city:xian`；0 critical。注：脚本在走廊驶入后传送至西安 portal 入城（非全程 52.6 km 连续手驾） | ✅ |
| W-03 | 主菜单 3 态 + 城市选择 + 两条线路 + 每日/继续/车库/设置入口 | `world` 前 3 张 | `docs/screenshots/114–116`（重拍）；`FWorldMenuLayout` 命中盒 | ✅ |
| W-04 | 多街区（district）zone 流式：≤2 相邻区活跃、320 m 预建 / 130 m 卸载；三城均 8 区 | 三城日志 `[World][Stream]`、`[World][Assert]` | 三城 `zonesBuilt=8`；`wc-world-v4`/`cb-world` journey 17 zones 自动流式；0 重复统计（`e4911b2`） | ✅ |
| W-05 | 三城 + 双走廊 XL-A / full corridor 断言 | `chongqing`/`xian`/`chengdu`/`corridor`/`world` | 三城 `PASS (XL-A)` 见 §2.2；两走廊 `PASS (full corridor)` 见 §2.3；0 critical | ✅ |
| W-06 | 反向行驶 / 反向旅程（成渝→重庆、西安→重庆、成都出发） | 代码支持反向（`ComposeWorldRoute`）；未单独实跑 | 本轮仅实跑 重庆→西安 journey 与双向 `corridor`；反向旅程未单独实拍验证 | ⬜ 未验证（非阻断原型，列 §3） |
| W-07 | 地标 GLB 落位：缺件跳过不崩；三城 `placed=need, missing=0` | 三城日志 `[World][Landmark] placed/missing` | 21 个 landmark 组已导入（含别名）；重庆 `placed=6/6`、西安 `placed=5/5`、成都 `placed=8/8`；走廊 `xa_bingmayong` placed；`missing=0` | ✅ |
| W-08 | 探索事件接线 `NotifyVisit/NotifyRoad/NotifyStop/NotifyLandmark` 写档 + toast | `world`/`explore` + 截图 | `explore` 47 PASS 覆盖 3 城 20 官方地标/到访/道路/停靠点通知幂等；world 巡拍触发地标发现；截图 146/147 | ✅ |
| W-09 | 世界运行稳定性 | 全部 world 脚本 | `cc-chongqing2`、`wc-chongqing-v3`、`cx-xian2`、`cx-xian3`、`cc-chengdu-final`、`cc-chengdu-final2`、`cb-world`、`cb-corridor`、`wc-world-v4`：0 Fatal / 0 Assertion / 0 Ensure / 0 Save failed（`multistop` 03:02 HISM 断言已于 `4bf9f01` 修复、之后未复现） | ✅ |
| W-10 | 旧世界/旧模式下线 | `git grep` + 运行菜单/脚本 | `4bf9f01` 删除 `ShanhaiCanal.cpp`、`ShanhaiCity.cpp`、旧 builders；`EShanhaiMode` 仅 `Truck`；旧场景仅存于 tag `legacy-shanhai-r25` | ✅ |

### 2.2 城市：重庆 / 西安 / 成都（CQ / XA / CD）

| ID | 检查项 | 证据 / 结果 | 状态 |
|---|---|---|---|
| CQ-01 | 重庆 XL-A：路网 / 街区 / 建筑 / 停靠 / 地标 / 0 缺件 | `cc-chongqing2.log`（04:41）与 `wc-chongqing-v3.log`（05:13）均：`roadKm=23.27 districts=8 buildings=616 scanned=246 towers=121 landmarks=6 (GLB placed=6 missing=0, need 6) stops=35/35 people=3581 vehicles=1157 lights=275 zonesBuilt=8 maxBuildMs=681/1222 => PASS (XL-A)`；0 critical；`docs/CITY_CHONGQING_M4.md` | ✅ |
| CQ-02 | 重庆 6 地标落位/机位/夜景 | 6/6 GLB lead PASS；placed 6/6；截图 150–154（解放碑/洪崖洞/来福士·朝天门/索道·东水门大桥/盘龙立交）+ 129–131、139；`install` 21 组含 `cq_*` 6 组 | ✅ |
| CQ-03 | 重庆 3 独有机制（山城坡道 / 两江夜景急送 / 火锅生鲜冷链） | 配方 `Mechanics` + 特色单（`feat_cq_hyd_night` 等）+ `multistop` 实跑 3 站；机制物理/经济未独立脚本验收（列 §3） | 🟡 数据/特色单 ✅；机制终验 ⬜ |
| XA-01 | 西安 XL-A | `cx-xian2.log`（04:58）与 `cx-xian3.log`（05:13）均：`roadKm=24.77 districts=8 buildings=556 scanned=147 towers=98 landmarks=5 (GLB placed=5 missing=0, need 5) stops=32/32 people=3092 vehicles=589 lights=275 zonesBuilt=8 maxBuildMs=1108/1755 => PASS (XL-A)`；最终源码 = 大雁塔 −62 版 `924f2b0`（revert `c1ed1e2`），与 `cx-xian3` 一致；`d577d0f`；另 `cx-xian4.log` 557 栋为实验机位版，不采用 | ✅ |
| XA-02 | 西安 5 地标（永宁门/钟楼/鼓楼/回民街/大雁塔）+ 临潼兵马俑（走廊） | 5/5 城内 placed、SOP 5/5 PASS（大雁塔/城墙/钟鼓楼/回民街 R2/兵马俑 R2）；兵马俑在渝陕走廊 S=13700 Lat=24 落位（`cb-world` `placed xa_bingmayong`）；截图 155–159、132、136；`xa_datangu` 未做、不在清单 | ✅ |
| XA-03 | 西安 3 独有机制（古城墙环线 / 文物易碎专运 / 文旅夜游线） | 配方 `Mechanics` + 特色单（`feat_xa_ruins`/`feat_xa_huimin`/`feat_xa_bingmayong`/`feat_xa_dayanta`）；未独立脚本验收（列 §3） | 🟡 数据 ✅；机制终验 ⬜ |
| CD-01 | 成都 XL-A | `cc-chengdu-final.log`（04:51）与 `cc-chengdu-final2.log`（05:13）均：`roadKm=26.89 districts=8 buildings=642 scanned=197 towers=130 landmarks=8 (GLB placed=8 missing=0, need 8) stops=32/32 people=3916 vehicles=1141 lights=275 zonesBuilt=8 maxBuildMs=2952/4039 => PASS (XL-A)`；0 critical；`docs/CITY_CHENGDU_M4.md` | ✅ |
| CD-02 | 成都 8 地标（宽窄/熊猫/锦里/春熙/天府/环球/草堂/安澜） | 8/8 GLB lead PASS（R2 `cdba091` + `d6ff7e8`）；placed 8/8；截图 160–164、133–135、138；`cd_anlan_bridge` webp→JPEG 修复后导入成功 | ✅ |
| CD-03 | 成都 3 独有机制（川西平原绿道环线 / 川味美食专送 / 熊猫文旅线） | 配方 `Mechanics` + 特色单（`feat_cd_panda`/`feat_cd_hotpot`/`feat_cd_global`/`feat_cd_caotang`）；未独立脚本验收（列 §3） | 🟡 数据 ✅；机制终验 ⬜ |
| CITY-UI | 城市 HUD、停靠位光带、河带/地标让位 | 150–164 三城 15 张实机（1440×900）+ 129–139；lead 选号入库 | ✅ |
| CITY-GAP | 已知问题：大雁塔街景机位受左上 HUD 遮挡（round-3 +62 实验已 revert、未重拍）；多停靠进行中左上旧「剩余 km」 | `d577d0f`、`GAMEPLAY_M4_DESIGN.md` §13 已知遗留 | ⚠️ 记录在案（不阻断原型） |

### 2.3 城际走廊（COR）

| ID | 检查项 | 证据 / 结果 | 状态 |
|---|---|---|---|
| COR-01 | 渝陕 G65：15–25 km、服务区、隧道、大桥、龙门架、兵马俑地标位 | `cb-world.log`（05:37）：`corridor=chongqing_xian roadKm=17.04 features=8 (services=3 tunnels=1 bridges=1 gantries=2 landmarks=1) stops=3 vehicles=6 people=10 lights=21 zonesBuilt=2 maxBuildMs=50 => PASS (full corridor)`；17,043.5 m / 299 控制点 / 3 区；服务区 渝北/华蓥山/临潼；华蓥山隧道 260 m；嘉陵江特大桥 280 m；兵马俑 S=13700 Lat=24（`placed xa_bingmayong`）；3 停靠；0 critical；`docs/CORRIDOR_M4.md` | ✅ |
| COR-02 | 成渝 G85：15–25 km、成都↔重庆、服务区/沱江特大桥/缙云山隧道/龙门架 | `cb-corridor.log`（05:34）：`corridor=chengdu_chongqing roadKm=16.38 features=6 (services=2 tunnels=1 bridges=1 gantries=2 landmarks=0) stops=2 ... zonesBuilt=3 maxBuildMs=70 => PASS (full corridor)`；16,382.6 m / 287 控制点 / 3 区；大足/内江服务区；缙云山隧道 260 m；沱江特大桥 280 m；2 停靠；0 critical | ✅ |
| COR-03 | 双向可开 + 跨城长途单 + 服务区停靠/时限/货损 | `market5` PASS 覆盖走廊单（`bLongHaul` 仅走廊）；`corridor` 进出场自动 `EnterWorldCorridor`；双向实跑/长途实跑未单独验收（列 §3） | 🟡 数据 ✅；双向实跑 ⬜ |
| COR-04 | 服务区/隧道/大桥视觉与机位（`corridor` 自动机位 14 个：service S0+70 / tunnel 中点 / bridge 中点+20 / gantry S0+8 / landmark S0−12；`world` 数据驱动机位） | `cb-corridor.log` 产出 14 张 `artifacts/ue/ue-wc-corridor-01..14-*.png`（05:33–05:34）；`cb-world` 15 张 `ue-wc-*.png` 重拍；`docs/screenshots` 123–125、136–137 已更新；已知：`corridor` 的 S0−12 兵马俑机位只拍到高速/松林，`world` 13632 机位仅右上可见入口牌/馆体轮廓（`CORRIDOR_M4.md` §8.4）；成渝 minR≈97 m（渝陕 127 m） | ✅ 实拍/记录；已知局限 |

### 2.4 玩法（G：market / explore / career / multistop）

| ID | 检查项 | 执行方式 / 证据 | 状态 |
|---|---|---|---|
| G-M01 | 市场 16 条动态单：唯一/去重/1-2-3 站/城市袋/确定性/刷新/换单/筛选排序/仅可接 | `gc-market5.log`（04:04，39 s）：43 PASS / 0 FAIL，`DONE fails=0` / `RESULT: ALL PASS` | ✅ |
| G-M02 | 每日挑战：同日固定 3 单、跨日不同、+35/30/40% 奖励、连签/断签/全清、重跑不发额外奖、`SetDateOverride` | `market5` 断言（`BestStreak=3 AllDone=3 DoneDays=3` 等） | ✅ |
| G-M03 | 特色 15 张：1–3 站、12 货类、城市分布、`bLongHaul` 仅走廊、三城停靠顺序（CQ 35 / XA 31 城 + 走廊 `xa_linTong` / CD 32） | `market5` + `ShanhaiMarket.cpp::FeaturedContracts()` | ✅ |
| G-M04 | 刷新：完成一单只换 1 条（其余 15 条 id 不变）、回车库 ≥120 s 全量、10 分钟、新的一天 | `market5` 断言 | ✅ |
| G-M05 | 筛选/排序/滚动/详情/接单 UI 不溢出 | `market5` 截图 140–142（已入 `docs/screenshots`）；lead 选号；真实鼠标键盘人工 QA 未做（§3） | ✅ 自动/截图；人工 QA ⬜ |
| G-E01 | 探索度四维（道路 20/地标 35/停靠 20/合同 25）→ 60%→100%；通知幂等 | `gc-explore3.log`（04:11，72 s）：47 PASS / 0 FAIL，ALL PASS | ✅ |
| G-E02 | 城市 mastery 铜≥25 / 银≥55 / 金≥80；城市名片四维/总览 | `explore3` 断言 + 截图 146 | ✅ |
| G-E03 | 23 成就全部可达（旧 11 + 新 12；5 组；`canal_clean` 已随运河移除） | `explore3` 47 PASS 覆盖（含 `three_cities`/`landmark_all`/`explore_100`/`daily_streak3`/`intact10`/`three_star_master`/`night_owl` 等）+ 截图 147 | ✅ |
| G-E04 | 成就页 5 组 2 列滚动、进度条、解锁态；城市名片 3 卡 | 截图 146/147；人工滚动体验未 QA（§3） | ✅ 截图；人工 ⬜ |
| G-C01 | 经营：4 车购买/切换/未拥有拒绝/重复购买拒绝、载重门槛、油耗/速度系数 | `gc-career3.log`（04:13，104 s）：50 PASS / 0 FAIL，ALL PASS | ✅ |
| G-C02 | 3 城车库购入/升级；6 司机雇佣/指派/被动收入；贷款/信用额度/利息/还款；声望/公司等级；对应成就 | `career3` 金额精确断言；12 单首车首司机可负担 | ✅ |
| G-C03 | 车库经营页：3 城切换、卡车、司机、财务、公司；1440×900 不溢出 | 截图 148/149；人工 QA 未做（§3） | ✅ 截图；人工 ⬜ |
| G-S01 | 多停靠 3 站实跑：① pickup E → ② transfer E → ③ dropoff E → 结算 3★=4965；HUD 站点条/下一站/E 胶囊 | `gc-multistop5.log`（04:05，61 s）：22 PASS / 0 FAIL，ALL PASS；重庆 XL-A 3 站（S=3780→6760→18100）；截图 143–145 | ✅ |
| G-S02 | 多停靠边界：跳站 E 无效、未到圈 E 无效、高速 E 无效、顺序强制、低速 ≤1.8 m/s；跨站货损/时限累计；最后一站才结算；2 站/1 站兼容 | `multistop5` 断言（2 站损坏单 2★；1 站动态单 成都 XL-A S=1303…） | ✅ |
| G-S03 | 多站奖励（2 站 6% / 3 站 15%）、每日奖励只发一次、司机收入、利息 | `multistop5` + `career3` + `market5` | ✅ |
| G-X01 | 三城独有机制（坡道/夜送/冷链；环线/文物/夜游；绿道/美食/熊猫）与 12 货类/三星/货损平衡 | 数据/文案/特色单已入；无独立脚本；真实手玩未验收（§3） | 🟡 数据 ✅；机制终验 ⬜ |

### 2.5 存档 v4 / 旧档不崩（S）

| ID | 检查项 | 证据 / 结果 | 状态 |
|---|---|---|---|
| S-01 | 新档 v4：`Money=17156, Level=1, XP=0, OwnedTrucks={sh_light}, CurrentTruck=sh_light, GaragesV4={chongqing\|1}, CreditScore=600, Reputation=0` | `market5`/`explore3`/`career3` 起始断言；`GAMEPLAY_M4_DESIGN.md` §13 | ✅ |
| S-02 | v4 写出 → 读回逐字段一致；探索/成就/车库/司机/贷款/市场刷新状态持久化 | `explore3`（Save→LoadOrMigrate 一致）+ `career3` + `market5` | ✅ |
| S-03 | 旧 v1/v2/v3 档：**不迁移**，归档 `shanhai_career_legacy_v{1,2,3}.json`、返回全新 v4（17156 / Lv1 / 0 成就 / 探索 0）、不崩 | `GAMEPLAY_M4_DESIGN.md` §13；`explore3` 旧档断言（`Report.bMigratedLegacy=true`） | ✅ |
| S-04 | 损坏主档 → `.corrupt`；合法 v4 `.bak` 可恢复，否则新档；不写坏旧文件 | `GAMEPLAY_M4_DESIGN.md` §13；`explore3`/`ShanhaiCareer::LoadOrMigrate` 断言 | ✅ |
| S-05 | 原档 `artifacts/ue/orig-save/` 保护（SHA-256 `72ABABD9…` 不变）+ 脚本跑前/后还原 `Saved/shanhai_career.json*` | `artifacts/ue/orig-save/` 存在（1,921 B / 25 B）；脚本 harness 备份恢复；`wc-bench-clean` 不存档 | ✅ |

### 2.6 性能 / bench（P）

| ID | 检查项 | 执行方式 / 证据 | 状态 |
|---|---|---|---|
| P-01 | bench 矩阵 6 组合（city/highway × High/Medium/Low；2 repeats × 25 s 采样；warm-up 4.5 s） | `-ShanhaiScript=bench`；`wc-bench-clean.log`（05:21–05:28，city，干净机）；`wc-bench-highway-final.log`（05:45–05:48，highway，走廊扩容后 17.04 km 布局、最终二进制、单进程）；1440×900 窗口 | ✅ city + highway 全过 |
| P-02 | 门槛：**High avg≥60 / 1% low≥30 / p99≤40 ms；Medium avg≥90；Low avg≥120**（`MULTICITY_MASTER_PLAN.md` §2.7） | 见下表；city 与 highway（17.04 km 布局）共 12 行全部达标 | ✅ |
| P-03 | bench 场景 = 重庆主城（city S=120）+ 渝陕走廊（highway S=2480） | 代码 `ShanhaiAuto.cpp`；`wc-bench-clean.log` `world=city:chongqing s=120.0`；`wc-bench-highway-final.log` `-ShanhaiBenchScene=highway`，S=2480 位于扩容后渝北服务区之后、华蓥山隧道之前的开放高速段 | ✅ |
| P-04 | zone 构建/点光/塔楼预算；三城 `maxBuildMs` | 终版：重庆 681–1222 ms、西安 1108–1755 ms、成都 2952–4039 ms（首建/含加载），均 8 zones、lights=275；走廊 50–70 ms | ✅ |
| P-05 | 1080p 实机观感与高画质默认 | bench 为 1440×900 窗口（16:10）；r26 包在 1440×900 窗口冒烟通过；1080p 全屏与 16:9 观感未单独测 | 🟡 发布前可测（非阻断） |

**bench 终版数据**（测试机：Intel Core i3-14100F / 16 GB / NVIDIA GeForce RTX 3050 / Windows Server 2022 26H2（干净机）；1440×900 窗口、25 s × 2 repeats、warm-up 4.5 s）

| 场景 / 档位 | run | 平均 fps | 1% low fps | p99 ms | 门槛判定 | 日志 |
|---|---|---|---|---|---|---|
| city / High | run1 | **99.3** | **60.6** | **14.35** | ✅（≥60 / ≥30 / ≤40） | `wc-bench-clean.log` |
| city / High | run2 | **96.2** | **50.3** | **15.68** | ✅ | `wc-bench-clean.log` |
| city / Medium | run1 | **106.2** | **60.9** | **13.85** | ✅（≥90） | `wc-bench-clean.log` |
| city / Medium | run2 | **105.8** | **67.6** | **13.13** | ✅ | `wc-bench-clean.log` |
| city / Low | run1 | **133.7** | **59.2** | **11.58** | ✅（≥120） | `wc-bench-clean.log` |
| city / Low | run2 | **128.3** | **69.3** | **11.86** | ✅ | `wc-bench-clean.log` |
| highway / High | run1 | **114.1** | **99.8** | **9.77** | ✅ | `wc-bench-highway-final.log` |
| highway / High | run2 | **106.3** | **55.3** | **14.28** | ✅ | `wc-bench-highway-final.log` |
| highway / Medium | run1 | **110.0** | **44.0** | **16.78** | ✅ | `wc-bench-highway-final.log` |
| highway / Medium | run2 | **115.0** | **71.2** | **12.26** | ✅ | `wc-bench-highway-final.log` |
| highway / Low | run1 | **137.9** | **66.2** | **11.64** | ✅ | `wc-bench-highway-final.log` |
| highway / Low | run2 | **140.8** | **57.4** | **12.30** | ✅ | `wc-bench-highway-final.log` |

> 说明：`highway` 为**走廊扩容后 17.04 km 渝陕走廊布局**、最终二进制、单进程、正常 1440×900 窗口采集（`wc-bench-highway-final.log`，05:45–05:48）；全部过门槛。旧 `wc-bench-clean.log`（05:21–05:28）的 highway 数据为扩容前布局（且 run1 受外部收尾 run 并发污染无效），**均不计入终版**、仅作历史参考；`city` 数字仍取 `wc-bench-clean.log`。`qa` 无需再 patch 本表。

### 2.7 UI / 截图（UI）

| ID | 检查项 | 证据 / 结果 | 状态 |
|---|---|---|---|
| UI-01 | 1440×900 下市场/每日/特色/多停靠 HUD/结算/探索成就/车库经营/世界菜单无溢出、重叠、截断 | 截图 114–164（51 张）已入库；140–149 玩法 10 张（市场 3 / 多停靠 3 / 探索成就 2 / 车库 2）；150–164 三城 15 张；lead 审图选号 | ✅ 截图/审图；人工键盘 QA ⬜ |
| UI-02 | 中文字体（Noto Sans SC / LXGW WenKai，OFL）可读；无旧系统字体 | 截图文字清晰；r26 两包一致：`Windows\Licenses\Fonts\` 5 文件（OFL.txt、NotoSansSC-OFL.txt、LXGWWenKai-OFL.txt、README.md、SHA256SUMS.txt）、`Windows\Shanhai\Content\Fonts\` 8 文件、`NOTICES.txt` 11,971 B 已追加 UI FONTS/OFL 段；无旧中文字体 | ✅ |
| UI-03 | `docs/screenshots/` 新增 ≥40 张（1440×900）且编号连续 | **51 张（114–164）**：114–128 连续世界/菜单（15）、129–139 跨城/地标/夜景（11）、140–149 玩法 UI（10）、150–164 三城 XL-A（15）；1440×900 | ✅ |
| UI-04 | 16:9 商店截图 1920×1080（Key Art + 实机） | **未制作**（现有为 1440×900 16:10；16:9 商店图列入 §3 未完成/非本轮） | ⬜ 未制作 |
| UI-05 | 鼠标/键盘交互（市场行点击、滚动、Tab/筛选、车库按钮、停靠 E）；无死键/错位 | 自动脚本覆盖数据/状态机与 E 交互；真实键鼠全流程未做（§3） | ⬜ 未做 |
| UI-06 | 已知 UI 问题：大雁塔机位 HUD 遮挡；多站进行中左上旧「剩余 km」 | `d577d0f`、`GAMEPLAY_M4_DESIGN.md` §13 | ⚠️ 记录（非阻断） |

### 2.8 地标复刻 SOP（LM）

| ID | 检查项 | 证据 / 结果 | 状态 |
|---|---|---|---|
| LM-01 | 每件 6 项齐全：参考图（≥1–2，hero≥3）+ SOURCES、`_plan.md`、GLB + previews + manifest/SOURCES、`_review.md` PASS、`_compare.png` | `SOP_STATUS.md`（05:24）：**19/19 PASS**——重庆 6/6、西安 5/5（大雁塔/城墙+永宁门/钟楼+鼓楼/回民街/兵马俑）、成都 8/8；`xa_datangu` 未做不在清单 | ✅ |
| LM-02 | lead 看图核验才计；FAIL 重做并记录轮次 | 19/19 全部 lead 逐张看 compare 核验并进 README；来福士/大雁塔/钟鼓楼/成都 8/回民街/兵马俑等 2 轮+（R1 FAIL→整改→PASS） | ✅ |
| LM-03 | 规格：米制、底 z=0、+Y、贴图 ≤1024²（hero 局部另说明）、单件 ≤80 MB、可导入 UE | 已交付 26 个 GLB 文件（含别名）；最大 `xa_bingmayong` 48.7 MB（SOP 记录 51.1 MB，含别名同步后磁盘 48.7 MB）；成都 `cd_jinli` 30.6 MB 等；均 ≤80 MB；previews 74 张 | ✅ |
| LM-04 | 对比图质量：左参考右复刻、标题/来源/标注无重叠、无低模/沙盘/霓虹不符参考；水印清理 | **22 张 compare**：重庆 6、西安 8（`xa_bell_drum_tower` / `xa_drum_tower` / `xa_giant_pagoda` / `xa_citywall` / `xa_huiminjie` / `xa_muslim_street` / `xa_bingmayong` / `xa_terracotta`）、成都 8；回民街/兵马俑 R2 已换 clean 参考；回民街 compare 左下 2 张 Alamy 水印参考待替换（SOP 备注） | ✅ |
| LM-05 | README「地标复刻：参考图 vs 复刻」19/19 全部收录 | README 终版已同步（`5b714e1`，05:55 HKT）：地标章节 19/19 PASS + 顶部进度表/三城/走廊/bench/r26 包/No-Go 状态 | ✅ |
| LM-06 | UE 导入：21 个 landmark 组（含别名）齐全、清单合并、`placed=need, missing=0` | `imported_assets.json` 21 个 `landmark/*` 组（CQ 6 / CD 8 / XA 7 含别名）；`xa_bingmayong` R2 48.7 MB 已重导（`wc-import-bingmayong2.log` 05:29）；三城 placed 6/6、5/5、8/8；走廊 placed `xa_bingmayong` | ✅ |
| LM-07 | 素材台账：`FAB_SCANS.md` M4 批次、`ASSET_SOURCES.md` M4 概览、各城 SOURCES 逐件来源/许可/用途；raw 不入库；参考图不进 GLB | 11 件 Fab（3 件最终采用：terracotta_warrior / kneeling archer / stone_carved_lion；其余 8 件候选未采用）；mint.gg CC0、Poly Haven CC0、旧 19 件 Megascans、自建套件登记齐全 | ✅ |
| LM-08 | 真实地标/许可风险披露 | `STORE_PAGE.md` §5、`SOURCES.md`：暂不售卖仅原型；商业发行前复核图像/建筑/商标/CC-BY 署名 | ✅ 披露；法务复核 ⬜（商业发行前） |

### 2.9 发布工程 / 品牌（R）

| ID | 检查项 | 执行方式 / 证据 | 状态 |
|---|---|---|---|
| R-01 | Dev 包 `package.ps1` → `artifacts\package_r26_dev\Windows\Shanhai.exe`；文件数/体积/耗时/清理 | **55 文件 / 2,646,506,088 B = 2,523.9 MiB（≈2.65 GB）**；Engine 27 + Shanhai 19 + Licenses 5 + 根 4；根 `Shanhai.exe` 启动器 ~298 KB（品牌化后）+ `Shanhai\Binaries\Win64\Shanhai.exe` 352 MB；05:51:10–05:54:46（3 分 36 秒；cook 75.8 s；`pkg-dev.log`）；清 `Windows\artifacts\` 与 `Windows\Shanhai\Saved\` 后计数；无 `Saved\`/`artifacts\` | ✅ |
| R-02 | Shipping 包 `package.ps1 -Config Shipping -Out artifacts\package_r26_ship` | **39 文件 / 2,424,494,856 B = 2,312.2 MiB（≈2.42 GB）**；Engine 11 + Shanhai 19 + Licenses 5 + 根 4；根启动器 ~298 KB + `Shanhai\Binaries\Win64\Shanhai-Win64-Shipping.exe` 179.7 MB；05:55:10–05:59:09（3 分 59 秒；`pkg-ship.log`）；已清运行产物 | ✅ |
| R-03 | `verify_brand.ps1`：版本/产品/公司/版权/图标/PE 回读一致 | **Dev OK（2 个 exe 全部通过）**（`verify-dev.log`）；**Shipping OK（2 个 exe 全部通过）**（`verify-ship.log`）；版本 0.9.0（FileVersion 0.9.0.0 / ProductVersion 0.9.0）、产品 `山海之间 / Shanhai Between`、公司 Shanhai Workshop、描述「山海之间 · 中国公路模拟」（launcher 为「山海之间 · 启动器」）、图标 9 帧 16–256 与 `app.ico` 逐字节一致、PE32+ 通过；`verify_brand.ps1` 预期描述已随 `83bf8a5` 改为 truck-only | ✅ |
| R-04 | 新包实跑：Dev/Shipping 核心脚本 0 critical；测试档清理、截图移出包 | **Dev**：根启动器 `Windows\Shanhai.exe -windowed -ResX=1440 -ResY=900 -nosplash -ShanhaiScript=chongqing` → `[World][Assert] city=chongqing roadKm=23.27 districts=8 buildings=616 scanned=246 towers=121 landmarks=6 (GLB placed=6 missing=0, need 6) stops=35/35 ... maxBuildMs=404 => PASS (XL-A)`，0 Fatal/Assertion/Ensure/Save failed，14 张 `ue-wc-chongqing-01..14`；**Shipping**：根启动器 `... -ShanhaiScript=world` → 跑完退出，15 张 `ue-wc-01..15`（含 `15-journey-xian-arrival.png`；Shipping 无日志为预期）；两包运行产物已清 | ✅ |
| R-05 | 版本号统一（`ProjectVersion` / 菜单 / exe 资源 / STORE / CHANGELOG） | **0.9.0** 全链路一致：`DefaultGame.ini`、包内 exe 资源（FileVersion 0.9.0.0 / ProductVersion 0.9.0，verify 回读）、STORE_PAGE、CHANGELOG、RELEASE；非 1.0 正式发售 | ✅ |
| R-06 | 许可/OFL 随包：`Content/Fonts`、`Licenses/Fonts`、`NOTICES.txt`；无旧中文字体 | 两包一致：`Licenses\Fonts\` 5 文件（OFL.txt / NotoSansSC-OFL.txt / LXGWWenKai-OFL.txt / README.md / SHA256SUMS.txt）、`Content\Fonts\` 8 文件、`NOTICES.txt` 11,971 B 已追加 UI FONTS/OFL 段；无旧中文字体 | ✅ |
| R-07 | 普通 Win10/11 干净机、安装器、签名、商店后台 | 不在本轮范围（§3）；bench 为干净机（Windows Server 2022 26H2）；r26 便携包在目标机冒烟通过 | ⬜ 不做 |
| R-08 | git：只提交本人文档；无 artifacts/Content/Saved；push 后 `git ls-remote origin main` 核对 | 本次 release 文档提交（`docs(M4): ...`，只 add 5 个 docs）；`artifacts/package_r26_*` 不入库；`git -c http.version=HTTP/1.1 ls-remote origin main` 核对 | ✅ |

---

## 3. 已知未验证 / 未完成 / 不在本轮范围（**不得写成已通过**）

| 项 | 事实（06:05 HKT） | 关闭条件 / 备注 |
|---|---|---|
| r26 Dev/Shipping 打包 + `verify_brand` + 新包实跑 | ✅ **已完成**（已从 §3 关闭，详见 §2.9 R-01..R-06）：Dev 55 文件 / 2,523.9 MiB（3 分 36 秒）；Shipping 39 文件 / 2,312.2 MiB（3 分 59 秒）；`verify_brand` 两包各 OK（2/2 exe）；冒烟 Dev `chongqing` PASS（14 图）/ Shipping `world` 15 图；两包 OFL 字体/`NOTICES.txt` 合规一致 | 已关闭。剩余非阻断见下 |
| 走廊扩容后 highway bench 复测 | ✅ **已完成**：`wc-bench-highway-final.log`（05:45–05:48，17.04 km 最终布局、单进程、最终二进制）3 档 × run1/run2 全过门槛（High 114.1/106.3、Med 110.0/115.0、Low 137.9/140.8 avg；1% low 99.8/55.3、44.0/71.2、66.2/57.4；p99 9.77/14.28、16.78/12.26、11.64/12.30）。旧 `wc-bench-clean` 的 highway 不再计入 | 已关闭（不再列未验证） |
| 走廊机位/截图（已定稿） | 114–128 = 扩容后 `cb-world` 终拍（05:35–05:37）；136 = `ue-wc-corridor-07-cor_lintong_terracotta`（S0−12 只见高速/松林——临潼地标在服务区旁、此机位未入画；外景见 world 12 / 馆体被树挡一角；坑内军阵见 previews/compare）；137 = `ue-wc-corridor-11-cor_chengyu_bridge`；走廊 14 张 `ue-wc-corridor-01..14` 在 `artifacts/ue/`（不入 docs/screenshots 名额，51 张定稿） | 已定稿；临潼未入画为已知局限 |
| README 同步 | ✅ 已关闭：README 已同步 M4 终版（`5b714e1`，05:55 HKT：三城 XL-A / 走廊 17.04+16.38 km / 19-19 地标 / 4 玩法 / bench 6-6 / r26 包与冒烟 / No-Go 差距）；`CITY_*_M4.md` 以各城最终文档为准 | 已关闭（不再列未验证） |
| 三城独有机制（坡道物理/时段/货损等） | 仅有配方 `Mechanics` + 文案 + 特色单；无独立自动断言；真实手玩未验收 | 列为后续迭代/手玩 QA |
| 反向旅程 / 成渝出发/到达实跑 | `corridor` 双向 `EnterWorldCorridor` 已实跑；`journey` 只演示 重庆→西安（脚本在西安 portal 传送入城）；成渝作为 journey 两端未单独实跑 | 可选补验 |
| 真实键鼠人工 QA / 长时间稳定性 | 未执行（自动脚本只覆盖数据/状态机/固定路线）；`multistop` 仅自动 E 交互；r26 包仅跑 2 个冒烟脚本 | 发布前建议 1 轮手玩；非本轮阻断原型 |
| 普通 Win10 干净机 / 低端硬件 | 未测（bench 为 Windows Server 2022 26H2 干净机；r26 包在目标机冒烟） | 商业发行前 |
| 16:9 商店截图（1920×1080）/ Logo / 胶囊图 / Key Art / 预告片 / Press Kit | **未制作**；现有 51 张为 1440×900（16:10）；应用图标已有 | 商业物料阶段；不阻断原型 |
| 安装器 / 卸载器 / 代码签名 / SmartScreen / 干净机 Win10 / 商店后台 | 不做；仅便携包（r26 Dev/Shipping）；无法律复核、无联机、无英文 UI、无手柄/方向盘、无主机/移动端 | 商业发行前必做 |
| 已知体验/表现问题 | 大雁塔（`xa_dayanta`）街景机位受 HUD 遮挡（+62 实验已 revert、未重拍）；多停靠左上旧「剩余 km」；成渝 minR≈97 m（渝陕 127 m）；临潼兵马俑 corridor 机位未入镜；回民街 compare 左下 2 张 Alamy 水印参考待换 clean 图；`xa_datangu` 未做不在清单 | 记录在案；可选迭代 |

**明确不在本轮 / 不做**：联机 / Co-op / 排行榜 / 云存档 / Steam 集成 / 创意工坊；主机 / 移动端 / 手柄 / 方向盘；英文 UI / 多语言 / 配音；船 / 运河 / 旧山海城 / 山路 / 海岸 / 多地貌 / 旧 Web 原型（已删/归档 `legacy-shanhai-r25`）；4K / 超宽屏 / 改键 / 辅助功能；商业法务（EULA/隐私政策/年龄分级/CC-BY 最终署名页）。

---

## 4. 签收

| 角色 | 签收项 | 结论 |
|---|---|---|
| lead（发布负责人） | 三城 XL-A/走廊/19 地标/玩法 4 脚本/bench/打包/品牌校验/新包实跑 | **尚未完成 Go 复签**；当前 **No-Go（非商业原型，未达可上架；暂不售卖）**；三城/走廊/19 地标/玩法/bench（含 highway 终版）/r26 打包 + verify_brand + 新包冒烟 + README 终版均已通过；剩余 Go 复签、用户同意可售卖、商业发行前法务 |
| QA | §2 矩阵证据核对、§3 已知问题确认 | 自动实跑/截图/bench/打包/冒烟证据已就绪；人工 QA 未做；无待补占位 |
| 发布负责人 | 定价/发售日/联系人（均未定）；用户同意可售卖方；商业发行前法务/EULA/隐私 | 未完成（非本轮） |

**当前结论（2026-12-22 06:05 HKT）**：**0.9.0 非商业原型；No-Go（未达可上架；暂不售卖）**。✅ 项为开发态实跑/审图/实测/打包证据（三城 XL-A、两走廊、19/19 地标、玩法 4 脚本、bench city + highway 终版、51 张截图、存档 v4、r26 Dev/Shipping 包、verify_brand 2/2、新包冒烟）；⬜/🟡 项（Go 复签、16:9 商店物料、人工 QA、安装器/签名/法务等）关闭前不得宣称已通过或对外发售。
