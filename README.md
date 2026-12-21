# 山海之间 · 公路与运河模拟（Unreal Engine 5.9 原生 PC 版）

> 不赶时间的两种远方。没有倒计时，只有风景、引擎声和一段刚刚好的路。
>
> 公开仓库：**[github.com/zunff/shanhai-between](https://github.com/zunff/shanhai-between)**

本仓库当前主线是 **Unreal Engine 5.9 原生 PC 版**（C++ + Slate UI + Blender/CC0 资产，DX12）。早先的 Web / Three.js 原型（`src/`、`index.html`、`package.json` 等）保留为参考与设计存档，**不再继续开发**：Web 版第一人称驾驶室是黑块、重卡与场景建模粗糙、船尾穿模，因此按用户决定整体迁到 UE 原生版重做。资产来源、开源复用与 PCG/套件化建模原则见下文。

> **产品范围（2026-12-21 用户决定）：运河 / 船篇暂停迭代，降级为「保留支线」**——仍可手动进入体验、代码与历史截图保留，但不再迭代、**不纳入自动演示 / 验收 / 性能基准**；当前主线、验收与发布范围为**公路驾驶**：山路冷链 / 山海高速 / 海岸公路 / 山海城（`-ShanhaiScript=shots` 只跑卡车 8 张，`cruise` 只测卡车，`bench` 只测 highway/city × 3 档 6 组合）。

![主菜单](docs/screenshots/01-menu.png)
![公路篇 · 追尾视角](docs/screenshots/03-truck-chase.png)
![运河篇 · 追尾视角](docs/screenshots/10-canal-chase.png)
![运河篇 · 桥下](docs/screenshots/14-canal-hongqiao.png)
![山海城 · 城市配送](docs/screenshots/45-city-gate-chase.png)

---

## 立即游玩（Windows）

1. 需要 **Unreal Engine 5.9**（Epic Games Launcher 安装；本次会话已代用户接受 EULA 并安装 UE 5.9.0 到 `C:\Users\zunff\Epic Games\UE_5.9`）、支持 DX12 / SM6 的显卡（验证机：RTX 3050 Laptop 6GB + 4 核 i3）。
2. 在仓库根目录运行：

```powershell
.\run-ue.ps1                  # 默认 1440x900 窗口启动
.\run-ue.ps1 -ResX 1920 -ResY 1080
.\run-ue.ps1 -Shots           # 自动演示卡车山路并截图 8 张（输出 artifacts\ue\ue-01..08-*.png；运河支线不再自动演示）
```

脚本会自动：查找 UE 5.9（或读取环境变量 `UE_ROOT`）→ 清理旧系统字体并把随仓库分发的 OFL 1.1 字体（Noto Sans SC Regular/Bold + 霞鹜文楷 Regular）从 `unreal\ThirdParty\Fonts` 同步到 `unreal\Content\Fonts`（运行时副本，不入库）→ 首次运行时编译 C++ 模块 → 启动游戏。也可手动运行：

```powershell
& "$ue\Engine\Binaries\Win64\UnrealEditor.exe" "C:\code\driver\unreal\Shanhai.uproject" -game -windowed -ResX=1440 -ResY=900 -nosplash -log
```

> **首次运行会自动准备资产**：仓库不提交 682 MB 的 UE 导入产物（`unreal/Content/Shanhai/`），`run-ue.ps1` 检测到缺失时会自动依次运行 `fix_interchange_materials.py → make_materials.py → import_assets.py → fix_imports.py`（4 核机约 5–8 分钟，只需一次；需要本机引擎目录可写以应用 Interchange 基础材质修正，见「已知问题」）。之后每次启动只需几十秒。也可以手动执行这 4 个命令（`UnrealEditor-Cmd.exe Shanhai.uproject -run=pythonscript -script=... -unattended -nosplash -nopause`）。

### 操作

> 下表运河列为**保留支线**（暂停迭代、不纳入自动验收）：仍可手动按 `2` 进入，但不再由任何自动脚本覆盖。

| 按键 | 公路篇（重卡） | 运河篇（保留支线 · 货船） |
|---|---|---|
| `W` / `↑` | 油门 | 进车（前进） |
| `S` / `↓` | 刹车 / 倒车 | 倒车 / 减速 |
| `A D` / `← →` | 转向 | 转舵 |
| `Space` | 手刹 | — |
| `F` | **定速巡航开/关**（M5.2 已接线）：车速 >15 km/h 可按 `F` 开启，自动保持约 50 km/h（14 m/s，动力升级后略高）；HUD 速度表上方亮起「自动巡航」徽标；`W`/`S`/`Space` 手刹或再按 `F` 取消；低于 15 km/h 按 `F` 提示「车速过低」 | **定速巡航开/关**：航速 >6.5 km/h 可按 `F` 开启，自动保持约 19 km/h（5.4 m/s）；HUD 亮起「定速巡航」徽标；`W`/`S` 或再按 `F` 取消 |
| `C` 或点右上角「C · 视角」按钮 | 追尾 → 侧后近景 → 第一人称驾驶室（驾驶中光标可见，按钮悬停高亮、可点） | 追尾 → 高位全景（左后上方）→ 第一人称驾驶舱（同上可点） |
| 右键拖动（卡车第一人称） | 自由环视（松开自动回正） | — |
| `F4`（卡车第一人称） | 驾驶座调节：FOV / 座椅前后·高低·左右 / 视线俯仰 / 水平锁定（`W S` 选择、`A D` 调整、`R` 恢复默认，自动保存） | — |
| `3`（主菜单/结算页）或点卡车卡片「3 · 山海高速 →」 | 进入「山海高速」场景 | — |
| `E` | 在金色泊位圈内停稳后靠台卸货、结算 | 在枫桥码头停稳后系缆靠泊、结算 |
| `G`（主菜单）或点右上「G · 进入联运车库 →」 | 进入**联运车库 / 合同市场**（公司资金、等级、车队、成就进度 + 8 份合同） | — |
| `O`（主菜单 / 暂停）或点右上「O · 设置（画质 / 音量）」 | 打开**设置面板**：画质预设 低/中/高（默认 高，即时生效并写档）、主音量 0–100%（步进 10%，`A/D` 或点音量条左右两侧）、只读说明「驾驶座视角 / 键位」；`W/S` 选行、`A/D` 调整、`Esc`/`O`/点「返回 · Esc」关闭；首次启动欢迎引导显示时 `O` 不生效（先按 `Enter`/`Space` 或点「开始联运」） | — |
| 车库内：`W`/`S` 或 `1–8` 选合同 · `Enter`/点「接单出发」启程 · `Esc` 返回 | 从合同板接单开局：**8 份合同 / 6 行可视窗**，`W/S` 循环到第 7/8 份时列表自动滚动（右侧「显示 2–7 / 共 8 份 · W / S 滚动」+ 栏间滚动条；鼠标点可视行映射到绝对行）；`hw_night` 需 Lv.2、`hw_med` 需 Lv.3；锁定合同显示「未解锁」/「等级不足 · 需 Lv.N」；第 6 行 山海城配 · 早班鲜达 ¥2700、第 7 行 **高速医送 · 恒温急件** ¥3550（限时 80 秒 +¥360）、第 8 行 **山海城配 · 午夜鲜食** ¥3180（限时 85 秒 +¥300） | — |
| 车库按 `A` / `Tab` 或点「成就」卡片 | 打开**成就与经营**（公司名片/统计/8 个成就进度/司机名册）；`A` / `Esc` 返回车库；`N` 更换品牌色、`M` 切换公司名（山海联运/云岭冷链/海港急送，自动保存） | — |
| 车库按 `T` 或点「时段 · … T」胶囊 | 循环切换天气/时段：黄昏（默认）→ 正午 → 阴雨 → 夜晚；立即改变车库与后续场景的光照，并存档 | — |
| 车库按 `R` | 打开**航线网络图**（6 节点 / 5 线路 / **8 份合同**及已完成次数、价格、等级限制）；`1–8` 或点站点/线路胶囊直接接单（未解锁会 Toast 提示）；`R`/`Esc`/`Tab`/点「返回车库」退出 | — |
| 车库投资：`Z` 动力 · `X` 油箱 · `C` 座舱舒适 · `V` 第二车库/第二辆车 · `B` 雇司机（或点对应卡片） | 用营运资金升级：动力 +8%/级（极速/加速）、油箱油耗 -10%/级、舒适洁净奖励 +8%/级、第二车库运费 +8%、第二辆车 SH-0421 ¥22,000、司机每趟 +¥260 | — |
| `R` / `Enter` / `Esc`（驾驶中也可点右上「Ⅱ」） | 结算页按当前合同再来一趟 / **回到车库** / 游戏中暂停；点 HUD 右上「Ⅱ」或 `Esc` 暂停后，暂停页可点「继续旅程」「回到主菜单」 | 同左 |
| `1` / `2` / `M` | 菜单 `1` 公路（主线）/ `2` 运河（保留支线，暂停迭代）/ 驾驶中切换音量 0–35–70–100%（暂停/结算页 M 回主菜单） | |
| 鼠标 | 菜单点击卡片、按钮、HUD 按钮 | |

- 两章各约 **0.6–1.5 km**、单程 1–3 分钟；无倒计时、无超时惩罚。擦碰护栏/石驳岸只扣车况/船体并减速提示，不会强制失败。
- 结算评级：`S` = 全程零剐蹭/零磕碰，`A` ≤2 次，`B` 其他；奖励 = 基础运费 + 零/少剐蹭加成。累计营运资金、完成趟数、最佳用时写入 `unreal/Saved/shanhai_career.json`（旧档 `shanhai_save.txt` 仍兼容迁移；下次启动保留）。**存档加固（M5.2，DEF-04）**：原子写（同目录 `.tmp` 写完再替换主档；失败不改旧档并 Toast「存档写入失败」）；写前把上一份**有效**主档备份为 `shanhai_career.json.bak`；主档损坏/字段非法时先把原内容原样留存为 `shanhai_career.json.corrupt`，再从 `.bak` 自动恢复并在主菜单提示「存档异常，已从备份恢复」；主档缺失但 `.bak` 有效同样恢复；主档与备份都坏才按旧档/默认值重建并提示「存档损坏，已重置为新档」。
- 自动演示（**只跑卡车**，2026-12-21 去运河化）：`-ShanhaiScript=shots`（即 `run-ue.ps1 -Shots`）驱动真实循线跑完山路**卡车 8 张**：`ue-01-menu` → `ue-02-truck-start` → `ue-03-truck-chase` → `ue-04-truck-close` → `ue-05-truck-cab` → `ue-06-truck-bay` → `ue-07-truck-result` → `ue-08-menu-again`，保存 1440×900 截图后自动退出（原运河段 `ue-09…16` 已从脚本删除；`docs/screenshots/09–16` 仅作「保留支线」历史图留存）。`-ShanhaiScript=cruise`（**巡航自检**，只测卡车、不写档）：高速 13.5 m/s 开巡航 → 稳定约 14 m/s → 置 `bCruise=false` 后减速，日志 `[Shanhai] CruiseCheck mode=Truck …`。`-ShanhaiScript=bench`（**性能基准**）：**highway / city × High/Medium/Low = 6 组合**（`-ShanhaiBenchRepeats=1` 时 6×25 s），canal 已移出（`-ShanhaiBenchScene=canal` 不再匹配任务并打印警告）。其余 `garage / highway / coast / city / cargo / weather / cockpit` 均只开卡车、不受影响。新增 `-ShanhaiScript=onboard`（从**全新档**验证首启欢迎卡 → 关闭 → JSON `onboarding:1`）与 `-ShanhaiScript=settings`（打开设置 → 切「低」→ 音量 100% → 关闭；3 张 `ue-st-*`）。
- **首次启动引导（M3.3/M5.2，2026-12-21 14:55 新增）**：全新档（`shanhai_career.json` 的 `onboarding` 不是 1；旧档缺字段也视为未看）第一次进入主菜单时，在菜单之上显示「欢迎加入山海联运」欢迎卡：4 步上手（进车库/接合同 → 驾驶/巡航/视角/座舱/靠台 → 结算与货损扣款 → 投资/雇司机/8 个成就），底部主按钮「开始联运 · Enter」（可点，或按 `Enter`/`Space`；也可 `G` 直接关闭并进车库）。引导显示时其余菜单输入（`1`/`2`/`3`/`O`/卡片点击）被抑制。确认后 `DismissOnboarding()` 写 `onboarding: 1`（原子存档）并 Toast「欢迎加入山海联运 / 按 G 进入车库接单 · 按 O 可随时打开设置（画质 / 音量）」。**自动脚本不受影响**：`BeginPlay` 对 `AutoScript != None && AutoName != "onboard"` 只在内存里把 `Onboarding` 置 1（不写盘），`shots`/`garage`/`cargo` 等菜单镜头不会被引导遮挡；`-ShanhaiScript=onboard` 验证「引导出现 → 关闭 → JSON `onboarding:1` → 再启动不再显示（日志 `Onboarding: already done`）」；旧 Lv6 档缺字段会显示一次引导（手动启动实测）。
- **设置面板（M3.3，2026-12-21 14:55 新增）**：主菜单/暂停页按 `O` 或点「O · 设置（画质 / 音量）」打开（引导显示时 `O` 无效）：① **画质预设**：低 / 中 / 高（默认 高；`A/D` 或点胶囊即时 `Bench.ApplyPreset` 生效并写 `quality`；0=High / 1=Medium / 2=Low）；② **主音量**：0–100%（步进 10%，`A/D` 或点音量条左右两侧；写 `volume` 并即时更新 `MasterVolume`；驾驶中 `M` 键仍可 0→35→70→100 循环并同步保存 `Career.Volume`）；③ 驾驶座视角：只读（F4 面板可调 FOV/座椅/俯仰，仅卡车第一人称）；④ 键位：只读（重绑定暂未支持）。`W/S` 或 `↑↓` 选行、`A/D` 或 `←→` 调整、`Esc`/`O`/点「返回 · Esc」关闭；改动立即写 `shanhai_career.json`（`quality`/`volume`），下次启动 `BeginPlay` 应用 `Career.Quality` 与 `Career.Volume`；`-ShanhaiQuality=low|medium|high` 命令行仍优先（仅本次会话，不改存档）。旧档缺字段默认：高画质 / 70%。

---

## 现在能玩到什么

### 01 公路篇 · 冷链专线 SH-0427
- 驾驶「山海物流」深海蓝重卡 + 13 m 冷藏半挂，从 **海港冷链仓** 出发，沿 1.53 km 山海干线驶向 **云岭配送中心**，在金色泊位圈停稳后按 `E` 靠台卸货结算。
- 车辆为 Blender 原生建模：牵引车 47 件套件、挂车 46 件套件、驾驶室内舱 36 个模块（仪表台、双联屏、中控、手机支架、后视镜、座椅、脚垫…）；含 `WHEEL_*`、`STEER_WHEEL` 标准节点，运行时驱动车轮滚动、前轮转向、方向盘随动、挂车铰接跟随，以及幅度收敛的车身俯仰/侧倾（最大约 ±1.0°/±1.3°，像空气悬架驾驶室）。
- 公路为程序化生成：地形高度函数 + Catmull-Rom 路线 → 柏油带、路肩、标线、护栏、路缘立柱；两侧用 HISM 散布松/杉/香樟/枫/银杏/灌木/花/草/石。起终点是真实物流建筑 GLB：`ColdChainWarehouse` 与 `YunlingDepot`（月台、雨棚、卷帘门、招牌、灯杆、前场标线等）。
- 第一人称细节：左右两颗**实时虚拟后视镜**（SceneCapture 实时渲染到相机空间镜面 pod，可见挂车侧面与后方车道，随 FOV 自动贴边）；按住右键拖动自由环视；`F4` 调座椅/FOV/水平锁定并保存到 `unreal/Saved/shanhai_cockpit.txt`。
- **AI 车流（M3.1 行为升级，2026-12-21）**：山路/海岸/城市 8 辆（3 同向慢车 + 5 对向）、山海高速 12 辆（同向内快 +2.35 / 外慢 +6.2 两车道 + 对向 2 车道）；真实 CC0 PBR 车型池（21 个 mint.gg 模型，逐车独立网格 + PBR 贴图、带投影与轮胎接地；旧版顶点色低模双盒体已全部移除，见下「真实 CC0 PBR 车辆车队」）。车流不再是纯视觉：**同向跟驰**（同车道前车 <34 m → 后车跟随前车目标速度，硬间距 ≥7.2 m）、**前车让行**（玩家从后方贴近车所在车道 <30 m → 前车平滑加速到玩家速度并保持约 26 m 安全距离，硬下限 9.2 m；贴近时向路侧偏至多 0.9 m；同车道更前方车辆一并进入让行链）、**后车跟随**（被玩家追近 → 按 17 m 跟车距离减速，硬下限 15.5 m＝挂车尾 + 余量，急刹/停靠也不顶进）、**对向避让**（玩家驶入对向车道 `Truck.Lateral < -0.4` → 对向车提前 72–84 m 平滑外摆：高速内道 -2.35→-6.1、外道 -6.2→-8.8，非高速 -1.85→-4.8，错过后回原车道；对向车互不穿插）。加减速限幅 4.5 / 6.5 m/s²、永不倒车，回绕重置状态并避开玩家。仍不做红绿灯/路权/交通碰撞惩罚，无刹车灯/车灯。详见下「AI 车流行为升级」与 `-ShanhaiScript=traffic` 自检。
- **音效**：程序化合成 WAV（引擎、路噪、汽笛、水乡环境、摇橹、结算提示、UI 点击）→ 导入 SoundWave；随速度/油门/模式动态调音量与音高；`H` 鸣笛、`M` 切音量。
- 三个视角：追尾（越过车头看路）、侧后近景（欣赏车头/挂车涂装）、第一人称驾驶室（ETS2 式座舱机位：视线固定在驾驶座、贴近靠背，FOV 80°，公路约占画面三分之二；只保留方向盘、仪表盘、左侧 A 柱/车门与仪表台，隐藏了烘焙成静态假画的电子后视镜、过低的顶棚横梁/遮阳板、中控屏与风挡压条；座舱完全随车刚体运动，无人工头晃动/高频抖动，只有撞护栏时一瞬衰减的冲击；高速转向收窄变沉，以方向盘转角作为主要反馈；带座舱暖光补光）。
- 实机截图：

| 起步（海港冷链仓） | 侧后近景 | 第一人称驾驶室 |
|---|---|---|
| ![起步](docs/screenshots/02-truck-start.png) | ![近景](docs/screenshots/04-truck-close.png) | ![驾驶室](docs/screenshots/05-truck-cab.png) |

| 云岭配送中心靠台 | 结算 |
|---|---|
| ![靠台](docs/screenshots/06-truck-bay.png) | ![结算](docs/screenshots/07-truck-result.png) |

### 联运车库 · 合同市场（M1.2 / M1.3，2026-12-21 新增）
- 主菜单按 `G` 或点右上「G · 进入联运车库 →」：左侧调度台显示公司名（山海联运）、营运资金、联运等级/XP 条、车队/车库/司机/成就、已完成趟数/里程/洁净次数、当前车辆与车库；右侧 6 行可视窗展示数据目录里的 **8 份合同**（`mtn_cold` 山路冷链 ¥2100、`hw_express` 高速急件 ¥2580、`canal_tea` 水乡茶货 ¥1640、`hw_night` 夜路建材 ¥3020 需 Lv.2、`coast_run` 海岸专线 ¥2300、`city_run` 山海城配 ¥2700、**`hw_med` 高速医送 · 恒温急件 ¥3550 需 Lv.3**、**`city_night` 山海城配 · 午夜鲜食 ¥3180 需 Lv.2**）。其中「高速急件 / 夜路建材 / 高速医送 / 午夜鲜食」是**限时合同**：分别在 90 / 80 / 80 / 85 秒内送达可额外拿到 **+¥280 / +¥320 / +¥360 / +¥300** 时效奖金（超时不扣钱，只失去奖金；合同板胶囊标注「限时 N 秒 · 提前送达 +¥X」）。列表滚动见操作表：`W/S` 循环到第 7/8 份自动滚到「显示 2–7」「显示 3–8」，页眉实时显示「N 份合同」与可见范围，左侧本程合同卡显示基础运费 + 洁净奖励（锁定档显示「达到联运等级 Lv.N 后解锁」）。
- `W/S` 或 `1–8` 选合同（或点可视行，Shift+点击 / Enter 直接出发）、`Enter` 或点「接单出发」进入对应场景；洁净抵达结算后累计 XP/等级，`hw_night` 会自动解锁；结算页 `Enter` 回车库、`R` 按当前合同重跑。
- **投资与消费（M1.4）**：车库里用资金点卡片（或 `Z/X/C/V/B`）投资——动力升级 ¥3,200/5,200/7,800（极速、加速与巡航 +8%/级）、油箱扩容 ¥1,800/2,800/4,200（油耗 -10%/级）、座舱舒适 ¥2,600/4,200/6,400（洁净奖励 +8%/级）、第二车库 ¥15,000（云岭山麓车场，所有合同结算 +8% 车库分成，解锁「车队初成」；购入后该卡自动切换为 **第二辆车 SH-0421 ¥22,000**，车队扩编为 2 辆）、雇佣司机 ¥6,000/名（最多 3 名，每趟被动 +¥260）；资金不足/已满级/已购均有 Toast 反馈，购买即存盘并写日志。成就页/公司管理页见路线图 M1.5–M1.6。

| 车库 · 合同市场 | 锁定合同（需 Lv.2） | 跑完一趟后升级 Lv.2 · 夜路建材解锁 |
|---|---|---|
| ![车库](docs/screenshots/23-garage-hub.png) | ![锁定](docs/screenshots/24-garage-locked.png) | ![升级后](docs/screenshots/25-garage-after-run.png) |

| 投资卡与购买 Toast（动力/油箱/舒适/第二车库/司机） | 投资后：车库 2 座、司机 3 名、成就 7/8 |
|---|---|
| ![投资](docs/screenshots/26-garage-investments.png) | ![投资后](docs/screenshots/27-garage-invested.png) |

### 航线网络图（M2.4，v3 · 6 节点 / 5 线 / 8 单 · 8 枚可点胶囊）
- 车库按 `R` 打开地铁图风格的**航线网络图**：6 个节点全部可点——「海港冷链仓」（始发枢纽）、「云岭配送中心」（目的地，右上）、「柳浪渡口 → 枫桥码头」水乡支线（青绿）、「山海城 · 中心仓 → 滨江生鲜门店」山海城配线（玫红，虚线支线接 A→E）；琥珀=山路冷链，珊瑚=高速急件/夜路建材，天蓝=海岸专线，青绿=水乡支线，玫红=山海城配。**8 枚合同胶囊**显示距离、价格、等级限制和**已完成次数**（未接单/已跑 N 次）：高速线 3 单（高速急件 / 夜路建材 / **高速医送 · 恒温急件 ¥3550**，右上列）、城市线 2 单（山海城配 / **山海城配 · 午夜鲜食 ¥3180**，右侧与城市线同高）、山路 1、海岸 1、水乡 1；已购第二车库的节点旁有金色 **P2** 徽标，图例含「P2 第二车库已购」，图例新增「高速医送」「午夜鲜食」。底部为图例与汇总（`全路网 5 线 8 单 · 已解锁 6 站 · 车库 N 座 · 时段 · 资金`）。
- **可点选出发**：`1–8` 直选（山路 / 高速急件 / 运河 / 夜路建材 / 海岸 / 山海城配 / 高速医送 / 午夜鲜食），也可用鼠标点站点圆点或线路胶囊（悬停高亮 + 文字说明）；未解锁的合同（如 Lv.1 时的夜路建材、Lv.2 时的高速医送）只弹「合同未解锁」Toast 不启程。`R` / `Esc` / `Tab` / 点「返回车库」或画布外空白退出。自动演示 `-ShanhaiScript=garage` 输出 `ue-map-01-routes.png`（8 胶囊，已复制为 `43-route-map.png`），`city` 脚本输出悬停「山海城配」的 `54-city-map.png`，`lines` 脚本输出悬停「高速医送」的 **`83-route-map-8.png`**。

![航线网络图](docs/screenshots/43-route-map.png)

### 海岸公路 · 山海海岸 SH-C1（M2.2）
- 第 5 份合同 **「海岸专线 · 海风鲜运」**（冰鲜海货 8.6 t，约 0.95 km，基础 ¥1900 + 洁净奖励 ¥400）：沿既有地形东侧海崖而行，海侧护栏外 16 m 即落崖入海，金色黄昏下整片 `M_Water` 海面波光紧贴公路；海侧 130 m 内清林，追尾/侧后/第一人称都能看到海。
- 车库合同板扩为 **5 行**（山路冷链 / 高速急件 / 水乡茶货 / 夜路建材 / 海岸专线）；海岸线复用同一对场站（海港冷链仓 → 云岭配送中心）/靠台泊位/实时后视镜/F4/车流/结算与投资加成。HUD 专属「海岸篇 · 山海海岸 SH-C1」。自动演示：`-ShanhaiScript=coast`（`ue-co-00…05`）。
- **海岸地标**：起点后约 160 m 的海面礁石上立着红白条纹灯塔（灯室发光 + 守塔小屋），约 225 m 处泊着一艘带桅杆与暖灯的渔船舢板；海侧近岸 24 m 清出岸线走廊，追尾/侧后/驾驶室都能把灯塔、渔船与波光海面收进画面。尚未做跨海大桥、渔港小镇与海鸥浪声，后续 M2 迭代补齐。

| 5 行合同板 · 海岸专线 ¥2300 | 海岸公路 · 追尾（右侧波光海面） | 海岸公路 · 侧后近景 |
|---|---|---|
| ![合同板](docs/screenshots/37-coast-board.png) | ![海岸追尾](docs/screenshots/38-coast-chase.png) | ![海岸近景](docs/screenshots/39-coast-close.png) |

| 海岸公路 · 第一人称（海景 + 后视镜） | 云岭靠台 | 结算 |
|---|---|---|
| ![海岸驾驶室](docs/screenshots/40-coast-cockpit.png) | ![海岸靠台](docs/screenshots/41-coast-bay.png) | ![海岸结算](docs/screenshots/42-coast-result.png) |

### 山海城 · 城市配送 SH-CT（M2.3，2026-12-21 新增）
- 第 6 份合同 **「山海城配 · 早班鲜达」**（城配生鲜 9.2 t，城市干道 **0.9247 km**，基础 ¥2200 + 洁净奖励 ¥500 = ¥2700；无时限、不赶时间）：从「山海城中心仓」出发，沿 **中心大道** 穿过 **山海城牌楼**（S≈106），经 **市民广场 / 山海中心大厦**（58 m 玻璃办公塔 + 裙楼 + 冠顶招牌）到 **中心大道 × 滨江大道** 信号灯路口（S≈438，斑马线/红绿灯/停止线），右转上 **滨江大道**，经 **滨江码头** 牌楼亭、垂柳步道、江面游船与对岸天际线，抵达 **滨江生鲜门店 · 城配月台**（S=880.7）靠台交付。HUD 专属「城市篇 · 山海城 SH-CT」「山海城配 · 向滨江」，起点「山海城中心仓」/终点「滨江生鲜门店」。
- **山海城街区 · 真实 CC0 PBR 建筑 + 程序化路网/广场/招牌混合**（`unreal/Source/Shanhai/ShanhaiCity.cpp`，约 2270 行；**M3.2 建筑升级 2026-12-21 20:40：临街 34 个地块 + 天际线共 139 个真实 PBR 建筑实例，来自 24 个 mint.gg CC0 GLB**，见下节「真实 CC0 PBR 建筑（山海城）」）：中心大道 924.7 m 路线 + 双向四车道 + 公交专用道/停车带/人行道/路缘；两侧 34 个地块 = **65 栋真实 PBR 临街建筑**（15 个临街模型轮换：骑楼排屋 / 拉面小店 / 町屋 / 韩屋 / 四合院 / 绿瓦中式酒楼 / 砖砌公寓 / 白墙陶瓦公寓 / 现代公寓 / 日式公寓等；宽地块 ≥26 m 拆成 2 栋 + 0.9 m 巷；等比缩放/按地块层数定高/真实 MaxH 封顶；底层分格暖窗、上层散点暖窗、檐下灯带、每地块 1 盏暖光洗墙灯；「中文招牌 / 竖招 / 转角墙广告」照旧保留贴在立面外 0.15–0.4 m）+ 市民广场（喷泉、花坛、雕塑、长椅、灯柱）+ 山海中心大厦（裙楼玻璃大堂、雨棚、58 m 玻璃幕墙塔楼、冠顶「山海中心」+ 红航标灯）+ 路口转角楼侧墙保留两块大幅墙体广告（云岭山泉 / 山海城春日）+ **真实 CC0 PBR 车辆**：8 辆城市 AI 车流（出租/轿车/两厢/SUV/厢货，按 M3.1 规则行驶）+ 39 辆路边平行停车（轿车/两厢/SUV/MPV/出租/厢货，lat ±7.50）+ 1 辆站台公交（`blue-city-bus`）+ 1 辆月台冷藏配送车（`refrigerated-delivery-van`）+ 候车亭（含灯箱广告）+ 路名牌/龙门牌/指示牌/斑马线 + **83 盏点光**（原 49 盏路灯/广告/喷泉 + 新增 34 盏每地块暖光洗墙灯，黄昏暖光池、夜晚更明显）+ 77 棵行道树（香樟/银杏/红枫/垂柳 HISM，含柳树水岸）+ 远/近景天际线（**74 座真实 PBR 塔楼 GLB**：港式高密塔楼 / 板式塔楼 / 玻璃办公楼 / 现代办公楼 / 中高层办公楼，按槽位 10–104 m 等比缩放 + 稀疏暖窗 + 冠顶灯带 + 航空障碍灯；远岸/路端塔群同用 GLB）。
- **CJK 招牌图集**：新增 `unreal/art_src/make_city_signs.py`（Pillow + 本机中文字体）生成 4096×2560 的 **44 格招牌图集** `city_signs.png`，`make_materials.py` 新增 **M_CitySigns**（无光照图集贴图，UV 索引生成到 `ShanhaiCitySigns.generated.inl`）与 **M_CityGlow**（无光照顶点色）两个材质；城市全部招牌/广告/路牌/公交站灯箱/门头/塔冠字均走同一图集，不新增独立贴图。
- **江景与夜景**：滨江大道段左侧清出步道 + 石栏 + 柳树 + 码头牌楼亭（S 552–570）+ 江面（S≥542，lat −20…−240，`M_Water`）+ 对岸天际线；水面追加金色碎光/冷色波纹/远岸灯柱倒影条带（`M_CityGlow` 薄片，非真实反射）；S≈690 泊有带暖窗的游船。夜晚（`T` 切至夜晚）：真实 PBR 楼体贴图不自发光 → 每栋临街楼补 **底层分格橱窗暖光**（2–6 开间 × 2–3 格带窗棂缝、约 66% 亮）、**上层散点暖窗**、**檐下灯带**、**每地块 1 盏暖光洗墙灯**（34 盏新增点光）、原 49 盏路灯/招牌/霓虹/车灯/路面反光全部保留；塔楼用稀疏暖窗 + 彩色冠顶灯带 + 航标灯（每 4 格约 1 格亮）→ 夜景仍有人气，不退回盒子楼。HUD 速度弧已重画为正确的半圆虚线弧（见下）。
- **靠台**：城配月台（S 871–895，lat 9.5–13.7）在右侧，金色泊位圈以 `Truck.DropS, 6.6` 为中心；停稳后 `E` 交付。**结算**：`本程城配运费`，奖励 = 基础 2200 + 洁净 500 + 车库 8% + 连洁 + 节能 + 司机（本机测试 `reward=3236 = base 2200 + clean 500 + garage 216 + eco 120 + streak 200 + drivers 780`）。
- 自动演示：`-ShanhaiScript=city` → 11 张 `ue-ct-00…10`（合同板 → 牌楼追尾 → 街景 → 路口近景 → 驾驶室 → 滨江江景 → 夜街 → 夜江景 → 城配月台 → 结算 → 航线图），精选复制为 `docs/screenshots/44–54-city-*.png`；**`-ShanhaiScript=citytour`** → 6 张 `ue-ctt-00…05`（旧街 / 牌楼内 / 广场前 / 滨江木屋 / 侧后近景 / 夜街），精选 4 张为 `docs/screenshots/88–91-city-*.png`（`88-city-oldstreet-close`、`89-city-riverside-houses`、`90-city-night-boulevard`、`91-city-gate-approach`）。

| 6 行合同板 · 山海城配 ¥2700 | 山海城牌楼 · 追尾 | 中心大道街景 |
|---|---|---|
| ![山海城配合同板](docs/screenshots/44-city-board.png) | ![山海城牌楼](docs/screenshots/45-city-gate-chase.png) | ![中心大道](docs/screenshots/46-city-street.png) |

| 路口近景（转角楼 + 云岭山泉广告） | 驾驶室 · 过路口 | 滨江大道 · 江景 |
|---|---|---|
| ![路口近景](docs/screenshots/47-city-close.png) | ![城市驾驶室](docs/screenshots/48-city-cockpit.png) | ![滨江大道](docs/screenshots/49-city-river.png) |

| 夜街 | 夜江景 · 游船与对岸天际线 | 滨江生鲜 · 城配月台 |
|---|---|---|
| ![夜街](docs/screenshots/50-city-night.png) | ![夜江景](docs/screenshots/51-city-night-river.png) | ![城配月台](docs/screenshots/52-city-bay.png) |

| 结算（本程城配运费 ¥3,236） | 航线网络图 · 悬停山海城配 |
|---|---|
| ![城市配送结算](docs/screenshots/53-city-result.png) | ![城市地图](docs/screenshots/54-city-map.png) |

| 旧街侧后近景 · 真实骑楼/町屋 + 中文店招（M3.2 展示 88） | 滨江大道 · 白墙陶瓦公寓 + 木构町屋 | 夜街 · 暖窗/洗墙灯/塔楼窗格 | 牌楼前 · 新旧街景 |
|---|---|---|---|
| ![旧街近景](docs/screenshots/88-city-oldstreet-close.png) | ![滨江住宅](docs/screenshots/89-city-riverside-houses.png) | ![夜街](docs/screenshots/90-city-night-boulevard.png) | ![牌楼前](docs/screenshots/91-city-gate-approach.png) |

### 内容扩充 · 高速医送 / 午夜鲜食（8 合同 · 8 货类，2026-12-21 新增；任务 task-22）
- **第 7 份合同 `hw_med`「高速医送 · 恒温急件」**：货物「疫苗与恒温试剂 6.8 t」，`海港冷链仓 → 云岭配送中心`，走 **山海高速**（1.4 km）；基础 **¥2900** + 洁净 **¥650** = **¥3550**；需 **Lv.3**；**限时 80 秒，提前送达 +¥360**。货类 `温控·易碎`·**医送**：`Fragility 0.45 / TempSensitivity 1.00 / SafeSpeed 16.0 m/s (58 km/h)` → 持续超速 **−3.0%/秒**（与山路冷链并列最敏感）；磕碰 −17.1、急刹 −2.7、急转 −2.25。自动演示/高速巡航目标 21+动力 m/s 会越过 16 m/s → 出现「超速 · 限 58 km/h · 冷机升温 −3.0%/秒」告警并掉货；人工按 `F` 定速 50 km/h（或控速 ≤57 km/h）可全程保冷。
- **第 8 份合同 `city_night`「山海城配 · 午夜鲜食」**：货物「鲜食便当与鲜乳 7.6 t」，`山海城中心仓 → 滨江生鲜门店`，走 **山海城**（0.9 km，复用城市街区/城配月台）；基础 **¥2600** + 洁净 **¥580** = **¥3180**；需 **Lv.2**；**限时 85 秒，提前送达 +¥300**。货类 `温控·易碎`·**夜鲜**：`Fragility 0.30 / TempSensitivity 0.85 / SafeSpeed 16.0 m/s` → 持续超速 **−2.55%/秒**，磕碰 −14.8、急刹 −1.8；城市自动巡航目标 12.5+动力 3 = 15.5 m/s < 16 → 正常驾驶不触发；`T` 切到夜晚或夜晚出车另有 +10% 风险溢价（`weather=` 项）。结算页运费标题仍为「本程城配运费」。
- **8 合同 / 8 货类**：鲜货（山路冷链）/ 急件（高速急件）/ 茶瓷（水乡茶货）/ 建材（夜路建材）/ 海货（海岸专线）/ 鲜配（山海城配）/ **医送** / **夜鲜**；合同目录 `Contracts()` 追加在末尾（index 6/7），既有 0–5 的 id、数值、脚本索引全部不变；`StartContract` 按 `bHighway/bCity` 路由到高速/城市，HUD 标题分别为「高速医送 · 恒温急件」「山海城配 · 午夜鲜食」，出发提示 `已接单 · …`，结算副标写入新合同名（`高速医送 · 恒温急件 · 云岭配送中心 已签收` / `山海城配 · 午夜鲜食 · 滨江生鲜门店 已签收`），`hw_med` 计入 `HighwayRuns`、`city_night` 计入 `TruckRuns`。
- **UI · 合同板 6 行滚动视窗**：`Ui.GarageScroll`（0…N−6）跟随选中行（`W/S` 循环、`1–8`、点击可视行、脚本直设 `GarageSel` 均在下一帧自动对齐），页眉「8 份合同 · …」+ 右上「显示 2–7 / 共 8 份 · W / S 滚动」+ 左栏间细滚动条（琥珀滑块）；鼠标点第 r 个可视行 → 绝对合同 `FirstRow + r`；锁定文案按各合同 `MinLevel` 动态显示（「需联运等级 Lv.3 解锁」「等级不足 · 需 Lv.3」「达到联运等级 Lv.3 后解锁」）；底栏「1 – 8 直选」。
- **UI · 地图 8 胶囊**：`MapPill[8]`、`Ui.MapNotes` 8、`1–8` 直选、hover/点击遍历 8；新增第 7 枚「高速医送 · 恒温急件 ¥3550 / 1.4 km · Lv.3 · 已跑 N 次」（右上列）与第 8 枚「山海城配 · 午夜鲜食 ¥3180 / 0.9 km · 城配夜线 · 已跑 N 次」（右侧与城市线同高）；图例/汇总动态（`全路网 5 线 8 单`）。
- **UI · 限时合同 HUD 提示胶囊**（所有限时合同：高速急件 / 夜路建材 / 高速医送 / 午夜鲜食）：路线卡正下方新增琥珀描边胶囊「**限时 80 秒 · 剩余 73 秒 · 提前送达 +¥360**」，随用时递减；超过时限后变灰显示「已超时 N 秒 · 无时效奖」（结算页不重复画，由明细注脚 `+ 360 时效` / `超时未获时效奖` 表达）。结算明细注脚在含天气/时效/货损项时自动**折成两行**（首行本程拆解 + 司机，次行「累计 ¥… · 已完成 N 趟」），不再溢出结算卡。
- **自动演示 `-ShanhaiScript=lines`**（9 张 `ue-ln-00…08`，原 Lv6 档起、跑完从 `artifacts/ue/orig-save` 还原）：`ue-ln-00-board-hwmed.png`（滚动到第 7 份，显示 2–7，选中高速医送）→ `01-hwmed-chase.png`（山海高速 64 km/h、限时胶囊 73 秒、温控告急 toast + 左下告警 pill、医送 96% 完好）→ `02-hwmed-overspeed.png`（74 km/h、医送 86% 轻损）→ `03-hwmed-result.png`（A 微损抵达 / ¥4,224 / `+360 时效` 与 `−290 货损` 同单）→ `04-board-citynight.png`（滚动到第 8 份，显示 3–8，选中午夜鲜食）→ `05-citynight-gate.png`（夜晚 · 山海城牌楼 · 53 km/h · 限时胶囊 80 秒）→ `06-citynight-street.png`（夜街 · 54 km/h · 剩余 75 秒）→ `07-citynight-result.png`（S 丝滑抵达 / ¥4,314 / `+260 天气 +300 时效`）→ `08-map-8.png`（8 胶囊地图，悬停高速医送）。精选复制为 `docs/screenshots/75–83-*.png`。

| 合同板滚动到第 7 份 · 高速医送 | 山海高速 · 温控告急 + 限时胶囊 | 超速 5.0 s · 医送 86% 轻损 |
|---|---|---|
| ![合同板 · 高速医送](docs/screenshots/75-board-hwmed.png) | ![高速医送追尾](docs/screenshots/76-hwmed-chase.png) | ![温控超速](docs/screenshots/77-hwmed-overspeed.png) |

| 结算 · 微损抵达 A / ¥4,224（时效 +360 − 货损 290） | 合同板滚动到第 8 份 · 午夜鲜食 | 午夜鲜食 · 山海城牌楼夜景 |
|---|---|---|
| ![高速医送结算](docs/screenshots/78-hwmed-result.png) | ![合同板 · 午夜鲜食](docs/screenshots/79-board-citynight.png) | ![午夜鲜食牌楼](docs/screenshots/80-citynight-gate.png) |

| 午夜鲜食 · 夜街 | 结算 · 丝滑抵达 S / ¥4,314 | 8 胶囊航线图（悬停高速医送） |
|---|---|---|
| ![午夜鲜食夜街](docs/screenshots/81-citynight-street.png) | ![午夜鲜食结算](docs/screenshots/82-citynight-result.png) | ![8 胶囊地图](docs/screenshots/83-route-map-8.png) |

### 货物完好度 · 易碎 / 温控（M3.2，2026-12-21 新增；设计见 [`docs/DESIGN_M3_CARGO.md`](docs/DESIGN_M3_CARGO.md)）
- **每份合同都有货类与 0–100 的货物完好度**（初始 100、只降不升）：山路冷链 / 海岸专线 / 城市鲜配 **温控**（`SafeSpeed=16.0 m/s=57.6 km/h`，显示 58 km/h）；高速急件 / 水乡茶货 **易碎**；夜路建材 **重货**；城市鲜配兼温控+易碎。Garage 合同行第 2 行加货类前缀（`温控 ≤58 km/h · 冷链鲜货 12.4 t · 山路`、`易碎 · …`、`重货 · …`、`温控·易碎 ≤58 km/h · …`），底栏加第 3 行规则说明。
- **伤害**：磕碰 `4 + 16×Fragility + 10×TempSensitivity`（高速急件 20 / 水乡茶货 16.8 / 山路 14 / 海岸 12 / 城市 17.6 / 重货 4）；**急刹** `6×Fragility`（`S` 踩死且真实减速度 ≥7.5 m/s² 连续 0.30 s；轻点/低速刹停不触发，冷却 2 s）；**急转** `5×Fragility`（横向加速度 `|v·YawRate|` ≥6.0 m/s² 连续 0.25 s）；**温控持续超速** `3.0×TempSensitivity /秒`（山路 −3.0/s、海岸/城市 −2.4/s）；运河满舵**急停** `4×Fragility`（Brake≥0.85 连续 0.40 s）。行驶中拉死手刹也按急刹；**倒车 / 时间 / 里程 / 停靠不扣货；无回冷**（松油门只停止掉货，不回涨）。
- **档位与结算**：四舍五入整数 ≥90 **完好**（不扣款）/ 60–89 **轻损**（扣 10% 基础运费：山路 168、高速 210、运河 128、夜路 250、海岸 190、城市 220）/ <60 **重损**（扣 25%：420/525/320/625/475/550）。`Reward = Base+Clean+Garage+Weather+Time+Eco+Streak − CargoPenalty`（**只扣不加**；`CleanBonus` / 连洁 / 节能 / 车库 / 天气 / 时效的公式与语义不变，连洁仍只看 `Hits==0`，急刹/超速不打断连洁）。`FRunOutcome` 新增 `CargoPct/CargoGrade/CargoPenalty`（默认 0）；`ApplyRun` 末参 `CargoIntegrity=100`；**不改存档**（旧档零迁移）。评价 `FinalGrade=max(Hits 档, 货档)`：重损 → 「货损抵达 / 货损靠泊」+ B，轻损 → 「微损抵达 / 微损靠泊」+ A，其余沿用原标题；结算页新增第 5 行 `货物 | 87% · 轻损`，有扣款时明细注脚追加 ` − 168 货损`。
- **HUD**：左下状态卡升级 3 行（燃油 / 车况 / **鲜货·急件·茶瓷·建材·海货·鲜配**）；完好绿 / 轻损橙 / 重损红；状态卡上方新增持续告警 pill（`超速 · 限 58 km/h · 冷机升温 −3.0%/秒`、`鲜货轻损 · 送达将扣 10% 基础运费`、`鲜货重损 · 送达将扣 25% 基础运费`）；急刹/急转/急停/持续超速/跨档均有 toast 提示（如 `急刹 · 易碎货物受震 / 货物 -6% · 当前 94%`）。
- **日志**：`[Shanhai] Career settle:` 既有 key 顺序与 `| company=…` 不变，只在 `ach=… of …` 后追加 `cargo=%d cargoGrade=%d cargoPenalty=%d cargoOver=%.1f`；事件 `[Shanhai] Cargo hit/brake/turn: dmg=… integrity=…`。
- **自动演示**：`-ShanhaiScript=cargo` → 9 张 `ue-cg-00…08`（合同板 → 洁净 HUD+结算 → 急刹 HUD+结算 → 三撞重损 HUD+结算 → 全油门超速轻损 HUD+结算），精选复制为 `docs/screenshots/55–63-cargo-*.png`。干净档期望：`reward=2260/3060/1975/2092`、`cargo=100/94/40/87`、`cargoPenalty=0/0/525/168`、`cargoOver=0.0/0.0/0.0/4.2`。既有脚本 `shots/highway/weather/garage/coast/city` 的步骤与截图名不变，结算 tail 均为 `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`。

| 6 行合同板 · 货类前缀 + 底栏规则 | HUD · 鲜货 100% 完好（洁净） | 结算 · 洁净 S / ¥2,260 |
|---|---|---|
| ![货损合同板](docs/screenshots/55-cargo-board.png) | ![洁净 HUD](docs/screenshots/56-cargo-hud-clean.png) | ![洁净结算](docs/screenshots/57-cargo-result-clean.png) |

| 急刹 toast · 急件 94% 完好 | 结算 · 急刹后仍 S / ¥3,060 | 三撞重损 · 40% 红条 + 告警 pill |
|---|---|---|
| ![急刹 HUD](docs/screenshots/58-cargo-hud-brake.png) | ![急刹结算](docs/screenshots/59-cargo-result-brake.png) | ![重损 HUD](docs/screenshots/60-cargo-hud-heavy.png) |

| 结算 · 货损抵达 B / ¥1,975（−525） | 超速 · 87% 轻损 + 告警 pill | 结算 · 微损抵达 A / ¥2,092（−168） |
|---|---|---|
| ![重损结算](docs/screenshots/61-cargo-result-heavy.png) | ![超速 HUD](docs/screenshots/62-cargo-hud-overspeed.png) | ![超速结算](docs/screenshots/63-cargo-result-overspeed.png) |

### 界面字体 · OFL 1.1 开源替换（M5.1/M5.2 合规，2026-12-21 12:50）

- **运行时 UI 字体已全部换成 SIL OFL 1.1 开源字体**，不再使用或再分发 Windows 版权字体。字体资产入库 `unreal/ThirdParty/Fonts/`（3 个原样静态 TTF + `OFL.txt` / `NotoSansSC-OFL.txt` / `LXGWWenKai-OFL.txt` / `README.md` / `SHA256SUMS.txt` 共 8 文件，约 47.0 MB；比旧 4 字体 58.1 MB 少 10.6 MB）。完整评估、实测与验收步骤见 [`docs/FONT_PLAN.md`](docs/FONT_PLAN.md)。

| 槽位（`ShanhaiUI.cpp`） | 原系统字体 | 现 OFL 字体 | 用途 |
|---|---|---|---|
| `FontRegular` | 微软雅黑 `msyh.ttc` | **Noto Sans SC Regular**（`NotoSansSC-Regular.ttf`，400） | 正文、小字说明、底栏提示、Key 小标 |
| `FontBold` | 微软雅黑粗体 `msyhbd.ttc` | **Noto Sans SC Bold**（`NotoSansSC-Bold.ttf`，700） | 标题、按钮、标签、结算数值行、`✓` |
| `FontDisplay` | 楷体 `simkai.ttf` | **霞鹜文楷 Regular**（`LXGWWenKai-Regular.ttf`，400） | 主菜单 Hero、章节/合同名、页眉、结算大标题、暂停「休息一下」 |
| `FontNumeric` | 微软雅黑粗体 `msyhbd.ttc` | **Noto Sans SC Bold**（复用 `NotoSansSC-Bold.ttf`） | 金额、速度、评级、百分比 |

- **观感与实机校验**：正文/粗体更清爽、字形更几何化，Display 仍是楷体手写骨架（霞鹜文楷 Regular 与原楷体气质最接近）；数字与拉丁略窄（−4~5%），`·` 为全角点（`" · "` 间距更疏朗）。逐屏检查菜单、车库 6 行合同板/投资/Toast/Ledger/航线图、公路/高速/城市/海岸/运河 HUD 与结算、第一人称/F4 驾驶座面板、货损告警/结算、暂停：**无缺字、无溢出/裁切、无明显基线错位**；唯一实机改动是车库底栏长提示行（`ShanhaiUI.cpp` L387，Regular 10.5px，居中）把 `·` 两侧空格收紧为 `·`，收紧后仍比旧排版短、留白充足；无需 Y 偏移补偿或换字重。
- **顺带修掉旧字体缺字**：旧雅黑缺 `✓`（U+2713；切换前 `shots` 日志有 4 条 `Could not find Glyph Index … U+2713` 回退警告）与货损新增的 `⇒`，旧楷体还缺 `¥ / ² / ✓ / ⇒ / −`。新字体对源码语料（847 字符快照）与 GB2312 均 0 缺字：`✓`（运河航程表）、`≥`/`<`（车库货物完好说明）、`−`（`− 525 货损` / `− 168 货损`）、`→`、`×`、`°`、`¥`、`Ⅱ` 等全部以真实字形显示；切换后所有运行日志 0 `Could not find Glyph` / `LogSlate` warning。
- **合规与随包位置**：字体文件与上游字节一致（原样分发、不改名/不子集化，SHA-256 见 `SHA256SUMS.txt`）。`run-ue.ps1` 与 `package.ps1` 改为「白名单清理旧文件（`msyh*` / `simkai*` / `simhei*` 等）+ 从 `unreal\ThirdParty\Fonts` 复制 8 文件」，`unreal/Content/Fonts/` 现只含 3 TTF + 5 文本；`DefaultGame.ini` 的 `+DirectoriesToAlwaysStageAsNonUFS=(Path="Fonts")` 会整目录暂存 → 新包 `Shanhai/Content/Fonts/` 只带 OFL 字体与许可，不再含任何版权字体。`package.ps1` 在 RunUAT 成功后另复制许可到 `artifacts/package/Windows/Licenses/Fonts/` 并把 OFL 全文追加到 `Windows/NOTICES.txt`（UAT 每次会用引擎 FreeType 声明重写 `NOTICES.txt`，故必须在其后追加；追加块已含 FreeType 保留 + 两套 OFL，`SIL OPEN FONT LICENSE` 共 3 处）。**注意**：本轮按分工未执行 `package.ps1`，`artifacts/package/Windows` 仍是切换前旧包，由 lead 统一重打包后按 `docs/FONT_PLAN.md` §6.3 校验（新包须 8 文件、清单无旧字体、`NOTICES.txt` 含 OFL）。**另发现旧原型 UFont 残留**：本机 `unreal/Content/Shanhai/UI/Fonts/{YaHei,YaHeiBold,SimHei}.uasset`（早期导入的字体资产，约 46 MB，当前源码/脚本零引用）位于 AlwaysCook 的 `/Game/Shanhai` 下，旧包 UFS 清单实际含 6 条 `Shanhai/Content/Shanhai/UI/Fonts/{YaHeiBold,YaHei,SimHei}.{uasset,ufont}`（打包进 pak，等于仍随包分发雅黑/黑体字形）；已备份到 `artifacts/ue/old-fonts-backup/Shanhai-UI-Fonts/` 并从本机删除，`run-ue.ps1`/`package.ps1` 增加清理守卫；重打包后除 §6.3 外还须确认 `Manifest_UFSFiles_Win64.txt` 与 pak 搜索 `YaHei|SimHei|UI/Fonts` 为 0。
- **仅构建期栅格化**：`unreal/scripts/make_materials.py`、`gen_art_assets.py`、`unreal/art_src/make_city_signs.py` 仍用本机系统字体把车身/招牌/贴图文字离线烘焙进 PNG（产出为位图，**不随游戏分发任何字体文件**，不属于运行时字体再分发）；若未来要在非 Windows 制作环境重建贴图或要求全链路开源，可另立任务把这些离线脚本也迁到 OFL 字体并重生贴图。
- **新字体实机截图**：`docs/screenshots/64-cruise-hud.png`（真机按住 `W` 约 5 s → 松开 → 按 `F`：HUD 速度表上方「自动巡航」徽标 + 52 km/h + Toast「自动巡航 已开启 / 保持约 50 km/h · W 油门 / S 刹车 / Space 手刹或再按 F 取消」；日志 `Cruise ON mode=Truck speed=14.61 minSpeed=4.00`）与 `docs/screenshots/65-pause.png`（真机 `1` 起步 → `Esc` 暂停「休息一下 / 路还长，风景不会跑。 / 计时已暂停 · 碰撞、车况与货物保持原样」）均为新字体下真机手动实拍，裁去窗口标题栏至 1440×900；`01–63` 全部以新字体重拍。

### 发布加固 · 巡航 / HUD 按钮 / 版本 / 存档（M5.2，2026-12-21 12:20 新增；修 QA 缺陷 DEF-01/02/04/05）
- **`F` 定速巡航真正接线（DEF-01）**：`ReadInput` 在 `Playing` 状态对 `F` 做上升沿检测（`EdgePressed` + 新增 `bPrevCruise`）→ `ToggleCruise()`：卡车 `Truck.bCruise = !Truck.bCruise`（车速 ≤4 m/s 不可开，Toast「车速过低 · 无法开启巡航」；开/关 Toast「自动巡航 已开启 / 已取消」+ 点击音 + 日志 `[Shanhai] Cruise ON/OFF mode=Truck …`），运河 `Canal.bCruise`（航速 ≤1.8 m/s 不可开；「定速巡航 已开启 / 已取消」）。`TickTruck` 巡航支路补前馈（油门 `0.42 + (14 − v)×0.35`）与制动门限：原纯 P 只稳在 ~13.0 m/s，现原档（动力 Lv.3）稳在 **14.4 m/s（52 km/h）**、无升级约 14.1 m/s；`TickCanal` 新增对称巡航（`Throttle = clamp(0.50 + (5.40 − v)×0.9)`，稳态 **5.40 m/s（19.4 km/h）**，5.2–5.6 区间）。`W`/`S`（卡车含 `Space` 手刹）在 tick 内自动取消；**巡航调速自身产生的减速不计入「急刹/急停」货损**（`bCruiseAutoBrake` 排除，关闭 `DESIGN_M3_CARGO.md` §8.4 R13 风险）；自动演示脚本不经 `ReadInput`，行为不变。
- **HUD 右上「C · 视角」「Ⅱ」按钮可点（DEF-02）**：驾驶中鼠标光标保持可见（`Tick` 按 State 统一收敛 `PC->bShowMouseCursor = (State != Playing)`，`StartMode/StartHighway/StartCoast/StartCity/TogglePause` 同步），`ReadInput` 在 `Playing` 命中 `FLayout.ViewBtn → CycleView()` / `PauseBtn → TogglePause()`（与 Slate 布局同一 1440×900 设计坐标；日志 `[Shanhai] HUD click: view button -> CycleView` / `pause button -> TogglePause`）；悬停时按钮描边/文字变琥珀色（`Ui.HoverBtn`，`RefreshUi` 按鼠标位置计算，仅手动游玩生效）。左键点 HUD 不影响右键拖动环视（`UpdateCockpitLook` 只读右键与鼠标位移）；自动脚本不调用 `ReadInput`，行为不变。
- **版本号统一 0.9.0（DEF-05）**：`unreal/Config/DefaultGame.ini` `ProjectVersion=0.2.0 → 0.9.0`（按字节只改数字，UTF-8 无 BOM / CRLF 与其余全部字节不变）；主菜单右下角版本字样同步为 `PROLOGUE BUILD 0.9.0 · UNREAL ENGINE 5.9`（原为 `0 . 2 . 0`，字符间带空格，普通文本检索容易漏）。
- **存档健壮性（DEF-04）**：`ShanhaiCareer::Save` 改为「序列化 → 严格回读校验 → 备份有效旧档到 `.bak` → 写 `.tmp` → 原子替换主档」，返回 `bool`；游戏内全部写档点改经 `SaveCareer(Where)`，失败时 `[Shanhai] Save failed at …` + Toast「存档写入失败 / 进度可能未保存 · 请检查 Saved 目录是否可写、磁盘空间是否充足」（结算/购买/切时段/改名/换品牌/接单/天气脚本）。`LoadOrMigrate` 恢复顺序：**主档 → `.bak` → 默认/旧档迁移**，新增 `FLoadReport`：主档 JSON 解析失败或字段非法（`money` 缺失/负数、`xp/level` 非法、`brand/weather/up*` 越界、数量字段为负、文本/数组类型错误等）→ 原内容另存 `.corrupt` → `.bak` 有效则原子还原主档并提示「存档异常，已从备份恢复」；两者都坏才按默认值 + `shanhai_save.txt` 迁移重建并提示「存档损坏，已重置为新档」；损坏数据永不轮转覆盖有效 `.bak`。主菜单新增 Toast 绘制（此前 Toast 只在车库/HUD/暂停/结算绘制，启动提示在主菜单不可见）；恢复/重置提示在主菜单常驻直到离开（首帧渲染慢或阅读时间不会错过）。

### 天气与时段（M2.1）
- 车库左上「时段 · 黄昏 T」胶囊（或按 `T`）：在 **黄昏（默认：卡车金色黄昏 / 运河午后）→ 正午 → 阴雨 → 夜晚** 之间循环，Toast 显示时段名与一句描述，立即改变车库英雄背景并写入 `shanhai_career.json`（`weather`），之后进入山路/高速/运河都沿用。
- **正午**：高角度硬朗日光、通透山谷与清亮路面；**阴雨**：铅灰低云、冷色浓雾、低对比与更重暗角颗粒；**夜晚**：蓝调月夜（冷蓝月光 + 提亮曝光 + 暖色座舱灯/仪表），仍能看清车道与门架。当前阴雨/夜晚为氛围级实现：尚无雨丝粒子、湿滑反光与真实车灯/路灯光源（排入 M4 美术深化）。
- **风险溢价**：选择 **阴雨** 或 **夜晚** 出车，结算时基础运费 **+10%**（与洁净奖励、车库分成 8%、司机被动收入叠加；结算日志含 `weather=` 字段，`T` 切换时段即可选择）。 限时急件另有提前送达奖金（见车库合同说明），重卡行程结束油箱剩余 ≥78% 还有 **+¥120 节能驾驶奖**；**连续零剐蹭抵达**另有连洁奖金（每连 +¥40，5 连封顶 ¥200，一次剐蹭清零重计；「成就与经营」会记录当前连洁与历史最佳连洁）；时效、天气、洁净、节能、连洁、车库分成、司机收入全部叠加结算，并在**结算页金额下方逐项拆解**（如 `本程 ¥3226 = 2100 基础 + 480 洁净 + 206 车库 + 280 时效 + 120 节能 + 40 连洁(1连) · 司机 +780`，见截图 `docs/screenshots/27b-invested-result.png`）。

| 车库 · 正午（时段胶囊 + Toast） | 正午 · 山海高速 | 阴雨 · 山海高速 |
|---|---|---|
| ![车库正午](docs/screenshots/31-garage-noon.png) | ![正午](docs/screenshots/32-weather-noon.png) | ![阴雨](docs/screenshots/33-weather-overcast.png) |

| 夜晚 · 蓝调月夜追尾 | 夜晚 · 驾驶室（实时后视镜与仪表） | 黄昏 · 默认暮色 |
|---|---|---|
| ![夜晚](docs/screenshots/34-weather-night.png) | ![夜晚驾驶室](docs/screenshots/35-weather-night-cockpit.png) | ![黄昏](docs/screenshots/36-weather-dusk.png) |

### 成就与经营（M1.5 / M1.6）
- 车库按 `A`/`Tab` 或点「成就 · A」卡片进入：左侧 **联运公司名片**（名称/箴言/品牌色、资金、等级 XP、趟数、里程、洁净与剐蹭、最佳用时、升级进度、合同完成数、公司资产），右侧 **8 个成就**（已解锁金色、未解锁灰态并显示进度：首单启程 / 零剐蹭×5 / 高速初体验 / 三桥零磕碰 / 联运新星 Lv.5 / 车队初成 / 资产五万 / 老司机×10），下方 **司机名册**（3 席，已雇显示姓名与每趟 +¥260，空位提示车库按 `B` 雇佣）。
- 按 `N` 循环更换公司品牌色（山海橙 / 雾青 / 松绿），立即写入存档并同步到车库副标题与 Ledger 主色。最佳用时只记录 ≥20 秒的完整行程，自动演示短程不会污染记录。

| 成就与经营（雾青品牌） | 公司名片 / 统计 / 司机名册 | 更换品牌后的车库 |
|---|---|---|
| ![成就](docs/screenshots/28-ledger-achievements.png) | ![品牌](docs/screenshots/29-ledger-brand.png) | ![车库品牌](docs/screenshots/30-garage-brand.png) |

### 03 山海高速 · SH-EX（同一对场站的高速替代路线）
- 与山路冷链专线共用「海港冷链仓 → 云岭配送中心」两端与 13 m 冷藏半挂，但走一条约 1.4 km 的**双向四车道山海高速**（中央混凝土隔离带、快/慢车道虚线、路肩护栏、绿色门架路牌、双向路灯）；AI 车流 12 辆（同向快/慢车道 + 对向）。
- 主菜单点卡车卡片上的「3 · 山海高速 →」或按 `3` 进入；`C` 切换追尾/侧后近景/第一人称（带实时后视镜与 F4 面板）；到云岭服务区泊位后按 `E` 靠台卸货结算。自动演示：`-ShanhaiScript=highway`（输出 `artifacts/ue/ue-hw-01…06.png`）。

| 山海高速 · 追尾 | 山海高速 · 第一人称（实时后视镜） | 侧后近景（车流） |
|---|---|---|
| ![高速追尾](docs/screenshots/17-highway-chase.png) | ![高速驾驶室](docs/screenshots/18-highway-cockpit.png) | ![高速近景](docs/screenshots/19-highway-close.png) |

| 山海高速 · 弯道车流 | 云岭服务区靠台 | 结算 |
|---|---|---|
| ![高速车流](docs/screenshots/20-highway-chase2.png) | ![高速靠台](docs/screenshots/21-highway-bay.png) | ![高速结算](docs/screenshots/22-highway-result.png) |

### AI 车流行为升级（M3.1，2026-12-21 新增；自检 `-ShanhaiScript=traffic`）
- **4 条规则**（`ShanhaiTruck.cpp` `UpdateTraffic`；`FTrafficCar` 扩 `BaseSpeed/CurSpeed/BaseLat/CurLat/TargetSpeed/LatTarget/bYield/bEvade`，保留 `S/Speed/Lat/bOncoming/Scale*` 且 `BuildTraffic` 记录 base 值、初始化 `Cur*=Base*`）：
  1. **同向车-车跟驰**：同向同车道（高速内快 +2.35 / 外慢 +6.2 各自成链）前车在 34 m 内 → 后车目标速度 = 前车目标速度 + `clamp((gap-12)×0.5, -4, +2.5)`；硬安全间距 7.2 m（验收重叠阈值 6.5 m）。
  2. **同向车-玩家**：玩家在车所在车道（`|BaseLat-Truck.Lateral|<1.9`）时——① **前车让行**：车在玩家前方、gap < 30 m 且玩家不慢于车 → 目标速度 `max(BaseSpeed, PlayerSpeed + clamp((16-gap)×0.7, 0, 7))`，匹配玩家速度并保持约 26 m 间距（硬下限 `C.S >= Truck.S + 9.2`），贴近时向路侧偏至多 0.9 m；同车道更前方车辆若被让行车追近（<40 m）也进入让行链，避免"被推着撞前车"。② **后车跟随**：车在玩家后方且被追近（<32 m）→ 目标速度 `min(BaseSpeed, PlayerSpeed + clamp((RearGap-17)×0.6, -7, 4))`，按 17 m 跟车距离减速直至随玩家停住（硬下限 15.5 m，约等于 13 m 挂车尾 + 余量），玩家急刹/停靠也不顶进。
  3. **对向车-玩家**：玩家在对向侧（`Truck.Lateral < -0.4`）时，对向车在纵向 |ΔS| < 72 m（外道 84 m）开始用 `FInterpTo(rate 3.4)` 平滑外摆：高速内道 -2.35→-6.1（偏移 3.75 m，切入外侧车道）、外道 -6.2→-8.8（路缘）、非高速 -1.85→-4.8（路肩）；纵向 -26 m 内保持，错过后回原车道。若外侧车道有未避让的对向车，内道车不会切入其车道（保持 ≥2.0 m）。对向车只做横向避让，纵向仍按各自基速行驶（对向车互不重叠）。
  4. **回绕 / 端点 / 平滑**：沿用原回绕阈值与落点（高速同向 `L-22 → 26+i*23`、对向 `S<20 → L-30-(i*31)%180`；非高速同向 `L-18 → 34+(i*31)%130`、对向 `S<18 → L-26-(i*47)%280`），回绕时重置 `CurLat/CurSpeed/bYield/bEvade`，落点若距玩家 <32 m 再错开 55–70 m；`CurSpeed ∈ [0,36]` 永不为负；`UpdateTraffic(0.f)` 只做初始化/落位（无约束、无除法）。车流数量/初值不变（高速 12、其它 8）；M3.1 当时沿用低模盒体与 `SetCastShadow(false)`，**M3.2 起车体/投影改为真实 CC0 PBR 车辆（`bCastShadow=true`，尺寸/落地/朝向见下节），行为/种子/统计不变**；N≤12，O(N²) 统计只在自检开启时跑。
- **自检 `-ShanhaiScript=traffic`**（约 72 s；4 个阶段各自从全新场景开始，布局由种子确定；只写 `artifacts/ue/ue-tf-*.png`，**不写存档**）：
  - A `highway-chase` 14 s：高速外慢车道 6.2、目标 22 m/s，从首辆慢车后 32 m 起步追上（`yields=2`，`minGapPlayer=26.84`，`minGapCarCar=27.60`，`overlaps*=0`，`maxYieldLat=0.46`）。
  - B `highway-oncoming` 12 s：玩家在高速对向车道（lat≈-3.0）以 16 m/s 迎面驶来（`evades=6`，`minLatPlayer=3.00`，`overlapsPlayer=0`，`maxEvadeOffset=3.75`）。
  - C `mountain-chase` 11 s：山路 1.85 车道、目标约 18 m/s 追上首辆慢车并持续跟车（`yields=2`，`minGapPlayer=25.94`，`minGapCarCar=29.34`，`overlaps*=0`，`maxYieldLat=0.53`）。
  - D `mountain-oncoming` 8.4 s：玩家在山路对向车道（lat≈-1.6）以 14 m/s 迎面（`evades=4`，`minLatPlayer=3.06`，`overlapsPlayer=0`，`maxEvadeOffset=2.95`）。
  - 总判定：`[Shanhai][Traffic] TrafficCheck phase=ALL ticks=4914 minGapPlayer=25.94 minLatPlayer=3.00 overlapsPlayer=0 minGapCarCar=27.60 overlapsCarCar=0 minGapOncoming=0.01 overlapsOncoming=0 yields=4 evades=10 verdict=PASS`。口径：与玩家重叠 = `|ΔS|<7.5 且 |ΔLat|<1.6`；车-车重叠 = 同向同车道前向 gap <6.5 m；`minGapPlayer` 取 `|ΔLat|<1.9` 的冲突走廊内最小纵向距，`minLatPlayer` 取 `|ΔS|<7.5` 时的最小横向净距。脚本专用 `bAutoTrafficTest` 只影响 lane-assist 的目标车道/目标速度与统计日志；山路两段在内存里清空 `Career.ActiveContract`（不写盘）以免 16+ m/s 探针触发温控超速告警，其它脚本行为/镜头不变。
- **截图**（`docs/screenshots/71–74-traffic-*.png`）：`71-traffic-highway-chase.png`（高速外慢道跟住让行慢车）、`72-traffic-highway-oncoming.png`（玩家在对向车道，对向车外摆让行）、`73-traffic-mountain-chase.png`（山路跟车）、`74-traffic-mountain-oncoming.png`（山路对向车压路肩避让）。

| 高速 · 追慢车（前车让行） | 高速 · 对向让道 | 山路 · 跟车 | 山路 · 对向避让 |
|---|---|---|---|
| ![高速追慢车](docs/screenshots/71-traffic-highway-chase.png) | ![高速对向](docs/screenshots/72-traffic-highway-oncoming.png) | ![山路跟车](docs/screenshots/73-traffic-mountain-chase.png) | ![山路对向](docs/screenshots/74-traffic-mountain-oncoming.png) |

### 真实 CC0 PBR 车辆车队（M3.2 体验升级，2026-12-21 19:40 新增；任务 task-24）
- **用户 18:20 指示**：重点转向游戏体验与真实资产（「像路人车、还有房子，不觉得太简陋了吗」）→ 本轮先把**全部代码生成的方盒车**换成外部 CC0 写实 PBR 车辆（**房屋/建筑本轮未动**，下一轮做扫描件/真实资产拼接）。
- **来源与许可**：**mint.gg** 免费 3D 模型库（模型页标注 **CC0 1.0**：可商用、无需署名）；**21 个 GLB，约 37.2 MiB** 入库 `public/models/vehicles/*.glb`，逐车 slug / URL / 尺寸 / 用途见 [`public/models/vehicles/SOURCES.md`](public/models/vehicles/SOURCES.md) 与 [`docs/ASSET_SOURCES.md`](docs/ASSET_SOURCES.md) §2b。原始下载**未修改**（仅重命名并导入 `/Game/Shanhai/veh/<slug>/`）。
- **车型池（21）**：轿车 5（蓝/银/青/红/黄）· 两厢 3（蓝/青/黄电动）· SUV 4（白/灰/黑/蓝）· MPV 2（灰/黄）· 出租 1（白）· 厢式/货 van 3（白配送/冷藏配送/紧凑厢货）· 城市公交 2（蓝/红）· 小巴 1。每车单 mesh ≈18.7k–20.0k tris、单 PBR 材质 + 2048² diffuse/ORM/normal 三贴图。
- **替换范围（全场景，共 77 个真实车实例）**：① **AI 车流 36 辆**：高速 12（内快=轿车/两厢/SUV；外慢=厢式 van/MPV/小巴；对向含红色公交；`traffic` 自检让行前车=白色配送 van，山路首车=蓝轿车）· 山路 8 · 海岸 8 · 城市 8（出租×2、轿车、两厢、SUV、厢货）；② **山海城静态 41 个**：**39 辆路边平行停车**（`lat ±7.50`，右缘朝 +S、左缘朝 -S；轿车/两厢/SUV/MPV/出租/厢货交错，含黑 SUV、黄轿车、冷藏 van）· **站台公交**（`blue-city-bus` 10.5 m，S=297；原方块公交+烘焙暖窗光移除，候车亭/站牌/灯保留）· **月台冷藏配送车**（`refrigerated-delivery-van` 5.8 m，S=37.6 / lat=12.0，月台雨棚下；替代原代码方块货车）。旧的 `FShanhaiMeshBuf` 方盒车构建代码已删除。
- **实现**：`ShanhaiVehicles.h`（21 车型实测 bbox + 目标长宽高表；`Scale=目标/实测`，按轴校正到真实比例）；`ShanhaiTruck.cpp` `BuildTraffic` 改 `MakeMeshComp`（可移动/无碰撞/`bCastShadow=true`）逐车建组件，`TrafficComps` 改 `TArray<UStaticMeshComponent*>`；`UpdateTraffic` 仅改落位：`Yaw=F.Yaw+(对向?PI:0)+VehYawOff`、`Z=路面+VehBottom+0.005`（`VehBottom=-minY·ScaleZ`，轮胎落地）；**AI 行为/种子/RNG 消耗顺序完全不变**（旧颜色/van 标志/缩放随机抽取照旧消耗，速度/间距/自检数字与 M3.1 一致）；城市路面 `Z=0` 单独处理（旧代码 +0.245 会让车悬空）。`ShanhaiCity.cpp`：`FCityGeo::AddVehicle()` 收集 → `BuildCityDistrict` 统一 `MakeMeshComp`（日志 `City vehicles: spawned=41/41`，`CityVeh` 逐车坐标/朝向）；`ShanhaiAuto.cpp` 新增展示脚本 `-ShanhaiScript=veh`（4 张 `ue-veh-00…03`：月台冷藏车 / 站台公交+对向车 / 路边停车列 / 夜间公交站）。
- **尺寸/朝向实测**：目标长：轿车 4.55–4.62、两厢 4.05–4.15、SUV 4.60–4.68、MPV 4.88–4.90、出租 4.62、厢货 5.35–5.80、小巴 6.60、公交 10.4–10.5 m；目标宽 1.76–2.50 m（停放车宽 ≤2.05 m，均落在 6.55–8.38 m 停车带内/不压行车道）。朝向 `GModelYawOff = 0`：路线 `F.Yaw=atan2(-T.X,T.Y)` 已使局部 +Y 沿切线，模型车头=局部 +Y；**最初误设 +90° 导致全部车横斜，已修复并用 `ue-tf/ue-ct/ue-veh` 复核**。轮胎接地点=路面+5 mm（`RoadZ = 城市 0 / 其余 TerrainHeight+0.245`）。夜间仅靠场景光（模型无自发光）。
- **自检与验收**：`-ShanhaiScript=traffic` → `TrafficCheck phase=ALL ticks=4904 minGapPlayer=25.94 minLatPlayer=3.00 overlapsPlayer=0 minGapCarCar=27.62 overlapsCarCar=0 minGapOncoming=0.01 overlapsOncoming=0 yields=4 evades=10 verdict=PASS`；全量回归/金额不变量见「实机验收记录」置顶。`docs/screenshots/71–74` 已重拍为真实车辆，并新增 `84–87`（共 **88 张**）。

| 月台冷藏配送车（起点月台） | 站台公交（S≈297 + 对向车） | 路边平行停车列（右/左缘） | 夜间公交站（车漆/玻璃） |
|---|---|---|---|
| ![月台冷藏车](docs/screenshots/84-veh-dock-van.png) | ![站台公交](docs/screenshots/85-veh-city-bus.png) | ![路边停车](docs/screenshots/86-veh-parked-row.png) | ![夜间公交站](docs/screenshots/87-veh-night-bus.png) |

### 真实 CC0 PBR 建筑 · 山海城（M3.2 体验升级，2026-12-21 20:40 新增；任务 task-25）
- **用户 18:20 指示**（「场景房屋用扫描件拼接（README 说别总用代码绘制），像路人车、还有房子，不觉得太简陋了吗」）→ 继上一棒全部方盒车换成真实 CC0 PBR 车辆后，本轮把**山海城临街 34 个地块的纯色盒楼与天际线塔楼**换成外部 CC0 写实 PBR 建筑模型；路网/斑马线/人行道/广场/牌楼/候车亭/城配月台/中文招牌/暖光/树/车/停车全部保留。**「真实 CC0 PBR 车辆 + 真实 CC0 PBR 建筑 + 程序化路网/广场/招牌」混合街区**。
- **来源与许可**：**mint.gg**（模型页标注 **CC0 1.0**，可商用、无需署名）；**24 个 GLB，约 61.0 MiB** 入库 `public/models/city_assets/*.glb`（原始未改，仅重命名）；逐栋 slug / URL / 用途见 [`public/models/city_assets/SOURCES.md`](public/models/city_assets/SOURCES.md) 与 [`docs/ASSET_SOURCES.md`](docs/ASSET_SOURCES.md) §2c。原始调研 49 个候选在 `artifacts/ue/asset_research/bld/`（不入 git）。
- **模型池（24 个入库，21 个实际放置）**：**临街 16**：`asian-shophouse-row`（骑楼排屋）· `japanese-ramen-shop`（深木拉面小店）· `chinese-restaurant`（绿瓦中式酒楼）· `kyoto-machiya-townhouse`（木格子町屋）· `japanese-wooden-house` · `korean-hanok-house` · `chinese-courtyard-house` · `three-storey-house` · `modern-townhouse` · `japanese-convenience-store`（街角砖楼+橱窗）· `brick-apartment-building`（米砖 6 层）· `small-apartment-building`（白墙陶瓦 5 层）· `korean-villa-apartment-building` · `modern-apartment-building`（白黑阳台）· `residential-building`（白/橙阳台）· `japanese-apartment-building`；**天际线 5**：`hong-kong-apartment-tower`（港式高密塔楼）· `apartment-tower-block` · `glass-office-building` · `modern-office-building` · `mid-rise-office-building`；**已导入但本轮未落位 3**：`supermarket-building` / `street-food-kiosk` / `chinese-garden-pavilion`（在 `bld/*` 中可随时用于后续细化；49 个候选里选 24 入库、21 个上街）。
- **落位/朝向/缩放**（`ShanhaiCity.cpp` 新增 `PlaceStreetBuilding` / `DressFacade` / `ShopSignBoard` / `BladeSign` + `ShanhaiBuildings.h` 实测 bbox 表）：每块地 `W = S1−S0`；**W ≥ 26 m 拆 2 个子地块（0.9 m 巷）**，窄地块 1 栋 → 34 地块共 **65 栋**；按 `TargetH = 4.2 + Floors×2.95 m` 与各模型 `MaxH` 上限 **等比缩放**（`Scale = min(Ht/RawH, SlotW/RawW, 15.6/RawD)`，不压扁）；正面贴人行道外缘 `|lat| = Fl+0.02`（Fl 13.8–14.2），向地块内延伸、底部 z=0；模型 faceted 朝局部 +Y（与车辆同约定）→ 右侧 `yaw = routeYaw − 90°`、左侧 `+90°`（实测正脸全部朝路、屋顶朝上）。**日志** `[Shanhai] City buildings: spawned=139/139`（65 临街 + 74 天际线）、每栋 `[CityBld]` 行（key/pos/yaw/scale/shadow）。
- **保留中文街景识别度**：原 `Midrise` 的招牌/竖招全部搬到新立面外：`ShopSignBoard` = 深色底板（`lat = Fl−0.12` 起，厚 0.12）+ 原招牌图集面片（`lat = Fl−0.27`）+ 招牌下暖灯条；2 子地块各 1 块（`SignA`/`SignB`）、单栋地块两块并排；`BladeSign` 竖招沿用原尺寸/位置（`Fl−1.42`，高 2.95 m 双面）；路口转角楼（S=456，R10/L13）原 `DressCornerWall` 取消，改用 `CornerAd` 把 **云岭山泉 / 山海城春日** 两块大墙体广告装在角楼上游侧墙（`S = SideS0−0.16`，深色底板 + 图集面片 + 暖边条）。路名牌/龙门牌/指示牌/公交灯箱/门头/塔冠字未动。
- **夜景不死**：新楼 PBR 贴图无自发光 → `DressFacade` 给每栋楼补：底层 2–6 开间、每开间 2–3 格**带窗棂缝的暖/冷橱窗光**（约 66% 亮、每格亮度随机 0.72–0.96）；上层按 3.1 m×3.0 m 网格 20% 概率的散点暖窗（0.84×1.04 m）；「檐下灯带」细暖条（z 3.06–3.18）；每地块 1 盏低强度暖光洗墙灯（`AddLampLight` z 4.3 / lat ±(Fl−2.1) / power 175 / radius 1500）→ 点光 49 → **83 盏**；塔楼（`BackTower` 重写）在朝路/朝江立面按 3.1 m×3.5 m 网格约每 4 格 1 盏稀疏暖窗（远岸 1/7）+ 顶部彩色冠顶灯带（青/暖/粉按 seed）+ 原航标灯；石质基座 2.2 m 改 0.9 m 矮台基（防悬空）。原 49 路灯/招牌/霓虹/车灯/路面反光全部保留。
- **天际线与保留的程序化主角**：`BackTower` 不再画盒体+窗格 → `TowerCatalog` 5 个塔楼 GLB 按槽位高 `H` 等比缩放（限 `1.15×W` 宽、`1.45×Depth` 深，防互相穿插）；RightBack 15 + LeftBack 10 + Core 9 + FarLow 12 + FarTowers 19 + EndCluster 9 = **74 座**；仅近排（H≤70 且非远岸）`bShadow=true`，其余 `false`。**保留程序化**（未动）：山海城牌楼、起点「山海城中心仓」、市民广场（喷泉/花坛/长椅/灯柱）与广场背景楼（`Midrise`，仍有暖窗+「山海超市」）、山海中心大厦（裙楼+58 m 玻璃塔+冠顶）、路口/信号灯/斑马线、滨江生鲜+城配月台（`BuildMarket`）、滨江码头亭/游船/水面、候车亭/路灯/树/护栏/路牌/招牌图集。
- **自检与验收**：`city` 11 张（`ue-ct-00…10` → 44–54）与 `lines` 9 张（`ue-ln-00…08` → 75–83）重拍；新增 `-ShanhaiScript=citytour` 展示脚本 6 张 `ue-ctt-00…05`（精选 4 张 → `88–91`）；`city` 日志 `City buildings: spawned=139/139`、settle `3236` 不变；`lines` `hw_med 4224` / `city_night 4314` 不变；`artifacts/ue/bld-*.log`。详见「实机验收记录」置顶。

| 旧街侧后近景（骑楼/町屋 + 中文店招 + 绿瓦酒楼） | 滨江大道（白墙陶瓦公寓 + 木构町屋 + 快捷酒店） | 夜街（分格橱窗暖光 + 洗墙灯 + 塔楼窗格） | 牌楼前（真实临街楼 + 骑楼木屋） |
|---|---|---|---|
| ![旧街近景](docs/screenshots/88-city-oldstreet-close.png) | ![滨江住宅](docs/screenshots/89-city-riverside-houses.png) | ![夜街](docs/screenshots/90-city-night-boulevard.png) | ![牌楼前](docs/screenshots/91-city-gate-approach.png) |

### 02 运河篇 · 枫桥号 · 午后航班（保留支线 · 暂停迭代 · 不纳入自动验收/基准）

> **2026-12-21 用户决定：运河 / 船先不做，降级为保留支线。** 仍可手动进入（主菜单按 `2` 或点运河卡），已有内容（三桥、水乡古镇、枫桥号、`F` 定速巡航等）保留可用，但**不再迭代、不纳入自动演示/验收/性能基准**：`-ShanhaiScript=shots` 不再生成运河截图，`cruise` 只测卡车，`bench` 只测 highway/city。下方及 `docs/screenshots/09–16` 的运河截图均为**历史留存**（最后一次自动生成 2026-12-21 12:28；去运河化后不再由脚本更新）。

- 登上「枫桥号」内河货船（船体 + 内舱共 154 个模块），从柳浪渡口出发，沿 0.64 km 江南运河穿过三座古桥，靠泊 **枫桥码头**：
  - **通济桥**：单孔椭圆石拱桥（石板桥面、石狮、石灯、匾额）。
  - **烟雨廊桥**：廊屋式木构廊桥，石墩立于两岸水中，中间通航大跨；白墙黛瓦、灯笼、美人靠。
  - **虹桥**：红色钢系杆拱桥，桥面以上拱肋与吊杆，桥下净空约 9 m。
- 两岸为江南水乡古镇：民居（`House_A`–`House_D` 临水/二层/廊棚/马头墙大宅）、枕河茶肆、六层八角宝塔、枫桥码头门楼与石阶石狮；垂柳、香樟、枫、银杏、竹丛、芦苇、花、石等 HISM 植被；水面为动画法线 + 低粗糙度反射的运河水体，配有石驳岸、石板步道、栏杆、灯笼柱等程序化岸线。
- 三个视角：追尾、左后上方高位全景、第一人称驾驶舱（黄铜舵轮、罗盘、车钟、灯笼、窗棂，能看到前方船头、运河与桥）。
- 航行手感：油门/倒车/转舵/定速巡航，船体随速度与转向轻微起伏侧倾；越出航道会擦到石驳岸并扣船体；过桥自动打点，结算显示「三桥通过 3/3」。

| 起步（柳浪渡口，通济桥在前） | 穿过通济桥 | 烟雨廊桥前（高位全景） |
|---|---|---|
| ![运河起步](docs/screenshots/09-canal-start.png) | ![通济桥](docs/screenshots/11-canal-tongji.png) | ![烟雨廊桥](docs/screenshots/12-canal-yanyu.png) |

| 第一人称 · 烟雨廊桥下 | 穿过虹桥 | 枫桥码头靠泊 |
|---|---|---|
| ![驾驶舱](docs/screenshots/13-canal-fp-yanyu.png) | ![虹桥](docs/screenshots/14-canal-hongqiao.png) | ![靠泊](docs/screenshots/15-canal-dock.png) |

![运河结算](docs/screenshots/16-canal-result.png)

---

## 工程结构

```
unreal/
  Shanhai.uproject
Config/DefaultEngine.ini      DX12 SM6；关闭 Lumen/VSM/Nanite/距离场；保留自动曝光、Bloom、TAA（r.AntiAliasingMethod=2）
  Config/DefaultGame.ini        项目名、打包设置（AlwaysCook /Game/Shanhai、字体 NonUFS 暂存）
  Source/Shanhai/
    ShanhaiGameMode.h/.cpp      状态机（Menu/Playing/Paused/Result）、环境（Sun/SkyAtmosphere/SkyLight/Fog/PP）、
                                舞台组件管理、输入、鼠标点击 UI、存档、结算评级、菜单英雄机位
    ShanhaiTruck.cpp            公路篇：地形高度/程序化公路/护栏/标线、重卡+挂车+内舱装配、车轮/方向盘动画、
                                车辆物理（转向/拖挂/护栏剐蹭/靠台判定）、3 个相机、物流建筑落位、植被 HISM
    ShanhaiCanal.cpp            运河篇：运河中心线/水面/驳岸/步道/石栏、枫桥号外舱+内舱、屋檐/舵轮/雷达/旗动画、
                                水岸古镇与三桥落位、植被、船只物理（擦岸/过桥打点/靠泊判定）、3 个相机
    ShanhaiCity.cpp             M2.3/M3.2 山海城：中心大道/滨江大道 924.7 m 路线、滨江水面与堤岸、34 个临街地块（65 栋真实 CC0 PBR 建筑 + 招牌/竖招/墙角广告/暖窗/洗墙灯）、山海中心大厦/广场/牌楼/候车亭/路灯/树、滨江生鲜+城配月台、真实 PBR 车辆（39 路边停车+站台公交+月台冷藏配送车）、74 座真实 PBR 塔楼天际线；路网/广场/招牌图集程序化 + 83 盏点光
    ShanhaiVehicles.h           M3.2 真实 CC0 PBR 车辆车型表：21 个 mint.gg 模型实测 bbox（cm）+ 目标长宽高（m）+ 缩放/落地/朝向（车头=局部 +Y）；AI 车流与城市静态车共用
    ShanhaiBuildings.h          M3.2 真实 CC0 PBR 建筑表：15 临街模型 + 5 塔楼实测 bbox（m，宽/高/深）+ 街景轮换顺序 + MaxH；落位/缩放/朝向与招牌/夜景配套见 ShanhaiCity.cpp
    ShanhaiCitySigns.generated.inl  44 格城市招牌图集索引（由 art_src/make_city_signs.py 生成，勿手改）
    ShanhaiUI.cpp               纯 Slate 自绘：品牌/菜单双模式卡/HUD/航程表/弧形速度表/按键卡/暂停/结算/Toast
    ShanhaiRoute.h/.cpp         一维路线：Catmull-Rom → 等弧长采样；FrameAt(S) 切线/右向/航向；Nearest 投影
    ShanhaiCareer.h/.cpp        M1 生涯层：合同/成就目录、资金/XP/等级/司机、JSON 存档与旧档迁移（Saved/shanhai_career.json）
    ShanhaiMesh.h/.cpp          程序网格工具：AddQuad/AddStrip/AddVerticalWall/AddBox/Build（地形/路/水面/岸）
    ShanhaiAssets.h/.cpp        读取生成的 inl，按组键加载 StaticMesh / 材质 / 贴图
ShanhaiAuto.cpp             自动演示/截图脚本（-ShanhaiScript=shots/highway/garage/weather/coast/city/citytour/cargo/cruise/onboard/settings/traffic/veh/lines）与 bench 基准脚本（-ShanhaiScript=bench），带循线驾驶辅助
    ShanhaiAssets.generated.inl 导入清单（由 import_assets.py 合并生成，**197 组 / 1300 静态网格**；M3.2 新增 veh 21 组真实车辆 + bld 24 组真实建筑）
  scripts/
    import_assets.py            GLB → /Game/Shanhai（Interchange 导入；自动发现 architecture/bridges/logistics/vehicles/**city_assets**；清单与 inl 改为合并写入，`SHANHAI_IMPORT_ONLY=veh` / `=bld` 等局部导入不再覆盖旧条目；inl 文本写入用 newline='' 防 CR 翻倍）
    reimport_arch_ex.py         仅重导 7 个建筑示例（瓦面修复版）
    make_materials.py           创建 24 个项目材质（PBR 贴图材质、水面、招牌、金色泊位、M_CityGlow / M_CitySigns 等）
    gen_art_assets.py           生成招牌 PNG 与水面法线 PNG（外部 Python + Pillow/numpy）
    fix_imports.py              关闭导入网格的 Nanite、修植被材质 HISM usage flag
    fix_interchange_materials.py 新机器一次性修正（Interchange 基础材质 usage flag）
  Content/Shanhai/...           导入生成的 uasset（truck/ship/veg/arch_kit/arch_ex/bridge_kit/bridge/log_kit/logi/veh/**bld** + Materials/Textures）；
                                不提交，由 run-ue.ps1 / scripts 重新生成（约 682 MB / 2928 资产）
  Content/Fonts/                运行时字体副本（不入库）：由 run-ue.ps1 / package.ps1 白名单同步的 3 个 OFL TTF + 5 个许可/说明文本
  ThirdParty/Fonts/             OFL 1.1 字体资产入库：NotoSansSC-Regular.ttf、NotoSansSC-Bold.ttf、LXGWWenKai-Regular.ttf + OFL 文本 / README / SHA256SUMS（8 文件，约 47.0 MB）
assets/cc0_used/                实际用于项目材质的 9 套 CC0 贴图（18 张 JPG，约 60 MB，CC0 可再分发），供 make_materials.py 离线重建材质
docs/screenshots/               最终实机截图 **92 张**（01–70 编号 + 额外 27b + 71–74 车流自检 + 75–83 高速医送/午夜鲜食/lines 与 8 胶囊地图 + 84–87 真实车辆展示 + **88–91 真实建筑 / 新山海城展示**，无 23a；含 66–70 引导/设置；1440×900；artifacts/ue 为运行时输出，不进 git）
  art_src/                      生成的招牌/水面法线与签名源文件（含 make_city_signs.py → city_signs.png 4096×2560 城市招牌图集）
run-ue.ps1                      一键运行脚本（自动查 UE、白名单同步 OFL 字体并清理旧系统字体、首次导入资产/编译、启动）
package.ps1                     Windows 打包脚本（BuildCookRun → artifacts\package\Windows\Shanhai.exe）
public/models/                  Blender 产出的 GLB 与预览（truck / ship / vegetation / architecture / bridges / logistics / sampan）+ vehicles/（21 个 mint.gg CC0 真实车辆 GLB + SOURCES.md，约 37.2 MiB）+ **city_assets/（24 个 mint.gg CC0 真实建筑 GLB + SOURCES.md，约 61.0 MiB，非 Blender 自建）**
tools/blender/                  各资产的 Blender 生成脚本、校验脚本、REPORT 与来源记录（可复现）
tools/asset-scout/              外部 CC0 资产检索/下载工具与清单
assets/external/                外部 CC0 原始下载（不进 git，见 SOURCES.md / manifest.json 可复现）
docs/                           资产来源表、侦察目录、实机截图；各子目录另有 MANIFEST / REPORT
src/、index.html 等            旧 Web 原型（冻结参考）
```

### 渲染与性能取舍

验证机是 **RTX 3050 Laptop 6GB + 4 核 i3** 的入门游戏本。为保证原生 PC 版可稳定运行与快速迭代：
- `r.DynamicGlobalIlluminationMethod=0`、`r.ReflectionMethod=0`、`r.Shadow.Virtual.Enable=0`、`r.GenerateMeshDistanceFields=False`，导入的静态网格全部关闭 Nanite；关闭 Lumen/VSM/Nanite 后首轮着色器编译从约 8 分钟降到可接受，帧时间也大幅下降。
- 光照由 `SkyAtmosphere + DirectionalLight + SkyLight(实时天光) + ExponentialHeightFog + PostProcess` 组成：
  - 公路篇「黄昏」：低角度暖橙太阳（-9.5°/96°）、暖雾与橙色方向散射、偏暖高光，金色草坡与深绿松林。
  - 运河篇「午后」：高位偏冷太阳（-38°/-122°）、蓝白天空、轻雾与青绿水面。
- 抗锯齿当前实际为 **TAA**（`r.AntiAliasingMethod=2`；UE 5.9 中 `0 off / 1 FXAA / 2 TAA / 3 MSAA / 4 TSR / 5 SMAA`，引擎默认 4）。README 旧版写「保留 TSR」有误：`[AntiAliasingQuality@3]` 的 `r.TSR.History.ScreenPercentage=200` 等在 TAA 下不生效。若 M4.2 评估 TSR，需把 `DefaultEngine.ini` 改为 4 并同步 `ShanhaiBench.cpp` 的 AA pin，重拍截图与重跑基准。自动曝光按场景 EV 范围约束；Bloom/Vignette/轻微胶片颗粒。
- 水面没有平面反射/屏幕空间反射，用双层动画法线 + 低粗糙度（0.055）+ 高光 + 天空高光呈现青绿色反光。
- 性能基准工具：`unreal/Source/Shanhai/ShanhaiBench.h/.cpp`（`FShanhaiBench`：帧时 avg/1% low/p50/p95/p99 + 三档预设 + CSV）+ `-ShanhaiScript=bench`；方法、门槛、解析脚本与首轮基线见 [`docs/PERF_BENCH.md`](docs/PERF_BENCH.md)，静态审计与 12 条优化建议见 [`docs/PERF_AUDIT.md`](docs/PERF_AUDIT.md)。

---

## 资产来源与建模原则（先搜再建 · PCG/套件化）

> 完整逐项清单见 [`docs/ROADMAP_V2.md（上架迭代路线图/里程碑/工作日志，每 30 分钟续跑）
  docs/ASSET_SOURCES.md`](docs/ASSET_SOURCES.md)、[`assets/external/SOURCES.md`](assets/external/SOURCES.md)、[`docs/asset_catalog_scout.md`](docs/asset_catalog_scout.md)，以及每个资产目录的 `MANIFEST.md` / `tools/blender/*/REPORT.md` / `texture_sources.json`。

### 1) 先搜开源，再自建
- **模型候选**：Fab（Epic 官方商店，免费区；本机需要登录才能取，本会话只侦察未下载）、Poly Haven Models、ambientCG、Quaternius、Kenney 等；优先 CC0，其次 CC-BY（须署名），**禁用付费/无授权/来源不明素材**。`asset-scout` 已下载 **52 项 CC0 资产（242 文件 / 约 409 MB）** 到 `assets/external/`（不进 git）：Poly Haven 28 套 2K PBR 贴图、ambientCG 3 套、3 张 4K Pure Sky HDR、18 个 CC0 模型（码头、木箱、岩石苔藓、灯笼、灌木/蕨、盆栽、木桶、路灯等）。
- **UE 版实际使用的外部 CC0 贴图**：
  - `leafy_grass`（草地）、`asphalt_02`（柏油路）、`gravel_floor_02`（碎石/混凝土）、`corrugated_iron_02`（波纹铁皮）、`brown_planks_03`（木板）、`castle_wall_slates`（石驳岸）、`cobblestone_pavement`（石板路）、`grey_roof_tiles`（瓦）、`worn_mossy_plasterwall`（粉墙）——均来自 **Poly Haven（CC0 1.0）**。
  - ambientCG 的 `RoofingTiles015A / Metal048A / Metal050A` 等已下载登记；建筑/桥梁/物流 GLB 内还烘焙/复用了 Poly Haven 的 `mossy_stone_wall、dark_planks、concrete_wall_007` 等 CC0 贴图（含在各自 `texture_sources.json`）。
  - 3 张 Pure Sky HDRI 仅用于 Blender 预览，不随游戏加载。
- **所有外部资产均在 `assets/external/SOURCES.md` 登记**：名称、来源 URL、作者、许可（全部 CC0）、本地路径、处理方式。下载的原始文件被 `.gitignore` 排除，但清单/来源与 `tools/asset-scout` 可复现。
- **外部 CC0 车辆模型（M3.2 体验升级，2026-12-21 19:40）**：mint.gg 免费 3D 模型库的 **21 个写实 PBR 车辆 GLB**（`public/models/vehicles/`，约 37.2 MiB，原始未改、随仓库入库）；模型页声明 **CC0 1.0**（可商用、无需署名），逐车 slug / URL / 尺寸 / 用途见 [`public/models/vehicles/SOURCES.md`](public/models/vehicles/SOURCES.md) 与 [`docs/ASSET_SOURCES.md`](docs/ASSET_SOURCES.md) §2b。
- **外部 CC0 建筑模型（M3.2 体验升级，2026-12-21 20:40）**：mint.gg 的 **24 个写实 PBR 建筑 GLB**（`public/models/city_assets/`，约 61.0 MiB，原始未改、随仓库入库；每栋单 mesh ≈19k tris + 单 PBR 材质内嵌 2048² diffuse/ORM/normal）；**CC0 1.0**（可商用、无需署名），逐栋 slug / URL / 用途见 [`public/models/city_assets/SOURCES.md`](public/models/city_assets/SOURCES.md) 与 [`docs/ASSET_SOURCES.md`](docs/ASSET_SOURCES.md) §2c。用于替换山海城临街 65 栋盒楼 + 天际线 74 座塔楼；路网/广场/牌楼/市场/招牌仍为程序化自建。
- **自建贴图/招牌**：中文招牌、车身与船身涂装、集装箱涂装、旗帜、匾额、UI 图标、水面法线等为脚本/Blender 原创生成（`unreal/art_src/`、`tools/blender/*/make_textures.py`），文字用本机系统字体栅格化进贴图（仅离线制作步骤，不携带/不再分发字体文件；运行时 UI 字体见「界面字体 · OFL 1.1 开源替换」）。
- **字体**：运行时界面全部使用 SIL OFL 1.1 开源字体——Noto Sans SC Regular/Bold 与霞鹜文楷 LXGW WenKai Regular（资产入库 `unreal/ThirdParty/Fonts/`，3 个原样静态 TTF + 许可/说明共 8 文件，约 47.0 MB）；不再使用或再分发微软雅黑/楷体/黑体。详见上文「界面字体 · OFL 1.1 开源替换」与 [`docs/FONT_PLAN.md`](docs/FONT_PLAN.md)。

### 2) 自建也按 PCG / 套件化（Kitbash）思路，不直接产“完整单体”
- 所有自建资产先拆成**可复用部件**建模，再由脚本/运行时规则拼装，保留标准节点名：
  - **重卡外观**：`tractor.glb`（47 件：驾驶室分段、车门、后视镜、进气格栅、侧裙、挡泥板、鞍座、车灯、轮毂/轮胎、`WHEEL_steer_L/R`、`WHEEL_drive_L1/L2/R1/R2` 等）；`trailer.glb`（46 件：冷机、厢体分段、侧板、尾门、涂装、防护栏、支腿、`WHEEL_trailer_*`）。`cab_interior.glb`：36 个 `MOD_*` + `STEER_WHEEL`。
  - **枫桥号**：`boat.glb`（71 件：船壳分段、甲板、舱楼、瓦顶、灯笼、栏杆、货包、`RADAR`、`FLAG`、`HELM`）；`wheelhouse.glb`（83 个 `WH_*`/`BOW_*` 模块 + `HELM`）。
  - **江南建筑**（`tools/blender/architecture/`）：60 件 `ARCH_*` 套件（粉墙板×3、马头墙、台基/驳岸、柱/柱础/梁/枋/檩/椽/斗拱、地板/楼梯/石阶、木栏杆/美人靠、门框/板门/格子门、窗框+冰裂/回纹/海棠/万字花格+百叶+暖光纸、挂落、瓦垄/瓦段/瓦当滴水、翘角、正脊/垂脊/吻兽/塔刹、廊棚架、红灯笼、匾额/酒旗茶旗、石狮/石鼓/系缆桩、水缸/竹匾/花盆、晾衣杆、乌篷船）。7 个示例（`House_A–D`、`TeaHouse`、`Pagoda`、`DockGate`）全部由 `assemble_house.py` 按开间/层高/坡面/翘角/马头墙规则拼装，不是整块盒子。
  - **三桥**（`tools/blender/bridges/`）：`BR_*` 30 件套件（拱券石、栏板、望柱、石狮、石灯、廊屋木排架、屋面瓦跨、红钢拱肋、吊杆、桥面段、灯笼）→ 拼成 `TongjiBridge / YanyuBridge / Hongqiao`。
  - **物流园**（`tools/blender/logistics/`）：`LOG_*` 30 件套件（冷库板、月台、雨棚、卷帘门、门封、冷机、灯带、招牌、箱体、龙门吊构件）→ 拼成 `ColdChainWarehouse / YunlingDepot / GantryCrane / Containers`。
  - **植被**：12 个品种 + 21 个 `kit/` 部件，运行时用 HISM 批量实例化散布。
- **运行时拼装/程序化**：地形、公路/标线/护栏、运河水面/驳岸/步道/石栏、建筑与船/车落位、HISM 植被、动画枢轴、镜头、灯光、UI 全部在 C++（`ShanhaiTruck.cpp` / `ShanhaiCanal.cpp` / `ShanhaiUI.cpp` / `ShanhaiMesh.cpp`）里按数据与规则生成，GLB 只提供几何与贴图套件；M3.2 起车辆直接实例化外部 CC0 车辆 GLB（`veh/*`），不再代码造车；山海城临街楼与天际线塔楼同理直接实例化外部 CC0 建筑 GLB（`bld/*`），不再代码画盒楼（仅广场背景楼/山海中心/牌楼/市场/月台等主角仍程序化）。
- **Blender → UE 管线**：`tools/blender/*`（Blender 4.5 Python 程序化建模 + 校验）→ `public/models/**/*.glb` → `unreal/scripts/import_assets.py`（Interchange，米→厘米，glTF Y-up→UE Z-up）→ `/Game/Shanhai/<cat>/<name>`。`ShanhaiAssets.generated.inl` 自动生成组键映射；`make_materials.py` 建项目程序材质；`fix_imports.py` 统一关闭 Nanite / 设置材质 usage。M3.2 外部车辆/建筑走同一管线（`veh/*` 21 组、`bld/*` 24 组，Interchange 自动导入 PBR 材质 + 内嵌贴图）。

---

## 实机验收记录

- **M3.2 体验升级 · 山海城真实 CC0 PBR 建筑（临街 65 栋 + 天际线 74 座 GLB 塔楼，替换盒楼；保留招牌/夜景/车流停车）+ `citytour` 展示 + 建筑后 bench 复测（2026-12-21 20:40，`main` 源码 `e3d6eb5` + 本轮改动，开发版 `UnrealEditor.exe -game` 1440×900 默认 High / bench 1920×1080；任务 task-25）**：
  - **用户 18:20 指示**：场景房屋用真实资产拼接 → 继车辆之后，本轮把**山海城临街 34 个地块 65 栋街楼 + 天际线 74 座塔楼（共 139 实例）**换成 **24 个 mint.gg CC0 1.0 PBR 建筑 GLB**（`public/models/city_assets/`，约 61.0 MiB，原始未改；逐栋 slug/URL/用途见 `SOURCES.md` 与 `docs/ASSET_SOURCES.md` §2c）；路网/斑马线/人行道/广场/牌楼/市场/月台/中文招牌/暖光/树/车辆/停车全部保留。
  - **资产与导入**：从 `artifacts/ue/asset_research/bld/` 49 个候选选 24 个（16 临街模型 + 5 塔楼 + 3 备选未落位 `supermarket-building`/`street-food-kiosk`/`chinese-garden-pavilion`）→ `public/models/city_assets/<slug>.glb` + `SOURCES.md`；`import_assets.py` `EXTRA_GLOBS` 增 `("bld","city_assets")`，`SHANHAI_IMPORT_ONLY=bld` 导入 → `/Game/Shanhai/bld/<slug>/`（24 组 / 120 uasset / ≈296 MB 本地生成，Content 不入库）；inl 173 组/1276 → **197 组 / 1300 静态网格**（veh 21 组保留）；顺带修 `import_assets.py` inl 写入 `newline=''`（Python 文本模式把 `\r\n` 再翻译成 `\r\r\n` → MSVC C4335；已把本次 inl 规范回 CRLF，diff 仅 +24 行）。清单 `imported_assets.json` 增 24 组。构建 `Build.bat ShanhaiEditor` 成功（`artifacts/ue/bld-build*.log`）。
  - **落位/朝向/缩放**（`ShanhaiCity.cpp` 约 +270 行 + 新 `ShanhaiBuildings.h` 实测 bbox 表）：`BuildLots()` 不再 `Midrise` 画盒 → 每地块 `W≥26 m` 拆 2 子地块（0.9 m 巷）/窄地块 1 栋 → **65 栋**（`StreetOrder` 35+ 项轮换，邻栋不同款）；`Scale=min(min(TargetH,MaxH)/RawH, SlotW/RawW, 15.6/RawD)`（`TargetH=4.2+Floors×2.95`），不压扁；正面 `|lat|=Fl+0.02`、底 z=0、向地块内延伸；模型正脸朝局部 +Y（与车辆同约定）→ 右侧 `yaw=routeYaw−90°`、左侧 `+90°`（首轮实拍 `ue-ct-01/02/04/05/06` 复核：店面全部朝路、屋顶朝上、无悬空/陷地/穿模/占人行道）。日志 `City buildings: spawned=139/139`、逐栋 `[CityBld]`。
  - **招牌/夜景**：`ShopSignBoard`（深色底板 `Fl−0.12` + 原图集招牌面片 `Fl−0.27` + 下沿暖灯条）2 子地块各 1 / 单栋并排 2 块；`BladeSign` 竖招沿用原尺寸/位置（`Fl−1.42`，双面）；转角楼两块大墙广告（云岭山泉 / 山海城春日）改 `CornerAd` 贴角楼上游侧墙；路名牌/龙门牌/指示牌/公交灯箱/门头/塔冠字未动。夜景：`DressFacade` 底层 2–6 开间×2–3 格分格橱窗暖光（约 66% 亮/随机亮度/带窗棂缝）+ 上层 20% 散点暖窗 + 檐下灯带 + 每地块 1 盏暖光洗墙灯（`AddLampLight` 175/1500）；`BackTower` 重写为 5 个塔楼 GLB（等比缩放到槽位高、限宽 1.15×/深 1.45×、低石基座、近排 H≤70 才投影）+ 稀疏暖窗（1/4，远岸 1/7）+ 冠顶灯带 + 航标灯；点光 49 → **83 盏**。保留程序化：山海中心大厦/广场/广场背景楼 `Midrise`/牌楼/起点/滨江生鲜+月台/码头亭/候车亭/路灯/树。
  - **`city` 重拍（`artifacts/ue/bld-city.log`，66 s 含 4.2 s 贴图暖机；`spawned=139/139`；`Career settle: reward=3236 base=2200 clean=500 garage=216 eco=120 streak=200 drivers=780` 不变；0 Fatal/Assertion/Ensure）**：11 张 `ue-ct-00…10` → 44–54。首轮首两张出现引擎 `Preparing Textures (N)` 叠字 → `ShanhaiAuto.cpp` `city` 脚本在 `StartContract` 后先静止 4.2 s 再行驶（case 2/3 拆分 + 后续 case 顺延）；重拍后 01/02 干净、构图不变。
  - **`lines` 重拍（`artifacts/ue/bld-lines.log`，62 s）**：9 张 `ue-ln-00…08` → 75–83；`hw_med reward=4224` / `city_night reward=4314` 不变；80–82 为夜晚新建筑（80 牌楼 · 81 夜街 · 82 结算）。
  - **新增 `-ShanhaiScript=citytour` 展示脚本**（`ShanhaiAuto.cpp` + `AutoName` 注册；约 43 s，`StartContract("city_run")` 写档 → 跑完还原）：6 张 `ue-ctt-00…05`（旧街 S64 / 牌楼内 S98 / 广场前 S206 / 滨江 S556 / 侧后近景 S126 / 夜街 S320 行驶）；精选 4 张 → `docs/screenshots/88–91`。
  - **性能（`artifacts/ue/bld-bench.log` / `bld-bench.csv`，Editor `-game` 1920×1080，6 组合 × 2 repeats × 25 s）**：**6/6 达门槛**——highway High **90.6** fps / 1% low 78.2 / p99 12.2 ms；city High **125.0** / 101.5 / 9.21 ms（门槛 60/30/40）；Medium highway 137.9 / city 155.8（门槛 90）；Low highway 199.5 / city 194.4（门槛 120）；`skippedLongFrames=0`。对比 13:30 基线（city High 138.4/119.5/8.14）：city High 均值 −9.7%、1% low −15%、p99 +1.07 ms；Medium −2.7%、Low −3.5%；highway 在噪声内（91.3→90.6）。可接受。
  - **存档**：跑前/跑后从 `artifacts/ue/orig-save/` 还原，`shanhai_career.json` SHA-256 `72ABABD9…` 一致；`Saved` 仅 orig 两文件（`ShanhaiBench/ShanhaiBench.csv` 为 bench 输出，历史既有）。
  - **截图同步**：`docs/screenshots/` 88 → **92 张**：重拍 44–54（city）、75–83（lines，80–82 夜景新楼）、新增 `88-city-oldstreet-close` / `89-city-riverside-houses` / `90-city-night-boulevard` / `91-city-gate-approach`；`traffic/highway/coast/shots/garage/weather/cargo` 等未重拍（城市建筑不影响；已是车辆升级版）。
  - **文档/遗留**：README（新章节「真实 CC0 PBR 建筑 · 山海城」+4 图、山海城章节/工程结构/资产来源/已知问题/许可/验收记录）、ROADMAP（§4 新条目 + M2.3/M4.3 更新、§6 本条、§7）、`docs/ASSET_SOURCES.md` §2c、`public/models/city_assets/SOURCES.md`。**遗留**：① 未重打包（lead 统一）；② 建筑无碰撞/LOD，139 实例 ≈2.6M tris；③ 暖窗/招牌不随模型真实窗位对齐（面片贴在立面前，个别落在阳台/非窗位）；④ 广场背景楼/山海中心/牌楼/市场/月台仍程序化；⑤ 3 个备选模型已导入未落位；⑥ `64-cruise-hud` 等历史图未动；⑦ `02-street`（city S≈236）仍可见山海中心侧墙暗面（旧瑕疵）。
- **M3.2 体验升级 · 真实 CC0 PBR 车辆车队替换全部方盒车（2026-12-21 19:40，`main` 源码 `7fdccc6` + 本轮改动，开发版 `UnrealEditor.exe -game` 1440×900，默认 High；任务 task-24）**：
  - **用户 18:20 指示**：重点转向游戏体验 / 真实资产（「像路人车、还有房子，不觉得太简陋了吗」）→ 本轮把**全部代码绘制方盒车**换成外部 CC0 写实 PBR 车辆；**房屋/建筑未动**（下一轮做扫描件/真实资产拼接）。
  - **资产**：mint.gg（模型页 CC0 1.0，可商用/无需署名）下载 22 个候选、采用 **21 个 GLB（38,987,712 B ≈ 37.2 MiB）** 入库 `public/models/vehicles/`（原始未改；`japanese-kei-car` 比例异常未采用已移除）；逐车 slug / URL / 尺寸 / 用途见 `public/models/vehicles/SOURCES.md` 与 `docs/ASSET_SOURCES.md` §2b；导入 `/Game/Shanhai/veh/<slug>/`（每车 1 mesh + 1 PBR 材质 + 2048² diffuse/orm/normal）。
  - **改动（6 个源文件 + 导入脚本/清单 + 新车型表）**：新增 `ShanhaiVehicles.h`（21 车型实测 bbox/目标尺寸/缩放/落地/朝向）；`ShanhaiTruck.cpp`（`BuildTraffic` 以 `MakeMeshComp` 建 12/8 辆真实车组件、`TrafficComps` 改 `TArray<UStaticMeshComponent*>`、旧 RNG 消耗顺序保持、`UpdateTraffic` 落位改真实尺寸/接地点/朝向，城市路面 Z=0 修正悬空）；`ShanhaiCity.cpp`（`FCityGeo::AddVehicle` + `BuildCityDistrict` 生成 41 个静态车：39 路边平行停车（lat ±7.50，右缘 +S / 左缘 -S）+ `blue-city-bus` 站台公交 + `refrigerated-delivery-van` 月台配送车，替换原方块车/方块公交/方块货 truck；房屋未动）；`ShanhaiGameMode.h`（`FTrafficCar` 加 `VehKey/VehYawOff/VehBottom`、`TrafficComps` 类型）；`ShanhaiGameMode.cpp`（AutoName 链加 `veh`）；`ShanhaiAuto.cpp`（新增展示脚本 `veh` 4 张）；`import_assets.py`（`EXTRA_GLOBS` 增 `("veh","vehicles")`；清单/inl 改**合并写入**，`SHANHAI_IMPORT_ONLY` 局部导入不再覆盖旧组；inl 152 组/1255 网格 → **173 组 / 1276 静态网格**，既有 truck/ship/arch/bridge/logi/veg 全保留）。构建 `Build.bat ShanhaiEditor` 成功（`artifacts/ue/veh-build.log`）。
  - **朝向修复**：路线 `F.Yaw=atan2(-T.X,T.Y)` 使局部 +Y 已沿切线、模型车头=局部 +Y → `GModelYawOff=0`（对向 +PI）。最初误设 +90°（19:11 `ue-ct-*` 画面车辆横斜，lead 同步指出）→ 改 0 重建；`ue-tf-00` 白 van 正后方 / `ue-tf-03` 银色对向车正前脸 / `ue-ct-02` 红车尾灯朝镜头平行停放 / `ue-veh-00` 月台车沿 +S（`CityVeh` yaw=180 pos=(1200,5739)）复核通过。
  - **`traffic` 自检（`artifacts/ue/veh-traffic.log`，74 s，4 张 `ue-tf-*`，不写存档）**：回归内 `TrafficCheck phase=ALL ticks=4858 minGapPlayer=25.94 minLatPlayer=3.00 overlapsPlayer=0 minGapCarCar=27.61 overlapsCarCar=0 minGapOncoming=0.00 overlapsOncoming=0 yields=4 evades=10 verdict=PASS`；独立复跑 `ticks=4904 minGapOncoming=0.01 minGapCarCar=27.62 → PASS`（行为/种子/统计与 M3.1 一致）。
  - **全量回归重拍（每项先还原原 Lv6 档；`onboard`/`cargo` 先清档从全新档；跑完还原并校验 `shanhai_career.json` SHA-256 `72ABABD9…`；日志 `artifacts/ue/veh-*.log`、汇总 `reg24_summary.txt`；11 个脚本全部 `done=True`，仅引擎启动自带 3 条 `LogTemp: Error test` 噪声，0 Fatal/Assertion/Ensure/Save failed）**：`shots` 8 张 51 s（settle `2588`）；`highway` 6 张 53 s（`3386`）；`weather` 6 张 44 s；`coast` 6 张 48 s（`2804`）；`garage` 14 张 62 s（`3386`×2）；`city` 11 张 61 s（`3236`，`City vehicles: spawned=41/41`）；`lines` 9 张 62 s（`hw_med 4224`、`city_night 4314`，city 场景 `spawned=41/41`）；`traffic` 4 张 74 s（PASS）；`veh` 4 张 37 s（`spawned=41/41`）；`onboard` 2 张 31 s（全新档）；`cargo` 9 张 70 s（`2260/3060/1975/2092`、`cargo=100/94/40/87`、`grade=0/0/2/1`、`penalty=0/0/525/168`、`over=0.0/0.0/0.0/4.2`）。既有 settle 金额/货损全部不变；`Saved` 收尾仅 `shanhai_career.json`(1921 B) + `shanhai_save.txt`(25 B)，无 `.bak/.tmp`。
  - **截图同步**：`docs/screenshots/` 84 → **88 张**（全部 1440×900）：重拍并替换 01–08、17–22、23–30、27b、31–36、37–42、43、44–54、55–63、66–67、71–74、75–83；新增 **84-veh-dock-van / 85-veh-city-bus / 86-veh-parked-row / 87-veh-night-bus**；`09–16`（运河历史）与 `64/65/68/69/70`（cruise/pause/settings，不涉车流、本轮未重跑）保留。抽查 `03-truck-chase`、`17-highway-chase`、`20-highway-chase2`、`33-weather-overcast`、`38-coast-chase`、`46-city-street`、`47-city-close`、`49-city-river`、`50-city-night`、`51-city-night-river`、`71–74`、`76-hwmed-chase`、`81-citynight-street`、`84–87`：真实 PBR 车身/玻璃/轮毂/车灯细节可辨，轮胎贴地无悬空、沿车道/停车带平行、不压线/不骑路缘/不穿玩家与前车；夜间车漆可见、无黑块/翻车。
  - **文档/遗留**：README（新章节「真实 CC0 PBR 车辆车队」+ 车流/城市/工程结构/资产来源/已知问题/许可/验收记录）、ROADMAP（§4 M3 新条目、§6 本条、§7 审计）、`docs/ASSET_SOURCES.md` §2b、`public/models/vehicles/SOURCES.md`。**遗留**：① 本轮未重打包（`package.ps1` 由 lead 统一执行；Dev/Shipping 包仍为 `e100d49` 前）；② 未重跑 `bench`（车辆开影后的 High 档 fps 待补测）；③ 静态车无碰撞、无自发光车灯/刹车灯/车轮动画；④ 房屋/建筑仍为程序化（用户指示的下一项）；⑤ `unreal/Content/Shanhai/` 按 `.gitignore` 不入库（GLB + 导入脚本 + 清单 + inl 入库，可由 `run-ue.ps1` 重建）。
- **M3.2b 内容扩充 · 第 7/8 份合同（8 合同 / 8 货类）+ 6 行滚动合同板 + 8 胶囊地图 + `lines` 自检（2026-12-21 18:40，`main` 源码 `bb0146e` + 本轮改动，开发版 `UnrealEditor.exe -game` 1440×900，默认 High）**：
  - **改动（5 个源文件 + 文档/截图）**：`ShanhaiCareer.cpp`（`Contracts()` 末尾追加 `hw_med`/`city_night` + 限时 + 货类；`bCity` 识别两者）；`ShanhaiGameMode.h`（`Ui.GarageScroll/GarageNeedLv/TimeLimit/TimeBonus`、成员 `GarageScroll`、`bPrevSeven/bPrevEight`）；`ShanhaiGameMode.cpp`（`Seven/Eight` 边沿、车库/地图 `1–8`、可视行点击映射 `FirstRow+r`、Shift 点击用可视行、`ContractRows` 第 7 字段 MinLevel + 动态锁定文案、6 行窗口跟随、地图 hover 8、HUD 标题/hint、`Ui.TimeLimit/TimeBonus`、结算副标写入新合同名、超时注脚按 `TimeLimit>0` 通用化；AutoName 加 `lines`）；`ShanhaiUI.h/.cpp`（`MapPill[8]` + 两枚新胶囊/图例/`全路网 5 线 N 单`/底栏 `1–8`；合同板 6 行视窗 + 「显示 a–b / 共 N 份 · W / S 滚动」+ 滚动条 + 动态「需 Lv.N」/「等级不足 · 需 Lv.N」+ 底栏 `1–8`；HUD 限时胶囊；结算注脚两行折行；引导文案「8 份合同」）；`ShanhaiAuto.cpp`（`lines` 9 步脚本）。`ApplyRun`/存档格式/既有 0–5 合同与脚本索引未改。
  - **`lines` 自检（`artifacts/ue/run_lines.log`，9 张 `ue-ln-00…08` → `docs/screenshots/75–83-*.png`；原 Lv6 档起、跑完还原；0 Fatal/Assertion/Ensure/Save failed）**：`hw_med` `reward=4224 base=2900 clean=650 garage=284 weather=0 time=360 eco=120 streak=200 drivers=780 xpGain=228 lv=6 to 7 ach=8 of 8 cargo=85 cargoGrade=1 cargoPenalty=290 cargoOver=5.0`（用时 10 s ≤ 80 s → 时效 +360 命中；自动巡航越 58 km/h 温控线 5.0 s → 医送 85% 轻损扣 10% 基础 = 290；评级 A 微损抵达；money 210,680 → 215,684）；`city_night`（内存夜晚 weather=3）`reward=4314 base=2600 clean=580 garage=254 weather=260 time=300 eco=120 streak=200 drivers=780 xpGain=198 lv=7 to 7 ach=8 of 8 cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`（用时 11 s ≤ 85 s → 时效 +300；夜晚风险溢价 +260；S 丝滑抵达；money → 220,778）。
  - **回归重拍（每项先还原原 Lv6 档；`onboard`/`cargo` 先清档从全新档起；跑完从 `artifacts/ue/orig-save` 还原并校验 `shanhai_career.json` SHA-256 `72ABABD9…`；日志 `artifacts/ue/run22_*.log`；全部 0 Fatal/Assertion/Ensure、0 `Save failed`，日志仅 UE 启动自带的 3 行 `UE::UnifiedErrorTest` 自检输出）**：`garage` 14 张 60 s（settle `3386`×2、`Company brand -> 松绿 (2)`、`Company -> 海港急送`、8 胶囊 `ue-map-01-routes.png`→43）；`weather` 6 张 43 s；`coast` 6 张 47 s（`reward=2804 base=1900 clean=400 garage=184 eco=120 streak=200 drivers=780 cargo=100`）；`city` 11 张 61 s（`reward=3236`）；`highway` 6 张 52 s（`reward=3386`）；`shots` 8 张 50 s（`reward=2588`）；`onboard` 2 张 31 s（全新档，引导卡「8 份合同」）；`cargo` 9 张 68 s（`2260/3060/1975/2092`、`cargo=100/94/40/87`、`grade=0/0/2/1`、`penalty=0/0/525/168`、`cargoOver=0.0/0.0/0.0/4.2`）。既有 settle 金额全部不变。
  - **截图同步**：`docs/screenshots/` 75 → **84 张**：新增 `75-board-hwmed`、`76-hwmed-chase`、`77-hwmed-overspeed`、`78-hwmed-result`、`79-board-citynight`、`80-citynight-gate`、`81-citynight-street`、`82-citynight-result`、`83-route-map-8`；重拍 01–08、17–22、23–30、27b、31–36、37–42、43、44–54、55–63、66–67；`09–16`（运河历史图）与 `71–74`（traffic 自检图，未重拍——`71/72` 高速镜头若重跑会多出限时 HUD 胶囊）保留。已抽看：`ue-ln-00…08` 全部 9 张、`23-garage-hub`、`66-onboarding`、`78/82`（注脚两行折行入卡）。
  - **文档/遗留**：README（操作表/车库/地图/新章节 + 9 图/工程结构 84 张/验收记录/已知问题）、ROADMAP（§4 M2.4→v3 + 新增 M3.2b、§6 本条、§7 更新）。**未重打包**（`package.ps1` 由 lead 统一执行；现 Dev/Shipping 包为 `e100d49` 前源码，不含 M3.2b）。`64-cruise-hud.png` 为历史图（`cruise` 自检本身不截图）。用户 18:20 新指示：下一轮资源转向视觉体验/真实资产（扫描件/真实资产拼接房屋、路人车、房屋细节）。
- **M3.1 AI 车流行为升级 + `traffic` 自检 + 全量回归重拍（2026-12-21 16:40，`main` 源码 + 本次改动，开发版 `UnrealEditor.exe -game` 1440×900，默认 High）**：
  - **改动（4 个源文件）**：`ShanhaiGameMode.h`（`FTrafficCar` 扩 `BaseSpeed/CurSpeed/BaseLat/CurLat/TargetSpeed/LatTarget/bYield/bEvade`；`bAutoTrafficTest/AutoTrafficLane/AutoTrafficSpeed` + 自检统计字段）；`ShanhaiTruck.cpp`（`BuildTraffic` 记录 Base 值/初始化 Cur、`bAutoTrafficTest` 时打 `spawn` 行；`UpdateTraffic` 重写为「目标计算（对向避让 / 让行链 / 跟驰 / 后车跟随）→ 限幅积分 → 纵向硬约束 → 回绕 → 横向 `FInterpTo` → 统计/事件日志」）；`ShanhaiAuto.cpp`（lane assist 仅在 `bAutoTrafficTest` 时用 `AutoTrafficLane/AutoTrafficSpeed`；新增 `-ShanhaiScript=traffic` 四阶段分支）；`ShanhaiGameMode.cpp`（AutoName 链加 `traffic`）。
  - **构建**：`Build.bat ShanhaiEditor Win64 Development` 成功（增量 5 s，`artifacts/ue/traffic-build.log`）。
  - **`traffic` 自检（`artifacts/ue/run_traffic.log`，72.4 s，0 Fatal/Assertion/Ensure，不写存档）**：`highway-chase` ticks=1510 `minGapPlayer=26.84 minLatPlayer=8.18 overlapsPlayer=0 minGapCarCar=27.60 overlapsCarCar=0 minGapOncoming=0.01 overlapsOncoming=0 yields=2 evades=0 maxYieldLat=0.46`；`highway-oncoming` ticks=1293 `minGapPlayer=29.98 minLatPlayer=3.00 overlapsPlayer=0 minGapCarCar=999.00 overlapsCarCar=0 minGapOncoming=5.05 overlapsOncoming=0 yields=0 evades=6 maxEvadeOffset=3.75`；`mountain-chase` ticks=1198 `minGapPlayer=25.94 minLatPlayer=3.16 overlapsPlayer=0 minGapCarCar=29.34 overlapsCarCar=0 yields=2 evades=0 maxYieldLat=0.53`；`mountain-oncoming` ticks=913 `minGapPlayer=30.31 minLatPlayer=3.06 overlapsPlayer=0 yields=0 evades=4 maxEvadeOffset=2.95`；**ALL** `ticks=4914 minGapPlayer=25.94 minLatPlayer=3.00 overlapsPlayer=0 minGapCarCar=27.60 overlapsCarCar=0 minGapOncoming=0.01 overlapsOncoming=0 yields=4 evades=10 verdict=PASS`。事件日志：`yield car=1 s=91.2 gap=30.15 …` / `yield car=3 s=287.5 gap=57.60 …` / `yield car=0 s=84.1 gap=26.00 …` / `yield car=1 s=238.0 gap=56.13 …`；`evade car=6/7/8/9/10/11 …`（高速 6 次）与 `evade car=3/4/5/6 …`（山路 4 次）。
  - **截图自查**：`ue-tf-00-highway-chase.png`（14 s：外慢道 74 km/h，黄车同车道约 27 m 让行、前方红车也在让行链）、`ue-tf-01-highway-oncoming.png`（10.35 s：玩家在对向内侧车道 55 km/h，深蓝对向车已外摆到外侧车道并排通过，右侧同向车正常）、`ue-tf-02-mountain-chase.png`（11 s：山路 62 km/h，红车约 26 m、黄车约 56 m 让行；山路两段内存清空合同故无超速告警）、`ue-tf-03-mountain-oncoming.png`（5.0 s：玩家在对向车道 48 km/h，绿色对向车压左路肩通过，横向净距 3.06 m）——无重叠/悬空/明显穿模。新增 `docs/screenshots/71-traffic-highway-chase.png`、`72-traffic-highway-oncoming.png`、`73-traffic-mountain-chase.png`、`74-traffic-mountain-oncoming.png`（共 **75 张**）。
  - **全量回归重拍（原 Lv6 档起步，跑完还原；`artifacts/ue/tf-*.log`；全部 0 Fatal/Assertion/Ensure/Save failed）**：`shots` 8 张 48.1 s，settle `reward=2588 base=1680 clean=420 garage=168 weather=0 time=0 eco=120 streak=200 drivers=780 cargo=100`；`highway` 6 张 50.9 s，`reward=3386 base=2100 clean=480 garage=206 time=280 eco=120 streak=200 drivers=780 cargo=100`；`garage` 14 张 59.1 s，两次 `reward=3386`（`cargo=100`）；`weather` 6 张 42.1 s；`coast` 6 张 46 s，`reward=2804 base=1900 clean=400 garage=184 eco=120 streak=200 drivers=780 cargo=100`；`city` 11 张 59 s，`reward=3236 base=2200 clean=500 garage=216 eco=120 streak=200 drivers=780 cargo=100`；`cruise` 34.2 s 仅 6 行 `mode=Truck`：13.50 → 14.42/14.43/14.43 → 13.14/12.52，`hits=0`；`cargo`（先清档从全新档 `money=17156 lv=1` 起，`Save fresh career`）9 张 66 s：`reward=2260/3060/1975/2092`、`cargo=100/94/40/87`、`grade=0/0/2/1`、`penalty=0/0/525/168`、`over=0.0/0.0/0.0/4.2`，`Cargo brake: dmg=6.0 integrity=94.0` ×1、`Cargo hit: dmg=20.0 integrity=80.0/60.0/40.0 hits=1/2/3`。**存档**：跑完从 `artifacts/ue/orig-save/` 还原原 Lv6 档，`shanhai_career.json` SHA-256 `72ABABD9F603F827…` 与备份一致（money=210680 / lv=6 / 无 onboarding 字段），`Saved` 无 `.bak/.corrupt/.tmp` 残留。`docs/screenshots/` 按既有 canonical 映射刷新 56 张（01–08、17–22、23–30、27b、31–36、37–42、43、44–54、55–63）+ 新增 71–74；`09–16` 运河历史图未动。抽看 `17/20/38/39/45/46/47/50/03/04` 等新图：车流位置自然，城市夜街（50）可见玩家跟在一辆让行白车后约 9 m，无重叠/穿模。
  - **文档/遗留**：README（车流章节/已知问题/自动脚本口径/验收记录）、ROADMAP（M3.1 `[~]`、§6 本条、§7）。**未重打包**（`package.ps1` 由 lead 统一执行；现 Dev/Shipping 包不含 M3.1 车流行为与 `traffic` 脚本）；`onboard`/`settings` 本轮未重跑（与车流无关，截图 66–70 未刷新）；红绿灯/路权/交通碰撞惩罚/更多车型/刹车灯/车灯未做；城市静态车流与通用 AI 车流两套并存；`traffic` 山路段用内存清空合同避免超速告警。
- **M3.3/M5.2 首次启动引导 + 设置面板（2026-12-21 14:55，`main` 源码 + 本次改动，开发版 `UnrealEditor.exe -game` 1440×900，默认 High）**：
  - **改动**：`ShanhaiCareer.h/.cpp` 新增 `Onboarding`（JSON `onboarding`，默认 0）/ `Quality`（0 High / 1 Medium / 2 Low，默认 0）/ `Volume`（0–100，默认 70），纳入严格校验 + 存档读写/旧档迁移（缺字段 = 未看引导 / 高画质 / 70%，`Version` 仍 2）；`ShanhaiGameMode.h/.cpp`：`DismissOnboarding`/`OpenSettings`/`CloseSettings`/`AdjustSetting`/`SetQualitySetting`/`SetVolumeSetting`、`ReadInput` 设置模态（`W/S`、`A/D`、鼠标行/胶囊/音量条/返回、`Esc`/`O`）+ 首启引导输入接管（`Enter`/`Space`/点按钮/`G`，其余抑制）、`Tick`/`EnterMenu` 安全关闭设置、`RefreshUi` 镜像 `bOnboarding/bShowSettings/SettingsSel/SettingsQuality/SettingsVolumePct` + hover；`BeginPlay` 用 `Career.Quality`（`-ShanhaiQuality=` 优先）与 `Career.Volume` 应用并输出 `Onboarding: will show on menu / already done / suppressed for auto script` 与 `Settings applied: quality=… volume=…`；`CycleMasterVolume`（M）同步写 `Career.Volume`；`ShanhaiUI.h/.cpp`：`FLayout` 新增 `OnboardingBtn/MenuSettings/PauseSettings/SettingsRow[4]/SettingsQualityPill[3]/SettingsVolMinus/SettingsVolPlus/SettingsBack`，菜单右上新增「O · 设置（画质 / 音量）」胶囊（G 按钮下方同列）、暂停卡新增「O · 设置」胶囊、Onboarding 欢迎卡与 Settings 模态卡绘制（OFL 字体/琥珀圆角卡片风格）；`ShanhaiAuto.cpp` 新增 `-ShanhaiScript=onboard` 与 `-ShanhaiScript=settings`（AutoName 链同步加入）。
  - **引导验证（`-ShanhaiScript=onboard`，清空存档从全新档起，31.7 s，0 Fatal/Assertion，`artifacts/ue/m33-onboard.log`）**：`Career loaded … money=17156 lv=1` → `Onboarding: will show on menu (onboarding=0)` → 拍 `ue-ob-00-onboarding.png` → `DismissOnboarding` → `Save backup` + `Save ok`（697 B）→ `Onboarding dismissed -> onboarding=1 (save ok)` → `ue-ob-01-menu.png`；JSON `onboarding: 1, quality: 0, volume: 70`。**截图自查**：欢迎卡 4 步文字完整无溢出/遮挡，中文正常，主按钮琥珀色醒目（`docs/screenshots/66-onboarding.png`、`67-menu-after-onboarding.png`，1440×900）。**旧档 / 再启动**：用原 Lv6 档（无 `onboarding` 字段）非脚本启动 → 日志 `Onboarding: will show on menu (onboarding=0)`，欢迎卡显示在 ¥210,680 的旧档菜单上；此时按 `O` **不打开设置**（日志无 `Settings opened`）；按 `Enter` → `Onboarding dismissed -> onboarding=1 (save ok)`，菜单 + Toast「欢迎加入山海联运 / 按 G 进入车库接单 · 按 O 可随时打开设置（画质 / 音量）」（`artifacts/ue/manual_m33/o1…o2-*.png`），JSON `onboarding:1` 且 Lv6 / ¥210,680 保留；随后还原原档。**自动脚本不回归**：`shots`（8 张，48 s）、`cruise`、`garage`、`cargo` 日志均有 `Onboarding: suppressed for auto script (onboarding=1)`，菜单镜头无引导遮挡；`ue-01-menu.png` 仅多出右上「O · 设置（画质 / 音量）」胶囊（已重拍同步 `docs/screenshots/01–08`）。
  - **设置验证（`-ShanhaiScript=settings`，从默认设置档 onboarding=1 / quality=0 / volume=70 起，34.2 s，0 Fatal/Assertion，`artifacts/ue/m33-settings.log`）**：`Settings opened (state=0) quality=0 volume=70%` → `ue-st-00-menu-settings.png` → `Settings quality -> 2 (Low) saved=1`（`Bench.ApplyPreset(2)` 实时生效，背景阴影明显变平）→ `ue-st-01-quality-low.png` → `Settings volume -> 100% (master=1.00) saved=1` → `ue-st-02-volume-100.png` → `SettingsCheck open=1 sel=1 quality=2 volume=100 master=1.00` → `Settings closed quality=2 volume=100%`；JSON `onboarding: 1, quality: 2, volume: 100`；两次写档均 `Save backup` + `Save ok`。**持久化（非脚本重启，`artifacts/ue/m33-manual-persist.log`）**：`Onboarding: already done (onboarding=1)`、`Settings applied: quality=2 (Low) volume=100% masterVolume=1.00`，菜单无引导、画面为 Low 档；手动按 `O` → `Settings opened (state=0) quality=2 volume=100%`（面板显示 低 / 100% 已持久化，`artifacts/ue/manual_m33/p2-*.png`）；`O` 关闭 → `Settings closed`；再 `O` → `S` 选「主音量」→ `A`×2 → `Settings volume -> 90% … 80%`（面板 80% + Toast「主音量 · 80%」，`manual_m33/p3-*.png`）→ `Esc` 关闭 → `Settings closed quality=2 volume=80%`；JSON `volume: 80`。
  - **回归（每项先还原原 Lv6 档；跑完已还原并校验 `== orig-save`；全部 0 Fatal/Assertion/Ensure、0 `Save failed`）**：`shots` 8 张（48 s，settle `reward=2588 base=1680 clean=420 garage=168 weather=0 time=0 eco=120 streak=200 drivers=780 cargo=100`，与 13:30 后基线一致）；`cruise` 34 s 仅 6 行 `mode=Truck`：13.50 → 14.42 / 14.43 / 14.43 → 松开 13.14 / 12.52；`garage` 14 张、两次 settle `reward=3386`、`Company brand -> 雾青 (2)`、`Company -> 云岭冷链`；`cargo`（干净档）9 张：`reward=2260/3060/1975/2092`、`cargo=100/94/40/87`、`grade=0/0/2/1`、`penalty=0/0/525/168`、`over=0.0/0.0/0.0/4.2`。日志 `artifacts/ue/m33-*.log`。
  - **截图同步**：新增 `docs/screenshots/66-onboarding.png`、`67-menu-after-onboarding.png`、`68-settings-menu.png`、`69-settings-quality-low.png`、`70-settings-volume-100.png`（共 **71 张**：01–70 + 额外 27b，无 23a）；重拍 `01–08` 同步（`01-menu.png`/`08-menu-again.png` 含新增的「O · 设置」胶囊，其余 6 张内容不变）；`09–16` 仍为保留支线历史图。
- **M3.1 车流行为合入后最终重打包 + 双包复验（2026-12-21 16:45，`main` = `d3ae70a`）**：
  - **16:37 Development 重打包**（`package.ps1` 成功 **105 s**）→ 清理运行产物后 **54 文件 / 1,049,788,395 B（1001.2 MB）**（Engine 26 + Shanhai 19 + 根 4 + Licenses 5）；**16:39 Shipping 重打包**（`package.ps1 -Config Shipping -Out artifacts\package_shipping`，**99 s**）→ **39 文件 / 827,867,300 B（789.5 MB）**。两包均源 `d3ae70a`（含 M3.1 车流行为 v1 + 首次启动引导 + 设置面板 + 货损 + OFL 字体 + M5.2 加固 + 山海城 + 去运河化脚本）；包内字体 8 文件、`Licenses/Fonts` 5、`NOTICES.txt` 11,971 B 含 OFL、清单无旧字体。
  - **Dev 包实跑（1440×900，日志 `artifacts/ue/pkg5-*.log`）**：`traffic` **4 张 / 61 s**（`ue-tf-00…03`，`TrafficCheck phase=ALL ticks=4911 minGapPlayer=25.95 minLatPlayer=3.06 overlapsPlayer=0 minGapCarCar=28.39 overlapsCarCar=0 overlapsOncoming=0 yields=4 evades=10 verdict=PASS`）；`onboard` 2 张 / 19 s；`settings` 3 张 / 22 s；删档后 `cargo` 9 张 / 55 s（settle `2260/3060/1975/2092`、`cargo=100/94/40/87`、`penalty=0/0/525/168`、`over=0.0/0.0/0.0/4.2`）；`shots` 8 张 / 37 s（settle `reward=2300 … cargo=100`）；`cruise` 22 s 仅 6 行 `mode=Truck`（13.50→14.03/14.05/14.06→12.79/12.19）。全部 0 Fatal/Assertion/Ensure/Save failed。
  - **Shipping 包实跑（1440×900，无日志）**：`traffic` 4 张 / 62 s、`onboard` 2 张 / 17 s、`settings` 3 张 / 23 s、删档后 `cargo` 9 张 / 53 s、`shots` 8 张 / 35 s（26 张 → `artifacts/ue/shipping-run-shots3/`）；存档 `%LOCALAPPDATA%\Shanhai\Saved\`：`onboarding:1 / quality:0 / volume:70`，cargo+shots 后 `money=28843 lv=2 truckRuns=5`；测试档已清。实跑输出已移出两包（Dev 26 张 → `artifacts/ue/package-run-shots3/`），旧包备份目录已删。
- **引导/设置合入后最终重打包与双包复验（2026-12-21 15:00，`main` = `00bf872`）**：
  - **14:56 Development 重打包**：`package.ps1` 成功 **110 s**；清理运行产物后 **54 文件 / 1001.2 MB**（Engine 26 + Shanhai 19 + 根 4 + Licenses 5；运行一次后 Engine 会生成 `Engine/Saved/Config/Windows/Manifest.ini` 变 55 文件，交付前清掉 `Engine/Saved` 即可）。含 `00bf872`：首次启动引导 + 设置面板 + 货损 + M5.2 加固 + OFL 字体 + 山海城 + 去运河化脚本。**14:59 Shipping 重打包**：`package.ps1 -Config Shipping -Out artifacts\package_shipping` 成功 **96 s** → **39 文件 / 789.5 MB**（Engine 11 + Shanhai 19 + 根 4 + Licenses 5）。两包字体 8 文件、`Licenses/Fonts` 5、`NOTICES.txt` 11,971 B 含 OFL、清单无旧字体。
  - **新 Development 包实跑（1440×900，日志 `artifacts/ue/pkg4-*.log`）**：`onboard` 全新档 **2 张 / 19 s**（`ue-ob-00-onboarding`、`ue-ob-01-menu`；日志 `Onboarding: will show on menu (onboarding=0)` → `Onboarding dismissed -> onboarding=1 (save ok)`，存档 `onboarding:1, quality:0, volume:70, money:17156`）；`settings` **3 张 / 22 s**（`ue-st-00…02`；`Settings quality -> 2 (Low) saved=1`、`Settings volume -> 100% (master=1.00) saved=1`，存档 `quality:2, volume:100`）；删档后 `cargo` 全新档 **9 张 / 55 s**（settle `2260/3060/1975/2092`、`cargo=100/94/40/87`、`penalty=0/0/525/168`、`over=0.0/0.0/0.0/4.2`）；`shots` **8 张 / 37 s**（`ue-01…08`，引导被自动脚本抑制、菜单含「O · 设置」胶囊；settle `reward=2300 … cargo=100`）。全部 0 Fatal/Assertion/Ensure/Save failed。
  - **新 Shipping 包实跑（1440×900，无日志）**：`onboard` 2 张 / 20 s、`settings` 3 张 / 20 s、删档后 `cargo` 9 张 / 53 s、`shots` 8 张 / 35 s；22 张输出存 `artifacts/ue/shipping-run-shots2/`。存档写 `%LOCALAPPDATA%\Shanhai\Saved\`：onboard 后 `onboarding:1, quality:0, volume:70, money:17156` → settings 后 `quality:2, volume:100`；测试档已清。→ 两包与 `00bf872` 对齐，引导/设置在打包版可用。
- **Shipping 候选包产出与实跑（2026-12-21 14:10，`main` = `236175f`）**：
  - **Shipping 构建**：`RunUAT BuildCookRun -clientconfig=Shipping … -archivedirectory=artifacts\package_shipping` 成功，**134 s**；`artifacts/package_shipping/Windows/Shanhai.exe`，清理实跑输出后 **39 文件 / 789.5 MB**（较 Development 1001.2 MB 减重约 212 MB；主体 `Shanhai-Win64-Shipping.exe` 178.7 MB、`Shanhai-Windows.ucas` 492.6 MB + `.pak` 11.1 MB + `.utoc` 0.6 MB + `global.ucas` 3.7 MB；Engine 11 文件 29.4 MB）。已补齐 `Licenses/Fonts` 5 文件、`NOTICES.txt` 含 OFL 全文（11,971 B）、字体 8 文件、清单无旧字体。Shipping 版存档位置为 `%LOCALAPPDATA%\Shanhai\Saved\`（Development 便携包在 `Shanhai/Saved/`）。
  - **Shipping exe 实跑（1440×900；Shipping 关闭日志，`artifacts/ue/ship-shots.log` 为空属正常）**：`shots` **8 张 / 77 s**（`ue-01…08`）；`cargo` **9 张 / 53 s**（`ue-cg-00…08`）；`garage` **14 张 / 47 s**（10 gr + 3 lg + 1 map）；截图存 `artifacts/ue/shipping-run-shots/`（31 张）。抽查 `ue-05-truck-cab.png`：OFL 字体、HUD 三行状态卡、后视镜、货损提示正常。**存档验证**：实跑后 `%LOCALAPPDATA%\Shanhai\Saved\shanhai_career.json` 生成且状态正确（cargo 4 趟 + garage 3 趟 → `truckRuns=7 / highwayRuns=4 / level=2 / money=11309 / garages=2 / drivers=[阿海] / achievements 4 项`，`.bak` 同步生成）——Shipping 下结算/投资/购买/存档闭环正常；测试后已清除该测试档。
  - **复现**：`package.ps1` 新增可选 `-Out` 参数（默认 `artifacts\package`）——开发便携包 `.\package.ps1`（54 文件 / 1001.2 MB），Shipping 候选包 `.\package.ps1 -Config Shipping -Out artifacts\package_shipping`（39 文件 / 789.5 MB，含 OFL 许可块）。**关系**：`artifacts/package/Windows` = Development 便携包（默认交付/调试，已跑 2×1080p bench）；`artifacts/package_shipping/Windows` = Shipping 候选发行包（未再跑 bench；2×1080p 基线取自 Development 包）。两包 exe 文件版本资源仍为 5.9.0（DEF-19）。
- **13:44 去运河化后重打包 + 打包版复验 + 打包版 2×1080p 性能基线（2026-12-21 14:00，`main` = `5803300`）**：
  - **13:44 重打包（lead）**：`package.ps1` 成功，**104 s**（增量）；`artifacts/package/Windows/Shanhai.exe`（源 `96e6f43` 去运河化脚本 + `5803300` 文档，含 OFL 字体 / M5.2 加固 / M3.2 货损 / M4.2 优化 / 山海城）；清理实跑产物后 **54 文件 / 1001.2 MB**（Engine 26 + Shanhai 19 + 根 4 + Licenses 5）；包内 `Content/Fonts` 8 文件（3 OFL TTF + 5 文本）、`Licenses/Fonts` 5、`NOTICES.txt` 含 OFL、UFS/NonUFS 清单无 `msyh/simkai/simhei/YaHei/SimHei/UI/Fonts`。
  - **新包实跑（1440×900，日志 `artifacts/ue/pkg2-*.log`）**：`cargo` 全新档 **9 张 / 58 s**（settle `2260/3060/1975/2092`、`cargo=100/94/40/87`、`grade=0/0/2/1`、`penalty=0/0/525/168`、`over=0.0/0.0/0.0/4.2`）；`shots` **8 张 / 37 s**（`ue-01…ue-08`，纯卡车山路、无运河；settle `reward=2300 … cargo=100`）；`cruise` **22 s** 仅 6 行 `CruiseCheck mode=Truck`：`13.50 → 14.03 / 14.05 / 14.06 m/s（约 50.6 km/h，hits=0）` → 松开 2 s `12.79` / 3 s `12.19`，无 Canal 行；全部 0 Fatal/Assertion/Ensure/Save failed。
  - **打包版 2×1080p 性能基线（`pkg3-bench-1080p.log`，打包 exe `-windowed -ResX=1920 -ResY=1080`，`VIEWPORT res=1920x1080`，highway/city × 高/中/低 × 2 repeats × 25 s = 12 次采样，追尾、无后视镜、默认 High/TAA）**：**6/6 达建议门槛**（High 60/30/40 ms）——highway High 均值 **90.4 fps** / 1% low **81.1** / p99 **12.19 ms**（runs 90.1、90.7）；highway Medium 135.5 / Low 216.0；city High 均值 **136.4 fps** / 1% low **120.0** / p99 **8.15 ms**（runs 136.6、136.2）；city Medium 168.0 / Low 226.0；0 Fatal/Assertion。另附 1440×900 打包版 2×6 组合（`pkg2-bench.log`：highway High 112.5/112.6、city High 126.9/140.7 等）同样全部过门槛。→ 补齐「打包版 bench + 2× 复测」缺口（DEF-10）；开发侧 Editor 1×25 s 基线见 `docs/PERF_BENCH.md` §8.7。实跑输出 `artifacts/`（17 张已移存 `artifacts/ue/package-run-shots/`）与 `Saved/` 已从交付包移除；旧包目录 `package_old_*` 已删除。**已知遗留**：exe 文件版本资源仍为引擎 5.9.0（DEF-19，游戏内版本 0.9.0）；Shipping 包/图标未做（历史记录：首次启动引导与集中设置面板已于 14:55 在源码补上，待下次重打包进包）。
- **打包复验 + 自动脚本去运河化（2026-12-21 13:09 重打包 / 13:30 去运河化复跑，`main`）**：
  - **13:09 重打包（lead）**：`package.ps1` 成功，**170 s**；`artifacts/package/Windows/Shanhai.exe`，合计 **1001.2 MB / 54 文件**；包内字体 **8 文件 = 3 OFL TTF + 5 文本**；`Licenses/Fonts` 5 文件；`NOTICES.txt` 含 OFL 全文；UFS/NonUFS 清单无 `msyh/simkai/simhei/YaHei/SimHei/UI/Fonts`；旧包移至 `artifacts/package_old_0353/`。
  - **13:09 包实跑（1440×900；日志 `artifacts/ue/pkg-*.log`，截图 `artifacts/package/Windows/artifacts/ue/`）**：`cargo` 全新档 9 张 / 57 s（settle `2260/3060/1975/2092`、`cargo=100/94/40/87`、`grade=0/0/2/1`、`penalty=0/0/525/168`、`over=0.0/0.0/0.0/4.2`）；`garage` 14 张（10 gr + 3 lg + 1 map；两次还款/购买日志正常，29603→8969）；`city` 11 张（settle `reward=3196 … cargo=100`）；`cruise` 卡车自检通过（打包 exe 由 `b411b24` 构建、**早于去运河化**：日志仍含旧脚本的 `canal_*` 段；truck 段 `13.50 → 14.19 / 14.21 / 14.22 m/s → 松踏板 12.94 / 12.32`，`hits=0`）。全部 0 Fatal/Assertion/Ensure/Save failed。**该包不含 13:30 之后的去运河化脚本（`shots` 8 张 / `cruise` 仅卡车 / `bench` 6 组合），下次重打包后需复验这 3 个脚本与 `pkg-cruise`。**
  - **去运河化改动（同提交）**：`ShanhaiAuto.cpp`——`shots` 删除 `case 15–30`（运河 8 张）与 `CanalTo` lambda，只留山路卡车 8 张；`cruise` 删除 `canal_engage … canal_released` 与 `StartMode(Canal)`，只输出 `mode=Truck` 6 行；`bench` 任务表 `SceneNames[2] = {highway, city}`、`SceneIdx = (BenchTask / 3) % 2`、`BenchRun = BenchTask / 6 + 1`、`BenchTask >= 6 * BenchRepeats`、去掉 `StartMode(Canal)` 与 Canal 的 STATE 取值；`ShanhaiGameMode.cpp/.h`——`-ShanhaiBenchScene=` 仅 highway|city，显式 `=canal` 打印警告且不匹配任何任务；注释/成员注释同步。
  - **去运河化后实跑（`artifacts/ue/decanal-*.log`）**：`cruise` **36 s**，仅 6 行 `CruiseCheck mode=Truck`：`13.50 → 14.42 / 14.43 / 14.43 m/s（52.0 km/h，hits=0）` → 松开后 2 s `13.14` / 3 s `12.52`，0 Fatal/Assertion，存档 SHA-256 未变；`shots` **48.9 s → 8 张** `ue-01…ue-08`（无 `ue-09…16`、无 `Canal seeks`/`StartMode(Canal)`；settle `reward=2588 base=1680 clean=420 garage=168 weather=0 time=0 eco=120 streak=200 drivers=780 cargo=100`），0 Fatal/Assertion；重拍 01–08 已同步 `docs/screenshots/01–08`，`ue-09…16` 未重拍、旧图留在 `docs/screenshots/` 作「保留支线」历史图（旧 `artifacts/ue/ue-09…16` 已移到 `artifacts/ue/retired-canal/`）。`bench` **193.1 s → 6 组合**（1×25 s，1920×1080，`decanal-bench.log` / `bench-6combo-1080p.csv`）：highway High **91.3 / 79.8 / 12.39 ms**、Medium 138.1、Low 202.2；city High **138.4 / 119.5 / 8.14 ms**、Medium 160.1、Low 201.4；**6/6 达门槛**、0 Fatal/Assertion；`STATE` 全部 `mode=0 Truck`、`state=4 Playing`。抽跑：`garage` 14 张、两次 settle `reward=3386`（`cargo=100`）、`Company brand -> 雾青 (2)`、`Company -> 云岭冷链`；`cargo` 干净档 9 张：`reward=2260/3060/1975/2092`、`cargo=100/94/40/87`、`grade=0/0/2/1`、`penalty=0/0/525/168`、`over=0.0/0.0/0.0/4.2`（`decanal-garage.log` / `decanal-cargo.log`）；全部 0 Fatal/Assertion；跑完已还原原 Lv6 存档（SHA-256 `72ABABD9…`）。
- **M5.1/M5.2 合规 · OFL 1.1 界面字体正式切换（2026-12-21 12:50，`main` 源码 + 本次改动，开发版 `UnrealEditor.exe -game` 1440×900，默认 High）**：
  - **改动**：`ShanhaiUI.cpp` 4 个字体槽位 `msyh.ttc/msyhbd.ttc/simkai.ttf/msyhbd.ttc` → `NotoSansSC-Regular.ttf / NotoSansSC-Bold.ttf / LXGWWenKai-Regular.ttf / NotoSansSC-Bold.ttf`（+ 注释），并把车库底栏长提示行（L387）的 `·` 两侧空格收紧；`run-ue.ps1`、`package.ps1` 字体准备改为「白名单清理旧文件 + 从 `unreal\ThirdParty\Fonts` 复制 8 文件」，`package.ps1` 在 RunUAT 成功后追加 `Licenses/Fonts/` 副本与 `NOTICES.txt` OFL 追加块（`run-ue.ps1` 另补 UTF-8 BOM，避免 Windows PowerShell 5.1 把无 BOM 中文按 ANSI 解码导致解析失败；`package.ps1` 原已有 BOM）；`unreal/Content/Fonts/` 先备份旧 4 字体到 `artifacts/ue/old-fonts-backup/` 再清除，现仅 3 TTF + 5 文本。另发现旧原型 UFont 资产 `unreal/Content/Shanhai/UI/Fonts/{YaHei,YaHeiBold,SimHei}.uasset`（旧包 UFS 清单 6 条、被 AlwaysCook 进 pak；现源码零引用），已备份 `artifacts/ue/old-fonts-backup/Shanhai-UI-Fonts/` 后从本机删除，并在 `run-ue.ps1`/`package.ps1` 加清理守卫（旧目录存在即删，空壳目录实测通过）。**未跑 `package.ps1`**（lead 统一重打包）。
  - **构建**：`Build.bat ShanhaiEditor Win64 Development` 成功（增量 8 s，`artifacts/ue/font-build.log`）。
  - **字体加载证据**：`artifacts/ue/font-*.log` 启动日志均出现 `Freetype font face in memory successfully created … Content/Fonts/NotoSansSC-Bold.ttf / NotoSansSC-Regular.ttf / LXGWWenKai-Regular.ttf`；所有运行 0 Fatal / 0 Assertion / 0 Ensure / 0 `Save failed` / 0 `Could not find Glyph` / 0 `LogSlate` warning（切换前 `m52-shots.log` 有 4 条 `U+2713` 缺字回退，现已消失）。
  - **全量回归（7 脚本 + cockpit + cruise + 真机手动，日志 `artifacts/ue/font-*.log`）**：`shots` 16 张，`reward=2588/1971`（94 s）；`garage` 14 张，两次 settle `reward=3386`（`brand -> 松绿 (2)`、`Company -> 海港急送`，62 s）；`highway` 6 张 `reward=3386`（53 s）；`weather` 6 张（`Weather -> 1`，45 s）；`coast` 6 张 `reward=2804`（48 s）；`city` 11 张 `reward=3236`（62 s）；`cargo` 9 张（先备份并清空存档从干净档起，`Save fresh career … money=17156`）：`reward=2260/3060/1975/2092`、`cargo=100/94/40/87`、`cargoGrade=0/0/2/1`、`cargoPenalty=0/0/525/168`、`cargoOver=0.0/0.0/0.0/4.2`，`Cargo brake: dmg=6.0 integrity=94.0` ×1、`Cargo hit: dmg=20.0 integrity=80.0/60.0/40.0 hits=1/2/3`，9 次写档全部 `Save backup`+`Save ok`（69 s）；`cockpit` 5 张（经 `run-ue.ps1 -ExtraArgs '-ShanhaiScript=cockpit'` 实跑，验证改后 `run-ue.ps1` 端到端，41 s）；`cruise` 自检（经 `run-ue.ps1` 实跑，`mode=Truck 14.42/14.43/14.43 m/s（52.0 km/h）`、松开 2 s `13.14`/3 s `12.52`；`mode=Canal 5.40×3（19.4 km/h）`、松开 2 s `4.00`/3 s `3.43`，全部 `hits=0`，53 s，存档 SHA-256 未变）。7 脚本全部 `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0` 尾字段与既有金额逐项一致、0 Fatal/Assertion。`cargo` 跑完已从 `artifacts/ue/orig-save/` 还原原 Lv.6 存档（`shanhai_career.json` SHA-256 `72ABABD9…`、`shanhai_save.txt` `3423884D…`，与 12:24 切换前一致；清掉 cargo 产生的 `.bak`）。
  - **逐屏验收（66 张全部看过 + 重点放大）**：主菜单 Hero/副标/双模式卡/底栏、车库 6 行合同板 + 投资卡 + 锁态/购买 Toast + Ledger 成就与经营（含品牌/改名）+ 航线图 6 节点、公路/高速/海岸/城市/运河 HUD（顶部标题/副标/进度/速度弧/档位/三行状态卡/按键卡）、货损 HUD（CargoAlert pill、剐蹭 Toast、`−3.0%/秒`、`→ 40%`、`急件重损`/`轻损`）、5 种结算页（S/A/B 评级、5 行明细、`− 525 货损`/`− 168 货损`、逐项金额拆解）、第一人称/环视/F4 驾驶座调节面板、暂停页：**无缺字/豆腐块、无溢出/裁切、按钮胶囊内文字居中、Bold 与 Numeric 同基线、无标题压副标**。唯一修改：车库底栏 L387 收紧 `·`（实测旧/新字体该行实际渲染约 860/900+px，居中后终点距右沿仍有余量；收紧后约 830px，更安全且观感不挤）；实际渲染宽度比 `FONT_PLAN` §3.6 的离线预测约大 1.3 倍，故“越 1408 安全线”未在实机发生，其余“贴右行”均无需处理；**未做任何 Y 偏移/字重替换**（霞鹜 Regular 的 Hero/标题/暂停高度与字重观感正常）。
  - **新字体真机手动截图（Cua 窗口定向键鼠，新字体）**：`64-cruise-hud.png`：`run-ue.ps1` 启动 → 按 `1` → 按住 `W` 5 s → 松 `W` 按 `F`：日志 `Cruise ON mode=Truck speed=14.61 minSpeed=4.00`，HUD「自动巡航」徽标 + 52 km/h + Toast；`65-pause.png`：重新启动 → 按 `1` → 2.6 s 后按 `Esc`：干净暂停页（0 km/h、车况/鲜货 100%，无剐蹭 Toast）。两张从 1442×932 窗口截图裁去标题栏/边框为 1440×900；原始与裁切版在 `artifacts/ue/manual_new/`，日志 `font-manual.log` / `font-manual-pause.log`。
  - **截图同步**：`docs/screenshots/` 现 **66 张 PNG**（编号 01–65 + 额外 27b，无 23a；全部 1440×900 经 Pillow 校验）：01–63 共 64 张按任务映射由本轮 `artifacts/ue/ue-*.png` 覆盖重拍，全部内容哈希与切换前旧图不同；新增 `64-cruise-hud.png`、`65-pause.png`。旧字体 64 张完整备份在 `artifacts/ue/old-font-screenshots-backup/`（被 `.gitignore` 忽略，供对比）。
  - **脚本自查（`package.ps1` 未运行）**：`run-ue.ps1`、`package.ps1` 经 PowerShell AST 解析 0 错误；`package.ps1` 字体准备块独立执行 OK（`Content/Fonts` 保持 8 文件、旧字体不再生成）；UAT 后许可块在隔离临时目录模拟实测 OK（`Licenses/Fonts/` 5 文件、`NOTICES.txt` 保留模拟的 FreeType 声明并追加 OFL 全文、`SIL OPEN FONT LICENSE` 出现 3 次）。（当时尚未重打包；随后 13:09 与 13:44 两次重打包已解决，见上「实机验收记录」与下节「打包」。）

- **M5.2 发布加固（2026-12-21 12:20，`main` 源码 + 本次改动，开发版 `UnrealEditor.exe -game` 1440×900，默认 High）**：
  - **巡航自检 `-ShanhaiScript=cruise`**（约 53–57 s，0 Fatal/Assertion，不写存档）：`CruiseCheck mode=Truck`：`13.50 → 14.42 / 14.43 / 14.43 m/s（52.0 km/h）`（4 / 5.5 / 7 s，`hits=0`）→ 松开后 2 s `13.14`、3 s `12.52`；`mode=Canal`：`0 → 5.40 / 5.40 / 5.40 m/s（19.4 km/h）`（7 / 8.5 / 10 s，`hits=0`）→ 松开后 2 s `4.00–4.01`、3 s `3.44`（**历史：该次含运河段**；2026-12-21 13:30 去运河化后 `cruise` 已删除运河段、只输出 `mode=Truck` 6 行，见上「打包复验 + 自动脚本去运河化」）。
  - **真机键鼠手动验证**（非脚本启动：`artifacts/ue/m52-manual.log` + 截图 `artifacts/ue/manual/m1–m8-*.png`）：按 `1` 山路起步 → 按住 `W` 约 5 s 提速 → 松开后按 `F`：日志 `[Shanhai] Cruise ON mode=Truck speed=14.46 minSpeed=4.00`，HUD 速度表上方出现「自动巡航」徽标、速度 52 km/h（`m3-cruise-on-52kmh.png`）；再按 `W` 给油 → 徽标消失（踏板取消巡航；本次未打方向，山路弯道随后蹭护栏触发既有 8 次 `Cargo hit` 与「鲜货重损」告警，属未转向的驾驶结果，非缺陷；HUD 告警 pill / 状态条如常显示）。鼠标悬停右上「C · 视角」→ 按钮变琥珀高亮（`m4-view-btn-hover.png`）；点击 → 日志 `[Shanhai] HUD click: view button -> CycleView`，视角切到「第三人称 · 侧后近景」（`m5-after-view-click.png`）；点击「Ⅱ」→ `HUD click: pause button -> TogglePause`，进入暂停页（`m6-after-pause-click.png`）；点击「继续旅程」→ 恢复驾驶、计时继续（`m7-after-resume.png`）。
  - **存档异常实跑**（真实启动、非脚本；证据 `artifacts/ue/probe-{A,A2,B,C}.log`、`artifacts/ue/save-tests/`、`m52-saveprobes-summary.txt`；跑前备份原档、跑完已还原并校验 SHA-256）：① 主档写坏 `{bad` + 有效 `.bak`（原 Lv6 ¥210,680）→ `Save corrupt … (not valid JSON); original preserved -> …corrupt (ok)` → `Save recovered from backup … (ok)` → `Career loaded … money=210680 lv=6`，主档字节与 `.bak` 一致、`.corrupt` 保留 `{bad`；实机主菜单截图（`manual/m8-menu-recovery-toast.png`）显示 Toast「存档异常，已从备份恢复 / 主存档损坏 · 已自动还原 shanhai_career.json.bak 备份 · 进度未丢失」+ 营运资金 ¥210,680。② 主档为合法 JSON 但 `"money": -5` → `Save corrupt … (illegal or missing field: money)` → 同样从 `.bak` 恢复并载入 ¥210,680 / Lv.6。③ 主档 `{bad` 且 `.bak` 也写坏、保留旧档 txt → `Save backup unusable … : not valid JSON` → `Save corrupt and no usable backup; falling back to defaults/legacy` → 按旧档迁移 `money=214846 truckRuns=78 canalRuns=15 write=ok`（载入 Lv.1；损坏旧档不被轮转进 `.bak`）。④ 删除全部存档（含旧档 txt）→ `Save fresh career from defaults/legacy (no save yet): money=17156 truckRuns=0 canalRuns=0 write=ok`，载入新档 Lv.1 ¥17,156、1 车 1 库 0 司机。正常读/写档：`highway` 首跑 `Save backup: …json -> …json.bak`（与原始档 SHA-256 一致）+ `Save ok`；`cargo` 干净档 9 次写档全部 `Save backup` + `Save ok`，全程无 `Save failed`。
  - **回归（每次先还原原 Lv6 存档，跑完已还原；全部 0 Fatal/Assertion、0 `Save failed`）**：`cargo`（干净档，9 张 `ue-cg-00…08`）4 条 settle 与 `DESIGN_M3_CARGO.md` §7.3 逐项一致：`reward=2260/3060/1975/2092`、`cargo=100/94/40/87`、`cargoGrade=0/0/2/1`、`cargoPenalty=0/0/525/168`、`cargoOver=0.0/0.0/0.0/4.2`；事件 `Cargo brake: dmg=6.0 integrity=94.0` ×1、`Cargo hit: dmg=20.0 integrity=80.0/60.0/40.0 hits=1/2/3`；`garage` 14 张、两次 settle `reward=3386`（`cargo=100`）、`Company brand -> 雾青 (2)`、`Company -> 云岭冷链`；`city` 11 张 `reward=3236`；`coast` 6 张 `reward=2804`；`highway` 6 张 `reward=3386`；`shots` 16 张 `reward=2588/1971`；全部 `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`。另用 Lv6 原档（动力 Lv.3、2 车库、3 司机）试跑 `cargo` 也通过（`cargo=100/94/40/87`；因动力升级更快达到 58 km/h，超速档为 `cargo=77 cargoOver=7.8`，仍是轻损 A / 扣 168 —— 设计文档的 87/4.2 是干净档口径）。日志 `artifacts/ue/m52-{highway,cargo,cargo-clean,garage,city,coast,shots,manual}.log`；本轮重拍的 `ue-01…16`、`ue-cg-*`、`ue-hw-*`、`ue-gr-*/ue-lg-*/ue-map-*`、`ue-ct-*`、`ue-co-*` 已在 `artifacts/ue/`（1440×900、默认 High）；`docs/screenshots/` 对应编号留给发布物料统一同步（本轮未改 `docs/screenshots/`）。
- **M3.2 货物完好度（2026-12-21 11:50，`main` 源码，开发版 `UnrealEditor.exe -game` 1440×900；先备份 `Saved` 原档、清档跑 `cargo` 后已还原）**：`-ShanhaiScript=cargo` **9 张**（`ue-cg-00…08` → `docs/screenshots/55–63-cargo-*.png`）；4 条 settle 与设计逐项一致：`reward=2260/3060/1975/2092`、`cargo=100/94/40/87`、`cargoGrade=0/0/2/1`、`cargoPenalty=0/0/525/168`、`cargoOver=0.0/0.0/0.0/4.2`；事件 `Cargo brake: dmg=6.0 integrity=94.0` ×1、`Cargo hit: dmg=20.0 integrity=80.0/60.0/40.0 hits=1/2/3`；页面 S 丝滑抵达 ¥2,260 / S 丝滑抵达（94% 完好）¥3,060 / B 货损抵达 ¥1,975（`− 525 货损`）/ A 微损抵达 ¥2,092（`− 168 货损`）。**同存档副本回归**（改前基线 `artifacts/ue/base-garage.log`、`base-city.log`）：`garage` 14 张、`reward=3386` ×2 与改前逐字段一致；`city` 11 张、`reward=3236` 一致；`highway` 6 张 `reward=3386`；`coast` 6 张 `reward=2804`；`shots` 16 张 `reward=2588/1971`（与 11:12 回归值一致）；`weather` 6 张；全部 `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`、无 `Cargo` 事件、截图数不变、0 Fatal/Assertion。日志：`artifacts/ue/{cargo,reg-cargo-*,base-*}.log`。
- **M2.3 山海城（2026-12-21 10:12，`main` 源码，开发版 `UnrealEditor.exe -game` 1440×900）**：`-ShanhaiScript=city` **11 张全部产出**（`ue-ct-00…10` → `docs/screenshots/44–54-city-*.png`），日志无 Fatal/Assertion（仅两条既有 `LogEnhancedInput` Null player input）；建城日志 `[Shanhai] City district built: route=924.7 m dropS=880.7 | verts paint=251648 glow=58012 signs=588 road=2880 conc=15720 water=922 | lights=49 trees=77`；结算 `reward=3236 base=2200 clean=500 garage=216 weather=0 time=0 eco=120 streak=200 drivers=780 xpGain=198 lv=6 to 6 ach=8 of 8`。同一构建回归：`-ShanhaiScript=garage` 14 张（用 Lv.1 / ¥30,000 / 1 车 1 库 0 司机的测试档：6 行合同板、`hw_night` 锁定 Toast、购买 动力 3200 + 第二车库 15000 + 司机 6000、结算 `reward=3020 → 3266 (garage=206 drivers=260)`、资金 30000→33020→8820→12346、成就 3/8、品牌 `Company brand -> 雾青 (1)` / `Company -> 云岭冷链`、`ue-map-01-routes.png` 6 节点 + P2 徽标 + 夜路建材「Lv.2 · 未解锁」）；`-ShanhaiScript=coast` 6 张（`reward=2804 base=1900 clean=400 garage=184 eco=120 streak=200 drivers=780 xpGain=199`，重拍 `37–42-coast-*.png`）。回归后已恢复原 Lv.6 存档；本轮 `garage`/`coast` 截图与 `23–30`、`43` 已同步到 `docs/screenshots/`。
- **完整自动流程（历史：2026-12-20 版含两章；2026-12-21 13:30 去运河化后 `shots` 只跑卡车山路 8 张，运河段已从脚本删除）**（`.\run-ue.ps1 -Shots`，2026-12-20 23:50 最终版，含 ETS2 式第一人称与 toast 计时修复）：`ue-01`…`ue-16` 共 16 张 1440×900 实机截图（保存在 `artifacts/ue/`，并精选复制到 `docs/screenshots/`），两章均跑通菜单 → 驾驶 → 视角切换 → 靠台/靠泊 → 结算 → 返回菜单 → 另一章 → 退出。
- DDC 已缓存时从启动到完成全部 16 张截图约 **1–1.5 分钟**（历史含运河；去运河化后卡车 8 张实测约 **49 秒**，4 核 i3 / RTX 3050 Laptop；不含首次着色器编译）。首次加载新材质时会显示引擎 “Preparing Shaders”，需数分钟编译并缓存到 `unreal/DerivedDataCache`（已在 `.gitignore` 中；不随仓库分发）。
- **打包版也已实机验证（历史）**：独立 `Shanhai.exe` 以 `-ShanhaiScript=shots` 跑完两章全部 16 张截图（输出在打包目录 `artifacts/ue/`），字体、HISM 植被材质、建筑/桥/车/船均正常；2026-12-21 重打包后再次跑通（第一人称已为 ETS2 式座舱机位，通济桥/虹桥提示稳定显示）；**最新 13:44 重打包与 `pkg2-*`/`pkg3-*` 复验见上「实机验收记录」与下节「打包」**。
- 2026-12-21 凌晨（驾驶室扩展 + 音效 + 车流 + 山海高速）：`-ShanhaiScript=shots` 16 张（山路已含 AI 车流、第一人称含实时后视镜/F4/右键环视）、`-ShanhaiScript=highway` 6 张（`ue-hw-01…06`，已复制为 `docs/screenshots/17–22-highway-*.png`）、开发自检 `-ShanhaiScript=cockpit` 5 张（镜/环视/F4/宽 FOV）；打包 exe 复验见下节。
- 自动演示中卡车用简单循线控制器（`ShanhaiAuto.cpp`，`UnwindRadians` 处理 ±π 航向翻转）真实驾驶约 10 秒后瞬移到靠台位拍摄靠台/结算镜头；运河段为拍摄三桥分别瞬移到各桥前再行驶过桥（过桥打点、靠泊判定由真实物理条件触发），因此截图中的里程/用时是镜头脚本时间，不是“全程连续驾驶 1.5 km”。**（历史：运河段脚本与 `CanalTo` 已于 2026-12-21 13:30 删除；`shots` 现仅卡车山路 8 张。）**

### 迭代中修掉的主要问题（留档）
1. **Slate 圆角面板全白**：`FSlateRoundedBoxBrush` 的填充色在 UE 5.9 的 ElementBatcher 中取的是 `MakeBox` 的 `InTint`，不是 brush 自身 Tint；改为把设计色作为 `MakeBox` 的 tint 后，菜单/卡片/结算恢复深色磨砂质感。
2. **卡车循线在 S≈104 m 处冲护栏**：路线 `FrameAt` 的 `atan2(-Tx,Ty)` 在航向经过 ±π 时跳变，`desired - Truck.Yaw` 变成 ±2π 导致满舵右打；改用 `FMath::UnwindRadians` 后 0 剐蹭、横向误差 <0.1 m。
3. **菜单没车**：`EnterMenu` 重建后只设了模拟坐标，未调用 `UpdateTruckVisuals(0)`，网格留在世界原点；补调用后英雄机位生效。
4. **导入材质回退灰格/植被变灰**：glTF 导入的静态网格默认带 Nanite 而材质缺 Nanite usage flag；植被 HISM 材质缺 `InstancedStaticMeshes` flag（父级在引擎 `/InterchangeAssets/gltf/M_Default`、`M_ClearCoat`）。处理：`fix_imports.py` 关闭全部导入网格 Nanite + `fix_interchange_materials.py` 给两个基础材质加 HISM flag。
5. **画面惨白/过曝**：雾密度 0.02 过大 + 自动曝光上限过低；调为 0.0036 / 合适 EV 范围、增加暖光与天空光后恢复层次。
6. **建筑示例缺瓦面**：`architecture-kit` 终检发现 `roof_patch` 漏乘基准矩阵，修复后重导 7 个示例；UE 侧用 `reimport_arch_ex.py` 重导 + `fix_imports.py` 关闭 Nanite。
7. **运河“高位全景”相机穿进烟雨廊桥石墩**：原机位在船右前方 9.5 m，恰好落进桥墩；改为左后上方（9.8 m 后 / 8.8 m 左 / 6 m 高）回看船尾舱楼与前方桥梁，并顺延首次运河截图等待，避开引擎 “Preparing Mesh Cards” 调试叠字。
8. **Toast 随机消失/半透明**：`FPlatformTime::Seconds()` 约 1.68e7（超过 2^24），`float` 计时被量化成 2 s 步长，提示经常刚出现就判过期；`ToastStart/ToastUntil` 与淡入淡出计算改用 `double` 后，「穿过通济桥 / 穿过虹桥 / 视角 / 结算」等提示稳定显示。
9. **第一人称看不到路、太晃**：原机位坐在座椅靠背上平视正前方，30 cm 外的低顶棚横梁 + 仪表台 + 贴图假画面的电子后视镜把风挡切成一条窄缝；改成 ETS2 式刚体座舱机位（后移至 y=204 cm、俯角约 6.8°、FOV 80），只挂载驾驶相关内饰；取消 47/53 rad/s 的人工眼位抖动与随速度变化的 FOV；车身侧倾/俯仰上限从约 3.2°/2.9° 收敛到 1.3°/1.0°；高速舵角由 0.19 rad 收到 0.095 rad、打舵速率 2.4–4.6/s，避免第一人称下整幅画面跟着小幅修正左右甩动。
10. **`F` 定速巡航按键是「空接」**（DEF-01）：`ReadInput` 只读了 `bInCruise`，全仓没有任何地方把 `Truck.bCruise/Canal.bCruise` 置 true，运河也没有巡航支路；`TickTruck` 原纯 P 控制器还会稳定在 ~13.0 m/s 而非 14 m/s。修复见上「发布加固」：`EdgePressed(F)` → `ToggleCruise()`，补前馈 + 运河对称巡航，并排除巡航自动减速被误判为急刹车损（R13）。
11. **HUD 右上「C · 视角」「Ⅱ」画了却点不了**（DEF-02）：`Playing` 状态不处理点击且光标被隐藏。修复：驾驶中显示光标 + `FLayout.ViewBtn/PauseBtn` 命中 → `CycleView()/TogglePause()` + 悬停高亮；右键环视不受影响。
12. **版本号不一致**（DEF-05）：`DefaultGame.ini` 为 0.2.0 而 CHANGELOG/商店页为 0.9.0；主菜单右下角还以带空格的 `0 . 2 . 0` 硬编码，普通文本检索容易漏。修复：ini 只改数字为 0.9.0（字节/编码/行尾不变），主菜单版本同步 `PROLOGUE BUILD 0.9.0`。
13. **存档损坏即被静默覆盖 / 写入非原子**（DEF-04）：`Save` 直接覆盖主档、无备份；`LoadOrMigrate` 解析失败就按旧档/默认重建并立刻写盘，坏档内容丢失且玩家无感。修复：tmp + 原子替换、`.bak` 轮转（只备份有效旧档）、`.corrupt` 留证、`.bak` 自动恢复、主档/备份皆坏才回退；`Save` 返回 bool + 调用点 Toast；启动恢复/重置提示在主菜单可见。

---

## 打包（独立可执行版）

- **已实际产出并验证 Windows 独立包**：`artifacts\package\Windows\Shanhai.exe`（Win64 Development 便携包，约 1.0 GB / 54 文件：IoStore `Shanhai-Windows.ucas` 492.6 MB + `.pak` 11.1 MB + `.utoc` 0.6 MB + `global.ucas` 3.7 MB + 主程序约 351 MB + 引擎运行库；**当前为 2026-12-21 16:37 重打包版（源 `d3ae70a`），含 M3.1 车流行为 + 首次启动引导 + 设置面板 + OFL 字体/许可 + M5.2 加固 + M3.2 货损 + M4.2 优化 + 山海城 + 去运河化脚本；实测见上「实机验收记录」**）。直接运行 `Shanhai.exe -windowed -ResX=1440 -ResY=900` 即可，不需要安装 UE 或打开编辑器。该目录被 `.gitignore` 忽略（1 GB 不进 git）；在任意机器上可用 `.\package.ps1` 重新生成（需要本机 UE 5.9）。
- 打包命令（`package.ps1` 内部）：

```powershell
RunUAT.bat BuildCookRun -project="<repo>\unreal\Shanhai.uproject" -noP4 -platform=Win64 -clientconfig=Development `
  -build -cook -stage -pak -archive -archivedirectory="<repo>\artifacts\package" -utf8output -unattended -nocompileeditor -skipbuildeditor -nodebuginfo
```

- 本机实测：**首次完整打包 13 分 13 秒**（Build + Cook 3471 个包 + Stage 44.5 s + Archive；4 核 i3，含 SM5+SM6 两套着色器格式）；改代码后**增量打包约 3–6 分钟**（2026-12-20 改运河时 2 分 59 秒；2026-12-21 重链约 350 MB 的 `Shanhai.exe` + 增量 Cook + Stage/Archive 共 5 分 43 秒；加入音效/车流/高速后 01:03 增量打包 2 分 57 秒；加入生涯层/车库/合同/投资后 01:35 重打包 2 分 36 秒）。
- 打包版验证：`artifacts\package\Windows\Shanhai.exe -windowed -ResX=1440 -ResY=900 -ShanhaiScript=shots` 正常启动并跑完菜单/公路/运河全部 16 张 1440×900 截图（约 64 秒，输出到 `artifacts\package\Windows\artifacts\ue\`）；界面中文字体（`Content/Fonts` 经 NonUFS 暂存进包）、HISM 植被材质（`fix_imports` / `fix_interchange_materials` 的结果已烘焙进 cooked 内容）、20 栋建筑/三桥/重卡/货船均正常显示。2026-12-21 00:01 重打包后又实跑了一遍全部 16 张（约 77 秒含启动）。2026-12-21 01:03 再次打包（驾驶室实时后视镜/F4/环视 + 音效 + 车流 + 山海高速，增量 2 分 57 秒），并用打包 exe 实跑 `-ShanhaiScript=highway` 6 张通过（`ue-hw-01…06`）。2026-12-21 01:24 起开发版新增生涯层 + 车库/合同板 + 投资消费：`-ShanhaiScript=garage`（10 张 `ue-gr-01…10`：车库 → 合同 → 结算 → 购买动力/第二车库/司机 → 再跑一单验证 +8% 车库分成与司机被动收入）；`-ShanhaiScript=shots` 重拍 16 张。**01:35 重打包版（2 分 36 秒）实跑 `-ShanhaiScript=garage` 通过**：打包 exe 从新档（迁移 `money=26736/runs=5`）开始，完成购买与高速结算 `reward=2786 (base 2100 + clean 480 + garage 206) + drivers 260`，10 张截图产出、无资源缺失/崩溃。 2026-12-21 01:45 开发版新增 **成就与经营 Ledger（M1.5/M1.6）**：`-ShanhaiScript=garage` 扩为 13 张（`ue-gr-01…10` + `ue-lg-01…03`），验证 7/8 成就进度、司机 3 名 +¥780/趟、品牌切换 `Company brand -> 雾青 (1)` 并持久化；打包版待 M2.1 后重打。 2026-12-21 01:55 重打包（158 秒）后实跑 `-ShanhaiScript=weather` 6 张通过（打包版现已含 **M1.1–M1.6 + M2.1 天气时段**）：正午/阴雨/蓝调月夜/黄昏与车库正午胶囊，日志 `Weather -> 1`、音频 7/7、无缺失资源/崩溃。 2026-12-21 02:14 开发版新增 **M2.2 海岸公路「山海海岸 SH-C1」+ 5 行合同板**：`-ShanhaiScript=coast` 6 张通过（`ue-co-00…05`，结算 `reward=2484 base=1900 clean=400 garage=184 drivers=780`），`garage` 13 张回归通过；重打包后实跑 `-ShanhaiScript=coast` 6 张通过。 02:42 追加：公司改名 `M`（山海联运/云岭冷链/海港急送）与航线图 `1–5` 直接接单；重打包 142 秒后打包 exe 实跑 `garage`（10 gr + 3 lg + 1 map + `Company ->` 日志 + 音频 7/7）通过。
- **2026-12-21 13:09 重打包（lead，OFL 字体 + M5.2 发布加固；170 s）**：`artifacts/package/Windows/Shanhai.exe`；总量 **1001.2 MB / 54 文件**；包内字体 **8 文件 = 3 OFL TTF（NotoSansSC-Regular/Bold、LXGWWenKai-Regular）+ 5 文本**；`Licenses/Fonts` 5 文件；`NOTICES.txt` 含 OFL 全文；UFS/NonUFS 清单无 `msyh/simkai/simhei/YaHei/SimHei/UI/Fonts`（旧字体彻底出包）；旧包已移至 `artifacts/package_old_0353/`。
- **13:09 包实跑（1440×900；日志 `artifacts/ue/pkg-*.log`，截图 `artifacts/package/Windows/artifacts/ue/`）**：`cargo` 从**全新档** 9 张 / 57 s：settle `2260/3060/1975/2092`、`cargo=100/94/40/87`、`grade=0/0/2/1`、`penalty=0/0/525/168`、`over=0.0/0.0/0.0/4.2`；`garage` **14 张**（10 gr + 3 lg + 1 map）两次还款/购买日志正常（29603→8969）；`city` **11 张**（settle `reward=3196 … cargo=100`）；`cruise` 卡车段通过（`13.50 → 14.19 / 14.21 / 14.22 m/s → 松踏板 12.94 / 12.32`，全部 `hits=0`）；全部 0 Fatal/Assertion/Ensure/Save failed。**注意**：该包由 `b411b24` 构建、早于 13:30 去运河化——`pkg-cruise.log` 仍含旧脚本的 `canal_*` 段；新版 `shots` 8 张 / 仅卡车 `cruise` / 6 组合 `bench` 需在**下一次重打包后**用新包复验（本轮未再重打包）。
- **2026-12-21 13:44 去运河化后重打包（lead，增量 104 s；源 `96e6f43` + 文档 `5803300`）**：`artifacts/package/Windows/Shanhai.exe`；清理实跑产物后 **54 文件 / 1001.2 MB**（Engine 26 + Shanhai 19 + 根 4 + Licenses 5）；包内 `Content/Fonts` 8 文件（3 OFL TTF + 5 文本）、`Licenses/Fonts` 5、`NOTICES.txt` 含 OFL、UFS/NonUFS 清单无 `msyh/simkai/simhei/YaHei/SimHei/UI/Fonts`。新包实跑（1440×900，日志 `artifacts/ue/pkg2-*.log`）：`cargo` 全新档 **9 张 / 58 s**（settle `2260/3060/1975/2092`、`cargo=100/94/40/87`、`penalty=0/0/525/168`、`over=0.0/0.0/0.0/4.2`）；`shots` **8 张 / 37 s**（`ue-01…08`，纯卡车山路、无运河；settle `reward=2300 … cargo=100`）；`cruise` **22 s** 仅 6 行 `CruiseCheck mode=Truck`（`13.50 → 14.03 / 14.05 / 14.06 m/s` ≈ 50.6 km/h → 松踏板 `12.79 / 12.19`，无 Canal 行）；全部 0 Fatal/Assertion/Ensure/Save failed。
- **打包版 2×1080p 性能基线（`pkg3-bench-1080p.log`，打包 exe `-windowed -ResX=1920 -ResY=1080`，`VIEWPORT res=1920x1080`，highway/city × 高/中/低 × 2 repeats × 25 s = 12 次采样，追尾、无后视镜、默认 High/TAA）**：**6/6 达建议门槛**（High 60/30/40 ms）——highway High 均值 **90.4 fps** / 1% low **81.1** / p99 **12.19 ms**（runs 90.1、90.7）；highway Medium 135.5 / Low 216.0；city High 均值 **136.4 fps** / 1% low **120.0** / p99 **8.15 ms**（runs 136.6、136.2）；city Medium 168.0 / Low 226.0；0 Fatal/Assertion。另附 1440×900 打包版 2×6 组合（`pkg2-bench.log`）同样全部过门槛。→ 补齐「打包版 bench + 2× 复测」缺口（DEF-10）。实跑输出 `artifacts/`（17 张）与 `Saved/` 已从交付包移除（另存 `artifacts/ue/package-run-shots/`），旧包目录已删。
- 体积说明：Development 便携包 1001.2 MB（含调试运行库与双着色器格式）；**Shipping 候选包 789.5 MB**（39 文件，见上「Shipping 候选包」）。可另行收紧 `DefaultEngine.ini` 的 `-D3D12TargetedShaderFormats`，本次未做。

---

## 已知问题与如实说明

- **音效为程序化合成、尚未人耳试听**：7 个 WAV（引擎/路噪/汽笛/水乡/摇橹/提示/点击）由 `tools/audio/make_audio.py` 合成并经 `import_audio.py` 导入；自动演练环境音频设备未获焦点，仅验证资源全部加载、无报错；听感/响度平衡需真机试听微调。没有音乐/电台。
- **性能基准（M4.1/M4.2，2026-12-21；Editor `-game`、1920×1080、1×25 s、追尾、不含后视镜、非打包版）**：`-ShanhaiScript=bench`（`FShanhaiBench`）已接入；**2026-12-21 13:30 去运河化后默认矩阵 = highway / city × 3 档 = 6 组合**（canal 移出基准与验收；`-ShanhaiBenchScene=canal` 不再匹配任务）。**6 组合复测 6/6 达建议门槛**——High highway **91.3 fps** / 1% low **79.8** / p99 **12.39 ms**、city **138.4** / 119.5 / 8.14（门槛 60/30/40）；Medium highway 138.1 / city 160.1（门槛 90）；Low highway 202.2 / city 201.4（门槛 120）；`skippedLongFrames=0`、0 Fatal/Assertion（`artifacts/ue/decanal-bench.log`、`bench-6combo-1080p.csv`；表见 `PERF_BENCH.md` §8.7）。**历史（含 canal 的 9 组合，11:00，保留可追溯、不纳入当前验收）**：High highway 90.8 / city 138.8 / canal 94.7，Medium 133.5–164.4，Low 165.1–204.0（`PERF_BENCH.md` §8.6）。优化（M4.2）：High 阴影再平衡（4→2 CSM 级联、CSM 2048→1024、DistanceScale 0.85→0.70）+ 小植被/路面/路肩/护栏/隔带/龙门架/车流关影 + HISM 地面植被剔除；**默认启动应用 High 档**，`-ShanhaiQuality=low|medium|high` 可覆盖；主杠杆是 High 的 CSM 级联/分辨率/距离（×2.3）。**旧说「公路篇明显更轻」不成立**（优化前 High 档 highway 最重，HISM 上限 ≈3.18M tris 且全部投影）。回归：`city` 11 张、`shots` 8 张，0 Fatal/Assertion。**正式 2 次均值 + 打包版 bench 复测仍待补**。**M3.2 车辆升级后**：旧版车流关影，新版 12 辆高速/8 辆其它 AI 车 + 城市 39 停车/公交/配送车均开投影（`bCastShadow=true`），**本轮未重跑 bench**（时间盒优先保证车辆替换 + 全量功能回归），High 档 1080p 帧率影响待下一轮 `-ShanhaiScript=bench` 复测；如回退超门槛可只对近处车/停车开影。原始行、A/B、构建耗时、门槛/解析见 [`docs/PERF_BENCH.md`](docs/PERF_BENCH.md) §8；**2026-12-21 20:40 建筑升级后复测（`bld-bench.csv`，1920×1080，6 组合 × 2 repeats）**：highway High 90.6 / 78.2 / 12.22 ms、city High 125.0 / 101.5 / 9.21 ms（High 门槛 60/30/40）、Medium highway 137.9 / city 155.8、Low highway 199.5 / city 194.4，**6/6 达门槛**；city High 均值较 13:30 基线 −9.7%、1% low −15%、p99 +1.07 ms（139 个真实建筑实例 + 34 盏洗墙灯），highway 不变。静态审计与遗留优化见 [`docs/PERF_AUDIT.md`](docs/PERF_AUDIT.md) §0.2/§0.3/§5。
- **建筑/桥/植被细节**：三桥按独立子节点组装（未合并、无 LOD），廊桥/虹桥桥面以下无碰撞；树木按最小离路距离随机散布，未逐棵避让建筑/石阶。
- **AI 车流 / 真实车辆（M3.2 体验升级）已知取舍**：山路/海岸/城市 8 辆、高速 12 辆 AI 车流已换 **21 个 mint.gg CC0 真实 PBR 车辆模型**（每车独立网格 ≈19k tris + 3 张 2048² PBR 贴图，带投影），行为仍是 M3.1 规则（`-ShanhaiScript=traffic`：`overlapsPlayer=0 overlapsCarCar=0 overlapsOncoming=0`、`yields=4 evades=10 verdict=PASS`），**但**：① 仍无红绿灯/路权/交叉口让行（城市 8 辆 AI 车流按规则行驶；39 辆路边停车 + 站台公交 + 月台配送车是 `ShanhaiCity.cpp` 的静态布景，不参与更新）；② 无交通碰撞惩罚/物理（剐蹭仍只对护栏/航道生效），玩家若从侧面主动横切或瞬移到 AI 车所在位置，硬约束只会把 AI 车推开/拉后而不扣分；③ 车辆是静态网格：**无刹车灯/转向灯/自发光车灯**，夜间靠场景路灯/月光；城市公交不再有旧方块车的烘焙暖窗光；④ 车型比例按真实长宽高对各轴做非等比校正（原始模型略偏宽/偏高；公交 10.5×2.5×3.15 m、轿车 4.6×1.8×1.45 m），轮胎接地按 bbox 底 +5 mm，**没有悬挂/转向轮动画**（整车刚体平移 + 绕 Z 旋转）；⑤ 让行是「前车加速跟随玩家 + 路侧偏移至多 0.9 m」，不是变道让超车；⑥ 高速对向让道时内道车切入外侧车道（-6.1）、外道车压到路缘（-8.8），非高速压到路肩（-4.8），属紧急避让而非标准车道行驶；⑦ 后车跟随按 17 m（挂车尾 + 余量），前车让行稳定在约 26 m 跟车距离；硬下限 9.2 / 15.5 m 与车-车 7.2 m 仅在极端加速/瞬移时兜底；⑧ 车辆投影由旧版 `SetCastShadow(false)` 改为 `true`（真实车需接触阴影）；性能影响见下方「性能基准」条（本轮是否重跑 bench 以该条为准）；⑨ `-ShanhaiScript=veh` 展示脚本会 `StartContract` 写档，跑前备份、跑完恢复；⑩ 运河水域仍只有静态乌篷船 GLB。
- **后视镜为虚拟镜 pod**：左右两颗实时 SceneCapture 贴在相机空间（ETS2 也有 Virtual Mirrors 选项），不随右键环视变成车外实体镜面；原内饰两块烘焙静态图已隐藏。
- **高速场景仍复用山路场站/地形**：山海高速与山路共用同一对物流场站与同一地形函数，约 1.4 km；靠台镜头会被雨棚部分遮挡（`ue-hw-05-bay` 构图待优化）。
- **山海城（M2.3 + M3.2 建筑升级）已知取舍**：① **临街 34 地块 65 栋 + 天际线 74 座塔楼已换真实 CC0 PBR 建筑 GLB**（场景内 `City buildings: spawned=139/139`），仍有程序化部分：山海中心大厦（裙楼+58 m 玻璃塔+冠顶）、广场背景楼（`Midrise`，仍有暖窗+「山海超市」）、牌楼、起点中心仓、滨江生鲜/城配月台、广场/亭/码头/候车亭/路灯/树；② 新建筑**无碰撞体**（与旧盒楼一致：建筑不可进入，但广场长椅/花坛/灯柱/树可穿）；③ 楼体为单 mesh 无 LOD（≈19k tris/栋 × 139 实例 ≈ 2.6M tris）；近排临街楼与 H≤70 近景塔楼投影（`bShadow=true`），CBD 核心/路端/远岸不投影；已并入 `City buildings` 统计与 bench（见性能条）；④ **朝向/落位**：模型正脸朝局部 +Y（实测与车辆同约定）→ 右侧 yaw−90°、左侧 +90°；正面 `Fl+0.02`、等比缩放、`W≥26 m` 拆 2 栋 + 0.9 m 巷（窄模型居中 → 相邻楼之间留 0.5–3 m 空隙/草地），**无贴合退界**（不占人行道、不悬空）；⑤ 楼层/开间与程序化暖窗/招牌不随模型真实窗位对齐：暖窗是贴在立面前的 `GlowFace` 面片（`LatAbs−0.06`），个别会落在阳台/墙面非窗位；`ShopSignBoard` 深色底板覆盖底层上方一横带（z 3.44–4.60）；⑥ 转角楼侧墙广告（云岭山泉/山海城春日）用深色板+图集面片贴在角楼上游侧墙，若该楼实际侧墙有凸出阳台/窗会略显叠压；⑦ 山海中心大厦朝广场侧墙（S≈248/256）仍是深色墙（旧瑕疵，`02-street` 机位在 S≈236 时已部分避开）；塔楼 5 个模型轮换 74 座 → 远看有重复；⑧ 城市点光 49 → **83 盏**（+34 暖光洗墙灯，无阴影），bench 结果见「性能基准」条；⑨ 夜间楼体蓝色月光基调偏重、橱窗/散点暖窗为无贴图纯色面片（远看暖、近看是亮块）；无真实窗框/室内/自发光贴图；⑩ 江面仍是无平面反射的 `M_Water`（190 条暖色碎光 + 24 条远岸灯柱倒影 + 近岸暗带薄片补足水感）。
- **M3.4 内容扩充（8 合同 / 8 货类）已知取舍**：① `hw_med` 自动演示会故意超速（21+动力 m/s 巡航目标 > 16 m/s 温控线）→ 约 5 s 后 85% 轻损并扣 290 货损，用来同时展示「时效 +360」与「货损 −290」；人工玩请按 `F` 定速 50 km/h 或控速 ≤57 km/h 保冷（HUD 告警口径写「限 58 km/h」，因 16 m/s 四舍五入为 58；57 km/h 以下不触发）；② 限时 HUD 胶囊对旧的 `hw_express / hw_night` 同样生效（因此 17–22、23–30、55–63 等含高速/限时镜头的 canonical 图已重拍）；`64-cruise-hud.png` 是早期手动巡航截图（`cruise` 自检现已不截图），未含限时胶囊，属历史图；③ 结果页注脚 > ~106 显示宽度时折成两行（含天气/时效/货损/车库/司机的多数结算），短注脚（无车库/司机的 clean 单）保持单行 12 pt；`07-truck-result.png`、`16-canal-result.png` 已随 `shots` 重拍；④ 地图 8 胶囊中「高速医送」「午夜鲜食」为右侧空位列（不在线上绘制额外支线），城市线 2 单共用玫红色；⑤ 新合同 **未重打包**（Dev/Shipping 包仍为 `e100d49` 前源码；`package.ps1` 由 lead 统一执行）；⑥ `onboard` 欢迎卡文案改为「8 份合同」并重拍 66/67；`09–16` 运河历史图未动。
- **QA 回归（2026-12-21 03:32，源码 `291d20d`）**：`shots` 16 张、`highway` 6 张（结算 `reward=3186` 含时效 280/节能 120）、`weather` 6 张、`garage` 14 张、`coast` 6 张全部通过，0 Fatal/Assertion；最新截图已同步 `docs/screenshots/`。
- **M3.2 货损回归（2026-12-21 11:50，源码 `95d0106` + 本轮改动）**：`cargo` 9 张（4 条 settle：cargo 100/94/40/87、penalty 0/0/525/168、reward 2260/3060/1975/2092）全绿；同存档副本回归 `garage` 14（reward=3386，与改前一致）/`city` 11（3236，一致）/`highway` 6（3386）/`coast` 6（2804）/`shots` 16（2588/1971）/`weather` 6，既有金额断言全部不变、tail 均 `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`、0 Fatal/Assertion；详见上「实机验收记录」。
- **货物完好度（M3.2）已知取舍**：v1 是单调单向模型（无回冷/温度曲线/冷机耐久；松油门只停止掉货不回涨）；随机事件（路面颠簸/前车急刹/检查站）与多停靠点未做；**只扣不加**（无正向 CargoBonus）；货损计算沿用 2D 横向碰撞 + 制动减速度/横向加速度判定；`hw_express` 归为易碎，其现有 Cargo 文案仍保留「冷链急件 12.4 t」。`-ShanhaiScript=cargo` 会用干净档写存档（跑前备份/删档，期望值见 [`docs/DESIGN_M3_CARGO.md`](docs/DESIGN_M3_CARGO.md) §7）。
- **M1 生涯/车库闭环基本成形**：菜单 → 车库调度台 → 4 合同市场 → 驾驶/结算 → 投资（动力/油箱/舒适/第二车库/雇司机）→ 成就与经营页（8 成就进度/公司名片/司机名册/品牌色）→ JSON 存档；**尚未**做车辆涂装/车型差异、司机履历，也还没有天气/时段、城市街区、海岸/雪原等新地貌（下一阶段 M2；完整计划见 [`docs/ROADMAP_V2.md`](docs/ROADMAP_V2.md)）。
- **M2.1–M3.2 进展**：天气/时段四套预设（黄昏/正午/阴雨/蓝调月夜）、海岸公路（M2.2）、山海城配（M2.3）、**8 合同 / 8 货类（M3.4 内容扩充：+ 高速医送 `hw_med`、午夜鲜食 `city_night`）、6 行滚动合同板、8 胶囊可点选航线图（M2.4 v3）、限时 HUD 胶囊**、**货物完好度（M3.2：易碎/温控，`docs/DESIGN_M3_CARGO.md`）** 均已上线。**M3.1 车流行为 v1 已上线（2026-12-21 16:40：跟车/让行/对向避让/不穿透 + `traffic` 自检）**；仍待做：雪原/更多城市、雨丝粒子/湿滑反光、真实车灯与路灯光源、多停靠点/随机事件，以及车流的红绿灯/路权/更多车型/刹车灯。
- **打包版已与源码对齐（截至 03:53 版）**：`artifacts/package/Windows/Shanhai.exe` 为 03:53 版（139 秒重打包，对应 `main` 的 `7eb4045`），含 M1.1–M1.6（含第二辆车与公司改名）、M2.1 天气时段、M2.2 海岸+灯塔/渔船、M2.4 航线图与 `1–5` 快捷出发、M3.2 天气溢价 + 限时合同 + 节能奖金 + 连洁奖金与**连洁纪录** + 结算逐项明细。打包 exe 实跑 `-ShanhaiScript=garage`：10+3+1 张、连续结算 `3306 (streak=120, 3/3)` → `3346 (streak=160, 4/4)`、`lv3→4`、音频 7/7、0 Fatal/Assertion。**当前 `main` 已含 M2.3 山海城、M2.4 v2 地图、M4.1/M4.2 与 M3.2 货损，打包仍是 03:53 旧版**——下次重打包后需复验 `cargo`/`city`/`garage`/`coast`。
- **报告数字来自多轮自动演示累积**：自动演示会沿当前 `Saved/shanhai_career.json` 继续累计资金/等级/成就（因此截图里的 ¥69k、Lv.2、43 趟等是本机累计值）；想从初始档开始可删除 `unreal/Saved/shanhai_career.json` 与 `shanhai_save.txt`。
- **碰撞是简化 2D 判定**：车辆/船沿路线投影，横向超出走廊（公路约 ±5.45 m、航道 ±2.7 m）即视为剐蹭/擦岸；建筑、桥、护栏、码头均无物理碰撞体，靠台/靠泊是「区域 + 低速」触发后按 `E` 结算（没有倒车对位物理）。
- **桥梁净空按数据验算**：通济桥拱顶内弧 7.9 m、烟雨廊桥跨中底 ≈7.9 m（墩在 x=±6.6 m）、虹桥桥面底 ≈8.96 m；船水线以上约 6.5 m，自动行走路线保持在航道中间（|Lat|≤2.7 m 时船宽边缘约 5.7 m < 通航净宽），未给桥/船加碰撞体；玩家大幅偏航时仅受航道限制，不保证不与桥墩/桥身视觉相交。
- **画面规格**：关闭 Lumen/VSM/Nanite（见「渲染与性能取舍」），反射只有天空高光+低粗糙度水材质；无平面反射/SSR；远山与部分远景是低细节地形/贴图；植被无风动；桥/建筑/车辆 GLB 未生成 LOD，单栋建筑 43k–107k 三角面，远景与密集镇区在低端硬件上可能偏重。地形与建筑接缝靠平均地面高度摆放，部分台基/前场边缘可能略埋或略悬；树木只有“离路最小距离”和无规则避让，偶有靠建筑过近。
- **字体（已于 2026-12-21 12:50 切换为 OFL 开源字体）**：运行时界面全部为 SIL OFL 1.1 的 Noto Sans SC Regular/Bold + 霞鹜文楷 Regular（`unreal/ThirdParty/Fonts/`），不再依赖本机 Windows 中文字体，`Content/Fonts/` 只有 3 TTF + 5 许可/说明文本。已知取舍：① 离线贴图/招牌脚本（`make_materials.py`、`gen_art_assets.py`、`art_src/make_city_signs.py`）在制作期仍用本机系统字体把文字栅格化进 PNG（不随包分发字体文件）；② Noto 的 `·` 为全角、拉丁/数字略窄，`" · "` 视觉间距更疏朗（底栏长提示已收紧），霞鹜文楷较原楷体笔画略饱满但气质一致；③ 若换非 Windows 机器重建贴图，需另配栅格化字体；④ **打包 exe 尚未重打**：`artifacts/package/Windows` 仍是切换前旧包（旧字体 + 无 OFL 许可、也无 M5.2 最新代码），需 lead 重跑 `package.ps1` 后按 `docs/FONT_PLAN.md` §6.3 校验并冒烟；旧包 UFS 清单还含 6 条 `Shanhai/Content/Shanhai/UI/Fonts/{YaHeiBold,YaHei,SimHei}.{uasset,ufont}`（旧原型 UFont，本机 `Content/Shanhai/UI/Fonts` 已备份删除），重打包后须确认 UFS 清单/pak 中 `UI/Fonts`、`YaHei`、`SimHei` 均为 0 条、`NOTICES.txt` 含 OFL、`Licenses/Fonts` 有 5 文件。
- **新机器依赖一次引擎内容修正**：`/InterchangeAssets/gltf/M_Default` 与 `M_ClearCoat` 的 HISM usage flag 被本机修改过（`fix_interchange_materials.py`）。换机/重装引擎后需重新运行该脚本，否则 HISM 植被（树/草/花）会回退成灰色默认材质（不影响建筑/桥/车/船）。该修改只写在本机引擎安装目录，不在仓库中；打包产物则会带上已修正的烘焙结果。
- **打包**：已产出 Development 便携包（`artifacts/package/Windows`，54 文件 / 1001.2 MB）与 **Shipping 候选发行包**（`artifacts/package_shipping/Windows`，39 文件 / 789.5 MB）；两包均与 `d3ae70a` 对齐并实跑通过 `traffic` 4 / `onboard` 2 / `settings` 3 / `shots` 8 / `cargo` 9（Dev 另过 `cruise`；`garage` 14 与 2×1080p bench 6/6 为 13:44–14:56 包历史验证，Shipping 未跑 bench）；未做安装器/图标/签名/商店发布页；`artifacts/` 不入 git，克隆后需 `.\package.ps1` 自行打包（Shipping：`-Config Shipping -Out artifacts\package_shipping`）。
- **UE 安装与许可**：本会话中已按用户要求安装 UE 5.9.0（Epic Games Launcher 已登录）并代用户接受 EULA；UE 引擎本体和 DDC、编译中间产物均不在仓库内。
- **Web 原型**：`src/` 等仍可 `pnpm dev` 运行，但不再修复其已知问题（第一人称黑块、建模粗糙、船尾穿模），仅作设计参考与对照。
- **资金/存档（M1 生涯层已起步）**：旧档 `unreal/Saved/shanhai_save.txt` 仍兼容；新增 `unreal/Saved/shanhai_career.json`（公司名、资金、XP/等级、车辆/车库/司机、完成合同、8 个成就、里程/洁净/最佳用时等），首次启动自动从旧档迁移；结算按合同目录（`mtn_cold` 山路冷链 1680+420、`hw_express` 高速急件 2100+480、`canal_tea` 水乡茶货 1280+360、`hw_night` 夜路建材 2500+520 预留 Lv.2）计算酬劳/洁净奖励/司机被动收入并写回；结算日志形如 `[Shanhai] Career settle: reward=… base=… clean=… xpGain=… ach=…`。车库/合同/公司界面与消费闭环见 [`docs/ROADMAP_V2.md`](docs/ROADMAP_V2.md) M1.2–M1.6（下一轮继续）。**M5.2 加固后**：主档原子写 + `.bak` 备份 + 损坏自动恢复（见上「发布加固」）；`shanhai_career.json.corrupt` 是最近一次损坏主档的原样留存（可删）；正常读档不会改写任何存档文件。
- **货损与存档**：货物完好度（`CargoIntegrity`）只在 `FTruckSim/FCanalSim` 运行时存在，`CargoPct/CargoGrade/CargoPenalty` 只进结算与日志，**不新增存档字段、`Version` 仍 2**；旧档直接可用。结算日志在既有 `ach=… of …` 后追加 `cargo=%d cargoGrade=%d cargoPenalty=%d cargoOver=%.1f`（`reward=` 为净额），既有前缀可继续 grep。
- **运河 / 船篇（保留支线 · 暂停迭代 · 不纳入自动验收/基准；2026-12-21 用户决定）**：主菜单按 `2` 仍可手动进入，三桥/水乡/枫桥号/运河巡航代码与 `docs/screenshots/09–16` 历史图保留；但**不再迭代**，不再由任何自动脚本覆盖（`shots` 只跑卡车山路 8 张；`cruise` 只测卡车；`bench` 只测 highway/city 6 组合；`-ShanhaiBenchScene=canal` 已不支持）。保留期间不保证运河与新改动同步回归；其性能数据（原 9 组合中的 canal 行）仅作历史参考、不计入验收。合同板/航线图中仍可见「水乡茶货」条目属 UI 数据，可手动接单进入保留支线；自动脚本不会选它。`docs/screenshots/09–16` 为 12:28 旧字体切换后的历史截图，不再随脚本更新。
- **自动脚本口径（2026-12-21 13:30 起；16:40 增 `traffic`；18:xx 增 `lines`；20:40 增 `citytour`、`city` 加 4.2 s 静止暖机）**：`citytour` = M3.2 真实建筑展示 6 张 `ue-ctt-00…05`（约 43 s，`StartContract(`city_run`)` 写档后由调用方从 `orig-save` 还原，不结算：旧街/牌楼内/广场前/滨江/侧后近景/夜街；精选 4 张 → 88–91）；`city` 在 `StartContract` 后先静止 4.2 s 等新 PBR 建筑贴图准备完，再行驶拍 01–02（避免引擎 `Preparing Textures (N)` 叠字）；`lines` = 第 7/8 份新合同 + 滚动合同板 + 8 胶囊地图 9 张 `ue-ln-00…08`（约 50 s，Lv6 档起、跑完还原；`hw_med` 刻意让自动巡航越过 58 km/h 温控线以展示超速告警 + 轻损扣款，`city_night` 内存置夜晚）；`shots` = 卡车山路 8 张 `ue-01…08`（约 49 s）；`cruise` = 仅卡车 6 行 `CruiseCheck mode=Truck`（约 36 s）；`bench` = highway/city × 3 档 = 6 组合（`-ShanhaiBenchRepeats=1` 约 193 s / 6×25 s）；**`traffic` = M3.1 车流行为自检 4 阶段（约 72 s，4 张 `ue-tf-00…03`，不写存档，ALL 行 `verdict=PASS`；M3.2 起车流为真实 CC0 PBR 车辆，行为/种子/统计不变）**；**`veh` = M3.2 车辆展示 4 张 `ue-veh-00…03`（约 36 s，城市：月台冷藏车/站台公交/路边停车列/夜间公交站；沿用 `StartContract` 会写档，须跑前备份、跑完从 `orig-save` 还原）**；其余 `garage / highway / coast / city / cargo / weather / cockpit` 仍为卡车内容、不变（`garage` 合同板/地图会显示水乡茶货条目，但不会自动开船）。`docs/screenshots/01–08` 已随本轮重拍同步；`09–16` 是保留支线历史图，不再更新。
- - **首次启动引导 + 设置面板（M3.3，2026-12-21 14:55）已知取舍**：① 引导只在主菜单显示一次（`onboarding:1` 后不再出现）；没有「重新查看引导」入口（可删档，或把 JSON `onboarding` 改回 0 —— 严格校验只接受 0/1）。② 设置只覆盖 **画质预设 / 主音量** 两项可改值；驾驶座视角与键位为只读说明，`F4` 面板仍只能键盘操作（鼠标点 F4 面板未做）、键位重绑定/鼠标灵敏度未支持，无窗口模式/语言设置。③ 画质三档切换即时生效但**不重建当前场景**（仅 `sg.*` 画质组/阴影/后处理参数变化）；Paused 中切换的 Toast 会被暂停/设置遮罩挡住，面板本身立即显示新值。④ `-ShanhaiQuality=` 命令行覆盖优先于存档且**不写回** `quality`；此后面板仍显示存档值（不带参数的下次启动仍用存档值）。⑤ `M` 键沿用 0/35/70/100% 循环并同步写 `Career.Volume`；设置面板为 10% 步进（结果对齐到 5 的倍数），音量 0% 时点击音静音。⑥ 初始引导/设置截图 66–70 为 1440×900 实拍；`01–08` 因菜单新增「O · 设置」胶囊已重拍（`09–16` 保留为历史图）。⑦ 本轮未重打包：现有 13:44 Development 包与 Shipping 候选包均**不含**引导/设置；旧 exe 读新档会忽略 `onboarding/quality/volume` 字段，新 exe 读旧包存档则视为未看引导 / 高画质 / 70%。
- **M5.2 发布加固的已知取舍 / 未覆盖**：① HUD 右上「视角 / 暂停」按钮（M5.2）与**首次启动引导、设置面板（M3.3，14:55）**已做；**仍未做**：`F4` 驾驶座面板鼠标可点、键位重绑定、鼠标灵敏度设置、画质/音量以外的更多设置项（`-ShanhaiQuality=` 仍可作会话级覆盖）。② 启动的恢复/重置提示在主菜单常驻到离开主菜单（普通 Toasts 仍按秒淡出）；其顶部居中位置在 1440×900 下会临时压住主视觉英文眉题的右半段（仅存档异常时出现，离开菜单后消失）。③「存档写入失败」的 Toast 路径经代码审查 + `Save` 返回 false 的分支覆盖，未在真机人为制造磁盘只读/写满来实拍。④ 主档与 `.bak` 同时损坏时只能回退到旧档 `shanhai_save.txt`（仅资金/趟数/最佳用时；等级与车队重置为 Lv.1 / 1 车 1 库 0 司机 —— 旧档本身不含这些字段）或默认新档；`.corrupt` 只留存最近一次损坏内容（会被下一次损坏覆盖）。⑤ 手动驾驶验证里仅发送 `W`/`F`、未打方向，山路弯道按既有物理蹭护栏 8 次直至货损 0%，这是未转向的正常货损结果、不是新缺陷；巡航稳态 14.4 m/s 为原档动力 Lv.3 的值，无升级约 14.1 m/s，均属「约 50 km/h」。⑥ 本轮未重打包（`package.ps1` 由 lead 统一执行）；打包 exe 仍为旧版，重打包后需复验 `cruise`/`cargo`/`garage`/`city` 与 HUD 点击。

- **发布工程遗留（2026-12-21 14:00）**：exe 文件版本资源仍为引擎 5.9.0（DEF-19；游戏内 `ProjectVersion`/主菜单已 0.9.0）；安装器、图标/启动画面、上架素材（Logo/胶囊图/1080p 精选/预告片）与法务（EULA/隐私/分级）尚未做；**首次启动引导与设置面板（画质三档 / 主音量 / 只读 FOV·键位说明）已于 14:55 完成，并已重打包进 16:37 Development 包 / 16:39 Shipping 候选包（两包 `onboard` 2 张、`settings` 3 张实跑通过；M3.1 车流行为亦已入包）**，F4 面板鼠标可点/键位重绑定仍未做；`docs/RELEASE_CHECKLIST.md` 当前结论为 No-Go（可条件性准备 Coming Soon）。

---

## 许可与来源

- 项目代码（`unreal/Source`、`tools/` 脚本等）为项目原创；仓库为公开可见，未附开源许可证文件（默认保留所有权利）。
- 外部贴图/模型：全部 CC0 1.0——贴图来自 Poly Haven / ambientCG；**车辆模型 21 个 + 建筑模型 24 个来自 mint.gg（模型页声明 CC0 1.0、无需署名；`public/models/vehicles/SOURCES.md`、`public/models/city_assets/SOURCES.md` 登记 slug/URL/用途，原始未改）**；逐项登记在 `assets/external/SOURCES.md`、`docs/ASSET_SOURCES.md` 与各 `MANIFEST.md` / `texture_sources.json`。
- 自建模型/贴图/招牌/UI：项目原创（Blender 脚本与 Pillow 生成）。
- 运行时 UI 字体：**Noto Sans SC**（Regular/Bold，© 2014–2021 Adobe，SIL Open Font License 1.1）与 **霞鹜文楷 LXGW WenKai**（Regular，© 2021–2026 LXGW / © 2020 The Klee Project Authors，SIL OFL 1.1），原样随仓库与安装包分发（不改名、不子集化）；许可全文、来源与 SHA-256 见 `unreal/ThirdParty/Fonts/{OFL.txt,NotoSansSC-OFL.txt,LXGWWenKai-OFL.txt,README.md,SHA256SUMS.txt}` 与 `docs/FONT_PLAN.md`。打包时随附于 `Shanhai/Content/Fonts/`、`Licenses/Fonts/` 与 `NOTICES.txt` 三处（`package.ps1` 已实现，待 lead 重打包）。
- 旧系统字体（微软雅黑、楷体、黑体）版权归 Microsoft/中易等原权利人，本项目不再使用或再分发其字体文件；仅离线贴图制作脚本在本机调用系统字体栅格化位图（成品不含字体文件）。
- Unreal Engine 5.9 © Epic Games，按 Epic Games EULA 使用。
- 旧 Web 原型保留在仓库中作为参考；其中 Three.js 等依赖遵循各自许可证。
