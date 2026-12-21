# 更新日志 / Changelog

> **项目**：《山海之间 / Shanhai Between》（Windows PC · Unreal Engine 5.9 原生版）
> **当前条目**：`0.9.0`（Release Candidate，**未公开发布**）
> **整理日期**：2026-12-21（最终同步版）· **事实基线**：`main` 收尾 **`6e4151a`**（源码 `d3ae70a`：M3.1 AI 车流行为 v1；含 `00bf872` 引导/设置、`96e6f43` 去运河化；本文件同步后以新 commit 为准）。最终重打包两包（均源 `d3ae70a`）：**Development 便携包** `artifacts/package/Windows`（**16:37，105 s；54 文件 / 1,049,788,395 B = 1001.2 MB** = Engine 26 + Shanhai 19 + 根 4 + Licenses 5；实跑 `traffic` 4 / `onboard` 2 / `settings` 3 / 删档后 `cargo` 9 / `shots` 8 / `cruise` 22 s；实跑后生成 `Engine/Saved/Config/Windows/Manifest.ini` 变 55 文件，交付前清 `Engine/Saved/`）与 **Shipping 候选发行包** `artifacts/package_shipping/Windows`（**16:39，99 s；39 文件 / 827,867,300 B = 789.5 MB**；实跑 `traffic` 4 / `onboard` 2 / `settings` 3 / 删档后 `cargo` 9 / `shots` 8 通过）。`docs/screenshots` **75 张**（01–70 + 27b + 新增 71–74 车流自检；56 张 canonical 于 16:19 刷新，66–70 引导/设置保留）。
> **口径**：只有已进入源码、并有自动演示 / 打包实跑证据的内容才列在「已交付」；未完成项一律放文末「开发中 / Roadmap」。**运河（枫桥号）自本轮起保留为支线、暂停迭代，不纳入验收与性能口径**；自动脚本 `shots`/`cruise`/`bench` 已去运河化。

---

## 0.9.0 — Release Candidate（未发布）

**主题**：从「两段路的驾驶演示」成长为有完整联运循环、城市地貌、货物完好度、首次上手引导与设置面板、发布加固的可玩版本：**5 个可玩场景**（4 个卡车主推：山路冷链、山海高速、山海海岸、山海城·城市配送；运河枫桥号为保留支线）、**6 份合同**、**6 类货物 / 货物完好度**、**8 个成就**、**6 节点 / 5 线可点航线图**、4 套时段天气、投资扩编与逐项结算。
**状态**：候选发布号；`DefaultGame.ini ProjectVersion` 与主菜单页脚 `PROLOGUE BUILD 0.9.0` 已统一（两包 exe 文件版本资源仍非 0.9.0，DEF-19 待发布工程清理）。**尚未发布；已产出 Development 便携包（16:37；54 文件 / 1001.2 MB）与 Shipping 候选发行包（16:39；39 文件 / 789.5 MB），均源 `d3ae70a` 并实跑 `traffic`/`onboard`/`settings`/`cargo`/`shots`（Dev 另 `cruise`）通过；无安装器/图标/启动画面/签名；Shipping 未跑 bench。**

### 新增 · 联运生涯与经营（ROADMAP M1.1–M1.6）

- **M1.1 生涯数据层与存档**：`ShanhaiCareer`（`ShanhaiCareer.h/.cpp`）管理公司名、品牌色、时段、资金、XP/等级、车辆、车库、司机、升级、完成合同、成就、里程、洁净/剐蹭、最佳用时、连洁纪录；JSON 存档 `Saved/shanhai_career.json`，首次运行从旧档 `Saved/shanhai_save.txt` 迁移资金/趟数/最佳用时。
- **M1.2 联运车库枢纽屏**：主菜单 `G` 或点「进入联运车库」；左侧调度台（公司名、资金、Lv/XP、车队/车库/司机/成就、经营纪要、当前车辆/车库、本程合同），右侧合同板。
- **M1.3 合同市场**：6 份合同（山路冷链、高速急件、水乡茶货、夜路建材、海岸专线、山海城配）；`W/S`、`1–6`、鼠标选单，`Enter`/「接单出发」启程；`hw_night` 夜路建材需 Lv.2，锁定态给出 Toast。结算页 `Enter` 回车库、`R` 重复当前合同、`1/2/3` 直选山路/运河/高速急件。
- **M1.4 投资与消费**：`Z` 动力 ¥3,200/5,200/7,800（极速与加速 +8%/级）；`X` 油箱 ¥1,800/2,800/4,200（油耗 -10%/级）；`C` 座舱舒适 ¥2,600/4,200/6,400（洁净奖励 +8%/级）；`V` 第二车库 ¥15,000（+8% 车库分成，计入「车队初成」），购后自动切换为第二辆车 SH-0421 ¥22,000（车队 2 辆）；`B` 雇司机 ¥6,000/名、最多 3 名（每趟 +¥260/名，合计 +¥780/趟）。资金不足/满级/已购/满员有 Toast 且不扣款；购买即存档并写 `Purchase` 日志。
- **M1.5 成就与经营（Ledger）**：`A`/`Tab` 或点「成就 · A」进入；公司名片、10 行统计、8 个成就进度、司机名册；最佳用时仅记录 ≥20 s 的真实行程，自动演示短程不污染记录。
- **M1.6 联运公司**：`N` 循环品牌色（山海橙/雾青/松绿），`M` 循环公司名（山海联运/云岭冷链/海港急送），写盘并同步各屏；均为预设，非自由输入。
- **8 个成就**：首单启程、零剐蹭 × 5、高速初体验、三桥零磕碰、联运新星 Lv.5、车队初成、资产五万、老司机 × 10 趟；其中「三桥零磕碰」属保留的水乡支线，不在本轮主线验收范围；开发档可达 8/8。

### 新增 · 内容与地貌（ROADMAP M2.1–M2.4、M3.2）

