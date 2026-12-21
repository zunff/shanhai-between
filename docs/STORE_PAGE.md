# 《山海之间 · 中国公路模拟》M4 商店页文案包（0.9.0 原型版）

> **版本口径**：**0.9.0**（M4 原型版；**非上架稿 / 非 1.0 正式发售**）｜ 事实基线：`main` @ `5f4b4ac`（代码/内容定稿）+ 本轮 release docs patch（2026-12-22 06:05 HKT；三城/走廊/19 地标/玩法/bench 均已实跑；r26 打包收尾中）
> **状态**：**非商业原型 / 试玩阶段，暂不售卖、未发售、未上架**。本页对外口径在 lead 与用户确认「可售卖」前不得直接发布。
> **英文名（暂定）**：*Shanhai Between: China Trucking*（工程/包名仍为 `Shanhai Between`、`Shanhai`；英文商店文案与英文 UI 未实装）
> **使用说明**：§1–§7 为可直接复制的商店页文案草稿；三城/走廊/地标/玩法/bench/截图数据与 r26 打包/校验结果均已定稿。§8「内部备注」只供团队核对，粘贴到商店后台前删除。
> **旧版**：M3 山海城 / 山路 / 高速 / 海岸 / 运河版商店页已归档 [`docs/legacy/STORE_PAGE.md`](legacy/STORE_PAGE.md)（tag `legacy-shanhai-r25` = `95d1ac3`），不再代表当前产品。

---

## 1. 基本信息

| 字段 | 内容 |
|---|---|
| 游戏名 | **山海之间 · 中国公路模拟**（英文名暂定：**Shanhai Between: China Trucking**） |
| 副标题 / 定位 | 同一张无缝连续大地图的中国卡车驾驶与联运经营模拟——不赶时间，把三座城与两条城际走廊连成一段路 |
| 类型 | 单人 · 休闲卡车驾驶模拟 + 动态运单市场 / 每日挑战 + 多停靠装卸 + 探索收集 + 轻度联运经营 |
| 引擎 | Unreal Engine 5.9 原生 C++ + Slate UI（DirectX 12 / Shader Model 6） |
| 平台 | **PC · Windows 10 / 11 64 位**（当前仅 Windows） |
| 模式 | **单机 · 离线**（无联机、无 Co-op） |
| 语言 | 界面与字幕：简体中文；英文商店文案待定稿、**英文 UI 未实装** |
| 开发 / 发行 | **Shanhai Workshop**（版权 `© 2026 Shanhai Workshop`） |
| 版本号 | **0.9.0**（M4 原型版；`DefaultGame.ini ProjectVersion=0.9.0`；非 1.0 正式发售） |
| 发售状态 | **非商业原型 · 试玩阶段；未发售、未上架、暂不售卖** |
| 定价 | **未定**（原型阶段不售卖） |
| 预计发售日 | **未定**（原型阶段不公布；视 M4 收尾 + 商业发行前复核完成） |

### 1.1 一句话卖点

> **从重庆的立体山城出发，沿渝陕走廊开到长安的城墙下，再拐进成都的巷子与灯火——同一张无缝连续大地图、19 组真实地标复刻、不赶时间的公路驾驶，以及一套会慢慢长大的小车队。**

**英文（暂定，待英文文案定稿）**：*Chongqing, Xi'an, Chengdu — one seamless open road. Recreated landmarks, unhurried trucking, a living freight market, and a small fleet to grow.*

### 1.2 短描述（中文，约 220 字，≤300 字）

> 一条路，三座城。重庆的立体山城、西安的古城墙与钟鼓楼、成都的巷子与江桥，被渝陕、成渝两条城际走廊缝进同一张无缝连续大地图。你开着卡车从山城夜色出发，跨过江桥与隧道，把货送到真实地标旁：动态运单市场、每日挑战、多停靠点 E 装/卸、探索与城市 mastery、23 项成就；赚来的运费可以买车、开三城车库、雇司机、贷款扩公司。不赶时间的公路驾驶，开得稳，货才值钱。*（当前为非商业原型，暂不售卖。）*

### 1.3 长描述（中文）

**有些路，不必赶。有些城，值得一路开过去。**

