# 重卡外观重制 · REPORT（truck-exterior）

《山海之间》· SHANHAI LOGISTICS 牵引车 + 冷藏半挂 SH-0427
Blender 4.5.10 LTS，全程序化建模 / 可复现；交付 `tractor.glb` + `trailer.glb` + 9 张 Cycles 预览 + 模块化套件表。
交付清单与核对表见 [`public/models/truck/exterior/MANIFEST.md`](../../../public/models/truck/exterior/MANIFEST.md)。

- 任务：`task-1`（重卡外观 Blender 资产）　负责人：truck-exterior（重卡外观建模师）
- 完成时间：2026-12-20　版本：v1.0
- 交付：`public/models/truck/tractor.glb`（4.59 MB）· `trailer.glb`（4.66 MB）· `exterior/` 9 张预览 + MANIFEST + `kit_index.json` · `tools/blender/truck-exterior/` 全部脚本/贴图/报告
- 自动校验：`verify_glb.py` 回读 GLB，**89/89 项通过**（tractor 42、trailer 47）
- 外部素材：仅用 **ambientCG / Poly Haven 的 CC0 贴图与 HDRI**（见 §2）；**所有车辆几何与品牌图稿 100% 自建**，未导入任何 FAB/第三方模型

---

## 1. 结果摘要

| | 牵引车 `tractor.glb` | 冷藏半挂 `trailer.glb` |
|---|---|---|
| 角色 | 6×4 高顶平头 cab-over 牵引车（约 6.9 m 长） | 13.2 m 三轴双胎冷藏半挂 SH-0427（12.4 t / −18 ℃） |
| 节点 | 1 root + 24 子节点（18 静态 + 6 `WHEEL_*`） | 1 root + 23 子节点（17 静态 + 6 `WHEEL_*`） |
| 三角面 | 69,342（实例化）/ 58,314（唯一网格） | 63,744 / 41,688 |
| 材质 / 贴图 | 39 材质槽 / 13 张内嵌图（约 1.2 MB） | 31 / 12 张（约 2.1 MB） |
| 大小 | 4.38 MiB（4.59 MB） | 4.44 MiB（4.66 MB） |
| 包围盒 glTF (m) | x ±1.6175 · y −0.001…4.860 · z −3.357…+3.799 | x ±1.4675 · y −1.361…2.940 · z −12.416…+1.454 |
| 车轮 | 6 节点 / 4 唯一网格（L1/L2、R1/R2 共享） | 6 节点 / 2 唯一网格（L/R 各 3 个共享） |

坐标契约全部满足（详见 MANIFEST §2–§5）：glTF Y-up / +Z 车头 / +X 左侧；tractor 原点在车辆中心地面、轮胎触地 y≈0；trailer 原点在牵引销、局部地面 y=−1.36；合体偏移 `(0, 1.36, −1.05)`。
`WHEEL_*` 为 root 直接子级、原点在轮心、无旋转/缩放、绕 X 自转；轮心表与契约逐项吻合（误差 0）。

**预览（均为最终 1440×900，Cycles CPU，AgX）**

| 文件 | 镜头 | spp | 大小 |
|---|---|---|---|
| `exterior/tractor_preview.png` | 牵引车 3/4 前视，晚霞 | 56 | 1.41 MB |
| `exterior/trailer_preview.png` | 挂车 3/4 左后视，落日云霞 | 56 | 1.16 MB |
| `exterior/truck_preview.png` | **合体·游戏姿态** 3/4 前视，公路 | 56 | 1.33 MB |
| `exterior/truck_rear_preview.png` | 合体 3/4 左后视（近似游戏追车） | 44 | 1.44 MB |
| `exterior/tractor_front_preview.png` | 前脸近景（格栅/徽标/大灯/牌照） | 44 | 1.37 MB |
| `exterior/trailer_rear_preview.png` | 尾门近景（锁杆/铰链/尾牌/防钻栏） | 44 | 1.16 MB |
| `exterior/trailer_front_preview.png` | 冷机特写（COLD KING CR-450） | 44 | 1.28 MB |
| `exterior/tractor_side_preview.png` | 牵引车左侧正视（油箱/踏步/轮拱/涂装） | 44 | 1.40 MB |
| `exterior/tractor_side_R_preview.png` | 牵引车右侧正视（电瓶箱/尿素箱/排气/进气） | 44 | 1.39 MB |

---

## 2. 资产来源、许可与调研（回应用户「先找开源/免费资产」要求）

**结论先说**：可用的免费高精度「现代中国高顶平头牵引车 + 13 m 冷藏半挂」开源模型没有找到；FAB 上检索到的重卡/挂车要么付费、要么是低模/美式长头。因此**几何全部自建**，只复用 CC0 表面贴图与 HDRI。所有外部素材均为 **CC0 1.0（公有领域，可商用、无需署名）**，均已记录 URL 与用途；原始包保留在 `tex_cc0/`，复现脚本见 `tex_cc0/SOURCES.md`。

### 2.1 实际使用的 CC0 外部资产

