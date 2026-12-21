# 地标复刻 SOP 合规审计（lead 维护 · 2026-12-22 05:24 HKT）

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

## 西安（landmark-xian）— **5/5 PASS ✅**（大雁塔/城墙/钟鼓楼/回民街/兵马俑）
| 地标 | 参考图+来源 / plan | GLB + previews | review | compare | lead 结论 |
|---|---|---|---|---|---|
| xa_giant_pagoda 大雁塔 | ✅ 5 / ✅ | ✅ 7.54MB / 65,958 tris / 124×104×65.98m | ✅ 第 1 轮 FAIL（共面黑带/砖缝/夜景）→ 第 2 轮 PASS | ✅ | **✅ PASS 已进 README** |
| xa_citywall 城墙/永宁门 | ✅ 3 / ✅ | ✅ 7.44MB / 92,474 tris / 340×150×35.91m | ✅ PASS | ✅ 修正版（标题不再重叠、换清晰夜拍） | **✅ PASS 已进 README** |
| **xa_bell_drum_tower 钟楼+鼓楼**（+xa_drum_tower） | ✅ 5 / ✅ | ✅ `8df7797`：`xa_bell_drum_tower.glb` 8.7MB（钟楼 36.4m）+ `xa_drum_tower.glb` 9.3MB（鼓楼 36.6m，别名 xa_zhonglou/xa_gulou）+ 3 预览×2 + manifest | ✅ **第 2 轮 PASS**（记第 1 轮 lead FAIL→整改：木构加高 76%/三重灰绿瓦檐/红柱彩画斗拱/平座栏杆/旧砖/夜景+小图） | ✅ 1800×1010 含夜景小图 | **✅ PASS 已进 README**（备注：飞檐起翘/斗拱/瓦面细节仍简化） |
| **xa_huiminjie 回民街夜市** | ✅ 3 / ✅ | ✅ `7c640d4` R2：front-edge 原点 36×98×12.28m，385,282 tris/29.6MB/1 mesh/47 prims/76 贴图；全夜 previews；5 辆小吃摊车（红柳烤肉/肉夹馍/凉皮/甑糕/biangbiang 面+烤串/蒸笼/汤锅/蒸汽/暖灯）+19 mint 食客+27 红灯笼+20 灯泡+43 发光中文招牌+扫描铺面 | ✅ **第 2 轮 PASS**（记第 1 轮 lead FAIL→夜景近景重做：牌坊红底金字大匾+绿瓦红柱+灯串/摊车/食客/回坊照壁纵深，3/4 夜景 inset） | ✅ R2 夜景主图（备注：左下 2 张 Alamy 水印参考待替换 clean 图；前景石阶略空、摊车蒸汽弱、人物低模） | **✅ PASS 已进 README** |
| **xa_terracotta / xa_bingmayong 兵马俑（临潼）** | ✅ 3 / ✅ | ✅ `d985ac4` R2：**51.1MB / 382,591 tris / 1 mesh 25 prims / 21 贴图 / 116×82×18.46m**（front-edge 原点＝前广场前缘）；90×44 钢桁架展厅+广场+62×32m 夯土坑（6 纵 2 横隔梁 7 过洞）+**118 尊陶俑**（前 7×12=84 密阵+后 34；Fab Pixol3d 立俑 1 尊原模 148k tris 主俑 + Fab 跪射俑 2 + 115 mint 粗陶持矛俑）+坑内暖光/夜光 | ✅ **第 2 轮 PASS**（记第 1 轮 lead FAIL：外馆当主图/空坑无军阵/水印参考 → R2：坑收窄+陶俑 52→118 前 7×12 密阵、Fab 立俑/跪射俑前排、坑内低机位主预览+夜景、compare 主=坑内军阵+外馆 inset、clean Wikimedia/Pexels 参考） | ✅ R2 坑内军阵主图 1800×1010 | **✅ PASS 已进 README**（备注：密度仍远低于真实数千、其余陶俑低模重着色、坑底平整灰面、Fab 立俑仅 1 尊完整） |

