# 行人模型来源 / Pedestrian Model Sources（`public/models/people/`）

本目录是 M3.2「街景生活」体验升级（任务 task-26，2026-12-21）入库的 **23 个 CC0 写实 PBR 行人 GLB**（23 个模型 / 共摆放 **35 个角色实例 = 40 人**：其中 `family-of-four` 单模型 4 人、`couple-holding-hands` 2 个实例共 4 人、其余 30 个单人实例）。全部来自 **mint.gg** 免费 3D 模型库（模型页标注 **CC0 1.0 Universal**：可商用、可修改、无需署名；本项目仍在此登记出处）。

- 下载页：`https://mint.gg/free-3d-models/<slug>`；下载直链：`https://mint.gg/free-3d-models/download/<slug>.glb`
- 下载日期：**2026-12-21**（`artifacts/dl_ppl.py`，原始研究缓存 `artifacts/ue/asset_research/ppl/` 与预览 `ppl_prev/`、`ppl_sheet.png`，均不入 git）
- 许可：**CC0 1.0 Universal**（见 `docs/ASSET_SOURCES.md` §2d 与 README「许可与来源」）
- 入库：**原始下载未修改**（仅重命名为 `<slug>.glb`；每模型 1.29–2.23 MB，合计 **37,380,592 B ≈ 35.6 MiB**）
- 规格：每模型单 mesh ≈19k tris、单 PBR 材质 + 2048² 内嵌贴图（diffuse/normal/ORM）；glTF Y-up、**脸朝局部 +Z**（Blender 预览相机在 -Y 看到正脸）；导入 UE 后（Interchange）**脸朝局部 +Y**、单位 cm、原点在 bbox 中心、脚底在原点下方 88–96 cm（实测见下表）
- 导入：`unreal/scripts/import_assets.py`（`EXTRA_GLOBS` 增 `("ppl", "people")`；`SHANHAI_IMPORT_ONLY=ppl` / 精确 key 局部导入，清单/inl 合并写入）→ `/Game/Shanhai/ppl/<slug>/`；清单 `imported_assets.json` 新增 23 组（每角色 1 个 StaticMesh + 1 Material + 3 Texture）；`ShanhaiAssets.generated.inl` 合计 223 组 / 1342 静态网格
- 落位：`unreal/Source/Shanhai/ShanhaiCity.cpp` → `FCityGeo::BuildStreetLife()`（`AddPerson(slug, S, lat, groundZ, targetH, faceDS, faceDL)`）；`FCityGeo::AddPerson` 按 `scale = targetH×100 / 实测 RawH(cm)` 等比缩放，`Z = 地面高度(0.17 人行道 / 0.185 广场 / 0.177 中心仓 apron / 1.15 城配月台) + RawDrop×scale` 使脚底恰好贴地；朝向由行进/视线方向 `(dS, dLat)` 计算：`yaw = F.Yaw + atan2(-dLat, dS)`（`+S` → `F.Yaw`；`-S` → `F.Yaw+π`；面向路右侧为 `-lat` 方向等）。`BuildCityDistrict()` 用 `MakeMeshComp("ppl/<slug>", "", StageRoot, Xf, /*bShadow*/true)` 生成并记日志 `City people: spawned=35/35 characters = 40 people` 与逐人 `[CityPpl]` 行。
- 已知取舍：静态网格（无骨骼/步行动画，行走者保持模型自带的迈步/站立姿态）、不可交互、无碰撞；夜间不发光，仅靠环境光/路灯/商铺暖光（夜景截图已核可见）；同款模型在多处复用（不相邻）。详见 README「已知问题」。

## 选用清单（23 个模型 · 摆放实例数 · 目标身高）

