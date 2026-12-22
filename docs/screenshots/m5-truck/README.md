# M5 车头 / 挂车外观实拍（`-ShanhaiScript=truck`，2026-12-22 14:53–14:54）

> owner：`truck-visual`（task-6）· 1440×900 · High · 重庆（S=1600 解放碑 / S=9200 李子坝坡道）· 12:00 晴
> 来源：`artifacts/ue/ue-truck-*.png`（本目录为归档副本）；日志：`truck-run.log`（ALL PASS）、`truck-import.log`、`truck-build.log`。
> 详细改动/契约/断言见 [`docs/M5_TRUCK_INTEGRATION.md`](../../M5_TRUCK_INTEGRATION.md)；资产来源/许可见 [`public/models/truck/m5/SOURCES.md`](../../../public/models/truck/m5/SOURCES.md)。

| 文件 | 视角/内容 | 关键断言（`truck-run.log`） |
|---|---|---|
| `01-box-3p-close.png` | 第三人称侧后近景（`Close`）：厢式挂车「SH-BOX 01 · 13.6m·32t · BOX EXPRESS 厢式快运」+ Shacman X6000（山海藏蓝） | `box close => PASS`；visible 21/0/0；root−hitchRoad 136.0 cm；tractor exterior 12 组件 / 4 pivot PASS |
| `02-reefer-3p-close.png` | `Close`：冷藏挂车「SH-0427 · 12.4t·−18℃ · COLD CHAIN EXPRESS」+ 冷机/油箱 | `reefer close => PASS`；visible 0/23/0 |
| `03-flatbed-3p-close.png` | `Close`：平板挂车（木地板 + 深蓝钢栏栅 + 前挡板 SHANHAI 字标） | `flatbed close => PASS`；visible 0/0/26 |
| `04-no-trailer-3p-close.png` | `Close`：卸下挂车（`CurrentTrailer=""`） | `no trailer => PASS`；visible 0/0/0 |
| `05-box-3p-chase.png` | **默认第三人称 `Chase`**（左后 3/4：车后 13.5m、左 9.0m、高 8.6m、看前 7m、FOV 88）：车头 + 挂车「SHANHAI 山海物流」+ 前方路 | `box chase (default view) => PASS`；visible 21/0/0 |
| `05b-chase-behind-23m-before.png` | **已废弃对比**：23.5m 正后 Chase 只看到挂车尾（Shacman 3.57m 驾驶室被 4.30m 挂车遮挡） | 保留作选型证据 |
| `06-box-slope-3p-close.png` | `Close`：S=9200 李子坝 ~3.0% 上坡（挂车随路面俯仰，后轮贴地） | `box slope ~3.0% => PASS`；`road-grade trailer pitch … 1.81 deg => PASS` |
| `07-cockpit-first.png` | 第一人称驾驶室回归（S=9200）：自建 `cab_interior` + 实体后视镜（镜中可见箱式挂车）+ 雨刷 | `cockpit regression: interior=1 exteriorHidden=1 mirrorPods=1 trailerVisibleInMirrors=1 => PASS` |
| `08-paint-sh_light.png` | 4 车头涂装 · `sh_light` 山城轻骑 · 海蓝 | `[Truck][Paint] sh_light … PASS` |
| `09-paint-sh_mid.png` | `sh_mid` 秦川中继 · 赤橙 | `[Truck][Paint] sh_mid … PASS` |
| `10-paint-sh_eco.png` | `sh_eco` 雾都电驱 · 青绿 | `[Truck][Paint] sh_eco … PASS` |
| `11-paint-sh_heavy.png` | `sh_heavy` 成渝重卡 · 玄铁 | `[Truck][Paint] sh_heavy … PASS` |

**总断言**：`[Truck][Assert] ALL PASS (failures=0) | trailer roots=3 wheel pivots=18`；`fatal=0`，`otherErrorLines=0`。

**说明**：`truck` 脚本在内存中临时补 reefer/flatbed 挂车与其它车头单位（共享 auto 存档仅含 box + sh_light），auto 脚本退出不落盘，`unreal/Saved` 运行前后已备份/还原。挂车 root 在牵引销：`root − 牵引销处路面 = 136.0 cm`（鞍座高 1.36 m）。第一人称外饰隐藏、内饰/后视镜/雨刷未改。HUD 底部“6×4 牵引车”文案属 UI 侧待改（未动 UI）。