从重庆解放碑的霓虹里出发，车头一转就是洪崖洞的吊脚楼灯火；沿嘉陵江爬上盘龙立交层叠的匝道，穿过华蓥山的隧道与江上的桥，路牌写着下一个名字：**西安**。城墙在永宁门的券洞后展开，钟楼与鼓楼立在环岛中央，回民街的夜市亮成一条河，大雁塔的灯从暮色里亮起来。再往西、往南下，是成都——宽窄巷子的青砖、锦里的红灯笼、安顺廊桥跨过锦江的倒影、春熙路 IFS 的爬墙熊猫，还有熊猫基地的竹林与草堂的茅屋。

《山海之间 · 中国公路模拟》把 **重庆、西安、成都** 与 **渝陕高速 G65、成渝高速 G85** 两条压缩城际走廊放进**同一个无缝连续 World**：没有传送门，没有每段路的加载画面——沿着同一条路，你会真的从一座城开进另一座城。沿途是双向四车道高速、服务区、隧道、跨江特大桥，以及每城不同的街区、天际线和地标。

这里不拿秒表催你。你可以慢慢开，看江面的灯在挡风玻璃上拖出一条条光；也可以接一张加急单，把稳方向、守住货损、准时靠台，用三星的成绩换更好的车与更大的车库。

#### 三座城，两段路，一张地图

| 城市 / 线路 | 气质与必看 | 独有机制（每城 3 项） |
|---|---|---|
| **重庆 · 山城**（23.27 km · 8 街区 · 616 栋 · 35 停靠点 · 6 地标） | 8D 立体道路、两江夜景、吊脚楼群；6 组地标：洪崖洞、来福士/朝天门、解放碑、李子坝轻轨穿楼、长江索道/东水门大桥、盘龙/黄桷湾立交 | 山城坡道、两江夜景急送、火锅生鲜冷链 |
| **西安 · 长安**（24.77 km · 8 街区 · 556 栋 · 32 停靠点 · 5 城内/临潼地标） | 古城墙/永宁门、钟楼+鼓楼、回民街夜市、大雁塔、临潼兵马俑；6 个探索目标（含渝陕走廊临潼段兵马俑） | 古城墙环线、文物易碎专运、文旅夜游线 |
| **成都 · 蓉城**（26.89 km · 8 街区 · 642 栋 · 32 停靠点 · 8 地标） | 春熙路/太古里、宽窄巷子、锦里/武侯祠、安顺廊桥、天府广场/双子塔、熊猫基地、环球中心、杜甫草堂/浣花溪；8 组地标 | 川西平原绿道环线、川味美食专送、熊猫文旅线 |
| **渝陕走廊（G65）** | 重庆 ↔ 西安：渝北服务区、华蓥山隧道、嘉陵江特大桥、临潼服务区/兵马俑地标位 | 跨城长途运单、服务区停靠、夜间/限时 |
| **成渝走廊（G85）** | 成都 ↔ 重庆：大足服务区、沱江特大桥、缙云山隧道 | 成渝双城直达、跨城长途运单 |

> **规模实测（XL-A，三城均 `PASS (XL-A)`）**：重庆 23.27 km / 8 区 / **616 栋**（246 扫描 + 370 mint）/ 121 塔 / 6 地标 / 35 停靠（9 旧 + 26 新）；西安 24.77 km / 8 区 / **556 栋**（147 扫描）/ 98 塔 / 5 城内落位地标（+ 临潼兵马俑）/ 32 停靠（8 旧 + 24 新；`xa_linTong` 为走廊宿主）；成都 26.89 km / 8 区 / **642 栋**（197 扫描）/ 130 塔 / 8 地标 / 32 停靠（10 旧 + 22 新）。三城合计 74.93 km。**走廊（扩容后 `PASS (full corridor)`，`5f4b4ac`）**：渝陕 G65 **17.04 km**（3 服务区：渝北/华蓥山/临潼；华蓥山隧道 260 m；嘉陵江特大桥 280 m；2 龙门架；临潼兵马俑地标位；3 停靠）；成渝 G85 **16.38 km**（2 服务区：大足/内江；缙云山隧道 260 m；沱江特大桥 280 m；2 龙门架；2 停靠）。详见 `docs/CORRIDOR_M4.md`；走廊机位/截图已定稿（114–128 为扩容后 `cb-world` 终拍；136/137 见 §3.2 说明）。

#### 真实地标，按参考照片一件件拼出来

我们没有拿色块方盒去凑地标。每件地标都走同一套 **SOP**：先找真实参考照片并登记来源/许可 → 选 Megascans 扫描件、CC0 模型与旧自建套件 → 写拼装规划 → Blender 拼装（贴图 ≤1024²、米制、底 z=0、正面 +Y）→ 逐项对照参考图验收（不通过就重做）→ 生成「参考照片 vs 复刻」并排对比图。

