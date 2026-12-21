# 地标复刻 SOP 合规审计（lead 维护 · 2026-12-22 04:35 HKT）

> SOP 见 [`docs/LANDMARK_SOP.md`](../LANDMARK_SOP.md) / [`AGENTS.md`](../../AGENTS.md) §1。
> 状态：✅ lead 已看图核验 PASS 并进 README ｜ 🟡 进行中 ｜ ❌ 未过/打回。**lead 看过 compare+review 才计 PASS；agent 自评不算。**

## 重庆（landmark-chongqing）— **6/6 全部 PASS ✅**（commit 链 ac7330e→a6df1e9→75000e3→8386eed→df27c14→78487d0）
| 地标 | 参考图+来源 / plan | GLB（≤1024²、底 z=0、+Y）+ previews | review | compare | lead 结论 |
|---|---|---|---|---|---|
| cq_hongyadong 洪崖洞 | ✅ 4 / ✅ | ✅ 27.58MB / 422,610 tris / 60.2×28.4×38.55m | ✅ PASS（2 轮整改） | ✅ | **✅ PASS 已进 README** |
| cq_raffles 来福士/朝天门 | ✅ 4 / ✅ | ✅ 7.22MB / 133,952 tris / 112×92×222.85m | ✅ 第 1 轮 lead FAIL → 第 2 轮 PASS（暖橙红通体灯/收薄连廊/帆形收分/江面倒影） | ✅ v2 | **✅ PASS 已进 README** |
| cq_jiefangbei 解放碑/观音桥 | ✅ 4 / ✅ | ✅ 11.62MB / 166,003 tris / 98×77×78.3m（碑 28.5m） | ✅ PASS | ✅ | **✅ PASS 已进 README**（备注：周边楼偏简、灯光暖金 vs 参考粉红，可迭代） |
| cq_liziba 李子坝轻轨穿楼 | ✅ 3 / ✅ | ✅ 9.14MB / 160,054 tris / 74×37.6×29.31m | ✅ PASS | ✅ 日景 3/4 | **✅ PASS 已进 README**（备注：正面平视、旧化/低模感可迭代） |
| cq_cablecar_bridge 长江索道/东水门大桥 | ✅ 5 / ✅ | ✅ 2.81MB / 41,504 tris / 188.2×26.5×57.6m | ✅ PASS | ✅ 日景 3/4 | **✅ PASS 已进 README**（备注：轻量，细部有限） |
| cq_panlong_interchange 盘龙/黄桷湾立交 | ✅ 4 / ✅ | ✅ 15.91MB / 334,519 tris / 182×176×32.79m | ✅ PASS | ✅ 日景 3/4 鸟瞰 | **✅ PASS 已进 README**（备注：compare 孤岛无绿化/周边，实机更佳） |

## 西安（landmark-xian）— **3/5 PASS**（大雁塔/城墙/钟鼓楼）；回民街重做中、兵马俑拼装中
| 地标 | 参考图+来源 / plan | GLB + previews | review | compare | lead 结论 |
|---|---|---|---|---|---|
| xa_giant_pagoda 大雁塔 | ✅ 5 / ✅ | ✅ 7.54MB / 65,958 tris / 124×104×65.98m | ✅ 第 1 轮 FAIL（共面黑带/砖缝/夜景）→ 第 2 轮 PASS | ✅ | **✅ PASS 已进 README** |
| xa_citywall 城墙/永宁门 | ✅ 3 / ✅ | ✅ 7.44MB / 92,474 tris / 340×150×35.91m | ✅ PASS | ✅ 修正版（标题不再重叠、换清晰夜拍） | **✅ PASS 已进 README** |
| **xa_bell_drum_tower 钟楼+鼓楼**（+xa_drum_tower） | ✅ 5 / ✅ | ✅ `8df7797`：`xa_bell_drum_tower.glb` 8.7MB（钟楼 36.4m）+ `xa_drum_tower.glb` 9.3MB（鼓楼 36.6m，别名 xa_zhonglou/xa_gulou）+ 3 预览×2 + manifest | ✅ **第 2 轮 PASS**（记第 1 轮 lead FAIL→整改：木构加高 76%/三重灰绿瓦檐/红柱彩画斗拱/平座栏杆/旧砖/夜景+小图） | ✅ 1800×1010 含夜景小图 | **✅ PASS 已进 README**（备注：飞檐起翘/斗拱/瓦面细节仍简化） |
| **xa_huiminjie 回民街夜市** | ✅ 3 / ✅ | 🟡 `2ac9b9d` 初版已出：牌坊+匾+10 CC0 店+扫描 S2+灯笼+招牌，单 mesh 31 prims | ❌ **第 1 轮 lead FAIL**：主 compare 是白天远景模型、前景大片灰白空场、灰底空天、街上无摊无人；参考是暖橙烟火夜市实拍 → 已发整改：主图改**夜景近景**（暖橙灯串/红灯笼/内透招牌/烤串·肉夹馍·泡馍·柿子饼摊车+蒸笼道具+游客食客 15–25 人），牌坊+大金字占前景 1/3，两侧扫描铺面+店招连续，去空场；重渲 compare（左夜市实拍/右夜复刻）+ review 记轮次 | 🟡 重做中 |
| xa_terracotta 兵马俑（临潼） | ✅ 3 / ✅ | ❌ 拼装中（Fab 陶俑主件 + 跪射俑已就绪；world-core 等 `xa_bingmayong.glb` 导走廊） | ❌ | ❌ | 🟡 拼装中 |

