# M4 发布门禁核对清单 / Release Checklist

> **项目**：《山海之间 · 中国公路模拟》M4「连续世界重构」｜ Windows PC · Unreal Engine 5.9 原生版
> **事实基线**：`main` @ `5f4b4ac`（代码/内容定稿，源）+ r26 打包（`pkg-dev.log`/`pkg-ship.log`）+ 本轮 release docs patch；2026-12-22 06:05 HKT；三城 XL-A + 19/19 地标 + 玩法 v4 + 两走廊扩容 + bench + **r26 Dev/Shipping 打包 + verify_brand + 新包冒烟** 均已完成
> **版本号**：**0.9.0**（M4 原型版；**不是 1.0 正式发售**）｜ **发布形态**：便携包（Dev / Shipping），本轮不做安装器/签名/法律复核/联机
> **配套**：[`QA_CHECKLIST.md`](QA_CHECKLIST.md)、[`CHANGELOG.md`](CHANGELOG.md)、[`STORE_PAGE.md`](STORE_PAGE.md)、[`RELEASE_MATERIALS.md`](RELEASE_MATERIALS.md)、[`CORRIDOR_M4.md`](CORRIDOR_M4.md)、[`landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md)
> **旧版**：M3 发布门禁已归档 [`docs/legacy/RELEASE_CHECKLIST.md`](legacy/RELEASE_CHECKLIST.md)（tag `legacy-shanhai-r25`）；旧 r25 打包产物已废弃/清理，不适用 M4。
> **图例**：✅ 通过（有证据）｜ 🟡 进行中/部分证据 ｜ ⬜ 未开始 ｜ ⛔ 阻断上架 ｜ 全部占位已清零

---

## 0. 结论摘要（先看这里）

### 当前判定：⛔ **No-Go（0.9.0 非商业原型，未达可上架；用户暂不售卖）** — 2026-12-22 06:05 HKT

**M4 内容、实跑与发布工程均已完成并验证**：三城 XL-A、19/19 地标、玩法 4 脚本、两走廊扩容（17.04/16.38 km）、51 张截图、bench（city + highway 终版全过门槛）、**r26 Dev/Shipping 打包、`verify_brand`（各 2/2 OK）、新包冒烟**；README 终版已同步（`5b714e1`）。**仍为 No-Go（非商业原型，未达可上架；用户暂不售卖）**：未做安装器/代码签名/法律复核/联机；用户未同意可售卖；Go 复签未完成。**0.9.0 原型版，不是 1.0 正式发售。**

**r26 打包 / 校验 / 冒烟（本轮新增硬证据）**
- ✅ **Dev 便携包**（`artifacts\package_r26_dev\Windows`，gitignore）：**55 文件 / 2,646,506,088 B = 2,523.9 MiB（≈2.65 GB）**；Engine 27 + Shanhai 19 + Licenses 5 + 根 4；`Shanhai.exe` 启动器 ~298 KB（品牌化后）+ 游戏体 352 MB；05:51:10–05:54:46（**3 分 36 秒**；cook 75.8 s；`pkg-dev.log`）。
- ✅ **Shipping 候选包**（`artifacts\package_r26_ship\Windows`）：**39 文件 / 2,424,494,856 B = 2,312.2 MiB（≈2.42 GB）**；Engine 11 + Shanhai 19 + Licenses 5 + 根 4；启动器 ~298 KB + `Shanhai-Win64-Shipping.exe` 179.7 MB；05:55:10–05:59:09（**3 分 59 秒**；`pkg-ship.log`）。两包均在清 `Windows\artifacts\` 与 `Windows\Shanhai\Saved\` 后计数。
- ✅ **`verify_brand.ps1`（0.9.0）**：Dev **OK（2 个 exe 全部通过）**（`verify-dev.log`）；Shipping **OK（2 个 exe 全部通过）**（`verify-ship.log`）——launcher 描述「山海之间 · 启动器」/ game「山海之间 · 中国公路模拟」、FileVersion 0.9.0.0 / ProductVersion 0.9.0、图标 9 帧 16–256 与 `app.ico` 逐字节一致、PE32+ 通过。
- ✅ **新包冒烟**：Dev 根启动器 `-ShanhaiScript=chongqing` → `PASS (XL-A)`（616 栋/35 停靠/6 地标，`maxBuildMs=404`，14 张 `ue-wc-chongqing-01..14`，0 Fatal/Assertion/Ensure/Save failed）；Shipping 根启动器 `-ShanhaiScript=world` → 15 张 `ue-wc-01..15`（含抵西安；Shipping 无日志为预期）；两包运行产物已清。
- ✅ **字体/OFL 两包一致**：`Licenses\Fonts\` 5 文件（OFL.txt、NotoSansSC-OFL.txt、LXGWWenKai-OFL.txt、README.md、SHA256SUMS.txt）、`Content\Fonts\` 8 文件、`NOTICES.txt` 11,971 B 已追加 UI FONTS/OFL 段。
- ⚠️ 工具注意：`package.ps1` 在 Windows PowerShell 5.1 下需 UTF-8 BOM 才能解析（本次打包时临时加 BOM，入库已恢复/发布说明注明）。

**已拿到的硬证据（开发态）**
- ✅ **三城 XL-A 全部 `PASS (XL-A)`**（0 critical，placed=need、missing=0）：
  - 重庆：23.27 km / 8 区 / **616 栋**（246 扫描 + 370 mint）/ 121 塔 / 6 地标 / 35 停靠（9 旧 + 26 新）——`cc-chongqing2.log`（04:41）、`wc-chongqing-v3.log`（05:13）。
  - 西安：24.77 km / 8 区 / **556 栋**（147 扫描）/ 98 塔 / 5 地标 / 32 停靠（8 旧 + 24 新；`xa_linTong` 为走廊宿主）——`cx-xian2.log`（04:58）、`cx-xian3.log`（05:13）；最终源码 = 大雁塔 −62 版 `924f2b0`（revert `c1ed1e2`），与 `cx-xian3` 一致（`d577d0f`）。
  - 成都：26.89 km / 8 区 / **642 栋**（197 扫描）/ 130 塔 / 8 地标 / 32 停靠（10 旧 + 22 新）——`cc-chengdu-final.log`（04:51）、`cc-chengdu-final2.log`（05:13）。
- ✅ **两走廊扩容 `PASS (full corridor)`**（`5f4b4ac`；`docs/CORRIDOR_M4.md`）：渝陕 G65 **17.04 km**（3 服务区 / 华蓥山隧道 260 m / 嘉陵江特大桥 280 m / 2 龙门架 / 兵马俑地标 / 3 停靠）——`cb-world.log`（05:37）；成渝 G85 **16.38 km**（2 服务区 / 缙云山隧道 260 m / 沱江特大桥 280 m / 2 龙门架 / 2 停靠）——`cb-corridor.log`（05:34）；0 critical；journey 合成 52,628.4 m / 17 zones。
- ✅ **地标 19/19 全部 lead 看图 PASS**（重庆 6、西安 5[大雁塔/城墙+永宁门/钟楼+鼓楼/回民街/兵马俑]、成都 8；`xa_datangu` 未做不在清单）；**22 张 compare**（成都 8、重庆 6、西安 8 含 `xa_muslim_street`/`xa_terracotta`/`xa_drum_tower` 别名与独立卡）覆盖 19 地标；`SOP_STATUS.md` 05:24 为 19/19；成都/回民街/兵马俑/钟鼓楼/来福士/大雁塔等均 2 轮+（R1 FAIL→整改→PASS）；21 个 landmark 组已导入（含别名），三城 placed 6/6、5/5、8/8，走廊 `xa_bingmayong` placed。
- ✅ **玩法 4 脚本全 PASS**：`market`（`gc-market5.log` 39 s，43 PASS/0 FAIL）、`explore`（`gc-explore3.log` 72 s，47/0）、`career`（`gc-career3.log` 104 s，50/0）、`multistop`（`gc-multistop5.log` 61 s，22/0）；存档 v4 全新（旧 v1/v2/v3 归档 `shanhai_career_legacy_v{1,2,3}.json` 不迁移；损坏→`.corrupt`；v4 `.bak` 可恢复）；动态 16 + 每日 3 + 特色 15；23 成就；4 车/3 城车库/6 司机/贷款/信用/公司等级。
- ✅ **截图 51 张 1440×900（114–164）**：114–128 连续世界+菜单（`cb-world` 05:35–05:37 扩容后终拍）、129–139 跨城/地标/夜景（136 = `ue-wc-corridor-07-cor_lintong_terracotta`、137 = `ue-wc-corridor-11-cor_chengyu_bridge`；走廊 14 张 `ue-wc-corridor-01..14` 在 artifacts、不入 docs 名额）、140–149 玩法 UI、150–164 三城 XL-A 实机（CQ 5/XA 5/CD 5）；≥40 张达标。
- ✅ **bench 全部过门槛**：**city**（`wc-bench-clean.log`，05:21–05:28）3 档 × run1/run2 全过（High 99.3/96.2 avg、60.6/50.3 1% low、14.35/15.68 ms p99；Medium 106.2/105.8、60.9/67.6、13.85/13.13；Low 133.7/128.3、59.2/69.3、11.58/11.86）；**highway 扩容后终版**（`wc-bench-highway-final.log`，05:45–05:48，17.04 km 渝陕走廊布局、最终二进制、单进程）3 档 × run1/run2 全过（High 114.1/106.3、99.8/55.3、9.77/14.28；Medium 110.0/115.0、44.0/71.2、16.78/12.26；Low 137.9/140.8、66.2/57.4、11.64/12.30）。门槛：High avg≥60 / 1% low≥30 / p99≤40 ms；Med≥90；Low≥120。旧 `wc-bench-clean` 的 highway（扩容前布局、run1 并发污染）不计入。
- ✅ 去船/运河/旧山海城/去 Web 原型（`4bf9f01`、`6250f0d`、`9a79445`）；旧版归档 tag `legacy-shanhai-r25`（`95d1ac3`）；M4 文档已全部定稿。

**尚未关闭的阻断项（详见 §2）**
1. ⛔ **Go 复签 + 用户同意**：发布工程已完成，但当前仍为 **No-Go（0.9.0 非商业原型；未达可上架、暂不售卖）**；lead 尚未 Go 复签，用户未同意可售卖。
2. ⛔ **商业发行前必做（非本轮）**：无安装器、无代码签名、无法律复核（Pixol3d CC-BY 署名/Fab Standard/真实建筑商标/EULA/隐私/年龄分级）、无联机、无英文 UI/手柄；普通 Win10 干净机未测。
3. 🟡 **非阻断但未做（原型可接受）**：16:9 商店图、Logo/胶囊/Key Art/预告片/Press Kit、人工键鼠 QA、反向旅程实跑、三城机制独立验收 — 见 §3。

---

## 1. 发布门禁表（REL-M4）

| ID | 门禁 | 通过标准 | 当前（06:05） | 证据 / 缺口 | 负责人 | 状态 |
|---|---|---|---|---|---|---|
| REL-M4-01 | 代码/内容冻结 | 三城 XL-A、两走廊、19 地标、玩法、文档定稿；不再有新功能/内容提交；打 release tag/分支 | M4 内容与实跑定稿（`5f4b4ac`）；仍可能有收尾文档/截图刷新；无 release tag/分支 | `git log` 仍活跃；最终 release commit/tag 待 lead | lead | 🟡 ⛔ |
| REL-M4-02 | 终版构建 | `Build.bat ShanhaiEditor Win64 Development` → `Result: Succeeded`；0 error | `wc-build.log` 05:18、`cx-build3.log` 05:20、`cb-build.log` 05:32 均 `Succeeded`；r26 打包构建（cook+stage+pak+archive+brand）`pkg-dev.log` 05:51:10–05:54:46（cook 75.8 s）、`pkg-ship.log` 05:55:10–05:59:09 均成功 | 构建日志完整 | lead | ✅ |
| REL-M4-03 | 三城 + 双走廊实跑 | 三城 `PASS (XL-A)`、两走廊 `PASS (full corridor)`；0 Fatal/Assertion/Ensure/Save failed；`placed=need, missing=0` | ✅ 三城 PASS（CQ 616/35/6·6、XA 556/32/5·5、CD 642/32/8·8）；✅ 渝陕 17.04 km、成渝 16.38 km PASS；0 critical；journey 52,628.4 m / 17 zones | `cc-chongqing2`/`wc-chongqing-v3`、`cx-xian2`/`cx-xian3`、`cc-chengdu-final`/`final2`、`cb-world`、`cb-corridor` | city agents + world-core + lead | ✅ |
| REL-M4-04 | 玩法全量复跑 | `market`/`explore`/`career`/`multistop` 全部 `RESULT: ALL PASS`、0 critical | ✅ 4 脚本全 PASS（`gc-market5`/`explore3`/`career3`/`multistop5`）；三城独有机制仅数据/特色单，无独立脚本验收 | 机制物理/经济未独立验收（列 §3）；真实手玩未做 | gameplay-core + lead | ✅ 脚本；🟡 机制终验 |
| REL-M4-05 | M4 bench 6 组合 | city/highway × High/Medium/Low；High avg≥60 / 1% low≥30 / p99≤40 ms；Med≥90；Low≥120；干净机；记录 CSV/机器配置 | ✅ **city**（`wc-bench-clean.log`）3 档 × run1/run2 全过（High 99.3/96.2 avg、60.6/50.3 1% low、14.35/15.68 ms p99；Med 106.2/105.8、60.9/67.6、13.85/13.13；Low 133.7/128.3、59.2/69.3、11.58/11.86）；✅ **highway 扩容后终版**（`wc-bench-highway-final.log` 05:45–05:48，17.04 km 布局）3 档 × run1/run2 全过（High 114.1/106.3、99.8/55.3、9.77/14.28；Med 110.0/115.0、44.0/71.2、16.78/12.26；Low 137.9/140.8、66.2/57.4、11.64/12.30）；旧 `wc-bench-clean` highway 不计入 | `wc-bench-clean.log`（city）+ `wc-bench-highway-final.log`（highway）；i3-14100F/16 GB/RTX 3050/Win Server 2022 26H2 | lead + world-core | ✅ |
| REL-M4-06 | Dev 便携包 | `package.ps1` → `artifacts\package_r26_dev\Windows\Shanhai.exe`；0 error；清 `Engine/Saved/`、`Saved/`、`artifacts/`；文件数/体积/耗时留档 | ✅ **55 文件 / 2,646,506,088 B = 2,523.9 MiB（≈2.65 GB）**；Engine 27 + Shanhai 19 + Licenses 5 + 根 4；启动器 ~298 KB（品牌化后）+ 游戏体 352 MB；05:51:10–05:54:46（3 分 36 秒；`pkg-dev.log`）；清 `Windows\artifacts\` + `Windows\Shanhai\Saved\` 后计数 | `pkg-dev.log`；`artifacts\package_r26_dev\Windows`（gitignore） | lead | ✅ |
| REL-M4-07 | Shipping 包 | `package.ps1 -Config Shipping -Out artifacts\package_r26_ship`；文件数/体积/耗时留档 | ✅ **39 文件 / 2,424,494,856 B = 2,312.2 MiB（≈2.42 GB）**；Engine 11 + Shanhai 19 + Licenses 5 + 根 4；启动器 ~298 KB + `Shanhai-Win64-Shipping.exe` 179.7 MB；05:55:10–05:59:09（3 分 59 秒；`pkg-ship.log`） | `pkg-ship.log`；`artifacts\package_r26_ship\Windows`（gitignore） | lead | ✅ |
| REL-M4-08 | 品牌校验 `verify_brand.ps1` | 两包 exe 的 FileVersion/ProductVersion/产品名/公司/版权/图标/PE 全一致；退出码 0 | ✅ **Dev OK（2/2 exe）**（`verify-dev.log`）；✅ **Shipping OK（2/2 exe）**（`verify-ship.log`）；版本 0.9.0（0.9.0.0/0.9.0）、launcher「山海之间 · 启动器」/ game「山海之间 · 中国公路模拟」、图标 9 帧 16–256 与 `app.ico` 逐字节一致、PE32+ 通过；`verify_brand.ps1` 预期描述已随 `83bf8a5` 更新 | `verify-dev.log` / `verify-ship.log` | lead | ✅ |
| REL-M4-09 | 新包实跑 | Dev 与 Shipping 各实跑核心脚本，0 critical；测试档清理；截图移出包 | ✅ **Dev** 根启动器 `chongqing` → `PASS (XL-A)`（616 栋/35 停靠/6 地标，`maxBuildMs=404`，14 张 `ue-wc-chongqing-01..14`，0 critical）；✅ **Shipping** 根启动器 `world` → 15 张 `ue-wc-01..15`（含抵西安；Shipping 无日志为预期）；两包运行产物已清 | 新包冒烟（`Windows\Shanhai\Saved\Logs\Shanhai.log` 已随产物清）；`pkg-dev.log`/`pkg-ship.log` | lead | ✅ |
| REL-M4-10 | 截图终版 | `docs/screenshots/` 新增 ≥40 张 1440×900、编号连续；三城/走廊/玩法/新地标实拍；16:9 商店图 | ✅ **51 张（114–164）** 入库；114–128/123–125/129–139/150–164 可能由 world-core 最后再刷，总数仍 51；16:9 商店图**未制作** | `docs/screenshots` 51 张；16:9 列 §3 未做 | lead + world-core + gameplay-core | ✅ 实机；⬜ 16:9 |
| REL-M4-11 | README / 地标对比 | README M4 终版：进度表/实机图/「地标复刻：参考图 vs 复刻」19/19 + 对比图；`SOP_STATUS.md` 终版 | ✅ README 终版已同步（`5b714e1`，05:55 HKT：三城 XL-A / 17.04+16.38 km 走廊 / 19-19 地标 / 4 玩法 PASS / bench 6-6 / r26 包与冒烟 / 如实 No-Go）；SOP_STATUS 19/19（05:24）；compare 22 张 | README 顶部 + 地标章均终版 | lead | ✅ |
| REL-M4-12 | 地标 SOP 全部 PASS | `SOP_STATUS.md` 19/19 PASS；每件参考图/SOURCES/plan/GLB+previews+manifest/review PASS/compare/README 全齐 | ✅ **19/19 PASS**（重庆 6/6、西安 5/5、成都 8/8）；22 张 compare；回民街/兵马俑/成都 8/钟鼓楼/来福士/大雁塔等 2 轮+；`xa_datangu` 未做不在清单 | `SOP_STATUS.md` 05:24；README 地标章 | landmark agents + lead | ✅ |
| REL-M4-13 | 地标导入与落位 | 21 个 landmark 组（含别名）齐全、清单合并、重编 C++；三城 `placed=need, missing=0` | ✅ 21 组导入（CQ 6 / CD 8 / XA 7 含别名）；三城 placed 6/6、5/5、8/8；走廊 `xa_bingmayong` placed；`xa_bingmayong` R2 48.7 MB 重导（`wc-import-bingmayong2.log` 05:29） | `imported_assets.json` / 三城/走廊断言 | world-core + lead | ✅ |
| REL-M4-14 | 存档 v4 / 旧档 / 损坏档 | 新档 v4 读回一致；旧 v1/v2/v3 归档不迁移不崩；`.corrupt`；v4 `.bak` 恢复；`orig-save` SHA-256 `72ABABD9…` 不变 | ✅ `explore3`/`career3`/`market5` 覆盖；`GAMEPLAY_M4_DESIGN.md` §13：v1/v2/v3 → `shanhai_career_legacy_v{N}.json`；损坏→`.corrupt`；v4 `.bak` 恢复；原档存在 | `gc-explore3.log`、设计 §13 | gameplay-core + lead | ✅ |
| REL-M4-15 | 文档同步与占位替换 | 5 份 M4 文档 + `FAB_SCANS`/`ASSET_SOURCES` FINAL 化；数字与实测/README 一致；`CITY_*_M4.md` 验收节填实；无 mojibake | ✅ 全部定稿：19/19、三城/走廊实测、玩法/bench（city + highway 终版）、51 张截图、136/137 说明、**r26 打包/校验/冒烟数据**；无遗留占位；`CITY_*_M4.md` 均已更新 | 本次 release 文档 commit；`git ls-remote` 核对 | lead + release-m4 | ✅ |
| REL-M4-16 | 遗留缺陷清零 / 豁免 | 无 P0/P1 未关闭；其余书面豁免与披露 | 已知非阻断：大雁塔 HUD 遮挡机位（未重拍）、多停靠左上旧「剩余 km」、成渝 minR≈97 m、临潼 corridor 机位未入画、回民街 compare 2 张水印参考、`xa_datangu` 未做；人工 QA/16:9 商店物料未做 | QA §3；均为已知并披露 | lead | 🟡（豁免/披露） |
| REL-M4-17 | Go / No-Go 复签 | 负责人按 §4 逐项签核；`Go` 仅在所有 ⛔ 项关闭且用户同意可售卖后 | **No-Go**（06:05 HKT）；发布工程（r26 打包/verify/冒烟）与 README 终版均已通过；剩余 Go 复签、用户同意可售卖、商业发行前法务（非本轮） | 本文件当前生效结论 | lead | ⛔ |

---

## 2. 必做（阻断上架 / 关闭前不得发布）

**已完成（本轮已关闭）**
- [x] **内容**：三城 XL-A（CQ 23.27 km/616 栋/35 停靠/6 地标；XA 24.77 km/556 栋/32 停靠/5 城内地标；CD 26.89 km/642 栋/32 停靠/8 地标）+ 两走廊扩容（渝陕 17.04 km / 成渝 16.38 km）全部 `PASS`。
- [x] **地标 19/19 PASS**（lead 逐张看图；2 轮+ 重做记录）；22 张 compare；README 地标章收录；`SOP_STATUS.md` 19/19。
- [x] **导入与落位**：21 个 landmark 组（含别名）已导入，三城 placed 6/6、5/5、8/8，走廊 `xa_bingmayong` placed；missing=0。
- [x] **终版实跑**：三城 XL-A + 走廊 + `world`（journey 52.6 km / 17 zones）+ 玩法 4 脚本全绿；0 Fatal/Assertion/Ensure/Save failed。
- [x] **bench（city + highway 终版）**：city 3 档 × 2 轮（`wc-bench-clean`）+ highway 扩容后 3 档 × 2 轮（`wc-bench-highway-final.log`，17.04 km 布局）全部达门槛；旧 `wc-bench-clean` highway 不计入。
- [x] **走廊机位/截图定稿**：114–128 = 扩容后 `cb-world` 终拍；136 = `ue-wc-corridor-07-cor_lintong_terracotta`（S0−12 未入画兵马俑：临潼在服务区旁；外景见 world 12 / 馆体被树挡一角；坑内军阵见 previews/compare）；137 = `ue-wc-corridor-11-cor_chengyu_bridge`；走廊 14 张 `ue-wc-corridor-01..14` 在 artifacts。
- [x] **截图 51 张**（114–164，1440×900，≥40 达标）。
- [x] **存档 v4**：v1/v2/v3 归档不迁移、损坏→`.corrupt`、v4 `.bak` 恢复。
- [x] **文档 FINAL 化**：本套 5 份 + 两本台账写入真实数字；旧 M3 记录保留。

- [x] **r26 打包（Dev + Shipping）**：Dev 55 文件 / 2,523.9 MiB（3 分 36 秒；`pkg-dev.log`）；Shipping 39 文件 / 2,312.2 MiB（3 分 59 秒；`pkg-ship.log`）；清 `Windows\artifacts\` 与 `Windows\Shanhai\Saved\` 后计数。
- [x] **品牌校验 `verify_brand.ps1`**：Dev OK（2/2 exe，`verify-dev.log`）；Shipping OK（2/2 exe，`verify-ship.log`）；0.9.0、图标 9 帧与 `app.ico` 一致、PE32+。
- [x] **新包冒烟**：Dev 根启动器 `chongqing` → `PASS (XL-A)`（616 栋/35 停靠/6 地标，14 图，0 critical）；Shipping 根启动器 `world` → 15 图（含抵西安）；产物已清。
- [x] **字体/OFL 合规**：两包 `Licenses\Fonts\` 5 文件、`Content\Fonts\` 8 文件、`NOTICES.txt` 11,971 B 含 OFL；无旧中文字体。
- [x] **文档占位清零**：63 处 r26 待填占位已替换为终版数据；STORE/CHANGELOG/QA/RELEASE/MATERIALS 全部定稿。

**仍未完成（阻断上架 / 发布签核）**
- [x] **README 终版同步**：README 已同步（`5b714e1`，05:55 HKT）：三城 XL-A / 17.04+16.38 km 走廊 / 19-19 地标 / 4 玩法 PASS / bench 6-6 / r26 包与冒烟 / No-Go 差距；地标章 19/19。
- [ ] **2. Go/No-Go 复签 + 用户同意**：lead 签核；且用户明确同意「可售卖」之前，保持**非商业原型、暂不售卖**；当前 **No-Go**。
- [ ] **3. 商业发行前（非本轮阻断，但不得跳过）**：法务复核（Pixol3d CC-BY 署名、Fab Standard 条款、真实建筑/商标/标识、参考图不入包）、EULA/隐私/年龄分级、16:9 商店图/Logo/胶囊/预告片/Press Kit、代码签名与安装器、普通 Win10 干净机验证、英文 UI（如需要）。

---

## 3. 可选 / 不阻断本轮原型（推迟或明确不做，商店页需如实披露）

| 项 | 决定 | 说明 |
|---|---|---|
| 安装器 / 卸载器 / 代码签名 / SmartScreen | ⬜ 不做（本轮） | 仅绿色便携包（Dev / Shipping）；无法律复核 |
| 干净机 Win10 / 低端硬件兼容 | ⬜ 未做 | bench 在干净机（Windows Server 2022 26H2）跑；普通 Win10 未测 |
| Logo / 胶囊图 / Key Art / 16:9 商店截图 / 预告片 / Press Kit | ⬜ 待做 | `RELEASE_MATERIALS.md`；16:9 未制作（现有 51 张 1440×900 16:10） |
| 真实键鼠人工 QA / 长时间稳定性 | ⬜ 未做 | 自动脚本 + 截图为主；市场/车库/成就滚动的人工键鼠体验未验 |
| 反向旅程（成渝出发/到达、西安→重庆） | ⬜ 未单独实跑 | `corridor` 双向进入已跑；journey 只演示重庆→西安（西安 portal 入城）；代码支持反向 |
| 三城独有机制独立验收（坡道物理/时段/货损） | 🟡 数据/特色单已入；无独立脚本 | 后续迭代/手玩 QA；不影响原型可玩 |
| 走廊机位/截图（已定稿；兵马俑未入画）+ 成渝 minR≈97 m | 🟡 已知局限 | 114–128 = 扩容后 `cb-world` 终拍（05:35–05:37）；136 = `ue-wc-corridor-07-cor_lintong_terracotta`（S0−12 只见高速/松林；临潼地标在服务区旁、此机位未入画；外景见 world 12 / 馆体被树挡一角；坑内军阵见 previews/compare）；137 = `ue-wc-corridor-11-cor_chengyu_bridge`；走廊 14 张 `ue-wc-corridor-01..14` 在 artifacts；成渝 minR≈97 m（`CORRIDOR_M4.md` §8） |
| 大雁塔机位 HUD 遮挡 / 多停靠左上旧剩余 km | 🟡 已知，记录不阻断 | +62 实验已 revert、未重拍；多站条独立显示下一站 |
| 回民街 compare 2 张 Alamy 水印参考换 clean 图 | 🟡 已知 | SOP 备注；仅内部 compare 参考（水印图不进 GLB） |
| 英文 UI / 多语言 / 手柄 / 方向盘 / 联机 / 主机 / 移动端 | ⬜ 不做 | 仅简体中文、键盘鼠标、单机离线、Windows PC |
| 4K / 超宽屏 / 全屏切换 / 改键 / 辅助功能 | ⬜ 不做 | 1440×900 设计基准 |
| `xa_datangu` 大唐不夜城 | ⬜ 不做 | 未做、不在 19 地标清单 |

---

## 4. 门禁命令速查（lead 执行）

```powershell
# 1) 打包前构建（单实例；先确认无 UnrealEditor / cl）
& 'C:\Users\zunff\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' ShanhaiEditor Win64 Development `
  -Project='C:\code\driver\unreal\Shanhai.uproject' -WaitMutex -FromMsBuild

# 2) 世界/城市/走廊（逐个单实例；日志 artifacts/ue/<name>.log）
#    world / chongqing / xian / chengdu / corridor
# 3) 玩法
#    market / explore / career / multistop
# 4) bench 6 组合（示例；repeats/sample 以 lead 方案为准）
#    -ShanhaiScript=bench -ShanhaiBenchRepeats=2 -ShanhaiBenchSampleSeconds=25
#    单跑过滤：-ShanhaiBenchScene=city|highway -ShanhaiBenchPreset=high|medium|low
# 5) r26 打包 + 品牌
# 5) r26 打包 + 品牌（lead 执行）
.\package.ps1                                    # → artifacts\package_r26_dev\Windows
.\package.ps1 -Config Shipping -Out artifacts\package_r26_ship
.\tools\win\verify_brand.ps1 -Out artifacts\package_r26_dev, artifacts\package_r26_ship -ExtractDir artifacts\ue\brand-verify -Version 0.9.0
# 6) 新包实跑（Dev：根启动器 chongqing；Shipping：根启动器 world；测试档清理、实跑图移出包）
# 7) git：只 add 自己的文件；push 后 git ls-remote origin main 核对
# 注：package.ps1 在 Windows PowerShell 5.1 下需 UTF-8 BOM 才能解析；本次打包临时加 BOM、入库恢复
```

**bench 场景（代码已接）**：`city` = 重庆主城（`WorldPlaceTruck(120, 1.85, 12)`）；`highway` = 渝陕走廊（`WorldPlaceTruck(2480, 2.15, 12)`）；`-ShanhaiBenchScene/-Preset/-Repeats/-SampleSeconds`；门槛：High avg≥60 / 1% low≥30 / p99≤40 ms；Med≥90；Low≥120。

**发布判定填写（终版）**
- 判定：**No-Go（当前，06:05 HKT）** — **0.9.0 非商业原型，未达可上架，暂不售卖**；三城/走廊/19 地标/玩法/bench（含 highway 终版）/r26 打包 + verify_brand + 新包冒烟 + README 终版 均已通过；剩余 Go 复签、用户同意可售卖、商业发行前法务（非本轮）
- 版本号：**0.9.0**（不是 1.0 正式发售）
- 依据 commit / 包：`5f4b4ac`（代码/内容定稿，源）+ docs `091e718` → 本轮 docs patch；**Dev 包** `artifacts\package_r26_dev\Windows`（55 文件 / 2,523.9 MiB）；**Shipping 包** `artifacts\package_r26_ship\Windows`（39 文件 / 2,312.2 MiB）；`verify-dev.log`/`verify-ship.log` OK（各 2/2 exe）
- 签核人 / 时间：`lead / 待 Go 复签`
- 用户是否同意可售卖：**否（暂不售卖，仅非商业原型）**

---

## 5. 当前生效结论

> **No-Go（2026-12-22 06:05 HKT）**：M4 为 **0.9.0 非商业原型**，**未达可上架、暂不售卖**。三城 XL-A、两走廊扩容（渝陕 17.04 km / 成渝 16.38 km）、19/19 地标、玩法 4 脚本、51 张截图、bench（city + highway 终版，3 档 × 2 轮全过门槛）、**r26 Dev/Shipping 打包（55 文件/2,523.9 MiB；39 文件/2,312.2 MiB）、`verify_brand`（各 2/2 OK）、新包冒烟（Dev `chongqing` PASS / Shipping `world` 15 图）、OFL 字体合规** 均已完成；**仍为 No-Go**：用户未同意可售卖、lead 未 Go 复签、商业发行前法务未做；无安装器、无代码签名、无法律复核、无联机。README 终版已同步（`5b714e1`）。在 Go 复签 + 用户同意可售卖 + 商业发行前法务完成前，不得对外发布（含收费 EA / 商店上架 / 公开发布包）。`STORE_PAGE.md` 保持「非商业原型 · 暂不售卖」口径。