- **M2.1 天气 / 时段**：车库 `T` 或「时段」胶囊循环 黄昏（默认）→ 正午 → 阴雨 → 夜晚；车库与之后场景沿用并持久化；阴雨/夜晚基础运费 +10%。当前为光照/雾/天空光/曝光/后处理氛围级，无雨丝粒子、湿滑反光或真实车灯照明（M4.3）。
- **M2.2 海岸公路「山海海岸 SH-C1」**：第 5 份合同「海岸专线 · 海风鲜运」（冰鲜海货 8.6 t，约 0.95 km，¥1,900 + 洁净 ¥400 = ¥2,300，温控）；海崖贴护栏外 16 m 入海、海面礁石灯塔（约 160 m）、近岸暖灯渔船（约 225 m）、海侧清树走廊；三视角可见海景；自动演示 `coast` 6 张。
- **M2.3 山海城 · 城市配送 SH-CT（新地貌）**：第 6 份合同「山海城配 · 早班鲜达」（城配生鲜 9.2 t，0.9247 km / 显示 0.9 km，¥2,200 + 洁净 ¥500 = ¥2,700，Lv.1、无时限、温控·易碎）。全程序化城市（`ShanhaiCity.cpp`，约 2000 行、零新 GLB）：35 个地块（骑楼商铺/雨棚/霓虹竖招/暖窗）、山海城牌楼、市民广场、58 m 山海中心大厦、中心大道×滨江大道信号灯路口与转角楼广告、滨江大道/垂柳步道/码头牌楼亭/游船/对岸天际线、滨江生鲜门店城配月台（S=880.7）；16 辆城市车流、12 辆路边停车、49 盏路灯、77 棵行道树；44 格 CJK 招牌图集（`city_signs.png` 4096×2560，`M_CitySigns`/`M_CityGlow`，材质 22→24）；修复速度表弧线（Box 点阵半圆）。自动演示 `city` 11 张 → `docs/screenshots/44–54-city-*.png`。已知取舍：盒体建筑无 LOD/碰撞，山海中心朝广场侧墙偏暗，江面为近似水材表现。
- **M2.4 航线网络图 v2（6 节点 / 5 线 / 6 单，可点选）**：新增山海城·中心仓—滨江生鲜门店（玫红虚线支线）；6 个合同胶囊显示距离/价格/等级/已完成次数；鼠标悬停站点或胶囊高亮 + 点击接单，`1–6` 直选；已购第二车库时云岭配送中心与山海城·中心仓显示金色 **P2** 徽标；`R`/`Esc`/`Tab`/「返回车库」/点画布外退出。仍为示意地图（无真实地理坐标/缩放拖动）。
- **M3.2 风险与合同玩法**：阴雨/夜晚 +10% 基础运费；限时合同（`hw_express` 90 s +¥280、`hw_night` 80 s +¥320，超时不扣款）；节能奖金（重卡结束油量 ≥78% +¥120）；连洁奖金（每连 +¥40、5 连封顶 +¥200，剐蹭清零；运河洁净抵达亦计入）；连洁纪录 `BestStreak` 持久化并在 Ledger 展示；结算逐项明细（含 `− N 货损` 注脚与超时提示）。
- **M3.2 货物完好度（易碎 / 温控，新玩法；设计见 `docs/DESIGN_M3_CARGO.md`）**：6 份合同配货类与 0–100 货物完好度（初始 100、单调递减、只扣不加、无回冷；不进存档、旧档零迁移）。伤害：磕碰 `4+16F+10T`（山路 14 / 高速急件 20 / 运河 16.8 / 夜路建材 4 / 海岸 12 / 城市 17.6）、急刹 `6F`（真实减速度 ≥7.5 m/s² 持续 0.30 s；巡航自动减速不计）、急转 `5F`（横向加速度 ≥6.0 m/s² 持续 0.25 s）、温控持续超速 `3.0T/秒`（>16.0 m/s=57.6 km/h，山路 −3.0/s、海岸/城市 −2.4/s）；运河保留满舵急停规则（支线）。档位 ≥90 完好 / 60–89 轻损扣 10% 基础运费 / <60 重损扣 25%；`Reward = Base+Clean+Garage+Weather+Time+Eco+Streak − CargoPenalty`；`FinalGrade = max(Hits 档, 货档)`（重损 → 货损抵达 B；轻损 → 微损抵达 A）；`CleanBonus`/连洁/节能/车库/天气/时效公式与语义不变（连洁仍只看 `Hits==0`）。HUD 左下三行（燃油/车况/货物）+ 告警 pill + 事件 Toast；结算页第 5 行「货物」+ `− N 货损`；车库货类前缀与底栏规则说明；日志追加 `cargo/cargoGrade/cargoPenalty/cargoOver` 与 `Cargo hit/brake/turn` 事件。新增 `-ShanhaiScript=cargo` 9 张（`55–63-cargo-*.png`）；干净档 4 条结算：`reward=2260/3060/1975/2092`、`cargo=100/94/40/87`、`cargoGrade=0/0/2/1`、`cargoPenalty=0/0/525/168`、`cargoOver=0.0/0.0/0.0/4.2`。
- **保留支线与降权（用户 2026-12-21 决定）**：运河「枫桥号」保留可玩，但暂停迭代、不纳入验收与性能口径；`shots` 只跑卡车山路 8 张、`cruise` 仅卡车、`bench` 只跑 highway/city 6 组合；`docs/screenshots/09–16` 为保留支线历史图（不再由脚本生成）。

### 新增 · 性能基准与第一轮优化（ROADMAP M4.1 / M4.2）

- **M4.1 性能基准**：新增 `ShanhaiBench`（`ShanhaiBench.h/.cpp`，帧时 avg/1% low/p50/p95/p99 + 三档预设 + CSV）与 `-ShanhaiScript=bench`；协议、门槛、解析脚本见 `docs/PERF_BENCH.md`。口径：Editor `-game`、1920×1080、追尾、1×25 s、无后视镜。优化前 8/9（highway/High 39.1 fps / 22.7 1% low / 43.81 ms 未达标）。
- **M4.2 第一轮优化**：High 阴影再平衡（4→2 CSM 级联、CSM 2048→1024、DistanceScale 0.85→0.70）；小植被/路面/路肩/护栏/隔带/龙门架/车流关影；HISM 地面植被剔除距离；默认应用 High 档 + `-ShanhaiQuality=low|medium|high` 覆盖；bench 支持单场景/单档 A/B 过滤。优化后（**去运河后 6/6 达标**）High：**highway 90.8 / 79.3 / 12.44 ms**、**city 138.8 / 122.6 / 8.01 ms**；Medium 139.1 / 164.4；Low 203.5 / 204.0。**更正**：抗锯齿实际为 **TAA**（`r.AntiAliasingMethod=2`），旧说 TSR 有误。**后续（14:00 补齐）**：打包版 2×1080p 基线已完成并 6/6 达标（见下「最终重打包」条）；剩余：三桥合批/建筑与船 LOD、后视镜降频、HISM 密度/LOD、冷加载等；原运河基线 94.7 fps 仅作历史存档。