从洪崖洞的吊脚楼夜景、来福士的扬帆塔群，到西安城墙的 300 m 灰砖与永宁门城楼、大雁塔的七层方塔、回民街的夜市与临潼兵马俑的坑内军阵，再到成都宽窄巷子的青砖窄巷与 IFS 的爬墙熊猫——**19/19 组地标全部 lead 看图 PASS**（重庆 6 / 西安 5 / 成都 8；西安钟鼓楼为 1 个条目、2 个独立 GLB；`xa_datangu` 未做、不在清单）。**22 张「参考 vs 复刻」对比图**（重庆 6、西安 8 含别名/独立卡、成都 8）已随各城 `docs/landmark_refs/<city>/` 入库；来福士、大雁塔、钟鼓楼、成都 8 件、回民街、兵马俑等均为「第 1 轮 lead FAIL → 整改 → 第 2 轮 PASS」。逐件证据见 [`docs/landmark_refs/SOP_STATUS.md`](landmark_refs/SOP_STATUS.md)。

#### 动起来的运单：市场、每日与多停靠

- **动态运单市场**：每批 **16 条**动态单，按线路、货类、紧急度、班次和你的公司等级生成；价格、限时、载重门槛都不同。完成一单只补位一条，其余保持；每 10 分钟、新的一天、回车库（间隔 ≥120 秒）会刷新。
- **每日挑战**：按日期 seed 固定生成 **3 条**每日单（全城急件 / 高值专送 / 跨城长途），同一天所有人拿到同一组；完成全部 3 条有全清奖励与连签（连续 3 天有成就）。
- **特色合同**：**15 张**手写招牌单，常驻可反复刷星——从「洪崖洞夜景急送 · 火锅冷链」到「兵马俑 · 临潼专线」「成渝冷链 · 双城直达」。
- **多停靠点装卸**：一单 **1–3 站**（取货 → 中转 → 卸货）。开到停靠圈、把车速压到 ≤1.8 m/s，按 `E` 装/卸；HUD 显示 ①→②→③ 的进度与下一站距离。货损与用时跨站累计，**最后一站才结算**。做得好，多站还有额外奖励（2 站 +6%、3 站 +15% 量级）。
- **12 货类 · 三星评价**：普通、易碎、冷链、生鲜、茶叶、鲜花、家具、陶瓷、电子、海鲜、高值、医药；稳、准、净决定星级与奖金。
- **合规与货损**：别剐蹭、别急刹、别超时——货物完好度与洁净抵达直接影响收入。
- **3 城 × 3 独有机制**：见上表（坡道、夜送、冷链；环线、文物、夜游；绿道、美食、熊猫文旅）。

#### 探索、到访与 23 项成就

- **探索度**：每城按 道路发现 20% / 地标发现 35% / 停靠点访问 20% / 合同完成 25% 计算 0–100%。
- **到访城市**：第一次进入一座城、第一次开上一条路、第一次到某个停靠点、第一次看见地标，都会被记进存档并弹提示。
- **城市 mastery**：铜 ≥25 / 银 ≥55 / 金 ≥80（探索度 40% + 合同完成 40% + 平均星率 20% → 0–100 分）。城市名片页看得到四维进度、完成单数、最佳星与距下一级。
- **23 项成就**：启程 / 驾驶 / 探索 / 每日 / 经营 5 组——从「首单启程」「首访三城」到「地标全发现（20）」「一城百探」「每日三连」「三星大师」「三城车库」「司机班底」「声望卓著」。

#### 把小车队经营起来

- **4 款卡车**：山城轻骑（入门，新档自带）、秦川中卡（¥26,000）、雾都电驱（¥38,000）、成渝重卡（¥46,000）——载重、油耗、速度与限时余量各不相同；按等级解锁、按需切换。
- **3 城车库**：山城车库（初始）、长安车库（¥32,000）、蓉城车库（¥36,000）；每座可升 Lv.1→Lv.3（¥12,000 / ¥20,000），提升该城驻场司机收入，并触发车库分成。
- **6 名司机**：从 ¥6,000 的周师傅到 ¥18,000 的苏师傅；可指派到已拥有车库的城市或走廊岗位，每次结算带来被动收入。
- **贷款 / 信用**：信用分 300–850，额度随等级、车库数、信用分与声望增长；¥1,000 整数倍借还，欠款按 1.5%/2.0% 计息，按时还款涨信用。
- **公司等级 / 声望**：Lv.1–10（新锐 → 成长 → 知名 → 区域龙头 → 全国联运），声望 0–1000（新锐 / 可靠 / 知名 / 传奇）；品牌色与公司名可循环切换。
- **存档 v4**：探索、成就、车库、司机、贷款、市场刷新状态全部进新档；**旧版 v1/v2/v3 存档自动归档为 `shanhai_career_legacy_v{1,2,3}.json`，不迁移、不崩溃，M4 从头开始**；损坏档走 `.corrupt`，合法 v4 `.bak` 可恢复。