| 资产 | 来源 URL | 许可 | 本地 | 用途 / 衍生 |
|---|---|---|---|---|
| ambientCG **Metal009**（拉丝银钢，1K JPG） | https://ambientcg.com/view?id=Metal009 | **CC0 1.0** | `tex_cc0/Metal009_1K-JPG/` | `generate_textures.make_cc0_derived()` 调冷色/对比 → `tex/brushed_cc0.jpg` → 材质 **M_Brushed**：油箱 `tractor_fuel_tank_L`、`trailer_toolbox`、`trailer_reefer_tank`（内嵌 GLB） |
| ambientCG **Rubber004**（黑橡胶细纹，1K JPG） | https://ambientcg.com/view?id=Rubber004 | **CC0 1.0** | `tex_cc0/Rubber004_1K-JPG/` | 压暗为近黑 → `tex/rubber_cc0.jpg` → **M_TireRubber**：所有车轮胎体 + 备胎（内嵌 GLB）；胎面花纹块为几何体，`M_Rubber` 取同值 |
| ambientCG **Asphalt033**（沥青，1K JPG） | https://ambientcg.com/view?id=Asphalt033 | **CC0 1.0** | `tex_cc0/Asphalt033_1K-JPG/` | `asphalt_cc0.jpg` + `asphalt_cc0_rough.jpg` → **仅预览地面**（不导出 GLB） |
| Poly Haven HDRI **belfast_sunset_puresky**（1K HDR） | https://polyhaven.com/a/belfast_sunset_puresky | **CC0 1.0** | `tex_cc0/hdri/belfast_sunset_puresky_1k.hdr` | **仅预览天空/环境反射**（不导出 GLB）；各镜头按 `world_rot` 对准晚霞 |

评估用、**未使用**：Poly Haven `qwantani_dusk_2_puresky_1k.hdr`、`kloppenheim_06_puresky_1k.hdr`（同 CC0，保留在 `tex_cc0/hdri/`，可用 `--hdri` 切换）。

### 2.2 免费模型调研（为什么没有直接复用）

| 来源 | 检索结果 | 结论 |
|---|---|---|
| **FAB**（fab.com） | 免费/付费重卡相关：`Semi Truck 3D Pack – 18 Wheeler with Tanker, Box & Container Trailers`、`Semi Truck Trailer 08 – Flatbed v2`、`Low-poly Truck Pack`、`Dump Truck (424)`、`Truck Chassis (326)` 等 — 均为付费/低模/美式长头或底盘散件；未发现 CC0 的「中国高顶平头 6×4 牵引车 + 13 m 冷藏半挂」可商用免费资产 | 不采用（许可/品类/精度不符）；**未下载、未使用任何 FAB 模型** |
| **Grab3D**（免费 CC0 索引） | `Semi Truck`（CC0，49.5k tris，2K，长头 sky-blue 卧铺 + 奶油箱车 + 珊瑚条纹）、`Truck Trailer`（帘布挂） | 风格/品类不匹配（长头美式、珊瑚色涂装、帘布而非冷藏箱），不适合 SHANHAI 品牌与「现代高端中国重卡」目标 → 不采用 |
| **Poly Haven** | 只有 HDRI / 材质，无车辆模型 | HDRI 已采用（见上） |
| **ambientCG** | 只有 PBR 材质（Metal / Rubber / Asphalt / Road / Concrete…），无车辆模型 | 3 张 CC0 材质已采用（见上） |

**自建部分（100%）**：所有网格、UV、开孔/倒角/放样曲面、贴花排版、LOGO（山·海·朝阳徽记）、涂装、牌照、轮辋、胎纹、玻璃、灯具、冷机面板、文字栅格化（微软雅黑粗体 / Arial Black / Bahnschrift / Consolas 等，仅栅格化为像素，不嵌字体文件）。品牌「SHANHAI 山海物流 / SHANHAI COLD CHAIN / SH-0427」为本项目原创。

---

## 3. 复现步骤

前置：Blender 4.5.10 LTS（`C:\Program Files\Blender Foundation\Blender 4.5\blender.exe`）；带 Pillow + numpy 的 Python（`load_workspace_dependencies` 给出的运行时）。`tex_cc0/` 已随目录提供（或按 `tex_cc0/SOURCES.md` 重新下载）。

```powershell
cd C:\code\driver
$py = "C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
$bl = "C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"

# 1) 生成全部贴图（自建 + CC0 衍生，输出 tex/）
& $py tools/blender/truck-exterior/generate_textures.py

# 2) 建模 + 导出 GLB + 合体/单车站姿统计（无渲染，约 5 s）
& $bl --background --factory-startup --python tools/blender/truck-exterior/build_truck_exterior.py -- --no-render

# 3) 预览：快速 WIP（960×600，24 spp，输出 _wip/）
& $bl --background --factory-startup --python tools/blender/truck-exterior/build_truck_exterior.py -- --fast --shots tractor,trailer,truck

# 4) 最终预览（默认 1440×900、48 spp；本次交付用 56/44 spp）
& $bl --background --factory-startup --python tools/blender/truck-exterior/build_truck_exterior.py -- --res 1440x900 --samples 56 --shots tractor,trailer,truck
& $bl --background --factory-startup --python tools/blender/truck-exterior/build_truck_exterior.py -- --res 1440x900 --samples 44 --shots truck_rear,tractor_front,trailer_rear,trailer_front,tractor_side,tractor_side_R

# 5) 回读 GLB 校验 + 生成套件索引
& $py tools/blender/truck-exterior/verify_glb.py
```

选项（`--` 之后）：`--no-render` / `--fast` / `--shots a,b,c` / `--samples N` / `--res WxH` / `--hdri <file>` / `--world-strength F` / `--world-rot RAD`（调试：`--override-cam / --override-target / --override-lens` 只作用于 `trailer` 镜头）。
本机实测：导出 2 s（全流程 `--no-render` 5.7 s）；快速预览 840×525/16 spp 约 6–14 s/张；最终 1440×900/56 spp 三张共 149 s（tractor 69 s、trailer 29 s、truck 44 s）；六张加映 44 spp 共 432 s。机器：8 核 CPU，16 GB。
说明：Blender glTF 导出对节点/材质顺序非字节级确定——重复运行得到的几何、三角面、包围盒、校验结果与文件大小一致，但 GLB 的二进制哈希可能变化（交付文件的哈希见 MANIFEST §1）。