### 新增 · AI 车流行为升级 v1（ROADMAP M3.1，`d3ae70a`，16:40）

- **从「纯视觉平移」升级为有行为的车流（`ShanhaiTruck.cpp` `UpdateTraffic`；`FTrafficCar` 扩 `BaseSpeed/CurSpeed/BaseLat/CurLat/TargetSpeed/LatTarget/bYield/bEvade`）**：车辆数量/初值/颜色/盒体/阴影不变（山路/海岸/城市 8 辆 = 3 同向慢车 + 5 对向；高速 12 辆 = 同向快/慢双车道 + 对向双车道；仍轿车/厢式车 2 种车身、8 色、无投影）。

  1. **同向车-车跟驰**：同车道前车 <34 m → 后车匹配前车目标速度（微调 ±，加速度限幅）；硬安全间距 **7.2 m**；高速内快/外慢各自成链。
  2. **前车让行**：玩家在车所在车道且贴近（<30 m）→ 前车平滑提速匹配玩家速度，保持约 **26 m**，硬下限 `Truck.S + 9.2 m`，可向路侧偏 ≤**0.9 m**，并级联让行同车道更前方车辆。
  3. **后车跟随**：玩家后方同车道来车约 **17 m** 跟车，玩家刹停/停靠时随停，硬下限 **15.5 m**。
  4. **对向避让**：玩家进入对向车道后，对向车从 72 m 起平滑外摆（高速内道 -2.35→**-6.1**、外道 -6.2→**-8.8**；非高速 -1.85→**-4.8**）；不切入未避让的外侧对向车（≥2.0 m），错过后回归；回绕重置状态、不倒退。
- **新增自检 `-ShanhaiScript=traffic`**（4 阶段各自从全新场景开始、不写存档；约 72 s）：`TrafficCheck phase=ALL ticks=4914 minGapPlayer=25.94 minLatPlayer=3.00 overlapsPlayer=0 minGapCarCar=27.60 overlapsCarCar=0 minGapOncoming=0.01 overlapsOncoming=0 yields=4 evades=10 verdict=PASS`（最终 Dev 包 4 张 / 61 s：`ticks=4911 / minGapPlayer=25.95 / minLatPlayer=3.06 / minGapCarCar=28.39 / overlaps*=0 / yields=4 / evades=10 / PASS`；Shipping 4 张 / 62 s PASS）。
- **截图（16:19 全量刷新）**：`71-traffic-highway-chase.png`（高速外慢道 74 km/h 跟住让行黄车约 27 m，前方红车同链让行）、`72-traffic-highway-oncoming.png`（玩家在对向车道 55 km/h，对向车外摆至外侧车道并排通过）、`73-traffic-mountain-chase.png`（山路 62 km/h 跟红车约 26 m）、`74-traffic-mountain-oncoming.png`（山路 48 km/h，对向车压路肩通过、横向净距 3.06 m）；**共 56 张 canonical 重拍**（01–08、17–22、23–30+27b、31–36、37–42、43、44–54、55–63；车流位置变化；`09–16` 运河历史未动；66–70 引导/设置保留），`docs/screenshots` 共 **75 张**（01–70 + 27b + 71–74）。
- **已知取舍 / 残项（如实披露）**：无红绿灯/路权/交叉口让行；**无交通碰撞惩罚**（玩家碰到 AI 车不扣货损、不计 Hit/剐蹭）；仍 2 种车型（轿车/厢式车），无刹车灯/前大灯/转向灯；无变道超车；对向避让是紧急避让，会压外侧车道/路肩；城市 16 辆城市车流与 12 辆路边停车仍为静态布景（通用 8 辆 AI 按新规则）。

### 新增 · 首次启动引导 + 设置面板（ROADMAP M3.3 / M5.2，`00bf872`）

- **首次启动引导（14:55）**：全新存档（或旧档缺 `onboarding` 字段）首次进入主菜单时，菜单上方弹出「欢迎加入山海联运」欢迎卡：4 步上手——① 进车库 · 接合同（`G`/「进入联运车库」，6 份合同，`W/S`+`Enter`）；② 上路 · 驾驶与巡航（`WASD`、`F` 定速巡航、`C` 视角、`F4` 驾驶座、右键环视、靠台停稳按 `E`）；③ 结算 · 稳就是赚（基础运费+洁净+时效/节能/连洁；急刹、急转、超速与磕碰会伤货并扣款）；④ 经营 · 把车队做大（车库 `Z/X/C/V/B` 投资升级、买第二车库/雇司机、`A` 看 8 个成就）。按 `Enter`/`Space` 或点「开始联运 · Enter」关闭并写档 `onboarding:1`；按 `G` 可关闭并直接进车库；引导显示时其他菜单键被抑制；看过后不再自动弹出。**无游戏内重看入口**（删档，或把存档 JSON `onboarding` 改回 0）。新增 `-ShanhaiScript=onboard`（全新档：`ue-ob-00-onboarding.png` → 关闭 → `ue-ob-01-menu.png`；其余自动脚本内存抑制引导，既有截图不受影响）。
- **设置面板（14:55）**：主菜单或暂停页按 `O`／点右上「O · 设置（画质/音量）」胶囊打开（引导显示时 `O` 无效）：① **画质预设** 低/中/高（默认高；`A/D` 或点胶囊，`Bench.ApplyPreset` 实时生效并写 `quality`：0 高 / 1 中 / 2 低）；② **主音量** 0–100%（10% 步进，`A/D` 或点音量条两侧，写 `volume`；驾驶中 `M` 也同步写档）；③ **驾驶座视角**（只读说明：`F4` 面板调 FOV/座椅）；④ **键位**（只读说明：重绑定暂未支持）。`W/S` 选行、`A/D` 调整、鼠标点胶囊/行/音量条/「返回 · Esc」、`Esc`/`O` 关闭；改动立即生效并自动写档。新增 `-ShanhaiScript=settings`（`ue-st-00-menu-settings.png`、`ue-st-01-quality-low.png`、`ue-st-02-volume-100.png`）。
- **存档字段**：`ShanhaiCareer` 新增 `Onboarding`（JSON `onboarding`，0/1，默认 0）、`Quality`（0/1/2，默认 0=高）、`Volume`（0–100，默认 70）；严格校验范围、读写/旧档迁移（缺省=未看引导/高/70%），`Version` 仍 2；`settings` 实跑写 `quality:2, volume:100`。
- **截图**：新增 `66-onboarding.png`、`67-menu-after-onboarding.png`、`68-settings-menu.png`、`69-settings-quality-low.png`、`70-settings-volume-100.png`（14:29–14:38）；`M3.1` 后 **56 张 canonical 于 16:19 重拍**（01–08、17–22、23–30+27b、31–36、37–42、43、44–54、55–63；车流位置变化），另新增 `71–74-traffic-*.png`；`docs/screenshots` 共 **75 张**（01–70 + 27b + 71–74，全部 1440×900、新 OFL 字体；66–70 引导/设置保留）。