#### 也是「不赶时间」的驾驶

WASD/方向键驾驶，`Space` 手刹，`F` 定速巡航，`C` 切换视角，`H` 鸣笛，`Esc` 暂停；昼/暮/夜与天气变化，雨夜与黄昏的路面反光、路灯、地标轮廓灯和城市橱窗光，是这一路最值得慢慢看的部分。

---

## 2. 特性列表（可粘贴）

- 🗺️ **同一无缝连续世界**：重庆、西安、成都 + 渝陕（G65）、成渝（G85）两条城际走廊，同一 World 内自由开、连续旅程、无传送无加载屏（分区按需流式构建）。
- 🏙️ **三座真实城市（XL-A 实测 PASS）**：重庆 23.27 km / 616 栋 / 35 停靠；西安 24.77 km / 556 栋 / 32 停靠；成都 26.89 km / 642 栋 / 32 停靠；每城 8 街区、3 项独有玩法机制。
- 🏯 **19/19 组真实地标复刻**：洪崖洞、来福士/朝天门、解放碑、李子坝、长江索道/东水门大桥、盘龙立交；西安城墙/永宁门、钟楼+鼓楼、回民街、大雁塔、兵马俑；宽窄巷子、熊猫基地、锦里/武侯祠、安顺廊桥、春熙路/太古里、天府广场/双子塔、杜甫草堂/浣花溪、环球中心。每件带参考图、规划、验收与 22 张「参考 vs 复刻」对比图。
- 🛣️ **两条城际走廊**：渝陕 G65 17.04 km（3 服务区、华蓥山隧道 260 m、嘉陵江特大桥 280 m、2 龙门架、临潼兵马俑地标位、3 停靠）；成渝 G85 16.38 km（2 服务区、缙云山隧道 260 m、沱江特大桥 280 m、2 龙门架、2 停靠）；跨城长途运单。
- 📦 **动态运单市场**：16 条动态单 / 3 条每日挑战 / 15 张特色合同；按日期 seed、刷新与完成补位；12 货类、加急/特急、昼/暮/夜班次。
- 🅴 **多停靠点装卸**：1–3 站取货/中转/卸货，低速停靠圈按 `E`，HUD 站点进度，跨站货损与用时，最后一站结算。
- 🧭 **探索与收集**：道路/地标/停靠点/合同四维探索度，到访城市，铜/银/金城市 mastery，23 项成就。
- 🚛 **联运经营**：4 款卡车、3 城车库（可购可升级）、6 名司机（可雇可指派）、贷款与信用、公司等级与声望、品牌。
- 🎯 **3 城 × 3 独有机制**：山城坡道 / 两江夜景急送 / 火锅生鲜冷链；古城墙环线 / 文物易碎专运 / 文旅夜游线；川西平原绿道环线 / 川味美食专送 / 熊猫文旅线。
- 💾 **全新存档 v4**：旧 v1/v2/v3 档自动归档不迁移；损坏档走 `.corrupt` / `.bak` 恢复；不崩、不丢旧文件。
- 🖥️ **PC 原生**：Unreal Engine 5.9、1440×900 设计基准、简体中文界面；单机离线；键盘 + 鼠标。
- ⚠️ **原型声明**：当前为 **0.9.0 非商业原型**，未发售、暂不售卖；无安装器/签名/法律复核/联机。

---

## 3. 截图位（`docs/screenshots/`，**51 张 · 114–164 · 1440×900**）

> 全部为实机截图（`-ShanhaiScript=world/chongqing/xian/chengdu/corridor/market/explore/career/multistop`，0 Fatal/Ensure/Save failed）；由 lead 统一编号入库。**16:9（1920×1080）商店截图尚未制作**（现有为 16:10）。

