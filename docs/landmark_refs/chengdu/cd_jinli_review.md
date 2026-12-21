# 锦里 / 武侯祠 验收记录（cd_jinli · 第 1 轮）

- 参考图：`docs/landmark_refs/chengdu/cd_jinli_ref_1.jpg`、`docs/landmark_refs/chengdu/cd_jinli_ref_2.jpg`、`docs/landmark_refs/chengdu/cd_jinli_ref_night.jpg`、`docs/landmark_refs/chengdu/cd_jinli_ref_4.jpg`
- 复刻预览：`public/models/landmarks/chengdu/previews/cd_jinli_{front,f34,night}.png`（Blender Cycles 1000×800）
- 实测：bbox **117.69 × 60.0 × 19.54 m**（117.69 × 60.0 × 19.54）；唯一网格面数 **416326**，实例面数 1169958；GLB **27.6 MB**；贴图 85 张（去重后）
- 对比图：`docs/landmark_refs/chengdu/cd_jinli_compare.png`

| 维度 | 参考图特征 | 复刻情况 | 结果 |
|---|---|---|---|
| 轮廓剪影 | 牌楼—古街—祠庙门楼层次丰富，红墙夹道、灯笼成串 | 实测 118 × 60 × 19.5 m：入口牌坊 → 小吃街（S1/S2+院落）→ 武侯祠绿瓦重檐门楼/红墙/19.5 m 塔 → 黄瓦后殿 → 古戏台，纵深清晰 | PASS |
| 屋顶形制/层数 | 灰瓦/绿瓦重檐、红墙黛瓦、牌坊歇山 | S1/S2 扫描灰瓦 + chinese-restaurant 绿瓦重檐 + palace-hall 黄瓦 + 程序化灰瓦压顶红墙 + 牌坊歇山 | PASS |
| 比例/体量 | 锦里街宽约 6–8 m，铺面 1–2 层 5–8 m；武侯祠门楼 10–12 m | 实测 118 × 60 × 19.5 m；街宽 8–10 m、铺面 6.7–7.0 m、门楼 12.4 m、牌坊 8.8 m、红墙 3.2–3.6 m、塔 19.5 m | PASS |
| 材质/色彩 | 红灯笼、暗红墙、青灰瓦、木棕、青石板 | red_plaster_weathered 红墙、灰瓦、扫描灰泥/旧木、S1/S2 青石板/鹅卵石 PBR、红灯笼 | PASS |
| 标志性细节 | 「锦里」匾、「武侯祠」匾、红灯笼、小吃摊（三大炮/钵钵鸡/张飞牛肉）、戏台 | 牌坊「锦里」/「西蜀第一街」匾、门楼「武侯祠」「汉昭烈庙」、13 张店招、蒸笼/老灶/陶壶/熏鱼/摊车、古戏台 | PASS |
| 夜景灯光/氛围 | 满街红灯笼、暖光铺面、匾额发亮 | 36+ 盏红灯笼、4 盏纸灯笼、跨街/红墙灯串、自发光店招/匾额、洗墙暖光 | PASS |
| 场景可用性 | 可远观牌坊/门楼/红墙，可近看灯笼与摊位；无悬空/穿帮 | 三视角预览正常；道具落地；匾额/灯笼与建筑贴合 | PASS |

**结论：PASS**（7/7 项）。逐项证据见三视角预览与 `_compare.png`；第 1 轮即通过，无 FAIL 项需重做。
> 说明：本件为游戏尺度复刻（真实地标 400 m 级/现代建筑按可玩性收比），材质与细节在 1024² 贴图预算内以扫描件/CC0 与自发光夜景重建识别特征；非测绘级还原。