### 新增 · 发布加固、字体合规与打包（ROADMAP M5.1 / M5.2）

- **M5.2 `F` 定速巡航真生效（修复 DEF-01）**：`ReadInput` 对 `F` 做上升沿 → `ToggleCruise()`；卡车车速 >4 m/s 可开，稳态约 **14.2–14.4 m/s（约 52 km/h）**（无升级约 14.1；HUD「自动巡航」徽标 + Toast），`W`/`S`/`Space` 或再按 `F` 取消；车速过低提示「车速过低」；巡航自动减速不计为急刹货损。`-ShanhaiScript=cruise` 自检（仅卡车；约 53–57 s，不写档）与真机手动按 `F` 验证（`64-cruise-hud.png`，日志 `Cruise ON mode=Truck speed=14.61 minSpeed=4.00`）。运河支线的对称巡航代码保留，但不在本轮自动验收内。
- **M5.2 HUD 右上「C · 视角」「Ⅱ」可点（修复 DEF-02）**：驾驶中光标保持可见，按钮悬停高亮；点击分别触发 `CycleView` / `TogglePause`（日志 `HUD click: view button -> CycleView` / `pause button -> TogglePause`）；右键环视不受影响。
- **M5.2 版本号统一（修复 DEF-05）**：`DefaultGame.ini ProjectVersion=0.9.0`；主菜单页脚 `PROLOGUE BUILD 0.9.0 · UNREAL ENGINE 5.9`（`01-menu.png`）。Windows exe 文件属性仍显示 5.9.0（UE 默认资源，待发布工程清理）。
- **M5.2 存档健壮性（修复 DEF-04）**：`Save` 改为「序列化 → 严格回读校验 → 有效旧档备份 `.bak` → 写 `.tmp` → 原子替换」，返回 `bool`，失败 Toast「存档写入失败」；`LoadOrMigrate` 恢复顺序 主档 → `.bak` → 默认/旧档；坏档/非法字段（含 `money` 缺失或负数等）原样留存 `.corrupt`，从 `.bak` 自动恢复并在主菜单常驻提示「存档异常，已从备份恢复」；主档与备份皆坏才回退旧档/默认并提示「存档损坏，已重置为新档」；损坏数据不覆盖有效 `.bak`。真实启动探针 A/A2/B/C 全部通过。`.bak` 为单代备份；无游戏内重置/删档入口；写失败 Toast 仅代码审查 + 返回 false 分支，未真机人为制造写失败。
- **M5.1/M5.2 字体合规（修复 DEF-06）**：运行时 UI 4 个槽位由 Windows 版权字体全部切换为 **SIL OFL 1.1**：`NotoSansSC-Regular.ttf` / `NotoSansSC-Bold.ttf`（正文/粗体/数字）+ `LXGWWenKai-Regular.ttf`（霞鹜文楷，标题/Display）；资产入库 `unreal/ThirdParty/Fonts/`（3 TTF = 46,999,992 B + 5 许可/说明 = 8 文件 47,034,570 B）；`run-ue.ps1`/`package.ps1` 白名单清理旧系统字体并同步 OFL 资产；`package.ps1` 打包后放 `Licenses/Fonts/` 5 文件并把 OFL 全文追加进 `NOTICES.txt`，并清理旧原型 UFont 资产（`UI/Fonts` 的 YaHei/YaHeiBold/SimHei）。全量重拍 **75 张截图**（01–70 + 27b + 71–74，全部 1440×900、新字体）；顺带修掉旧字体缺 `✓`/`−`/`⇒` 等字形。仅构建期离线贴图/招牌脚本仍用系统字体栅格化（不随包分发字体）。旧包目录已于 13:44 收尾删除（任何历史备份含版权字体，禁止分发）。
- **重打包（13:44，历史；增量 104 s；源 `96e6f43` 去运河化脚本 + 文档 `5803300`）**：`artifacts/package/Windows/Shanhai.exe`（Development 便携包）；**清理实跑产物后 54 文件 / 1001.2 MB**（Engine 26 + Shanhai 19 + 根 4 + Licenses 5）；`artifacts/`、`Saved/` 与旧包目录均已删除（**DEF-20 已解决**；此前 13:09 先行包与 63/97/1050.8 旧口径作废）。Paks：ucas 492.6 MiB + pak 11.1 MiB + utoc 0.6 MiB + global 3.7 MiB；`Shanhai/Content/Fonts` 8 文件 = 3 TTF + 5 文本（44.86 MiB），无旧字体；`Licenses/Fonts/` 5 文件；`NOTICES.txt` 11,971 B（FreeType + OFL）。
  - **最终包实跑（1440×900，日志 `artifacts/ue/pkg2-*.log`）**：`cargo` 全新档 **9 张 / 58 s**（settle 2260/3060/1975/2092；cargo 100/94/40/87；penalty 0/0/525/168；over 0.0/0.0/0.0/4.2）；`shots` **8 张 / 37 s**（`ue-01…ue-08`，纯卡车山路、无运河；settle `reward=2300`、`cargo=100`）；`cruise` **22 s** 仅 6 行 `mode=Truck`（`13.50 → 14.03 / 14.05 / 14.06 m/s → 12.79 / 12.19`，无 Canal 行）；全部 0 Fatal/Assertion/Ensure/Save failed。13:09 先行包（170 s）曾实跑 `cargo` 9/57 s、`garage` 14、`city` 11、`cruise`（含旧运河段）通过；最终包未单独重跑 `garage`/`city`（仅脚本去运河化 + 文档差异，游戏逻辑未变）。
  - **打包版 2×1080p 基线（`artifacts/ue/pkg3-bench-1080p.log`；打包 exe `-windowed -ResX=1920 -ResY=1080`，`VIEWPORT res=1920x1080`，highway/city × High/Medium/Low × **2 repeats × 25 s** = 12 次采样，追尾、无后视镜、默认 High/TAA）**：**6/6 达建议门槛**——highway High **90.4 / 81.1 / 12.19 ms**（Medium 135.5 / Low 216.0）；city High **136.4 / 120.0 / 8.15 ms**（Medium 168.0 / Low 226.0）；0 Fatal/Assertion。1440×900 打包版 2×6 组合同样过门槛（`pkg2-bench.log`：highway High 112.5/112.6、city High 126.9/140.7）。→ **DEF-10 已补齐（从遗留清单移除）**。Editor `-game` 1×25 s 数据（§8.7：highway 91.3 / city 138.4 fps）保留作对照。
