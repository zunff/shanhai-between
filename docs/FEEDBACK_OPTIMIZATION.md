# 反馈优化轮 — 中国地图 / 第一人称 / 城市场景（2026-12-22）

> 触发：用户看图后指出①主菜单没有真正的中国地图；②第一人称视野被仪表台/镜面遮挡、观感差；③街景仍显朴素。本轮针对这三点做源码修改并实机截图核对；**已打 r27 Dev 包并冒烟通过**（`artifacts/package_r27_dev`），**未打 r27 Shipping、未重跑 bench**；r26 Dev/Shipping 包仍保留对应 `2928c33`。

## 1. 中国地图（主菜单）

- **数据**：`tools/ShanhaiAtlas.py` 离线烘焙 **Natural Earth** 公有领域数据（`ne_50m_admin_0_countries` 国界、`ne_10m_admin_1_states_provinces_lines` 省界、`ne_10m_rivers_lake_centerlines` 河流、`ne_10m_populated_places_simple` 城市点），保存原始 zip 在 `artifacts/ue/ShanhaiAtlas-*.zip`（本机、不入库）；输出 `unreal/Source/Shanhai/ShanhaiAtlasData.inl`（约 54 KB，坐标单位 0.1 设计像素）。
- **投影**：Albers 等积圆锥（中央经线 105°E，标准纬线 25°/47°N），全国图按中国轮廓含台湾/海南/港澳；川渝陕放大图用经纬度线性投影并裁切 `[785,128]-[1083,301]` 区域。
- **实现**：`unreal/Source/Shanhai/ShanhaiAtlas.h`（城市命中测试 `Center/Label/HitCity`）+ `ShanhaiAtlasMenu.inl`（菜单绘制块，被 `ShanhaiUI.cpp` 包含）。主菜单现在左侧为大幅全国地图（含省界/主要河流/海岸线、三城节点、G65 渝陕与 G85 成渝路线、图例与 `Natural Earth / 非导航地图` 说明），右上为川渝陕放大图，下方保留城际卡片与城市卡。
- **交互**：`ShanhaiGameMode.cpp` 的菜单点击/悬停接入 `ShanhaiAtlas::HitCity`；点击全国图/放大图上的城市或标签即选中并进入该城。`FWorldMenuLayout` 的卡片/路线/侧栏命中区未变。
- **口径限制**：G65/G85 线位是**游戏路线示意**（用重庆—安康—西安、成都—内江—重庆城际节点连线），不是实测高速线形；全国图为非导航示意，不能用于实际导航。

## 2. 第一人称驾驶镜头与后视镜

- **眼点**：`ShanhaiTruck.cpp::UpdateTruckCamera` 第一人称眼点由 `(58, 204, 292) cm` 调整为 `(58, 222, 306) cm`（保持左舵 +58 cm 驾驶位；前移 18 cm、抬高 14 cm），路面/街景占据画面上部，仪表台不再压住半边视野。
- **FOV/俯仰**：默认 `SeatFov` 80°→**86°**（水平 FOV）、默认 `SeatPitch` −6.8°→**−3.5°**；相机严格使用 F4 面板的 `SeatFov` / `SeatPitch`，去掉了上一轮临时加的 `+4°` / `+6.8°` 隐藏补偿，**面板显示值与实际镜头一致**；`ResetSeatSettings` 与读取 clamp 同步更新（FOV 55–100、pitch −12–+6）。
- **震动**：碰撞时位置抖动 ×0.18/0.16（原 ×0.8/0.6），角抖动 ×0.006/0.004（原 ×0.030/0.022），不再像镜头高频振动。
- **后视镜**：原先两个漂浮大矩形改为贴屏幕左右下侧的窄幅 4:3 实时镜面：`6.4×4.8 cm`（相对 3.2 m 虚拟深度按比例缩放，`Dist=32 cm`、`PodK=Dist/78`），位置 `Cy=54*PodK`、`Cz=15.5*PodK`，避开顶部路线 HUD 与右下按键栏；镜面捕获 FOV 62°，仍为 `SceneCapture2D` 实时渲染到 512×384 RT。镜面位于近裁剪前，不再被 A 柱/方向盘遮挡。
- **仍属原型**：内饰是 Blender 自建 + CC0 材质（不是扫描卡车整件）；镜面是相机空间叠加的实时 pod，不是带完整镜壳的驾驶室模型；F4 面板文字、存档字段名未改，旧 `shanhai_cockpit.txt` 若存在会覆盖新默认值，按 `R` 重置即可。
- **新验证脚本**：`-ShanhaiScript=cockpit`（`ShanhaiWorldAuto.cpp`）在重庆 3 个机位拍第一人称，`ue-wc-fp-01..03-*.png`；只构建部分街区，故不打印全城断言（全城 PASS 以 `chongqing` 脚本为准）。

## 3. 街景真实度与纵深