### 3.1 连续世界 / 主菜单 / 旅程（114–128，15 张，world 终版重拍：`cb-world` 05:35–05:37，走廊扩容后）

| 编号 | 文件 | 内容 |
|---|---|---|
| 114–116 | `114-world-menu-chongqing.png`、`115-world-menu-xian.png`、`116-world-menu-routes.png` | 主菜单城市选择（重庆 / 西安 / 城际线路） |
| 117–122 | `117-world-chongqing-jiefangbei.png`、`118-world-chongqing-hongyadong.png`、`119-world-xian-yongningmen.png`、`120-world-xian-dayanta.png`、`121-world-chengdu-kuanzhai.png`、`122-world-chengdu-chunxi.png` | 三城地标实机（解放碑/洪崖洞/永宁门/大雁塔/宽窄/春熙） |
| 123–125 | `123-world-corridor-bridge.png`、`124-world-corridor-tunnel.png`、`125-world-corridor-lintong.png` | 渝陕走廊（大桥 / 隧道 / 临潼） |
| 126–128 | `126-world-journey-leaving-chongqing.png`、`127-world-journey-on-corridor.png`、`128-world-journey-xian-arrival.png` | 连续旅程（出城 → 走廊 → 抵西安） |

### 3.2 跨城 / 新地标 / 夜景（129–139，11 张）

| 编号 | 文件 | 内容 |
|---|---|---|
| 129–131 | `129-chongqing-libazi-monorail.png`、`130-chongqing-ciqikou-oldstreet.png`、`131-chongqing-chaotianmen-dock.png` | 重庆：李子坝轻轨 / 磁器口老街 / 朝天门码头 |
| 132 | `132-xian-zhonglou-street.png` | 西安：钟楼街景 |
| 133–135 | `133-chengdu-caotang-thatch.png`、`134-chengdu-dufu-oldstreet.png`、`135-chengdu-global-center.png` | 成都：草堂茅屋 / 杜甫老街 / 环球中心 |
| 136–137 | `136-corridor-lintong-terracotta.png`、`137-corridor-chengyu-bridge.png` | 走廊：临潼服务区旁（`ue-wc-corridor-07-cor_lintong_terracotta`，S0−12 机位只见高速/松林——**临潼地标在走廊服务区旁、此机位未入画**；外景见 `world` 12 / 馆体被树挡一角；坑内军阵见 previews/compare）/ 成渝沱江特大桥（`ue-wc-corridor-11-cor_chengyu_bridge`）；走廊 14 张 `ue-wc-corridor-01..14` 在 `artifacts/ue/`（不入 docs/screenshots 名额） |
| 138–139 | `138-chengdu-kuanzhai-alley.png`、`139-chongqing-panlong-street.png` | 成都宽窄巷 / 重庆盘龙街景 |

### 3.3 玩法 UI（140–149，10 张）

| 编号 | 文件 | 内容 |
|---|---|---|
| 140–142 | `140-freight-market-16-offers.png`、`141-market-daily-challenge.png`、`142-market-featured-contracts.png` | 货运市场 16 单 / 每日挑战 / 特色合同 |
| 143–145 | `143-multistop-stop1-done.png`、`144-multistop-stop3-ready.png`、`145-multistop-result.png` | 多停靠 ①完成 / ③就绪 / 结算 |
| 146–147 | `146-explore-city-cards-mastery.png`、`147-explore-achievements-23.png` | 城市名片 mastery / 23 成就 |
| 148–149 | `148-garage-ops-trucks-garages.png`、`149-garage-finance-loans.png` | 车库经营（车/库/司机）/ 财务贷款 |

### 3.4 三城 XL-A 实机（150–164，15 张：重庆 5 / 西安 5 / 成都 5）

| 编号 | 文件 | 内容 |
|---|---|---|
| 150–154 | `150-chongqing-jiefangbei.png`、`151-chongqing-hongyadong.png`、`152-chongqing-chaotianmen-raffles.png`、`153-chongqing-suodao-bridge.png`、`154-chongqing-panlong-interchange.png` | 重庆：解放碑 / 洪崖洞 / 来福士·朝天门 / 索道·东水门大桥 / 盘龙立交 |
| 155–159 | `155-xian-yongningmen.png`、`156-xian-zhonglou.png`、`157-xian-gulou.png`、`158-xian-huiminjie.png`、`159-xian-dayanta.png` | 西安：永宁门 / 钟楼 / 鼓楼 / 回民街 / 大雁塔 |
| 160–164 | `160-chengdu-panda-base.png`、`161-chengdu-chunxi-ifs.png`、`162-chengdu-tianfu-square.png`、`163-chengdu-jinli.png`、`164-chengdu-anshun-bridge.png` | 成都：熊猫基地 / 春熙路 IFS / 天府广场 / 锦里 / 安顺廊桥 |