### 文件结构

```
tools/blender/truck-exterior/
  build_truck_exterior.py   # 入口：总装、导出、GLB alphaMode 修正、Cycles 预览、统计
  truck_common.py           # 材质表（PBR 参数）、MB 网格构建器（loft/棱柱/车削/圆管/弧面挡泥板/UV 平面）
  truck_wheels.py           # 车轮套件：38 块×3 排胎纹 + 胎体 + 轮辋/螺母/轮毂盖/胎侧贴花
  truck_tractor.py          # 牵引车 18 个静态部件（驾驶室放样、前面罩、灯组、后视镜、底盘、鞍座…）
  truck_trailer.py          # 挂车 17 个静态部件（箱体、涂装、冷机、底架、支腿、侧防护、尾门、尾灯…）
  generate_textures.py      # Pillow/numpy 程序化贴图（涂装、牌照、轮辋、胎侧字、冷机面板…+ CC0 衍生）
  verify_glb.py             # GLB 回读：契约校验、包围盒/三角面/材质/贴图/轮心表、kit_index
  tex/                      # 17 张自建 + 4 张 CC0 衍生贴图（21 个文件；GLB 内嵌源）
  tex_cc0/                  # ambientCG / Poly Haven 原始包 + hdri/ + SOURCES.md
  glb_report.json           # verify 输出（逐节点/材质/图像/检查项）
  kit_index.json            # 47 个套件部件元数据（同 public/.../exterior/kit_index.json）
  build_stats.json          # build 阶段逐节点三角面
  REPORT.md                 # 本报告（迭代草稿 _wip/ 已清理，可用 --fast 随时重生成）
public/models/truck/
  tractor.glb  trailer.glb  (cab_interior.glb 为另一位 agent 交付，未触碰)
  exterior/  tractor_preview.png trailer_preview.png truck_preview.png
             truck_rear_preview.png tractor_front_preview.png trailer_rear_preview.png
             trailer_front_preview.png tractor_side_preview.png tractor_side_R_preview.png
             MANIFEST.md  kit_index.json
```

---

## 4. 设计 / 建模说明

### 4.1 牵引车（现代中国高端 6×4 高顶平头，约 6.9 m）

- **驾驶室**：单一 17 站沿车长放样的圆角矩形截面壳体（`tractor_cab`，闭合网格），高顶 + 一体式车顶导流罩（顶高 4.07 m，后视镜/天线到 4.86 m）；前风挡为放样表面上的曲面上部的**独立玻璃材质面**（深色玻璃、黑化 A 柱包角），带前遮阳板（5 颗琥珀示廓灯）、前风挡下沿雨刮盖板 + 2 支雨刮。
- **侧面细节**（`tractor_cab_trim`）：侧窗（黑胶条 + 深色玻璃 + 镀铬窗台饰条）、门缝线 5 条、门把手（黑窝 + 镀铬拉手）、垂直镀铬扶手、轮拱眉边（随前轮拱曲线）、前轮内衬、侧转向灯；**驾驶室后壁**：机舱检修盖（4 个镀铬锁扣 + 铰链）、两组散热百叶、后窗、2 盏后工作灯。
- **门贴/livery**：`M_CabDecal` 1440×560，司机/副驾两侧独立 UV 方向（均不镜像）：山·海·朝阳徽记 + SHANHAI + 山海物流 + 奶白/橙流线 + 「COLD CHAIN LOGISTICS」+ 小字「山海干线·全程冷链」+ SH-0427。
- **前脸**：菱形网格底（`M_GrilleMesh` 平铺）+ 5 条镀铬横条（倒角圆润）+ 镀铬外框 + 黑底徽标板（`M_Badge`：徽记 + SHANHAI + 山海物流 + LOGISTICS）。
- **大灯**（`tractor_headlights`）：每侧深色灯壳 + 深钢色内框 + 黑腔；顶部冷白 LED 日行灯带；双投影灯（镀铬反光碗 + 暖白发光灯芯 + 透明弧面镜片）；底部双段琥珀转向灯条；最外层 16% 透明大灯罩；保险杠两侧圆形雾灯（黑圈 + 镀铬环 + 发光芯 + 镜片）。
- **保险杠**（`tractor_front_bumper`）：深蓝漆主体 + 黑色下唇 + 铝质下护板 + 镀铬饰条 + 橙色拖车钩×2。前牌照「鲁B·8K521」（黄牌黑字 + 螺栓），后牌照同号。
- **后视镜**（`tractor_mirrors`）：主镜（黑壳 + 橙顶饰 + 镜面）+ 广角下视镜 + 前下视镜（圆）+ 上下镀铬/黑镜臂 + 车体安装座，左右一对。
- **车顶装备**（`tractor_roof_equipment`）：前遮阳板 + 5 颗示廓灯、车顶 5 颗间隙灯、双镀铬气喇叭、琥珀警示灯、天线、车顶奶白/橙腰线、后顶侧导流翼×2（蓝 + 橙端）。
- **底盘**：2 根车架纵梁 + 5 根横梁 + 发动机/变速箱体 + 尾部灯梁 + 后防钻横杆；**第五轮**（`tractor_fifth_wheel`）：带后开口 V 形槽的铸钢鞍座板（2 层：铸钢 + 抛光钢面，顶面 y=1.352）+ 后引导斜坡 + 枢轴座 + 横管；**位置 (0, 1.35, −1.05)**。
- **左侧**：拉丝铝油箱（约 480 L，圆头卧式，2 道钢带 + 镀铬张紧器、加油口/镀铬盖、DIESEL 柴油贴标环绕曲面）+ 双级铝踏步 + 镀铬进气立管（蘑菇头、卡箍、支架、底部弯管）。
- **右侧**：电瓶箱（黑盖 + 2 个镀铬锁扣 + 铝牌）、尿素箱（铝筒 + 蓝盖 + 钢带）、后部 2 只横置铝储气筒；镀铬排气立管（斜切口 + 冲孔隔热罩 + 卡箍 + 底部弯管）；双级铝踏步。
- **后部**：双轴串联挡泥板（弧面壳 + 支撑 + 挡泥帘 `M_Mudflap` + 反光条）、LED 尾灯组（红 0.33 m + 琥珀 + 白倒车）、圆形反光片、后牌照。
- **车轮**：见 §4.3。