## 成都（landmark-chengdu）— **8/8 PASS ✅**（第 2 轮 hero 批 `cdba091` + 第 2 批 `d6ff7e8`）
> 第 1 轮 `d26e2d0` 全部 lead FAIL（空广场/沙盘/低模/霓虹色/灰底）；第 2 轮换 Poly Haven HDRI+参考构图机位+近景+去灰底+材质桶合并（`cd_merge.py`，13–26 unique mesh）。`cd_anlan_bridge.glb` 0 meshes 根因＝唯一含 `EXT_texture_webp`（extensionsRequired），`cd_optimize.py` 改 JPEG 去扩展后修复（04:18 重出）。
| 地标 | R2 交付 | lead 复审（`cdba091`） |
|---|---|---|
| **cd_kuanzhai 宽窄巷子** | 9.8m 窄巷 30 开间/二层木构檐廊/红柱店招/灯笼串/石板街/树冠/侧溪石桥 | **✅ PASS 已进 README**（备注：侧溪石桥未入此机位、铺面略新） |
| **cd_panda 熊猫基地** | 3 只 hero 木平台+幼儿/成体；60+ 竹丛+密叶簇/叶云树/苔石/倒木/蕨 | **✅ PASS 已进 README**（备注：熊猫偏圆润玩偶感、前景大叶簇略块状可迭代） |
| **cd_jinli 锦里/武侯祠** | 重檐牌坊「锦里/西蜀第一街」大匾+红柱绿瓦+石狮红墙+古街纵深+游客 | **✅ PASS 已进 README**（备注：灯笼偏亮黄、牌坊色较艳） |
| **cd_chunxi 春熙路/太古里** | 去霓虹；IFS 蓝玻璃幕墙塔角+16.5m 爬墙熊猫+裙楼+仰拍蓝天 | **✅ PASS 已进 README**（备注：爬墙熊猫仍有玩偶感、幕墙分格简） |
| **cd_tianfu 天府广场/双子塔** | `d6ff7e8` R2：170×164×241m；红橙金太阳神鸟/脸谱 LED 双塔+金冠/尖顶+金环/12 文化柱/金红喷泉/外环灯海；夜渲 | **✅ PASS 已进 README**（备注：LED 自绘风格化/亮部偏黄、周边楼群偏稀） |
| **cd_dufu 杜甫草堂/浣花溪** | `d6ff7e8` R2：88×76×14.9m；溪岸水面倒影前景+做旧茅屋/暖窗/灯笼+碑亭/红墙月洞门/竹篱+19 叶云树 30 竹丛蕨石 | **✅ PASS 已进 README**（备注：叶云/蕨程序化低模感、茅屋墙偏新） |
| **cd_global_center 环球中心** | `d6ff7e8` R2：230×207×105m；整面 162×79m 红橙 LED 幕墙（自绘太阳神鸟/脸谱/竖条）+蓝正弦波冠+金匾+暖红金喷泉广场 | **✅ PASS 已进 README**（备注：LED 偏图形/亮、广场与车流偏稀；world 内为 04:17 版[早于 LED 降亮 30s]，差异极小） |
| **cd_anlan_bridge 安顺廊桥** | `d6ff7e8` R2：148×127×48.3m；深琥珀金瓦廊屋×3+三层重檐主楼 4 道金裙檐/金宝顶+三孔暖金水线灯 31+金倒影；webp 扩展修复后成功导入（68m/163s） | **✅ PASS 已进 README**（备注：天色偏亮紫、金裙檐偏板状、水面偏镜面） |

## 结论（05:24）— **19/19 全部 PASS 并进 README ✅**
- **重庆 6/6**（洪崖洞/来福士/解放碑/李子坝/长江索道·东水门大桥/盘龙立交）+ **西安 5/5**（大雁塔、城墙+永宁门、钟楼+鼓楼、回民街 R2 `7c640d4`、兵马俑 R2 `d985ac4`）+ **成都 8/8**（R2 `cdba091` hero4 + `d6ff7e8` 余4：天府/环球/草堂/安澜）；全部由 lead 逐张看 compare 核验，已写入 README 对应章节。
- 复刻自身均 2 轮+：来福士/大雁塔/钟鼓楼/城墙图/成都 8/回民街/兵马俑 首轮或次轮 lead FAIL→整改→PASS；所有局限（风格化 LED/低模重着色陶俑/程序化叶云/金裙檐板状等）已逐件如实记录在 review/SOURCES 与 README 备注。
- 回民街/兵马俑参考图已清掉 Alamy/NatGeo 水印图（换干净 TripAdvisor / Wikimedia / Pexels）；`xa_datangu` 未做不入清单；临潼兵马俑 R2 GLB 需 world-core 重导（R1 GLB 在走廊内，R2 51.1MB/1 mesh 已 push）。
- 下一步（lead/world-core）：走廊扩容后重导 `xa_bingmayong` R2 + 最终 corridor/world 实拍（临潼坑景在 corridor 服务区旁）；本轮结束。
- 已验证 lead 复核有效两次：来福士夜景重做后 PASS、城墙 compare 布局修正后 PASS。
- 审核要点：轮廓/形制/比例/材质色彩/标志细节/夜景灯光 6 维 + “并排第一眼是否同一对象/同类质感”；compare 图面本身无重叠/水印；**沙盘/低模/霓虹色不符参考一律 FAIL**。
