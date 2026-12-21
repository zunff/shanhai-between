# 发布素材与第三方资产许可盘点 / Release Materials & License Inventory

> **项目**：《山海之间 / Shanhai Between》 · **整理**：2026-12-21 最终同步版
> **事实基线**：`main` 收尾 **`6e4151a`**（源码 `d3ae70a`：M3.1 AI 车流行为 v1；含 `00bf872` 引导/设置；本文件同步后以新 commit 为准）。最终双包（均源 `d3ae70a`）：**Development 便携包** `artifacts/package/Windows`（**16:37**，105 s；**54 文件 / 1,049,788,395 B = 1001.2 MB** = Engine 26 + Shanhai 19 + 根 4 + Licenses 5；实跑 `traffic` 4/`onboard` 2/`settings` 3/`cargo` 9/`shots` 8/`cruise` 22 s；运行后生成 `Engine/Saved/Config/Windows/Manifest.ini` 变 55，交付前清）与 **Shipping 候选发行包** `artifacts/package_shipping/Windows`（**16:39**，99 s；**39 文件 / 827,867,300 B = 789.5 MB**；实跑 `traffic` 4/`onboard` 2/`settings` 3/`cargo` 9/`shots` 8；26 张移存 `artifacts/ue/shipping-run-shots3/`）。`docs/screenshots` **75 张**（01–70 + 27b + 新增 71–74 车流自检；56 张 canonical 16:19 刷新；66–70 引导/设置保留）。
> **口径**：主推 **4 个卡车场景**（山路/高速/海岸/城市）+ **6 份合同**；**运河为保留支线、暂停迭代**，`09–16` 仅作历史留存，不用于商店主打；自动演示已去运河化（`shots` 仅卡车山路 8 张、`cruise` 仅卡车、`bench` highway/city 6 组合）。
> **配套**：[`STORE_PAGE.md`](STORE_PAGE.md)、[`RELEASE_CHECKLIST.md`](RELEASE_CHECKLIST.md)、[`QA_CHECKLIST.md`](QA_CHECKLIST.md)、[`CHANGELOG.md`](CHANGELOG.md)、[`FONT_PLAN.md`](FONT_PLAN.md)、[`PERF_BENCH.md`](PERF_BENCH.md)。
> 本轮只改文档（6 个文件），未重拍/生成/修改图片或源码；以下为目录与图片实测快照。

---

## 0. 结论摘要