### 4.2 冷藏半挂 SH-0427（13.2 m）

- **箱体**（`trailer_body`）：12 站圆角放样白箱（x ±1.26，y 0.10…2.90，z −12.20…+1.00），顶面 10 道横向压筋；上下铝合金包边 + 4 根角柱 + 8 个角件；侧面示廓灯（前琥珀/后红）；下边梁红白反光带；轮胎挡泥板等。
- **侧板涂装**（`trailer_livery_L/R`，4096×880，约 310 px/m）：奶油白底 + 10 道竖向板缝/铆钉行 + 底部深海军蓝波浪色带（橙色腰线 + 奶白细线）＋山·海·朝阳徽记 + **SHANHAI 山海物流** + 「LOGISTICS · COLD CHAIN EXPRESS · SINCE 2008」+「让每一程，都新鲜抵达」+ 右侧信息块 **SH-0427 / 12.4t · −18℃ / COLD CHAIN EXPRESS / 冷藏专线·全程温控** + 规格微文案（外廓 13600×2550×4000 mm 等）＋深蓝带内「SHANHAI LOGISTICS · 山海物流 · 冷链专线」与「SH-0427 · 12.4 t · −18℃ · KEEP FROZEN」。**左右共用同一贴图，右/左侧 UV 方向相反，从各自观察侧看文字均由左向右、不镜像**（左侧：车头在画面左；右侧：车头在画面右；与实车一致）。
- **冷机**（`trailer_reefer_unit`，`M_ReeferFront` 1024²）：奶白机组壳（2.14×0.40×1.97 m，前凸至 z=+1.454，即箱体前缘外 0.454 m）+ 顶部雨檐（橙饰条）+ 前脸：深蓝头带「SHANHAI COLD CHAIN / SH-0427 / 山海冷链·REEFER UNIT·COLD KING CR-450」+ 三颗状态灯；黑色大格栅 + 百叶 + **双风扇**（7 叶 + 6 环防护网 + 16 辐条 + 橙徽轮毂）；下饰板：绿色 LCD「−18.0℃」控制面板 + 按钮 + 「COLD KING CR-450 · R404A · 380V 3~ 50Hz」+「SHANHAI COLD CHAIN · 山海冷链」；两侧百叶 + 侧面品牌「SHANHAI COLD CHAIN · 山海冷链 · SH-0427 · REEFER UNIT」；底部 2 个安装托架。
- **底架**（`trailer_undercarriage`）：底板 + 2 根工字主梁（腹板 + 上下翼缘）+ 13 根横梁 + 牵引销（r=0.048，z −0.105…+0.060）+ 0.96×0.54 m 鞍座底板 + 2 块钢垫板 + 前横梁。
- **支腿**（`trailer_landing_gear`）：2 条两节支腿 + 沙板（离地 0.255 m）+ 安装座 + 2 根斜撑 + 横轴 + 左侧摇把（曲柄 + 手柄）。
- **侧防护**（`trailer_side_guards`）：左右各 2 道铝质横梁（y 4.18…8.30）+ 3 根立柱 + 车架横撑 + 橙色端部标志。
- **工具箱 / 冷机油箱**：左侧拉丝铝工具箱（0.37×0.88×0.46 m，盖 + 2 锁扣 + 提手 + 托架）；右侧小号拉丝铝冷机油箱（Φ0.38×0.84 m，2 道钢带 + 黑色盖 + 支架）。
- **备胎**（`trailer_spare_wheel`）：底盘下水平放置的 R=0.50 备胎（复用单轮套件）+ 2 道吊带 + 托架。
- **三轴挡泥板**（`trailer_fenders`）：每轴 1 道弧面挡泥板（R=0.575，宽 0.70）+ 支架 + 尾部挡泥帘（`M_Mudflap`）+ 琥珀侧标志灯。
- **尾框 / 尾门**：铝尾框（上/下横梁 + 2 立柱 + 4 角件 + 黑胶条 + 中缝胶条）；左右尾门各自独立节点（`trailer_rear_door_L/R`）：门板 + 2 道压筋 + 3 个铰链（带镀铬销）+ **2 根镀铬锁杆**（上下凸轮座 + 3 个导向座 + 凸轮脚）+ 镀铬把手 + 琥珀反光片；尾门上方品牌贴 `M_RearBrand`（1280×240：徽记 + SHANHAI 山海物流 + COLD CHAIN LOGISTICS · 山海冷链 · SH-0427 · KEEP FROZEN −18℃）。
- **尾部**：`trailer_rear_underrun` 铝防钻横梁 + 红白反光带 + 4 个支座 + 角反光片；`trailer_rear_lights` 左右 LED 尾灯组（红/琥珀/白）+ 牌照「鲁B·8K5挂」+ 2 盏牌照灯。
- **车轮**：三轴 6 节点双胎 R=0.50。