`ShanhaiWorldGen.cpp` 的通用生成器新增 `BuildCityDepth()`（仅用原有 RNG 之外独立种子，不改变 `BuildCityLots` 的既有挑选序列）：

- **河岸/水面**：原先跨整段河带一个四边形（弯道处露出白洞），改为 8 m 分段双岸+水面+堤岸立面；修复 `Up()` 在反向行程时的绕序；修复 `M_Water` 仍偏亮的时段观感（材质已在 M4 修正）。
- **建筑立面**：`GlowFace` 不再用大面积不透明暖色块盖住整窗，只在窗上沿留窄灯带（高度 7.5 cm、强度 ×0.48），窗格/木门扫描细节可见；mint 楼保留真实 PBR 贴图。
- **人行道细节**：铺装分缝（3.2 m）、雨水篦子（31 m 间隔，带格栅条）、路口两侧盲道警示带（黄色凸点）——只写入已有 `Paint`/`Conc` 缓冲，不增加组件数。
- **行道树**：按 6 棵一组同树种（香樟/银杏/枫树）而非逐棵随机变色；地标视廊范围内自动空出树木，避免遮挡。
- **纵深补充**：在两侧人行道外新增 13 m 铺装前场；第二排住宅/院落（CC0 楼，`bld/`）、远侧天际线塔楼（`extraCC0Skyline`，含河道对岸/弯道内侧的占位检查）、成组灌木/花丛/行道树、少量 `bld/street-food-kiosk` 与 `metal_trash_can`；所有新建筑用世界坐标占地圆检查，避免叠楼/压路/压河。
- **新扫描件 S4**：`scan/S4_MarketHouse`（见下）被 `BuildCityDepth` 以每侧最多 2 座、避开地标/停靠/路口/河带的方式放入老街，作为新的“山海茶铺”临街市集节点；`[World][Depth]` 日志记录每区 `extraScanS4`、`extraCC0Courts`、`extraCC0Skyline`、`planting`。
- **验证数值**：深度的新增建筑不计入 `[World][Assert]` 的 `buildings` 预算（前者是原配方街面楼+扫描件；新增类单独记在 `[World][Depth]`）；三城原断言仍保持 616 / 556 / 642 栋不变，说明原街面布局未被破坏。

## 4. 新增扫描拼装件 S4_MarketHouse（“山海茶铺”）

- **来源**：全部为本机已下载的 Fab / Quixel Megascans 免费件，五件：
  - `artifacts/fab_m4/historic_bazaar_basket_wicker_old_24_high.glb`（Historic Bazaar Basket Wicker Old 24，Quixel Megascans）
  - `artifacts/fab_m4/historic_bazaar_sack_hemp_old_high.glb`（Historic Bazaar Sack Hemp Old，Quixel Megascans）
  - `artifacts/fab_m4/historic_bazaar_kettle_clay_old_high.glb`（Historic Bazaar Kettle Clay Old，Quixel Megascans）
  - `artifacts/fab/modular_wooden_wall_kit_wcusdaudw_high.glb`（Modular Wooden Wall Kit，Quixel Megascans）
  - `artifacts/fab/modular_shrine_roof_bottom_wkkmej0dw_high.glb`（Modular Shrine Roof Bottom，Quixel Megascans）
- **拼装**：`tools/blender/scanned/build_s4_market.py`（复用 `downsample_glb.py` 降到 1024²；Blender 4.5 单网格合成）→ `public/models/scanned/S4_MarketHouse.glb`（13,153,976 B，单 mesh、**210,572 三角面 / 168,182 顶点**、7.35×8.26×7.30 m、13 种材质、37 张贴图均 ≤1024²）。正面 glTF +Y，底 z=0，原点基准同 S2。另复用 `public/models/scanned/` 的 4 个既有扫描道具 `P_Crate` / `P_DecoLantern` / `P_Stove` / `P_ClayPitcher`（原始来源仍为 `artifacts/fab/` 的 `old_wooden_crate`、`japanese_decorative_lantern`、`old_stove`、`clay_pitcher`）。
- **预览**：`public/models/scanned/previews/S4_MarketHouse_{front,f34,stall}.png`；归档 `docs/screenshots/177-scanned-s4-teahouse.png`。招牌字“山海茶铺/盖碗/茶座”为项目自制贴图（Pillow + 项目字体栅格化），建筑/木构/瓦顶/道具均为上述扫描件。
- **导入**：`import_assets.py` 局部导入（`SHANHAI_IMPORT_ONLY=scan/S4_MarketHouse`，见 `artifacts/ue/feedback-import-s4.log`）→ `imported_assets.json` 与 `ShanhaiAssets.generated.inl` 各增 1 条；原始下载仍在 `artifacts/`，不入库。
- **许可**：五件均标 Free · Fab Standard License（非生成式 AI）；不得单独转售/再分发原始 GLB；成品可随游戏分发。后续商业发行前复核。

