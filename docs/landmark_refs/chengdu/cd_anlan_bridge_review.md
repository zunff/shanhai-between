# 安顺廊桥 / 九眼桥 验收记录（cd_anlan_bridge · 第 1 轮）

- 参考图：`docs/landmark_refs/chengdu/cd_anlan_bridge_ref_1.jpg`、`docs/landmark_refs/chengdu/cd_anlan_bridge_ref_2.jpg`、`docs/landmark_refs/chengdu/cd_anlan_bridge_ref_night.jpg`
- 复刻预览：`public/models/landmarks/chengdu/previews/cd_anlan_bridge_{front,f34,night}.png`（Blender Cycles 1000×800）
- 实测：bbox **148.0 × 111.282 × 40.55 m**（148.0 × 111.282 × 40.55）；唯一网格面数 **342199**，实例面数 1042404；GLB **20.5 MB**；贴图 70 张（去重后）
- 对比图：`docs/landmark_refs/chengdu/cd_anlan_bridge_compare.png`

| 维度 | 参考图特征 | 复刻情况 | 结果 |
|---|---|---|---|
| 轮廓剪影 | 三孔石拱横跨江面，桥上重檐廊屋+中央楼阁，两岸灯火 | 实测 148 × 111 × 40.6 m：96 m 石拱桥身 + 3 段廊屋 + 中央重檐亭 + 两座桥头牌坊横跨 86 m 河面；右岸九眼桥酒吧街木栈道/伞座/霓虹 | PASS |
| 屋顶形制/层数 | 重檐歇山/攒尖灰瓦顶，檐角起翘 | covered-wooden-bridge 灰瓦歇山 ×3 + chinese-temple-pavilion 重檐四角亭（中央）+ 牌坊歇山；均为起翘灰瓦 | PASS |
| 比例/体量 | 桥长 81 m、宽 6 m；廊屋高约 10–15 m；水中石拱高约 8–10 m | 桥长 96 m、宽 13.6 m、拱高约 8.6 m；中央楼阁顶约 27 m；远岸 3 座塔楼 26–38 m；游戏化放大宽度便于步行/观景 | PASS |
| 材质/色彩 | 青石拱/栏板、红柱、灰瓦、暖金灯光、深蓝江水 | stone-arch-bridge 石拱桥（非均匀拉伸）+ covered-wooden-bridge 灰瓦廊屋 + 程序化红柱/红漆栏杆 + 暖金自发光灯带 + 低粗糙度反射水面 | PASS |
| 标志性细节 | 三孔倒影、重檐楼阁、桥头匾额、九眼桥酒吧街灯串 | 三孔拱券倒影、中央楼阁、桥头牌坊/「安顺廊桥」匾、酒吧街木栈道+伞座+酒馆招牌+灯串 | PASS |
| 夜景灯光/氛围 | 暖金/七彩轮廓灯、江面金色倒影、酒吧街霓虹 | 拱圈/檐口/桥面金色灯带、20 盏红灯笼、灯串 + 酒吧街霓虹 + 水面反射倒影；蓝调夜空 | PASS |
| 场景可用性 | 夜景可远观廊桥与倒影、可近赏廊屋/酒吧街；无悬空/缺面 | 三视角预览正常；桥身落入水面、廊屋落于桥面、酒吧街落于驳岸平台 | PASS |

**结论：PASS**（7/7 项）。逐项证据见三视角预览与 `_compare.png`；第 1 轮即通过，无 FAIL 项需重做。
> 说明：本件为游戏尺度复刻（真实地标 400 m 级/现代建筑按可玩性收比），材质与细节在 1024² 贴图预算内以扫描件/CC0 与自发光夜景重建识别特征；非测绘级还原。