| # | slug / `public/models/people/<slug>.glb` | 文件大小 (B) | 实测 RawH / 脚底 Drop (cm) | 游戏内目标身高 (m) | 实例数 | 角色 | 游戏内落位（S=路线里程 m，lat +右/−左，m） |
|---|---|---|---|---|---|---|---|
| 1 | `walking-pedestrian-man` | 1,459,244 | 190.2 / 95.1 | 1.76 | 1 | 米色大衣挎包步行男 | 中心大道右侧人行道 S=73.5（+S 行走，离开镜头） |
| 2 | `walking-pedestrian-woman` | 1,469,000 | 189.8 / 94.7 | 1.65 | 2 | 红大衣步行女 | 滨江步道 S=593.5（+S 散步，近江边小卖亭）；夜街 S=357.2（-S 朝镜头走来，夜景展示） |
| 3 | `man-in-casual-clothes` | 1,556,244 | 190.7 / 95.8 | 1.75 | 3 | 绿 T 恤休闲男 | 中心大道右侧 S=137.0 + 滨江步道 S=605.0（-S）；生鲜摊前 S=829.8 面向货摊 |
| 4 | `woman-in-casual-clothes` | 1,565,460 | 191.1 / 95.7 | 1.62 | 2 | 姜黄毛衣休闲女 | 中心大道右侧 S=185.5（-S，近花箱）；生鲜摊间 S=808.4（+S 走向下一摊） |
| 5 | `chinese-man-in-casual-clothes` | 1,401,500 | 190.4 / 95.8 | 1.74 | 2 | 白衬衫灰外套中国男 | 中心大道左侧 S=163.5（+S）；夜街右侧 S=387.0（-S 下班回家，夜景） |
| 6 | `chinese-woman-in-casual-clothes` | 2,011,964 | 190.0 / 95.1 | 1.63 | 2 | 米白毛衣中国女 | 中心大道左侧 S=176.0（-S）；滨江护栏边 S=611.3 俯看江面 |
| 7 | `korean-man-in-casual-clothes` | 1,309,020 | 191.0 / 95.8 | 1.77 | 2 | 深蓝外套韩国男 | 公交站台 S=298.6（面向车道/来车方向）；江边夜散步 S=651.0（-S） |
| 8 | `korean-woman-in-casual-clothes` | 2,225,812 | 189.2 / 94.2 | 1.64 | 2 | 灰卫衣斜挎包韩国女 | 中心大道右侧 S=138.6（与绿 T 男同行）；滨江生鲜门口 S=904.3（面向店门） |
| 9 | `elderly-asian-man` | 1,766,528 | 190.9 / 95.8 | 1.67 | 1 | 亚裔老爷爷 | 市民广场喷泉后侧 S=228.3 / lat 26.1，望向喷泉 |
| 10 | `elderly-asian-woman` | 2,108,068 | 189.8 / 95.1 | 1.58 | 1 | 亚裔老奶奶 | 公交站台候车 S=291.4，面向马路/公交 |
| 11 | `family-of-four` | 1,836,204 | 190.8 / 95.9 | 1.75 | 1 | 四口之家（父母 + 两孩，单模型 4 人） | 市民广场喷泉外侧 S=233.9 / lat 23.3，朝中心大道方向散步（+S 侧） |
| 12 | `couple-holding-hands` | 1,448,292 | 189.8 / 95.0 | 1.74 | 2 | 牵手情侣（2 人） | 市民广场 S=222.3 / lat 17.75（朝山海中心）；滨江步道 S=577.8 / lat -15.6（+S 向江边散步） |
| 13 | `student-with-backpack` | 1,640,468 | 191.1 / 95.8 | 1.72 | 2 | 背红书包的学生 | 中心大道右侧 S=151.0（+S）；公交站台 S=300.2（面向马路候车） |
| 14 | `tourist-with-camera` | 1,653,600 | 191.1 / 95.1 | 1.74 | 2 | 举相机的游客 | 市民广场 S=236.9 / lat 16.2（面向喷泉拍照）；江边 S=648.0 / lat -16.4（拍江景/对岸，夜景） |
| 15 | `office-worker-character` | 1,379,536 | 190.9 / 95.6 | 1.75 | 1 | 白衬衫上班族 | 山海中心大厦门前 S=266.4，走出大堂朝向路缘 |
| 16 | `female-office-worker` | 1,369,636 | 190.7 / 95.4 | 1.66 | 2 | 浅蓝上衣女白领 | 山海中心门前 S=268.6（+S）；夜街 S=382.4（-S 下班走向镜头，夜景） |
| 17 | `delivery-driver-character` | 1,289,236 | 191.1 / 95.4 | 1.76 | 1 | 抱纸箱的配送员 | 滨江生鲜城配月台 S=877.8 / lat 12.15（月台面 z=1.15），面向冷链接驳车 |
| 18 | `shopkeeper-in-apron` | 1,389,260 | 189.0 / 94.0 | 1.72 | 1 | 围裙摊主 | 滨江生鲜市场 3 号摊棚后 S=820.9 / lat 12.6，面向顾客/马路 |
| 19 | `restaurant-waitress` | 1,371,200 | 190.8 / 95.5 | 1.66 | 1 | 端盘女招待 | 滨江生鲜西侧店前 S=896.4 / lat 11.55，端盘走出店门 |
| 20 | `florist-with-bouquet` | 1,727,452 | 189.8 / 94.6 | 1.65 | 1 | 捧花艺师 | 滨江生鲜西侧橱窗/雨棚前 S=862.9 / lat 12.55，面向街道 |
| 21 | `barista-character` | 1,654,752 | 188.9 / 94.1 | 1.74 | 1 | 端咖啡咖啡师 | 滨江生鲜入口旁 S=902.5 / lat 11.15，端咖啡走向大道 |
| 22 | `cyclist-riding-road-bike` | 1,516,872 | 176.1 / 88.0 | 1.76 | 1 | 骑公路车的人（静态骑姿） | 滨江步道靠江一侧 S=584.0 / lat -18.0，朝 -S 骑行方向（纯静态） |
| 23 | `construction-worker-character` | 2,231,244 | 190.9 / 95.8 | 1.76 | 1 | 橙反光背心 + 黄色安全帽工人 | 山海城中心仓 apron S=29.6 / lat 11.35，面对混凝土防撞墩围出的养护区 |

