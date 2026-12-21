# 地标复刻 SOP 合规审计（lead 维护 · 2026-12-22 02:30 HKT）

> SOP 见 [`docs/LANDMARK_SOP.md`](../LANDMARK_SOP.md) / [`AGENTS.md`](../../AGENTS.md) §1。
> 状态：✅ 完成并核验 ｜ 🟡 进行中 ｜ ❌ 缺失。**6 项全 ✅ 才可进 README「地标复刻：参考图 vs 复刻」并计为交付。**

## 重庆（landmark-chongqing）
| 地标 | ①参考图+来源 | ②③_plan | ④GLB+previews+manifest | ⑤_review PASS | ⑥_compare | 结论 |
|---|---|---|---|---|---|---|
| **cq_hongyadong 洪崖洞** | ✅ 4 张（Pexels/Pixabay，SOURCES 有 URL/许可） | ✅ 详版 | ✅ GLB 27.6MB / bbox 60.2×28.4×38.55m / 422,610 tris / 52 mats；front/f34/night 三预览；manifest+SOURCES | ✅ 2026-12-22 02:25 终轮 PASS（2 轮整改：屋顶角“牛角”、窗过曝、崖壁换花岗岩；见 review） | ✅ 1800×940 左 Pexels 实拍夜景 / 右复刻夜景（`ac7330e`） | **✅ 已交付**（lead 已看图核验并纳入 README） |
| cq_raffles 来福士/朝天门 | ✅ 4 张 | ✅ | 🟡 进行中 | ❌ | ❌ | 🟡 |
| cq_jiefangbei 解放碑/观音桥 | ✅ 4 张 | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cq_liziba 李子坝轻轨穿楼 | ✅ 3 张 | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cq_cablecar_bridge 长江索道/东水门大桥 | ✅ 5 张 | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cq_panlong_interchange 盘龙/黄桷湾立交 | ✅ 4 张 | ✅ | ❌ | ❌ | ❌ | 🟡 |

## 西安（landmark-xian）
| 地标 | ①参考图+来源 | ②③_plan | ④GLB+previews+manifest | ⑤_review PASS | ⑥_compare | 结论 |
|---|---|---|---|---|---|---|
| xa_giant_pagoda 大雁塔 | ✅ 5 张 + SOURCES | ✅（按参考图改素砖叠涩方塔，不用 mint 红木楼阁） | 🟡 GLB 已落盘（约 7.5MB），previews/manifest 待齐 | ❌ | ❌ | 🟡 拼装中 |
| xa_citywall 城墙/永宁门 | ✅ 3 张 + SOURCES（水印缩略图仅轮廓参考） | ✅ | ❌ | ❌ | ❌ | 🟡 |
| xa_bell_drum_tower 钟楼/鼓楼 | ✅ 5 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |
| xa_muslim_street 回民街夜市 | ✅ 3 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |
| xa_terracotta 兵马俑 | ✅ 3 张 + SOURCES | ✅ | ❌（陶俑素材已到 `artifacts/fab_m4/terracotta_warrior_pixol3d.glb` + `chinese_kneeling_archer_qin_raw_scan.glb`） | ❌ | ❌ | 🟡 |

## 成都（landmark-chengdu）
| 地标 | ①参考图+来源 | ②③_plan | ④GLB+previews+manifest | ⑤_review PASS | ⑥_compare | 结论 |
|---|---|---|---|---|---|---|
| cd_kuanzhai 宽窄巷子 | ✅ 3 张 + SOURCES | ✅ | 🟡 GLB 已落盘（约 29.7MB），previews/manifest 待齐 | ❌ | ❌ | 🟡 拼装中 |
| cd_panda 熊猫基地 | ✅ 5 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cd_anlan_bridge 安顺廊桥 | ✅ 3 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cd_jinli 锦里/武侯祠 | ✅ 4 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cd_chunxi 春熙路/太古里 | ✅ 3 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cd_tianfu 天府广场/双子塔 | ✅ 4 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cd_dufu 杜甫草堂/浣花溪 | ✅ 3 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |
| cd_global_center 环球中心 | ✅ 2 张 + SOURCES | ✅ | ❌ | ❌ | ❌ | 🟡 |

## 审计结论（02:30）
- 三家均已补齐 **参考图 + SOURCES + 全部 `_plan.md`**（重庆 6、西安 5、成都 8）；SOP 第 1–3 步全部完成。
- **1/19 件完成全部 6 项并通过 lead 看图核验**：洪崖洞（`ac7330e`，review PASS、compare 已进 README）。
- 进行中：来福士（重庆）、大雁塔/城墙（西安）、宽窄巷子/熊猫基地（成都）；已见 GLB 落盘：`cq_hongyadong`、`xa_giant_pagoda`、`cd_kuanzhai`。
- lead 规则：未出 `_review.md` PASS + `_compare.png` 的一律不写进 README 的地标复刻章节；每件到齐后我逐张看图核验并更新本表。
