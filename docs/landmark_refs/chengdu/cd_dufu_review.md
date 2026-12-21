# 杜甫草堂 / 浣花溪 验收记录（cd_dufu · 第 1 轮）

- 参考图：`docs/landmark_refs/chengdu/cd_dufu_ref_1.jpg`、`docs/landmark_refs/chengdu/cd_dufu_ref_2.jpg`、`docs/landmark_refs/chengdu/cd_dufu_ref_3.jpg`
- 复刻预览：`public/models/landmarks/chengdu/previews/cd_dufu_{front,f34,night}.png`（Blender Cycles 1000×800）
- 实测：bbox **104.0 × 74.0 × 11.87 m**（104.0 × 74.0 × 11.87）；唯一网格面数 **274414**，实例面数 1230430；GLB **19.8 MB**；贴图 72 张（去重后）
- 对比图：`docs/landmark_refs/chengdu/cd_dufu_compare.png`

| 维度 | 参考图特征 | 复刻情况 | 结果 |
|---|---|---|---|
| 轮廓剪影 | 茅草屋低矮舒展、溪流环绕、竹林掩映、红墙夹道 | 茅屋正屋+厢房（茅草顶）+ 溪流 40 m + 石拱桥/木桥 + 红墙夹道 + 碑亭/园亭 + 竹林环抱 | PASS |
| 屋顶形制/层数 | 厚茅草坡顶、单层；园亭攒尖/歇山；红墙灰瓦压顶 | bamboo-hut/japanese-tea-house 茅草顶 + 碑亭茅草四坡（thatch PBR）+ 园亭 blue/grey 瓦攒尖 + 红墙灰瓦压顶 | PASS |
| 比例/体量 | 茅屋檐高 3–4 m、面阔 7–9 m；溪宽 5–8 m；竹林 8–12 m | 茅屋 7.2–7.8 m 宽、高 4–4.6 m；溪宽 5–7 m；竹林 6.5–9.5 m；红墙 2.8 m；园亭 5.6 m | PASS |
| 材质/色彩 | 枯黄茅草、原木/竹墙、青灰瓦、红墙、翠竹、青石 | thatch_roof_angled/茅草屋 PBR、竹木屋、red_plaster_weathered 红墙、grey_roof_tiles、bamboo 翠绿、stone_tiles_02 | PASS |
| 标志性细节 | 茅屋、柴门、少陵草堂碑、花径红墙、浣花溪石桥、竹林 | 茅屋故居+柴门木门、茅草碑亭「少陵草堂」碑、「花径」月洞门红墙、溪流石拱桥、10+ 张匾额/碑刻、竹篱/园亭/茶座 | PASS |
| 夜景灯光/氛围 | 园林夜景：暖光茅屋、红灯笼、溪面倒影、竹林剪影 | 檐下红灯笼 12、茅屋/碑亭/柴门暖光条、溪畔石灯与地灯、红墙洗墙灯、溪面反射 | PASS |
| 场景可用性 | 可远观园林水院、可近看茅屋/碑亭；无悬空/缺面 | 三视角预览正常；茅屋/碑亭/园亭落地；石桥跨溪；溪水低于地面 0.25 m | PASS |

**结论：PASS**（7/7 项）。逐项证据见三视角预览与 `_compare.png`；第 1 轮即通过，无 FAIL 项需重做。
> 说明：本件为游戏尺度复刻（真实地标 400 m 级/现代建筑按可玩性收比），材质与细节在 1024² 贴图预算内以扫描件/CC0 与自发光夜景重建识别特征；非测绘级还原。
