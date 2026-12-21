# 《山海之间 / Shanhai Between》商店页文案包

> **版本口径**：Release Candidate **0.9.0**（2026-12-21 最终同步版）
> **事实基线**：`main` 收尾 **`6e4151a`**（源码 `d3ae70a`：M3.1 AI 车流行为 v1；含 `00bf872` 引导/设置；本文件同步后以新 commit 为准；M2.3 山海城、M3.1 车流行为、M3.2 货物完好度、M3.3 引导/设置、M4.1/M4.2 性能、M5.1 OFL/Shipping、M5.2 发布加固、运河支线降权）。最终两包（均源 `d3ae70a`）：**Development 便携包** `artifacts/package/Windows/Shanhai.exe`（**16:37 重打包**，105 s；**54 文件 / 1,049,788,395 B = 1001.2 MB** = Engine 26 + Shanhai 19 + 根 4 + Licenses 5；实跑 `traffic` 4 / `onboard` 2 / `settings` 3 / 删档后 `cargo` 9 / `shots` 8 / `cruise` 22 s 通过；运行一次会生成 `Engine/Saved/Config/Windows/Manifest.ini` 变 55 文件，交付前清 `Engine/Saved/`）与 **Shipping 候选发行包** `artifacts/package_shipping/Windows/Shanhai.exe`（**16:39 重打包**，99 s；**39 文件 / 827,867,300 B = 789.5 MB**；实跑 `traffic` 4 / `onboard` 2 / `settings` 3 / 删档后 `cargo` 9 / `shots` 8 通过；存档写 `%LOCALAPPDATA%\Shanhai\Saved\`）。两包均含 `Licenses/Fonts` 5 文件、`NOTICES.txt` 11,971 B 含 OFL、无旧字体，无 `artifacts/`/`Saved/`/`Engine/Saved/`、旧包目录已删。`docs/screenshots` **75 张**（01–70 + 27b + 新增 71–74 车流自检；56 张 canonical 于 16:19 刷新，66–70 引导/设置保留）。
> **当前状态**：**尚未公开发售**。主推 **4 个卡车场景**（山路冷链、山海高速、山海海岸、山海城·城市配送）+ **6 份合同** + **6 类货物/货物完好度** + **8 个成就**；**水乡运河「枫桥号」保留为支线内容，暂停迭代，不作为主打与验收口径**（商店页最多一句带过）。城市街区已可玩；**首次启动引导 + 设置面板（画质三档 / 主音量）已完成**；**AI 车流行为 v1（同向跟驰 / 前车让行 / 后车跟随 / 对向避让）已完成**；**Shipping 候选包已产出并实跑通过**；雪原/高原等新地貌、多停靠点、随机事件未做；安装器、图标、启动画面/签名与商店素材仍未完成。
> **使用说明**：一、二节为可直接复制到 Steam / itch.io 的文案；英文文案仅用于商店页/发行物料，**游戏内界面目前为简体中文**。`[待填]` 为必须由发布负责人替换的占位符；末尾「内部附录」只供团队核对，**粘贴到商店后台前删除**。

---

## 一、中文商店页（主文案）

### 1. 基本信息

| 字段 | 内容 |
|---|---|
| 游戏名 | **山海之间**（英文名：**Shanhai Between**） |
| 副标题 / 定位 | 公路模拟 · 不赶时间的两种远方（卡车主推：山路 / 高速 / 海岸 / 城市） |
| 类型 | 单人 · 休闲卡车驾驶模拟 + 轻度联运经营 + 货物完好度（易碎/温控） |
| 平台 | Windows 10 / 11 64 位（当前仅 Windows PC） |
| 引擎 | Unreal Engine 5.9 原生 C++ + Slate UI，DirectX 12 / Shader Model 6；TAA |
| 语言 | 界面与字幕：简体中文；英文商店文案见第二节（**英文界面未实装**） |
| 开发 / 发行 | Shanhai Workshop `[待确认发行主体与版权行]` |
| 公开仓库 | https://github.com/zunff/shanhai-between （开发留档；非客服渠道） |
| 发售状态 | Coming Soon / 抢先体验（Early Access）候选；**未发售** |
| 版本号 | 0.9.0（工程 `ProjectVersion` 与主菜单页脚 `PROLOGUE BUILD 0.9.0` 已统一） |
| 定价 | `[待定：建议人民币 ¥XX / 美元 $X.XX；请勿在定稿前公开]` |
| 预计发售 | `[待定：视 Shipping 候选包验证收尾、商店素材与人工验收进度公布]` |

### 2. 一句话卖点

> **四种路，一车货，一座慢慢长大的小车队：把冷链鲜货送进暮色里的云岭，把城配生鲜送过山海城的街灯——不赶时间的卡车驾驶与联运经营。**

**英文**：*Four roads, one load at a time: haul cold-chain freight into the hills at dusk, or thread a city run through the lights of Shanhai City — a calm trucking sim with a small logistics company to grow.*

### 3. 短描述（中文，≤300 字）

> 把冷链鲜货送进暮色里的山岭，把城配生鲜送过山海城的街灯。这是一款不赶时间的单人卡车驾驶与联运经营模拟：山路、高速、海岸、城市 4 条干线，6 份合同与易碎/温控货物，4 套时段天气，以及从接单、结算到升级、雇司机、扩车队的完整成长。开得稳，货才值钱。没有强制倒计时，只有风景、引擎声和一段刚刚好的路。另含水乡茶货保留支线。

（161 字，含标点；最终以平台字符计数为准。）

### 4. 长描述（中文）

#### 4.1 正文

**有些路，不必赶。**

黄昏的光从山海干线尽头的松林里斜过来，柏油路还留着白天的余温。13 米冷藏半挂在身后轻轻起伏，对向车道的灯一辆辆掠过。再往前，是云岭配送中心的卸货月台——把车停进金色泊位，拉上手刹，按 `E` 靠台，这一趟就算稳稳送达。

换一条路，海就在护栏外。红白灯塔立在礁石上，渔船亮起暖灯，落日把整片海面铺成金色。或者把车开进山海城：穿过「山海城」牌楼，经过市民广场和 58 米高的山海中心大厦，在信号灯路口右转上滨江大道，沿江开到滨江生鲜门店的城配月台。入夜后，街边橱窗、竖招、路灯与塔楼亮起，城市换了一副面孔。

《山海之间》是一款**单人、离线、慢节奏**的卡车驾驶与联运经营模拟。它不追求赛道成绩，也不拿倒计时催你：你可以沿着山路看树影，在海岸公路上把整片海收进后视镜，或者为了一个 S 评级把方向盘握得更稳一点。与此同时，一套轻量的联运经营系统会记住每一趟的用时、剐蹭、货物完好度与洁净抵达，让你用赚来的运费升级车辆、扩充车库、雇佣司机，把一家小车队慢慢经营起来。

> **另含**：水乡茶货支线（「枫桥号」运河航段，保留内容，暂停迭代；不影响主推的 4 个卡车场景与 6 份合同）。

#### 4.2 现在就能玩的 4 个卡车场景（6 份合同）

| 场景 | 线路与内容 | 行程 | 可接合同 |
|---|---|---|---|
| **山路冷链 SH-0427** | 驾驶「山海物流」深海蓝重卡 + 13 m 冷藏半挂，从海港冷链仓出发，穿过松、杉、枫香夹道的山路，驶向云岭配送中心。沿途有同向慢车与对向车流。 | 约 1.4 km，单程约 1–3 分钟 | 山路冷链 · 鲜货直达（¥2,100 起；温控 ≤58 km/h） |
| **山海高速 SH-EX** | 同一对场站之间的高速路线：双向四车道、中央隔离带、绿色门架路牌、成排路灯，车流更密。 | 约 1.4 km，单程约 1–3 分钟 | 高速急件 · 山海高速（限时 90 秒，提前 +¥280；易碎）；夜路建材 · 高速夜航（需 Lv.2，限时 80 秒，提前 +¥320；重货） |
| **山海海岸 SH-C1** | 沿既有地形东侧海崖而行：护栏外 16 m 即落崖入海，海面礁石上立着红白灯塔，近岸泊着带暖灯的渔船。落日、海风与波光一路相伴。 | 约 0.95 km，单程约 1–3 分钟 | 海岸专线 · 海风鲜运（¥2,300 起；温控 ≤58 km/h） |
| **山海城 · 城市配送 SH-CT** | 全程序化城市街区：中心大道两侧 35 个地块（骑楼商铺、雨棚、霓虹竖招、暖窗）、山海城牌楼、市民广场、58 m 山海中心大厦、信号灯路口、滨江大道与对岸天际线；16 辆城市车流、49 盏路灯、77 棵行道树。日景、夜街、夜江景各有味道。 | 约 0.92 km（HUD 显示 0.9 km），单程约 1–3 分钟 | 山海城配 · 早班鲜达（¥2,700 起；温控 + 易碎） |

> **保留支线**：水乡茶货 · 枫桥号（运河三桥，¥1,640 起；易碎）。该支线保留可玩，但本轮起暂停迭代，不纳入验收与性能口径；后续是否恢复投入另行决定。

#### 4.3 一圈完整的联运生活（核心循环）

1. **进车库**：主菜单按 `G`（或点右上角「进入联运车库」）进入**联运车库 / 合同市场**——左侧是公司调度台（营运资金、联运等级与 XP、车队、车库、司机、成就进度、经营纪要），右侧是今日可接的 6 份合同。
2. **挑一单**：用 `W/S`、数字键 `1–6` 或鼠标点选合同，「接单出发」。夜路建材需达到联运 Lv.2 才会解锁。
3. **上路**：重卡用 `WASD`/方向键控制油门、刹车/倒车与转向，`Space` 手刹；`F` 开启定速巡航（约 52 km/h，踩踏板/拉手刹或再按 `F` 取消）；`C` 或点右上角「C · 视角」切视角；`H` 鸣笛；`Esc` 或点右上角「Ⅱ」暂停。
4. **把货安稳送到**：留意 HUD 左下角的货物状态。急刹、急转、磕碰与持续超速都会扣货物完好度；把车停稳在金色泊位圈内按 `E` 靠台卸货。
5. **看结算**：结算页给出评级、用时、剐蹭次数、车况、燃油与**货物完好度**，以及本程运费的逐项拆解（含 `− N 货损`）。
6. **再投资**：回车库把赚到的钱花在动力、油箱、座舱舒适、第二车库、第二辆车或雇佣司机上，然后接下一单。
7. **看成长**：`A` / `Tab` 打开「成就与经营」，查看公司名片、经营统计、8 个成就进度与司机名册；`R` 打开 6 节点可点选的航线网络图；`T` 切换时段天气。
8. **自动存档**：资金、等级、合同完成记录、车辆、车库、司机、升级、成就、时段、品牌色与公司名都会自动写入本地 JSON 存档，并保留 `.bak` 备份；下次启动继续。

#### 4.4 货物完好度：开得稳，货才值钱

每趟运输的货物都有一个 **0–100 的货物完好度**（初始 100，只降不升，无回冷/修复）。不同合同拉不同的货：

| 货类 | 合同 | 怕什么 |
|---|---|---|
| **温控**（≤58 km/h） | 山路冷链（鲜货）、海岸专线（海货） | 持续超过 57.6 km/h 会按秒掉完好度（山路 −3.0%/秒、海岸 −2.4%/秒）；磕碰也扣 |
| **易碎** | 高速急件（急件） | 磕碰、急刹、急转 |
| **重货** | 夜路建材（建材） | 不易损：只有磕碰的基础 4 点伤害，急刹/急转/超速不扣 |
| **温控 + 易碎** | 山海城配（鲜配） | 既怕超速（−2.4%/秒），也怕急刹/急转/磕碰 |

**怎么扣：**
- **磕碰**：`4 + 16×易碎系数 + 10×温控系数`（山路 14、海岸 12、高速急件 20、水乡茶货 16.8、夜路建材 4、山海城配 17.6）。
- **急刹**：`6×易碎系数`（踩死刹车/行驶中拉死手刹，真实减速度 ≥7.5 m/s² 持续 0.30 秒；轻点刹车或低速停稳不算；巡航自动减速不算）。
- **急转**：`5×易碎系数`（横向加速度 ≥6.0 m/s² 持续 0.25 秒）。
- **持续超速**：温控货在安全速度 16.0 m/s（57.6 km/h，显示 58 km/h）以上时按秒扣 `3.0×温控系数`。
- 倒车、时间、里程、停靠不扣货；松油门只停止继续掉，不会回升。

**档位与扣款（只扣不加）：**

| 货物完好度 | 档位 | 结算影响 |
|---|---|---|
| ≥90 | **完好** | 不扣款 |
| 60–89 | **轻损** | 扣基础运费的 **10%**（山路 ¥168 / 高速急件 ¥210 / 水乡茶货 ¥128 / 夜路建材 ¥250 / 海岸 ¥190 / 山海城配 ¥220） |
| <60 | **重损** | 扣基础运费的 **25%**（山路 ¥420 / 高速急件 ¥525 / 水乡茶货 ¥320 / 夜路建材 ¥625 / 海岸 ¥475 / 山海城配 ¥550） |

- 评级同时看剐蹭与货损：取两者中更严重的一档。重损 → 「货损抵达」B；轻损 → 「微损抵达」A；其余沿用「丝滑抵达 / 稳稳抵达 / 平安抵达」。
- **洁净奖励、连洁、节能、车库分成、天气溢价、时效奖金的公式与语义不变**：连洁仍然只看是否 0 次剐蹭，急刹/超速不会打断连洁。
- HUD 左下状态卡实时显示「燃油 / 车况 / 货物」三行，货物条按完好（绿）/轻损（橙）/重损（红）变色，上方弹出告警（如「超速 · 限 58 km/h · 冷机升温 −3.0%/秒」）；结算页新增「货物 | 87% · 轻损」一行，有扣款时明细末尾追加「− 168 货损」。

> **实测样例（`-ShanhaiScript=cargo`，干净档，9 张截图 `55–63`）**：洁净山路 `¥2,260 / 货物 100%`；急刹高速急件 `¥3,060 / 94%（仍 S，无扣款）`；三撞高速急件 `¥1,975 / 40% 重损（−¥525，B 货损抵达）`；山路持续超速 `¥2,092 / 87% 轻损（−¥168，A 微损抵达）`。

#### 4.5 每一趟，钱是怎么算的

**本程运费 = 基础运费 + 洁净奖励 + 车库分成 + 天气溢价 + 时效奖金 + 节能奖金 + 连洁奖金 − 货损扣款**

- **基础运费**：按合同固定（¥1,280–¥2,500）。
- **洁净奖励**：`S`（0 次剐蹭/磕碰）拿合同洁净奖励全额；`A`（1–2 次）拿三分之一（整数除法）；`B`（≥3 次）没有。座舱舒适每级再 +8%。
- **车库分成**：拥有第二车库「云岭山麓车场」后，每单额外获得 `(基础运费 + 洁净奖励) × 8%`（四舍五入）。
- **天气溢价**：在**阴雨**或**夜晚**时段出车，基础运费 +10%（四舍五入）。
- **时效奖金**：限时合同提前送达才有——高速急件 90 秒内 +¥280，夜路建材 80 秒内 +¥320。超时不扣款，只失去奖金，结算页会提示「超时未获时效奖」。
- **节能奖金**：重卡行程结束时油箱剩余 ≥78%，+¥120。
- **连洁奖金**：连续 0 剐蹭抵达，每连 +¥40，5 连封顶 +¥200；任何一次剐蹭清零重计。
- **货损扣款**：见 §4.4，按货物完好度档位扣基础运费的 10% 或 25%。
- **司机被动收入**：每雇佣一名司机，每趟结算额外 +¥260（最多 3 名，合计 +¥780/趟），单独计入可用资金，不占本程运费合计。
- **经验与等级**：每趟获得 `100 + 洁净 80 + 里程 km×20 + 高速场景 20` 点 XP；升级所需 XP 为 `600 × 当前等级`（Lv.1→2 需 600，Lv.2→3 需 1,200，以此类推）。

**6 份合同一览**

| 合同 | 货物（货类） | 线路 | 里程 | 基础运费 | 洁净奖励（S） | 展示总价 | 轻损 / 重损扣款 | 特殊规则 |
|---|---|---|---|---|---|---|---|---|
| 山路冷链 · 鲜货直达 | 冷链鲜货 12.4 t（温控 ≤58） | 山路 SH-0427 | 约 1.4 km | ¥1,680 | ¥420 | ¥2,100 | ¥168 / ¥420 | — |
| 高速急件 · 山海高速 | 冷链急件 12.4 t（易碎） | 高速 SH-EX | 约 1.4 km | ¥2,100 | ¥480 | ¥2,580 | ¥210 / ¥525 | 限时 90 秒 · 提前 +¥280 |
| 水乡茶货 · 枫桥号（保留支线） | 明前茶与瓷罐（易碎） | 运河 · 枫桥号 | 约 0.66 km | ¥1,280 | ¥360 | ¥1,640 | ¥128 / ¥320 | 保留支线 · 暂停迭代；无节能奖 |
| 夜路建材 · 高速夜航 | 钢构件与防水卷材（重货） | 高速 SH-EX | 约 1.4 km | ¥2,500 | ¥520 | ¥3,020 | ¥250 / ¥625 | 需 Lv.2；限时 80 秒 · 提前 +¥320 |
| 海岸专线 · 海风鲜运 | 冰鲜海货 8.6 t（温控 ≤58） | 海岸 SH-C1 | 约 0.95 km | ¥1,900 | ¥400 | ¥2,300 | ¥190 / ¥475 | — |
| 山海城配 · 早班鲜达 | 城配生鲜 9.2 t（温控+易碎 ≤58） | 城市 SH-CT | 约 0.92 km | ¥2,200 | ¥500 | ¥2,700 | ¥220 / ¥550 | 无时限；城市街区/路口/夜街 |

**车库里的 5 个投资入口（新档启动资金 ¥17,156）**

| 按键 | 项目 | 价格 | 效果 |
|---|---|---|---|
| `Z` | 动力升级 | ¥3,200 / ¥5,200 / ¥7,800（Lv.1→3） | 极速与加速每级 +8% |
| `X` | 油箱扩容 | ¥1,800 / ¥2,800 / ¥4,200（Lv.1→3） | 油耗每级 -10%，更容易守住 ≥78% 的节能奖门槛 |
| `C` | 座舱舒适 | ¥2,600 / ¥4,200 / ¥6,400（Lv.1→3） | 洁净奖励每级 +8% |
| `V` | 第二车库 · 云岭山麓车场 | ¥15,000 | 所有合同结算 +8% 车库分成；推进「车队初成」；地图节点显示金色 P2 徽标 |
| `V`（购入车库后自动切换） | 第二辆车 SH-0421 强化重卡 | ¥22,000 | 车队扩编至 2 辆（车队与成就层面的收藏成长，不改变驾驶手感） |
| `B` | 雇佣司机 | ¥6,000 / 名，最多 3 名 | 每趟被动收入 +¥260 / 名（最高 +¥780 / 趟） |

> 资金不足、已满级、已购或司机满员时，车库顶部会给出提示（Toast），不会扣款。全部投资合计 ¥93,200。

**8 个成就（联运里程碑）**

| 成就 | 达成条件 |
|---|---|
| 首单启程 | 完成第一趟运输 |
| 零剐蹭 × 5 | 零剐蹭抵达 5 次 |
| 高速初体验 | 完成一趟山海高速 |
| 三桥零磕碰 | 运河三桥零磕碰抵达枫桥码头（保留支线内容） |
| 联运新星 Lv.5 | 联运等级达到 Lv.5 |
| 车队初成 | 拥有第二车库或第二辆车 |
| 资产五万 | 营运资金达到 ¥50,000 |
| 老司机 × 10 趟 | 累计完成 10 趟运输 |

> 说明：成就体系仍为 8 个；其中「三桥零磕碰」对应保留的水乡支线，不在本轮主线验收范围内。新档 0/8，开发档可达 8/8。

#### 4.6 能感受到的细节

- **四种路况、四种心情**：山路林带、高速门架与路灯、海岸灯塔与落日海面、城市街灯与滨江夜景；从黄昏、正午、阴雨到蓝调月夜。
- **有行为的 AI 车流 v1**：山路/海岸/城市 8 辆（3 同向慢车 + 5 对向）、山海高速 12 辆（同向快/慢双车道 + 对向）；**同向跟驰**（前车 <34 m → 跟随，硬间距 7.2 m）、**前车让行**（玩家贴近所在车道时前车加速匹配玩家速度、保持约 26 m、硬下限 9.2 m、向路侧让 ≤0.9 m，并级联让行链）、**后车跟随**（玩家后方来车约 17 m 跟车、玩家刹停随停、硬下限 15.5 m）、**对向避让**（玩家在对向车道时 72 m 外平滑外摆：高速内道 -2.35→-6.1、外道 -6.2→-8.8，非高速 -1.85→-4.8；不切入未避让的外侧对向车，错过后回归）；回绕重置、加速度限幅 4.5/6.5 m/s²、不倒退。`-ShanhaiScript=traffic` 4 阶段自检 PASS（`minGapPlayer=25.94 / minLatPlayer=3.00 / overlapsPlayer=0 / minGapCarCar=27.60 / overlapsCarCar=0 / minGapOncoming=0.01 / overlapsOncoming=0 / yields=4 / evades=10`；截图 71–74）。
- **三种视角，随时切换**：追尾（越过车头看路）、侧后近景（欣赏车头与挂车涂装）、第一人称驾驶室（ETS2 式座舱机位，FOV 默认 80°）；`C` 键或点右上角「C · 视角」按钮，按钮悬停高亮。
- **实时虚拟后视镜**：第一人称下左右两颗实时镜面，随 FOV 自动贴边，能看到挂车侧面与后方车道；按住鼠标右键拖动可自由环视，松开自动回正。
- **F4 驾驶座调节**：FOV、座椅前后/高低/左右、视线俯仰与水平锁定；`R` 恢复默认；F4 设置保存在本地 `shanhai_cockpit.txt`，画质/主音量在设置面板并存档。
- **首次上手引导**：全新存档（或旧档尚未看过）首次进入主菜单时弹出「欢迎加入山海联运」欢迎卡，4 步讲清上手路线——进车库接合同 → 上路驾驶与巡航 → 结算与货损 → 投资与成就；按 `Enter`/`Space` 或点「开始联运」关闭并写入存档 `onboarding:1`，按 `G` 可直接进入车库。引导显示时其他菜单键被抑制；看过后不再自动弹出（无游戏内重看入口；删档或将存档 `onboarding` 改回 0 可重看）。
- **设置面板（`O`）**：主菜单或暂停页按 `O`，或点右上「O · 设置（画质 / 音量）」胶囊打开：**画质预设 低 / 中 / 高**（默认高，切换即时生效并写档）；**主音量 0–100%**（10% 步进，写档，驾驶中 `M` 同步切换）；`W/S` 选行、`A/D` 调整、鼠标点胶囊/音量条/返回、`Esc`/`O` 关闭；底部「驾驶座视角」「键位」为只读说明（F4 可调 FOV/座椅；键位重绑定暂未支持）。
- **定速巡航**：车速高于约 14 km/h 后按 `F` 开启，自动保持约 52 km/h（动力升级后略高），HUD 速度表上方亮起「自动巡航」徽标；`W`/`S`/`Space` 或再按 `F` 取消；车速过低按 `F` 会提示「车速过低」。
- **四套时段 / 天气**：车库按 `T` 或点「时段 · 黄昏 T」胶囊，在 **黄昏（默认）→ 正午 → 阴雨 → 夜晚** 间循环；车库与之后进入的场景立即沿用；阴雨/夜晚出车基础运费 +10%。
- **两套声音世界**：重卡有随速度/油门变化的引擎声与路噪、双音汽笛、靠台/结算提示音与 UI 点击音。共 7 个程序化合成音效（无音乐/电台）；主音量可在设置面板 0–100% 调整（驾驶中 `M` 也可循环切换同步写档）。
- **模块化自建美术**：重卡（牵引车 47 件 + 挂车 46 件 + 驾驶室内舱 36 个模块）、江南建筑/三桥/物流场站/植被均以 Blender 脚本或程序化 C++ 生成；山海城为全程序化街区 + 44 格 CJK 招牌图集（4096×2560）+ 新材质 `M_CitySigns` / `M_CityGlow`。
- **可点选的航线网络图**：6 节点 / 5 线路 / 6 份合同胶囊，显示距离、价格、等级限制与已完成次数；`1–6` 或鼠标点站点/胶囊直接接单；已购第二车库时云岭配送中心与山海城·中心仓旁显示金色 **P2** 徽标。
- **本地存档加固**：原子写（`.tmp` → 替换主档）、有效旧档轮转 `.bak`、损坏内容留存 `.corrupt`、主档损坏时自动从 `.bak` 恢复并在主菜单提示；旧版 `shanhai_save.txt` 仍可迁移。
- **公司个性化（预设）**：在「成就与经营」按 `N` 切换品牌色（山海橙 / 雾青 / 松绿），按 `M` 切换公司名（山海联运 / 云岭冷链 / 海港急送）。

#### 4.7 这个版本里还没有的东西

为了避免误解，以下内容**不在 0.9.0 当前可玩版本内**，请不要把它们当作已上线功能：

- **雪原 / 高原 / 梯田茶山**等新地貌；跨海大桥、渔港小镇。
- **水乡运河支线暂停迭代**：运河三桥与「枫桥号」作为保留内容仍可游玩，但不再投入新内容，也不在本轮验收与性能口径内；小木船/蜿蜒水巷/连片瓦房改版未做。
- **多停靠点、随机事件**（修路、雾、检查站、路面颠簸）；货物只有 6 类（未达「≥8 种货物」的长期目标）；货损为单向模型（无回冷/温度曲线/冷机维修，无正向货损奖励）。
- **交通规则 / AI 车流 v2 未做**：暂无红绿灯、路权、交叉口让行与交通碰撞惩罚（玩家碰到 AI 车不扣货损、不计剐蹭/Hit）；仍 2 种车型（轿车/厢式车）、无刹车灯/车灯、无变道超车；对向避让为紧急避让，会压外侧车道/路肩；城市 16 辆城市车流与 12 辆路边停车仍为静态布景（通用 8 辆 AI 按新规则）。
- **音乐 / 电台 / 配音 / 多语言界面**：只有 7 个程序化合成音效（尚未人耳试听调校），界面为简体中文。
- **设置面板目前只覆盖画质预设（低/中/高）与主音量**：没有分辨率/全屏切换、键位重绑定、鼠标灵敏度、语言或手柄设置界面；F4 驾驶座面板仍仅键盘操作（鼠标不可点）；也无游戏内「重看引导」入口（删档或将存档 `onboarding` 改 0 可重看）。
- **手柄 / 方向盘外设**；全屏/分辨率切换界面（默认窗口化，支持窗口缩放）。
- **可切换驾驶的第二辆车 / 车辆涂装与车型差异 / 司机履历与等级**：第二辆车 SH-0421 目前是车队与成就层面的扩编。
- **多人在线、云存档、Steam 成就 / 排行榜 / 创意工坊**：当前为纯单机离线，成就仅记录在本地存档。
- **雨丝粒子、湿滑反光、真实车灯照明**：阴雨与夜晚目前是光照、雾、天空光、曝光与后处理层面的氛围预设。
- **安装器 / 图标 / 启动画面 / 代码签名**：Shipping 候选发行包已产出（39 文件 / 789.5 MB）并实跑通过，但仍为免安装便携包；无安装器、自定义图标/启动画面与代码签名，商店素材未做。

#### 4.8 适合谁，不适合谁

**可能会喜欢**：喜欢慢节奏驾驶、看风景、听引擎声与路噪的人；喜欢 ETS2 式“接单—送货—升级—再出发”循环，但不想被疲劳驾驶、罚款和复杂模拟参数压住的人；喜欢黄昏公路、海岸灯塔与城市夜街氛围的人；每天只有 10–30 分钟碎片时间、想开一趟就下线的人。

**可能不适合**：期待开放世界自由漫游、密集城市生活、真实交通规则与 AI 让行的人；期待硬核模拟（手动挡、油耗与维修账单、轮胎与悬挂调校）的人；期待多人联机、长剧情或大量货物/随机事件的人；对画面拟真度、手柄/多语言支持有要求的人。

#### 4.9 标签建议（Steam 搜索标签）

**核心（必选 5–6 个）**：`驾驶`（Driving）、`模拟`（Simulation）、`休闲`（Casual）、`放松`（Relaxing）、`氛围`（Atmospheric）、`单人`（Singleplayer）

**扩展（按标签库实际可用项挑选 5–8 个）**：`独立`（Indie）、`汽车模拟`（Automobile Sim）、`载具`（Vehicles）、`经济`（Economy）、`探索`（Exploration）、`第一人称`（First-Person）、`第三人称`（Third-Person）、`短时长`（Short）、`抢先体验`（Early Access，按最终发售形态勾选）

**不建议使用**：`开放世界`、`写实`、`拟真`、`多人`、`大型多人在线`、`沙盒`、`基地建设`、`恐怖`、`动作`、`竞速`（本作不以竞速为核心）、`汽车维修`、`农场`、`行船/航海`（运河仅为保留支线，不是卖点）。

> 标签以 Steamworks 后台实际可选的本地化标签为准；itch.io 可用 `driving`、`truck-simulator`、`simulation`、`relaxing`、`atmospheric`、`singleplayer`、`indie`、`driving-simulator`。

#### 4.10 系统需求（已按 Editor + 打包版 2×1080p 实测回填；Shipping 候选包已产出，Shipping 版 bench 仍待跑）

| 项目 | 最低配置 | 推荐配置 | 依据 / 状态 |
|---|---|---|---|
| 操作系统 | Windows 10 64 位 | Windows 11 64 位 | 目标口径；实际基准与打包版验证在 Windows 11 企业版（10.0.26300）完成；Windows 10 未单独实测 `[待实测]` |
| 处理器 | 4 核 x86-64（基准机：Intel Core i3-14100F，4 核 / 8 线程） | `[待实测]` | i3-14100F 下 1080p High 达门槛；更低端 CPU 未测 |
| 内存 | 16 GB（基准机实测配置） | 16 GB | 8 GB 及以下未测 `[待实测]` |
| 显卡 | 支持 DirectX 12 / Shader Model 6 的独立显卡（基准机：NVIDIA GeForce RTX 3050 Laptop 6 GB，驱动 32.0.16.2147） | `[待实测]` | 关闭 Lumen / 虚拟阴影 / Nanite，默认 High 档；核显与老显卡未测 |
| 存储空间 | 约 0.8 GB 可用空间（Shipping 候选发行包：39 文件 / **789.5 MB**；Development 便携包 54 文件 / 1001.2 MB 作调试/对照；Dev 运行后生成 `Engine/Saved` 清单文件 +1，交付前清理） | 约 1.0 GB 可用空间 | Shipping 候选包已实测 789.5 MB（较 Development 减重约 212 MB）；安装/更新后的最终占用 `[待实测]` |
| DirectX | DirectX 12（SM6） | DirectX 12（SM6） | `DefaultEngine.ini` 目标 RHI 为 DX12 |
| 网络 | 不需要（离线单机） | — | 无联机、无在线账号、无遥测 |
| 输入设备 | 键盘 + 鼠标 | 键盘 + 鼠标 | 不支持手柄；鼠标用于菜单、HUD 视角/暂停按钮与第一人称右键环视 |
| 显示 | 1440×900 窗口化默认；可缩放；1920×1080 已实测 | 1920×1080 | 无全屏/分辨率设置界面；可用启动参数指定窗口尺寸；`-ShanhaiQuality=low\|medium\|high` 切画质档（默认 High） |

> **性能口径（如实说明）**：以下为 **打包 exe 2×1080p 正式基线**（`artifacts/ue/pkg3-bench-1080p.log`；1920×1080、highway/city × High/Medium/Low × **2 repeats × 25 s** = 12 次采样、追尾、无后视镜、默认 High/TAA）：High 档 **高速 90.4 fps / 1% low 81.1 / p99 12.19 ms**，**城市 136.4 / 120.0 / 8.15 ms**；高速 Medium 135.5 / Low 216.0，城市 Medium 168.0 / Low 226.0；建议门槛 High 60/30/40、Medium 90/45/25、Low 120/60/17，**6/6 组合达标**。1440×900 打包版 2×6 组合同样全部过门槛（highway High 112.5/112.6、city High 126.9/140.7）。对照：Editor `-game`、1×25 s 的 6 组合为 highway High 91.3 / city 138.4 fps（`PERF_BENCH.md` §8.7）；优化前 9 组含 canal 的 §8.6 数据仅作历史。**打包版基线取自 13:44 Development 便携包；Shipping 候选包（789.5 MB）已产出并实跑 `shots`/`cargo`/`garage` 与存档闭环通过，但尚未单独跑 bench**；上表「最低/推荐」中内存下限、低端显卡与 Windows 10 兼容性仍标 `[待实测]`；旧运河基准（High 94.7 fps）仅历史存档，不计入验收。

#### 4.11 Coming Soon / 抢先体验（Early Access）说明

**建议的商店页可粘贴文案：**

> **为什么先以 Coming Soon / 抢先体验形式与大家见面？**
> 《山海之间》现在已经有了一套完整可玩的卡车运输体验：山路、高速、海岸、城市 4 条线路，6 份合同，易碎/温控货物完好度，4 套时段天气，以及从接单、驾驶、结算到投资、扩编的联运经营。我们想把这份已经能跑通的手感先交给玩家，听听大家对驾驶节奏、镜头、货损反馈和经营曲线的真实意见，同时继续打磨性能、设置与更多内容。
>
> **抢先体验期间，你可以期待：**
> - 现在就能玩到的 4 条卡车干线（含山海城城市配送）与保留的水乡支线；
> - 后续新的地貌、合同与玩法更新（雪原/高原、更多货类、多停靠点、随机事件、车流行为等）；
> - 以更新日志为准的持续修复与优化。
>
> **抢先体验与 1.0 的差别：** 当前版本不含雪原/高原、更多货类、多停靠点与随机事件；**AI 车流已有行为 v1（同向跟驰、前车让行、后车跟随、对向避让 + 硬安全间距）**，但仍无红绿灯/路权/交叉口让行、交通碰撞惩罚、变道超车、更多车型或刹车灯/车灯；已具备首次启动引导与设置面板（画质三档 / 主音量），但尚无分辨率/全屏、键位重绑定与手柄设置；Shipping 候选发行包已产出并实跑通过；安装器、图标、代码签名与商店素材仍在制作中。我们会在每次更新中如实说明新增了什么、还缺什么，不会把规划中的内容写成已上线。
>
> **价格：** 抢先体验期间的价格与正式版调价策略 `[待定：由发行负责人确认后填写]`。

**内部发布口径（不要直接粘贴到商店页）：**

- 当前是「内容与循环完整的可玩版本（Vertical Slice+，已含城市/货损/性能基线/发布加固/首次引导与设置/AI 车流行为 v1）」。发布阻塞级缺陷 DEF-01/02/04/05 已清零，字体合规已解除，Editor 1×25 s 与**打包版 2× 复测（1080p）均 6/6 达标**；**Shipping 候选包（16:39；39 文件 / 789.5 MB）与 Development 包（16:37；54 文件 / 1001.2 MB）均已最终重打包（源 `d3ae70a`）并实跑 `traffic` 4 / `onboard` 2 / `settings` 3 / `cargo` 9 / `shots` 8（Dev 另 `cruise` 22 s）通过**；游戏内可感功能缺口基本清零（引导、设置、车流行为 v1 已做；仍缺 F4 鼠标、键位重绑定、红绿灯/碰撞惩罚等细节）。但人工 QA 未执行、安装器/图标/签名/Shipping bench/商店素材与发行后台未准备，**仍不建议直接公开发售**；可先开 Coming Soon 页并完成发布工程收尾。
- **运河口径**：用户已明确「运河/船先不做了」——保留为支线内容，不投入、不纳入验收与性能口径；`shots` 只跑卡车山路 8 张、`cruise` 仅卡车、`bench` 只跑 highway/city 6 组合；`docs/screenshots/09–16` 为保留支线历史图，不再由脚本生成。商店页/截图/预告片/标签均不得把运河当主打。
- 当前有两套便携包（均源 `d3ae70a`）：**Shipping 候选发行包** `artifacts/package_shipping/Windows`（16:39；39 文件 / 789.5 MB；实跑 `traffic` 4 / `onboard` 2 / `settings` 3 / `cargo` 9 / `shots` 8；无安装器/图标/签名；实跑无日志属正常；存档在 `%LOCALAPPDATA%\Shanhai\Saved\`）与 **Development 便携包** `artifacts/package/Windows`（16:37；54 文件 / 1001.2 MB；2×1080p 基线取自该包；实跑 `traffic` 4 / `onboard` 2 / `settings` 3 / `cargo` 9 / `shots` 8 / `cruise` 22 s；实跑后 `Engine/Saved` 清单会多 1 文件，交付前清）；两包 exe 文件版本资源仍非 0.9.0（DEF-19），与游戏内 0.9.0 不一致，属发布工程待清理项；商店素材仍未制作。

#### 4.12 社区与联系方式（占位，上架前替换）

| 用途 | 占位 / 说明 |
|---|---|
| 公开开发仓库 | https://github.com/zunff/shanhai-between （可查看路线图、更新日志与资产来源；不作为客服工单入口） |
| 官方 QQ 群 / Discord | `[待填：链接或群号]` |
| Bilibili / 小红书 / X / YouTube | `[待填：账号链接]` |
| 支持邮箱（Bug 反馈 / 存档问题） | `[待填：support@example.com]` |
| 媒体与内容创作者联络 | `[待填：press@example.com]` |
| 媒体资料包（Press Kit） | `[待建：Logo、截图、预告片、事实清单]` |
| 隐私政策 / 用户协议 | `[待建：链接；见 RELEASE_CHECKLIST.md]` |

---

## 二、English Store Copy

### 1. Basic info

| Field | Value |
|---|---|
| Title | **Shanhai Between** (Chinese title: 山海之间) |
| Subtitle / positioning | A slow trucking sim — four roads, one load at a time |
| Genre | Single-player casual truck driving simulation with light logistics management and cargo integrity (fragile / temperature-controlled freight) |
| Platform | Windows 10 / 11, 64-bit (Windows PC only at launch) |
| Engine | Unreal Engine 5.9, native C++ and Slate UI, DirectX 12 / Shader Model 6; TAA |
| Languages | In-game interface: Simplified Chinese only in 0.9.0. Store copy is available in English; **an English in-game UI is not implemented yet**. |
| Developer / Publisher | Shanhai Workshop `[publisher / copyright line to be confirmed]` |
| Public repository | https://github.com/zunff/shanhai-between (dev archive, not a support desk) |
| Release status | Coming Soon / Early Access candidate — **not released yet** |
| Version | 0.9.0 (`ProjectVersion` and the main-menu footer `PROLOGUE BUILD 0.9.0` now match) |
| Price | `[TBD — to be confirmed by release owner]` |
| Release date | `[TBD]` |

### 2. Tagline

> **Four roads, one load at a time: carry cold-chain freight into the hills at dusk, or thread a city run through the lights of Shanhai City — a calm trucking sim with a small logistics company to grow.**

### 3. Short description (English, ≤300 characters)

> Haul cold-chain freight through amber forest, expressway, coast and neon-lit city streets. Four truck routes, six contracts, fragile and temperature-controlled cargo, changing weather and a light logistics career. Drive smoothly — your cargo is worth more intact. No forced countdowns.

*(285 characters including spaces; trim the last sentence if the storefront counts differently. Canal is a retained side route and is intentionally not promoted here.)*

### 4. Long description (English)

#### 4.1 Body

**Some roads are not meant to be rushed.**

At dusk, the last golden light slips through the pines at the end of the Shanhai mountain trunk road. Behind you, a 13-metre refrigerated trailer settles gently on its air suspension. Oncoming headlights drift past one by one. Ahead is the loading bay at Yunling Distribution Centre. Roll into the golden bay, come to a stop, and press `E` to dock and unload.

Take another road and the sea is just beyond the guardrail: a red-and-white lighthouse on the rocks, a lantern-lit fishing boat, and the whole sea turned gold by the setting sun. Or drive into Shanhai City — through the city gate arch, past Citizens' Square and the 58-metre Shanhai Centre tower, right at the signalised intersection onto Binjiang Avenue, and along the river to the fresh-food store's delivery dock. After dark, shop windows, vertical neon signs, streetlights and tower crowns come alive.

**Shanhai Between** is a single-player, offline, unhurried trucking and logistics simulation. There is no race clock pushing you. You can watch the shadows on the mountain road, keep a whole sunlit sea in your mirrors, or simply hold the wheel a little steadier for an S rating. Alongside the driving, a light logistics career remembers every run's time, scrapes, cargo integrity and clean arrivals, letting you spend your freight earnings on upgrades, a second garage, a second truck and hired drivers.

> **Also included:** a water-town tea cargo side route (the *Fengqiao* canal voyage), kept as legacy content and paused for now. It is not the focus of this release and does not affect the four truck routes or the six contracts.

#### 4.2 Four playable truck routes today (six contracts)

| Route | What it is | Length | Contracts |
|---|---|---|---|
| **Mountain Cold-Chain SH-0427** | Drive the deep-blue "Shanhai Logistics" tractor and 13 m refrigerated trailer from the Harbour Cold-Chain Depot through pine, fir and maple forest to Yunling Distribution Centre, with slower traffic ahead and oncoming cars. | Approx. 1.4 km, about 1–3 minutes one way | Mountain Cold-Chain — Fresh Direct (from ¥2,100; temperature-controlled ≤58 km/h) |
| **Shanhai Expressway SH-EX** | An expressway between the same two depots: two lanes each way, a concrete central divider, green overhead gantries, rows of streetlights and denser traffic. | Approx. 1.4 km, about 1–3 minutes one way | Express Parcels — Shanhai Expressway (90 s limit, +¥280 early bonus; fragile); Night Construction Run (requires Lv.2, 80 s limit, +¥320 early bonus; heavy freight) |
| **Shanhai Coast SH-C1** | Follow the sea cliffs east of the existing terrain: the sea drops away just 16 m beyond the guardrail, with a red-and-white lighthouse on a reef and a lantern-lit fishing boat moored near shore. Sunset, sea breeze and glittering water all the way. | Approx. 0.95 km, about 1–3 minutes one way | Coastal Line — Fresh from the Sea (from ¥2,300; temperature-controlled ≤58 km/h) |
| **Shanhai City — City Delivery SH-CT** | A fully procedural urban district: 35 blocks along Central Avenue (arcade shops, awnings, vertical neon signs, warm windows), the Shanhai City gate arch, Citizens' Square, the 58 m Shanhai Centre tower, a signalised intersection, Binjiang Avenue and a far-bank skyline; 16 city traffic vehicles, 49 streetlights, 77 street trees. Day, night-street and night-river views each have their own mood. | Approx. 0.92 km (HUD shows 0.9 km), about 1–3 minutes one way | Shanhai City Run — Morning Fresh (from ¥2,700; temperature-controlled + fragile) |

> **Retained side route:** Water-Town Tea Cargo — *Fengqiao* (three canal bridges, from ¥1,640; fragile). It remains playable but is paused for iteration and is not part of this round's acceptance or performance scope.

#### 4.3 The loop: a small logistics company, one run at a time

1. **Enter the garage.** Press `G` (or the garage button) to open the dispatch desk and contract board: funds, company level and XP, fleet, garages, drivers, achievement progress, 6 available contracts.
2. **Pick a contract.** Use `W/S`, number keys `1–6` or the mouse, then depart. Night Construction unlocks at company Lv.2.
3. **Drive.** `WASD` / arrow keys for throttle, brake/reverse and steering; `Space` for the handbrake; `F` toggles cruise control (around 52 km/h; cancel with a pedal, the handbrake or `F` again); `C` or the top-right "C · 视角" button cycles views; `H` sounds the horn; `Esc` or the top-right pause button pauses.
4. **Deliver the cargo intact.** Watch the cargo status at bottom-left of the HUD: hard braking, sharp turns, scrapes and sustained overspeed all reduce cargo integrity. Stop inside the golden bay ring and press `E` to unload.
5. **Read the settlement.** The result page shows your rating, time, scrapes, truck condition, fuel and **cargo integrity**, plus an itemised breakdown of the run's pay (including `− cargo loss` when applicable).
6. **Reinvest.** Spend earnings in the garage on power, fuel-tank capacity, cab comfort, a second garage, a second truck or hired drivers — then take the next job.
7. **Watch the company grow.** `A` / `Tab` opens Achievements & Operations: company profile, statistics, 8 achievements and a driver roster. `R` opens the clickable 6-node route map; `T` cycles the time-of-day / weather preset.
8. **Autosave with backup.** Funds, level, completed contracts, fleet, garages, drivers, upgrades, achievements, weather, brand colour and company name autosave to a local JSON file with a `.bak` backup and corruption recovery; the next launch picks up where you left off.

#### 4.4 Cargo integrity: drive smoothly, and the load is worth more

Every run carries cargo with a **0–100 integrity score** (starts at 100, only decreases; no cooling/recovery). Different contracts carry different cargo:

| Cargo class | Contracts | What hurts it |
|---|---|---|
| **Temperature-controlled** (≤58 km/h) | Mountain Cold-Chain (fresh goods), Coastal Line (seafood) | Sustained speed above 57.6 km/h drains integrity per second (Mountain −3.0%/s, Coast −2.4%/s); scrapes also hurt |
| **Fragile** | Express Parcels (parcels) | Scrapes, hard braking, hard cornering |
| **Heavy freight** | Night Construction (building materials) | Hard to damage: only the base 4 points from a scrape; braking, cornering and overspeed do not hurt it |
| **Temperature-controlled + fragile** | Shanhai City Run (fresh city deliveries) | Both overspeed (−2.4%/s) and hard braking/cornering/scrapes |

**Damage rules:**
- **Scrape:** `4 + 16 × fragility + 10 × temperature sensitivity` (Mountain 14, Coast 12, Express Parcels 20, Water-Town Tea 16.8, Night Construction 4, Shanhai City 17.6).
- **Hard braking:** `6 × fragility` — full brake (or pulling the handbrake while moving) with real deceleration ≥7.5 m/s² for 0.30 s; gentle braking or low-speed stops do not count, nor does cruise-control auto-braking.
- **Hard cornering:** `5 × fragility` — lateral acceleration ≥6.0 m/s² for 0.25 s.
- **Sustained overspeed:** temperature-controlled cargo above 16.0 m/s (57.6 km/h, shown as 58 km/h) loses `3.0 × temperature sensitivity` per second.
- Reversing, time, distance and stopping do not hurt cargo; easing off the throttle only stops further loss — integrity never recovers.

**Grades and deductions (deduct only; no cargo bonus):**

| Cargo integrity | Grade | Settlement effect |
|---|---|---|
| ≥90 | **Intact** | No deduction |
| 60–89 | **Light damage** | Deduct 10% of base freight (Mountain ¥168 / Expressway Express ¥210 / Water-Town ¥128 / Night Construction ¥250 / Coast ¥190 / City ¥220) |
| <60 | **Heavy damage** | Deduct 25% of base freight (Mountain ¥420 / Expressway Express ¥525 / Water-Town ¥320 / Night Construction ¥625 / Coast ¥475 / City ¥550) |

- The final rating takes the worse of scrapes and cargo damage: heavy damage → "货损抵达" (Cargo-Loss Arrival), grade B; light damage → "微损抵达" (Light-Damage Arrival), grade A; otherwise the original titles remain.
- **Clean bonus, clean streak, eco bonus, garage share, weather premium and time bonus are unchanged in formula and meaning.** The clean streak still depends only on zero scrapes; hard braking or overspeed does not break it.
- The HUD's bottom-left status card shows **Fuel / Condition / Cargo**; the cargo bar turns green / orange / red, and an alert pill appears (e.g. "Overspeed · limit 58 km/h · reefer warming −3.0%/s"). The result page adds a `Cargo | 87% · Light damage` row and appends `− 168 cargo loss` to the breakdown when a deduction applies.

> **Measured examples (`-ShanhaiScript=cargo`, fresh save, 9 screenshots `55–63`):** clean Mountain run `¥2,260 / 100%`; hard-braked Expressway Express `¥3,060 / 94%` (still S, no deduction); triple-scrape Expressway Express `¥1,975 / 40% heavy damage (−¥525, B)`; overspeed Mountain run `¥2,092 / 87% light damage (−¥168, A)`.

#### 4.5 How a run pays

**Run pay = base freight + clean bonus + garage share + weather premium + time bonus + eco bonus + clean-streak bonus − cargo deduction**

- **Base freight:** fixed per contract (¥1,280–¥2,500).
- **Clean bonus:** `S` (zero scrapes) pays the full contract clean bonus; `A` (1–2 scrapes) pays one third (integer division); `B` (3+) pays none. Each level of Cab Comfort adds another 8%.
- **Garage share:** with the second garage (Yunling Foothills Yard), every run earns an extra `(base + clean) × 8%`, rounded.
- **Weather premium:** dispatching in overcast rain or at night adds 10% to base freight, rounded.
- **Time bonus:** timed contracts only — Express Parcels +¥280 within 90 s; Night Construction +¥320 within 80 s. Late delivery loses only the bonus.
- **Eco bonus:** finish a truck run with at least 78% fuel for +¥120.
- **Clean-streak bonus:** +¥40 per consecutive zero-scrape arrival, capped at five (+¥200); any scrape resets it.
- **Cargo deduction:** 10% or 25% of base freight depending on cargo condition (see 4.4).
- **Drivers' passive income:** +¥260 per hired driver per run (up to 3; +¥780 per run), paid into funds separately from run pay.
- **XP and levels:** each run grants `100 + 80 clean + 20 × km + 20 expressway` XP. Levelling requires `600 × current level` XP (600 for Lv.2, 1,200 for Lv.3, and so on).

**The six contracts**

| Contract | Cargo (class) | Route | Length | Base freight | Clean bonus (S) | Displayed total | Light / heavy damage | Special rules |
|---|---|---|---|---|---|---|---|---|
| Mountain Cold-Chain — Fresh Direct | Cold-chain fresh goods 12.4 t (temp ≤58) | Mountain SH-0427 | Approx. 1.4 km | ¥1,680 | ¥420 | ¥2,100 | ¥168 / ¥420 | — |
| Express Parcels — Shanhai Expressway | Cold-chain parcels 12.4 t (fragile) | Expressway SH-EX | Approx. 1.4 km | ¥2,100 | ¥480 | ¥2,580 | ¥210 / ¥525 | 90 s limit; early +¥280 |
| Water-Town Tea Cargo — Fengqiao *(retained side route)* | Pre-Qingming tea and porcelain jars (fragile) | Canal — *Fengqiao* | Approx. 0.66 km | ¥1,280 | ¥360 | ¥1,640 | ¥128 / ¥320 | Paused side route; no eco bonus |
| Night Construction Run — Expressway Night Haul | Steel members and waterproofing membrane (heavy) | Expressway SH-EX | Approx. 1.4 km | ¥2,500 | ¥520 | ¥3,020 | ¥250 / ¥625 | Requires Lv.2; 80 s limit; early +¥320 |
| Coastal Line — Fresh from the Sea | Chilled seafood 8.6 t (temp ≤58) | Coast SH-C1 | Approx. 0.95 km | ¥1,900 | ¥400 | ¥2,300 | ¥190 / ¥475 | — |
| Shanhai City Run — Morning Fresh | Fresh city deliveries 9.2 t (temp + fragile ≤58) | City SH-CT | Approx. 0.92 km | ¥2,200 | ¥500 | ¥2,700 | ¥220 / ¥550 | No time limit; city district / junction / night streets |

**Five investment cards in the garage (fresh save starts with ¥17,156)**

| Key | Item | Price | Effect |
|---|---|---|---|
| `Z` | Power upgrade | ¥3,200 / ¥5,200 / ¥7,800 (Lv.1→3) | +8% top speed and acceleration per level |
| `X` | Fuel-tank expansion | ¥1,800 / ¥2,800 / ¥4,200 (Lv.1→3) | -10% fuel burn per level; helps hold the ≥78% eco threshold |
| `C` | Cab comfort | ¥2,600 / ¥4,200 / ¥6,400 (Lv.1→3) | +8% clean bonus per level |
| `V` | Second garage — Yunling Foothills Yard | ¥15,000 | +8% garage share on every settlement; counts toward "Fleet Established"; P2 badge on map nodes |
| `V` (switches automatically after buying the garage) | Second truck, SH-0421 heavy tractor | ¥22,000 | Expands the fleet to two trucks (a fleet/achievement milestone; does not change driving feel) |
| `B` | Hire a driver | ¥6,000 each, max 3 | +¥260 passive income per driver per run (up to +¥780 per run) |

> Not enough funds, a maxed upgrade, an item already bought or a full driver roster each produce a non-blocking toast at the top of the garage; nothing is charged. Total cost of all investments: ¥93,200.

**Eight achievements**

| Achievement | Requirement |
|---|---|
| First Departure | Complete your first run |
| Five Clean Arrivals | Arrive with zero scrapes 5 times |
| Expressway Rookie | Complete a Shanhai Expressway run |
| Clean Under Three Bridges | Arrive clean at Fengqiao Wharf via the canal route (retained side content) |
| Rising Star Lv.5 | Reach company Lv.5 |
| Fleet Established | Own a second garage or a second truck |
| Capital of ¥50,000 | Reach ¥50,000 in operating funds |
| Veteran × 10 | Complete 10 runs in total |

> The achievement set remains eight; "Clean Under Three Bridges" belongs to the retained canal side route and is outside the main acceptance scope. Fresh save starts at 0/8; the development save has reached 8/8.

#### 4.6 Details you can feel

- **Four roads, four moods:** forest-lined mountain road, expressway gantries and streetlights, coastal lighthouse and sunset sea, city streetlights and riverside night views — from dusk and noon to overcast rain and blue-hour night.
- **Three camera views, anytime:** chase, close rear-quarter and first-person cab (ETS2-style rigid cockpit, default FOV 80°). Press `C` or click the top-right "C · 视角" button (hover highlight included).
- **Live virtual mirrors:** two real-time mirrors in first person, auto-aligned to your FOV, showing the trailer's flank and the road behind. Hold right mouse and drag to look around; release to recentre.
- **F4 cockpit panel:** FOV, seat forward/back, height, lateral offset, view pitch and horizon lock; `R` resets; settings and volume persist locally.
- **Cruise control:** above roughly 14 km/h press `F` to hold about 52 km/h (a little higher with power upgrades), with an "Auto Cruise" badge above the speedometer; cancel with `W`/`S`/`Space` or `F` again; pressing `F` too slow shows a "speed too low" toast.
- **Four time-of-day / weather presets:** press `T` or the garage chip to cycle **Dusk (default) → Noon → Overcast rain → Night**. The garage and every route you enter afterwards use the chosen preset; rain or night adds 10% to base freight.
- **Two sound worlds:** the truck has engine and road noise that respond to speed and throttle, a twin-tone air horn, docking/settlement chimes and UI clicks. Seven procedural sound effects in total (no music or radio).
- **Modular, hand-built art:** the truck (47 tractor parts + 46 trailer parts + 36 cab modules), Jiangnan architecture, bridges, logistics depots and vegetation are generated with Blender scripts or procedural C++. Shanhai City is a fully procedural district with a 44-cell CJK sign atlas (4096×2560) and dedicated `M_CitySigns` / `M_CityGlow` materials.
- **Clickable route network map:** 6 nodes, 5 lines and 6 contract capsules showing distance, price, level requirement and completion count; press `1–6` or click a node or capsule to depart. Buying the second garage adds a gold **P2** badge to Yunling Distribution Centre and Shanhai City Central Depot.
- **Hardened local saves:** atomic write (`.tmp` then replace), rotation of the last valid save into `.bak`, preservation of corrupted content as `.corrupt`, automatic recovery from `.bak` with a main-menu notice; legacy `shanhai_save.txt` still migrates.
- **Company identity (presets):** in Achievements & Operations, `N` cycles the brand colour (Shanhai Orange / Mist Cyan / Pine Green) and `M` cycles the company name (Shanhai Logistics / Yunling Cold Chain / Harbour Express).

#### 4.7 Not in this version

So there are no surprises, the following are **not** part of the current 0.9.0 playable build and should not be treated as shipped features:

- **Snowfields, highlands or terraced tea hills**; cross-sea bridge or fishing-harbour town.
- **Canal side route paused:** the three bridges and the *Fengqiao* remain playable as legacy content, but receive no new work and are outside this round's acceptance and performance scope; the sampan / winding-lane / continuous-tile-roof rework is not done.
- **Multi-stop deliveries, random events** (roadworks, fog, checkpoints, bumps); only six cargo classes (below the long-term "8+ cargo types" goal); cargo integrity is one-way (no cooling curve, reefer repair or positive cargo bonus).
- **Traffic rules beyond behaviour v1:** no traffic lights, right-of-way, junction yielding or collision penalties (driving into an AI car does not damage cargo or count as a hit); still two body styles (sedan/van), no brake lights or headlights, no lane changes or overtaking. Oncoming evasion is an emergency shoulder move; the 16 city-centre cars and 12 parked cars remain static set dressing (the 8 generic AI cars follow the new rules).
- **Music, radio, voice-over or extra interface languages:** only seven procedural sound effects (not yet ear-tuned), and the interface is Simplified Chinese only.
- **Settings scope:** the settings panel covers graphics preset (low/medium/high) and master volume (0–100%) only; resolution/fullscreen, key rebinding, mouse sensitivity, language and gamepad settings are not included. The F4 seat panel is keyboard-only (not mouse-clickable).
- **A first-run tutorial:** a 4-step welcome card ("Join Shanhai Logistics") appears the first time you enter the main menu on a fresh save (or an older save that has not seen it): garage & contracts → driving, cruise and the cab → settlement & cargo damage → investments & achievements. Dismiss with Enter/Space or the on-screen button (writes `onboarding:1`), or press G to go straight to the garage. There is no in-game "replay onboarding" button (delete the save or set `onboarding` to 0 in the JSON to see it again).
- **Gamepad / wheel support**; fullscreen/resolution UI (windowed by default, resizable).
- **Driving the second truck, liveries or vehicle differences, driver history or levels:** SH-0421 is currently a fleet/achievement expansion only.
- **Online multiplayer, cloud saves, Steam achievements / leaderboards / Workshop:** single-player and offline; achievements live in the local save.
- **Rain particles, wet-road reflections or real headlight lighting:** overcast and night are mood presets built from lighting, fog, sky light, exposure and post-processing.
- **Installer, icon, splash or code signing:** a **Shipping candidate build** has been produced and smoke-tested (39 files / 789.5 MB; portable, no installer), alongside the Development portable build (54 files / 1001.2 MB). There is still no installer, custom icon/splash or code signing; no Shipping-build benchmark has been run yet.

#### 4.8 Who it is for — and who it is not for

**Likely to enjoy it:** players who like slow driving, scenery, engine and road sound; players who enjoy the ETS2-style "take a job, deliver, upgrade, set off again" loop without fatigue rules, fines or heavy simulation bookkeeping; fans of amber-hour highways, coastal lighthouses and neon city nights; anyone with 10–30 minutes to spare who wants one satisfying run.

**Likely not for you if:** you expect an open world, dense city simulation, realistic traffic rules or AI yielding; you want hardcore simulation (manual gearboxes, fuel bills, maintenance costs, suspension tuning); you want multiplayer, a long story or a large library of cargo and random events; or you need photoreal visuals, controller support or English UI on day one.

#### 4.9 Suggested tags

**Core (pick 5–6):** `Driving`, `Simulation`, `Casual`, `Relaxing`, `Atmospheric`, `Singleplayer`

**Secondary (pick 5–8 from what is available in Steamworks):** `Indie`, `Automobile Sim`, `Vehicles`, `Economy`, `Exploration`, `First-Person`, `Third-Person`, `Short`, `Early Access` (only if released in Early Access)

**Avoid:** `Open World`, `Realistic`, `Multiplayer`, `MMO`, `Sandbox`, `Base Building`, `Racing`, `Horror`, `Action`, `Sailing` (the canal is only a retained side route).

itch.io tags: `driving`, `truck-simulator`, `simulation`, `relaxing`, `atmospheric`, `singleplayer`, `indie`, `driving-simulator`.

#### 4.10 System requirements (measured where possible; Shipping candidate built, Shipping-build benchmark pending)

| Item | Minimum | Recommended | Basis / status |
|---|---|---|---|
| OS | Windows 10 64-bit | Windows 11 64-bit | Benchmarks and packaged smoke tests ran on Windows 11 Enterprise (10.0.26300); Windows 10 not separately tested `[to be measured]` |
| Processor | 4-core x86-64 (benchmark machine: Intel Core i3-14100F, 4 cores / 8 threads) | `[to be measured]` | 1080p High targets met on the i3-14100F; lower-end CPUs untested |
| Memory | 16 GB (benchmark machine configuration) | 16 GB | 8 GB and below untested `[to be measured]` |
| Graphics | DirectX 12 / Shader Model 6 discrete GPU (benchmark machine: NVIDIA GeForce RTX 3050 Laptop 6 GB, driver 32.0.16.2147) | `[to be measured]` | Lumen / Virtual Shadow Maps / Nanite disabled; default High preset; integrated and older GPUs untested |
| Storage | Approx. 0.8 GB available (Shipping candidate build: 39 files / **789.5 MB**; Development portable build: 54 files / 1001.2 MB; running the Dev build adds `Engine/Saved/Config/Windows/Manifest.ini`, clean `Engine/Saved/` before delivery) | Approx. 1.0 GB available | Shipping candidate measured at 789.5 MB (about 212 MB lighter than Development); final installed footprint `[to be measured]` |
| DirectX | DirectX 12 (SM6) | DirectX 12 (SM6) | `DefaultEngine.ini` targets DX12 |
| Network | Not required (offline single-player) | — | No online features, accounts or telemetry |
| Input | Keyboard + mouse | Keyboard + mouse | No gamepad; mouse for menus, HUD view/pause buttons and right-drag free-look |
| Display | 1440×900 windowed by default; resizable; 1920×1080 tested | 1920×1080 | No fullscreen/resolution UI; launch parameters set window size; `-ShanhaiQuality=low\|medium\|high` switches preset (default High) |

> **Performance honesty note:** the figures below come from `docs/PERF_BENCH.md` §8.6 and are **Editor `-game` (Development), 1920×1080, chase camera, without first-person mirrors, one 25-second sample**: High **highway 90.8 fps / 1% low 79.3 / p99 12.44 ms**, **city 138.8 / 122.6 / 8.01 ms**; Medium highway 139.1 / city 164.4; Low highway 203.5 / city 204.0. Suggested gates are High 60/30/40, Medium 90/45/25, Low 120/60/17; 6/6 combinations currently pass. **packaged-exe benchmark is now done on the 13:44 Development portable build (not re-run on the 16:37 onboarding/settings build): 2 repeats × 25 s at 1920×1080 passes 6/6** — High highway 90.4 fps / 1% low 81.1 / p99 12.19 ms; city 136.4 / 120.0 / 8.15 ms (Medium 135.5 / 168.0; Low 216.0 / 226.0). **A Shipping candidate build (16:39; 39 files / 789.5 MB) has passed `onboard`/`settings`/`cargo`/`shots` smoke runs, but has not been benchmarked yet**; memory minimums, low-end GPUs and Windows 10 compatibility remain `[to be measured]`. The old canal benchmark (High 94.7 fps) is kept as historical data only and is not part of this acceptance round.

#### 4.11 Coming Soon / Early Access note (storefront-ready)

> **Why Coming Soon / Early Access?**
> *Shanhai Between* now offers a complete trucking loop: four routes (mountain road, expressway, coast and city), six contracts, fragile and temperature-controlled cargo integrity, four time-of-day and weather presets, and a light logistics career from first delivery through upgrades and fleet expansion. We want to put that feel in players' hands early — to hear what you think about the driving rhythm, cameras, cargo feedback and progression curve — while we keep polishing performance, settings and more content.
>
> **What to expect during Early Access:**
> - Four truck routes playable now, including the Shanhai City district, plus the retained water-town side route.
> - New landscapes, contracts and gameplay updates over time (snowfields/highlands, more cargo classes, multi-stop runs, random events, more AI traffic behaviour).
> - Ongoing fixes and optimisations, documented honestly in the changelog.
>
> **Early Access vs. 1.0:** The current build does not include snowfields/highlands, additional cargo classes, multi-stop runs or random events. First-run onboarding and a settings panel (graphics preset low/medium/high, master volume 0–100%) are now included, together with **AI traffic behaviour v1** (car following, front-car yielding, rear-car following and oncoming evasion with hard safety gaps) — but there are no traffic lights, right-of-way, collision penalties, extra body styles, brake lights or lane changing yet. Resolution/fullscreen, key rebinding, mouse sensitivity and gamepad settings are not included; a Shipping candidate build is verified but installers, icons, code signing, Shipping-build benchmarking and store art are still in progress. Every update will say what was added and what is still missing — planned content will never be described as shipped.
>
> **Price:** Early Access pricing and the 1.0 price policy are `[TBD — to be filled in by the release owner]`.

#### 4.12 Community and contact (placeholders — replace before publishing)

| Purpose | Placeholder |
|---|---|
| Public development repository | https://github.com/zunff/shanhai-between (roadmap, changelog and asset provenance; not a support desk) |
| Discord / community chat | `[TBD: invite link]` |
| Social / video channels | `[TBD: Bilibili / X / YouTube / Xiaohongshu]` |
| Support email (bugs, save issues) | `[TBD: support@example.com]` |
| Press / creators | `[TBD: press@example.com]` |
| Press kit | `[TBD: logo, screenshots, trailer, fact sheet]` |
| Privacy policy / EULA | `[TBD: links; see RELEASE_CHECKLIST.md]` |

---

## 三、内部附录（仅供团队核对；粘贴到商店后台前删除）

### 1. 数字与事实口径（2026-12-21 13:xx 收尾）

| 项目 | 口径 | 出处 |
|---|---|---|
| 可玩场景 | **5 个**：山路冷链、山海高速、山海海岸、山海城·城市配送（4 个卡车主推）+ 运河枫桥号（保留支线，暂停迭代） | `ShanhaiCareer.cpp` 合同目录；`ShanhaiCity.cpp`；README；用户 2026-12-21 决定 |
| 合同 | **6**：`mtn_cold` / `hw_express` / `canal_tea` / `hw_night` / `coast_run` / `city_run` | `ShanhaiCareer.cpp` `Contracts()` |
| 货类 | 6 类：鲜货/急件/茶瓷/建材/海货/鲜配（货类标签 温控/易碎/重货/温控·易碎；未达「≥8 种货物」长期目标） | `ShanhaiCareer.cpp`；`DESIGN_M3_CARGO.md` §2.3 |
| 基础运费 / 洁净奖励 | 1680/420、2100/480、1280/360、2500/520、1900/400、2200/500；展示总价 2100/2580/1640/3020/2300/2700 | `Contracts()`；合同板显示 `BaseReward + CleanBonus` |
| 货物扣款 | 轻损 10%、重损 25%（按基础运费四舍五入）：168/420、210/525、128/320、250/625、190/475、220/550 | `ApplyRun`；`ShanhaiCargo` |
| 限时 | `hw_express` 90 s +¥280；`hw_night` 80 s +¥320；超时不扣款 | `Contracts()` |
| 夜路建材解锁 | `MinLevel = 2` | 同上 |
| 成就 | **8** 个；其中「三桥零磕碰」属保留支线；开发档 8/8 | `ShanhaiCareer.cpp` `Achievements()` |
| 新档 | 资金 ¥17,156；Lv.1；1 辆 SH-0427；1 座车库；0 司机；黄昏；山海联运/山海橙 | `Defaults()`；`cargo` 干净档日志 |
| 投资 | 动力 3,200/5,200/7,800；油箱 1,800/2,800/4,200；舒适 2,600/4,200/6,400；第二车库 15,000；第二辆车 22,000；司机 6,000×3；合计 ¥93,200 | `BuyInvestment` |
| 天气 | 4 套：黄昏/正午/阴雨/夜晚；阴雨/夜晚基础运费 +10% | `WeatherName`；`ApplyRun` |
| 定速巡航 | 卡车：>4 m/s 可开，稳态约 14.2–14.4 m/s（约 52 km/h；无升级约 14.1）；`W`/`S`/`Space`/再按 `F` 取消；HUD「自动巡航」徽标 + Toast。运河支线另有对称实现（5.40 m/s），本轮未纳入自动验收 | `ShanhaiGameMode.cpp` `ToggleCruise`；`cruise` 日志；`64-cruise-hud.png` |
| 截图 | **75 张** PNG，全部 1440×900，新 OFL 字体；`09–16` 为运河保留支线历史图；`64/65` 真机手动；`66–70` 引导/设置（14:29–14:38，保留）；**新增 `71-traffic-highway-chase`、`72-traffic-highway-oncoming`、`73-traffic-mountain-chase`、`74-traffic-mountain-oncoming`（16:19，`traffic` 自检）**；**56 张 canonical 于 16:19 刷新**（01–08、17–22、23–30+27b、31–36、37–42、43、44–54、55–63；车流位置变化） | 目录实测 2026-12-21 16:xx；README 16:40 / 16:45 |
| 自动脚本 | `shots` 8（仅卡车山路）；`highway` 6；`weather` 6；`coast` 6；`garage` 14；`city` 11；`cargo` 9；`cruise` 自检（不写档）；`cockpit` 5；`onboard` 2；`settings` 3；**`traffic` 4 张**（4 阶段自检，不写档；全新场景各起一次）；`bench` highway/city × 3 档 = 6 任务（运河已剔除）；除 `onboard` 外自动脚本内存抑制引导 | `ShanhaiAuto.cpp` / `ShanhaiTruck.cpp UpdateTraffic`；README 16:40；ROADMAP 16:45 |
| 性能 | **Development 打包 exe 2×1080p（2 repeats × 25 s）**：High highway 90.4 / 81.1 / 12.19 ms，city 136.4 / 120.0 / 8.15 ms；Medium 135.5 / 168.0；Low 216.0 / 226.0；**6/6 达标**；1440×900 打包版 2× 亦达标；Editor 1× 对照 highway 91.3 / city 138.4 fps；Shipping 候选包未跑 bench；canal 94.7 仅历史存档 | `PERF_BENCH.md` §8.7 + 14:00 打包版 2× 记录 / `pkg3-bench-1080p.log`；用户决定剔除 canal |
| 字体 | 运行时：Noto Sans SC Regular/Bold + LXGW WenKai Regular（SIL OFL 1.1；3 TTF 46,999,992 B；`unreal/ThirdParty/Fonts/` 8 文件 47,034,570 B）；旧系统字体已从运行时与包中清除；包内 `Content/Fonts` 3 TTF + 5 文本，`Licenses/Fonts/` 5 文件，`NOTICES.txt` 含 FreeType + OFL | FONT_PLAN §10；打包目录实测 |
| 打包（Dev） | **16:37 最终重打包（105 s；源 `d3ae70a`）**：`artifacts/package/Windows/Shanhai.exe`；**清理后 54 文件 / 1,049,788,395 B = 1001.2 MB**（Engine 26 + Shanhai 19 + 根 4 + Licenses 5；`Shanhai.exe` 368,040,960 B）；无 `artifacts/`/`Saved/`/`Engine/Saved/`（实跑会生成 `Engine/Saved/Config/Windows/Manifest.ini` → 55 文件，交付前清）；Paks：ucas 492.6 MiB + pak 11.1 MiB + utoc 0.6 MiB + global 3.7 MiB；字体 8、`Licenses/Fonts` 5、`NOTICES.txt` 11,971 B；**实跑（`pkg5-*.log`，1440×900）**：`traffic` 4 张 / 61 s（`ticks=4911 / minGapPlayer=25.95 / minLatPlayer=3.06 / overlaps*=0 / yields=4 / evades=10 / verdict=PASS`）、`onboard` 2/19 s、`settings` 3/22 s、删档后 `cargo` 9/55 s（2260/3060/1975/2092；cargo 100/94/40/87；penalty 0/0/525/168；over 0.0/0.0/0.0/4.2）、`shots` 8/37 s、`cruise` 22 s（仅 6 行 Truck）；0 Fatal/Assertion/Ensure/Save failed；测试档已清、实跑图移出包 | 目录实测 16:4x；README 16:45；ROADMAP 16:45；`artifacts/ue/pkg5-*.log`；`Shanhai.exe` 版本资源 5.9.0（DEF-19） |
| 打包（Shipping 候选） | **16:39 最终重打包（99 s；`package.ps1 -Config Shipping -Out artifacts\package_shipping`，源 `d3ae70a`）**：`artifacts/package_shipping/Windows/Shanhai.exe`；**清理后 39 文件 / 827,867,300 B = 789.5 MB**（Engine 11 文件 29.4 MB + Shanhai 19 + 根 4 + Licenses 5；`Shanhai-Win64-Shipping.exe` 187,458,048 B；ucas 492.6 + pak 11.1 + utoc 0.6 + global.ucas 3.7 MB）；无 `artifacts/`/`Saved/`；**实跑（无日志属正常，1440×900）**：`traffic` 4 张 / 62 s（PASS）、`onboard` 2/17 s、`settings` 3/23 s、删档后 `cargo` 9/53 s、`shots` 8/35 s；26 张移存 `artifacts/ue/shipping-run-shots3/`；`%LOCALAPPDATA%\Shanhai\Saved\` 字段 `onboarding:1, quality:0, volume:70`，cargo+shots 后 `money=28843 lv=2 truckRuns=5`；测试档已清；0 Fatal/Assertion/Ensure/Save failed；**未跑 bench**；`Shanhai-Win64-Shipping.exe` 版本资源 `++UE5+Release-5.9-CL-61469031`（非 0.9.0，DEF-19） | 实测 16:4x；README 16:45；ROADMAP 16:45；`6e4151a` |
| 版本 | 0.9.0：`DefaultGame.ini ProjectVersion=0.9.0`、主菜单 `PROLOGUE BUILD 0.9.0`（`01-menu.png` / `67-menu-after-onboarding.png` 可见）；两包 exe 版本资源仍非 0.9.0（Dev `Shanhai.exe` 5.9.0；Shipping `Shanhai-Win64-Shipping.exe` `++UE5+Release-5.9-CL-61469031`，DEF-19） | `DefaultGame.ini`；`01-menu.png`；exe 版本信息 |
| 存档 | 原子写 `.tmp`→替换；有效旧档 `.bak`；损坏 `.corrupt`；`.bak` 自动恢复 + 主菜单 Toast；`Save` 返回 bool + 失败 Toast；四组探针 A/A2/B/C 通过；`.bak` 单代；新增 `onboarding`（0/1）、`quality`（0 高 / 1 中 / 2 低）、`volume`（0–100）、默认 `volume=70`；旧档缺省=未看引导/高/70%，`Version` 仍 2；引导关闭/设置改动立即写档 | README 14:55；ROADMAP 14:55/15:00；`onboard`/`settings` 日志 |

### 2. 过时口径（已在上一轮记录，本文件已改写；现有其他文档如仍写旧口径以本节为准）

- 旧口径「4 场景/5 合同/无城市/无货损/无性能/系统字体/版本 0.2.0/F 巡航未生效/HUD 按钮不可点/50 张截图/AI 车流纯视觉」均已过时（现为 75 张、车流行为 v1）。
- README/ROADMAP/PERF_BENCH 已由 `6e4151a`（源码 `d3ae70a`）同步 M3.1 车流行为与 `traffic` 自检、16:37 Dev（54 文件 / 1001.2 MB）与 16:39 Shipping（39 文件 / 789.5 MB）最终重打包、75 张截图、运河降权；`docs/ASSET_SOURCES.md` 不变；本文件同步后以新 commit 为准。
- 旧包 `artifacts/package_old_0353/` 等目录已删除；任何历史备份含旧版权字体/旧代码均**禁止分发**。

### 3. 禁用表述清单（文案 / 截图 / 预告片 / 媒体稿均适用）

不要出现以下说法，除非对应能力在发布前真正落地并经 QA 验证：

- 「开放世界」「自由漫游」「大地图」——当前是 4 条卡车干线（约 0.9–1.4 km）+ 保留运河支线。
- 「写实画质」「光追」「照片级」——风格化模块化/程序化建模，关闭 Lumen/VSM/Nanite，无光追。
- 「红绿灯/路权/完整交通规则」「AI 车流碰撞惩罚/玩家撞 AI 伤货」「变道超车/刹车灯/车灯」「更多车型」——未做；当前为 **AI 车流行为 v1**（跟驰/前车让行/后车跟随/对向避让 + 硬安全间距，`traffic` 自检 PASS）；不得再写「AI 车流纯视觉/会穿过玩家车」旧说法。
- 「雪原/高原/茶山」「跨海大桥」「渔港小镇」「多停靠点」「随机事件」「≥8 种货物」——未做或未达；当前 6 合同/6 货类。
- 「音乐」「电台」「配音」「多语言界面」「英文界面」——无；仅 7 个原创程序化音效（未人耳试听）。
- 「手柄支持」「方向盘支持」「分辨率/全屏设置」「键位重绑定/可改键」「鼠标灵敏度」「F4 面板可用鼠标」「重看引导入口」——未做；设置面板当前仅画质低/中/高与主音量 0–100%，另有 `-ShanhaiQuality` 启动参数与 `M` 音量快捷键。
- 「完整新手教程/交互式教学关卡」——仅有首次进入主菜单的一次性 4 步欢迎卡（`onboarding`）；无分步强制教学、无游戏内重看入口（删档或存档 `onboarding` 改 0 可重看）。
- 「可驾驶第二辆车」「多车型」「涂装自定义」「司机履历」——SH-0421 仅为车队/成就扩编。
- 「自定义公司名」——只有 3 个预设循环。
- 「Steam 成就」「云存档」「联机」「排行榜」「创意工坊」——无。
- 「已发售」「现已推出」「即将于 X 月 X 日发售」——未发售、无发布日期；Coming Soon 页与最终口径由 lead 确认。
- 「运河是主打」「双主角/公路+运河并列」——运河已降权为保留支线；商店主推 4 个卡车场景。
- 「Shipping 正式包已就绪」「已可发售」——当前仅有 **Shipping 候选便携包**（39 文件 / 789.5 MB，实跑 `traffic`/`onboard`/`settings`/`cargo`/`shots` 与存档字段通过）与 Development 便携包（54 文件 / 1001.2 MB）；无安装器/图标/启动画面/签名/商店后台，Shipping 未跑 bench，人工 QA 未执行。
- 「系统需求已最终确定」——内存下限/低端显卡/Windows 10 兼容仍 `[待实测]`；Development 打包版 2×1080p 已达标，但 Shipping 候选包未跑 bench，Shipping 版性能尚未确认。
- 「F 巡航未生效」「HUD 按钮不可点」「版本 0.2.0」「系统字体」——已修复，不要再写旧缺陷。

### 4. 商店页发布前待办

- [ ] 替换全部 `[待填]` / `[待定]` 占位符（定价、发行主体、联系方式、隐私/协议链接）。
- [ ] 确认上线形态（Coming Soon / Playtest / Early Access）与发布日期口径。
- [ ] 在 **Shipping 最终候选包（16:39，源 `d3ae70a`）** 上以 **1920×1080（16:9）** 重拍 6–8 张商店精选截图并制作胶囊/Logo/预告片（现有 75 张为 1440×900 16:10，含 09–16 保留支线历史图与 71–74 车流；详见 `RELEASE_MATERIALS.md`）。
- [ ] 法务/发行负责人复核 EULA、隐私政策、年龄分级、第三方声明与英文文案；补 `THIRD_PARTY_NOTICES` / Credits。
- [ ] 产出安装器/图标/签名并在 Shipping 候选包上补跑 bench、低端配置/内存下限与 Windows 10 兼容性后，回填系统需求，删除 `[待实测]`。
- [ ] 清理发布包内 `artifacts/`、`Shanhai/Saved/`（Shipping 另清 `%LOCALAPPDATA%\Shanhai\Saved\` 测试档）与 Dev 运行后生成的 `Engine/Saved/`（`Manifest.ini` 会使 54→55 文件）；更新两包 exe 版本资源（当前非 0.9.0）。
- [ ] 删除本附录再粘贴到商店后台。