| 维度 | 现状 | 结论 |
|---|---|---|
| 实机截图 | **`docs/screenshots` 共 75 张 PNG**（01–70 编号 + 额外 27b + 新增 71–74，无 23a），全部 **1440×900**，全部为新 OFL 字体；git 跟踪 | 数量口径 **75 张**（不再是 44/50/66/71）；**新增 `71-traffic-highway-chase.png`、`72-traffic-highway-oncoming.png`、`73-traffic-mountain-chase.png`、`74-traffic-mountain-oncoming.png`**（16:19，`traffic` 自检）；**56 张 canonical 于 16:19 重拍**（01–08、17–22、23–30+27b、31–36、37–42、43、44–54、55–63；车流位置变化）；`66–70` 引导/设置（14:29–14:38）保留；`09–16` 为运河保留支线历史图；商店仍缺 **1920×1080（16:9）** 正式重拍 |
| 发行包（M5.1） | **最终双包（均源 `d3ae70a`）**：Development `artifacts/package/Windows` **54 文件 / 1001.2 MB**（16:37，105 s）；Shipping 候选 `artifacts/package_shipping/Windows` **39 文件 / 789.5 MB**（16:39，99 s）；两包均含字体 8 / `Licenses/Fonts` 5 / `NOTICES.txt` 11,971 B 含 OFL / 无旧字体；实跑 1440×900 `traffic` 4、`onboard` 2、`settings` 3、`cargo` 9、`shots` 8（Dev 另 `cruise` 22 s）通过；Shipping 无日志、存档 `%LOCALAPPDATA%\Shanhai\Saved\`（onboard 后 `onboarding:1, quality:0, volume:70`；cargo+shots 后 `money=28843 lv=2 truckRuns=5`）；实跑图移出包（Shipping 26 张入 `artifacts/ue/shipping-run-shots3/`）；**Shipping 未跑 bench** | 商店截图仍为 1440×900 的 75 张；可在 Shipping 16:39 最终包上重拍 **1920×1080 16:9** 精选（含车流行为 71–74；引导/设置需全新档）；当前无 Shipping 包图入库 |
| 截图可用性 | 城市 11 张（44–54）、货损 9 张（55–63）、巡航/暂停 2 张（64–65）为新增；山路/高速/海岸/车库/天气/地图全套为新字体版 | 已足以支撑「4 大卡车场景 + 货损 + 经营」的 8 张精选；`21` 雨棚遮挡仍在；`24-garage-locked.png` 实际是「夜路建材已接单」驾驶画面（非锁定态）；`26` 仍是满级 +「司机已满员」Toast；`01` 等为 ¥20 万+ 累计测试档 |
| 封面 / Logo / 胶囊 / 预告片 | **仍完全没有**：无 Logo（矢量/透明 PNG）、无 key art、无任何胶囊/库素材、无预告片/Press Kit；游戏内标题为 Slate 用霞鹜文楷实时绘制 | **当前最大发布物料缺口**；与上一轮相同 |
| 运行时字体许可 | **已解决（DEF-06）**：运行时 UI 全量换为 SIL OFL 1.1 的 Noto Sans SC Regular/Bold + 霞鹜文楷 Regular（3 TTF 46,999,992 B；`unreal/ThirdParty/Fonts/` 8 文件 47,034,570 B）；两包（Development 13:44 包 54 文件 / 1001.2 MB 与 Shipping 候选包 14:10 39 文件 / 789.5 MB）均 `Content/Fonts` 8 文件（3 TTF + 5 文本）、`Licenses/Fonts` 5 文件、`NOTICES.txt` 11,971 B 含 FreeType + OFL、整包无旧版权字体 | 不再列为 P0/P1 风险；旧包目录已删除（13:44 收尾，DEF-20 已解决），任何历史备份含旧字体均**禁止分发**；离线贴图/招牌烘焙仍用本机系统字体栅格化（仅出位图、不随包分发字体） |
| 第三方模型/贴图/音频 | 同上一轮：已检查的外部贴图/模型/HDRI 全部 **CC0 1.0** 或项目原创；Fab 候选未下载/未使用；未发现来源不明素材；7 个原创程序化 WAV（未人耳试听） | 来源链健康；仍缺统一 `THIRD_PARTY_NOTICES` / 游戏内 Credits；原始外部下载不在工作树（依赖 manifest 校验记录） |
| 音频 | 7 个原创合成 WAV（`assets/audio`，1.25 MiB）；无音乐/电台；**未人耳试听** | 无版权问题；听感待调 |

---

## 一、已有截图分类与逐张盘点（75 张 · 全部 1440×900 · 新字体版）

### 1.1 目录事实与生成口径

- `docs/screenshots` = **75** 个 PNG（git 跟踪）：编号 01–70 + 额外 `27b` + **71–74**（无 23a）。全部 **1440×900**。`01–65` 于 12:27–12:48 以 **OFL 新字体**初拍/新增；`66–70` 于 14:29–14:38 新增（`onboard` 2 + `settings` 3）；**`71–74` 于 16:19 新增（`traffic` 自检 4 张）**；**56 张 canonical（01–08、17–22、23–30+27b、31–36、37–42、43、44–54、55–63）于 16:19 重拍**（M3.1 车流位置变化；`01–08` 含「O · 设置」胶囊）；`09–16` 运河历史未动，`66–70` 未重拍。
- **自动脚本现产出**（`ShanhaiAuto.cpp` 收尾版）：
  - `shots` → **8 张** `ue-01…08`（仅卡车山路：菜单→起步→追尾→近景→驾驶室→靠台→结算→回菜单；原运河段已删除）；
  - `highway` 6、`weather` 6、`coast` 6、`garage` 14（10 gr + 3 lg + 1 map）、`city` 11（`ue-ct-00…10`）、`cargo` 9（`ue-cg-00…08`）；
  - `cruise` 巡航自检（**仅卡车**，不写档，无截图）；`cockpit` 5（开发辅助）；`onboard` 2（全新档：`ue-ob-00-onboarding` → `ue-ob-01-menu`）；`settings` 3（`ue-st-00-menu-settings`、`ue-st-01-quality-low`、`ue-st-02-volume-100`）；**`traffic` 4（`ue-tf-00-highway-chase`、`ue-tf-01-highway-oncoming`、`ue-tf-02-mountain-chase`、`ue-tf-03-mountain-oncoming`；4 阶段自检，不写档，约 72 s；`verdict=PASS`）**；`bench` 仅 highway/city × 3 档 = 6 任务（无截图）；除 `onboard` 外自动脚本内存抑制引导。
- **`09–16`（运河 8 张）**：新字体版历史图，内容为保留支线（枫桥号/三桥/运河结算）；**`shots` 已不再生成**，仅留档；商店/预告片不主打。
- **最终双包实跑图（不入库）**：Dev 16:37 实跑（`artifacts/ue/pkg5-*.log`）输出 `traffic` 4 + `onboard` 2 + `settings` 3 + `cargo` 9 + `shots` 8 = 26 张（移出包外）；Shipping 16:39 实跑 26 张 → `artifacts/ue/shipping-run-shots3/`；与 `docs/screenshots` 非同一批，**未替换现有 75 张**；历史 `shipping-run-shots/`（31）/`shipping-run-shots2/`（22）/`package-run-shots2/`（22）仅留档。
- **累计测试档提示**：多数截图来自历史累计档（如 ¥210,680 / Lv.7 / 96 趟、¥232,881、¥236,897）。对外使用前建议用干净演示档重拍（见 §二），或避免让这些数值出现在首屏。

### 1.2 分组逐张清单

#### A. 主菜单（2 张）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `01-menu.png` | 主菜单全屏（14:47 重拍）：标题「山海之间」、双模式卡、右上资金 ¥210,680、**「G · 进入联运车库 →」与「O · 设置（画质/音量）」双胶囊**、页脚 `PROLOGUE BUILD 0.9.0 · UNREAL ENGINE 5.9` | **备选**：版本/设置入口已新；资金仍为累计测试档；重拍演示档更佳（或改用新档 `67`） |
| `08-menu-again.png` | 自动演示回菜单后的第二张菜单画面（14:47 重拍，含「O · 设置」胶囊） | 留档 / 备选（与 01 重复） |

#### B. 山路冷链（6 张：02–07，新字体版）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `02-truck-start.png` | 山路起步（海港冷链仓，HUD 初始） | 备选 |
| `03-truck-chase.png` | 山路追尾：林带、重卡+冷藏半挂、前车/对向车、三行状态卡（燃油/车况/鲜货 100% 完好）、速度弧、键位卡 | **推荐**（核心卡车驾驶；`03` 为 8 张脚本重拍图之一） |
| `04-truck-close.png` | 山路侧后近景：车身「山海物流 SH-0427 / 12.4t / -18°C」涂装与林间弯道 | **推荐备选**（车体近景） |
| `05-truck-cab.png` | 山路第一人称：方向盘/仪表、左右实时后视镜、前方林道、三行状态卡 | **推荐备选**（山路座舱） |
| `06-truck-bay.png` | 云岭配送中心靠台（金色泊位圈/月台/雨棚/建筑） | 备选 |
| `07-truck-result.png` | 山路结算页（新字体；5 行统计含货物；明细含 `− N 货损` 视条件） | 备选（建议用 57/63 展示结算更直接） |

#### C. 运河保留支线 · 历史留存（8 张：09–16）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `09-canal-start.png` / `10-canal-chase.png` | 柳浪渡口起步 / 运河追尾 | **留档（保留支线）**；不用于商店主打 |
| `11-canal-tongji.png` / `12-canal-yanyu.png` / `14-canal-hongqiao.png` | 通济桥 / 烟雨廊桥（枫桥号高位全景）/ 虹桥 | 留档；如未来恢复支线迭代再做素材 |
| `13-canal-fp-yanyu.png` | 枫桥号驾驶舱（舵轮/灯笼/廊桥） | 留档（画面辨识度高，但按降权口径不进精选） |
| `15-canal-dock.png` / `16-canal-result.png` | 枫桥码头靠泊 / 运河结算 | 留档 |

> **口径**：运河在游戏内保留可玩（主菜单仍有两张模式卡、合同板第 3 行、地图青绿线），但**商店页/标签/预告片/精选截图不主推**；`shots` 不再跑运河。

#### D. 山海高速（6 张：17–22，新字体版）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `17-highway-chase.png` | 高速追尾：双向四车道、中央隔离带、路灯、门架、车流 | **推荐**（高速代表画面） |
| `18-highway-cockpit.png` | 高速第一人称（带实时后视镜） | 备选 |
| `19-highway-close.png` / `20-highway-chase2.png` | 高速侧后近景 / 弯道车流 | 备选 |
| `21-highway-bay.png` | 高速靠台：**雨棚大面积遮挡**，仅见月台/建筑一角（DEF-03 仍在） | **不可用于商店 / 待 M4.3 修机位** |
| `22-highway-result.png` | 高速结算页 | 备选 |

#### E. 车库 / 合同 / 投资 / 结算（6 张：23–27 + 27b，新字体版）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `23-garage-hub.png` | 车库调度台 + 6 行合同板（含货类前缀/限时标签）+ 投资卡 + 时段胶囊（累计测试档） | **备选**（经营界面；重拍演示档更佳） |
| `24-garage-locked.png` | **名实不符**：实际画面是高速驾驶起步「已接单 · 夜路建材 · 高速夜航」Toast + 建材 100% 完好（高等级档下 `garage` 脚本直接进入合同，未出现锁定态） | **不用于商店**；锁定态需新档（Lv.1）重拍；文件名待更正/重拍 |
| `25-garage-after-run.png` | 车库（新字体；累计测试档） | 备选；重拍更佳 |
| `26-garage-investments.png` | 车库投资卡区，顶部 Toast「司机已满员 / 车队现有 3 名司机」；全部满级/已购/已满员（2 辆/2 座/3 名/8/8） | **不用于商店**（仍不是「购买过程」演示）；重拍 |
| `27-garage-invested.png` | 投资后车库（2 辆车 + SH-0421、2 座、3 名、8/8） | 备选（高累计档；重拍更佳） |
| `27b-invested-result.png` | 高速结算完整明细（新字体；含 5 行统计 + 逐项拆解；累计测试档） | **推荐备选**（经济系统证据；与 63 的货损结算二选一） |

#### F. 成就与经营 Ledger（3 张：28–30，新字体版）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `28-ledger-achievements.png` | 成就与经营：云岭冷链/雾青、Lv.7、¥225,131、96 趟（重卡 80·运河 16）、76.3 km、洁净 61/剐蹭 0、连洁 当前 16 连·最佳 16 连、最佳用时、升级进度、合同 61 单/高速 40 趟、车辆 2/车库 2/司机 3；8/8 成就 + 司机名册 | **推荐备选**（经营深度；累计测试档，建议演示档重拍） |
| `29-ledger-brand.png` | 成就与经营（品牌/改名状态，新字体） | 备选 |
| `30-garage-brand.png` | 更换品牌后的车库：**海港急送 / 松绿**、6 行合同、2 辆车/2 座/3 名/8/8（上一轮名实不符问题已修） | 备选（品牌切换演示可用） |

#### G. 天气 / 时段（6 张：31–36，新字体版）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `31-garage-noon.png` | 车库 · 正午（时段胶囊 + 明亮车库背景） | 备选 |
| `32-weather-noon.png` | 正午 · 山海高速：硬朗日光、清亮山谷 | 备选 |
| `33-weather-overcast.png` | 阴雨 · 山海高速：铅灰低云、冷雾、门架与车流 | 备选（天气差异明显；氛围级） |
| `34-weather-night.png` | 夜晚 · 山海高速追尾：蓝调月夜、路灯与门架；偏暗 | 备选 |
| `35-weather-night-cockpit.png` | 夜晚 · 高速第一人称：仪表/方向盘可读，后视镜深蓝偏暗 | 备选（夜景座舱） |
| `36-weather-dusk.png` | 黄昏 · 高速第一人称（默认黄昏） | 备选 |

#### H. 海岸公路 SH-C1（6 张：37–42，新字体版）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `37-coast-board.png` | 车库 6 行合同板（海岸专线高亮）+ 货类前缀 + 时段胶囊 | 备选 |
| `38-coast-chase.png` | 海岸追尾：金色落日海面紧贴护栏、红白灯塔、近岸渔船、山路车流、重卡 | **强烈推荐 · 主视觉首选** |
| `39-coast-close.png` | 海岸侧后近景：SH-0427 涂装/冷机/轮组 + 灯塔、渔船、海岸弯道 | **强烈推荐**（车体+地貌+地标） |
| `40-coast-cockpit.png` | 海岸第一人称：方向盘/仪表、左右实时后视镜（可见海面/车身）、落日海面与前方公路 | **强烈推荐**（座舱+后视镜+海景） |
| `41-coast-bay.png` | 海岸靠台（云岭配送中心、海湾、月台、「按 E 靠台卸货」提示） | 备选 |
| `42-coast-result.png` | 海岸结算（新字体；5 行含货物 + 明细） | 备选 |

#### I. 航线网络图（1 张：43，新字体版）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `43-route-map.png` | 航线网络图：6 节点 / 5 线 / 6 合同胶囊、P2 徽标、图例与汇总 | **备选 / 推荐补充**（功能展示；`54-city-map.png` 带悬停高亮更生动） |

#### J. 山海城 · 城市配送 SH-CT（11 张：44–54，新字体版，`city` 脚本）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `44-city-board.png` | 6 行合同板（山海城配 ¥2700 高亮；货类「温控·易碎 ≤58 km/h · 城配生鲜 9.2 t · 城配」）；累计档 | 备选（重拍演示档更佳） |
| `45-city-gate-chase.png` | 山海城牌楼追尾：牌楼「山海城」、中心大道、两侧骑楼商铺、竖招「云岭咖啡」、城市车流、三行状态卡（鲜配 100% 完好） | **强烈推荐**（新地貌 + 招牌/街区氛围，城市首图） |
| `46-city-street.png` | 中心大道街景：店铺、候车亭灯箱、路边停车、车流 | **推荐** |
| `47-city-close.png` | 路口近景：转角楼侧墙 + 「云岭山泉」广告 + 斑马线/信号灯 | 推荐备选 |
| `48-city-cockpit.png` | 城市第一人称：过信号灯路口、实时后视镜里的街景、仪表、鲜配完好条 | **推荐**（城市座舱；与 40 海岸座舱二选一或都用） |
| `49-city-river.png` | 滨江大道追尾：江景/垂柳/游船/对岸天际线、橙色行道树 | 推荐备选 |
| `50-city-night.png` | 夜街：暖窗、竖招、路灯、霓虹与深蓝夜空 | **推荐**（夜晚 + 城市；一图展示两卖点） |
| `51-city-night-river.png` | 夜江景：游船、对岸灯带、滨江夜色 | 推荐备选 |
| `52-city-bay.png` | 滨江生鲜门店 · 城配月台靠台（金色泊位圈 + 「按 E 靠台卸货」） | 备选 |
| `53-city-result.png` | 城市结算：S 丝滑抵达，5 行统计（货物 100% · 完好）、¥3,236 = 2200 基础 + 500 洁净 + 216 车库 + 120 节能 + 200 连洁(19连) · 司机 +780；累计 ¥236,897 / 83 趟 | 推荐备选（结算；累计档） |
| `54-city-map.png` | 航线图悬停「山海城配」高亮 + P2 徽标 + 汇总「全路网 5 线 6 单 · 已解锁 6 站 · 车库 2 座 · 黄昏 · ¥236,897」 | **推荐补充**（可点选地图/新线路展示） |

#### K. 货物完好度 / 货损（9 张：55–63，新字体版，`cargo` 脚本，干净档）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `55-cargo-board.png` | 新档合同板（¥17,156 / Lv.1 / 0/8）：6 行合同、货类前缀（温控 ≤58 / 易碎 / 重货 / 温控·易碎）、底栏第 3 行货损规则 | **强烈推荐**（一图讲清 6 合同 + 货类 + 规则；新档数值真实） |
| `56-cargo-hud-clean.png` | 山路洁净 HUD：鲜货 100% 完好（绿）、三行状态卡 | 备选 |
| `57-cargo-result-clean.png` | 山路洁净结算：S 丝滑抵达，¥2,260（1680+420+120 节能+40 连洁(1连)），货物 100% · 完好 | 推荐备选 |
| `58-cargo-hud-brake.png` | 高速急件急刹 HUD：急件 94% 完好、Toast「急刹 · 易碎货物受震 / 货物 -6% · 当前 94%」、三行状态卡 | **推荐**（货损玩法 HUD 直观） |
| `59-cargo-result-brake.png` | 急刹后结算：S 丝滑抵达、货物 94% · 完好、¥3,060（无扣款——说明「轻震但仍完好」） | 备选 |
| `60-cargo-hud-heavy.png` | 三撞后高速 HUD：急件 40% 重损（红条）、告警 pill「急件重损 · 送达将扣 25% 基础运费」、Toast「与护栏发生剐蹭 / 车况 -8% · 当前 76% · 货物 -20% → 40%」 | **推荐**（货损后果最直观；冲击力强） |
| `61-cargo-result-heavy.png` | 重损结算：B 货损抵达，货物 40% · 重损，¥1,975（−525 货损） | 推荐备选 |
| `62-cargo-hud-overspeed.png` | 山路持续超速 HUD：鲜货 87% 轻损（橙条）、告警 pill「温控告急 · 持续超速」+ 限速 58 km/h 提示 | 推荐备选 |
| `63-cargo-result-overspeed.png` | 超速轻损结算：A 微损抵达，货物 87% · 轻损，¥2,092 = 1680 基础 + 420 洁净 + 120 节能 + 40 连洁(1连) − 168 货损；累计 ¥26,543 / 已完成 4 趟 | **推荐**（结算页新元素最完整：5 行统计 + `− 168 货损` + 逐项拆解） |

#### L. 巡航 HUD 与暂停（2 张：64–65，新字体版，真机手动按键截图）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `64-cruise-hud.png` | 山路真机按 `F`：HUD 速度表上方「自动巡航」徽标、52 km/h、Toast「自动巡航 已开启 / 保持约 50 km/h · W 油门 / S 刹车 / Space 手刹或再按 F 取消」、三行状态卡（鲜货 100% 完好） | **推荐**（DEF-01 修复与巡航功能的直接证据；也可作功能补充图） |
| `65-pause.png` | 暂停页：新字体「休息一下 / 路还长，风景不会跑。/ 计时已暂停 · 碰撞、车况与货物保持原样」、继续旅程/回到主菜单按钮（暂停页亦支持 `O` 设置） | 备选（暂停 UI/新字体展示；不宜占精选主位） |

#### M. 首次启动引导与设置面板（5 张：66–70；`onboard` / `settings`，14:29–14:38，开发版 1440×900）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `66-onboarding.png` | **首次启动欢迎引导**（全新档 ¥17,156，`onboard`）：菜单遮罩上「WELCOME ABOARD · 山海联运 / 欢迎加入山海联运 / 四步上手 · 不赶时间，只要把货稳稳送到。」4 步卡片：① 进车库 · 接合同；② 上路 · 驾驶与巡航；③ 结算 · 稳就是赚；④ 经营 · 把车队做大；底部橙色「开始联运 · Enter」+ 小字「G 直接进车库也可 · 之后可在菜单按 O 打开设置（画质/音量）」 | **推荐补充**（首次上手/新玩家引导；新档干净档；可作商店功能图或更新日志主图） |
| `67-menu-after-onboarding.png` | 关闭引导后的**新档干净主菜单**（¥17,156、Lv.1 未显示；右上「G · 进入联运车库 →」「O · 设置（画质/音量）」双胶囊；双模式卡、页脚 `PROLOGUE BUILD 0.9.0`） | **推荐**（当前最干净的新档主菜单；可替 `01` 作商店/功能图；仍含运河卡，按降权口径只作菜单展示） |
| `68-settings-menu.png` | **设置面板**（`settings`）：标题「SETTINGS · PREFERENCES / 设置」；4 行：画质预设（低/中/高，默认「高」高亮）、主音量 70%（音量条）、驾驶座视角（只读：F4 面板可调 FOV/座椅前后/高低/左右/俯仰，仅卡车第一人称）、键位（只读：重绑定暂未支持，当前键位见 README 操作表）；底部「返回 · Esc」与操作提示 | **推荐补充**（设置/画质/音量功能证据；新档干净；可作商店功能图） |
| `69-settings-quality-low.png` | 设置面板 · 画质切换为**低**（低胶囊高亮、中/高高亮取消；音量仍 70%；`ApplyPreset(2)` 实时生效并写 `quality:2`） | 推荐备选（画质三档实时生效证据；与 68/70 组图使用） |
| `70-settings-volume-100.png` | 设置面板 · 主音量调到 **100%**（音量条满、数字 100%、画质仍低；写 `volume:100`） | 推荐备选（音量滑条 0–100% 证据；与 68/69 组图使用） |

#### N. AI 车流行为自检（4 张：71–74；`traffic`，16:19，开发版 1440×900；最终 Dev/Shipping 包复跑 PASS）

| 文件 | 画面内容 | 可用性 |
|---|---|---|
| `71-traffic-highway-chase.png` | **高速 · 追慢车（前车让行）**：追尾视角，74 km/h，外慢道黄车同车道约 27 m 并让行，前方红车同链让行；HUD「高速篇 · 山海高速 SH-EX / 山海高速 · 云岭方向」、三行状态（燃油 84% / 车况 100% / 急件 100% 完好） | **推荐备选**（M3.1 车流行为主图；可作商店/更新日志功能图） |
| `72-traffic-highway-oncoming.png` | **高速 · 对向避让**：玩家在对向内侧车道 55 km/h，深蓝对向车外摆到外侧车道并排通过（不切入未避让车）；右侧同向车正常 | **推荐备选**（对向避让证据；与 71 组图） |
| `73-traffic-mountain-chase.png` | **山路 · 跟车**：追尾视角，62 km/h，跟山路红车约 26 m、前方黄车同链让行；HUD「公路篇 · 第 01 程 / 冷链专线 SH-0427」、三行状态（燃油 85% / 车况 100% / 货物 100% 完好） | 推荐备选（山路跟驰证据） |
| `74-traffic-mountain-oncoming.png` | **山路 · 对向避让**：追尾视角，48 km/h，对向绿色厢式车压路肩通过（横向净距约 3.06 m，不穿过玩家）；三行状态（燃油 86% / 车况 100% / 货物 100% 完好） | 推荐备选（注意对向避让会压路肩，属紧急避让；文案如实） |

> 说明：`traffic` 自检 4 阶段（各从全新场景开始、不写档）`TrafficCheck phase=ALL ticks=4914 minGapPlayer=25.94 minLatPlayer=3.00 overlapsPlayer=0 minGapCarCar=27.60 overlapsCarCar=0 minGapOncoming=0.01 overlapsOncoming=0 yields=4 evades=10 verdict=PASS`；最终 Dev 4/61 s（`ticks=4911 / minGapPlayer=25.95 / minLatPlayer=3.06 / minGapCarCar=28.39` PASS）、Shipping 4/62 s PASS。**残项**：无红绿灯/路权/交叉口让行、无交通碰撞惩罚（玩家撞 AI 车不伤货/不计 Hit）、2 车型、无刹车灯/车灯、无变道超车；对向避让压外侧/路肩；城市 16 辆城市车流/12 辆路边停车仍静态。**不得再写「AI 车流纯视觉/会穿车」**。


### 1.3 逐张结论

- **推荐主选/备选池**：38、39、40（海岸三连）、45、46、50、48（城市）、03、04、05（山路）、17（高速）、28、27b、53、54、55、60、63、64、43、23、30 等。
- **明确不建议用于对外素材**：`21-highway-bay.png`（雨棚遮挡）、`24-garage-locked.png`（名实不符）、`26-garage-investments.png`（满级+满员 Toast，不展示投资过程）、`09–16`（保留支线历史，不作主打）。
- **需要重拍/换演示档再上店**：01、23、25、26、27、27b、28、30、44、53、54 等累计值过大（¥20 万+ / Lv.7 / 90+ 趟）；`07/22/42/57/59/61/63` 的 00:0x–00:2x 用时来自自动演示/快速脚本，非完整驾驶时长；商店首屏建议以演示档（Lv.2–5）重拍。

---

## 二、6–8 张精选截图建议（按「4 大卡车场景 + 货损 + 经营」更新）

### 2.1 推荐组合（8 张）

| 序 | 文件（现有最佳底稿） | 角色 / 为什么选它 | 建议配文（中文） | 建议配文（English） |
|---|---|---|---|---|
| 1 | `38-coast-chase.png` | **主视觉/首图**：落日海面紧贴护栏 + 红白灯塔 + 渔船 + 车流 + 重卡；最强第一印象。 | 沿着山海海岸，把落日和整片海开进后视镜。 | Follow the coast road as the sun sinks and the whole sea fills your mirrors. |
| 2 | `45-city-gate-chase.png` | **新地貌·山海城**：牌楼、骑楼商铺、竖招、车流；一图证明城市街区已可玩。 | 穿过「山海城」牌楼，中心大道的骑楼、霓虹与车流一路展开。 | Roll through the Shanhai City gate arch and into the arcades, neon signs and traffic of Central Avenue. |
| 3 | `50-city-night.png` | **夜晚 + 城市**：暖窗、竖招、路灯与深蓝夜空，一图展示两卖点。 | 入夜后的山海城：橱窗、招牌与路灯把街角点亮。 | After dark, shop windows, neon signs and streetlights bring the city blocks to life. |
| 4 | `48-city-cockpit.png` | **第一人称 + 实时后视镜 + 城市路口**：左右虚拟后视镜里的街景、仪表与信号灯。 | 城市驾驶室：两颗实时后视镜里，是身后的街景和路口。 | The city cab: two live mirrors keep the street and junction behind you in view. |
| 5 | `39-coast-close.png`（或 `40-coast-cockpit.png`） | **车体/座舱近景**：SH-0427 涂装与冷机 + 灯塔渔船海岸线；若想突出座舱可换 40。 | 13 米冷藏半挂与「山海物流」涂装，都是为这条路一点点搭出来的。 | A 13-metre refrigerated trailer and the Shanhai livery, built piece by piece for this road. |
| 6 | `03-truck-chase.png` | **核心山路驾驶**：林带、重卡+挂车、车流、三行状态卡；代表最基础的公路篇循环。 | 山路冷链 SH-0427：穿过松林与暮色，把鲜货送进云岭。 | Mountain Cold-Chain SH-0427: through pine forest and dusk, fresh freight bound for Yunling. |
| 7 | `60-cargo-hud-heavy.png`（或 `63-cargo-result-overspeed.png`） | **货损玩法**：40% 重损红条 + 告警 pill + Toast，说明「开得稳，货才值钱」；若更想展示结算，用 63（`− 168 货损` 拆解）。 | 急刹、急转、磕碰、超速都会掉货物完好度——重损扣 25% 基础运费。 | Hard braking, sharp turns, scrapes and overspeed all cost cargo integrity — heavy damage deducts 25% of base freight. |
| 8 | `28-ledger-achievements.png`（或 `55-cargo-board.png` / `27b-invested-result.png`） | **经营成长**：8/8 成就、连洁纪录、最佳用时、司机名册；`55` 可替代为「6 合同+货类」总览。 | 成就与经营：从第一单到 8 个里程碑，把小车队经营成联运公司。 | Achievements & Operations: from a first delivery to all eight milestones — grow a small fleet into a logistics company. |

> 覆盖检查：海岸（1、5）+ 城市（2、3、4）+ 山路（6）+ 货损（7）+ 经营（8）= 4 大卡车场景齐全、货损与经营深度各有证据；**不含运河**（降权口径）。Steam 最低 5 张，8 张足够；后续可把 `17-highway-chase.png` 作为第 9 张或轮换图补足高速。

### 2.2 备选 / 替换 / 补充

| 文件 | 用途 | 使用条件 |
|---|---|---|
| `40-coast-cockpit.png` | 替换第 5 张或与 48 并列（海岸座舱 + 实时后视镜 + 落日海面） | 直接可用；如同时放 48 会占两张座舱，建议二选一 |
| `17-highway-chase.png` | 高速代表图（四车道/门架/路灯/车流） | 直接可用；若必须四场景各一张可替换 3 或 6 |
| `63-cargo-result-overspeed.png` | 结算页展示货损（A 微损抵达 / 87% 轻损 / ¥2,092 / −168 货损） | 直接可用；与 60 二选一或做第 9 张 |
| `57-cargo-result-clean.png`、`59-cargo-result-brake.png`、`61-cargo-result-heavy.png` | 货损三档结算（S 洁净 / S 94% / B 重损） | 可做 Press Kit 或更新日志配图 |
| `64-cruise-hud.png` | 定速巡航功能（「自动巡航」徽标、52 km/h、新字体真机） | 功能补充图/更新日志；不宜占 8 张主位 |
| `55-cargo-board.png` | 新档 6 行合同板 + 货类前缀 + 规则（¥17,156 / Lv.1 / 0/8，数值真实） | 强烈推荐给 Press Kit/更新日志；商店可替换第 8 张 |
| `54-city-map.png` / `43-route-map.png` | 6 节点可点选地图、P2 徽标 | 功能补充/第 9 张；54 有悬停高亮更生动 |
| `49-city-river.png` / `47-city-close.png` / `46-city-street.png` | 城市江景 / 路口近景 / 街景 | 城市备选；可按需要替换 3 或 4 |
| `33-weather-overcast.png` / `34-weather-night.png` | 天气差异（阴雨/夜晚高速） | 天气主题补充；34 偏暗 |
| `01-menu.png` | 主菜单（16:19 刷新；¥210,680 累计档；含 O 设置胶囊与新版车流位置的背景画面） | 重拍演示档后可用；**新档干净菜单首选 `67-menu-after-onboarding.png`（¥17,156，无引导遮罩）** |
| `23-garage-hub.png`、`27b-invested-result.png` | 车库/投资/结算明细 | 重拍演示档后更佳；高累计值不建议首屏 |
| `21`、`24`、`26`、`09–16` | — | **不用于商店**（原因见 §1.2）；`71–74` 车流自检 4 张可作备选/功能补充（M3.1 跟驰/让行/对向避让证据；文案只写 v1） |

### 2.3 正式重拍规格与注意事项

- **分辨率**：目标 **1920×1080（16:9）** 或更高；现有 75 张全部是 1440×900（16:10），商店正式图仍建议重拍。可在 `Shanhai.exe -windowed -ResX=1920 -ResY=1080` 下执行；`PERF_BENCH.md` 已验证 1920×1080 视口未被 clamp。
- **构建**：**Shipping 16:39 最终包（39 文件 / 789.5 MB，源 `d3ae70a`）已产出并实跑 `traffic`/`onboard`/`settings`/`cargo`/`shots` 正常，可优先在其上重拍**（Shipping 关闭日志、存档在 `%LOCALAPPDATA%\Shanhai\Saved\`、未跑 bench；引导/设置截图需全新档）；当前 75 张为 1440×900（56 张 canonical 16:19 刷新，含新版车流），不要在旧图上裁切/拉伸；最终 Shipping 包若再重打则其上重拍。
- **演示存档**：准备两个干净演示档——早期档（Lv.1–3、¥17k–40k、1 座车库、0–1 名司机）用于 03/17/38/39/40/45/48/50/55/60/63；中期档（Lv.4–5、2 座车库、2 辆车、2–3 名司机）用于 23/27b/28/53/54。避免 ¥20 万+ / Lv.7 / 90+ 趟的累计测试值。
- **时效与货损**：结算图保留 5 行统计与逐项明细（含 `− N 货损` 与连洁项）；避免 00:03 这类脚本瞬移用时；`cargo` 干净档的 2260/3060/1975/2092 是真实脚本驱动时长，可参考但对外最好用演示档重跑。
- **画面干净**：无调试叠字、Preparing Shaders、鼠标指针、重复 Toast；`24` 证明 `garage` 脚本在高等级档下不会再拍到锁定态——锁定态需 Lv.1 新档手工/专门脚本补拍。
- **运河口径**：精选 8 张不含运河；如未来恢复支线迭代再补拍，不在本轮商店图/预告片中出现为主线。
- **封面方向（供美术参考）**：主视觉以 `38-coast-chase` 的「重卡 + 海岸 + 灯塔 + 落日海面」为底，或做「海岸重卡 + 城市夜街/山海城牌楼」双场景拼合；标题用定制字标（中文书法感 + `SHANHAI BETWEEN`），不要截屏放大游戏内文字；色调延用暖橙/深海蓝/青绿。

---

## 三、封面、Logo、胶囊与视频素材现状与缺口

### 3.1 现状：品牌素材仍未制作

- 仓库中**仍没有**：Logo（SVG/AI/EPS/透明 PNG）、游戏封面、key art、任何 Steam 胶囊、Library 素材、Press Kit、预告片、动图。
- 游戏内标题「山海之间」现由 Slate 用 **霞鹜文楷（LXGW WenKai, OFL）** 实时绘制，**可合法用于宣传**（OFL 允许），但直接截屏放大的清晰度不足、也不是可交付的字标；建议基于 OFL 字体或原创手写字形做独立 Logo。
- 现有名为 logo 的文件仍**不是游戏 Logo**：`logo_shanhai.jpg`、`LOG_Logo.glb`、`sign_*.png` 是「山海物流 / 云岭配送中心」场站招牌；`log_cover.jpg` 是船舱日志封面；城市招牌图集 `city_signs.png` 是场景内贴图。

### 3.2 商店素材尺寸清单与状态（常见口径，提交前以 Steamworks / itch.io 最新规范为准）

| 素材 | 平台/位置 | 规格（常见） | 当前状态 |
|---|---|---|---|
| 主胶囊图 Main Capsule | Steam 商店/推荐位 | 1232×706（16:9 安全区；含 Logo/标题） | ⬜ 无 |
| 小胶囊图 Small Capsule | Steam 搜索/列表 | 462×174 | ⬜ 无 |
| 头图 Header Capsule | Steam 商店页顶部 | 920×430 | ⬜ 无 |
| 竖版胶囊 Vertical Capsule | Steam 搜索/推荐 | 748×896 | ⬜ 无 |
| 库胶囊 Library Capsule | Steam 库 | 600×900 | ⬜ 无 |
| 库主视觉 Library Hero | Steam 库详情页 | 3840×1240（可裁 1920×620） | ⬜ 无 |
| 库 Logo Library Logo | Steam 库 | 1280×720 透明底 PNG | ⬜ 无 |
| 页面背景 Page Background | Steam 商店页 | 1438×810 | ⬜ 无 |
| 社区图标 / 头像 | Steam 社区、社媒 | 184×184（另备 512×512 源图） | ⬜ 无 |
| 截图 Screenshots | Steam / itch | ≥5 张；推荐 **1920×1080**（16:9） | 🟡 **75 张 1440×900 新字体**（含 4 大场景 + 货损 + 经营 + 引导 66 / 新档菜单 67 / 设置 68–70 / **车流自检 71–74**）；**无 1920×1080**；`21/24/26/09–16` 不可作主图；Shipping 16:39 最终包已可作重拍载体（26 张实跑图未入库） |
| 预告片 Trailer | Steam / itch / YouTube | 1920×1080（最低 1280×720），H.264 MP4，30/60 fps；建议 30–90 秒 | ⬜ 无 |
| itch 封面 Cover | itch.io | 常见 630×500（或更大同比例） | ⬜ 无 |
| Press Kit | 媒体/创作者 | Logo、key art 1920×1080、8 张 1920×1080 截图、预告片、事实清单、联系方式 | ⬜ 无 |
| 动图 / 短视频切片 | 社媒/商店 | 15–30 s；展示「F 巡航」「HUD 点视角/暂停」「城市夜街」「过路口」「货损告警」「靠台」等 3–5 秒钩子 | ⬜ 无 |

> **最低「Coming Soon 页」素材集**：Logo + 主胶囊 1232×706 + 5 张 1920×1080 截图 + 一句话/短/长描述 + 标签 + 系统需求。当前**文案草稿已更新（`STORE_PAGE.md`）**，75 张 16:10 实机图可作底稿；Logo/胶囊/16:9 重拍/预告片仍缺。

### 3.3 预告片建议（未开始）

- 30–45 秒：0–4 s 海岸追尾+灯塔（标题）；4–12 s 山路追尾/近景 + `F` 自动巡航徽标（`64` 可作参考）；12–20 s 山海城牌楼/路口/夜晚街景 + 第一人称后视镜；20–26 s 高速车流/门架；26–34 s 货损告警/重损结算（「开得稳，货才值钱」）；34–40 s 车库 6 合同/结算/成就快切；40–45 s 标题 + Coming Soon/愿望单。
- 音频：原创引擎/汽笛/提示音（7 件 WAV，需先试听/混音）或另制无版权限制配乐；**不可用未授权商业音乐**；CC-BY 音乐需登记署名。
- 录制：1920×1080 60 fps；演示档；避免旧字体、旧版本号、运河主线镜头、脚本瞬移用时。
- **运河**：预告片不安排运河段落；如必须提及，仅片尾字幕一句「含水乡茶货保留支线」。

---

## 四、第三方资产许可盘点（2026-12-21 更新）

> 内部合规盘点，不构成法律意见；字体结论已由 `FONT_PLAN.md` §7/§10 与打包实测佐证，最终由法务·发行确认。

### 4.1 结论

- **运行时字体风险已解除**：UI 不再使用或再分发 Windows 版权字体；运行时全量 SIL OFL 1.1（Noto Sans SC Regular/Bold + 霞鹜文楷 Regular）。包内许可文件、NOTICES、SHA-256 齐全；旧系统字体与旧 UFont 已从源码/本机/包中清除。
- **外部贴图/模型/HDRI**：已检查记录中全部 CC0 1.0 或项目原创；Fab 候选未下载/未使用；无 CC-BY 强制署名素材；未发现来源不明素材。`assets/external` 原始下载不在工作树（gitignore），依赖 `manifest.json` 下载时 MD5 校验记录。
- **仍待补**：统一 `THIRD_PARTY_NOTICES.md` / 游戏内 Credits（把 Poly Haven/ambientCG、OFL 字体、UE/FreeType、原创音频写齐）；核对 Shipping 包中的引擎第三方声明；离线贴图脚本的系统字体栅格化（仅出位图）如法务要求可迁 OFL；旧包目录已删除，任何历史备份不得分发。

### 4.2 运行时字体（已解决）

| 项 | 内容 | 许可 | 证据 |
|---|---|---|---|
| 正文 / 粗体 / 数字 | **Noto Sans SC Regular**（10,540,644 B）、**Noto Sans SC Bold**（10,530,408 B） | **SIL OFL 1.1**（Reserved Font Name 'Source'） | `unreal/ThirdParty/Fonts/NotoSansSC-*.ttf` + `NotoSansSC-OFL.txt`；`FONT_PLAN.md` §0/§10 |
| 标题 / Display | **霞鹜文楷 LXGW WenKai Regular** v1.530（25,928,940 B） | **SIL OFL 1.1**（Reserved Font Names） | `LXGWWenKai-Regular.ttf` + `LXGWWenKai-OFL.txt` |
| 汇总 | 3 TTF = 46,999,992 B（44.82 MiB）；连同 `OFL.txt`/`README.md`/`SHA256SUMS.txt` 共 8 文件 = 47,034,570 B（比旧 4 系统字体 58,113,428 B 少 11.1 MB） | OFL 允许随商业软件捆绑、原样再分发；不可单独出售字体；不得用保留名发布修改版；本项目未修改、未改名、未子集化 | `unreal/ThirdParty/Fonts/`（入库 8 文件）；`docs/FONT_PLAN.md`；`SHA256SUMS.txt` |
| 打包进包 | 两包均：`Shanhai/Content/Fonts/` = 3 TTF + `OFL.txt`/`NotoSansSC-OFL.txt`/`LXGWWenKai-OFL.txt`/`README.md`/`SHA256SUMS.txt`（8 文件 47,034,570 B）；顶层 `Licenses/Fonts/` 5 文件（3 份 OFL + README + SHA256SUMS）；`NOTICES.txt` 11,971 B（FreeType 声明保留 + 两套 OFL 全文追加，`SIL OPEN FONT LICENSE` 多次出现） | 合规留档 | **Development 13:44 包（54 文件 / 1001.2 MB）与 Shipping 候选包（39 文件 / 789.5 MB）均实测通过**：`Content/Fonts` 8 文件；`Licenses/Fonts` 5 文件；`NOTICES.txt` 11,971 B；`Manifest_NonUFSFiles_Win64.txt` 8 条 Fonts 记录；整包路径无 `msyh/simkai/simhei/YaHei/SimHei`；`Manifest_UFSFiles` 无 `Shanhai/.../UI/Fonts` 或旧中文字体（仅引擎自带 `Engine/Content/EngineFonts/Faces/*.ufont` 7 条 Roboto/Droid，与旧中文字体无关）；`SHA256SUMS` 与包内三 TTF 对应 |
| 旧字体清理 | 本机 `unreal/Content/Fonts/` 旧 4 版权字体已备份至 ignored `artifacts/ue/old-fonts-backup/` 并清除；旧原型 UFont `Content/Shanhai/UI/Fonts/{YaHei,YaHeiBold,SimHei}.uasset` 已备份并删除；`run-ue.ps1`/`package.ps1` 白名单清理 + 守卫 | — | `FONT_PLAN.md` §10；当前 `unreal/Content/Fonts` = 8 OFL 文件 |
| 旧包 | `artifacts/package_old_0353/` 等旧包目录已于 13:44 收尾删除（DEF-20 已解决） | 如他处留存历史备份，含版权字体，**禁止分发** | 实测目录不存在 |
| 构建期栅格化 | `make_materials.py`、`gen_art_assets.py`、`make_city_signs.py` 仍用本机系统字体把文字烘焙进位图（PNG/GLB 贴图）；产出为像素，**不再分发字体文件** | 不随包分发字体；是否需迁 OFL 由法务/后续决定 | README 字体章节；FONT_PLAN §5 R12 |

### 4.3 外部 CC0 素材与项目原创（与上一轮一致，摘要）

| 类别 | 内容 | 许可 | 分发/证据 |
|---|---|---|---|
| CC0 贴图（随仓库重建材质） | Poly Haven 9 套：`leafy_grass`、`asphalt_02`、`gravel_floor_02`、`corrugated_iron_02`、`brown_planks_03`、`castle_wall_slates`、`cobblestone_pavement`、`grey_roof_tiles`、`worn_mossy_plasterwall` | **CC0 1.0** | `assets/cc0_used/` 18 JPG / 62,873,020 B（约 60 MB），git 跟踪；`make_materials.py` 生成 24 个材质 |
| CC0 贴图（烘焙进 GLB） | ambientCG（Metal009、Rubber004、Metal001、Carpet016、Fabric036/061、Leather030/037、Plastic010、Fabric028、Rope001 等）；Poly Haven（dark_wood、rosewood_veneer1、teak_veneer、wood_floor_deck、brown_leather、quatrefoil_jacquard_fabric、rough_linen、white_plaster_02、grey_roof_tiles、brown_planks_03、dark_planks、mossy_stone_wall、castle_wall_slates、cobblestone_pavement、corrugated_iron_02、concrete_wall_007、asphalt_04、bark_*/moss/rock 等） | **CC0 1.0** | 各 `tools/blender/*/sources.json`/`texture_sources.json`/`SOURCES.md`/`REPORT.md`；烘焙进 `public/models/**` GLB |
| CC0 下载候选（未用/预览） | `assets/external` 记录 52 项 / 242 文件 / 408.75 MB（31 贴图套、3 HDRI、18 模型）；HDRI 仅 Blender 预览；18 模型备选未导入 UE；**原始下载不在工作树**（gitignore，仅 manifest.json + SOURCES.md） | **CC0 1.0** | `assets/external/SOURCES.md` + `manifest.json`（下载时逐文件 MD5 校验 0 问题）；本轮未复核文件级哈希 |
| Fab 候选 | Top 20 免费候选（多 CC-BY / Fab Standard）+ 付费备选 | 各自许可，未使用 | **未下载、未购买、未使用**（`docs/asset_catalog_scout.md`）；如未来引入 CC-BY 需新增署名 |
| 项目原创 | 全部 C++ / Slate UI / 程序化地形、公路、水面、山海城（`ShanhaiCity.cpp` 约 2000 行、`ShanhaiCitySigns.generated.inl`、`city_signs.png` 44 格招牌图集）、Blender 套件（重卡/枫桥号/建筑/三桥/物流/植被/乌篷船，`public/models` 218 跟踪文件 + `tools/blender` 163 文件）、程序材质与招牌、7 个合成 WAV（`tools/audio/make_audio.py`，`assets/audio` 7 文件 1.25 MiB）、旧 Web 原型 | 项目原创（© 2026 Shanhai Between / Shanhai Workshop）；音频为程序化原创、无第三方采样 | README 许可段；`tools/audio/make_audio.py` 头部；`unreal/art_src/*`（sign_coldchain.png、sign_yunling.png、water_normal.png、make_city_signs.py、city_signs.png）；素材来源记录 |
| 引擎/运行库 | Unreal Engine 5.9.0；ProceduralMeshComponent；打包 `NOTICES.txt`（FreeType + OFL）；`.uproject` 启用的 PythonScriptPlugin/EditorScriptingUtilities 仅 Editor | Epic EULA；FreeType；OFL | Development 13:44 包与 Shipping 候选包 `NOTICES.txt` 均 11,971 B；仍需在 Shipping 包上核对引擎第三方声明 |

