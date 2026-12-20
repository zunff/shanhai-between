# 山海之间 · 上架迭代路线图 v2（对标 Euro Truck Simulator 2）

> 更新：2026-12-21 00:55（Asia/Hong_Kong）· 负责人：主会话 lead · 每 30 分钟由定时任务唤醒检查是否中止并继续。
> 目标：把当前「驾驶 demo」迭代成**可上架的 ETS2 级 PC 游戏**：完整循环、多场景、有成长与成就感、画质/性能达标、可打包发布。

---

## 0. 已定的产品判断（用户 2026-12-21 指示）

- 只做出「好看的道路 + 能开的车」只是 demo；必须补齐 **初始车库、联运公司、多航线串联、经济/购车/雇司机/成就** 等游戏层。
- 场景要覆盖 **不同地貌 / 天气 / 城市 / 时段**，以 ETS2 为参照系（山路、高速、水乡；后续海岸、雪原、城市环线等）。
- 画质、场景、性能都要达到「可以上架」的水平，而不是无限堆 demo 细节。
- 每 30 分钟检查一次是否中止；**不要停在计划或单轮总结上**，每轮至少交付一项可验证进展（代码 + 截图/日志 + 提交推送）。

## 1. 可上架验收标准（Done Definition）

- **内容体量**：≥ 3 个地貌区域、≥ 6 个可接航线（城市/场站节点）、≥ 4 种天气或时段预设（晴/黄昏/雨/夜）、≥ 8 种合同货物；运河水乡作为特色支线保留且质量达标。
- **核心循环**：主菜单 → 车库/公司枢纽 → 合同市场（多合同/多航线）→ 驾驶/航行 → 结算（酬劳、油耗、洁净奖励、成就进度）→ 资金消费（购车/升级/新车库/雇司机/研发）→ 解锁新城市/新线路/新合同。全程有存档。
- **成长与成就**：车库里能看见自己的车与升级；联运公司有名字、品牌色、车队列表、司机与被动收入；成就/统计页可查看里程碑。
- **UI 完整**：主菜单、车库、合同板、地图/线路选择、公司管理、经销商/升级、设置（画质/音量/FOV/键位可选）、暂停、结算——无占位文案、无死路。
- **体验**：有音效（引擎/路噪/汽笛/水乡/摇橹/提示）；驾驶室支持自由环视与 F4 调节；交通车流自然；无穿帮镜头。
- **品质**：RTX 3050 Laptop / 1080p 中高画质 ≥ 50–60 fps；首次启动可接受；打包 exe 可独立运行；界面/中文/字体正常。
- **QA**：自动演示（山路 16 张 + 高速 6 张）全通过且截图入 `docs/screenshots/`；打包版实跑通过；README/路线图/来源记录同步；`git push` 到 `main`；远程 `main` 与本地一致。

## 2. 当前基线（2026-12-21 00:55，commit 见 git log）

**已实现**
- 场景 3 个：① 山路冷链专线 SH-0427（1.4 km，山林，老路）；② 山海高速 SH-EX（约 1.4 km，双向四车道/中央隔离带/门架/路灯，同一对场站之间的高速替代路线，菜单卡车卡片上「3 · 山海高速」或按 3）；③ 运河篇「枫桥号」午后航班（0.66 km，三座古桥，水乡古镇）。
- 重卡第一人称 ETS2 式：刚体座舱机位（无人工头摇晃）、FOV 80、座椅后移、俯仰/侧倾上限收敛、高速转向变沉；F4 面板可调 FOV / 座椅前后/高低/左右 / 视线俯仰 / 水平锁定，设置持久化到 `Saved/shanhai_cockpit.txt`；右键拖动自由环视（松开回正）。
- **实时虚拟后视镜**：两颗 512×384 SceneCapture 实时渲染到相机空间左右两个镜面 pod（可看到挂车侧面与后方车道），随 FOV 自动贴边；原烘焙假电子后视镜不再使用。
- 音效（程序化合成 WAV → UE SoundWave）：引擎、路噪、汽笛、水乡环境、摇橹、结算提示、UI 点击；随速度/油门/模式动态调音量与音高；M 键切音量 0/35/70/100%。
- AI 车流：山路 3 同向 + 5 对向；高速 6 同向（快/慢车道）+ 6 对向；低多边形顶点色车辆（轿车/厢式车，8 色）。仅视觉，无碰撞。
- 已有：自动演示脚本 `-ShanhaiScript=shots`（16 张）与 `highway`（6 张）；开发辅助 `cockpit`；打包脚本 `package.ps1`；`run-ue.ps1` 自动补齐资产/音效/构建。

