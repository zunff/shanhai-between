# 地标复刻 SOP 合规审计（lead 维护 · 2026-12-22 03:15 HKT）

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

## 西安（landmark-xian）— **2/5 PASS**（+1 待审）
| 地标 | 参考图+来源 / plan | GLB + previews | review | compare | lead 结论 |
|---|---|---|---|---|---|
| xa_giant_pagoda 大雁塔 | ✅ 5 / ✅ | ✅ 7.54MB / 65,958 tris / 124×104×65.98m | ✅ 第 1 轮 FAIL（共面黑带/砖缝/夜景）→ 第 2 轮 PASS | ✅ | **✅ PASS 已进 README** |
| xa_citywall 城墙/永宁门 | ✅ 3 / ✅ | ✅ 7.44MB / 92,474 tris / 340×150×35.91m | ✅ PASS | ✅ 修正版（标题不再重叠、换清晰夜拍） | **✅ PASS 已进 README** |
| xa_bell_drum_tower 钟楼+鼓楼 | ✅ 5 / ✅ | 🟡 第 1 版 `xa_bell_drum_tower.glb`(6.0MB)/`xa_drum_tower.glb`(6.5MB)/`xa_gulou.glb`/`xa_zhonglou.glb` + previews 已落盘（未提交）；无 review | ❌ 第 1 轮 **lead FAIL**（已发整改：三重檐绿瓦大飞檐/加高木构楼体/去粗红檐边/斗拱彩画平座/基座做旧/补夜景与双图 compare） | 🟡 第 1 版 compare 已看：轮廓/屋顶形制不过 | **❌ FAIL → 重做中**（先 commit WIP refs/plan/工具，再交第 2 轮） |
| xa_muslim_street 回民街夜市 | ✅ 3 / ✅ | ❌ 拼装中 | ❌ | ❌ | 🟡 |
| xa_terracotta 兵马俑（临潼） | ✅ 3 / ✅ | ❌ 拼装中（Fab 陶俑/跪射俑已就绪） | ❌ | ❌ | 🟡 |

## 成都（landmark-chengdu）— **0/8 PASS，第 1 轮全部 FAIL → 第 2 轮重做中**（初版 `d26e2d0`）
| 地标 | 第 1 轮问题（lead 看图） | 第 2 轮要求 |
|---|---|---|
| cd_kuanzhai 宽窄巷子 | 空广场+一排 9m 矮房+红布条，无“窄巷/围合/树荫/木构” | 巷宽 9m、100m 两侧连续 2 层扫描/木构檐廊+店招+灯笼+大树冠+溪石桥；近景沿巷 |
| cd_panda 熊猫基地 | 草坪上 6 只卡通低模熊猫+稀疏亮绿竹+空背景 | 熊猫重涂米白做旧/去卡通感、只 3 只 hero 近景；竹林密度 ×3–4+蕨/灌木/苔石/倒木；镜头 3/4 近景 |
| cd_jinli 锦里/武侯祠 | 空广场散落小祠庙/小吃车 | 放大「锦里」重檐牌坊+金匾+成排红灯笼为主体，两侧古街立面纵深 |
| cd_chunxi 春熙路/太古里 | 粉青霓虹赛博塔+极小熊猫 | 去霓虹；日光/蓝调 IFS 蓝玻璃塔角+16m 爬墙熊猫占画面 1/3+仰拍 |
| cd_tianfu 天府广场/双子塔 | 深蓝空场+白/青灯条细塔+小圆环 | 红橙金川剧脸谱/太阳神鸟 LED 幕墙塔+圆形喷泉/灯海/周边楼群 |
| cd_dufu 杜甫草堂/浣花溪 | 平草坪+3 小茅屋+细竹+空背景 | 厚旧茅草/木构泥墙/灯笼近景+密植柳竹蕨灌木苔石+溪水倒影 |
| cd_global_center 环球中心 | 普通玻璃商场+黄白/粉线，缺红橙 LED 主立面 | 整面红橙发光 LED 竖条幕墙+蓝波浪顶线+大字；更高更宽；正立面略仰 |
| cd_anlan_bridge 安顺廊桥 | 廊屋暗红、瓦顶暗、小亭；参考是整桥金黄瓦顶重檐楼阁+三孔暖金+金色倒影 | 瓦面暖金泛光、中央多层重檐主楼加大、三孔暖金勾边+水面金倒影 |

> 成都第 2 轮要求（已发 landmark-chengdu）：换 HDRI 天空/低机位近景、去灰底空场；逐件重渲 previews→compare→`_review.md` 记「第 1 轮 lead FAIL→整改→第 2 轮」；先交宽窄/熊猫/锦里/春熙，再其余 4 件。**通过前不进 README。** 另：`cd_anlan_bridge.glb` 首导 0 meshes，已要求重导/检查（world-core 报）。

## 结论（03:15）
- **8/19 PASS 并进 README**：重庆 6/6 + 西安 大雁塔、城墙。**成都 8 件全部打回重做（第 1 轮 FAIL）**；西安余 3：**钟鼓楼第 1 轮 lead FAIL → 重做中**（三重檐/木构楼体/彩画斗拱/基座/夜景），回民街/兵马俑拼装中。
- 已验证 lead 复核有效两次：来福士夜景重做后 PASS、城墙 compare 布局修正后 PASS。
- 审核要点：轮廓/形制/比例/材质色彩/标志细节/夜景灯光 6 维 + “并排第一眼是否同一对象/同类质感”；compare 图面本身无重叠/水印；**沙盘/低模/霓虹色不符参考一律 FAIL**。