- **Shipping 候选包（14:10，历史；M5.1 首版；`8299a57`）**：`RunUAT BuildCookRun -clientconfig=Shipping -archivedirectory=artifacts\package_shipping` 成功 **134 s** → `artifacts/package_shipping/Windows/Shanhai.exe`；清理实跑产物后 **39 文件 / 789.5 MB**（较 Development 1001.2 MB 减重约 **212 MB**；主体 `Shanhai-Win64-Shipping.exe` 178.7 MB、`Shanhai-Windows.ucas` 492.6 MB + `.pak` 11.1 MB + `.utoc` 0.6 MB + `global.ucas` 3.7 MB；Engine 11 文件 29.4 MB；`Content/Fonts` 8 文件、`Licenses/Fonts` 5 文件、`NOTICES.txt` 11,971 B 含 OFL；UFS/NonUFS 清单无旧字体）。**Shipping exe 实跑（1440×900；Shipping 关闭日志，空日志属正常）**：`shots` **8 张 / 77 s**（`ue-01…08`）、`cargo` **9 张 / 53 s**（`ue-cg-00…08`）、`garage` **14 张 / 47 s**（10 gr + 3 lg + 1 map）；31 张截图存 `artifacts/ue/shipping-run-shots/`（不入 `docs/screenshots`）；抽查 `ue-05-truck-cab.png`：OFL 字体、HUD 三行状态卡、后视镜、货损提示正常。**存档闭环**：Shipping 版存档写 `%LOCALAPPDATA%\Shanhai\Saved\`（Development 在包内 `Shanhai/Saved/`）；实跑后 `shanhai_career.json` 生成且状态正确（cargo 4 趟 + garage 3 趟 → `truckRuns=7 / highwayRuns=4 / level=2 / money=11309 / garages=2 / drivers=[阿海] / achievements 4 项(first_job, expressway, clean5, fleet)`、`.bak` 同步生成）；测试档已清除。`package.ps1` 新增 `-Out` 参数：`.\package.ps1`（Development 便携包）或 `.\package.ps1 -Config Shipping -Out artifacts\package_shipping`（Shipping 候选包）。**Shipping 未跑 bench**（2×1080p 基线取自 Development 包）；两包 exe 版本资源仍 5.9.0（DEF-19）；无安装器/图标/启动画面/签名。
- **最终重打包（16:37 Dev / 16:39 Shipping；源 `d3ae70a`；`main` `6e4151a`）**：合并 M3.1 车流行为后重打两包。**Dev**：`package.ps1` **105 s** → 清理后 **54 文件 / 1,049,788,395 B = 1001.2 MB**（Engine 26 + Shanhai 19 + 根 4 + Licenses 5；无 `Engine/Saved/`）；实跑 1440×900（`artifacts/ue/pkg5-*.log`）：`traffic` **4 张 / 61 s**（`ticks=4911 minGapPlayer=25.95 minLatPlayer=3.06 overlapsPlayer=0 minGapCarCar=28.39 overlapsCarCar=0 overlapsOncoming=0 yields=4 evades=10 verdict=PASS`）、`onboard` 2/19 s、`settings` 3/22 s、删档后 `cargo` 9/55 s（2260/3060/1975/2092；cargo 100/94/40/87；penalty 0/0/525/168；over 0.0/0.0/0.0/4.2）、`shots` 8/37 s（reward=2300）、`cruise` 22 s（仅 6 行 `mode=Truck`）。**Shipping**：`package.ps1 -Config Shipping -Out artifacts\package_shipping` **99 s** → **39 文件 / 827,867,300 B = 789.5 MB**；`Shanhai-Win64-Shipping.exe` 187,458,048 B；实跑（无日志）：`traffic` 4/62 s PASS、`onboard` 2/17 s、`settings` 3/23 s、删档后 `cargo` 9/53 s、`shots` 8/35 s；26 张移存 `artifacts/ue/shipping-run-shots3/`；`%LOCALAPPDATA%\Shanhai\Saved\`：`onboarding:1 / quality:0 / volume:70`，cargo+shots 后 `money=28843 lv=2 truckRuns=5`。两包均无 `artifacts/`/`Saved/`/旧包，字体 8、`Licenses/Fonts` 5、`NOTICES.txt` 11,971 B、无旧字体；全部 0 Fatal/Assertion/Ensure/Save failed，测试档已清；**Shipping 未跑 bench**；两包 exe 版本资源仍非 0.9.0（Dev `Shanhai.exe` 5.9.0；Shipping `++UE5+Release-5.9-CL-61469031`；DEF-19）。

### 修复（归档）

- Slate 圆角面板全白；自动演示卡车 ±π 航向冲护栏；菜单不显示英雄重卡；导入材质回退灰格/植被变灰；画面过曝；建筑示例缺瓦面；运河高位全景相机穿桥墩；Toast `float` 计时量化；第一人称看不到路/画面甩动；夜晚预设过暗；海岸地标横向符号/机位钻树/离起点过远；航线图完成次数为空与图例重叠；自动演示污染最佳用时；截图 `.png.png` 重复文件名。
- DEF-01 `F` 定速巡航未接线；DEF-02 HUD 视角/暂停按钮不可点；DEF-04 存档损坏静默覆盖/非原子写；DEF-05 版本号不一致；DEF-06 系统字体随包分发；DEF-07 旧 UI/旧字体截图口径（先重拍为 66 张，后随引导/设置增至 75 张）。详见 `QA_CHECKLIST.md` R.1。

### 验证记录（截至本条目整理时）

| 验证项 | 结果 | 来源 |
|---|---|---|
| `-ShanhaiScript=cargo`（干净档） | 9 张 / 58 s；`reward=2260/3060/1975/2092`，`cargo=100/94/40/87`，`penalty=0/0/525/168`，`over=0.0/0.0/0.0/4.2`；事件 `Cargo brake dmg=6.0`、`Cargo hit dmg=20.0 ×3`；0 Fatal/Assertion | ROADMAP 11:50 / 12:20；最终 13:44 包实跑通过 |
| `-ShanhaiScript=shots`（卡车山路） | 最终 13:44 包实跑通过：**8 张 / 37 s**（`ue-01…08`，纯卡车山路、无运河；settle `reward=2300`、`cargo=100`）；运河段已删；历史全量 16 张（含运河）曾于 12:50 通过 | `pkg2-shots.log`；ROADMAP 14:00 / 12:50 |
| `-ShanhaiScript=highway` | 6 张；`reward=3386`、`cargo=100`；0 Fatal/Assertion | ROADMAP 12:20/12:50；打包版曾通过 |
| `-ShanhaiScript=coast` | 6 张；`reward=2804`、`cargo=100` | ROADMAP 12:20/12:50 |
| `-ShanhaiScript=city` | 11 张；`reward=3236`；13:09 先行包通过（最终 13:44 包未单独重跑，逻辑未变） | ROADMAP 10:35/12:20；打包版 |
| `-ShanhaiScript=garage` | 14 张（10 gr + 3 lg + 1 map）；`reward=3386` ×2；13:09 先行包通过（最终 13:44 包未单独重跑，逻辑未变） | ROADMAP 12:50；打包版 |
| `-ShanhaiScript=weather` / `cockpit` | 6 张 / 5 张通过（开发版） | ROADMAP 12:50 |
| `-ShanhaiScript=cruise` | 最终 13:44 包 22 s 通过：仅 6 行 `mode=Truck`（13.50→14.03/14.05/14.06 m/s→12.79/12.19；无 Canal 行；不写档） | ROADMAP 14:00；`pkg2-cruise.log` |
| `-ShanhaiScript=bench` | 去运河后 highway/city × 三档 6 组合：Editor `-game` 1×25 s 为 High 91.3/138.4 fps（§8.7）；**打包版 2×1080p（2 repeats × 25 s）为 High highway 90.4 / city 136.4 fps，6/6 达建议门槛，0 Fatal/Assertion** | `PERF_BENCH.md` §8.7；`pkg3-bench-1080p.log`；ROADMAP 14:00 |
| 打包版实跑（13:44 Development 包，历史） | `cargo` 9 / 58 s、`shots` 8 / 37 s、`cruise` 22 s（仅卡车 6 行）全部通过；0 Fatal/Assertion/Ensure/Save failed（`pkg2-*`）。13:09 先行包另跑过 `garage` 14、`city` 11 | ROADMAP 14:00；README「实机验收记录」 |
| **Shipping 候选包（14:10 首版，历史）** | **39 文件 / 789.5 MB**（134 s 构建；`Shanhai-Win64-Shipping.exe` 178.7 MB）；实跑 1440×900：`shots` 8 / 77 s、`cargo` 9 / 53 s、`garage` 14 / 47 s 通过；31 张存 `artifacts/ue/shipping-run-shots/`；`%LOCALAPPDATA%\Shanhai\Saved\` 存档 + `.bak` 生成，`truckRuns=7 / highwayRuns=4 / level=2 / money=11309 / garages=2 / drivers=[阿海] / achievements 4`，测试档已清；无日志属正常；未跑 bench | README「Shipping 候选包」；ROADMAP 14:00 追加；`8299a57` |
| **`-ShanhaiScript=onboard`**（`d3ae70a`） | 全新档 **2 张 / 19 s**（Dev）/ **20 s**（Shipping）：`ue-ob-00-onboarding` → 关闭 → `ue-ob-01-menu`；Dev 日志 `Onboarding: will show on menu (onboarding=0)` → `Onboarding dismissed -> onboarding=1 (save ok)`；存档 `onboarding:1, quality:0, volume:70, money:17156`；0 Fatal/Assertion | README 14:55/15:00；`pkg4-onboard.log`；`m33-onboard.log` |
| **`-ShanhaiScript=settings`**（`d3ae70a`） | **3 张 / 22 s**（Dev）/ **20 s**（Shipping）：`ue-st-00-menu-settings`、`ue-st-01-quality-low`、`ue-st-02-volume-100`；设置默认 `quality=0, volume=70%` → `quality:2 (Low)` 实时 `ApplyPreset(2)` → `volume:100`；存档 `quality:2, volume:100`；0 Fatal/Assertion | README 14:55/15:00；`pkg4-settings.log`；`m33-settings.log` |
| **最终 Dev 包实跑（16:37；54 文件 / 1,049,788,395 B = 1001.2 MB）** | `traffic` **4/61 s PASS**（`ticks=4911 / minGapPlayer=25.95 / minLatPlayer=3.06 / minGapCarCar=28.39 / overlapsPlayer=CarCar=Oncoming=0 / yields=4 / evades=10`）、`onboard` 2/19 s、`settings` 3/22 s、删档后 `cargo` 9/55 s（settle 2260/3060/1975/2092；cargo 100/94/40/87；penalty 0/0/525/168；over 0.0/0.0/0.0/4.2）、`shots` 8/37 s（reward=2300）、`cruise` 22 s（仅 6 行 `mode=Truck`）；0 Fatal/Assertion/Ensure/Save failed；测试档已清、实跑图移出包 | ROADMAP 16:45；`pkg5-*.log`；`6e4151a` |
| **最终 Shipping 包实跑（16:39；39 文件 / 827,867,300 B = 789.5 MB）** | `traffic` **4/62 s PASS**、`onboard` 2/17 s、`settings` 3/23 s、删档后 `cargo` 9/53 s、`shots` 8/35 s；26 张移存 `artifacts/ue/shipping-run-shots3/`；`%LOCALAPPDATA%\Shanhai\Saved\`：`onboarding:1, quality:0, volume:70` → cargo+shots 后 `money=28843 lv=2 truckRuns=5`；无日志属正常；0 Fatal/Assertion/Ensure/Save failed；测试档已清；**未跑 bench** | ROADMAP 16:45；README 16:45；`6e4151a` |
| 存档探针 A/A2/B/C | 坏主档从 `.bak` 恢复（含非法 `money:-5`）；双坏回退旧档；全删新档 ¥17,156；正常读写 `Save backup`+`Save ok` | ROADMAP 12:20；README 验收记录 |
| 字体/许可进包校验 | Development 与 Shipping 候选包均：`Content/Fonts` 8 文件（3 TTF + 5 文本）；`Licenses/Fonts` 5 文件；`NOTICES.txt` 11,971 B 含 FreeType + OFL；整包路径/清单无 `msyh/simkai/simhei/YaHei/SimHei`；SHA256 清单存在 | 本轮实测两包目录 |
| 截图 | **75 张** PNG，全部 1440×900（01–70 + 27b + 71–74；09–16 为保留支线历史图；64/65 为真机手动；新增 66–70 引导/设置，01–08 14:47 重拍） | 目录实测；README 14:55/15:00 |

> 自动演示为**脚本级/函数级**验证；不覆盖真实键鼠输入、人耳听感、手动靠台对位、删档/坏档（除专门探针外）、分辨率缩放与完整人工验收。人工验收见 `QA_CHECKLIST.md`。

### 已知问题（0.9.0 候选，如实披露）

- **发布工程未完成**：已产出最终 **Development 便携包**（16:37；54 文件 / 1001.2 MB）与 **Shipping 候选发行包**（16:39；39 文件 / 789.5 MB），均源 `d3ae70a`、便携无安装器；仍无安装器、图标、启动画面、代码签名；两包 exe 版本资源仍非 0.9.0（Dev `Shanhai.exe` 5.9.0；Shipping `Shanhai-Win64-Shipping.exe` `++UE5+Release-5.9-CL-61469031`；DEF-19）；**Shipping 未跑 bench**；Shipping 无日志（空日志属正常）；无商店后台；Dev 运行后生成 `Engine/Saved/Config/Windows/Manifest.ini` 会由 54 变 55 文件，交付前清 `Engine/Saved/`。
- **性能口径**：**打包版（13:44 Development 包）2×1080p 6 组合 6/6 达建议门槛**（High highway 90.4 / city 136.4 fps；Medium/Low 亦达标；1440×900 打包版 2× 同样达标）；Editor `-game` 1×25 s 数据保留作对照。**16:37/16:39 最终双包（含车流行为与重拍）未重跑 bench**；采样为追尾、无后视镜、默认 High/TAA；后视镜/第一人称单独基准、Shipping 候选包 bench、内存下限/低端显卡/Windows 10 兼容仍 `[待实测]`。
- **引导与设置已做（14:55），残项仍在**：首次 4 步欢迎引导（`onboarding`）与设置面板（`O`：画质低/中/高、主音量 0–100%，另有只读「驾驶座视角」「键位」说明）已完成并进两包；**仍无**：游戏内重看引导入口（删档或将 JSON `onboarding` 改 0 可重看）、分辨率/全屏设置、键位重绑定、鼠标灵敏度、语言/手柄设置、音量滑条以外的音频项；`F4` 面板仍仅键盘、鼠标不可点；引导仅一次性欢迎卡，无分步强制教学。
- **音效未人耳试听**：7 个程序化 WAV 加载正常（音频 7/7），但听感/响度平衡未真机试听；无音乐/电台。
- **内容缺口**：雪原/高原/梯田茶山未做；6 合同/6 货类（未达 ≥8 种货物）；多停靠点、随机事件未做；运河支线暂停迭代（小木船/蜿蜒水巷/连片瓦房改版未做）；跨海大桥/渔港未做。**AI 车流行为 v1 已做（跟驰/让行/后车跟随/对向避让 + 硬安全间距）；仍无红绿灯/路权/交叉口让行、交通碰撞惩罚（撞 AI 车不伤货/不计 Hit）、更多车型、刹车灯/车灯、变道超车；城市 16 辆城市车流与 12 辆路边停车仍静态布景。**
- **货损 v1 取舍**：单向模型（无回冷/温度曲线/冷机耐久/维修、无正向货损奖励）；急刹/急转/超速为确定性判定；运河满舵急停规则保留在支线；`hw_express` 归易碎但文案仍为「冷链急件」。
- **城市取舍**：建筑为顶点色盒体 + 发光窗格 + 招牌面片，无 LOD/碰撞；山海中心朝广场侧墙偏暗；江面为近似水材（无平面反射）；城市车流复用通用布局；49 盏无阴影点光仅城内生效。
- **旧问题仍在**：高速靠台镜头被雨棚部分遮挡（DEF-03）；无游戏内退出/重置存档入口（DEF-08）；第二辆车/司机/升级缺少可见差异（DEF-11）；车辆/船/建筑无物理碰撞，靠台为区域 + 低速 + `E`（DEF-14）；游戏内仍保留运河主菜单卡片（保留支线，仅商店/验收降权）。
- **文档同步**：README/ROADMAP/PERF_BENCH 已由 `6e4151a`（源码 `d3ae70a`）同步 M3.1 车流行为与 `traffic` 自检、16:37 Dev（54 文件 / 1001.2 MB）与 16:39 Shipping（39 文件 / 789.5 MB）重打包、75 张截图与运河降权；`docs/ASSET_SOURCES.md` 不变，本轮 5 个 release 文档同步。
- **版本/兼容**：0.9.0 为候选号；未进行平台后台、年龄分级、隐私政策/EULA 与商店素材制作。

---

## 开发中 / Roadmap（未包含在 0.9.0，不写成已交付）

> 以下按 `docs/ROADMAP_V2.md` §4/§7 与 2026-12-21 16:45 收尾盘点；任何一项在真正落地并通过 QA 前，都不应出现在商店页「已可玩」或更新日志「已新增/已修复」中。

### 正在收尾 / 待验证

- **Shipping 候选包收尾与最终验签**（M4.1/M5.1）：16:39 已最终重打包（`d3ae70a`，39 文件 / 789.5 MB）并实跑 `traffic`/`onboard`/`settings`/`cargo`/`shots` 通过；剩余在 Shipping 包上补跑 bench、干净机验证、最终签收与代码签名；14:56/14:59 旧包口径作废。
- **M3.1 车流行为二期（未做）**：红绿灯/路权/交叉口让行、交通碰撞惩罚（撞 AI 车伤货/计 Hit）、变道超车、刹车灯/车灯/转向灯、更多车型（轿车/厢式车以外）、城市 16 辆城市车流与 12 辆路边停车动态化、对向避让不再压路肩；`traffic` 自检纳入最终 Shipping 包回归与常设 QA。

- **M4.2 后续**：三桥 HISM/合批（702 组件）、建筑/船 LOD/实例化、后视镜降频/降分辨率（FP 另测）、TAA→TSR 评估、HISM 密度/LOD、`TruckTerrain` 阴影 A/B、canal 冷加载（仅历史/支线）。
- **M5.1/M5.2 发布工程**：Shipping 候选包 bench/干净机验证/签名与进一步瘦身、图标/启动画面、安装器；首次引导/设置面板已做（14:55），剩余设置增强：`F4` 面板鼠标可点、键位重绑定、鼠标灵敏度、分辨率/全屏 UI、语言/手柄、游戏内重看引导入口；人工 QA 清单执行与签收；`THIRD_PARTY_NOTICES`/Credits、EULA、隐私政策、年龄分级、定价/地区、崩溃收集、补丁流程、商店素材。
- **文档口径复核**：README/ROADMAP/PERF_BENCH 已由 `6e4151a` 对齐 M3.1 车流行为、16:37/16:39 重打包、75 张截图、运河降权、6 组合与 Development 打包版 2× 基线；后续补丁/发布时保持同步；14:56/14:59 旧包与 71 张口径作废。

### 规划中 / 未开始

- **M2.5 雪原 / 高原或梯田茶山**（≥1 个新地貌）。
- **M2.6 运河特色支线升级**：暂停迭代（用户决定）；是否恢复由后续决定。
- **M3.1 AI 车流升级**：更多车型、刹车灯、跟车/避让、高速/城市不同密度与速度。
- **M3.2 二期**：多停靠点、随机事件（修路/雾/检查站/路面颠簸）；更多货类（达到 ≥8 种）；回冷/温度曲线/冷机维修、正向货损奖励（设计文档 §9.3 备选）。
- **M3.4 反馈**：更完整的成就/里程碑提示、等级解锁反馈、结算页升级经验条。
- **M4.3 美术打磨**：高速服务区机位/雨棚、门架/路牌真实文字、路面湿度/积水、车漆/玻璃、天空/体积雾、城市建筑细节、AI 车/挂车模型；雨丝粒子/湿滑反光/真实车灯与路灯光源。
- **M4.4 代码重构收尾**：拆分巨型 cpp（GameMode/Truck/Canal/UI/City）、清理死代码/调试脚本（含 `artifacts/` 下临时脚本）。
- **M5.3 完整 QA**：自动演示回归 + 打包 exe 实跑 + 人工验收 + 多分辨率 + 长时运行。
- **M5.4 上架物料**：商店胶囊/Logo/预告片/Press Kit（文案草稿与清单已交付）。
- **M5.5 达到 ROADMAP §1 验收标准**：当前仍差 ≥8 货类、雪原等新地貌、设置/引导、Shipping/发布工程、打包版性能复测与人工 QA。
- **既有残项**：司机履历/等级、车辆涂装与车型差异（含第二辆车可驾驶/差异）、公司名自由输入、音效人耳试听调音、英文界面/本地化、手柄支持、Steam 成就/云存档等平台集成；离线贴图脚本迁 OFL 字体（可选）。

---

## 归档：0.2.0 Prologue（内部基线，非公开发布）

> 主菜单页脚曾标注 `PROLOGUE BUILD 0.2.0`，`DefaultGame.ini ProjectVersion` 曾为 0.2.0；0.9.0 已统一为 0.9.0。以下来自 README 与 ROADMAP 历史记录，未作为公开发布版本，也未打 git tag。

- **双篇章可玩**：公路篇 SH-0427（山路冷链重卡 + 13 m 冷藏半挂）与运河篇「枫桥号」午后航班（三桥 + 枫桥码头）；自动演示 `shots` 16 张。
- **第一人称座舱与镜头**：ETS2 式刚体驾驶室机位、三视角；后续加入实时虚拟后视镜 / 右键环视 / F4 调节。
- **程序化音效 7 件与 AI 车流**（12-21 00:55）：引擎/路噪/汽笛/水乡/摇橹/提示/点击；山路 8 辆、高速 12 辆。
- **山海高速 SH-EX**（12-21 00:55）：约 1.4 km 四车道高速替代路线，自动演示 `highway` 6 张。
- **当时尚未具备**：车库/合同/投资/成就/公司经营（M1）、天气时段（M2.1）、海岸公路（M2.2）、山海城（M2.3）、航线图（M2.4）、货损（M3.2）、性能与发布加固（M4/M5）；这些均在 0.9.0 中新增。
- **Web 原型**：仓库内 `src/`、`index.html` 等为早期 Web / Three.js 原型（冻结参考，不再开发，不进入 UE 发布包）。

---

## 维护约定（从下一次更新起）

1. 每个面向玩家的版本追加一节（新版本在上），标题格式 `## x.y.z — 名称（YYYY-MM-DD）`，并标注发布状态（公测 / EA / 正式）。
2. 只把已合并到 `main`、已打包并至少通过相关自动演示与冒烟/人工验收的改动写入「新增 / 修复」；未完成项放入「开发中 / Roadmap」。
3. 涉及数字（合同、奖励、成就、场景、截图数）时，先核对 `ShanhaiCareer.cpp`、`ShanhaiAuto.cpp`、`PERF_BENCH.md` 与实际目录/打包产物，再写文案。
4. 运河支线口径：在用户决定恢复前，对外主推 4 个卡车场景 + 6 合同；运河只作为保留内容一句话带过，不纳入验收与性能数字。
5. 发布前同步：`DefaultGame.ini` 版本号、主菜单页脚、exe 版本资源、`STORE_PAGE.md` 系统需求与状态、`RELEASE_CHECKLIST.md`、`docs/screenshots/` 与商店素材。