### 4.3 车轮套件（`truck_wheels.py`，全车 12 个 `WHEEL_*` 节点复用 6 个唯一网格）

- **胎体**：14 点断面旋转体（36 边，胎肩圆弧、最大截面在胎侧、胎圈收口），使用 **ambientCG Rubber004（CC0）** 深色细纹贴图（`M_TireRubber`，周向 ×4、断面 ×1，UV 由旋转体生成）。
- **胎面**：**3 排 × 38 块 = 114 块实体花纹块**（左右肩块 ±0.26 rad 人字斜纹 + 中央块；胎面沟槽真实几何），外缘半径受控在 R=0.52/0.50 以内，触地 0 mm 级。远看有真实胎纹与胎肩轮廓，不是黑圆柱。
- **轮辋**：抛光钢圈凸缘（旋转体）+ 深凹轮辋面（`M_RimFace` 1024²：拉丝铝 + 10 个椭圆散热孔 + 螺栓圈 + 中心凹台）+ **10 颗六角螺母 + 2 段螺母帽** + 镀铬轮毂 + 轮毂盖徽标（`M_HubCap`）+ 内侧轮辋（双胎内侧面同样带轮辋面/螺母/轮毂）。
- **胎侧字标**（`M_TireDecal` 1024²，透明贴花面，MASK）：弧形「SHANHAI」+「ROADMASTER 315/80R22.5」+「156/150L」+ 橙色徽记；**左右两侧文字均不镜像**，随车轮旋转。
- **左右镜像**：`_R` 网格对 X 镜像（外面朝 −X）；`_L` 外面朝 +X。节点原点=轮心，Y/Z 对称（<0.4 mm），绕 X 自转不摆动。
- 单胎（steer，宽 0.33 m 含轮毂）3,914 tris；双胎（drive/trailer，宽 0.59 m）5,514 tris。
- 共享：`WHEEL_drive_L1/L2` 共用 `mesh_drive_L`、`WHEEL_drive_R1/R2` 共用 `mesh_drive_R`；`WHEEL_trailer_L1/L2/L3` 共用 `mesh_trailer_L`、`_R` 同理；导出的 GLB 只有 6 个唯一车轮网格（见 verify 输出）。

### 4.4 贴图与材质要点

- 21 张自建贴图全部 Pillow/numpy 程序化绘制（`generate_textures.py`）：侧板涂装、门贴、徽标、前后牌照、冷机前脸/侧标、尾门品牌、轮辋面、胎侧字、轮毂盖、DIESEL 标、反光带、挡泥帘、冲孔、格栅网格、拉丝（备用）+ 4 张 CC0 衍生（拉丝、橡胶、沥青×2）。
- 车漆：`M_PaintSeaBlue`（`#0E3D68`，metallic 0.62 / rough 0.285，**clearcoat 1.0 / 0.045**）、`M_PaintDeep`、`M_Cream`、`M_Orange`；glTF 以 `KHR_materials_clearcoat` 导出，Three.js/UE 均可还原清漆高光。
- 发光：`M_DRLEmit` 3.8、`M_HeadEmit` 3.0、`M_RedEmit` 2.3、`M_AmberEmit` 2.1、`M_WhiteEmit` 1.8（`KHR_materials_emissive_strength`）；在 AgX 下不溢出为白块。
- alpha：7 个贴花材质为 **MASK**（cutoff 0.35；Blender 导出为 BLEND 后由 build 脚本回写 GLB JSON 为 MASK）；`M_Lens` 为大灯透明罩 **BLEND**（alpha 0.16）。
- 只使用 Principled BSDF 的标准输入（Base Color 贴图 / Metallic / Roughness / Coat / Emission / Alpha），无复杂节点；导出后无材质丢失（39/31 材质槽，全部被节点使用）。
- 无损/贴图格式：JPEG（涂装/大图，q≈90–92，4:4:4）+ PNG（带 alpha 的贴花/牌照/细字）。`livery_side` 4096×880 保证 ~310 px/m，实拍级清晰度。

---

## 5. 模块化套件（UE5 / 套件化拼装）——回应 lead 的方向更新

资产按「**可复用部件优先**」组织：每个部件是独立命名的 GLB 节点（同根、世界变换恒等，轴心即车体原点；`WHEEL_*` 轴心=轮心），材质槽用语义化稳定命名，同类部件材质共享（同名材质在 GLB 中合并定义）。机器可读清单：`public/models/truck/exterior/kit_index.json`（47 条，含 `kit_group / category / reusable / pivot_gltf / origin / tris / materials / bbox / size`）。

### 5.1 套件分类（47 部件；45 个可复用，2 个整车专属壳体）