**仍是 demo 的地方（下一轮起要解决）**
- 没有车库/公司/合同/购车/雇司机/成就/经济循环；菜单只能直接开三张图。
- 没有天气/时段变化（永远是同一个黄昏）；没有城市街区/生活感。
- 交通车流是纯视觉的（会穿车），没有 AI 逻辑/红绿灯/路权。
- 高速服务区/终点靠台镜头被雨棚遮挡（`ue-hw-05-bay` 需重做机位或场站布局）；高速与山路共用同一对物流场站，还没有真正的城市/服务区。
- 运河布景仍是旧版大船；小木船/蜿蜒水巷/连片瓦房改版此前回退，需在美术方案成熟后重做。
- 代码仍高度集中：`ShanhaiGameMode.cpp`（~1500 行）、`ShanhaiTruck.cpp`（~1100 行）、`ShanhaiCanal.cpp`（~1200 行）、`ShanhaiUI.cpp`。缺数据层与场景接口。
- 音效未经过人耳试听（自动环境无声卡焦点；日志显示设备初始化正常、资源全部加载）；需真机试听调音。
- 无设置菜单、无 Shipping 包/图标、无性能基准数据。

## 3. 架构重构方案（先骨架、后内容）

1. **数据驱动层** `unreal/Data/*.json`（随仓库、由 UE 侧或编辑器脚本导入；或直接 `FFileHelper` 读取）：
   - `routes.json`：id、名称、场景类型（Mountain/Expressway/WaterTown/…）、控制点或生成种子、长度、限速、天气/时段预设、归属城市。
   - `cities.json` / `garages.json`：城市、坐标、车库价格、初始/可购、场站与公司关系。
   - `companies.json`：联运公司（玩家公司 + NPC 公司，名称/品牌色/货物类型）。
   - `cargo.json` / `contracts.json`：货物（生鲜/冷链/建材/茶叶/瓷器…）、合同模板（起终点、酬劳、油耗、洁净奖励、时限可选、解锁条件）。
   - `trucks.json`：车型/涂装/动力/油箱/价格/升级项。
   - `achievements.json`：里程/零剐蹭/合同数/公司资产/城市解锁等。
2. **生涯子系统** `ShanhaiCareer.h/.cpp`（UObject 或 WorldSubsystem）：`Money / XP / Level / OwnedTrucks / Garages / CompanyName / HiredDrivers / ActiveContract / CompletedContracts / Achievements / Unlocks / Settings`；统一存档 `Saved/shanhai_career.json`（兼容旧 `shanhai_save.txt` 迁移）。所有消费/奖励/解锁走这里，便于测试。
3. **场景接口** `IShanhaiScene` 或函数表：`BuildWorld/ResetSim/TickSim/UpdateVisuals/UpdateCamera/GetUiCopy`。把 Truck 驾驶模拟抽成 `FGroundVehicleSim`（支持重卡/不同车型），Canal 保留独立 sim。`AShanhaiGameMode` 瘦身为：输入、UI 状态机、场景切换、音频调度、自动演示。
4. **UI 屏幕状态机**：`Menu / GarageHub / ContractBoard / Map / Company / Dealer / Settings / Playing / Paused / Result`，自绘 Slate 继续沿用现有视觉；先做可点击的核心屏（车库、合同板、公司、成就）。
5. **天气/时段系统**：`ApplyWeather(WeatherId, TimeId)` 统一设置 Sun 角度/强度、SkyLight、Fog、PP、曝光、材质参数（湿滑路面用标量参数控制粗糙度/反射），后期加雨粒子与车灯。

