# M4 发布门禁核对清单 / Release Checklist

> **项目**：《山海之间 · 中国公路模拟》M4「连续世界重构」｜ Windows PC · Unreal Engine 5.9 原生版
> **事实基线**：`main` @ `33f01b8`（2026-12-22 03:50 HKT；M4 仍在进行，后续以新 commit 为准）
> **版本号**：`〔FINAL: 0.9.0 或 1.0.0；工程 ProjectVersion 当前 0.9.0〕`｜**发布形态**：便携包（Dev / Shipping），本轮不做安装器/签名
> **配套**：[`QA_CHECKLIST.md`](QA_CHECKLIST.md)、[`CHANGELOG.md`](CHANGELOG.md)、[`STORE_PAGE.md`](STORE_PAGE.md)、[`RELEASE_MATERIALS.md`](RELEASE_MATERIALS.md)、[`landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md)
> **旧版**：M3 发布门禁已归档 [`docs/legacy/RELEASE_CHECKLIST.md`](legacy/RELEASE_CHECKLIST.md)（tag `legacy-shanhai-r25`）；M3 的 r25 打包产物已废弃/清理，**不适用**于 M4。
> **图例**：✅ 通过（有证据）｜ 🟡 进行中/部分证据 ｜ ⬜ 未开始 ｜ ⛔ 阻断上架 ｜ `〔FINAL:…〕` 待 lead 定稿

---

## 0. 结论摘要（先看这里）

### 当前判定：⛔ **No-Go（非商业原型，未达可上架；用户暂不售卖）** — 2026-12-22 03:50 HKT

**M4 是一次重做级别的大版本（连续世界 / 三城 / 地标 SOP / 玩法 v4），目前处于「核心已跑通、内容扩容与终版验收进行中」阶段，尚未达到任何可发布/可上架标准。** 用户口径：**暂不售卖、仅非商业原型**；商业发行前需另行复核素材/建筑/商标许可，并补齐发布工程。

**已经拿到的硬证据（开发态）**
- ✅ 连续世界 P1：`world` 实跑（`wc-world2.log`，03:13）——重庆 1.77 km → 渝陕走廊 4.59 km → 西安 1.24 km 同一会话连续旅程，15 张实机截图（`docs/screenshots/114–128`），0 Fatal/Assertion/Ensure/Save failed。
- 🟡 重庆 XL-A 首跑（`cc-chongqing.log`，03:47）：`roadKm=23.27 districts=8 buildings=377 scanned=127 towers=208 landmarks=6 (GLB placed=3 missing=3, need 6) stops=35/35 people=3285 vehicles=905 lights=275 zonesBuilt=8 maxBuildMs=721 => PENDING`；gaps: road/districts/buildings/stops=ok，**仅 landmarks=TODO**（缺 `cq_libazi`/`cq_suodao`/`cq_panlong` 3 个 GLB 导入）；0 critical。
- 🟡 成都 XL-A 首跑（`cc-chengdu.log`，03:49）：`roadKm=26.89 districts=8 buildings=381 scanned=54 towers=130 landmarks=8 (GLB placed=3 missing=5, need 8) stops=32/32 people=3723 vehicles=1054 lights=275 zonesBuilt=8 maxBuildMs=1899 => PENDING`；gaps: road/districts/buildings/stops=ok，**仅 landmarks=TODO**（缺 `cd_chunxi`/`cd_tianfu`/`cd_anshun`/`cd_caotang`/`cd_global` 5 个 GLB 导入）；0 critical。西安 `2d9271b`+`33f01b8`（24.77 km/8 区/32 停靠）已提交但未实跑。
- ✅ 玩法四脚本最新一轮全部 ALL PASS：`market`（`gc-market4.log` 03:38，43 PASS/0 FAIL）、`explore`（`gc-explore2.log` 03:18，47/0）、`career`（`gc-career2.log` 03:24，50/0）、`multistop`（`gc-multistop4.log` 03:47，22/0；1 条 HUD 文案断言已修并复跑）。
- 🟡 地标 SOP：**lead 审计 PASS 9/19 个条目**（重庆 6/6、西安大雁塔/城墙/钟鼓楼 3 项）；回民街 `2ac9b9d` 已提交（`xa_huiminjie.glb` 24.8 MB + 预览 + review 自评 PASS + compare，**待 lead 看图审计**）；compare 当前 19 张；已交付 GLB 贴图 ≤1024²、单件 ≤28.6 MB；旧 19 件 + 新 11 件 Fab 素材台账已补（`FAB_SCANS.md` / `ASSET_SOURCES.md`）。
- ✅ 文档：`STORE_PAGE` / `CHANGELOG` / `QA_CHECKLIST` / `RELEASE_CHECKLIST` / `RELEASE_MATERIALS` 已按 M4 重写；旧 M3 文档在 `docs/legacy/`。
- ✅ 去船/运河/旧山海城/去 Web 原型（`4bf9f01`、`6250f0d`、`9a79445`）；旧版归档 tag `legacy-shanhai-r25`（`95d1ac3`）。

**尚未关闭的阻断项（详见 §2）**
1. ⛔ **XL-A 未收口**：重庆首跑 PENDING（只差 3 个地标 GLB 导入）；成都首跑 PENDING（只差 5 个地标 GLB 导入）；西安（`2d9271b` 24.77 km/8 区/32 停靠）**未实跑 `PASS (XL-A)`**；渝陕 4.59 km / 成渝 7.2 km 为原型段（目标 15–25 km）。
2. ⛔ **地标未齐**：成都 8 件第 1 轮 lead FAIL、第 2 轮重做中；西安回民街已提交待 lead 审、兵马俑拼装中；lead 审计 PASS 9/19。UE 实际导入仅 7 个 landmark 组（`imported_assets.json` 02:52），其余导入进行中（`wc-import-landmark5.log` 03:52）；**不得宣称「全地标已导入」**。
3. ⛔ **M4 bench 未跑**（6 组合、High avg≥60 / 1% low≥30 / p99≤40 ms；Med≥90；Low≥120）。
4. ⛔ **M4 未重打包**：Dev / Shipping、`verify_brand.ps1`、新包实跑均未做（旧 r25 包废弃）。
5. ⛔ **终版全量复跑 + 截图**：world 脚本终版（`world`/`chongqing`/`xian`/`chengdu`/`corridor`）未全绿；`docs/screenshots` 仅 15 张（目标新增 ≥40 张），18 张玩法实拍仍在 `artifacts/ue/` 未定号；16:9 商店图未拍。
6. ⛔ **README / SOP_STATUS / README 地标章节**：README 仍为约 02:30 快照；回民街 + 余下地标 PASS 后需逐件进 README；本文件所有 `〔FINAL〕` 待替换。

**可以做的**：继续开发/扩容/审图；内部试玩与文档评审；准备素材与商店页草稿。
**不可以做的**：公开发售、开启收费 EA、宣称「已上架/已商业发行/全地标已导入/XL-A 已达标/M4 bench 6/6 已过」。

---

## 1. 发布门禁表（REL-M4）

| ID | 门禁 | 通过标准 | 当前（03:50） | 证据 / 缺口 | 负责人 | 状态 |
|---|---|---|---|---|---|---|
| REL-M4-01 | 代码冻结 / 内容冻结 | 三城 XL-A、两走廊、19 地标、玩法、文档全部定稿；不再有新功能/内容提交；打 release 分支或 tag | 仍在活跃提交（`173483a` 等 WIP）；多 agent 并行 | 无冻结 commit / tag；`git log` 仍在增长 | lead | ⬜ ⛔ |
| REL-M4-02 | 终版构建 | `Build.bat ShanhaiEditor Win64 Development` → `Result: Succeeded`；0 error | 随改动持续构建（`gc-build-17.log` 03:35 成功；`cc-build.log` 03:39；`wc-build.log` 03:39 进行中） | 需在**冻结 commit** 上做一次干净终版构建并留日志 | world-core / gameplay-core / lead | 🟡 ⛔ |
| REL-M4-03 | 世界三城 + 双走廊实跑 | `world`、`chongqing`、`xian`、`chengdu`、`corridor` 全部 0 Fatal/Assertion/Ensure/Save failed；`[World][Assert]` 均为 `PASS (XL-A)` / `PASS (full corridor)`；地标 `placed=need, missing=0` | 重庆 XL-A 首跑 03:47（23.27 km/8 区/377 栋/35 停靠；placed=3/6 → **PENDING**）；成都 XL-A 首跑 03:49（26.89 km/8 区/381 栋/32 停靠；placed=3/8 → **PENDING**）；西安未实跑；走廊原型；`world` 仅 P1 | `cc-chongqing.log`、`cc-chengdu.log`；两城仅差地标 GLB 导入；西安/走廊/终版 world 待跑 | city agents + world-core + lead | 🟡 ⛔ |
| REL-M4-04 | 玩法全量复跑 | `market`、`explore`、`career`、`multistop` 在**终版构建**上全部 `RESULT: ALL PASS`、0 critical；三城独有机制/经济终验 | 4 脚本最新各自 PASS（market4 03:38、explore2 03:18、career2 03:24、multistop4 03:47）；机制/经济/人工未终验 | 终版构建上未统一复跑；独有机制无验收脚本 | gameplay-core + lead | 🟡 ⛔ |
| REL-M4-05 | M4 bench 6 组合 | 2 scene（city=重庆主城 S≈120 / highway=渝陕走廊 S≈2480）× 3 preset，High avg≥60 / 1% low≥30 / p99≤40 ms；Med≥90；Low≥120；报告 `artifacts/ue/` | **未跑**（旧 M3 bench 数据不适用）；`ShanhaiAuto.cpp` 已接新场景与参数 | 需冻结后、无其他 UE 进程时跑；记录机器配置/CSV；不达标则优化或降档 | lead + world-core | ⬜ ⛔ |
| REL-M4-06 | Dev 便携包 | `package.ps1` → `artifacts/package/Windows/Shanhai.exe`；0 error；清 `Engine/Saved/`、`Saved/`、`artifacts/`；文件数/体积/耗时留档 | 未打包（旧 r25 已废弃） | `〔FINAL: 文件数 / 字节 / 耗时〕` | lead | ⬜ ⛔ |
| REL-M4-07 | Shipping 包 | `package.ps1 -Config Shipping -Out artifacts\package_shipping` → `artifacts/package_shipping/Windows/Shanhai.exe`；文件数/体积/耗时留档 | 未打包 | `〔FINAL: 文件数 / 字节 / 耗时〕` | lead | ⬜ ⛔ |
| REL-M4-08 | 品牌校验 `verify_brand.ps1` | 两包 exe 的 FileVersion/ProductVersion/产品名/公司/版权/图标/PE 全部回读一致；退出码 0 | 未跑（无 M4 包）；脚本/图标（`unreal/art_src/app_icon/app.ico` 148,000 B + 16–256 px）已在库 | `.\tools\win\verify_brand.ps1 -Out artifacts\package, artifacts\package_shipping -ExtractDir artifacts\ue\brand-verify` | lead | ⬜ ⛔ |
| REL-M4-09 | 新包实跑 | Dev 与 Shipping 包各实跑核心脚本（至少 `world` 或 `chongqing` + `market`/`explore`/`career`/`multistop` + bench 1 组），0 critical；实跑图移出包、测试档清理；Shipping 无日志属正常（以结果/截图/存档判断） | 未做 | 需在打包后、干净 `%LOCALAPPDATA%\Shanhai\Saved\` 状态下跑；版本/存档路径确认 | lead | ⬜ ⛔ |
| REL-M4-10 | 截图终版 | `docs/screenshots/` 新增 ≥40 张 1440×900、编号连续；终版三城/走廊/玩法/新地标实拍；16:9 商店图 `〔FINAL: 数量〕` | `docs/screenshots` 仅 114–128（15 张，P1）；`artifacts/ue/ue-gc-*.png` 18 张未定号；16:9 未拍 | 终版 world 脚本重拍 + lead 统一编号；玩法图移入并重拍 | lead + world-core + gameplay-core | ⬜ ⛔ |
| REL-M4-11 | README / 地标对比 | README M4 终版：进度表/实机图/「地标复刻：参考图 vs 复刻」**19/19 条目**（按 PASS）+ 对比图；`SOP_STATUS.md` 终版 | 9/19 PASS 已进 README；回民街新交待审；余 9 项未进；README 为 02:30 快照；SOP_STATUS 为 03:15 快照；compare 19 张（成都 8 旧版） | 成都第 2 轮 + 回民街审 + 兵马俑 PASS 后逐件追加；lead 同步 README 数字 | lead + landmark agents | 🟡 ⛔ |
| REL-M4-12 | 地标 SOP 全部 PASS | `SOP_STATUS.md` 19/19 条目 PASS（参考图/SOURCES/plan/GLB+previews+manifest/review PASS/compare/README 全齐）；lead 看图核验 | lead 审计 9/19 PASS：重庆 6/6；西安 3 项；回民街 `2ac9b9d` 已提交（review 自评 PASS）待 lead 审计；成都 0/8 首轮 FAIL 重做；兵马俑拼装中 | 成都 8 件第 2 轮评审；回民街审图；兵马俑；compare 当前 19 张 | landmark-chengdu / landmark-xian / lead | 🟡 ⛔ |
| REL-M4-13 | 地标导入与落位 | 19 条目 GLB 全部导入（`landmark/<city>/<slug>`），`imported_assets.json`/`.generated.inl` 合并，重编 C++；三城 `[World][Landmark] placed=need, missing=0` | 03:52 仅 7 个组（cq_hongyadong/jiefangbei/raffles、xa_giant_pagoda、cd_kuanzhai/jinli/panda）；`cc-chongqing.log` placed=3/6（缺 cq_libazi/cq_suodao/cq_panlong）；`cc-chengdu.log` placed=3/8（缺 cd_chunxi/cd_tianfu/cd_anshun/cd_caotang/cd_global）；`wc-import-landmark5.log` 03:52 进行中 | 完成导入 + 清单合并 + 重编 + 断言；成都第 2 轮 GLB 需重导；回民街/兵马俑需导入 | world-core + lead | 🟡 ⛔ |
| REL-M4-14 | 存档 v4 / 旧档 / 损坏档 | 新档 v4 读回一致；v3 归档 `shanhai_career_legacy_v3.json` 不崩不迁；`.corrupt`/`.bak` 恢复；`orig-save` SHA-256 `72ABABD9…` 不变 | `explore` 已验 v3 归档/读回 PASS；损坏档探针本轮未跑；原档存在 | 补 S-04 探针；终版复跑；确认发布包存档路径（Shipping `%LOCALAPPDATA%\Shanhai\Saved\`） | gameplay-core + lead | 🟡 |
| REL-M4-15 | 文档同步与占位替换 | 本套 5 份 M4 文档 + `FAB_SCANS`/`ASSET_SOURCES` 全部 `〔FINAL〕` 替换；数字与实测/README 一致；`docs/CITY_*_M4.md` 验收节填实；无 mojibake | 5 份 M4 文档 + 2 本台账已写（本次提交）；`〔FINAL〕` 多处待替换；`CITY_CHENGDU_M4.md` / `CITY_XIAN_M4.md` §8 待填；`CITY_CHONGQING_M4.md` 首跑结果待补 | lead 终稿统一替换；核对不一致（见 §0 与 QA §3） | lead + release-m4 | 🟡 ⛔ |
| REL-M4-16 | 遗留缺陷清零 / 豁免 | 无 P0/P1 未关闭缺陷；其余有书面豁免与商店页披露 | 已知：XL-A/地标/导入/bench/打包/截图未完成；旧档 v1/v2 未单独验；人工 QA 未做 | 见 QA §3；逐项关闭或豁免 | lead | ⬜ ⛔ |
| REL-M4-17 | Go / No-Go 复签 | 负责人按 §4 逐项签核；`Go` 仅在所有 ⛔ 项关闭且用户同意可售卖后 | **No-Go**（03:50 HKT） | 本文件当前生效结论 | lead | ⛔ |

---

## 2. 必做（阻断上架 / 关闭前不得发布）

- [ ] **1. 内容冻结**：三城 XL-A（≥20 km / 6–8 区 / 250–400 栋 / 25–40 停靠 / 地标 6·5(+兵马俑)·8）、两走廊（15–25 km）、19 地标全部交付；确定最终版本号 `〔FINAL: 0.9.0 / 1.0.0〕`；打 release tag/分支。
- [ ] **2. 地标 19/19 PASS**：成都 8 件第 2 轮重做 → lead 逐件看图 PASS + compare 更新；西安回民街（`2ac9b9d` 已提交待审）→ lead 审图 PASS 或打回整改；兵马俑拼装 → PASS + compare；`SOP_STATUS.md` 终版 19/19；README 逐件补齐。
- [ ] **3. 导入与落位**：19 条目 GLB 全量导入 `unreal/Content/Shanhai/landmark/...`，合并 `imported_assets.json`/`ShanhaiAssets.generated.inl`，重编 C++；三城 `placed=need, missing=0`。
- [ ] **4. 终版实跑**：`world` / `chongqing` / `xian` / `chengdu` / `corridor` 全绿（`PASS (XL-A)` / `PASS (full corridor)`）；`market` / `explore` / `career` / `multistop` 在终版构建上全绿；0 Fatal/Assertion/Ensure/Save failed。
- [ ] **5. M4 bench 6/6 达标**：High avg≥60 / 1% low≥30 / p99≤40 ms；Med≥90；Low≥120；记录 CSV、机器配置、采样时长；不达标先优化（降建筑/灯/塔预算或调 preset）再复测。
- [ ] **6. 打包**：`package.ps1`（Dev）+ `package.ps1 -Config Shipping -Out artifacts\package_shipping`；清理包内 `Saved/`、`Engine/Saved/`、`artifacts/`、测试图；记录文件数/体积/耗时；确认 OFL 字体/NOTICES 随包、无旧中文字体。
- [ ] **7. 品牌校验**：`verify_brand.ps1` 两包退出码 0（FileVersion/ProductVersion/产品名/公司/版权/图标/PE 回读一致）。
- [ ] **8. 新包实跑**：Dev + Shipping 在打包态各跑核心脚本（至少 1 个世界脚本 + 4 个玩法脚本 + bench 1 组），0 critical；测试档清理；截图移出包；Shipping 存档 `%LOCALAPPDATA%\Shanhai\Saved\` 写读正常。
- [ ] **9. 截图与 README**：`docs/screenshots` 新增 ≥40 张 1440×900 终版实拍（三城 XL-A/走廊/玩法/新地标/对比图）；README 同步终版数字与地标章节；16:9 商店图 `〔FINAL: 数量〕`（若要做商店页）。
- [ ] **10. 文档终稿**：本套 5 份 + 两本台账所有 `〔FINAL〕` 替换；`CITY_*_M4.md` 验收节填实；`STORE_PAGE` 定价/发售日/版本/系统需求替换；`CHANGELOG` 定稿日期/版本。
- [ ] **11. 遗留与豁免**：QA §3 逐项关闭或书面豁免（至少：损坏档探针、旧档 v1/v2、人工 QA、干净机、安装器/签名）；
- [ ] **12. Go/No-Go 复签**：lead 签核；且用户明确同意「可售卖」之前，保持**非商业原型、暂不售卖**。
- [ ] **13. 发布后/商业发行前（非本轮阻断，但不得跳过）**：法务复核（CC-BY 署名、Fab Standard 条款、真实建筑/商标/标识、参考图不入包）、隐私/EULA/年龄分级、商店后台素材（Logo/胶囊/预告片/Press Kit）、代码签名与安装器、干净机与 Win10 验证、英文 UI（如需要）。

---

## 3. 可选 / 不阻断本轮原型（推迟或明确不做，商店页需如实披露）

| 项 | 决定 | 说明 |
|---|---|---|
| 安装器 / 卸载器 / 代码签名 / SmartScreen | ⬜ 推迟 | 本轮仅绿色便携包（Dev / Shipping） |
| 干净机（未装 VS/UE）验证、Win10 / 低端硬件 | ⬜ 推迟 | 发布前再做；当前仅开发机 Win11 |
| Logo / 胶囊图 / Key Art / 预告片 / Press Kit | ⬜ 待做 | 见 [`RELEASE_MATERIALS.md`](RELEASE_MATERIALS.md)；不影响原型验收 |
| 16:9（1920×1080）商店截图 | ⬜ 待做 | 现有 1440×900（16:10）；商店需 16:9 重拍/裁切 |
| 英文 UI / 多语言 | ⬜ 不做 | 仅简体中文；英文名/文案待定稿 |
| 手柄 / 方向盘 | ⬜ 不做 | 仅键盘 + 鼠标 |
| 联机 / Co-op / 排行榜 / 云存档 | ⬜ 不做 | 单机离线 |
| Steam / itch.io 后台、成就 API、云存档 | ⬜ 不做 | 未接平台 |
| 音频人耳试听/混音、音乐/电台 | ⬜ 待做/不做 | 无音乐/电台；环境音沿旧版未重听 |
| 4K / 超宽屏 / 全屏切换 / 改键 / 辅助功能 | ⬜ 不做 | 1440×900 设计基准 |
| 人工 QA 全流程（真实键鼠手玩、长跑） | ⬜ 待做（建议至少 1 轮） | 自动脚本只覆盖数据/状态机/固定路线 |
| 三城独有机制深度玩法（坡道物理/时段限速/货损等） | 🟡 视时间 | 文案/数据已入配方，机制验收未做；可作为 P2 迭代 |
| 成渝/渝陕走廊风景继续丰富（更多服务区/观景点） | 🟡 视时间 | 全段达标后再打磨 |
| 成都第 2 轮后的进一步旧化/减面（Jinli 416k） | 🟡 可选 | 已记录于成都 SOURCES |

---

## 4. 门禁命令速查（lead 执行）

```powershell
# 1) 冻结后构建
& 'C:\Users\zunff\Epic Games\UE_5.9\Engine\Build\BatchFiles\Build.bat' ShanhaiEditor Win64 Development `
  -Project='C:\code\driver\unreal\Shanhai.uproject' -WaitMutex -FromMsBuild

# 2) 世界/城市/走廊（逐个单实例；日志 artifacts/ue/<name>.log）
#    world / chongqing / xian / chengdu / corridor
# 3) 玩法
#    market / explore / career / multistop
# 4) bench 6 组合（示例；repeats/sample 以 lead 方案为准）
#    -ShanhaiScript=bench -ShanhaiBenchRepeats=2 -ShanhaiBenchSampleSeconds=25
#    单跑过滤：-ShanhaiBenchScene=city|highway -ShanhaiBenchPreset=high|medium|low
# 5) 打包 + 品牌
.\package.ps1
.\package.ps1 -Config Shipping -Out artifacts\package_shipping
.\tools\win\verify_brand.ps1 -Out artifacts\package, artifacts\package_shipping -ExtractDir artifacts\ue\brand-verify
# 6) 新包实跑（Dev / Shipping；测试档清理、实跑图移出包）
# 7) git：只 add 自己的文件；push 后 git ls-remote origin main 核对
```

**bench 场景（代码已接）**：`city` = 重庆主城（`WorldPlaceTruck(120, 1.85, 12)`）；`highway` = 渝陕走廊（`WorldPlaceTruck(2480, 2.15, 12)`）。`-ShanhaiBenchScene/-Preset/-Repeats/-SampleSeconds`；门槛：High avg≥60 / 1% low≥30 / p99≤40 ms；Med≥90；Low≥120。

**发布判定填写（终版）**：
- 判定：`〔FINAL: Go / No-Go〕`（当前 **No-Go**）
- 依据 commit / 包：`〔FINAL: commit + Dev/Shipping 包 SHA-256〕`
- 签核人 / 时间：`〔FINAL: lead / 2026-12-22 __:__ HKT〕`
- 用户是否同意可售卖：**否（暂不售卖，仅非商业原型）**

---

## 5. 当前生效结论

> **No-Go（2026-12-22 03:50 HKT）**：M4 仍为**非商业原型 / 开发中**，未达可上架标准，**暂不售卖**。本清单 §2 的 13 项必做全部关闭并完成 Go 复签之前，任何对外发布（含收费 EA / 商店上架 / 公开发布包）均不得进行；`STORE_PAGE.md` 保持「非商业原型 · 暂不售卖」口径。