| 类别 | 数量 | 部件（节点名） | 复用说明 |
|---|---:|---|---|
| **Wheel_Kit** 车轮 | 12 | `WHEEL_steer_L/R`、`WHEEL_drive_L1/R1/L2/R2`、`WHEEL_trailer_L1..R3` | 6 个唯一网格（steer L/R、drive L/R、trailer L/R）；可整组或单个替换成其他 22.5″ 轮；原点在轮心、轴 X |
| **Chassis** 底盘/行走 | 10 | `tractor_chassis`、`tractor_fifth_wheel`、`tractor_fuel_tank_L`、`tractor_side_gear_R`、`tractor_fenders`、`trailer_undercarriage`、`trailer_landing_gear`、`trailer_side_guards`、`trailer_toolbox`、`trailer_reefer_tank`、`trailer_rear_underrun`*（*类目 chassis） | 油箱/电瓶箱/尿素箱/气瓶/鞍座/支腿/侧防护/工具箱/冷机油箱/备胎均可单独替换或隐藏 |
| **Front** 前脸 | 2 | `tractor_front_grille`、`tractor_front_bumper` | 格栅总成、保险杠总成可换款（同轴心对齐前脸 y=−3.66 平面） |
| **Light** 灯组 | 3 | `tractor_headlights`、`tractor_rear_lights`、`trailer_rear_lights` | 大灯总成（含雾灯）、牵引车尾灯、挂车尾灯+牌照灯 |
| **Door** 后门 | 2 | `trailer_rear_door_L`、`trailer_rear_door_R` | 门板+压筋+3 铰链+2 锁杆+把手+反光片一体；铰链轴 x=±1.185，y≈12.31，可绕铰链开合（见 §5.3） |
| **Body** 壳体 | 4 | `tractor_cab`（含顶导流罩/风挡/门壳）、`tractor_cab_trim`、`trailer_body`（箱体+包边+角件）、`trailer_rear_frame` | 2 个专属壳体不可跨车复用，其余为通用件；门/窗/雨刮/后壁附件在 trim |
| **Decal** 涂装/标牌 | 5 | `tractor_cab_decals`、`tractor_plates`、`trailer_livery_L`、`trailer_livery_R`、`trailer_rear_brand` | 纯四边形贴花面（2–4 tris），换品牌/车号只需替换贴图/材质实例；可独立开关 |
| **Fender** 挡泥板 | 2 | `tractor_fenders`、`trailer_fenders` | 牵引车双轴串联 / 挂车三轴；含挡泥帘与反光条 |
| **Mirror** 后视镜 | 1 | `tractor_mirrors`（L/R 成对总成） | 含主镜/广角/前下视镜 + 镜臂 + 安装座 |
| **Roof** 车顶附件 | 1 | `tractor_roof_equipment` | 遮阳板、示廓灯、气喇叭、警示灯、天线、顶饰线、后顶导流翼 |
| **Exhaust / Intake** | 2 | `tractor_exhaust_stack_R`、`tractor_air_intake_L` | 镀铬立管 + 隔热罩/蘑菇头，左右对称套件，可换单边/隐藏（欧系隐藏排气方案） |
| **Reefer** 冷机 | 1 | `trailer_reefer_unit` | 整机总成（壳 + 前脸 + 侧百叶 + 侧标 + 雨檐 + 托架），可替换为其他冷机面板贴图 |
| **Spare** 备胎 | 1 | `trailer_spare_wheel` | 水平吊挂备胎 + 托架（复用单轮网格） |

\* `trailer_rear_underrun` 计入 chassis 类；`trailer_rear_lights` 含牌照（`M_PlateTrailer`）。完整组名见 `kit_index.json`。

### 5.2 UE5 导入 / 拼装建议

1. **导入**：两车各自作为独立资产导入（Interchange 读 GLB，或 lead 转 FBX/GLB→Interchange）。单位米；若转 FBX 注意 `+Y Up` / `-Z Forward` 或直接以 GLB 导入后核对车头朝向（glTF +Z → UE 前向，+X → 驾驶侧；如整体反向 Yaw 180° 即可）。
2. **层级**：`tractor` / `trailer` 根 → 子级全部为独立 Static Mesh（SP 的 glTF 导入或转 FBX 后可为独立 actor / 同一 Actor 的多个 StaticMeshComponent）。`WHEEL_*` 单独抽出挂到车体 Blueprint 的 Wheel 组件（物理/动画）下，pivot 已在轮心：前桥 `WHEEL_steer_*` 绕 X 转向（±35°）+ 滚动；后桥/挂车只滚动。**不要对 WHEEL 应用额外缩放**（半径 0.52/0.50，双胎宽 0.593 m）。
3. **合体**：挂车根相对牵引车根位移 `(0, +136 cm, −105 cm)`（glTF 坐标，转 UE 后按轴映射换算），旋转 0；鞍座顶 y≈135 cm。游戏里按牵引销做拖车铰接，挂车根即旋转轴心。
4. **材质**：GLB 带内嵌贴图与 PBR 因子；导入 UE 后建议：
   - 车漆 `M_PaintSeaBlue` / `M_PaintDeep` / `M_Cream` / `M_Orange` → UE **Clear Coat** 着色模型（clearcoat 1.0 / roughness 0.045；Metallic 0.62/0.58）；
   - 7 个 alpha 贴花（`M_CabDecal`、`M_Badge`、`M_DieselLabel`、`M_HubCap`、`M_TireDecal`、`M_RearBrand`、`M_ReeferSide`）→ **Masked**（Opacity Mask Clip 0.35）；`M_Lens` → Translucent；
   - 发光材质 `M_DRLEmit / M_HeadEmit / M_RedEmit / M_AmberEmit / M_WhiteEmit` → Emissive（按 HDR 强度或换算到 UE 的 0–1 + Bloom 补偿）；
   - 金属 `M_Chrome / M_Stainless / M_Aluminum / M_Brushed / M_RimFace / M_CastSteel` → 高金属度 PBR；`M_Brushed` 的 1K 拉丝贴图可换成 UE 工程内统一铝材。
   - 若统一改用项目材质库：按 `kit_index.json` 的 `materials` 字段批量重映射即可（共 39+31 槽 / 去重后约 41 个材质名，均语义化）。
