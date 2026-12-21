# 上架前核对清单 / Release Checklist

> **项目**：《山海之间 / Shanhai Between》（Windows PC · Unreal Engine 5.9 原生版）
> **核对基线**：`main` 收尾 **`6e4151a`**（源码 `d3ae70a`：M3.1 AI 车流行为 v1；含 `00bf872` 引导/设置；本文件同步后以新 commit 为准）。最终双包（均源 `d3ae70a`）：**Development 便携包** `artifacts/package/Windows/Shanhai.exe`（**16:37**，105 s；**54 文件 / 1,049,788,395 B = 1001.2 MB** = Engine 26 + Shanhai 19 + 根 4 + Licenses 5；实跑 `traffic` 4/61 s PASS、`onboard` 2/19 s、`settings` 3/22 s、删档后 `cargo` 9/55 s、`shots` 8/37 s、`cruise` 22 s；运行一次会生成 `Engine/Saved/Config/Windows/Manifest.ini` 变 55 文件，交付前清 `Engine/Saved/`）与 **Shipping 候选发行包** `artifacts/package_shipping/Windows/Shanhai.exe`（**16:39**，99 s；**39 文件 / 827,867,300 B = 789.5 MB**；实跑 `traffic` 4/62 s PASS、`onboard` 2/17 s、`settings` 3/23 s、删档后 `cargo` 9/53 s、`shots` 8/35 s；存档 `%LOCALAPPDATA%\Shanhai\Saved\`）。两包均无 `artifacts/`/`Saved/`/旧包目录；`docs/screenshots` **75 张**（01–70 + 27b + 新增 71–74 车流自检；56 张 canonical 16:19 刷新；66–70 保留）。
> **候选版本号**：`0.9.0`（**未发布**）。`DefaultGame.ini ProjectVersion=0.9.0`、主菜单页脚 `PROLOGUE BUILD 0.9.0` 已统一；两包 exe 版本资源仍非 0.9.0（Dev `Shanhai.exe` 5.9.0；Shipping `Shanhai-Win64-Shipping.exe` `++UE5+Release-5.9-CL-61469031`；DEF-19，待清理）。
> **配套**：[`ROADMAP_V2.md`](ROADMAP_V2.md) §1/§7、[`PERF_BENCH.md`](PERF_BENCH.md) §8、[`FONT_PLAN.md`](FONT_PLAN.md) §10、[`DESIGN_M3_CARGO.md`](DESIGN_M3_CARGO.md)、[`QA_CHECKLIST.md`](QA_CHECKLIST.md)（含 DEF 缺陷登记）、[`STORE_PAGE.md`](STORE_PAGE.md)、[`CHANGELOG.md`](CHANGELOG.md)、[`RELEASE_MATERIALS.md`](RELEASE_MATERIALS.md)。
> **状态图例**：✅ 已完成（有证据） · 🟡 进行中 / 部分完成 · ⬜ 未开始 · ⚠️ 待核实 / 风险 · ⛔ 阻塞上架

---

## 0. 结论摘要（先看这里）

**当前上架判定：⛔ 仍不建议公开发售（No-Go for public release）；已从「早期可玩版本」推进到「发布工程收尾阶段」。**

- **已清零/已解决（上一轮的发布阻塞项）**：
  - DEF-01 `F` 定速巡航真生效（卡车 >4 m/s 可开、稳态 14.2–14.4 m/s ≈ 52 km/h、踏板/手刹/再按 F 取消；`cruise` 自检 + 真机 `64-cruise-hud.png`）。
  - DEF-02 HUD 右上「C · 视角」「Ⅱ」可点 + hover（真机日志与实拍）。
  - DEF-04 存档：原子写 `.tmp`→替换、有效旧档 `.bak`、损坏留存 `.corrupt`、`.bak` 自动恢复 + 主菜单 Toast；探针 A/A2/B/C 通过；`Save` 返回 bool + 失败 Toast。
  - DEF-05 版本号：`ProjectVersion=0.9.0` + 菜单 `PROLOGUE BUILD 0.9.0`（exe 文件属性 5.9.0 仍待清理）。
  - DEF-06 字体：运行时 UI 全部换为 **SIL OFL 1.1**（Noto Sans SC Regular/Bold + 霞鹜文楷 Regular）；16:37 Dev（54 文件）与 16:39 Shipping（39 文件）两包内均 `Content/Fonts` 8 文件、`Licenses/Fonts` 5 文件、`NOTICES.txt` 11,971 B 含 FreeType + OFL；整包无旧中文字体；旧包目录已删除（任何历史备份含旧字体均禁止分发）。
  - DEF-07 截图：**75 张新字体版**（01–70 + 27b + 71–74 车流自检；含城市 11、货损 9、巡航/暂停 2、引导/设置 5、车流 4）；**56 张 canonical 于 16:19 重拍**（车流位置变化）；`09–16` 为保留支线历史图；全部 1440×900。
- **新一轮成果**：M2.3 山海城（第 6 合同、6 行合同板、6 节点/5 线可点地图 + P2 徽标）；M3.2 货物完好度（`cargo` 9 张）；M3.3/M5.2 首次 4 步欢迎引导（`onboarding`）+ 设置面板（`O`：画质低/中/高、主音量 0–100%，只读驾驶座/键位说明，`00bf872`）；**M3.1 AI 车流行为 v1（`d3ae70a` 16:40）：同向跟驰（<34 m、硬间距 7.2 m）、前车让行（匹配玩家速度、约 26 m、硬下限 9.2 m、路侧 ≤0.9 m、级联）、后车跟随（17 m、硬下限 15.5 m）、对向避让（72 m 起外摆：高速 -6.1/-8.8、非高速 -4.8），不穿玩家/彼此/未避让车；新增 `-ShanhaiScript=traffic` 4 阶段自检 PASS（Dev `ticks=4911 / minGapPlayer=25.95 / minGapCarCar=28.39 / overlaps=0 / yields=4 / evades=10`）**；M4.1/M4.2（Editor 1× 对照 + Development 打包版 2×1080p 6/6 达标：High highway 90.4 / city 136.4 fps）。**16:37 Dev（54 文件 / 1001.2 MB，105 s）与 16:39 Shipping（39 文件 / 789.5 MB，99 s）最终重打包（源 `d3ae70a`）**并实跑 `traffic` 4 / `onboard` 2 / `settings` 3 / `cargo` 9 / `shots` 8（Dev 另 `cruise` 22 s）全部通过；0 Fatal/Assertion/Ensure/Save failed；测试档已清、实跑图移出包。**DEF-10、DEF-20 已关闭；DEF-22 核心已解决；DEF-14 大部分缓解（车流行为 v1 已做，残项仍列）**。
- **剩余缺口（按优先级）**：
  1. **发布工程**：16:37 Dev（54 文件 / 1001.2 MB）与 16:39 Shipping（39 文件 / 789.5 MB）已最终重打包并实跑通过；引导、设置、AI 车流行为 v1 已做。剩余安装器/代码签名、图标/启动画面、两包 exe 版本资源（DEF-19）、Shipping bench 复跑与干净机验证；设置增强（`F4` 鼠标可点/键位重绑定/分辨率全屏等）；车流二期（红绿灯/路权/碰撞惩罚/变道/更多车型/车灯）。
  2. **验证收尾**：人工 QA（`QA_CHECKLIST.md` 尚未执行）；音效人耳试听与调音；Windows 10 / 低端硬件兼容；Shipping bench 复跑与最终签收。
  3. **上架物料与法务**：Logo/胶囊/库素材/预告片/Press Kit、1920×1080 16:9 商店截图；EULA、隐私政策、年龄分级问卷、第三方声明/Credits；定价/地区/平台后台/支持邮箱。
  4. **内容扩充（非阻塞首发，但对照 §1 未全达标）**：雪原/高原（M2.5）；≥8 种货物（当前 6 合同/6 货类）；多停靠点/随机事件；AI 车流行为；运河支线暂停迭代；英文 UI/手柄/Steam 集成等。
- **可做**：Coming Soon 页准备、内测、素材重拍与法务/发行准备；**不可**直接公开售卖或开启收费 EA。

**负责人**：`发布负责人 = lead`；其余按 `开发` / `美术·物料` / `QA` / `法务·发行（待指定）` 标注，由 lead 确认到人。

---

## 1. 版本、构建与分发（REL-V）

| ID | 核对项 | 状态 | 当前证据 / 差距 | 负责人（建议） | 完成条件 |
|---|---|---|---|---|---|
| REL-V01 | 版本号统一（游戏内/工程） | ✅ | `DefaultGame.ini ProjectVersion=0.9.0`；主菜单 `PROLOGUE BUILD 0.9.0 · UNREAL ENGINE 5.9`（`01-menu.png`）；CHANGELOG/商店页为 0.9.0。 | 发布负责人 + 开发 | 已达成；后续版本保持同改。 |
| REL-V02 | exe 版本资源 / 文件属性 | 🟡 | Dev `Shanhai.exe` FileVersion 5.9.0；Shipping `Shanhai-Win64-Shipping.exe` = `++UE5+Release-5.9-CL-61469031`、根 `Shanhai.exe` 5.9.0；均非 0.9.0（DEF-19）。 | 开发 | 设置版本资源（0.9.0、公司/产品名、版权），重打两包后核对「属性→详细信息」。 |
| REL-V03 | Shipping 配置打包 | ✅（候选包）/ 🟡 bench | **16:39 最终重打包**（源 `d3ae70a`，`package.ps1 -Config Shipping -Out artifacts\package_shipping`，**99 s**）→ `artifacts/package_shipping/Windows/Shanhai.exe`；**39 文件 / 827,867,300 B = 789.5 MB**；实跑 `traffic` 4/62 s PASS、`onboard` 2/17 s、`settings` 3/23 s、删档后 `cargo` 9/53 s、`shots` 8/35 s 通过；26 张移存 `artifacts/ue/shipping-run-shots3/`；`%LOCALAPPDATA%\Shanhai\Saved\`：`onboarding:1, quality:0, volume:70`，cargo+shots 后 `money=28843 lv=2 truckRuns=5`；0 Fatal/Assertion/Ensure/Save failed；测试档已清；无日志属正常；**未跑 bench**。 | 开发 + 发布负责人 | Shipping bench 复跑；干净机验签；安装器/签名/图标另行完成。 |
| REL-V04 | 体积瘦身 / 打包清理 | 🟡（清理 ✅） | **16:37 Dev：54 文件 / 1,049,788,395 B = 1001.2 MB**（Engine 26 + Shanhai 19 + 根 4 + Licenses 5；无 `Engine/Saved/`、`artifacts/`、`Shanhai/Saved/`；运行后生成 `Engine/Saved/.../Manifest.ini` 变 55，交付前清）；**16:39 Shipping：39 文件 / 827,867,300 B = 789.5 MB**（Engine 11 文件 29.4 MB + Shanhai 19 + 根 4 + Licenses 5；`Shanhai-Win64-Shipping.exe` 187,458,048 B）；两包无 `artifacts/`/`Saved/`/旧包（**DEF-20 ✅**）；实跑图移存 `artifacts/ue/package-run-shots?`/`shipping-run-shots3/`（Shipping 26 张），不入包。 | 开发 + 发布负责人 | 每次实跑后清 `artifacts/`/`Saved/`/`Engine/Saved/` 与 `%LOCALAPPDATA%\Shanhai\Saved\` 测试档；进一步瘦身评估（如 `-D3D12TargetedShaderFormats`）。 |
| REL-V05 | 独立运行与干净机验证 | 🟡 | 16:37 Dev 与 16:39 Shipping 均在开发机（Win11，未启动 UE/编辑器）实跑 `traffic`/`onboard`/`settings`/`cargo`/`shots`（Dev 另 `cruise`）通过（Dev 有 `pkg5-*.log`；Shipping 无日志属正常）；**仍未在未装 VS/UE 的干净机验证**；两包 `NOTICES.txt` + `Licenses/Fonts` 已齐。 | QA + 开发 | 干净 Win10/Win11 64 位 VM 启动和全流程（两包）；缺 VC++/DX12 场景记录；必要时自带前置依赖。 |
| REL-V06 | 安装器 / 便携包形态 | ⬜ | 仅便携文件夹（Development 与 Shipping 候选均为绿色免安装）；无安装器/卸载器；Shipping 存档位于 `%LOCALAPPDATA%\Shanhai\Saved\`，装到 `Program Files` 的写权限未验证（存档写入失败有 Toast，但未真机人为制造写失败）。 | 发布负责人 + 开发 | 确定发行形态（安装器或便携）；安装/卸载/升级保留存档行为验证。 |
| REL-V07 | 代码签名 / 平台信誉 | ⬜ | 无签名证书，无 SmartScreen 信誉；未配置 Steamworks/itch 发布。 | 发布负责人 + 法务·发行 | 决定签名；完成平台账号、税务/银行、商店草稿。 |
| REL-V08 | 图标（exe / 窗口 / 任务栏） | ⬜ | 仍无自定义图标资源（`unreal/Build/Windows` 仅 FileOpenOrder 日志；默认 UE 图标）。 | 美术·物料 | 产出 `.ico`（16–256 px）并配置；打包后核对 exe/任务栏/Alt-Tab。 |
| REL-V09 | 启动画面 / Splash | ⬜ | 无自定义启动图/Splash 配置。 | 美术·物料 | 决定是否制作并验证。 |
| REL-V10 | 窗口 / 全屏 / 默认画质 | 🟡 | 默认窗口化（1440×900 启动脚本；可 `-ResX/-ResY`、可缩放）；默认应用 High 画质，`-ShanhaiQuality=low\|medium\|high` 可覆盖；无全屏/分辨率/画质设置界面。 | 开发 | 决定默认窗口/全屏策略；最好补最小设置界面或 FAQ 说明启动参数。 |
| REL-V11 | 可复现构建 | 🟡 | `package.ps1 -Out` 可产出两包：`.\package.ps1`（Dev **105 s** → 54 文件）或 `.\package.ps1 -Config Shipping -Out artifacts\package_shipping`（Shipping **99 s** → 39 文件）；白名单同步 OFL 字体、清旧字体/许可块；仍依赖本机 UE 5.9、`assets/external`、DDC；无 CI。 | 开发 | 从干净 clone 到两包 exe 的步骤/耗时记录；CI 或脚本化构建清单与校验。 |
| REL-V12 | 构建归档与校验 | 🟡 | 包源对应：16:37 Dev 与 16:39 Shipping 均源 `d3ae70a`（文档/脚本收尾 `6e4151a`）；旧包已删；`artifacts/` gitignore；两包 `Content/Fonts/SHA256SUMS.txt` 存在；仍无完整发布包 SHA-256 / 归档 zip / 构建清单。 | 发布负责人 | 归档两包候选 zip + SHA-256 + 源码 commit + 构建时间；任何历史旧包不得分发。 |
| REL-V13 | 自动演示回归 | ✅（开发 + 两包实跑） | 开发版：`shots` 8 / `cruise` / `cargo` 9 / `highway` 6 / `coast` 6 / `weather` 6 / `garage` 14 / `city` 11 / `cockpit` 5 / `onboard` 2 / `settings` 3 / **`traffic` 4 阶段 PASS** 通过。**16:37 Dev**：`traffic` 4/61 s PASS、`onboard` 2/19 s、`settings` 3/22 s、删档后 `cargo` 9/55 s、`shots` 8/37 s、`cruise` 22 s；**16:39 Shipping**：`traffic` 4/62 s PASS、`onboard` 2/17 s、`settings` 3/23 s、删档后 `cargo` 9/53 s、`shots` 8/35 s；两包 0 Fatal/Assertion/Ensure/Save failed；测试档已清；实跑图移出包。**最终两包未重跑 `garage`/`city`/`highway`/`coast`/`weather`/`bench`**。 | QA | Shipping 包补 `bench`（及 `garage`/`city` 如需）；最终 Shipping 包产出后重跑全量并复签。 |
| REL-V14 | 人工 QA 执行 | ⬜ ⛔ | `QA_CHECKLIST.md` 已按最终事实更新；**尚未执行**（真实键鼠巡航/按钮/暂停/靠台、货损手工驾驶、删档/坏档手工复现、分辨率、人耳音频等）。 | QA | 按清单完成一轮并签核；P0/P1 缺陷清零或书面豁免。 |
| REL-V15 | 发布分支 / tag | ⬜ | 仍单分支 `main`，无 `release/0.9.0` 或 `v0.9.0` tag。 | 发布负责人 | 发布前切 release 分支/打 tag 并冻结新功能。 |

---

## 2. 游戏内体验、引导与设置（REL-G）

| ID | 核对项 | 状态 | 当前证据 / 差距 | 负责人（建议） | 完成条件 |
|---|---|---|---|---|---|
| REL-G01 | 首次启动引导 / Onboarding | ✅（`00bf872`，14:55；最终包含于 `d3ae70a`） | 全新档（或旧档缺 `onboarding`）首次进主菜单弹出「欢迎加入山海联运」4 步欢迎卡（进车库接合同 / 上路驾驶与巡航 / 结算与货损 / 投资与成就）；`Enter`/`Space`/点「开始联运」关闭并写 `onboarding:1`，`G` 关闭并直接进车库；引导显示时其他菜单键被抑制；看过后不再出现；最终包 `onboard` 实跑 2 张/19 s（Dev）、17 s（Shipping），存档 `onboarding:1, quality:0, volume:70, money:17156`；截图 66/67（保留）。**无游戏内重看入口**（删档或 JSON `onboarding` 改 0 可重看）。 | 开发 + 设计 | 人工 QA A-08/B-06 复验；决定是否补重看入口；文档/商店已如实。 |
| REL-G02 | 核心循环 | ✅ | 菜单→车库→6 合同（含货类/限时/等级）→驾驶（3 视角/巡航/F4/环视/后视镜）→靠台→结算（含货物/扣款/明细）→投资→成就/Ledger/地图→存档闭环；自动演示与打包冒烟通过。 | lead | 人工 QA 复核。 |
| REL-G03 | 设置面板（画质/音量）与显示设置 | 🟡 | **设置面板已做（`d3ae70a`）**：主菜单/暂停页 `O` 或右上「O · 设置（画质/音量）」胶囊；画质预设低/中/高（默认高，实时 `ApplyPreset` + 写 `quality` 0/2/1）；主音量 0–100%（10% 步进 + 写 `volume`；`M` 同步）；驾驶座视角/键位为只读说明；`W/S`、`A/D`、鼠标胶囊/行/音量条/返回、`Esc`/`O`；`settings` 实跑 3 张/22 s（Dev）、20 s（Shipping），存档 `quality:2, volume:100`；截图 68–70。**未做**：分辨率/全屏 UI、键位重绑定、鼠标灵敏度、语言/手柄；`-ShanhaiQuality` 仍作会话覆盖。 | 开发 | 人工 QA B-07/B-08、N 节复验；决定是否补分辨率/全屏/改键等；商店/FAQ 如实列明设置范围。 |
| REL-G04 | 键位设置 / 鼠标选项 | ⬜（部分说明） | 键位硬编码；设置面板与 F4 面板均仅「只读/说明」，无改键界面；F4 面板仅支持 `W/S`、`A/D`、`R`、`Esc`/`F4`，鼠标不可点；鼠标灵敏度不可调。 | 开发 | 提供改键/F4 鼠标可点/灵敏度，或明确不支持并在商店与设置面板披露（现已只读说明）。 |
| REL-G05 | 音量 / 音频设置 | 🟡（滑条已做） | **设置面板主音量 0–100%（10% 步进，写 `volume`）**；驾驶中 `M` 四档 0/35/70/100% 同步写档；默认 70%；旧档缺省 70%；`settings` 实跑音量 100% 通过；无音乐/声道/设备选择。 | 开发 + 音频 | 人工 QA H 节试听与音量条复验；无音乐/声道选择如实披露。 |
| REL-G06 | 手柄 / 方向盘 | ⬜ | 仅键盘 + 鼠标；无手柄/振动/方向盘支持。 | 发布负责人 | 接受并在商店/标签/FAQ 披露，或排期支持。 |
| REL-G07 | 退出 / 重置入口 | 🟡 | 仍无游戏内「退出游戏」与「重置/删除存档」按钮（DEF-08）；关闭窗口可退出；重置靠手动删 `Saved` 文件（QA M-03）。 | 开发 | 增加退出与重置存档（二次确认）入口，或至少在 FAQ 写清并接受现状。 |
| REL-G08 | HUD 视角/暂停按钮可点 | ✅ | 驾驶中光标可见；悬停高亮；点击「C · 视角」→ `CycleView`、「Ⅱ」→ `TogglePause`；真机日志与实拍通过；右键环视不受影响。 | 开发 | 人工 QA 复验（F-02/O 节）。 |
| REL-G09 | `F` 定速巡航 | ✅（卡车） | 卡车 >4 m/s 可开，稳态约 14.2–14.4 m/s（约 52 km/h；无升级约 14.1）；踏板/手刹/再按 F 取消；HUD「自动巡航」徽标 + Toast；`cruise` 自检 + 真机 `64-cruise-hud.png`；巡航自动减速不计急刹货损。运河支线对称代码保留，未纳入本轮自动验收。 | 开发 + QA | 人工 QA D-06 通过；运河支线如恢复迭代再测。 |
| REL-G10 | 本地化（界面语言） | ⬜ | 仅简体中文；英文商店文案就绪，英文 UI 未实装。 | 发布负责人 + 开发 | 商店语言栏仅勾选简体中文并在页面注明；或排期英文化（含新 OFL 字体覆盖回归）。 |
| REL-G11 | 辅助功能 / 可读性 | ⬜ | 无字号/高对比/色弱/字幕/屏幕阅读器支持；新字体 10.5px 长底栏已收紧；1280×720 等小窗口可读性未测。 | 设计 + QA | 完成 QA 可读性记录；保证关键 HUD/告警可读；商店可说明现状。 |
| REL-G12 | 内容缺口如实披露 | ✅ | `STORE_PAGE.md`/`CHANGELOG.md` 已列「不在此版本 / 开发中」：雪原、≥8 货类、多停靠点/随机事件、**车流二期（红绿灯/路权/碰撞惩罚/变道/更多车型/车灯；v1 已做）**、设置增强（分辨率/全屏/改键等；基础引导/画质/主音量已做）、音效试听、英文 UI、手柄、Steam 集成、运河暂停迭代等；并明确 **AI 车流 v1 已做（不得再写纯视觉）**。 | 发布负责人 | 定稿前复核无把规划写成已上线；与 ROADMAP §7 一致。 |
| REL-G13 | 缺陷关闭/披露状态 | 🟡 | 已清：DEF-01/02/04/05/06/07/10/20；**DEF-22 核心已解决（引导 + 设置面板）**；**DEF-14 大部分缓解（M3.1 车流行为 v1，`d3ae70a`：`traffic` 4 阶段 PASS、0 重叠；残项：无红绿灯/路权/碰撞惩罚、2 车型/无灯/无变道、对向避让压路肩、城市静态车流；建筑/桥/护栏/树无物理碰撞）**；仍在：DEF-03 雨棚、DEF-08 退出/重置、DEF-09 音频试听、DEF-11…13、DEF-16–17、DEF-19 版本资源（两包非 0.9.0）、DEF-21 等（多为 P2/P3/口径）；Shipping 未跑 bench。 | 开发 + QA | 剩余 P1/P2 关闭或书面豁免；列入 Known Issues 并在商店/FAQ 披露。 |
| REL-G15 | AI 车流行为 v1（M3.1，`d3ae70a`） | ✅（v1） | 山路/海岸/城市 8 辆、高速 12 辆低模车（仍轿车/厢式车 2 种）具备：同向跟驰（<34 m、硬间距 7.2 m；高速内快/外慢各自成链）、前车让行（匹配玩家速度、约 26 m、硬下限 9.2 m、路侧 ≤0.9 m、级联）、后车跟随（17 m、硬下限 15.5 m、玩家停则停）、对向避让（72 m 起外摆：高速内道→-6.1 / 外道→-8.8 / 非高速→-4.8，不切入未避让外侧对向车，错过后回归）；回绕重置、加速度限幅 4.5/6.5 m/s²、不倒退。自检 `-ShanhaiScript=traffic` 4 阶段约 72 s（不写档）：`ticks=4914 / minGapPlayer=25.94 / minLatPlayer=3.00 / minGapCarCar=27.60 / minGapOncoming=0.01 / overlaps*=0 / yields=4 / evades=10 / verdict=PASS`；最终 Dev 包 4/61 s（`ticks=4911 / minGapPlayer=25.95 / minLatPlayer=3.06 / minGapCarCar=28.39` PASS）、Shipping 4/62 s PASS；截图 71–74。**仍无**红绿灯/路权/交叉口让行、交通碰撞惩罚（玩家撞 AI 车不伤货/不计 Hit，可能叠合穿过）、变道超车、刹车灯/车灯、更多车型；对向避让压外侧/路肩；城市 16 辆城市车流/12 辆路边停车静态。 | 开发 + QA | 人工 QA D-14 复验；二期列 Roadmap；文案只写 v1 范围，不得写「纯视觉/会穿车」或「红绿灯/碰撞惩罚已做」。 |
| REL-G14 | 运河支线口径 | ✅（文档/脚本） | 用户决定运河/船暂停迭代：游戏内保留可玩（主菜单卡片、合同第 3 行、地图青绿线、成就「三桥零磕碰」保留）；`shots` 8 张仅卡车山路、`cruise` 仅卡车、`bench` 仅 highway/city 6 组合；`docs/screenshots/09–16` 为保留支线历史图；商店/精选/预告片不主打。 | 发布负责人 + 开发 | 对外文案/素材/标签一致；如需恢复支线再单独立项。 |

---

## 3. 存档、异常处理与数据安全（REL-S）

| ID | 核对项 | 状态 | 当前证据 / 差距 | 负责人（建议） | 完成条件 |
|---|---|---|---|---|---|
| REL-S01 | 存档格式与自动保存 | ✅ | `Saved/shanhai_career.json`（version 2）；`shanhai_save.txt`（旧档迁移）；`shanhai_cockpit.txt`（F4/音量）；保存点：结算、购买、接单、切时段、改品牌/公司名、F4/音量；货损/连洁等不新增存档字段（货损运行时）。 | 开发 | QA M 节复核。 |
| REL-S02 | 旧档迁移 | ✅ | `LoadOrMigrate`：career JSON 缺失时从 `shanhai_save.txt` 迁移资金（max(旧,17156)）、重卡/运河趟数、最佳用时；不迁移成就/合同/升级/司机。打包探针 C（全删→新档 ¥17,156）与 B（双坏→旧档迁移）通过。 | 开发 | QA A-04/M-04 回归。 |
| REL-S03 | 原子写 + `.bak` 轮转 | ✅ | `Save`：序列化→严格回读校验→有效旧档备份 `.bak`→`.tmp`→`IFileManager::Move(Replace)` 原子替换；返回 bool；失败 `Save failed` + Toast「存档写入失败」；`Save backup`/`Save ok` 日志。撞车 9 次写档全部 `Save backup`+`Save ok`。 | 开发 | 人工 QA M-07/M-08；写失败 Toast 尚未真机人为制造写失败（仅代码审查 + 返回 false 分支）。 |
| REL-S04 | 损坏 / 非法存档恢复 | ✅（单代备份） | 探针 A：坏主档 + 有效 `.bak` → `.corrupt` 留存原内容 → 从 `.bak` 自动恢复（主档==`.bak` 哈希），主菜单常驻 Toast「存档异常，已从备份恢复」；A2：合法 JSON 但 `money:-5` → 判非法 → 同样恢复；B：主档+`.bak` 皆坏 → 旧档迁移（损坏 `.bak` 不被覆盖）→ 提示重置；C：全删 → 新档 ¥17,156。`.bak` 为**单代**备份。 | 开发 | QA M-05/M-06；决定是否需要多代备份/手动恢复入口。 |
| REL-S05 | 非法/越界字段容错 | ✅（已加强） | 严格校验（`money` 缺失/负数、`xp/level` 非法、`brand/weather/up*` 越界、数量为负、类型错误等 → 判损坏）；`weather` 0–3、`brand` 0–2、level≥1 等 clamp；未知 `activeContract` 结算走默认基础运费。 | 开发 | QA M-06 实测记录。 |
| REL-S06 | 游戏内重置 / 删档 | ⬜ | 仍无；只能关闭游戏后手动删除 `Saved/shanhai_career.json*` 与 `shanhai_save.txt`（QA M-03）。 | 开发 | 增加「重置存档」二次确认入口，或 FAQ 明确手动步骤。 |
| REL-S07 | 存档版本迁移 / 前向兼容 | 🟡 | `version=2` 仍无按版本分支逻辑；新字段靠缺省值；`.bak` 恢复的是上一份有效档；货损不进存档。 | 开发 | 定义后续版本迁移规则；用旧版存档实测新构建；补丁不得清档。 |
| REL-S08 | 强退 / 未结算行程 | ✅（按设计） | 运行中关窗/强杀不计奖励/趟数；最近落盘状态保留；接单时写 `activeContract`；无半写（原子写）。 | 开发 + QA | QA M-08/N-05 实测。 |
| REL-S09 | 存档隐私 | ✅ | 仅本地进度/设置/公司名等；无账号、无个人身份信息、无遥测；明文 JSON；`.corrupt` 留存本机。 | 发布负责人 | 隐私政策说明本地存档位置、`.bak/.corrupt` 与删除方式。 |

---

## 4. 许可、第三方资产与合规（REL-L）

| ID | 核对项 | 状态 | 当前证据 / 差距 | 负责人（建议） | 完成条件 |
|---|---|---|---|---|---|
| REL-L01 | 运行时字体合规（DEF-06） | ✅ | 运行时 UI 全部 SIL OFL 1.1：Noto Sans SC Regular/Bold + 霞鹜文楷 Regular（`unreal/ThirdParty/Fonts/` 8 文件 47,034,570 B）；**16:37 Dev（54 文件）与 16:39 Shipping（39 文件）两包均** `Content/Fonts` 3 TTF + 5 文本（47,034,570 B）、`Licenses/Fonts` 5 文件、`NOTICES.txt` 11,971 B 含 FreeType + OFL；整包路径无旧字体，清单无旧 UI/Fonts；旧包目录已删。 | 发布负责人 + 法务·发行 | 法务做最终确认；任何历史旧包均禁止分发；离线贴图脚本仍用系统字体烘焙位图（不随包分发字体），可选迁 OFL。 |
| REL-L02 | 第三方资产许可盘点 | ✅ | 详见 `RELEASE_MATERIALS.md` §四：随仓库/烘焙进 GLB 的外部贴图/模型/HDRI 全部 **CC0 1.0**（Poly Haven/ambientCG）或项目原创；Fab 候选未下载/未使用；未发现 CC-BY 强制署名素材或来源不明素材。 | 发布负责人 + 法务·发行 | 复核盘点；保留各套件来源记录。 |
| REL-L03 | 统一 NOTICES / Credits | 🟡 | 包内 `NOTICES.txt` 已含 FreeType + OFL 全文；仍缺完整 `THIRD_PARTY_NOTICES.md`/游戏内 Credits（CC0 致谢、UE/FreeType、OFL 字体、原创音频、引擎第三方）。 | 发布负责人 + 美术·物料 | 产出并随包/游戏内「关于」展示；`docs/ASSET_SOURCES.md` 已同步（§4 音频/字体）。 |
| REL-L04 | 引擎与插件合规 | 🟡 | UE 5.9.0 按 Epic EULA；运行时模块依赖见 `Shanhai.Build.cs`；`uproject` 启用 ProceduralMeshComponent + Editor-only Python/EditorScriptingUtilities；当前 `NOTICES.txt` 11,971 B。 | 法务·发行 + 开发 | Shipping 后复查引擎/插件 third-party notices；确认 Editor-only 插件不进发行包。 |
| REL-L05 | 项目代码 / EULA | 🟡 | 代码原创，仓库公开但未附开源 LICENSE；无 EULA/TOU；发行主体/版权行未定。 | 法务·发行 + 发布负责人 | 决定 LICENSE；准备 EULA、退款/支持条款、发行主体与版权行。 |
| REL-L06 | 商标 / 品牌 / 内容合规 | ⚠️ | 自创名称（山海之间/Shanhai Between、山海城、山海物流、枫桥号、云岭）；未做商标近似检索；场景桥名/地名为通用文化名称；未使用真实品牌 logo。 | 法务·发行 | 商标检索；确认无第三方 IP 误用；保留原创生成记录。 |
| REL-L07 | 音频原创性 | ✅ | 7 个 WAV 由 `tools/audio/make_audio.py` 确定性合成，无第三方采样/音乐；`assets/audio` 7 文件 1.25 MiB；未人耳试听（质量项 REL-G / DEF-09）。 | 音频 + 发布负责人 | 试听后混音；保留原创记录；补 Credits。 |
| REL-L08 | 自建/外部素材登记 | ✅（基本） | 自建 Blender 套件 + 程序化城市/招牌 + 城市图集（`city_signs.png` 4096×2560，44 格）；`assets/cc0_used` 18 JPG/60 MB；`assets/external` 仅 manifest + SOURCES（原始下载不在工作树）；无未登记素材入包。 | 美术·物料 | 冻结素材清单；任何新增素材先登记许可（CC0 优先，CC-BY 署名，禁来源不明）。 |
| REL-L09 | 平台内容调查 / AI 披露 | ⬜ | 未开始平台后台；需按 Steam 等最新规则填写 AI/程序化内容披露与内容调查。 | 发布负责人 | 完成平台内容调查与 AI 披露（如实说明脚本/AI 辅助+程序化生成）。 |

---

## 5. 商店页面素材与尺寸清单（REL-M）

> 规格为常见要求/策划口径，提交前以 Steamworks / itch.io 后台当日模板为准。`RELEASE_MATERIALS.md` 有逐张盘点与 8 张精选建议。

| ID | 素材 | 规格（常见） | 当前状态 | 现有/缺口 |
|---|---|---|---|---|
| REL-M01 | 主胶囊图 Main Capsule | 1232×706 | ⬜ 未开始 | 无；建议以 `38-coast-chase`（海岸灯塔）+ `45-city-gate`/`50-city-night` 为底设计 |
| REL-M02 | 小胶囊图 Small Capsule | 462×174 | ⬜ 未开始 | 无 |
| REL-M03 | 头图 Header Capsule | 920×430 | ⬜ 未开始 | 无 |
| REL-M04 | 竖版胶囊 Vertical Capsule | 748×896 | ⬜ 未开始 | 无 |
| REL-M05 | 库胶囊 Library Capsule | 600×900 | ⬜ 未开始 | 无 |
| REL-M06 | 库主视觉 Library Hero | 3840×1240（可裁 1920×620） | ⬜ 未开始 | 无 |
| REL-M07 | 库 Logo Library Logo | 1280×720 透明底 PNG | ⬜ 未开始 | 无独立 Logo（游戏内标题为 Slate 霞鹜文楷实时绘制；`logo_shanhai.jpg` 等是游戏内招牌） |
| REL-M08 | 页面背景 Page Background | 1438×810 | ⬜ 未开始 | 无 |
| REL-M09 | 商店截图 Screenshots | ≥5 张；推荐 1920×1080（16:9） | 🟡 部分 | **75 张 1440×900 新字体实测图**（01–70 + 27b + 71–74 车流）：覆盖 4 大卡车场景 + 货损 + 经营 + 地图 + 巡航/暂停 + 引导/设置（66–70）+ **车流自检（71–74）**；56 张 canonical 于 16:19 刷新；**无 1920×1080/16:9**；`21/24/26/09–16` 不宜作商店图；需演示档重拍 8 张。**16:39 Shipping 最终包可作重拍载体**（实跑 1440×900 正常，未 bench） |
| REL-M10 | 预告片 / Trailer | 1920×1080（或 1280×720），H.264 MP4，30/60 fps，建议 30–90 s | ⬜ 未开始 | 无视频/无配乐；建议分镜（海岸→山路巡航→山海城/夜街→高速→货损→车库/结算→Logo），不含运河主线 |
| REL-M11 | 商店文案 CN/EN | 标题/一句话/短描述/长描述/标签/系统需求/EA 说明/联系方式 | ✅ 草稿完成 | `STORE_PAGE.md` 已按 4 卡车场景 + 6 合同 + 货损 + 实测性能更新；`[待填]` 占位符与定价/发行主体待定稿；英文仅商店文案，无英文 UI |
| REL-M12 | 更新日志 / 版本说明 | 与最终包一致 | ✅ 草稿完成 | `CHANGELOG.md` 已含 M2.3/M3.2/M4/M5.1/M5.2；发布前按最终包补验证记录与已知问题 |
| REL-M13 | 开发者/发行商资料、Press Kit | 简介、Logo、key art、截图、预告片、事实清单 | ⬜ 未开始 | 无 Press Kit；`STORE_PAGE.md`/`CHANGELOG.md` 可作素材 |
| REL-M14 | 社区素材 / 动图 / 社媒切图 | 头像 184×184、Banner、GIF/短视频 | ⬜ 未开始 | 无 |
| REL-M15 | itch.io 素材 | Cover ≥630×500（或更大同比例）、截图、视频、标签 | ⬜ 未开始 | 无专用封面；可用素材同上 |

**缺口结论**：文案/日志/QA 清单已就绪；截图已有 75 张 16:10 新字体版可作底稿；**Logo、全部胶囊、库素材、1920×1080 商店精选、预告片、Press Kit 仍未制作**——这是除 Shipping/法务外最大的上架缺口。

---

## 6. 年龄分级、隐私政策与法务（REL-A）

| ID | 核对项 | 状态 | 当前证据 / 差距 | 负责人（建议） | 完成条件 |
|---|---|---|---|---|---|
| REL-A01 | 年龄分级问卷（IARC / 平台） | ⬜ | 未开始；未提交任何分级机构。内容事实：单人卡车驾驶、无暴力/血腥、无性内容、无烟酒毒品、无赌博、无内购/开箱、无在线互动/UGC；含轻微碰撞/货损（非暴力）。 | 发布负责人 + 法务·发行 | 完成平台内容问卷；预期低龄分级（以结果为准，不预先宣称）。 |
| REL-A02 | 中国大陆发行资质（如适用） | ⬜ | 未开始；未确认发行地区；无软著/版号材料。 | 法务·发行 + 发布负责人 | 明确首发地区；如在中国大陆正式运营发行，按要求准备软著、版号/备案、实名/防沉迷评估（如适用）。 |
| REL-A03 | 隐私政策 | ⬜ | 未撰写；游戏代码无遥测/分析/账号/联网上传（本轮仍无相关引用）；本地写 `Saved/`（`shanhai_career.json`、`.bak`、`.corrupt`、`shanhai_save.txt`、`shanhai_cockpit.txt`、日志）。 | 发布负责人 + 法务·发行 | 发布简明隐私政策（不收集个人数据；本地文件位置/删除；第三方平台按各自政策；如加崩溃上报/云存档则更新）；链接放到商店页/游戏内。 |
| REL-A04 | EULA / 用户协议 | ⬜ | 无（见 REL-L05）。 | 法务·发行 | 与隐私政策一并上线。 |
| REL-A05 | AI/程序化内容披露 | ⬜ | 资产/代码大量脚本程序化生成并 AI 辅助；按平台最新规则需申报。 | 发布负责人 + 法务·发行 | 平台问卷如实披露；确认无第三方版权训练产物直接入包（外部素材均 CC0 记录）。 |
| REL-A06 | 退款 / 客服 / 支持政策 | ⬜ | 未定；联系方式占位。 | 发布负责人 | 商店页写明支持邮箱、响应预期、Bug/存档反馈方式（附日志/存档）；遵守平台退款规则。 |
| REL-A07 | 地区/语言/内容适配 | 🟡 | 界面简体中文；无其他语言；无区域锁内容；无在线功能。 | 发布负责人 | 商店语言仅勾简体中文；不夸大支持语言；若在中国大陆发行另评估内容合规。 |

---

## 7. 定价、地区与平台后台（REL-P）

| ID | 核对项 | 状态 | 当前证据 / 差距 | 负责人（建议） | 完成条件 |
|---|---|---|---|---|---|
| REL-P01 | 定价（基础价 / EA 价 / 1.0 调价） | ⬜ | 未定；`STORE_PAGE.md` 为 `[待定]`；无售价记录。 | 发布负责人 | 确定人民币/美元基础价、EA/调价/首发折扣策略；回填商店页与后台。 |
| REL-P02 | 地区定价 / 货币 | ⬜ | 未开始；无区域定价表。 | 发布负责人 | 按平台推荐表核对主要地区；注意低价区/汇率。 |
| REL-P03 | 平台选择与账号 | ⬜ | 未确认 Steam/itch/两者；无 AppID/项目页；仅有 GitHub 公开仓库。 | 发布负责人 | 注册配置平台账号、商店草稿、Coming Soon 页、开发者验证、税务/银行。 |
| REL-P04 | 发售形态与日期 | ⬜ | 未定：Coming Soon / Playtest / Early Access / 直接 1.0；无日期。 | 发布负责人 | 确定形态与日期口径（建议先 Coming Soon，视 Shipping/素材/QA 完成度决定是否 EA）；统一商店/公告/README。 |
| REL-P05 | Demo / Playtest 策略 | ⬜ | 未定；现包约 1.0 GB，不宜直接作公开 Demo。 | 发布负责人 + 开发 | 如需 Demo/Playtest：范围（如山路+高速+海岸或含城市）、独立打包、存档隔离、反馈表单。 |
| REL-P06 | 平台功能（Steam 成就/云存档等） | ⬜ | 未接入；成就仅本地；无云存档/排行榜/创意工坊。 | 开发 + 发布负责人 | 决定是否首发接入；不做则商店不勾选、不宣传。 |
| REL-P07 | 商店页内容审核 | ⬜ | 文案已更新；未提交审核；内部附录需删除、占位符需替换。 | 发布负责人 | 定稿→删除内部附录→与素材/事实核对→提交平台审核。 |
| REL-P08 | 愿望单 / 社区预热 | ⬜ | 无 Coming Soon 页、无社媒/社区链接（占位）。 | 发布负责人 | 上线 Coming Soon 页与社区渠道；用 CHANGELOG/ROADMAP 素材发开发者日志。 |

---

## 8. 崩溃收集、日志与客服支持（REL-C）

| ID | 核对项 | 状态 | 当前证据 / 差距 | 负责人（建议） | 完成条件 |
|---|---|---|---|---|---|
| REL-C01 | 崩溃上报服务 | ⬜ | 无第三方（Sentry/BugSplat 等）；源码无 `CrashReport/Telemetry/Analytics` 引用；Shipping 默认崩溃行为未验证。 | 开发 + 发布负责人 | 评估轻量崩溃收集（可退出、隐私合规）或明确不做并在 FAQ 引导用户提交日志；若接入更新隐私政策。 |
| REL-C02 | 本地日志可获取性 | 🟡 | 日志前缀齐全（`Career loaded/settle`、`Save backup/ok/failed`、`Purchase`、`Weather`、`Company`、`Cargo hit/brake/turn`、`Bench`、`Cruise`）；打包版可 `-log`；`Saved/Logs/` 路径未写入玩家 FAQ。 | 开发 + 发布负责人 | 确认 `-log` 落盘位置并写入 FAQ/支持模板；提供「收集日志+存档」说明。 |
| REL-C03 | 崩溃/卡死复现与修复流程 | 🟡 | 有 ROADMAP 工作日志、自动/打包冒烟、缺陷登记；无 issue 模板/分级 SLA/公开 tracker。 | 发布负责人 + QA | 建 GitHub Issue 模板（版本、复现步骤、存档、日志、显卡驱动）；定义 P0/P1 响应；发布前清理已知崩溃/卡死。 |
| REL-C04 | 支持邮箱 / FAQ | ⬜ | 占位 `[待填]`；无工单/自动回复/FAQ 文档。 | 发布负责人 | 开通支持邮箱；准备 FAQ（操作键位/巡航、HUD 按钮、存档位置与重置、已知问题、退款指引）；商店公布。 |
| REL-C05 | 数据最小化 | ✅（现状） | 游戏不收集/上传个人数据；仅本地存档/设置/日志。 | 开发 + 法务·发行 | 任何新增遥测/崩溃上报/云存档前更新隐私政策与数据清单。 |

---

## 9. 补丁、热修与发布流程（REL-U）

| ID | 核对项 | 状态 | 当前证据 / 差距 | 负责人（建议） | 完成条件 |
|---|---|---|---|---|---|
| REL-U01 | 版本号规范 | ✅（0.9.0） | 候选 0.9.0 已统一到 `DefaultGame.ini` 与主菜单；exe 文件属性仍 5.9.0（REL-V02）。 | 发布负责人 + 开发 | 采用 `主.次.修订`；每次发布 tag + 版本文件 + 商店 build 说明；补 exe 资源。 |
| REL-U02 | 发布分支与冻结 | ⬜ | 仅 `main`；无 release 分支/冻结/只收修复规则。 | 发布负责人 | 发布前切 `release/0.9.x`；冻结新功能；修复走评审；合并回 main。 |
| REL-U03 | 构建与发布流水线 | 🟡 | `package.ps1` 已自动同步 OFL 字体、追加 `Licenses/Fonts` 与 NOTICES、清理旧字体/旧 UFont；仍全手工触发与上传；无 CI、无自动校验和/分阶段发布。 | 开发 + 发布负责人 | 脚本化「构建→自动回归→归档→SHA-256→上传」；SteamPipe/butler 或上传清单；保留上一版可回滚。 |
| REL-U04 | 更新日志与公告模板 | ✅（首版） | `CHANGELOG.md` 已更新 0.9.0 候选版与「维护约定」；尚无已发布版本参照。 | 发布负责人 | 每次补丁先写 CHANGELOG（玩家可读），同步商店 Patch Notes 与社区。 |
| REL-U05 | 存档前向兼容策略 | ✅（加固） | 原子写、`.bak` 单代恢复、`.corrupt` 留存、严格校验、旧档迁移；无按 `version` 分支迁移。 | 开发 | 后续变更存档结构：升级版本号 + 迁移函数 + 旧档实测；补丁不得静默清档。 |
| REL-U06 | 回滚方案 | ⬜ | 无平台回滚步骤/旧版安装包保留/回滚后存档兼容说明；旧包目录已删除（历史旧包含版权字体，本就不应作回滚发布）；当前以 16:37 Dev / 16:39 Shipping（均 `d3ae70a`）为候选基线。 | 发布负责人 + 开发 | 从最终候选包起保留干净构建包与校验和作为回滚基线；定义平台回滚/降级；确认回滚后存档可读（含 onboarding/quality/volume 缺省兼容）。 |
| REL-U07 | 热修（Hotfix）流程 | ⬜ | 未定义。 | 发布负责人 | 定义 hotfix 触发标准（崩溃/丢档/阻断功能）、从 tag 切分支、验证范围、快速打包与公告。 |
| REL-U08 | 玩家反馈闭环 | 🟡 | 公开仓库 + 内部 ROADMAP/CHANGELOG；无公开 issue 模板/路线图同步承诺。 | 发布负责人 | 建立「收到→复现→修复/排期→更新日志」闭环；定期同步商店公告。 |

---

## 10. 对照 ROADMAP §1 的「可上架」验收标准（内容与品质门槛）

> 来源：`docs/ROADMAP_V2.md` §1/§7 + 本轮收尾盘点。**运河支线不计入以下验收与性能口径**（用户 2026-12-21 决定）。

| 验收项 | 标准 | 当前状态 | 证据 / 差距 | 负责人（建议） |
|---|---|---|---|---|
| 内容体量 · 地貌 | ≥3 个地貌区域 | ✅ | 山路、高速、海岸、城市（4 个卡车主推）+ 保留运河支线；雪原/高原未做（M2.5） | 开发 |
| 内容体量 · 航线 | ≥6 个可接航线 | ✅ | 6 节点 / 5 线 / 6 份合同（含山海城配线）；可点选地图 + P2 徽标；无新城市解锁链 | 开发 |
| 内容体量 · 货物 | ≥8 种合同货物 | 🟡/⬜ | 6 份合同 / 6 货类（鲜货、急件、茶瓷、建材、海货、鲜配）；未达 8 种 | 开发 |
| 内容体量 · 天气/时段 | ≥4 种预设 | ✅ | 黄昏/正午/阴雨/夜晚，可切换并持久化；氛围级（无雨丝/湿滑/真实车灯） | 开发 + 美术 |
| 内容体量 · 水乡支线 | 保留且质量达标 | 🟡（暂停） | 保留可玩；按用户决定暂停迭代，不计入验收 | 发布负责人 |
| 核心循环 | 菜单→车库→合同→驾驶→结算→消费→解锁，全程存档 | ✅ | 已闭环；含 6 合同、货类/限时/等级、逐项结算（含货损）、投资、成就/Ledger/地图、存档加固；缺「新城市/新线路解锁」「研发/经销商」 | 开发 |
| 成长与成就 | 车库可见车辆/升级；公司/品牌/车队/司机/被动收入；成就统计 | ✅（基本） | 3 品牌色 + 3 公司名 + 2 车库/2 车/3 司机 + 8 成就 + Ledger；残项：司机履历、车辆涂装/车型差异、公司名自由输入 | 开发 |
| UI 完整 | 菜单/车库/合同/地图/公司/经销商/设置/暂停/结算，无占位/死路 | 🟡（核心已齐） | 核心屏齐全；HUD 视角/暂停按钮可点、F 巡航、版本/存档提示已修；**引导 + 设置面板（画质低/中/高、主音量）已做**；仍缺：分辨率/全屏设置、键位重绑定、鼠标灵敏度、F4 鼠标可点、经销商/研发、游戏内退出/重置（DEF-08）、引导重看入口 | 开发 |
| 体验 | 音效、环视、F4、车流自然、无穿帮 | 🟡 | 巡航/HUD 按钮已修；实时后视镜/环视/F4 可用；7 音效加载正常但**未人耳试听**、无音乐；货损/速度弧/城市夜景落地；**AI 车流行为 v1 已做（跟驰/让行/后车跟随/对向避让，`traffic` 4 阶段 PASS；残项：无红绿灯/路权/碰撞惩罚、2 车型/无灯/无变道、对向避让压路肩、城市静态车流；建筑/桥/护栏/树无物理碰撞 — DEF-14 大部分缓解）**；高速靠台雨棚遮挡（DEF-03）；F4 鼠标不可点 | 开发 + 音频 + 美术 |
| 品质 · 性能 | RTX 3050 Laptop / 1080p 中高 ≥50–60 fps；首次启动可接受；打包 exe 独立运行；中文正常 | 🟡（性能实测 ✅，最终双包待复跑） | **Development 13:44 打包版 2×1080p 6/6 达建议门槛**：High highway 90.4 / 81.1 / 12.19 ms、city 136.4 / 120.0 / 8.15 ms；Medium 135.5 / 168.0；Low 216.0 / 226.0；0 Fatal/Assertion。Editor 1× 对照：High 91.3 / 138.4 fps。1440×900 打包版 2× 亦达标。**16:37 Dev（含车流行为）与 16:39 Shipping 未重跑 bench**；中文字体 OFL 逐屏验收正常；首次启动时间/内存下限/低端硬件未记 | 开发 + QA |
| QA | 自动演示全通过并入 `docs/screenshots`；打包版实跑；文档同步；push | 🟡 | 开发版自动演示全绿；**16:37 Dev / 16:39 Shipping 实跑 `traffic` 4（4 阶段 PASS）、`onboard` 2、`settings` 3、`cargo` 9、`shots` 8（Dev 另 `cruise` 22 s）通过**；`docs/screenshots` **75 张**（新增 71–74 车流；56 张 canonical 刷新；66–70 保留）；**人工 QA 未执行**；README/ROADMAP/PERF_BENCH 已由 `6e4151a` 同步（含 M3.1、16:37/16:39 重打包） | QA + 发布负责人 |
| **总判定** | 达到 §1 全部标准 | **⛔ 尚未完全达成** | 内容与玩法已大体齐备（除 ≥8 货类、雪原等），发布阻塞缺陷/字体/版本/存档/性能实测已解决；**首次引导、设置面板、AI 车流行为 v1 已做（`00bf872`/`d3ae70a`），游戏内可感功能缺口基本清零**；剩余主要是 **安装器/图标/签名、Shipping bench/干净机验证、人工 QA、上架物料与法务/发行、内容扩充（≥8 货类、雪原等）、车流/设置二期**；当前为「发布工程收尾 / 可条件性 Coming Soon」阶段 | lead |

---

## 11. 发布前最终门禁（Go / No-Go）

| # | 门禁问题 | 当前回答（2026-12-21 14:2x） | 放行条件 |
|---|---|---|---|
| 1 | 版本号（游戏内/工程/CHANGELOG/商店页）一致？ | ✅ 基本一致（0.9.0）；两包 exe 版本资源仍非 0.9.0（DEF-19） | REL-V01 保持 + REL-V02 完成 |
| 2 | Shipping 包已在干净 Win10/11 机器独立启动、安装/解压、全流程通过？ | 🟡 **16:39 Shipping 最终包已在开发机实跑 `traffic`/`onboard`/`settings`/`cargo`/`shots` + 存档字段通过**；未在干净机验证、无安装器、未跑全量/bench | REL-V05/V06 + Shipping bench；干净机验证；最终签收 |
| 3 | 发布阻塞缺陷全部关闭或有书面豁免？（DEF-01/02/04/05/06/07/10/20 已清；DEF-22 核心已解决；DEF-14 大部分缓解；DEF-03/08/09/19 等仍在） | 🟡 发布阻塞项已清零；剩余多为 P2/P3 或发布工程 | `QA_CHECKLIST.md` R.1 更新 + 签核；遗留披露或修复 |
| 4 | 人工 QA 清单执行完毕并签核？（含真实键鼠巡航/HUD 按钮/暂停、**引导关闭与设置面板真实点击/键盘/音量条**、货损手工驾驶、删档/坏档、分辨率、音效试听） | ⬜ 未执行 | `QA_CHECKLIST.md` §S 签核 |
| 5 | 字体/第三方许可与 NOTICES/EULA/隐私政策就绪？ | 🟡 字体 OFL + 包内许可已就绪（✅）；统一 NOTICES/Credits、EULA、隐私政策未完成 | REL-L03/L05、REL-A03/A04 完成并经法务确认 |
| 6 | 年龄分级/内容问卷、定价/地区、平台后台、支持渠道就绪？ | ⬜ 否 | REL-A01、REL-P01–P08、REL-C04 完成 |
| 7 | 商店素材齐全且为 16:9 新版本？（Logo/胶囊/1920×1080 精选/预告片/Press Kit） | ⛔ 否：75 张 1440×900 新字体底稿可用，但 Logo/胶囊/16:9 精选/视频全缺；Shipping 候选包已可作重拍载体 | REL-M01–M15 完成；`STORE_PAGE.md` 占位符替换、内部附录删除 |
| 8 | 性能基准达标并完成打包版 + 2× 复测？ | 🟡 Development 13:44 包 2×1080p 6/6 达标（High highway 90.4 / city 136.4 fps；1440×900 2× 也达标）；**16:37 Dev / 16:39 Shipping 最终包未重跑 bench**；低端硬件/内存下限仍 `[待实测]` | Shipping 候选包按同协议复跑确认；回填低端/内存 `[待实测]` |
| 9 | 补丁/回滚/崩溃响应流程可用？ | ⬜ 否 | REL-U03/U06/U07、REL-C01/C04 完成或书面接受 |
| 10 | 包内实跑产物/旧包清理、exe 版本资源、旧字体隔离完成？ | 🟡 已清：旧字体、旧包目录、两包内 `artifacts/`+`Saved/`、Dev `Engine/Saved/`（**DEF-20 ✅**；Dev **54 文件 / 1001.2 MB**，运行后 `Manifest.ini` 使 54→55；Shipping 39 文件 / 789.5 MB）；未清：两包 exe 版本资源非 0.9.0（DEF-19） | 修两包版本资源并重打（REL-V02）；每次实跑后再清 `Engine/Saved/`/`artifacts/`/`Saved/` |
| 11 | 内容口径如实（运河降权；引导/设置/车流 v1 已做；雪原/≥8 货类/多停靠/随机事件/红绿灯/碰撞惩罚未写成已上线）？ | ✅ 文案/清单已如实；README/ROADMAP 已由 `6e4151a` 同步 | 发布负责人复核 `STORE_PAGE.md`/`CHANGELOG.md` 与旧文档 |

**Go/No-Go 结论（当前）**：**No-Go（公开发售）/ 条件性可准备 Coming Soon**。发布阻塞缺陷与字体/存档/版本/性能（Development 打包版 2×1080p 6/6）已解决；**首次引导 + 设置面板（`00bf872`）、AI 车流行为 v1（`d3ae70a`）已落地；16:37 Dev（54 文件 / 1001.2 MB）与 16:39 Shipping（39 文件 / 789.5 MB）最终重打包并实跑 `traffic`/`onboard`/`settings`/`cargo`/`shots`（Dev 另 `cruise`）通过；`docs/screenshots` 75 张——游戏内可感功能缺口基本清零（DEF-14 大部分缓解、DEF-22 核心已解决）**。剩余为发布工程与上架物料：安装器/图标/启动画面/签名、Shipping bench 与干净机验证、两包 exe 版本资源（DEF-19）、人工 QA、商店素材（Logo/胶囊/16:9 精选/预告片）与法务/发行（EULA/隐私/分级/定价/后台/支持）、内容扩充（≥8 货类/雪原等）与车流/设置二期。在人工 QA、素材与法务完成前，不公开售卖或开启收费 EA。

---

## 12. 建议优先级与未决问题（交给 lead 决策）

### P0（公开发售前必须完成）

1. **Shipping 最终包收尾 + 干净机验证**：16:39 包已重打包并实跑 `traffic`/`onboard`/`settings`/`cargo`/`shots`；补 Shipping bench 复跑（2×1080p）、干净机/Windows 10 验证与最终签收；修两包 exe 版本资源（DEF-19）；每次实跑后清理 `artifacts/`、`Shanhai/Saved/`、Dev `Engine/Saved/` 与 `%LOCALAPPDATA%\Shanhai\Saved\` 测试档。
2. **人工 QA 执行**：`QA_CHECKLIST.md` 全量一轮（含真实键鼠巡航/HUD 按钮/暂停/靠台、货损手工驾驶、存档探针人工复现、分辨率、音效人耳试听）；签核。
3. **上架物料**：Logo + 主胶囊（含其余胶囊/库素材）+ 1920×1080 精选 8 张（演示档、无运河、无 21/24/26）+ 预告片 + Press Kit。
4. **法务/发行三件套**：EULA、隐私政策、统一 `THIRD_PARTY_NOTICES`/Credits；年龄分级问卷；发行主体/定价/地区/平台后台/支持邮箱。
5. **设置与引导最小集**：至少首启提示 + 画质/分辨率/音量入口（或明确在商店/EA 页标为后续更新并取得接受）；游戏内退出/重置入口。

### P1（强烈建议首发前/EA 早期）

6. 引导/设置/车流增强（非阻塞）：`F4` 面板鼠标可点、键位重绑定、鼠标灵敏度、分辨率/全屏 UI、游戏内重看引导入口、分步教学；**车流二期：红绿灯/路权/交叉口让行、交通碰撞惩罚（撞 AI 车伤货/计 Hit）、变道超车、刹车灯/车灯/转向灯、更多车型、城市静态车流动态化**。
7. 打包版崩溃收集/日志获取说明与支持 FAQ（Shipping 默认无日志、Development 可 `-log`）；补丁/回滚/热修流程脚本化；安装器/图标/启动画面/签名。
8. 音效人耳试听与混音；无音乐/电台的预期管理。
9. 雪原/高原（M2.5）或明确写入 EA 路线图；更多货类（≥8）与多停靠点/随机事件（M3.2 二期）；AI 车流行为（M3.1）。
10. 城市已知瑕疵修复（山海中心侧墙、建筑细节/LOD、江面反射）、高速靠台雨棚机位（DEF-03）；README/ROADMAP 旧口径同步。

### P2（可上架后迭代）

11. 第二辆车可驾驶/差异、司机履历、涂装、公司名自由输入、运河支线是否恢复、跨海桥/渔港、英文 UI、手柄、Steam 成就/云存档、多代备份、离线贴图脚本迁 OFL、代码拆分（M4.4）。

### 未决问题

- **上线形态**：Coming Soon（不开放购买）还是 EA？首发是否等 Shipping 最终包 bench/安装器/签名/素材/人工 QA 全部完成？16:39 Shipping 最终包已可试跑；建议先 Coming Soon + 内测，不承诺日期。
- **定价**：基础价、EA 折扣、是否 Demo/Playtest 及范围。
- **发行主体 / 版权行 / 支持邮箱 / 社区渠道 / 年龄分级主体**。
- **性能最终口径**：Development 打包版（13:44）2×1080p 6/6 已达标，可作为现阶段对外系统需求依据；**16:37 Dev / 16:39 Shipping 未重跑 bench**，上线前按同协议复跑；系统需求「内存下限/低端显卡/Windows 10」是否在首发前完成实测或标注「待定」。
- **内容取舍**：是否在首发前补 ≥8 货类/雪原，还是以「4 场景 + 6 合同 + 货损」作为 EA 起点；运河支线是否仅保留不宣传。
- **exe 版本资源与视窗**：两包 exe 版本资源仍非 0.9.0（Dev `Shanhai.exe` 5.9.0；Shipping `Shanhai-Win64-Shipping.exe` `++UE5+Release-5.9-CL-61469031`；DEF-19），由谁改资源并重打两包；Shipping 提供绿色便携或安装器、图标/启动画面/签名由谁做；Shipping bench 与干净机验证责任人。
- **README/ROADMAP/PERF_BENCH 同步**：已由 `6e4151a`（源码 `d3ae70a`）记录 M3.1 车流行为 + `traffic` 自检、16:37 Dev（54 文件 / 1001.2 MB）与 16:39 Shipping（39 文件 / 789.5 MB）最终重打包、75 张截图、`package.ps1 -Out`、运河降权、DEF-10/20 收尾；本轮 5 个 release 文档同步后以新 commit 为准（`ASSET_SOURCES.md` 不变）。

---

## 13. 本轮交付与核对记录（可追溯）

- **本轮改动（仅 5 个文档）**：`docs/STORE_PAGE.md`、`docs/CHANGELOG.md`、`docs/QA_CHECKLIST.md`、`docs/RELEASE_CHECKLIST.md`、`docs/RELEASE_MATERIALS.md`（`docs/ASSET_SOURCES.md` 不变）；**未改** README/ROADMAP/PERF_*/FONT_PLAN/DESIGN_*/源码/截图，未构建、未运行 UE。
- **实测证据**：`docs/screenshots` **75 张**（01–70 + 27b + 71–74，全部 1440×900；新增 71–74 车流，56 张 canonical 16:19 刷新，66–70 保留）；`artifacts/package/Windows` **54 文件 / 1,049,788,395 B = 1001.2 MB**（Engine 26 + Shanhai 19 + 根 4 + Licenses 5；无 `artifacts/`/`Saved/`/`Engine/Saved/`；`Shanhai.exe` 368,040,960 B）；`artifacts/package_shipping/Windows` **39 文件 / 827,867,300 B = 789.5 MB**（无 `artifacts/`/`Saved/`；`Shanhai-Win64-Shipping.exe` 187,458,048 B）；两包 `Content/Fonts` 8、`Licenses/Fonts` 5、`NOTICES.txt` 11,971 B、无旧字体；`artifacts/ue/pkg5-*.log`、`shipping-run-shots3/`（26 张）；README/ROADMAP 16:40/16:45；`PERF_BENCH.md` §8.7 + 14:00 打包版 2× 记录；`FONT_PLAN.md` §10；`DESIGN_M3_CARGO.md`；`ShanhaiTruck.cpp UpdateTraffic` / `FTrafficCar`；`ShanhaiAuto.cpp`（`shots` 8、`cruise` 仅卡车、`bench` 6 任务、`onboard` 2、`settings` 3、**`traffic` 4 阶段**）；`ShanhaiCareer.cpp` 6 合同/货类/扣款 + `onboarding/quality/volume`。
- **未做/不在本轮范围**：不改源码/README/ROADMAP/PERF/FONT_PLAN/截图；不重打包；不执行人工 QA、Shipping bench 或性能复跑；不做法务/平台后台操作。
