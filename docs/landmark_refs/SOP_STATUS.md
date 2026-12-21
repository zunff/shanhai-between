# 地标复刻 SOP 合规审计（lead 维护 · 2026-12-22 02:52 HKT）

> SOP 见 [`docs/LANDMARK_SOP.md`](../LANDMARK_SOP.md) / [`AGENTS.md`](../../AGENTS.md) §1。
> 状态：✅ 完成并通过 lead 看图核验 ｜ 🟡 进行中 ｜ ❌ 缺失/未过。**lead 看过 compare + review 才计 PASS；agent 自评 PASS 不算。**

## 重庆（landmark-chongqing）— 3/6 交付
| 地标 | 参考图+来源 | plan | GLB+previews+manifest | review | compare | lead 结论 |
|---|---|---|---|---|---|---|
| **cq_hongyadong 洪崖洞** | ✅ 4 张 | ✅ | ✅ 27.6MB / 422,610 tris | ✅ PASS（2 轮） | ✅ | **✅ PASS 已进 README**（`ac7330e`） |
| **cq_raffles 来福士/朝天门** | ✅ 4 张 | ✅ | ✅ 7.2MB / 133,952 tris / 112×92×222.9m（v2） | ✅ 第 2 轮 PASS（记 lead FAIL→整改 4 项） | ✅ v2 暖橙红夜景 | **✅ PASS 已进 README**（`75000e3`；第 1 轮 lead FAIL 重做成功） |
| **cq_jiefangbei 解放碑/观音桥** | ✅ 4 张 | ✅ | ✅ 11.6MB / 166,003 tris / 98×77×78.3m（碑 28.3m） | ✅ PASS | ✅ | **✅ PASS 已进 README**（`75000e3`）；备注：周边楼偏简、灯光偏暖金 vs 参考粉红 |
| cq_liziba 李子坝轻轨穿楼 | ✅ 3 张 | ✅ | 🟡 进行中 | ❌ | ❌ | 🟡 |
| cq_cablecar_bridge 长江索道/东水门大桥 | ✅ 5 张 | ✅ | ❌ | ❌ | ❌ | 🟡 排队 |
| cq_panlong_interchange 盘龙/黄桷湾立交 | ✅ 4 张 | ✅ | ❌ | ❌ | ❌ | 🟡 排队 |

## 西安（landmark-xian）— 2/5 交付（城墙待修 compare 图）
| 地标 | 参考图+来源 | plan | GLB+previews+manifest | review | compare | lead 结论 |
|---|---|---|---|---|---|---|
| **xa_giant_pagoda 大雁塔** | ✅ 5 张 + SOURCES | ✅ | ✅ 7.54MB / 65,958 tris / 124×104×65.98m | ✅ 第 2 轮 PASS（第 1 轮 FAIL：共面黑带/砖缝过密/夜景上射不足） | ✅ 1800×1010 | **✅ PASS 已进 README**（`130aaf3`） |
| **xa_citywall 城墙/永宁门** | ✅ 3 张（水印缩略仅轮廓参考） | ✅ | ✅ 7.44MB / 92,474 tris / 340×150×35.91m（300m 城墙+永宁门+瓮城箭楼+护城河） | ✅ PASS | 🟡 **需修**：顶部右侧小字与主标题重叠；重出中 | **✅ 模型/验收 PASS**（`1c5d1e1`）；compare 修好即进 README |
| xa_bell_drum_tower 钟楼/鼓楼 | ✅ 5 张 | ✅ | 🟡 建模中 | ❌ | ❌ | 🟡 |
| xa_muslim_street 回民街夜市 | ✅ 3 张 | ✅ | ❌ | ❌ | ❌ | 🟡 |
| xa_terracotta 兵马俑 | ✅ 3 张 | ✅ | ❌（陶俑/跪射俑 Fab 素材已就绪） | ❌ | ❌ | 🟡 |

## 成都（landmark-chengdu）— GLB 已出 4 件，review/compare 已写、待入库与 lead 审
| 地标 | 参考图+来源 | plan | GLB | review/compare | lead 结论 |
|---|---|---|---|---|---|
| cd_kuanzhai 宽窄巷子 | ✅ 3 张 | ✅ | 🟡 25.5MB（未提交） | 🟡 02:44 起 review/compare 已写、未 commit | 🟡 待审 |
| cd_panda 熊猫基地 | ✅ 5 张 | ✅ | 🟡 22.5MB（未提交） | 🟡 同上 | 🟡 待审 |
| cd_anlan_bridge 安顺廊桥 | ✅ 3 张 | ✅ | 🟡 20.6MB | 🟡 同上 | 🟡 待审 |
| cd_jinli 锦里/武侯祠 | ✅ 4 张 | ✅ | 🟡 26.3MB | 🟡 同上 | 🟡 待审 |
| cd_chunxi 春熙路/太古里 | ✅ 3 张 | ✅ | ❌（review/compare 已写） | 🟡 | 🟡 待审 |
| cd_tianfu 天府广场/双子塔 | ✅ 4 张 | ✅ | ❌（review/compare 已写） | 🟡 | 🟡 待审 |
| cd_dufu 杜甫草堂/浣花溪 | ✅ 3 张 | ✅ | ❌（review/compare 已写） | 🟡 | 🟡 待审 |
| cd_global_center 环球中心 | ✅ 2 张 | ✅ | ❌（review/compare 已写） | 🟡 | 🟡 待审 |

## 审计结论（02:52）
- **4/19 PASS 并进 README**：洪崖洞、来福士（第 1 轮 FAIL→重做→PASS）、解放碑、大雁塔。**城墙**模型/验收 PASS，compare 标题重叠待修后进 README（→ 5/19）。
- **lead 打回重做已见效**：来福士夜景从蓝白冷色改为暖橙红通体发光 + 江面倒影，对比参考色温一致。
- 成都：8 份 review/compare 已生成（02:44–45），GLB 4 件落盘；**尚未 commit**，等 agent 提交后逐张 lead 复审（重点看：宽窄巷子院落/砖瓦/灯笼、熊猫+竹林像不像、廊桥形制；警惕"低模直摆/换皮"）。
- 审核要点（记录在案）：轮廓/形制/比例/材质色彩/标志细节/夜景灯光 6 维 + 与参考并排第一眼是否同一对象；compare 图面本身不得有重叠/遮挡/明显水印。