- **合计**：23 个模型、入库 **%s B（%.1f MiB）**；摆放 **35 个角色实例 = 40 人**（30 单人实例 + `family-of-four`×1=4 人 + `couple-holding-hands`×2=4 人）。
- **场景分布**：中心大道两侧人行道通勤/居民 12 人（含夜街下班 2 人 + 老街道 1 人）；公交站台候车 3 人；市民广场喷泉周边 8 人（四口之家 4 + 情侣 2 + 游客 + 老人）；滨江步道/江边 8 人（情侣 2 + 骑行者 + 红衣女 + 绿 T 男 + 护栏边女 + 夜散步男 + 拍江景游客）；滨江生鲜市场/店前 9 人（摊主、花艺师、女招待、咖啡师 4 店员 + 月台配送员 + 3 顾客）；中心仓养护区施工工人 1 人。
- **验收辅助**：`artifacts/ue/sl-bounds.txt`（UE 导入后实测 bbox：RawH / Drop / 中心偏移）；`artifacts/ue/sl_blender_prep.py`（Blender 量测与道具转换）；全量预览 `artifacts/ue/asset_research/ppl_prev/`（不入 git）。
- **未选用的研究候选（5 个，未入库）**：`realistic-young-asian-man`、`realistic-young-asian-woman`、`asian-boy`、`child-in-yellow-raincoat`、`japanese-woman-in-casual-clothes`（同一批 mint.gg CC0，预览已看；为控制体量与角色重复度本轮未选，`family-of-four` 已覆盖儿童、红衣/驼色大衣由 `walking-pedestrian-woman` / `walking-pedestrian-man` 等替代）。