## 4. 里程碑与下一项队列（每轮从上往下取第一项未完成）

### M1 · 游戏层骨架（最高优先）
- [x] M1.1 `ShanhaiCareer` 数据模型 + JSON 存档/读档 + 旧档迁移 + 自检（启动/结算日志打印状态；`ShanhaiCareer.h/.cpp`，4 合同目录 + 8 成就 + XP/等级 + 司机被动收入字段；`Saved/shanhai_career.json`）。
- [x] M1.2 车库枢纽屏：`EShanhaiState::Garage` + `EnterGarage()`：英雄重卡背景 + 公司名/资金/Lv/XP 条/车队·车库·司机·成就/经营纪要/当前车辆/本程合同摘要；主菜单新增「G · 进入联运车库 →」（按 `G` 或点击），`Esc` 返回；`RefreshUi` 填充 `Ui.Company*/ContractRows`。注：启动仍先到主菜单（自动演示与旧按键兼容），从菜单一键进车库。
- [x] M1.3 合同市场（基础版）：`Ui.ContractRows` 4 行合同（山路冷链 / 高速急件 / 水乡茶货 / 夜路建材 Lv.2 锁定）；`StartContract(Id)` 加载对应场景并设定 `Career.ActiveContract`；`W/S` 或 `1–4` 选择、`Enter`/点击「接单出发」启程；锁定合同给出提示与禁用态；结算后 `Enter` 回车库，`R` 按当前合同重开，`1/2/3` 直切合同。
- [x] M1.4 经济闭环：车库新增 5 张投资卡（`Z` 动力升级 ¥3,200/5,200/7,800 → 极速与加速 +8%/级（实际改 `MaxFwd`/加速曲线、自动巡航目标也提高）；`X` 油箱扩容 ¥1,800/2,800/4,200 → 油耗 -10%/级；`C` 座舱舒适 ¥2,600/4,200/6,400 → 洁净奖励 +8%/级；`V` 第二车库 ¥15,000 → 云岭山麓车场，所有合同结算 +8% 车库分成并解锁「车队初成」；`B` 雇司机 ¥6,000/名，最多 3 名 → 每趟 +¥260 被动收入）——鼠标点卡片或快捷键均可，资金不足/已满级/已购有 Toast 提示（车库新增 Toast 绘制），购买即存档、扣款、更新成就并写 `[Shanhai] Purchase` 日志；结算日志新增 `garage=` 分成；升级字段持久化到 `shanhai_career.json`（`upPower/upTank/upComfort`）。
- [x] M1.5 成就与统计页：新增 `EShanhaiState::Ledger`「成就与经营」整屏（车库按 `A`/`Tab` 或点成就卡进入，`A`/`Esc`/按钮返回，无需重建场景）：左侧公司名片（名称、箴言、品牌色、营运资金、等级/XP、完成趟数、总里程、洁净/剐蹭、最佳用时、升级进度、合同完成数、公司资产）；右侧 8 个成就逐条显示已解锁/未解锁、达成条件与当前进度（如零剐蹭 5/5、联运新星 Lv.3/5、资产 ¥50,000/50,000）；下方司机名册（3 席：已雇显示姓名+每趟 +¥260，空位提示车库按 B 雇佣）。自动演示新增 3 张 `ue-lg-*`。
- [x] M1.6 联运公司（基础版）：公司名「山海联运」+ 箴言；`Brand`（山海橙/雾青/松绿）可在「成就与经营」按 `N` 循环切换，持久化到 `shanhai_career.json`（`brand`），驱动 Ledger 主色条/品牌色徽章/车库副标题；司机 1–3 名名册（阿海/阿云/阿岭）与被动收入（每趟 +¥260/名，结算日志与结果均计入，Ledger 显示合计 +¥780/趟）。**残项**（折入后续轮）：公司改名输入、司机履历/等级、购买第二辆车与涂装。