## 5. 验证记录（本轮）

| 项目 | 结果 / 证据 |
|---|---|
| 构建 | `Build.bat ShanhaiEditor Win64 Development` → `Result: Succeeded`（`artifacts/ue/feedback-build10.log`；另有 build3–9 中间构建） |
| 重庆全城 | `-ShanhaiScript=chongqing` → `PASS (XL-A)`：23.27 km / 8 区 / 616 栋（246 扫描）/ 121 塔 / 6/6 地标 / 35 停靠 / zonesBuilt=8 / maxBuildMs=533；`artifacts/ue/wc-chongqing-feedback.log`；0 Fatal/Ensure |
| 西安全城 | `-ShanhaiScript=xian` → `PASS (XL-A)`：24.77 km / 8 区 / 556 栋（147 扫描）/ 98 塔 / 5/5 地标 / 32 停靠 / maxBuildMs=2503；`artifacts/ue/wc-xian-feedback.log`；0 Fatal/Ensure |
| 成都全城 | `-ShanhaiScript=chengdu` → `PASS (XL-A)`：26.89 km / 8 区 / 642 栋（197 扫描）/ 130 塔 / 8/8 地标 / 32 停靠 / maxBuildMs=6214；`artifacts/ue/wc-chengdu-feedback.log`；0 Fatal/Ensure |
| 世界巡游 | `-ShanhaiScript=world` → 完成 15 张截图 + 走廊 `PASS (full corridor)`；未出现 Fatal/Ensure；`artifacts/ue/feedback-round2-world.log`（该脚本只活跃经过的街区，城市计数断言仍以城市脚本为准） |
| 第一人称 | `-ShanhaiScript=cockpit` → 3 张截图 + `cockpit tour complete`；`artifacts/ue/feedback-cockpit-final.log` |
| 截图归档 | `docs/screenshots/165–176`（菜单地图 3、城市纵深 6、第一人称 3） + `177`（S4 预览）；源图 `artifacts/ue/ue-wc-*` |
| **r27 Dev 打包** | `package.ps1 -Config Development -Out artifacts\package_r27_dev`（临时 BOM 运行后已还原脚本）；成功：55 文件 / 2,670,692,584 B = **2,547.0 MiB**；`Shanhai.exe` 0.9.0 品牌 2/2 exe 校验 OK；`Manifest_UFSFiles` 含 `S4_MarketHouse` 全套 uasset/ubulk；`artifacts/ue/pkg-r27-dev.log` |
| **r27 Dev 包冒烟** | 根 `artifacts\package_r27_dev\Windows\Shanhai.exe -ShanhaiScript=cockpit -windowed -ResX=1440 -ResY=900`：3 张第一人称截图 + `cockpit tour complete`；`[World][Depth] ... extraScanS4=4 ... s4Registered=1`；0 Fatal/Ensure；`artifacts/ue/pkg-r27-dev-smoke.log`。冒烟后已清包内 `Windows\artifacts`、`Windows\Shanhai\Saved`（文件数回到 55）。 |
| 视觉复核（lead） | 已看：菜单地图三城/路线清晰；重庆/西安/成都大街景纵深与 S4 放置日志；第一人称眼点、路面占比、双镜位置与 HUD 不重叠；S4 预览茶铺正面。**未做**：逐张全量 165–177 审美验收、普通玩家长时间驾驶测试。 |
| 素材来源 | 新增 0 个外部下载；S4 复用既有 5 个 Megascans 部件；地图数据 Natural Earth（公有领域）。浏览器本轮实际打开 Fab 页面检索/核对免费项，未发生购买/新下载。 |

## 6. 未做 / 下一步

- **未打 r27 Shipping**；`package.ps1 -Config Shipping` 未运行。**r27 Dev 已出**（见 §5），现有 r26 Dev/Shipping 仍对应旧版。
- **未重跑 bench**（镜头/场景改动未做性能复测；新增深度组件可能影响 High 档，下一轮应重跑 city/corridor × High/Medium/Low）。
- **未更新关卡截图编号以外的大文档**：README/STORE_PAGE/RELEASE_* 的 r26 数字仍成立（r26 是旧包）；本轮只有本文件、`FAB_SCANS.md`、`ASSET_SOURCES.md`、`WORLD_CORE_NOTES.md`、`CHANGELOG.md`、`public/models/scanned/SOURCES.md` 增补。
- **仍缺**：写实卡车整件/驾驶舱（Fab 免费里没找到合适的现代半挂带内饰件；Sketchfab 有 CC-BY 候选但需单独下载/拆舱降面，尚未接入）、更多现代中国街楼扫描、纯卡车扫描（底盘/轮胎/挂车）；17:9/21:9 安全区、手柄、英文、人工 QA 等与前一轮相同。
- **口径**：本项目仍为 0.9.0 非商业原型、暂不售卖、Release No-Go；真实地标/建筑与素材商业发行前需复核许可。
