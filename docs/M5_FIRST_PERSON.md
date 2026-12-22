# M5.1 第一人称视野优化（0.10.1 · 2026-12-22）

> **后续（0.10.3，见 [`M5_COCKPIT_LAYOUT.md`](M5_COCKPIT_LAYOUT.md)）**：用户反馈 0.10.1 对比图「你这个仪表盘把视野都挡完了」——眼点/FOV 已改但仪表罩、方向盘顶仍与眼同高。0.10.3 在**不改相机**的前提下把仪表台/仪表罩/仪表屏/方向盘/转向柱整体下移并缩小方向盘（0.84×），前窗开放区 34%→47%，仪表罩顶 46%→59%；本文的 0.10.1 数据保留为历史，最新对比图见 `m5-fp/10,11,12`。

> 用户反馈：0.10.0 的第一人称「视野还是不够开阔，搜点欧卡2的第一视角图片来对比一下」。本轮对照 Euro Truck Simulator 2 官方第一人称实机图，重调自建驾驶室眼点 / FOV / 实体后视镜，并实机重拍；不改变第三人称 Chase / Close、不改变世界与天气逻辑。

## 1. 欧卡2（ETS2）官方第一人称参考

参考图归档在 [`docs/refs/m5_first_person/`](refs/m5_first_person/SOURCES.md)（仅内部构图对照；**版权归 SCS Software，参考图不进入游戏/包**）：

| 参考 | 画面 | 来源 |
|---|---|---|
| `ets2_official_s04_rain_daf.jpg` | 雨天收费站 DAF 第一人称：顶棚/遮阳板只占顶部约 11–16%，挡风玻璃/道路占画面约 55–60%，方向盘顶约在 60–63% 高度，仪表台压底部 ~30%，左实体镜在画面左中（约 27–36% 宽处） | Steam ETS2 官方截图 s04（app 227300，appdetails 索引 4） |
| `ets2_official_s35_mirrors.jpg` | 左看实体镜：左主镜在画面左上，镜体高约 270/1080，A 柱在偏左但离开中心，方向盘在右下 | 同上，官方截图 s35 |
| `ets2_steam_store_ss_6acc_highway.jpg` | 高速第一人称：左右镜均可见，地平线约在 42–45% 高度，方向盘顶约 62%，顶棚仅顶部细带 | Steam 商店官方截图 `ss_6acc…` |

完整 URL/抓取方式/版权说明见 [`SOURCES.md`](refs/m5_first_person/SOURCES.md)。从官方图提炼的 5 条构图指标：① 顶棚/遮阳板 ≤ 画面顶部 15–20%；② 挡风玻璃+道路占 50%+；③ 方向盘顶在画面下 1/3 附近、不挡前方车道中心；④ 左右实体镜在两侧可见且不挡中心；⑤ 眼点在方向盘后上方但远离顶棚，FOV 宽但不鱼眼。

## 2. 诊断（0.10.0 默认 `LocalEye(40,150,290)` / FOV 92° / pitch −2.5°）

用 Blender 读取 `public/models/truck/cab_interior.glb` 世界包围盒：
- 挡风玻璃/前围 y≈−3.2…−2.6 m（车局部前方 +Y 为 UE 方向），顶棚/遮阳板底 z≈3.0 m，仪表台顶 z≈2.5 m，方向盘顶 z≈2.7 m，驾驶员座椅 x≈0.3…0.9 m。
- 旧眼点 (40,150,290) 在 Blender 坐标 (0.40, −1.50, 2.90)：**离顶棚底仅 ~10 cm、离挡风玻璃 ~1.5 m**；顶棚/遮阳板前缘仰角仅 +4.4°（相对中心俯仰 −2.5° 的 65.8° 垂直 FOV，占屏幕顶部约 1/3），挡风玻璃只在 y≈300–560 px 露出约 260 px（29%）；A 柱贴近中心、方向盘/仪表占下半；比 ETS2 明显压抑。
- 旧 `truck` 实拍（0.10.0 r28）：`docs/screenshots/m5-fp/02-before-r28-fp.png`（晴 12:00）与 `03-before-r28-rain-cockpit.png`（雨 17:10）；r27 旧版 `(58,222,306)` 还会从顶棚上方穿出（`01b-before-r27-fp.png`），不可回退。

## 3. 调整（0.10.1 默认）