> 备注：world-core 可能在收尾时再刷 114–128 / 123–125 / 129–139 / 150–164；**总数仍为 51 张**。`docs/screenshots` 由 P1 时的 15 张扩至 **51 张**（达标 ≥40）。

### 3.5 地标对比图（`docs/landmark_refs/<city>/*_compare.png`，**22 张**，覆盖 19 地标）

左 = 参考照片（带来源标注），右 = 复刻预览（front/f34/night/closeup/inset）。
- 重庆 **6 张**：`cq_hongyadong`、`cq_raffles`、`cq_jiefangbei`、`cq_liziba`、`cq_cablecar_bridge`、`cq_panlong_interchange`。
- 西安 **8 张**：`xa_giant_pagoda`、`xa_citywall`、`xa_bell_drum_tower`、`xa_drum_tower`、`xa_huiminjie`、`xa_muslim_street`、`xa_bingmayong`、`xa_terracotta`（含别名与独立卡）。
- 成都 **8 张**：`cd_kuanzhai`、`cd_panda`、`cd_anlan_bridge`、`cd_jinli`、`cd_chunxi`、`cd_tianfu`、`cd_dufu`、`cd_global_center`。

---

## 4. 系统需求与性能

> 实测机：**Intel Core i3-14100F / 16 GB / NVIDIA GeForce RTX 3050（独显，DirectX 12）/ Windows Server 2022 26H2（干净机）**；bench 为 1440×900 窗口、25 s 采样 × 2 repeats（warm-up 4.5 s）。`city` 取 `wc-bench-clean.log`（05:21–05:28）；`highway` 取走廊扩容后 `wc-bench-highway-final.log`（05:45–05:48，最终 17.04 km 渝陕走廊二进制、单进程）。r26 包体：Dev **55 文件 / 2,523.9 MiB**（≈2.65 GB 十进制）、Shipping **39 文件 / 2,312.2 MiB**（≈2.42 GB）；系统需求以该实测与 r26 打包为准。

| 项 | 最低（参考实测机） | 推荐（草案） |
|---|---|---|
| 操作系统 | Windows 10 / 11 64 位（实测 Windows Server 2022 26H2） | Windows 11 64 位 |
| 处理器 | 4 核 Intel Core i3-14100F（实测） | 6 核 Intel Core i5 / AMD Ryzen 5 同级 |
| 内存 | **16 GB**（实测） | 16–32 GB |
| 显卡 | NVIDIA GeForce RTX 3050 同级独显（支持 DX12 / SM6） | 独立显卡（显存 ≥8 GB） |
| 分辨率 | 1920×1080（设计基准 1440×900） | 1920×1080 高画质 |
| 存储 | SSD；约 2.6 GB（Dev 包 2,523.9 MiB / Shipping 2,312.2 MiB，另留余量） | SSD；约 3 GB 以上余量 |
| 输入 | 键盘 + 鼠标 | 键盘 + 鼠标（**无手柄/方向盘支持**） |
| 网络 | 不需要（单机离线） | — |

**性能门槛（`MULTICITY_MASTER_PLAN.md` §2.7）**：High 平均 ≥60 fps、1% low ≥30 fps、p99 ≤40 ms；Medium 平均 ≥90；Low 平均 ≥120。
**bench 场景**：`city` = 重庆主城（S=120，解放碑街区）；`highway` = 渝陕走廊（S=2480，过桥后开放高速段）。

| 场景 / 档位 | run | 平均 fps | 1% low fps | p99 ms | 达标 |
|---|---|---|---|---|---|
| city / High | run1 / run2 | **99.3 / 96.2** | **60.6 / 50.3** | **14.35 / 15.68** | ✅ |
| city / Medium | run1 / run2 | **106.2 / 105.8** | **60.9 / 67.6** | **13.85 / 13.13** | ✅ |
| city / Low | run1 / run2 | **133.7 / 128.3** | **59.2 / 69.3** | **11.58 / 11.86** | ✅ |
| highway / High | run1 / run2 | **114.1 / 106.3** | **99.8 / 55.3** | **9.77 / 14.28** | ✅ |
| highway / Medium | run1 / run2 | **110.0 / 115.0** | **44.0 / 71.2** | **16.78 / 12.26** | ✅ |
| highway / Low | run1 / run2 | **137.9 / 140.8** | **66.2 / 57.4** | **11.64 / 12.30** | ✅ |