### 4.4 「需核实 / 遗留」清单

| 项目 | 状态 | 说明 / 建议 |
|---|---|---|
| 运行时中文字体再分发 | ✅ 已解决 | OFL 1.1，许可随包（`Licenses/Fonts` 5 文件 + `NOTICES.txt` + `Content/Fonts` 8 文件）；旧字体不在新包。法务可做最终确认但不再是 P0。 |
| 旧包目录（`package_old_*`） | ✅ 已清理 | 旧包目录已删除；当前两包：Development 16:37（54 文件 / 1001.2 MB）与 **Shipping 候选包 16:39（39 文件 / 789.5 MB）**，均源 `d3ae70a`；如他处有历史备份，含旧系统字体，禁止分发。 |
| 离线烘焙用系统字体 | 需法务确认（低风险） | 仅生成位图，不随包分发字体文件；若要求全链路开源可迁 OFL 后再重烘。 |
| 原始外部下载无法本轮复核 | 流程改进 | `assets/external/` 仅 manifest + SOURCES；下载时校验 0 问题；建议发布归档附 manifest 与 SHA 校验。 |
| 统一 NOTICES/Credits | ⬜ 待补 | 当前 `NOTICES.txt` 已含 FreeType + OFL；仍缺 CC0 致谢清单、项目/引擎/音频声明与游戏内 Credits；建议新建 `THIRD_PARTY_NOTICES.md` 并打包。 |
| 引擎第三方声明 | 🟡 最终双包已产出，待最终复核 | 两包均随带 `NOTICES.txt`（FreeType + OFL，11,971 B）与 `Licenses/Fonts` 5 文件；仍需核对引擎/插件完整第三方声明、Epic 归属与最终 Credits。 |
| 商标 / 名称检索 | ⚠️ 待做 | 「山海之间 / Shanhai Between」「山海城 / 山海物流 / 云岭」为原创；未做商标近似检索；场景桥名/地名为通用文化名称。 |
| 平台 AI/程序化内容披露 | ⬜ 待填 | 资产大量由脚本/AI 辅助生成并经 Blender/Pillow 管线产出；按 Steam 等平台最新规则如实申报。 |
| 音频原创性 | ✅ | 7 个 WAV 由 `make_audio.py` 确定性合成、无第三方采样；未人耳试听（质量项，非许可项）。 |

