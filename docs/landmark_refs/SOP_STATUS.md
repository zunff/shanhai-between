# 地标复刻 SOP 合规审计（lead 维护 · 2026-12-22 02:35 HKT）

> SOP 见 [`docs/LANDMARK_SOP.md`](../LANDMARK_SOP.md) / [`AGENTS.md`](../../AGENTS.md) §1。
> 状态：✅ 完成并通过 lead 看图核验 ｜ 🟡 进行中 ｜ ❌ 缺失/未过。**lead 看过 compare + review 才计 PASS；agent 自评 PASS 不算。**

## 重庆（landmark-chongqing）
| 地标 | ①参考图+来源 | ②③_plan | ④GLB+previews+manifest | ⑤_review | ⑥_compare | lead 结论 |
|---|---|---|---|---|---|---|
| **cq_hongyadong 洪崖洞** | ✅ 4 张 + SOURCES | ✅ | ✅ 27.6MB / 422,610 tris / 52 mats / ≤1024²；3 预览+manifest | ✅ PASS（2 轮整改） | ✅ 1800×940（`ac7330e`） | **✅ PASS 已进 README** |
| **cq_raffles 来福士/朝天门** | ✅ 4 张 + SOURCES | ✅ | ✅ 7.1MB / 132,612 tris / 112×92×222m；3 预览+manifest（`a6df1e9`） | 🟡 agent 自评 PASS | 🟡 已出图 | **❌ FAIL（lead 复审）**：夜景是蓝白冷色塔+白连廊，参考为通体暖橙红/金色灯光——色温/氛围/第一眼识别不符；连廊偏厚方、主塔偏直。已发回重做（暖橙红幕墙自发光+连廊内透+帆形收分），等第 2 轮 |
| cq_jiefangbei 解放碑/观音桥 | ✅ 4 张 | ✅ | ❌ | ❌ | ❌ | 🟡 排队 |
| cq_liziba 李子坝轻轨穿楼 | ✅ 3 张 | ✅ | ❌ | ❌ | ❌ | 🟡 排队 |
| cq_cablecar_bridge 长江索道/东水门大桥 | ✅ 5 张 | ✅ | ❌ | ❌ | ❌ | 🟡 排队 |
| cq_panlong_interchange 盘龙/黄桷湾立交 | ✅ 4 张 | ✅ | ❌ | ❌ | ❌ | 🟡 排队 |

## 西安（landmark-xian）
| 地标 | ①参考图+来源 | ②③_plan | ④GLB+previews+manifest | ⑤_review | ⑥_compare | lead 结论 |
|---|---|---|---|---|---|---|
| **xa_giant_pagoda 大雁塔** | ✅ 21 张 refs 全部入库（`130aaf3`）+ SOURCES | ✅ 5 份 plan 入库 | ✅ 7.54MB / 65,958 tris / 7 层素砖塔 25→12.8m 收分+叠涩+券门+鎏金刹+唐灯广场；3 预览+manifest | ✅ PASS（第 1 轮 FAIL：共面黑带/砖缝过密/夜景上射不足；整改后第 2 轮 PASS） | ✅ 1800×1010，左 Wikimedia/实拍 vs 右复刻 | **✅ 已交付**（lead 复审 PASS，已进 README；备注砖面较真实更干净，待旧化） |
| xa_citywall 城墙/永宁门 | ✅ 入库 | ✅ | 🟡 `xa_citywall.glb` 7.3MB + front/f34 预览落盘（未 commit，night/审查中） | ❌ | ❌ | 🟡 建模中 |
| xa_bell_drum_tower 钟楼/鼓楼 | 🟡 同上 | 🟡 未入库 | ❌ | ❌ | ❌ | 🟡 |
| xa_muslim_street 回民街夜市 | 🟡 同上 | 🟡 未入库 | ❌ | ❌ | ❌ | 🟡 |
| xa_terracotta 兵马俑 | 🟡 同上 | 🟡 未入库 | ❌ | ❌ | ❌ | 🟡 |

## 成都（landmark-chengdu）
| 地标 | ①参考图+来源 | ②③_plan | ④GLB+previews+manifest | ⑤_review | ⑥_compare | lead 结论 |
|---|---|---|---|---|---|---|
| cd_kuanzhai 宽窄巷子 | ✅ 3 张 + SOURCES（`2eb8eca`） | ✅ | 🟡 `cd_kuanzhai.glb` 25.5MB 落盘（`?? public/models/landmarks/chengdu/` 未入库）；previews 未见 | ❌ | ❌ | 🟡 批量出 GLB 中 |
| cd_panda 熊猫基地 | ✅ 5 张 + SOURCES | ✅ | 🟡 `cd_panda.glb` 22.5MB 落盘；previews 未见 | ❌ | ❌ | 🟡 |
| cd_anlan_bridge 安顺廊桥 | ✅ 3 张 + SOURCES | ✅ | 🟡 `cd_anlan_bridge.glb` 20.6MB 落盘；previews 未见 | ❌ | ❌ | 🟡 |
| cd_jinli 锦里/武侯祠 | ✅ 4 张 + SOURCES | ✅ | 🟡 `cd_jinli.glb` 26.3MB 落盘；previews 未见 | ❌ | ❌ | 🟡 |
| cd_chunxi 春熙路/太古里 | ✅ 3 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cd_tianfu 天府广场/双子塔 | ✅ 4 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cd_dufu 杜甫草堂/浣花溪 | ✅ 3 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cd_global_center 环球中心 | ✅ 2 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |

## 审计结论（02:43）
- **2/19 PASS 并进 README**：洪崖洞、大雁塔（`130aaf3`，lead 已看图复审）。**1 件 lead 复审 FAIL 打回重做**：来福士（夜景冷色 vs 参考暖橙红，色温/氛围不过→重做中，文件在改）；其余 0 件 PASS。
- 成都已批量出 4 个 GLB（宽窄/熊猫/廊桥/锦里，未 commit、无 previews/review/compare）——已要求**不能只出 GLB**：逐件补 previews + review（FAIL 重做）+ compare + commit。
- 西安 refs/plan/SOURCES + 大雁塔 GLB 均未入库 → 已催先 commit。
- lead 审核要点（记录在案）： silhouette/屋顶形制/比例/材质色彩/标志细节/夜景灯光 6 维 + “与参考并排第一眼是否同一对象”；目前通病=**夜景色温/灯光层次与参考不符**（洪崖洞通过但偏均匀，来福士 FAIL）。后续城市夜景以参考实拍的色温/灯光为准。