> `wc-bench-highway-final.log`（05:45–05:48）：走廊扩容后 17.04 km 渝陕走廊布局、单进程、最终二进制；High/Med/Low × run1/run2 全部达门槛。旧 `wc-bench-clean.log`（05:21–05:28）的 highway 数据为扩容前布局（run1 又受外部并发污染而无效），**均不再计入终版**，仅作历史参考；`city` 数字仍取 `wc-bench-clean.log`（99.3/106.2/133.7 与 96.2/105.8/128.3）。

---

## 5. 素材许可与真实地标提示

- **当前仅非商业原型**：项目**暂不售卖、不公开发行**；真实城市名与真实地标仅用于原型阶段的造型对照与玩法验证。**商业发行前必须复核图像、建筑、商标、字体与第三方素材许可**（本轮未做法律复核）。
- **参考图**：Wikimedia Commons / Pexels / Pixabay / Unsplash / 旅游与新闻公开网页图等，**仅作内部造型对照**，不写入 GLB 贴图、不随游戏资产分发；逐张来源/作者/许可记在各城 `docs/landmark_refs/<city>/SOURCES.md`；带水印图仅内部参考，已尽量替换 clean 参考（回民街/兵马俑 R2 已清 Alamy/NatGeo 水印图）。
- **Megascans / Fab 扫描件**（Fab Standard License，Free，非生成式 AI）：旧 19 件（`artifacts/fab/`）+ M4 新下 11 件（`artifacts/fab_m4/`）；可作游戏资产，**不得单独转售/再分发原始素材**；原始下载不入库。M4 确认用于最终 GLB 的 Fab 件 3 件：`terracotta_warrior_pixol3d`（兵马俑 1 尊主俑原模）、`chinese_kneeling_archer_qin_raw_scan`（兵马俑 2 尊跪射俑）、`stone_carved_lion_tingtingyang`（石狮）；其余 8 件仅为候选池/未采用（以各城 `SOURCES.md` 为准）。台账 [`FAB_SCANS.md`](FAB_SCANS.md)。
- **CC0**：mint.gg 模型（车辆/建筑/行人/地标拼装材，模型页标注 CC0 1.0；多为低模，仅拼装材/远景）、Poly Haven PBR 贴图/HDRI（CC0）——可自由使用；仍登记出处。
- **CC-BY**：Terracotta Warrior · **Pixol3d**（CC-BY）；Qianlong Emporer Incense Burner · **artfletch**（CC-BY；**未采用，仅候选**）。**若公开发行，已采用的 CC-BY 素材（Pixol3d）必须署名并在游戏内 Credits/NOTICES 列出**；当前原型阶段先登记在 `SOURCES.md` / `FAB_SCANS.md`。Stone Carved Lion · **tingting Yang**、Bamboo Plant · **ProjectDot**、Chinese Kneeling Archer · **JordanFry3D** 为 Fab 免费 Standard License。
- **字体**：Noto Sans SC（OFL 1.1）、霞鹜文楷 LXGW WenKai（OFL 1.1）；旧系统字体已从运行时清除。
- **引擎**：Unreal Engine 5.9（Epic Games EULA）。
- **商业发行前检查**：① 素材许可与署名清单（Pixol3d CC-BY、Fab Standard 条款）；② 真实建筑/城市名/商标/标识（如 IFS、环球中心、品牌店招）的授权或替换；③ 参考图不得随包分发；④ 生成式 AI 声明（素材为摄影测量扫描/CC0/自建或手写程序化，非生成式）；⑤ EULA/隐私政策/年龄分级。

---

## 6. 内部备注（**勿粘贴到商店后台**）