### M2 · 内容扩展（对标 ETS2 的地貌/天气/城市/多航线）
- [x] M2.1 天气/时段预设（基础版）：`0 黄昏(默认: 卡车金色黄昏/运河午后) / 1 正午 / 2 阴雨 / 3 夜晚` 四套光照·雾·天空光·曝光·Bloom·暗角·颗粒参数（`ApplyWeather`，叠加在 `ApplyMood` 之后）；在车库点「时段 · 黄昏 T」胶囊或按 `T` 循环切换，立即作用于车库英雄背景并持久化（`weather` 字段），随后进入任意场景沿用；车库 Toast 显示时段名+描述，日志 `[Shanhai] Weather -> N`。**已做**：正午高日照清亮、阴雨冷灰浓雾低对比、蓝调月夜（月光+提亮曝光+暖色座舱灯）；**待深化**（归入 M4 美术）：雨丝粒子/湿滑路面反光、真实车灯 SpotLight 与路灯自发光、合同按天气定价、运河水面随天气变化。
- [ ] M2.2 海岸公路场景（新地貌：海面/跨海大桥/港湾小镇，利用已有水面/桥资产与 HISM）。
- [ ] M2.3 城市环线/城郊场景（程序化街区：复用 arch_kit + 新建筑模块、红绿灯、路牌、人行道；至少一个可逛的城市节点）。
- [ ] M2.4 新航线串联：城市 A 车库 → 山路 → 城市 B 车库，地图屏显示节点与已解锁线路；高速/山路/水乡作为连接边。
- [ ] M2.5 雪原/高原或梯田茶山（≥1 个新地貌，视素材情况）。
- [ ] M2.6 运河特色支线升级：小木船/乌篷船 + 蜿蜒水巷 + 连片瓦房（美术方案成熟后重做，保留三桥打卡，做成治愈系支线合同）。

### M3 · 交通与可玩性深化
- [ ] M3.1 AI 车流升级：车型更多（轿车/厢式/卡车/大巴）、刹车灯、跟车/避让（至少不穿过玩家车与彼此）、高速/城市不同密度与速度。
- [ ] M3.2 合同玩法：限时/易碎/温控（影响驾驶风格与奖励）、多停靠点、随机事件（修路/雾/检查站）可后置。
- [ ] M3.3 键位/鼠标设置、画质预设（低/中/高），音量滑条；F4 面板鼠标可点。
- [ ] M3.4 成就/里程碑提示、等级解锁反馈、结算页升级（经验条/公司等级）。

### M4 · 画质与性能（上架门槛）
- [ ] M4.1 性能基准：1080p 三档画质下的 fps / 帧时间 / 加载时间记录入 docs；目标 3050 中高 ≥ 50–60 fps。
- [ ] M4.2 渲染优化：合并三桥/建筑组件（减少 ~700 静态组件）、HISM/LOD、阴影距离、TSR 设置、剔除、纹理压缩。
- [ ] M4.3 美术打磨：高速服务区机位/雨棚（修 `ue-hw-05-bay`）；门架/路牌真实文字贴图；路面湿度/积水；车漆/玻璃质感；天空/体积雾；城市建筑细节；车辆模型（AI 车/挂车）。
- [ ] M4.4 代码重构收尾：拆分巨型 cpp；删除死代码/调试脚本；README/注释同步。

### M5 · 发布
- [ ] M5.1 Shipping 包（`-clientconfig=Shipping`）、体积瘦身、图标/启动画面/版本号。
- [ ] M5.2 设置与存档迁移、异常处理、首次启动引导。
- [ ] M5.3 完整 QA 清单：自动演示 22+ 镜头、打包 exe 实跑、窗口缩放/多分辨率、长时运行。
- [ ] M5.4 上架物料：README（玩法/截图/系统需求/已知限制）、Steam/itch 风格描述、更新日志、许可与来源。
- [ ] M5.5 达到 §1 验收标准 → `update_goal(complete)`。