### 4.5 许可行动清单（发布前）

1. **P1 · 统一声明**：新建 `THIRD_PARTY_NOTICES.md` / 游戏内 Credits：Poly Haven、ambientCG（CC0 致谢）、Noto Sans SC / 霞鹜文楷（OFL 1.1 + 许可位置）、UE/Epic、FreeType、音频原创、旧 Web 原型说明；与 `Licenses/Fonts`、`NOTICES.txt` 一并随包。
2. **P1 · 旧包隔离**：旧包目录已删除；发布说明只认两包：Development 13:44（54 文件 / 1001.2 MB）与 **Shipping 候选发行包 14:10（39 文件 / 789.5 MB）**；切勿使用任何历史旧包备份。
3. **P1 · 引擎/平台**：在 Shipping 候选包上核对引擎 notices；完成平台内容调查与 AI 披露；上线 EULA/隐私政策。
4. **P2 · 流程**：任何新增素材（模型/贴图/音乐/字体/音效）先登记许可（CC0 优先；CC-BY 必须署名；禁用来源不明）；打包前跑字体白名单与 SHA 校验、旧字体扫描（0 命中）与许可清单核对。
5. **P2 · 离线脚本**：如需全链路 OFL，再迁移 `make_materials.py` / `gen_art_assets.py` / `make_city_signs.py` 的栅格化字体并重烘贴图（需重导/重拍）。