## 成都（landmark-chengdu）— **4/8 PASS（第 2 轮 hero 批 `cdba091`），余 4 件第 2 轮收尾中**
> 第 1 轮 `d26e2d0` 全部 lead FAIL（空广场/沙盘/低模/霓虹色/灰底）；第 2 轮换 Poly Haven HDRI+参考构图机位+近景+去灰底+材质桶合并（`cd_merge.py`，13–26 unique mesh）。`cd_anlan_bridge.glb` 0 meshes 根因＝唯一含 `EXT_texture_webp`（extensionsRequired），`cd_optimize.py` 改 JPEG 去扩展后修复（04:18 重出）。
| 地标 | R2 交付 | lead 复审（`cdba091`） |
|---|---|---|
| **cd_kuanzhai 宽窄巷子** | 9.8m 窄巷 30 开间/二层木构檐廊/红柱店招/灯笼串/石板街/树冠/侧溪石桥 | **✅ PASS 已进 README**（备注：侧溪石桥未入此机位、铺面略新） |
| **cd_panda 熊猫基地** | 3 只 hero 木平台+幼儿/成体；60+ 竹丛+密叶簇/叶云树/苔石/倒木/蕨 | **✅ PASS 已进 README**（备注：熊猫偏圆润玩偶感、前景大叶簇略块状可迭代） |
| **cd_jinli 锦里/武侯祠** | 重檐牌坊「锦里/西蜀第一街」大匾+红柱绿瓦+石狮红墙+古街纵深+游客 | **✅ PASS 已进 README**（备注：灯笼偏亮黄、牌坊色较艳） |
| **cd_chunxi 春熙路/太古里** | 去霓虹；IFS 蓝玻璃幕墙塔角+16.5m 爬墙熊猫+裙楼+仰拍蓝天 | **✅ PASS 已进 README**（备注：爬墙熊猫仍有玩偶感、幕墙分格简） |
| cd_tianfu 天府广场/双子塔 | R2 渲：红橙金川剧脸谱/太阳神鸟 LED 幕墙+金冠+喷泉灯海 | 🟡 第 2 轮待复审 |
| cd_dufu 杜甫草堂/浣花溪 | R2 渲：厚旧茅草/木构泥墙/碑亭月洞门/溪水+密植竹柳蕨 | 🟡 第 2 轮待复审 |
| cd_global_center 环球中心 | R2 渲：整面红橙 LED 竖条幕墙+蓝波冠+金字牌（首版过曝降亮中） | 🟡 第 2 轮待复审 |
| cd_anlan_bridge 安顺廊桥 | R2 渲：金瓦重檐三层主楼+暖金三孔+水面金倒影；GLB webp 修复 | 🟡 第 2 轮待复审（world-core 补导 04:18 版） |

## 结论（04:35）
- **13/19 PASS 并进 README**：重庆 6/6 + 西安 大雁塔、城墙、钟楼+鼓楼、+ 成都第 2 轮 4 件（宽窄/熊猫/锦里/春熙，`cdba091`）。**成都余 4 件**（天府/环球/草堂/安澜）第 2 轮渲染收尾待 lead 复审；**西安余 2**：回民街第 1 轮 FAIL → 夜景烟火气重做中、兵马俑拼装中（等 `xa_bingmayong.glb`）。
- 已验证 lead 复核有效两次：来福士夜景重做后 PASS、城墙 compare 布局修正后 PASS。
- 审核要点：轮廓/形制/比例/材质色彩/标志细节/夜景灯光 6 维 + “并排第一眼是否同一对象/同类质感”；compare 图面本身无重叠/水印；**沙盘/低模/霓虹色不符参考一律 FAIL**。