## 5. 工程约定（每轮遵守）

- 构建：`& "$ue\Engine\Build\BatchFiles\Build.bat" ShanhaiEditor Win64 Development -Project="C:\code\driver\unreal\Shanhai.uproject" -WaitMutex -FromMsBuild`（`$ue='C:\Users\zunff\Epic Games\UE_5.9'`，PATH 加 MinGit/gh）。一次只跑一个 UE/构建进程。
- 资产：材质 `unreal/scripts/make_materials.py`（`M_MirrorScreen`、`M_VertexPaint` 由它生成）；音效 `tools/audio/make_audio.py` → `assets/audio/` → `unreal/scripts/import_audio.py`；GLB 导入见 README。`Content/Shanhai` 不入库，`run-ue.ps1` 会按需补齐。
- 验证：`.\run-ue.ps1 -Shots`（16 张：`artifacts/ue/ue-01…16`）；`-ShanhaiScript=highway` → `ue-hw-01…06`；`-ShanhaiScript=cockpit`（开发用，镜/环视/F4）；打包 `.\package.ps1` → `artifacts\package\Windows\Shanhai.exe`，再用 `-ShanhaiScript=shots` 实跑。
- 每轮结束：更新本文件勾选与「§6 工作日志」、必要时更新 README 与 `docs/screenshots/`、`git add -A && git commit && git push origin main`（用 MinGit PATH；`git ls-remote origin main` 核对）；清理 `artifacts/` 临时文件（保留 `package/` 与最终截图）。
- 磁盘：不要留 `unreal/Intermediate`、`unreal/Saved` 大缓存（保留 `shanhai_save.txt`/`shanhai_cockpit.txt`/`shanhai_career.json`）；`Binaries` 只留运行所需（约 29 MB）；详见 README「已知问题」清理说明。

## 6. 工作日志

### 2026-12-21 01:57（续跑第 6 轮 · 目标轮 3）
- 完成 M2.1 基础版：`ApplyWeather` 四套预设 + `CycleWeather` + `weather` 存档字段 + 车库「时段 · … T」胶囊与 `T` 键 + 自动演示 `-ShanhaiScript=weather`（6 张 `ue-wx-00…05`：正午车库/正午高速/阴雨高速/蓝调月夜/月夜驾驶室/黄昏回归）。夜景初版过暗（几乎全黑），已调高月光、天空光与曝光至可见的蓝调月夜并重拍确认。
- 验证：开发版 `-ShanhaiScript=weather` 6 张通过（日志 `Weather -> 1` 等）；`-ShanhaiScript=garage` 回归通过（车库新增时段胶囊并显示「时段 · 黄昏 T」）。01:55 重打包（158 秒）后用打包 exe 实跑 `-ShanhaiScript=weather`：6 张产出、`Weather -> 1`、音频 7/7、无缺失资源/崩溃；打包版现含 M1.1–M1.6 + M2.1。
- 截图：`docs/screenshots/31-garage-noon.png`、`32-weather-noon.png`、`33-weather-overcast.png`、`34-weather-night.png`、`35-weather-night-cockpit.png`、`36-weather-dusk.png`。
- 下一步（下轮）：M2.2 海岸公路新地貌（或 M2.3 城市街区/多航线节点地图，二选一先落一个可玩新场景）；并继续按计划推进 M2.4 多城市串联。天气深化（雨滴/湿滑/车灯）排入 M4 美术阶段。