| 项 | 0.10.0 | 0.10.1 | 说明 |
|---|---|---|---|
| 眼点 (cm，UE 车局部) | (40,150,290) | **(58,195,278)** | 沿驾驶员线 X 58（左舵）；前移 45 cm、下移 12 cm、左移 18 cm；仍在座椅/方向盘后上方、远低于顶棚 |
| 水平 FOV | 92° | **96°** | 16:10（1440×900）垂直 FOV 约 69.4°；16:9 自动按宽高比换算 |
| 俯仰 | −2.5° | **−2.5°**（不变） | F4 仍为实际俯仰，面板=镜头 |
| 实体后视镜左 | C=(160,305,266) | **C=(150,330,263)** | 镜壳/玻璃完全进入左画面（约 x≈217–340、y≈390–575 @1440×900），镜中仍见挂车 |
| 实体后视镜右 | C=(−122,362,266) | **C=(−128,390,263)** | 右侧贴边可见（约 x≈1300–1400），与 ETS2 s04「左镜完整、右镜常出画」一致；右看可 `右键拖动` |
| 镜臂/DriverEye | MountTop/Low 原值；DriverEye(40,150,290) | MountTop (118,318,300)/(−112,370,298)；MountLow (118,320,268)/(−112,372,268)；DriverEye(58,195,278) | 镜面朝向按新眼点重算 |
| F4 可调范围 | FOV 55–100 / Forward −20…10 / Height −12…6 / Lateral ±14 | **FOV 55–105 / Forward −35…25 / Height −18…12 / Lateral ±20** | 新默认下仍可继续前后/高低/左右/俯仰微调；Reset 恢复新默认，toast 修正为「FOV 96° · 默认坐姿 · 俯仰 −2.5°」 |
| 旧存档设置 | — | `shanhai_cockpit.txt` 加 `Layout=2`；读到 `Layout<2` 时座位字段一次性重置为新默认，**保留 Volume** | 防止旧 F4 参数（FOV 92/旧坐姿）让老玩家继续看到拥挤画面 |

代码位置：`unreal/Source/Shanhai/ShanhaiTruck.cpp`（`UpdateTruckCamera` 眼点/FOV、`BuildTruckCockpitExtras` 镜位与 DriverEye）、`unreal/Source/Shanhai/ShanhaiGameMode.h/.cpp`（默认值、`AdjustSeat`/`LoadCockpitSettings`/`SaveCockpitSettings`/`ResetSeatSettings`、启动日志）、`unreal/Source/Shanhai/ShanhaiWorldAuto.cpp`（`cockpit` 脚本固定 12:00 晴，消除存档天气/时段干扰）。

## 4. 构图实测对比（1440×900，相机固定；目测像素）

| 指标 | 0.10.0 旧默认 | 0.10.1 新默认 | ETS2 官方 s04（参考，目测） |
|---|---|---|---|
| 顶棚/遮阳板下沿最低点 | y≈290 px（占高 32%） | **y≈90 px（占高 10%）** | y≈120–170 px（占高 11–16%） |
| 挡风玻璃/外景可见区（中心带） | y≈300–560（260 px，29%） | **y≈90–450（约 360 px，40%）**；两侧门窗/侧景同时打开 | y≈140–740（约 55–60%） |
| 方向盘顶 | y≈500（56%） | **y≈470–490（52–54%）**，轮心接近画面中心线 x≈700 | y≈650–680（60–63%） |
| 左实体镜 | x≈25–215（完整但偏大） | **x≈130–250，完整可见**，镜中挂车/路面清晰 | 左中画面（27–36% 宽） |
| 右实体镜 | x≈1290–1400（完整） | 贴右边缘 x≈1345–1440（部分出画，可右键看） | 通常不在默认正视画面（s04 只见左镜） |
| A 柱 | 左 A 柱 x≈260–330 近中心 | **左 A 柱移到 x≈235–320 外侧**，右 A 柱斜向角落 | 位于两侧，不压中心 |
| 视野观感 | 像从「顶棚下方缝隙」看路，前方天空/楼群几乎被挡 | 天空/楼群/道路形成完整主画面，轮盘居中，驾驶室框架只压边缘 | 挡风玻璃主导 |