5. **性能**：整备 69k / 64k tris；单轮 3.9k/5.5k tris。UE 中可用 **Nanite** 打开所有实体壳体/保险杠/挡泥板/轮辋，但把 9 个薄贴花面（`*_decals`、`*_livery_L/R`、`trailer_rear_brand`、`trailer_reefer_unit` 内贴花除外）与 `M_Lens` 相关小面保留为普通 Static Mesh / Masked 平面，避免 Nanite 对 thin-plane 透明面的开销与排序问题；车轮建议做 **Instanced Static Mesh**（同网格 3×/2× 复用）。阴影：贴花面可关 Cast Shadow。
6. **碰撞建议**（未导出简化碰撞）：牵引车 = cab 盒 2.45×3.2×3.0 + 车架/油箱盒（长约 6.8 m，宽 2.5 m，高 4.0 m）+ 前轮胶囊；挂车 = 箱体盒 2.52×2.8×13.2 + 三轴轮位；鞍座拖车用挂车根 transform 做 kinematic 铰接。备选 Convex Hull 逐部件。
7. **LOD 建议**：LOD0 = 现网格；LOD1 可合并 `tractor_cab_trim / roof_equipment / mirrors` 并降到 50%（~35k）；LOD2 用低模轮（可用 `M_RimFace` 平面 + 12 边圆柱，~1.5k）；LOD3 用 2 个方块 + 4 轮 billboard。挡泥帘/雨刮/天线可优先剔除。
8. **Neon/扩展**：尾门 `trailer_rear_door_L/R` 可绕铰链轴开合（轴：x=±1.185，y≈12.31 局部 Blender；glTF 对应 (±1.185, z≈12.31, y≈2.70…1.3) 请以节点 pivot 为准）；门打开后可复用 `trailer_rear_frame` 内部空腔（目前箱体为完整封闭壳，后门打开看到的是箱体内壁面，未做保温内衬/货舱细节——若需要可后续加内衬）。

### 5.3 已知边界（套件视角）

- 牵引车车门/侧窗与驾驶室是一体放样壳（门缝/把手是 trim 几何），**未拆成独立可开合车门**；如需开门动画，可后续把门区面拆出或加内门框（当前版本以「外观套件」为目标）。
- 车顶导流罩与驾驶室一体（`tractor_cab` 的高顶段），不可单独拆换；`tractor_cab_trim` 的风挡玻璃/雨刮/导流翼可独立隐藏。
- 挂车尾门可分离（见上）；侧板涂装是独立面，箱体本身可复用做其他涂装（换 `trailer_livery_*` 贴图即可）。
- 备胎目前是挂车自带（`trailer_spare_wheel`），牵引车未装备胎（车架空间被鞍座/油箱/气瓶占用，实车常见挂车携带）。

---

## 6. 迭代记录（先粗后细、至少两轮目检）

| 轮次 | 改动 | 目检结论 / 修正 |
|---|---|---|
| 贴图 v1 | 侧板涂装、门贴、徽标、牌照、冷机、轮辋、胎侧、DIESEL、挡泥帘等首版 | 目检发现多处文字出框/重叠（长字串与徽标、℃ 缺字、RIM 文字倒置）→ 引入 `fit_font` / `draw_right_items` 动态排版、CJK 字体单独渲染 ℃、重排冷机上下栏 |
| 建模 v1（首轮快速预览） | 首版全部几何 + 首版渐变天空+Sun | 目检：① `root.hide_render` 对 Empty 不隐藏子物体 → 单车站姿混入挂车（改为逐子物体 hide_render）；② 环境太暗、天空全黑；③ 车头盖板呈浅灰（漆 metallic 过高 + 冷fill）→ 漆 metallic 0.72→0.62、fill 降；④ 后视镜/灯罩乳白（M_Lens 白色 alpha 0.22）→ 改深色 0.16；⑤ 尾灯发白（emission 4.2 过曝）→ 降到 2.3 并加深红/琥珀色；⑥ 车顶间隙灯偏大、热盾过亮、导流翼悬空 → 缩小/压暗/改位。 |
| 建模 v2（CC0 + HDRI） | 接入 **ambientCG Metal009 / Rubber004 / Asphalt033** 与 **Poly Haven belfast_sunset_puresky**；胎体加 UV 贴图；地面改沥青贴图材质；HDRI 试 3 个候选/多角度 | 目检：落日 HDRI `belfast_sunset_puresky` + `world_rot` 3.14（truck）与 1.57（trailer）最佳；`qwantani_dusk_2` 偏灰不用；地面贴图 + bump 明显提升质感；`AgX - Medium High Contrast` 生效（对比度提升）。 |
| 建模 v3（细节与构图） | 驾驶室后壁从光板改为：蓝漆 + 机舱检修盖 + 百叶 + 后窗 + 工作灯；加雨刮 + 前风挡下沿盖板；前灯内框改深钢色；加大驾驶室下沿 undercut 让油箱/电瓶箱露出；油箱下移/加长/加 DIESEL 曲面贴标；修正气旋转弯管穿油箱；挂车侧下边梁加反光带；尾门拆 L/R、防钻栏独立；挂车涂装镜头/合体/后视镜头逐轮调焦与 HDRI 朝向 | 目检：`tractor_preview` 前脸、侧贴、轮组、进气/排气、油箱/踏步均清晰可读；`trailer_preview` 落日云霞 + 大字涂装 + 尾门完整入画；`truck_preview` 全车入画且留白舒适；`truck_rear_preview` 接近游戏追车视角，尾门锁杆/尾牌/反光条可读；`tractor_front_preview` 格栅/徽标/大灯/牌照可读；`trailer_front_preview` 冷机双风扇/面板可读。 |
| 最终 | 1440×900：56 spp ×3 主图 + 44 spp ×6 加映；`verify_glb.py` 89 项全过 | 完成交付，等待 lead 集成反馈后可继续迭代（见 §8）。 |