### 2026-12-21 01:45（续跑第 5 轮 · 定时唤醒）
- 完成 M1.5 + M1.6（基础版）：`Ledger` 状态 +「成就与经营」整屏；`OpenLedger/CloseLedger/CycleBrand`；`Brand` 存档字段；车库成就卡与 `A`/`Tab` 进入；Ledger 内 `N` 切品牌（自动存档）→ 返回车库副标题/品牌同步。截图 `ue-lg-01…03` → `docs/screenshots/28–30`，`23/26/27` 刷新。
- 修复：自动演示短程结算（约 3 秒）曾把「最佳用时」记成 3.8 s；现 `ApplyRun` 仅对 ≥20 s 的行程更新最佳用时（避免自动演示污染记录），Ledger 无记录时显示「—」；本地档 `bestTruck` 已重置。
- 验证：`-ShanhaiScript=garage`（现 13 张：10 张车库/合同/投资 + 3 张 Ledger/品牌）通过；日志 `Company brand -> 雾青 (1)`；Ledger 截图确认：7/8 成就（联运新星 Lv.3/5 灰态+进度）、49+ 趟/14.5 km、司机 3 名合计 +¥780/趟、品牌色从山海橙切换为雾青、最佳用时「重卡 — · 运河 35.3 s」。
- 打包：`artifacts/package/Windows/Shanhai.exe` 为 01:35 版（含 M1.1–M1.4，**不含** M1.5/M1.6 Ledger）；计划 M2.1 天气/时段落地后一起重打包并实跑验证。
- M1 小结：车库/合同/经济/升级/司机/成就/经营数据与存档闭环已成形（除公司改名/第二辆车/涂装等残项）；下一轮进入 **M2 内容扩展**：先做 M2.1 天气/时段预设（正午/阴雨/夜晚 + 默认黄昏）并接入合同/或 Ledger 切换；随后海岸公路、城市街区、多航线地图。

### 2026-12-21 01:34（续跑第 4 轮 · 目标轮 2）
- 完成 M1.4：见上方勾选说明。UI 重排：合同行上移压缩（186 起、行距 86），新增两排投资卡与成就计数卡，按钮/提示下移；修复左栏/收益对齐问题后截图确认排版干净。车库内 Toast 正常显示（「已雇佣 · 司机阿云 / 每趟结算 +¥260 被动收入」）。
- 验证（`-ShanhaiScript=garage` 扩展为 10 张 `ue-gr-01…10`）：`Purchase kind=0 cost=3200`（动力 Lv.1）→ `kind=3 cost=15000`（garage 2 座、成就 6→7/8「车队初成」）→ `kind=4 cost=6000`（司机 1 名）→ 接高速急件 `FinishRun`：`reward=2786 base=2100 clean=480 garage=206 drivers=260 xpGain=228`、`money=74336→77382`、`garages=2 drivers=1`、`ach=7/8`；再次运行后状态：`money=69228, lv=2, xp=1169/1200, 动力 Lv.2, 司机 2 名, runs=43, km=10.5, clean=8, hw=6`。截图 `26-garage-investments.png`、`27-garage-invested.png`。
- 打包验证：01:35 重打包完成（2 分 36 秒）；打包 exe 实跑 `-ShanhaiScript=garage` 10 张通过（并写入打包目录自己的 Saved 档）：新档迁移 `money=26736/runs=5` → 购买动力/第二车库/司机 → 高速结算 `reward=2786 base=2100 clean=480 garage=206 drivers=260`、`ach=3/8`（新档未达五万/老司机），无缺失资源/崩溃。
- 下一步（下轮）：M1.5 成就/统计页（成就卡片可点开列表或独立屏）→ M1.6 公司/司机管理细化（司机列表、被动收入明细、公司名/品牌色可改）→ 然后 M2.1 天气/时段预设。