- **事实基线**：`main` @ `5f4b4ac`（代码/内容定稿）+ 本轮 release docs patch（2026-12-22 06:05 HKT）。**当前仍为 No-Go（非商业原型，未达可上架；暂不售卖）**；不能宣称「已上架」「已商业发行」「已 1.0 正式发售」。
- **已实跑通过（同一二进制 + 最终 inl）**：
  - 三城 XL-A `PASS`：重庆 `cc-chongqing2.log` / `wc-chongqing-v3.log`：23.27 km / 8 区 / 616 栋（246 扫描 + 370 mint）/ 121 塔 / 6 地标 / 35 停靠 / placed=6/6；西安 `cx-xian2.log` / `cx-xian3.log`：24.77 km / 8 区 / 556 栋（147 扫描）/ 98 塔 / 5 地标 / 32 停靠 / placed=5/5；成都 `cc-chengdu-final.log` / `cc-chengdu-final2.log`：26.89 km / 8 区 / 642 栋（197 扫描）/ 130 塔 / 8 地标 / 32 停靠 / placed=8/8；0 Fatal/Ensure/Save failed。
  - 玩法 4 脚本 `RESULT: ALL PASS`：`gc-market5.log`（39 s，43 PASS/0 FAIL）、`gc-explore3.log`（72 s，47/0）、`gc-career3.log`（104 s，50/0）、`gc-multistop5.log`（61 s，22/0）。
  - 地标 19/19 PASS（`SOP_STATUS.md` 05:24）；compare 22 张；21 个 landmark 组已导入（含别名）。
  - 截图 51 张（114–164，1440×900；114–128 为扩容后 `cb-world` 终拍；136 = `ue-wc-corridor-07-cor_lintong_terracotta`、137 = `ue-wc-corridor-11-cor_chengyu_bridge`；走廊 14 张在 `artifacts/ue/` 不入库）；bench：city 3 档 × 2 轮（`wc-bench-clean.log`）+ highway 3 档 × 2 轮（走廊扩容后 `wc-bench-highway-final.log`，17.04 km 布局）全部过门槛。
  - r26 打包/校验：**Dev 55 文件 / 2,646,506,088 B = 2,523.9 MiB**（≈2.65 GB；Engine 27 + Shanhai 19 + Licenses 5 + 根 4；`Shanhai.exe` 启动器 ~298 KB + 游戏体 352 MB；05:51:10–05:54:46，3 分 36 秒）；**Shipping 39 文件 / 2,424,494,856 B = 2,312.2 MiB**（≈2.42 GB；Engine 11 + Shanhai 19 + Licenses 5 + 根 4；启动器 + `Shanhai-Win64-Shipping.exe` 179.7 MB；05:55:10–05:59:09，3 分 59 秒）。两包 `verify_brand.ps1` **OK（各 2/2 exe）**；新包冒烟：Dev 根启动器跑 `chongqing` → `PASS (XL-A)`（616 栋等原样，14 张图）；Shipping 根启动器跑 `world` → 15 张图（含抵西安）；0 critical；运行产物已清。详见 [`QA_CHECKLIST.md`](QA_CHECKLIST.md) R-01..R-06、[`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md) REL-M4-06..09。
- **仍待完成 / 非阻断**：16:9 商店截图、Logo/胶囊/Key Art/预告片/Press Kit 未制作；无安装器/签名/法律复核/联机；真实键鼠人工 QA 未做；三城机制独立验收/反向旅程未做。README 已同步终版（`5b714e1`，05:55 HKT）。
- **禁止写入商店页的已删 / 未做内容**：船 / 运河 / 枫桥号 / 乌篷船 / 旧山海城 / 山路 / 海岸 / 多地貌（雪原、高原等）/ 联机 / Co-op / 手柄 / 英文 UI / 移动端 / 主机 / 创意工坊 / 拍照模式 / 电台音乐；`xa_datangu` 未做不在清单。旧 M3 内容已归档 tag `legacy-shanhai-r25`。
- **不要使用**「已上架 / 已商业发行 / 1.0 正式版 / 可购买」等表述；本页为内部草案，对外前需 lead 与用户确认（当前**非商业原型、暂不售卖**）。

---

## 7. 发布前待办（商店页相关）

- [x] r26 Dev/Shipping 打包 + `verify_brand` + 新包实跑（已通过；数据见 §6）
- [ ] 确定定价/发售日（当前：未定，原型阶段不售卖）、英文名定稿与英文商店文案/英文 UI 决策
- [ ] 16:9 1920×1080 商店截图与 Key Art / Logo / 胶囊图 / 预告片（见 [`RELEASE_MATERIALS.md`](RELEASE_MATERIALS.md)）
- [ ] 商业发行前法务复核：素材许可 / Pixol3d CC-BY 署名 / 真实建筑与商标 / 参考图不随包
- [ ] 用户明确同意「可售卖」前，页面保持**非商业原型、暂不售卖**口径