---

## 五、交付与后续动作（给 lead）

- **本轮更新**：**M3.1 车流行为 v1（`d3ae70a`）**——新增 **71–74 车流自检 4 张**、**56 张 canonical 16:19 重拍**（车流位置变化；66–70 保留），总 **75 张**；**16:37 Dev（54 文件 / 1001.2 MB，105 s）与 16:39 Shipping（39 文件 / 789.5 MB，99 s）**最终重打包并实跑 `traffic`/`onboard`/`settings`/`cargo`/`shots`（Dev 另 `cruise`）通过；精选仍为 8 张（编号不变，可继续用 38/45/50/48/39/03/60/28 等原编号图——底稿已刷新为新车流版；**71/72 可作车流行为功能图/备选**；`67` 可作新档菜单；`66`/`68–70` 引导/设置补充）；封面/Logo/胶囊/预告片仍为最大物料缺口。
- **必做动作**：
  1. 以 **1920×1080（16:9）在 Shipping 16:39 最终包上**重拍 8 张精选与 Press Kit 截图（演示档，避免 ¥20 万+/Lv.7/90+ 趟；不含运河与 `21/24/26`；可加拍车流 71–74、引导 66、设置 68–70 作为功能图；Shipping 存档在 `%LOCALAPPDATA%\Shanhai\Saved\`，测后清测试档；Shipping 尚未跑 bench）。
  2. 制作 Logo（矢量 + 透明 PNG）、主胶囊 1232×706 与其余胶囊/库素材；规划 30–45 s 预告片（不含运河段落）。
  3. 补 `THIRD_PARTY_NOTICES`/Credits、EULA、隐私政策；在 Shipping 候选包上核对引擎 notices；旧包目录已删，勿用历史备份。
  4. 安装器/图标/启动画面/代码签名待做；两包 exe 版本资源修正（5.9.0 → 0.9.0，DEF-19）；Shipping 最终包补跑 bench 与干净机验证；每次实跑后清理 `artifacts/`、Dev `Engine/Saved/`（运行后 54→55 文件）与 `%LOCALAPPDATA%\Shanhai\Saved\` 测试档。
  5. README/ROADMAP/PERF_BENCH 已由 `6e4151a`（源码 `d3ae70a`）同步 M3.1 车流行为、16:37 Dev（54 文件）+ 16:39 Shipping（39 文件）最终重打包、75 张截图、`package.ps1 -Out` 与运河降权；`ASSET_SOURCES.md` 不变，本轮 5 个 release 文档同批同步。