### 2026-12-21 01:24（续跑第 3 轮 · 目标轮 1）
- 完成 M1.2 + M1.3：新增 `Garage` 状态与车库/合同板整屏 UI（左侧联运公司调度台：公司名、资金、Lv/XP 进度条、车队/车库/司机/成就、经营纪要、当前车辆、本程合同摘要；右侧 4 行合同市场：货物/线路/车道/酬劳/已完成标记/锁定态与「未解锁」徽标；底部返回/接单按钮与键位提示）；主菜单右上新增「G · 进入联运车库 →」；`EnterGarage()` 复用英雄重卡背景；`StartContract(Id)` 统一走 4 合同（场景 + ActiveContract + 接单 Toast + 存档）；结果页 `Enter` 回车库、`R` 重开当前合同、`1/2/3` 直切合同；`TogglePause` 保持主菜单。
- 修复：Text 对齐参数误用导致左栏标签右对齐溢出（12 处），重拍确认全部落在卡片内；`ShanhaiGameMode.cpp` 中 `D->` 误替换回退重做。
- 验证：新增自动演示 `-ShanhaiScript=garage`（6 张 `ue-gr-01…06`）：车库 → 选合同 → 选锁定「夜路建材」显示禁用态/需 Lv.2 → `StartContract("hw_express")` 进入高速驾驶 → `FinishRun` 结算 `reward=2580 base=2100 clean=480 xpGain=228` → 回车库显示 Lv.2、¥92,216、XP 84/1200、已完成 38 趟/4.2 km；**夜路建材自动解锁为 ¥3020 可接**；截图存入 `docs/screenshots/23–25`。
- 备注：打包 exe 仍是 01:03 版（不含车库/合同板），待 M1.4 完成后重新打包验证；`shots` 16 张已用新菜单/结算文案重拍（后台运行中，完成后同步）。
- 下一步（下轮）：M1.4 消费闭环——车库内购/升级面板（升级 3 项 + 第二车库 + 雇司机）与 `Purchase` 逻辑、存档、UI 反馈；随后 M1.5 成就/统计页、M1.6 公司页。

### 2026-12-21 01:13（续跑第 2 轮）
- 完成 M1.1：`ShanhaiCareer`（资金/XP/等级/公司/车辆/车库/司机/解锁线路/记录/成就/合同目录）JSON 读写 + 旧档迁移；`FinishRun` 接入：按合同算酬劳（base + 洁净奖励 + 司机被动收入）、更新 XP/等级（600×等级 递增）、8 个成就判定、结算日志与成就 Toast、`Saved/shanhai_career.json` 落盘；`StartMode/StartHighway` 绑定 `ActiveContract`（山路 `mtn_cold` / 高速 `hw_express` / 运河 `canal_tea`；`hw_night` 为 2 级解锁预留）。
- 验证：`-ShanhaiScript=highway` 实跑通过：旧档迁移 money=84476/runs=35 → 高速结算 reward=2580(2100+480) xp+228 → 解锁 4 成就（首单启程/高速初体验/资产五万/老司机）→ 写盘 `money=87056, highwayRuns=1, cleanRuns=1, km=1.4`；6 张截图刷新。
- 下一步（下轮）：M1.2 车库枢纽屏（启动进车库 + 状态展示 + 入口按钮）→ M1.3 合同市场 UI（从 4 合同目录选单开局，`hw_night` 按等级锁定）；然后 M1.4 消费闭环。

### 2026-12-21 00:55
- 完成：实时虚拟后视镜（SceneCapture → M_MirrorScreen → 相机空间双镜 pod，随 FOV 贴边）；右键自由环视；F4 驾驶座/FOV/水平锁定面板 + 持久化；程序化音效 7 件套（合成 WAV → 导入 SoundWave → AudioComponent 动态混音 + M 音量和鸣笛/结算提示）；AI 车流（山路 8 辆 / 高速 12 辆）；山海高速场景（新路线/四车道/中央隔离带/门架/路灯/同场站，菜单「3 · 山海高速」或按 3）；自动脚本 `highway`（6 张）；`run-ue.ps1` 自动导入音效；README 更新；重新打包并验证。
- 已知待修：`ue-hw-05-bay` 镜头被雨棚遮挡/构图差；交通无碰撞；音效未人耳试听；高速与山路共用同一对场站；无天气/城市/车库/公司/经济循环（下一步 M1）。
- 下一步：M1.1（ShanhaiCareer 数据模型 + JSON 存档）→ M1.2 车库枢纽屏 → M1.3 合同市场。