---

## 7. 验证结果（回读 GLB，节选；完整见 `glb_report.json`）

- tractor：25 节点（24 mesh 节点 + root）、22 唯一网格、69,342 tris、39 材质、13 图；bounds `[-1.6175, -0.001, -3.357] … [1.6175, 4.860, 3.799]`；42/42 检查通过。
- trailer：24 节点、19 唯一网格、63,744 tris、31 材质、12 图；bounds `[-1.4675, -1.361, -12.416] … [1.4675, 2.940, 1.454]`；47/47 检查通过。
- 车轮 origin / 局部包围盒：
  - steer：origin (±1.09, 0.52, 1.80)；local y [−0.524, +0.524]；local x L [−0.154, +0.173] / R [−0.173, +0.154]。
  - drive：origin (±1.07, 0.52, −1.00 / −2.10)；local y [−0.524, +0.524]；local x L [−0.293, +0.300] / R 镜像；宽 0.593。
  - trailer：origin (±1.08, −0.86, −8.95 / −10.05 / −11.15)；local y [−0.504, +0.504]；local x L [−0.293, +0.300]；宽 0.593。
- 无 cameras / lights / animations / skins；所有贴图 `bufferView` 内嵌（无 `uri`）；扩展仅 clearcoat + emissive_strength。
- 说明：`trailer` 的 y min = −1.361（轮辋/胎纹在局部 −1.36 基准上 -1 mm）；tractor y min = −0.001。都在毫米级误差内。

---

## 8. 已知问题 / 限制 & 后续可选迭代

1. **无 LOD / 无碰撞体 / 无骨骼**：当前为高模外观套件（69k/64k tris），适合 Nanite 或直接使用；LOD 与简化碰撞建议见 §5.2。如项目需要，可再产出 `_LOD1` 套件与凸包碰撞。
2. **牵引车车门不可开合**（与壳一体，见 §5.3）；挂车尾门可分离（铰链轴已备）。
3. **车窗不透明**：`M_Glass` 为不透明深色高光玻璃；未做座舱内饰（`cab_interior.glb` 由另一位 agent 负责，未触碰）。若需要透明玻璃/内饰可见，可将 `M_Glass` 改为 alpha blend 并调低 alpha（当前为了性能/GLB 兼容采用不透明反射玻璃）。
4. **无污渍/做旧**：当前为「交付前精洗」状态，漆面/铝件干净；如需长途运营感可叠加贴花污渍层（不影响几何）。
5. **文字/轮辋等少量细节在极近景仍可见平面贴花感**（如胎侧字标为 alpha 贴花面、DIESEL 为曲面分段贴片）；正常游戏镜头（≥1.5 m）不可察。
6. **`M_Lens` 透明罩**：Three.js 端是 alpha BLEND，若用 UE 建议 Translucent；极少数渲染器可能对透明罩排序有偏差，可直接改用不透明高光镜片材质（改 `M_Lens` alpha=1）。
7. **挂车内部为空壳**；后门打开后无保温内衬/货舱细节（当前未做开合动画）。前壁冷机处为实心壳+冷机罩。
8. **备胎只在挂车底部**；牵引车未装备胎（见 §5.3）。
9. **CC0 素材依赖**：`generate_textures.py` 重新生成 `brushed_cc0 / rubber_cc0 / asphalt_cc0` 需要 `tex_cc0/` 原始文件（已随项目保留）；若缺失则脚本会警告并保留旧 `tex/` 文件（GLB 不受影响）。GLB 本身自包含，不依赖外部路径。
10. 预览用 HDRI/地面/道路标线/灯光仅用于渲染展示，不随 GLB 交付；正式场景请在引擎内使用项目自己的天空/雾/地面与 IBL。

**后续若继续迭代（优先级）**：A. 按 lead 集成反馈调两车合体接缝/鞍座高度（目前 16 mm 间隙、视觉无穿帮）与转向角极限；B. 驾驶室内部/玻璃透明（与内饰 agent 对齐）；C. LOD/碰撞；D. 品牌换色/换涂装（改 `M_PaintSeaBlue` 与 `livery_side` 即可）；E. 增加后门开合/支腿升降的简单 RIG。

---

## 9. 联系 / 验收要点

- 交付给 lead 的集成要点：轮心表、合体偏移 `(0, 1.36, −1.05)`、WHEEL 节点“root 直接子级 + 原点在轮心 + 无旋转/缩放”约定均已满足；GLB 可被 Three.js GLTFLoader / UE Interchange 直接读取；无外部贴图依赖。
- 若不使用 GLB 而转 FBX：建议以 Blender 导入 GLB 再 FBX 导出（Apply transforms；保持每轮 `WHEEL_*` 为独立 object、pivot=轮心；两车根用 empty 保留原点）；或直接用 UE Interchange glTF 管线。
- 相关文档：`public/models/truck/exterior/MANIFEST.md`（交付清单/尺寸/轮心/贴图/材质/校验）· `public/models/truck/exterior/kit_index.json`（套件表）· `tools/blender/truck-exterior/tex_cc0/SOURCES.md`（CC0 来源/许可/下载复现）· `glb_report.json`（逐项校验数据）。
