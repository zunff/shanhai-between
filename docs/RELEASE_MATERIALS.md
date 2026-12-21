# 发布素材与第三方资产许可盘点 / Release Materials & License Inventory

> **项目**：《山海之间 / Shanhai Between》 · **基线**：`main@2448b6d`（2026-12-21）；打包版 03:52 产出 / 03:53 重打包（对应源码 `7eb4045`，Win64 Development 1.16 GB）
> **盘点日期**：2026-12-21 · **方式**：PowerShell 列目录/尺寸/修改时间、`git ls-files` 计数、逐张抽看截图（`read_image`）、阅读 `docs/ASSET_SOURCES.md`、`docs/asset_catalog_scout.md` 摘要、`assets/external/SOURCES.md` + `manifest.json`、各 `tools/blender/*` 来源记录。
> **配套**：[`STORE_PAGE.md`](STORE_PAGE.md)（文案）、[`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md)（REL-M/REL-L 门禁）、[`QA_CHECKLIST.md`](QA_CHECKLIST.md)（DEF 缺陷编号）。
> **本轮约束**：只新建文档，未重拍/生成/修改任何图片或源码；以下状态为仓库实测快照。

---

## 0. 结论摘要

| 维度 | 现状 | 结论 |
|---|---|---|
| 实机截图 | **`docs/screenshots` 共 44 张 PNG（不是 50 张）**，全部 1440×900，git 跟踪，合计 71.8 MiB；自动脚本原始产出 48 张在 `artifacts/ue/`（不入库） | 数量口径需更正（ROADMAP §7 写 50 张）；16:10 非商店主流 16:9；**约 8–10 张较早截图反映旧界面/旧数值，需重拍** |
| 可直接用的高质量画面 | 海岸追尾/近景/驾驶室（38/39/40）、山路追尾（03）、高速追尾（17）、运河廊桥与驾驶舱（12/13）、最新 Ledger（28）、结算明细（27b）等 | 足以组成 6–8 张「候选精选」，但**正式商店图建议在最终构建上以 1920×1080 重拍**（含最新 UI、合理的演示存档、去掉尚未生效的 `F 巡航` 键位提示） |
| 封面 / Logo / 胶囊 | **完全没有**：无 Logo 矢量/透明 PNG、无封面/key art、无任何胶囊图、无库素材、无预告片；游戏内标题是 Slate 实时文字（依赖系统楷体），不是可交付的 Logo 资源 | **最大发布物料缺口**；`logo_shanhai.jpg`/`LOG_Logo.glb` 是游戏内「山海物流」招牌，不是游戏 Logo |
| 视频 | 无任何录屏/预告片/动图 | 未开始 |
| 第三方资产许可 | 已检查的随仓库/烘焙进 GLB 的外部素材**全部 CC0 1.0**（Poly Haven / ambientCG）或项目原创；Fab 候选未下载/未使用；**未发现来源不明素材** | 资产来源链总体健康；**主要风险是 Windows 系统字体被复制进打包目录（55.4 MiB）随包分发**，需替换为 OFL 字体或取得授权；另需补 `NOTICES/CREDITS`、核对烘焙签名中的系统字体、补全引擎声明 |
| 音频 | 7 个原创程序化合成 WAV（`assets/audio`，1.25 MiB）；无音乐/电台；**未人耳试听** | 无版权问题；质量待试听 |
| 现有文档口径 | `docs/ASSET_SOURCES.md` §4 仍写「UE 版当前无音频」；ROADMAP §7 写「50 张截图」；README 操作表仍列 `F 定速巡航`（源码未接线） | 发布前同步修订 |

---

## 一、已有截图分类与逐张盘点（44 张 · 全部 1440×900）

### 1.1 目录事实

- `git ls-files docs/screenshots` = **44** 个 PNG；`Get-ChildItem docs/screenshots -Filter *.png` = 44；全部 **1440×900**；合计 **71.8 MiB**；无其他尺寸/重复 `.png.png` 文件。
- 自动演示脚本原始产出在 `artifacts/ue/`（**48 张**，不入 git）：`shots` 16 + `highway` 6 + `weather` 6 + `coast` 6 + `garage` 14 = 48。`docs/screenshots` 中未收录的 4 张为 `ue-gr-02/04/05/08` 等过程图；`23–27`、`27b`、`28–30`、`43` 来自 `garage` 脚本的精选帧。
- **“50 张”口径来源**：任务下发与 ROADMAP §7 写「50 张截图」，与目录实际 **44 张**不符（本轮未改 ROADMAP；建议改为 44 张，或等重拍后再更新数字）。
- 所有截图均为**实机 1440×900 运行画面**（含 HUD/UI），不是概念图或渲染图；带中文界面与 HUD 数据。多数截图中的资金、等级、趟数为历史累计测试档（如 ¥135,114 / Lv.5 / 66 趟、¥180,897 / Lv.6 / 84 趟），**不是新档值**；对外使用时需用演示存档重拍或注意不要误导。

### 1.2 新鲜度分级（依据文件修改时间 + 逐张抽看）

| 级别 | 时间 | 含义 | 涉及文件 |
|---|---|---|---|
| **A · 最新** | 03:35–03:49 | 含「连洁」奖金 / 连洁纪录 / 逐项明细的最新界面 | `27b`、`28` |
| **B · 03:31 重拍** | 03:31 | 当前主流程与 5 合同/投资/时段/三视角/实时后视镜/结算明细（含时效/节能）；**结算明细早于 03:35 连洁上线**，`07/16/22` 的明细行缺少「+ N 连洁」项；`01–22、31–36` 均属此级 | `01–22`、`31–36` |
| **C · 02:42 前后** | 02:42 | 5 行合同板 + 投资卡 + 时段胶囊已有，但**早于 02:58 限时合同标签、03:02 逐项明细、03:21 第二辆车、03:35 连洁奖金、03:50 连洁纪录**；部分数值/状态旧 | `23`、`26`、`27`、`29`、`43` |
| **D · 02:16–02:25** | 02:16 或 02:25 | 海岸场景/地标与公司改名之后、限时/明细/连洁之前；`42` 为旧结算页（无逐项明细）；`30` 为品牌切换演示但画面仍是山海橙/山海联运且数值旧 | `30`、`37–42` |
| **E · 过时界面** | 01:24–01:33 | 旧版 4 行合同板（无海岸合同/无时段胶囊/无连洁）；`24` 甚至无投资卡、底部还写「即将开放」 | `24`、`25` |

> 注：文件名为 `30-garage-brand.png` 的截图，画面实际是「山海联运 · 品牌 山海橙 / Lv.4 / ¥103,926 / 57 趟 / 1 辆 / 7/8」，并非换品牌后的状态（README 称其为「更换品牌后的车库」——实际未体现或拍早了）。**不要用于商店**。

### 1.3 分组逐张清单

#### A. 主菜单（2 张）

| 文件 | 画面内容 | 时间/级别 | 商店可用性 |
|---|---|---|---|
| `01-menu.png` | 主菜单全屏：标题「山海之间」、两种模式卡、右上资金 ¥154,948、车库入口、页脚 `PROLOGUE BUILD 0.2.0 · UNREAL ENGINE 5.9` | 03:31 · B | **备选**（视觉完整；但页脚版本 0.2.0 与候选 0.9.0 不符、资金为累计档；正式商店建议重拍） |
| `08-menu-again.png` | 自动演示回菜单后的第二次菜单画面 | 03:31 · B | 仅留档 / 备选（与 01 重复） |

#### B. 山路冷链 / 重卡主流程（6 张）

| 文件 | 画面内容 | 时间/级别 | 商店可用性 |
|---|---|---|---|
| `02-truck-start.png` | 山路起步（海港冷链仓一带，HUD 初始状态） | 03:31 · B | 备选 |
| `03-truck-chase.png` | 山路追尾视角：林间弯道、重卡+冷藏半挂、前方慢车与对向车、HUD（速度 53 km/h） | 03:31 · B | **推荐**（核心驾驶画面） |
| `04-truck-close.png` | 山路侧后近景：车身「山海物流 SH-0427 / 12.4t / -18°C」涂装与挂车细节、林间公路 | 03:31 · B | **推荐备选**（车体美术近景；顶部 Toast 略挡画面） |
| `05-truck-cab.png` | 山路第一人称驾驶室：方向盘/仪表、左右实时虚拟后视镜、前方林间道路 | 03:31 · B | **推荐备选**（座舱+后视镜） |
| `06-truck-bay.png` | 云岭配送中心靠台：金色泊位圈/月台/雨棚/建筑 | 03:31 · B | 备选 |
| `07-truck-result.png` | 山路结算页：S 丝滑抵达，¥2,388 = 1680 基础 + 420 洁净 + 168 车库 + 120 节能 · 司机 +780；用时 00:17 | 03:31 · B | **需重拍**（明细缺「连洁」项；00:17 为自动演示短程；累计 ¥158,116/65 趟为测试档） |

#### C. 运河篇「枫桥号」（8 张）

| 文件 | 画面内容 | 时间/级别 | 商店可用性 |
|---|---|---|---|
| `09-canal-start.png` | 柳浪渡口起步，运河、水乡建筑与前方桥梁 | 03:31 · B | 备选 |
| `10-canal-chase.png` | 运河追尾视角：枫桥号、水面、两岸建筑 | 03:31 · B | 备选 |
| `11-canal-tongji.png` | 穿过通济桥（石拱桥） | 03:31 · B | 备选 |
| `12-canal-yanyu.png` | 烟雨廊桥前高位全景：枫桥号全船、廊屋瓦顶、灯笼、水乡民居、水面 | 03:31 · B | **推荐**（水乡特色主画面） |
| `13-canal-fp-yanyu.png` | 枫桥号驾驶舱：黄铜舵轮、罗盘/车钟、灯笼、窗棂、前方廊桥与廊下灯影，顶部 Toast「穿过烟雨廊桥 · 廊屋灯火」 | 03:31 · B | **推荐**（全作最有辨识度的座舱画面） |
| `14-canal-hongqiao.png` | 穿过虹桥（红色钢系杆拱桥） | 03:31 · B | 备选 |
| `15-canal-dock.png` | 枫桥码头靠泊：船头、码头门楼与沿河建筑 | 03:31 · B | 备选 |
| `16-canal-result.png` | 运河结算页：S 丝滑靠泊，¥1,771 = 1280 基础 + 360 洁净 + 131 车库 · 司机 +780；三桥 3/3 | 03:31 · B | **需重拍**（明细缺连洁；00:35 自动演示；累计 ¥160,667/14 趟旧档） |

#### D. 山海高速 SH-EX（6 张）

| 文件 | 画面内容 | 时间/级别 | 商店可用性 |
|---|---|---|---|
| `17-highway-chase.png` | 高速追尾：双向四车道、中央隔离带、路灯、门架、车流、林带（77 km/h） | 03:31 · B | **推荐**（与山路/海岸明显不同的道路类型） |
| `18-highway-cockpit.png` | 高速第一人称驾驶室（带实时后视镜） | 03:31 · B | 备选 |
| `19-highway-close.png` | 高速侧后近景 | 03:31 · B | 备选 |
| `20-highway-chase2.png` | 高速弯道追尾，多车流入镜 | 03:31 · B | 备选 |
| `21-highway-bay.png` | 高速靠台（云岭服务区泊位）：画面被雨棚大面积遮挡、只能看到月台与建筑一角（已知问题 `ue-hw-05-bay`） | 03:31 · B | **不可用于商店 / 需重拍**（机位被雨棚遮挡，构图差） |
| `22-highway-result.png` | 高速结算页：S，¥3,186 = 2100 基础 + 480 洁净 + 206 车库 + 280 时效 + 120 节能 · 司机 +780；00:23 | 03:31 · B | **需重拍**（明细缺连洁；00:23 自动演示；但它是旧图里最接近完整明细的一张） |

#### E. 车库 / 合同 / 投资 / 结算明细 / 成就经营（9 张）

| 文件 | 画面内容 | 时间/级别 | 商店可用性 |
|---|---|---|---|
| `23-garage-hub.png` | 车库调度台 + 5 行合同板（山路/高速/水乡/夜路/海岸）+ 投资卡（满级/已购/已满员）+ 时段胶囊；¥135,114 / Lv.5 / 66 趟 / 8/8 | 02:42 · C | **需重拍**（早于 02:58 限时标签/03:02 明细/03:35 连洁；高累计档；界面结构正确，是「经营界面」首选重拍底稿） |
| `24-garage-locked.png` | 旧版 4 行合同板：夜路建材锁定态/Lv.1、无投资卡、无时段胶囊、4/8 成就，底部还写「车库/购车/雇司机即将开放」 | 01:24 · E | **不可用（过时界面）** |
| `25-garage-after-run.png` | 旧版 4 行合同板 + 投资卡（已购第二车库等）+ Lv.2 / 7/8；无海岸合同、无时段胶囊 | 01:33 · E | **不可用 / 需完整重拍**（过时界面） |
| `26-garage-investments.png` | 车库投资卡区，顶部 Toast「司机已满员 / 车队现有 3 名司机」；全部升级满级/已购/已满员、8/8 | 02:42 · C | **不可用 / 需重拍**（文件名承诺「投资卡」但画面是全满级 + 满员 Toast，未能展示购买过程；且早于新功能） |
| `27-garage-invested.png` | 投资后车库：Lv.5 / ¥142,246 / 68 趟 / 1 辆 / 2 座 / 3 名 / 8/8；卡片显示已满级/已购/已满员 | 02:42 · C | **需重拍**（仅 1 辆车、未展示第二辆车/连洁/限时；数值旧） |
| `27b-invested-result.png` | **高速结算完整明细**：S，¥3,266 = 2100 基础 + 480 洁净 + 206 车库 + 280 时效 + 120 节能 + 80 连洁(2连) · 司机 +780 · 累计 ¥172,685 · 已完成 68 趟；Lv.6；00:03 | 03:35 · A | **推荐（有条件）**：最能证明经济系统深度；但 00:03 是自动演示瞬移值、累计 ¥17 万/68 趟过大；正式商店图建议在演示档重拍真实用时版本 |
| `28-ledger-achievements.png` | 成就与经营：山海联运/山海橙、Lv.6、资金 ¥180,897、84 趟（重卡 70·运河 14）、64.0 km、洁净 49/剐蹭 0、连洁纪录 当前 4 连·最佳 4 连、最佳用时 重卡 24.0 s/运河 35.3 s、升级进度 Lv.3/0/0、合同 49 单/高速 38 趟、车辆 2/车库 2/司机 3；右侧 8/8 成就 + 司机名册（+¥780/趟） | 03:49 · A | **推荐**（最新、信息最完整；但为累计测试档，正式图建议用中等进度演示档重拍，或保留作为「后期经营」示意） |
| `29-ledger-brand.png` | 成就与经营（云岭冷链 · 雾青品牌）：Lv.5 / ¥142,246 / 68 趟 / 8/8 / 3 名司机；**无「连洁纪录」行**（仅 9 行统计） | 02:42 · C | **需重拍**（缺少连洁纪录行，早于最新 Ledger；品牌色演示可保留重拍） |
| `30-garage-brand.png` | 文件名「garage-brand」，画面实际仍是山海联运/山海橙、¥103,926 / Lv.4 / 57 趟 / 1 辆 / 2 座 / 3 名 / 7/8；无连洁；**品牌未切换** | 02:16 · D | **不可用（名实不符/旧状态）** |

#### F. 天气 / 时段预设（6 张，03:31 重拍）

| 文件 | 画面内容 | 时间/级别 | 商店可用性 |
|---|---|---|---|
| `31-garage-noon.png` | 车库 · 正午：时段胶囊「正午」、明亮车库背景与合同板 | 03:31 · B | 备选（天气功能展示；早于连洁但车库界面未受大影响，累计档） |
| `32-weather-noon.png` | 正午 · 山海高速：硬朗日光、清亮山谷与路面 | 03:31 · B | 备选（可与 33/34 组成天气对比） |
| `33-weather-overcast.png` | 阴雨 · 山海高速：铅灰低云、冷雾、低对比、门架与车流 | 03:31 · B | **推荐备选**（天气差异明显；无雨丝，是氛围级） |
| `34-weather-night.png` | 夜晚 · 山海高速追尾：蓝调月夜、路灯与门架轮廓、车流尾灯感；画面偏暗、门架字不可辨 | 03:31 · B | 备选（展示夜景氛围；注意观感偏暗） |
| `35-weather-night-cockpit.png` | 夜晚 · 高速第一人称：座舱仪表/方向盘可读，左右实时后视镜呈深蓝暗部 | 03:31 · B | 备选（夜景座舱；后视镜亮度是已知观感问题 DEF-16） |
| `36-weather-dusk.png` | 黄昏 · 山海高速**第一人称**（回到默认黄昏；与 README「黄昏·默认暮色」的简表描述略有出入，实际为驾驶室视角） | 03:31 · B | 备选（默认黄昏座舱 + 实时后视镜，但高速驾驶室与 18 重复） |

#### G. 海岸公路 SH-C1 与航线图（7 张）

| 文件 | 画面内容 | 时间/级别 | 商店可用性 |
|---|---|---|---|
| `37-coast-board.png` | 车库 · 5 行合同板（海岸专线 ¥2300 高亮）+ 投资卡 + 时段胶囊；云岭冷链/雾青、Lv.4 / ¥86,398 / 52 趟 / 7/8 | 02:16 · D | **需重拍**（无 02:58 限时标签；旧档/旧状态；重拍后作为经营界面候选） |
| `38-coast-chase.png` | 海岸追尾：金色黄昏海面紧贴护栏、红白灯塔、近岸渔船、山路车流、重卡（0.75 km 剩余） | 02:25 · D | **强烈推荐 · 主视觉首选**（全作最强第一印象；画面本身未受后续 UI 变更影响，但需 16:9 重拍） |
| `39-coast-close.png` | 海岸侧后近景：重卡 SH-0427「山海物流」涂装 + 冷机 + 挂车轮组，背景灯塔、渔船、海面与公路弯道 | 02:25 · D | **强烈推荐**（车体+地貌+地标一张讲清） |
| `40-coast-cockpit.png` | 海岸第一人称：方向盘/仪表、左右实时后视镜（可见海面/车身）、落日海面与前方海岸公路 | 02:25 · D | **强烈推荐**（座舱+实时后视镜+海景，技术卖点） |
| `41-coast-bay.png` | 海岸靠台（云岭配送中心）：海湾、月台雨棚、招牌「云岭配送中心」、金色提示条「按 E 靠台卸货 · 结算运费」 | 02:25 · D | 备选（靠台交互展示；无遮挡，比 21 好） |
| `42-coast-result.png` | 海岸结算页（旧版）：S，¥2,484 = 1900 基础 + 400 洁净 + 184 车库（无逐项明细），「营运资金已更新 · 累计 ¥113,718 · 已完成 47 趟」 | 02:25 · D | **需重拍**（旧结算页格式，无明细/连洁/时效/节能行；README 里却作为海岸结算代表图） |
| `43-route-map.png` | 航线网络图：4 节点、4 色线路、5 合同胶囊（山路 ¥2100 已跑 1 次 / 高速急件 ¥2580 已跑 25 次 / 夜路建材 ¥3020 Lv.2 未接单 / 海岸专线 ¥2300 已跑 6 次 / 水乡茶货 ¥1640 已跑 1 次）；图例与汇总「4 线 5 单 · 已解锁 4 座场站 · 时段 黄昏 · 资金 ¥142,246」；底部「1–5 直接单出发」提示 | 02:42 · C | **推荐备选**（功能展示；数字为旧累计档；地图本身不含连洁/限时标签，重拍非必须但建议统一存档与 16:9） |

**逐张统计**：推荐（含强烈推荐/推荐备选）约 11 张（03、04、05、12、13、17、27b、28、33、38、39、40、43 中按等级取舍）；明确过时/不可用 4 张（24、25、26、30）；需重拍或不宜直接上店 10 余张（07、16、21、22、23、27、29、37、42 等）。

---

## 二、6–8 张精选截图建议（商店页 / 媒体 / Press Kit）

### 2.1 推荐组合（8 张，按商店浏览顺序）

| 序 | 文件（现有最佳底稿） | 角色 / 为什么选它 | 建议配文（中文） | 建议配文（English） |
|---|---|---|---|---|
| 1 | `38-coast-chase.png` | **主视觉/首图**：落日海面紧贴护栏 + 红白灯塔 + 渔船 + 车流 + 重卡。一眼建立「山海之间」的独特地貌与慢节奏氛围，比单纯山路/高速更有记忆点。 | 沿着山海海岸，把落日和整片海开进后视镜。 | Follow the coast road as the sun sinks and the whole sea fills your mirrors. |
| 2 | `39-coast-close.png` | **车体与地貌近景**：SH-0427 涂装、冷机、挂车轮组 + 灯塔渔船海岸线，展示自建重卡/半挂精度与美术统一性。 | 13 米冷藏半挂与「山海物流」涂装，都是为这条路一点点搭出来的。 | A 13-metre refrigerated trailer and the Shanhai livery, built piece by piece for this road. |
| 3 | `40-coast-cockpit.png` | **第一人称 + 实时后视镜**：左右虚拟后视镜、方向盘仪表、落日海面；展示本作座舱与实时镜面技术差异点。 | 第一人称驾驶室：两颗实时后视镜，看得见挂车与身后的海岸线。 | First-person cab with two live virtual mirrors — the trailer and the coastline stay in view. |
| 4 | `03-truck-chase.png` | **核心重卡驾驶**：林间山路、重卡+冷藏半挂、同向慢车与对向车、HUD 信息；代表最基础的公路篇循环。 | 山路冷链 SH-0427：穿过松林与暮色，把鲜货送进云岭。 | Mountain Cold-Chain SH-0427: through pine forest and dusk, fresh freight bound for Yunling. |
| 5 | `17-highway-chase.png` | **场景多样性（高速）**：双向四车道、中央隔离带、路灯、门架、更密车流；与山路/海岸形成地貌与路型差异。 | 山海高速 SH-EX：四车道、门架与路灯，赶一段不赶时间的路。 | Shanhai Expressway SH-EX: four lanes, gantries and streetlights — a faster road, still without the rush. |
| 6 | `12-canal-yanyu.png` | **独有的运河/江南水乡**：枫桥号、烟雨廊桥廊屋、灯笼、水乡建筑与水面；与驾驶题材的公路画面形成强反差，是第二卖点。 | 换一种速度：登上枫桥号，从烟雨廊桥下穿过。 | Change pace: board the Fengqiao and glide beneath the lantern-lit Yanyu Bridge. |
| 7 | `13-canal-fp-yanyu.png` | **运河驾驶舱**：黄铜舵轮、罗盘、车钟、灯笼、窗棂与廊桥灯影；全作辨识度最高的内景，说明不是「换皮开车」。 | 枫桥号驾驶舱：舵轮、车钟与廊桥灯火，一船一桥都是景。 | The Fengqiao wheelhouse: brass helm, engine telegraph and lantern light under the covered bridge. |
| 8 | `28-ledger-achievements.png` | **经营与成长深度**：公司名片、连洁纪录、最佳用时、8/8 成就与司机名册；证明不只是风景 demo，有完整循环与长期目标。 | 成就与经营：从第一单到 8 个里程碑，把小车队经营成联运公司。 | Achievements & Operations: from a first delivery to all eight milestones — grow a small fleet into a logistics company. |

> **为何是 8 张、而不是全放风景**：前 7 张覆盖 4 个场景 + 座舱/后视镜/车体细节，第 8 张给出「有经营深度」的证据，回应「这不只是开车看风景」的疑问。Steam 商店页最低要求 5 张，8 张足够；后续加入城市街区后建议再加 1–2 张并重排首图。

### 2.2 备选 / 替换 / 补充

| 文件 | 用途 | 使用条件 |
|---|---|---|
| `27b-invested-result.png` | 替代第 8 张或与其并列：结算逐项明细（基础/洁净/车库/时效/节能/连洁/司机）是最硬的「经济系统」证据 | 推荐**重拍**：用合理演示档、真实用时（非 00:03），保留连洁行 |
| `23-garage-hub.png` | 车库调度台 + 合同板 + 投资卡 + 时段胶囊（最完整的经营界面） | **必须重拍**（当前版限时标签/连洁/数值旧）；重拍后可与 28 二选一或替换第 8 张 |
| `43-route-map.png` | 航线网络图：4 节点/5 合同/完成次数 | 可作第 9 张补充或媒体包；重拍更佳（当前数字旧、16:10） |
| `05-truck-cab.png` | 山路第一人称（若不想三张都给海岸） | 可替换第 3 张，突出山路座舱 |
| `04-truck-close.png` | 山路侧后近景（车体近景） | 可替换第 2 张；注意顶部 Toast 残留 |
| `33-weather-overcast.png` / `34-weather-night.png` | 天气/时段功能展示（阴雨/夜晚） | 可作补充或 GIF/预告片素材；夜景偏暗需调 |
| `01-menu.png` | 主菜单/标题画面 | **仅重拍后使用**：底部版本号需为最终版本、资金用演示档 |
| `26-garage-investments.png`、`24/25/30` | — | **不建议用于任何对外素材**（旧界面/名实不符/全满级 Toast） |
| `21-highway-bay.png`、`42-coast-result.png`、`07/16/22` | — | 重拍前不用作商店图；可留作内部 QA 证据 |

### 2.3 正式重拍规格与注意事项（给美术/QA）

- **分辨率**：目标 **1920×1080（16:9）** 或更高；当前全部是 1440×900（16:10），不宜直接作为最终商店图。可用 `Shanhai.exe -windowed -ResX=1920 -ResY=1080`（需先在 O-02 验证 16:9 布局）。
- **构建**：最终候选包（Shipping）上重拍；不要在旧截图基础上裁切/拉伸。
- **版本/功能同步**：重拍前解决或移除 HUD 键位卡上的 `F 巡航`（`03/04/05/17/38/39/40` 等当前 HUD 都显示「F 巡航」，但该功能未生效——**直接上店会构成误导**）；主菜单页脚版本号改对；如修好 `F` 键则无需隐藏。
- **演示存档**：建议准备两个干净演示档——
  - 早期档（Lv.2–3、¥20k–40k、1 座车库、1–2 名司机）：用于 03/17/38/39/40 等驾驶图与结算图；
  - 中期档（Lv.4–5、2 座车库、2 辆车、2–3 名司机、若干完成次数）：用于 23/27b/28/43，避免当前测试档的 ¥18 万 / 84 趟这类极端累计值。
  - 若用自动脚本重拍，注意脚本沿用本地档并会写回；先备份、用测试档、必要时手工调整（不要提交测试存档）。
- **结算图**：保留最新逐项明细（含连洁行；若演示档连洁为 0，则明细不显示连洁项，属正常）；避免 00:03 这类瞬移用时——可真实驾驶或手工构造合理用时（如 01:12）并如实记录；无需伪造，最好用真实试玩录制。
- **画面干净**：不出现调试叠字、引擎 Preparing Shaders/Mesh Cards、鼠标指针、重复 Toast（如 04 顶部残留 Toast 可等其淡出再拍）；结算页/车库不出现半截动画。
- **构图检查**：避开 `21-highway-bay` 雨棚遮挡；海岸/山路/高速/运河各 1 张以上；不要全用同一视角/同一色调（黄昏/正午/阴雨/夜晚可各取一张作变化，但商店首屏仍以金色黄昏为主）。
- **面向英文商店页**：当前 UI 为简体中文，截图 HUD 为中文；在英文页面使用中文 HUD 截图是常见做法，但需在商店页注明界面仅简体中文；若后续完成英文 UI，应重拍英文版截图。配文使用本文档/`STORE_PAGE.md` 的英文 caption。
- **封面候选构图方向**（供美术参考，非本轮产出）：以 `38-coast-chase` 的「重卡 + 海岸 + 灯塔 + 落日海面」为主视觉；可把枫桥号/廊桥以远景或剪影融入左侧/下方形成「一车一船、一山一海」双主题；标题「山海之间」手写/书法字 + 英文 `SHANHAI BETWEEN` 副标；避免直接使用系统楷体文字截图放大（版权与清晰度都不合适）。

---

## 三、封面、Logo、胶囊与视频素材现状与缺口

### 3.1 现状：没有任何可交付的品牌素材

- 仓库中**没有**：Logo（SVG/AI/EPS/透明 PNG）、游戏封面、key art、Steam 胶囊图、Library 素材、Press Kit、预告片、截图以外用于商店的宣传图。
- 游戏内标题「山海之间」是 Slate 用系统楷体（`simkai.ttf`）实时绘制；英文小标题为 Slate 排版。**没有独立导出的字标/图标**；直接截屏放大既无分辨率也无授权保障。
- 名为 logo 的现有文件均不是游戏 Logo：
  - `tools/blender/logistics/textures/logo_shanhai.jpg`、`public/models/logistics/kit/LOG_Logo.glb`、`unreal/art_src/sign_*.png`（`sign_coldchain.png`、`sign_yunling.png`）→ 游戏内「山海物流 / 云岭配送中心」场站招牌与冷库标识；
  - `tools/blender/ship-interior/textures/log_cover.jpg` → 船舱日志本封面贴图；
  - `unreal/art_src/water_normal.png` → 水面法线。
- 现有标题/游戏内小标（如山形图标 + 橙色）可作为品牌调性参考：主色暖橙 `#F59A3C` 附近、深墨蓝近黑面板、青绿辅助（Ledger 雾青）与米白文字；中文书法感 + 英文无衬线小字距（`SHANHAI BETWEEN`）。

### 3.2 需要的商店素材尺寸清单（常见口径，提交前以 Steamworks / itch.io 后台最新规范为准）

| 素材 | 平台/位置 | 规格（常见） | 现状 |
|---|---|---|---|
| 主胶囊图 Main Capsule | Steam 商店/推荐位 | 1232×706（16:9 安全区；含 Logo/标题，小尺寸可辨） | ⬜ 无 |
| 小胶囊图 Small Capsule | Steam 搜索/列表 | 462×174 | ⬜ 无 |
| 头图 Header Capsule | Steam 商店页顶部 | 920×430 | ⬜ 无 |
| 竖版胶囊 Vertical Capsule | Steam 搜索/推荐 | 748×896 | ⬜ 无 |
| 库胶囊 Library Capsule | Steam 库 | 600×900 | ⬜ 无 |
| 库主视觉 Library Hero | Steam 库详情页 | 3840×1240（可裁 1920×620） | ⬜ 无 |
| 库 Logo Library Logo | Steam 库 | 1280×720 透明底 PNG | ⬜ 无 |
| 页面背景 Page Background | Steam 商店页 | 1438×810（可平铺/压暗） | ⬜ 无 |
| 社区图标 / 头像 | Steam 社区、社媒 | 184×184（常见头像尺寸，另备 512×512 源图） | ⬜ 无 |
| 截图 Screenshots | Steam / itch | ≥5 张；推荐 **1920×1080**（16:9）JPEG/PNG；Steam 支持 16:9 高清；最前 4–5 张决定转化 | 🟡 44 张 1440×900；候选 8 张见 §二；**无 1920×1080** |
| 预告片 Trailer | Steam / itch / YouTube | 1920×1080（最低 1280×720），H.264 MP4，30 或 60 fps；建议 30–90 秒；Steam 支持后台直传或外链；itch 可上传或嵌入 YouTube/Vimeo | ⬜ 无 |
| itch 封面 Cover | itch.io 项目页 | 常见 630×500（最小 630×500；可更大同比例）；另可设 16:9 背景/横幅 | ⬜ 无 |
| Press Kit 打包 | 媒体/创作者 | Logo（SVG+透明 PNG 多尺寸）、key art 1920×1080、8 张 1920×1080 截图、预告片、事实清单（`STORE_PAGE.md` 提取）、开发/发行信息、联系方式 | ⬜ 无 |
| 动图 / 短视频切片 | 社媒/商店 | 15–30 s，9:16/1:1/16:9 多比例；展示「靠台 E」「视角切换」「后视镜」「过桥」等 3–5 秒钩子 | ⬜ 无 |

> **最低「Coming Soon 页」素材集**：Logo + 主胶囊 1232×706 + 5 张 1920×1080 截图 + 一句话/短/长描述 + 标签 + 系统需求草稿。当前只有文案草稿与截图底稿，其余均为缺口。

### 3.3 预告片建议（未开始，供排期参考）

- 30–45 秒最短版：0–4 s 海岸追尾+灯塔（标题「山海之间」）；4–12 s 山路追尾/侧后近景+实时后视镜；12–18 s 高速车流/门架；18–28 s 运河三桥+驾驶舱；28–36 s 靠台/结算/车库-Ledger 快切（展示经营）；36–42 s 标题+Coming Soon/愿望单。
- 音频：可用原创引擎/汽笛/橹声/环境声（`assets/audio` 7 件，需试听与混音）或另做无版权限制的原创配乐；**不可用未授权商业音乐**；如用第三方 CC0/CC-BY 音乐需登记（CC-BY 需署名）。
- 录制：1920×1080 60 fps；用真实试玩或修好 HUD 后的自动演示；避免 00:03 异常用时、版本号 0.2.0、旧界面。

---

## 四、第三方资产许可盘点

> 本节为**内部合规盘点**，不构成法律意见；涉及字体/引擎条款请法务·发行最终确认。

### 4.1 方法与结论

- 检查了：`docs/ASSET_SOURCES.md`、`assets/external/SOURCES.md`（+ `manifest.json` 摘要与校验统计）、`assets/cc0_used/`（18 文件实测）、`assets/audio/`（7 文件实测）、`tools/audio/make_audio.py` 头部声明、`tools/blender/` 下各套件来源记录（`truck-exterior/tex_cc0/SOURCES.md`、`truck-interior/REPORT.md`、`ship-exterior/external/sources.json`、`ship-interior/textures/CC0_SOURCES.md`、`architecture/sources.json`、`bridges/texture_sources.json`、`logistics/texture_sources.json`、`vegetation/cc0_sources.json`）、README 许可段、`artifacts/package/Windows/NOTICES.txt`、打包目录字体文件。
- **结论**：已检查记录中，所有外部贴图/模型/HDRI 均为 **CC0 1.0**（Poly Haven / ambientCG），无 CC-BY 强制署名素材、无付费素材、无来源不明素材；Fab 免费/付费候选**均未下载、未使用**。随游戏/仓库分发的核心风险是**字体**（系统字体被复制进打包目录），其次是**缺少统一的 NOTICES/CREDITS** 与**原始下载不在工作树内导致无法本轮复核文件级哈希**。

### 4.2 实际进入项目 / 随包分发的外部素材

| 类别 | 素材 / 来源 | 许可 | 数量/体量（实测或记录） | 是否随仓库/游戏分发 | 备注 |
|---|---|---|---|---|---|
| CC0 贴图（随仓库，用于重建材质） | **Poly Haven** 9 套：`leafy_grass`、`asphalt_02`、`gravel_floor_02`、`corrugated_iron_02`、`brown_planks_03`、`castle_wall_slates`、`cobblestone_pavement`、`grey_roof_tiles`、`worn_mossy_plasterwall`（每套 diff + nor_dx 2K） | **CC0 1.0** | `assets/cc0_used/`：18 个 JPG，实测 62,873,020 B（约 60 MB），git 跟踪 | ✅ 随仓库；`make_materials.py` 用于生成 22 个 UE 材质（烘焙进 Paks） | 无需署名（CC0），仍建议致谢；原始 2K 套图的其余通道在其他记录中 |
| CC0 贴图（烘焙进 GLB 贴图集） | **ambientCG**：`Metal009`、`Rubber004`（卡车外观）；`Metal001`、`Metal009`、`Carpet016`、`Fabric036`、`Fabric061`、`Leather030`、`Leather037`、`Plastic010`（驾驶室内舱）；`Fabric028`、`Rope001`（船体外观）；`Asphalt033`（卡车预览/记录）等 | **CC0 1.0** | 记录见各 `SOURCES.md`/`REPORT.md`；贴图内嵌进 `public/models` 的 GLB→UE 导入产物 | ✅ 烘焙在游戏包 GLB/材质中 | 卡车外观记录声明「无第三方模型几何/贴花/Logo/贴图来自 FAB/Sketchfab/TurboSquid」 |
| CC0 贴图（烘焙进 GLB 贴图集） | **Poly Haven**：`dark_wood`、`rosewood_veneer1`、`teak_veneer`、`wood_floor_deck`、`brown_leather`、`quatrefoil_jacquard_fabric`、`rough_linen`（船内舱）；`white_plaster_02`、`bamboo_wall`、`cotton_jersey` 等（建筑/船体）；`bark_willow`、`chinese_cedar_bark`、`chinese_hackberry_bark`、`bark_brown_02`、`bark_platanus`、`brown_mud_leaves_01`、`forest_ground_04`、`grass_path_2`、`lichen_rock`、`mossy_rock`（植被）；`dark_planks`、`mossy_stone_wall`、`concrete_wall_007`、`asphalt_04` 等（桥/物流/建筑） | **CC0 1.0** | 详见各套件 JSON/MD；烘焙进 `public/models/**` GLB 与贴图 | ✅ 烘焙进游戏包 | `tools/blender/architecture/sources.json` 等逐项含作者与源 URL；`tools/blender/vegetation/cc0_sources.json` 含 sha256/字节数 |
| CC0 模型 / HDRI（已下载未用或仅预览） | Poly Haven 18 个 CC0 模型（码头、木箱、岩石、灯笼、灌木、盆栽、木桶、路灯等）；3 张 4K Pure Sky HDRI（`highway_dusk_kloppenheim_06`、`highway_sunset_belfast`、`canal_afternoon_kloofendal_48d`）；其余约 20 套 2K 贴图 | **CC0 1.0** | 记录：`assets/external/manifest.json` 汇总 52 项/242 文件/408.75 MB（贴图 31 套 231.37 MB；HDRI 3 张 55.48 MB；模型 18 个 121.9 MB）；校验问题 0 | ❌ 不随仓库/游戏分发（`.gitignore` 排除；工作树中 `assets/external/` 仅 `manifest.json`+`SOURCES.md` 两个文件）；HDRI `PREVIEW_ONLY`，模型作为备选**未导入 UE** | 记录与下载工具在 `tools/asset-scout/`，可复现；本轮因原始文件不在工作树，**未复核文件级 MD5/内容**，依据 manifest 校验记录与 `SOURCES.md` |
| Fab 候选 | Top 20 免费候选（多为 **CC-BY** 或 Fab Standard）与付费备选（如亚洲水乡套件 $34.99 等） | 各自许可（未使用） | **未下载、未购买、未使用** | ❌ 无 | 见 `docs/asset_catalog_scout.md`；若未来引入 CC-BY 素材，必须新增署名义务登记 |
| **系统字体（高风险）** | **Microsoft YaHei（msyh.ttc、msyhbd.ttc）、KaiTi（simkai.ttf）、SimHei（simhei.ttf）**；及招牌烘焙用到的 Impact / Arial 等 | **Microsoft/中易等系统字体许可（非 CC0、非开源）** | 打包目录实测：`Shanhai/Content/Fonts/` 4 文件共约 55.4 MiB（msyh.ttc 19.7 MB、msyhbd.ttc 16.9 MB、simkai.ttf 11.8 MB、simhei.ttf 9.7 MB）；**仓库不提交**，但 `run-ue.ps1`/`package.ps1` 从本机 `Windows\Fonts` 复制进包，`DefaultGame.ini` 以 `NonUFS` 暂存 | ⚠️ **随打包版分发**（已实测在 `artifacts/package/Windows/Shanhai/Content/Fonts`）；字体栅格化进 `art_src/sign_*.png` 与部分 GLB/贴图 | **需核实/建议替换为 OFL 开源中文字体**；见 §4.5 |
| 烘焙进招牌/贴图的系统字体 | `Impact` / `Arial` 等用于部分招牌英文副标题（`unreal/art_src/sign_*.png`、`tools/blender/*/make_textures.py` 栅格化） | 系统字体许可（烘焙为像素，不再携带字体文件） | 仅图像像素 | ✅ 以像素形式随包 | 一般视为允许用于生成图像，但建议法务确认，尤其若后续改为开源字体需重烘 |
| 引擎/第三方运行库 | Unreal Engine 5.9.0；ProceduralMeshComponent（引擎插件）；打包 `NOTICES.txt` 仅 FreeType 声明 | Epic EULA；FreeType 许可 | 引擎文件在包内（Engine 约 68.9 MB + 引擎运行库） | ✅ 随包 | 需核对 Epic EULA/third-party notices 是否需在游戏中附完整声明；Shipping 包 `NOTICES.txt` 待检查 |

### 4.3 项目原创（非第三方）资产

| 类别 | 内容 | 证据/位置 |
|---|---|---|
| 游戏代码与 UI | `unreal/Source/Shanhai/*`（GameMode、Truck、Canal、UI、Career、Auto、Route、Mesh、Assets 等 C++）；Slate 自绘界面；`Config/*.ini`；`run-ue.ps1`、`package.ps1` | 源文件头版权行 `Copyright (c) 2026 Shanhai Between. All Rights Reserved.`；README「许可与来源」声明项目原创、未附开源许可证 |
| 自建 Blender 模型/套件 | 重卡外观 47 件 + 挂车 46 件 + 驾驶室内舱 36 模块；枫桥号 71 件 + 驾驶舱 83 模块；江南建筑 60 件套件 + 7 示例；三桥 30 件套件 + 3 桥；物流 30 件套件 + 4 组装；植被 12 种 + 21 套件；乌篷船（`tools/blender/build_sampan.py`） | `tools/blender/*` 脚本/REPORT；`public/models/**` 218 个跟踪文件；`tools/blender/*/glb_report.json` 等 |
| 程序化地形/道路/水面/岸线/植被散布 | C++ `ShanhaiTruck.cpp`、`ShanhaiCanal.cpp`、`ShanhaiMesh.cpp` 运行时生成 | 源码 |
| 程序材质 / 招牌 / 涂装 / 水面法线 / 贴图 | `unreal/scripts/make_materials.py`、`gen_art_assets.py`、各套件 `make_textures.py`、`unreal/art_src/*`（3 个 PNG） | 源码与 `art_src` |
| 音频 | 7 个 WAV：`engine_loop/road_loop/horn/canal_ambience/oar_loop/chime/ui_click`，由 `tools/audio/make_audio.py` 纯 Python+numpy 确定性合成（无采样、无第三方音频库/素材） | `tools/audio/make_audio.py` 头部与自检；`assets/audio/` 7 文件 1.25 MiB，git 跟踪；**未人耳试听** |
| 旧 Web 原型 | `src/`、`index.html`、`public/` 等（Three.js r187 + TS + Vite，WebAudio 合成音效） | 冻结参考，**不进入 UE 发行包**；`package.json`/`pnpm-lock` 依赖按各自许可（Three.js 等） |

### 4.4 「需核实 / 来源不明」清单与结论

| 项目 | 状态 | 说明 / 建议 |
|---|---|---|
| 外部素材是否存在来源不明项 | **未发现** | 已检查的每套使用记录均标注 CC0 1.0 或 project original；未发现未知来源/盗用/无授权素材；自建资产声明无第三方模型几何/Logo 导入。 |
| 系统字体随包再分发 | **⚠️ 需核实（高优先级）** | 打包目录实测带 4 个系统字体（55.4 MiB）；系统字体许可通常不允许随应用再分发（即使仓库不提交，复制进包即构成分发）。**必须**替换为 OFL 字体（如 Noto Sans SC / 思源黑体、思源宋体等；注意 OFL 保留字体名与附带许可文本）或取得书面授权；同步处理烘焙招牌与 UI 截图。 |
| 烘焙进 PNG 的 Impact/Arial 等字形 | **需核实（低–中）** | 栅格化进图像的许可通常允许，但请在法务复核时一并确认；若替换 UI 字体，建议重烘签名以统一许可。 |
| 原始外部下载无法在本轮复核 | **需核实（流程）** | `assets/external/` 仅存 `manifest.json` + `SOURCES.md`（原始 242 文件/408.75 MB 被 gitignore 且当前工作树不存在）；下载时逐文件 MD5 校验 0 问题（记录在 manifest.summary），但本轮无法重算；`tools/asset-scout/` 可复现下载。建议发布归档时附 manifest 与校验方式，并在 CI/打包前做一次完整校验。 |
| 个别套件仅有 REPORT 记录 | 需规范化 | 如 `truck-interior/REPORT.md` 列明 ambientCG 素材但无独立 `sources.json`；建议统一每套件一份机读来源表，便于审计。 |
| 乌篷船 `sampan.glb` | 自建（待归档确认） | 由 `tools/blender/build_sampan.py` 生成（项目原创）；`sampan_report.txt` 留档；建议纳入统一套件清单。 |
| 引擎第三方声明 | **需补齐** | 当前包内 `NOTICES.txt` 仅 111 字节 FreeType 声明；UE 引擎及各插件（ProceduralMeshComponent、Json 等）可能需附更多第三方声明；Shipping 构建后检查并按 Epic 要求补齐。 |
| 平台 AI 披露 | **待确认** | 代码/资产大量借助脚本与 AI 辅助生成；按 Steam 等平台最新 AI 内容披露规则填写；保留生成脚本与素材来源记录作为依据。 |
| 旧 Web 原型依赖 | 不影响发行包 | 仅仓库参考；分发 UE 包不含 node_modules/网页资源；如另行发布 Web 原型需单独核对依赖许可。 |

### 4.5 许可行动清单（发布前）

1. **P0 · 字体**：选定 OFL 中文字体（Sans + 可选 Serif/Kai 风格）→ 改 `run-ue.ps1`/`package.ps1`/Slate 字体加载与 `Content/Fonts` → 重烘 `art_src`/GLB 招牌中依赖系统字体的部分（如涉及）→ 重拍全部商店截图 → 附 OFL 许可文本与署名 → 法务确认；**在完成前不要发布含字体的包**。
2. **P0 · 声明文件**：新建 `THIRD_PARTY_NOTICES.md` / 游戏内 Credits：列明 Poly Haven、ambientCG（CC0，致谢作者/来源）、UE/Epic、FreeType、字体（OFL）、音频原创、旧 Web 原型（如适用）；打包进发行包；把 `docs/ASSET_SOURCES.md` 更新为与现状一致（删「UE 版当前无音频」）。
3. **P1 · 证据固化**：打包前运行 `tools/asset-scout` 校验或附 `manifest.json`；为每个 Blender 套件统一 `sources.json`；归档外部素材清单与许可文本；核对 Fab 候选确未使用。
4. **P1 · 引擎与平台**：Shipping 包生成后检查 `NOTICES.txt` 与第三方 notices；按平台规则完成 AI 披露与内容调查；EULA/隐私政策上线。
5. **P2 · 后续新增素材**：任何新模型/贴图/音乐/字体/音效入库前先登记许可（CC0 优先；CC-BY 必须署名并写入 Credits；禁用来源不明/无授权素材）；建立发布前「素材许可」检查点（本文件 §4 + `RELEASE_CHECKLIST.md` REL-L）。

---

## 五、交付与后续动作（给 lead）

- **本文件交付**：44 张截图逐张盘点、新鲜度分级与可用性；6–8 张精选建议与中英配文；封面/Logo/胶囊/预告片缺口与常见尺寸清单；第三方资产许可盘点与「需核实」清单。
- **由此产生的必做动作（按优先级）**：
  1. 统一版本号并修/移除 HUD `F 巡航`，再以 **1920×1080** 在候选包上重拍 8 张精选（重点：38/39/40/03/17/12/13/27b/28/23/43；用合理演示档，避免 00:03 与 18 万/84 趟）。
  2. 产出 Logo（矢量 + 透明 PNG）+ 主胶囊 1232×706 + 其余胶囊/库素材；规划 30–45 s 预告片。
  3. 替换系统字体为 OFL 许可见 §4.5；补 `THIRD_PARTY_NOTICES`、Credits、EULA、隐私政策；核对引擎 notices。
  4. 同步文档口径：ROADMAP §7「50 张」→ 实际 44 张（重拍后按新数量）；ASSET_SOURCES §4 音频；README 中 F 巡航/可点视角按钮与 `21-highway-bay` 说明。
  5. 城市街区（M2.3）落地后补拍 1–2 张新场景图，并更新 `STORE_PAGE.md`「现在可玩」范围与 `CHANGELOG.md`。