对比图（归档 `docs/screenshots/m5-fp/`）：
- `10-compare-before-vs-after.png`：0.10.0 旧默认（晴 12:00，李子坝） vs 0.10.1 新默认（晴 12:00，解放碑）。
- `11-compare-ets2-vs-after.png`：ETS2 官方 s04（雨/收费站） vs 0.10.1 新默认（晴 12:00）。
- `12-compare-before-vs-after-rain.png`：旧雨战 cockpit vs 新雨战 cockpit（雨刷 A 相位）。
- 新实拍：`04-after-fp01-jfb-noon.png`、`05-after-fp02-jfb-centre.png`、`06-after-fp03-hongyadong.png`（`cockpit` 3 机位，12:00 晴）；`07-after-clear-noon-truck.png`（`truck` 脚本第一人称回归）；`08-after-rain-wiper-a.png`、`09-after-rain-noon.png`（`weather-run7` 雨天 cockpit，新 FOV 下雨刷/雨痕/湿路仍 PASS）。
- 同时更新旧归档：`docs/screenshots/m5-truck/07-cockpit-first.png` 与新 `04-after…` 一致；`m5-weather/13、14、15` 为 `weather-run7` 新镜头。

## 5. 回归与验证（均在 0.10.1 最终代码上实跑）

- `cockpit`（`fp-final-cockpit.log`）：3 张，`done=True fatal=0 otherErrors=0`；启动日志 `Cockpit settings loaded: Layout=… Fov=96 … (eye 58,195,278)`；新 `cockpit` 固定 12:00 晴。
- `truck`（`fp-final-truck2.log`）：**ALL PASS (failures=0)**，TrailerRoot=+136 cm、三挂车 21/23/26 可见、4 涂装、坡道 1.81°、`cockpit regression: interior=1 exteriorHidden=1 mirrorPods=1 trailerVisibleInMirrors=1 => PASS`。
- `weather`（`weather-run7.log`，16 图）：**final: fails=0 quality=0 -> ALL PASS**；`cockpit rain: glass=1 wiperRig=1 sweeps=2 angleA=1.02 angleB=0.38 moved=1 -> PASS`，SSR 保持单次 ON 策略。
- 旧 `shanhai_cockpit.txt` 迁移：写入无 `Layout` 的旧版 `Fov=92,\ Forward=0,\ Height=0,\ Lateral=0,\ Pitch=-2.5,\ Volume=0.7` → 启动日志 `Layout=0 Fov=96 Forward=0 Height=0 Lateral=0 Pitch=-2.5 (eye 58,195,278)`（`fp-legacy-cockpit.log`），旧 FOV/坐姿被重置，Volume 保留。
- 未重跑：`chongqing`（只改第一人称相机；第三人称/世界/导航无改动；0.10.0 的 `wc-chongqing-nav3` 仍为世界验收证据）、`bench`（bench 固定 Chase，不经第一人称分支）、`ui`/`company`/`slots`（未动菜单/公司/存档结构；F4 面板范围标签不变）。
- 原生键鼠人工长时间驾驶未做（既有缺口）；右镜默认贴边部分出画是取舍，可右键拖动或 F4 调 `座椅左移` 查看。

## 6. 版本与交付（0.10.1 · r29）

- 版本：`DefaultGame.ini ProjectVersion=0.10.1`；`package.ps1` / `tools/win/verify_brand.ps1` 同步 0.10.1；旧 r28（0.10.0）包保留。
- **r29 Dev**：`artifacts\package_r29_dev\Windows` — **55 文件 / 2,689,698,424 B = 2,565.1 MiB**；BuildCookRun 293.87 s；`verify-r29-dev.log` **0.10.1 2/2 OK**；根启动器 `cockpit` 冒烟 **3 图**（`pkg-r29-dev-smoke.log`，12:00 晴新 FOV，0 Fatal/Assertion）；清产物后恢复 55 文件。
- **r29 Shipping**：`artifacts\package_r29_ship\Windows` — **39 文件 / 2,467,526,424 B = 2,353.2 MiB**；BuildCookRun 242.39 s；`verify-r29-ship.log` **0.10.1 2/2 OK**；`Shanhai-Win64-Shipping.exe -ShanhaiScript=world` 冒烟 **exit=0、15 图**；清产物后恢复 39 文件。
- **日志归档**：`docs/screenshots/m5-regression/pkg-r29-*.log`、`verify-r29-*.log`；`docs/screenshots/m5-fp/pkg-r29-dev-smoke.log`。
- **commit/push**：0.10.1 源码/文档/对比图/包日志已提交推送 `origin/main`（最终提交号见 `git log` 与交付答复；0.10.0 为 `f8b042a`/`5a73443`/`1944084`）。
- 完整验收见 [M5_ACCEPTANCE.md](M5_ACCEPTANCE.md) §7/§8 与 README「验收与打包（r28 → r29 · lead 更新）」。
