# 回民街 · 钟鼓楼夜市 · 验收记录（第 1 轮 lead FAIL → 第 2 轮整改 → PASS）
参考图：`xa_muslim_street_ref_night_market.jpg`（TripAdvisor 游客夜拍：回民街夜市街口，成片暖黄/金/红底中文大招牌「永信傳人」「橋梓口賈永信」「陝西官…」「腊牛肉 肉夹馍」「黄桂柿子饼」，人流如织、暖橙灯串、蒸笼/摊位蒸汽）；`xa_muslim_street_ref.jpg`（Alamy KW4EX1：肉夹馍/腊牛肉/柿子饼摊，暖光灯泡、成串干辣椒/柿子、蒸笼/陶罐）；`xa_muslim_street_ref_1.jpg`（Alamy ANGP2J：红柳烤肉摊，炭火烤串、大锅、摊主/食客），两张 Alamy 带水印仅作内部构图参考，不进 README。
复刻预览：`public/models/landmarks/xian/previews/xa_huiminjie_{front,f34,night}.png`（三张**均为夜景**；`night` = 主 hero 近景；别名 `xa_muslim_street_*` 同文件）；对比图：`xa_huiminjie_compare.png`（左 3 参考；右 = `night.png` 夜景主图 + 右下 `f34.png` 夜景 3/4 小图）；别名对比图 `xa_muslim_street_compare.png`。
成品：`xa_huiminjie.glb`（别名 `xa_muslim_street.glb`，字节相同）— bbox **36.0 × 98.0 × 12.281 m**；**385,282 tris**；**29.6 MB**；**1 mesh node / 47 primitives / 76 张 ≤1024² 贴图**；底 z=0；**原点 = 「回民街」牌坊前缘中心（front-edge）**：正面 −Y→glTF +Z/UE +Y（近路侧），街段向 −Y_UE（Blender +Y）纵深 98 m，X 居中。

| 维度 | 参考图特征 | 第 2 轮复刻情况 | 结果 |
|---|---|---|---|
| 轮廓剪影 | 夜市入口近景：「回民街」大匾/重檐牌坊占前景 1/3，两侧密排铺面+大金字招牌，灯串/红灯笼向纵深收束，人流摊位填满街面 | `night.png`/`front.png` 近景：16.5 m 宽重檐牌坊 + 红底金字「回民街」发光大匾占上部 ~1/3，红灯笼×2 挂两侧；门洞内街段直达街尾「回坊」照壁；前景右侧「红柳烤肉」摊车（蒸笼/炭火/暖灯）与石狮；街内 5 辆摊车 + 木摊 + 27 只红灯笼灯串 + 43 面发光招牌；19 位 mint 人物（游客/食客/摊主）分布牌坊前、摊前、街心与深处 | PASS |
| 屋顶形制/层数 | 回坊铺面 1–3 层坡顶/绿瓦小楼；牌坊重檐多楼 | 牌坊 = mint CC0 `chinese-paifang-archway` 重着色（深绿瓦、朱红柱、青绿斗拱、青石须弥座）；两侧 11 栋：1 栋 Megascans 扫描 `S2_OldShopfront`（灰泥坡顶楼）+ 5 栋 mint `asian-shophouse-row` 骑楼 + 5 栋 `chinese-restaurant` 绿瓦重檐楼；街尾砖照壁瓦顶「回坊」 | PASS |
| 比例/体量 | 步行街宽约 8–12 m，两侧 1–3 层；夜市段 80–120 m | 铺面立面线 x=±8 m（街宽 16 m），建筑高 8.5–10.3 m；牌坊 12.0 m 高；街段 −46 m（牌坊）→ +37 m（照壁），总长 98 m；bbox 36×98×12.28 m | PASS |
| 材质/色彩 | 暖橙灯串、红灯笼、红/黑/金底中文招牌；灰砖/灰泥墙；青石路泛暖金光 | Poly Haven `brick_pavement_02` 青石板 + `granite_tile` 中央石板带 + 花岗岩路缘；铺面实模自带 PBR；店招/匾额/灯笼/灯泡/摊车暖灯/蒸汽均为自发光或半透明材质；夜渲整体暖橙—深蓝对比 | PASS |
| 标志性细节（烟火气） | ① 巨型中文店招（回民街/老字号/羊肉泡馍/肉夹馍/凉皮/甑糕/烤肉/酸梅汤/柿子饼/腊牛肉）② 红灯笼+暖黄灯泡成串 ③ 摊车：烤串炭火、蒸笼叠层、大汤锅/茶壶、馍/甑糕、柿子饼 ④ 摊主/食客/游客人群 ⑤ 蒸汽 ⑥ 牌坊/石狮/回坊照壁 | ① 生成图集 `signs_h.jpg`（10 款横招，2.1 自发光）：回民街/老孙家羊肉泡馍/肉夹馍/麻酱凉皮/甑糕/biangbiang面/红柳烤肉/酸梅汤/黄桂柿子饼/腊牛肉；`signs_v.jpg`（8 款竖招）→ 横招 14 + 竖招 14 + 追加第二排竖招 10 + 摊车小横招 5 = **43 面发光招牌**；街尾「回坊」照壁 + 牌坊「回民街」大匾 ② 灯串：5 排×3 只红灯笼 `ARCH_Lantern_Red`（1.48 m）+ 4 只暖黄灯泡/排 + 牌坊 2 + 照壁 2 + 近入口 4 铺×2 只小灯笼 = **27 只红灯笼** + 20 只灯泡 ③ **5 辆小吃摊车**：红柳烤肉（炭槽/烤串 9 串/肉块/暖灯）、肉夹馍（蒸笼叠 3 层/大锅/汤勺/蒸汽）、麻酱凉皮（汤锅/蒸笼/蒸汽）、甑糕（蒸笼/蒸汽）、biangbiang面（蒸笼/烤串/锅）；+ mint 木制小吃摊 1（蒸笼蒸汽）+ 扫描 `P_Stove/P_Barrel/P_ClayPitcher/P_Crate` 5 件 ④ **19 位 mint.gg CC0 人物**（tourist-with-camera/student-with-backpack/elderly-asian-man/chinese-woman-in-casual-clothes/chinese-man-in-casual-clothes/shopkeeper-in-apron/walking-pedestrian-man/walking-pedestrian-woman，每模型减面 19k→~1.6k tris，按 1.58–1.78 m 高放在牌坊前、摊前、街心/街边）⑤ 交叉半透明蒸汽面片（摊车锅/蒸笼/木摊上方 8 处，alpha 0.14）⑥ **2 尊石狮**（花台座）+ 牌坊 2 红灯笼 + 照壁「回坊」大匾与 2 灯笼；街口排水沟/路缘石 | PASS |
| 夜景灯光/氛围 | 街面被店招/灯笼/暖灯照成暖金，红灯笼成串、招牌高亮，背景深蓝夜空；摊前暖光蒸汽、人影攒动 | 三张预览**全部为夜景**：深蓝夜空（0.012,0.022,0.058）；5 排灯串点光（300 W 暖橙）+ 10 盏两侧洗墙 Spot（3000 W）+ 6 处摊车暖光点光 + 牌坊主光/侧光/前景补光（4200/1900/1500 W）+ 环境蓝调补光；店招/匾自发光 2.1、灯笼/灯泡/摊灯自发光；`night.png` 主图：回民街大匾高亮、红柱/绿斗拱/青绿彩画、灯笼暖红、街内招牌与摊位连成暖金走廊、摊车「红柳烤肉」招牌与蒸笼清晰；`front.png` 稍平移；`f34.png` 俯视：绿瓦屋面群 + 灯串 + 摊车 + 人群 + 街尾「回坊」 | PASS |
| 场景可用性 | 可步行穿行夜市、可驾车经过街口、夜间地标 | 街段可穿行（中央 6.4 m 石板带无阻挡，摊车偏置两侧 x≈±4）；牌坊净宽 ~8 m；三视角预览无缺面/黑块；底 z=0、正面（牌坊）朝 −Y→glTF+Z/UE+Y、原点在牌坊前缘；1 mesh node/47 primitives；29.6 MB；385k tris | PASS |

## 迭代记录
### 第 1 轮（`2ac9b9d`）— lead 复审 FAIL
lead 意见：① 主 compare 是白天远景模型（灰白空场、灰天、街上几乎无人无摊），与参考夜市烟火气/色温不符；② 夜间 inset 太小太暗；③ 牌坊后街两侧立面偏稀；④ 参考含 Alamy 水印（仅内部 ok）。另 lead 紧急指出 world-core 实跑中相机落进模型内：原点须改到牌坊前缘（front-edge）。
### 第 2 轮整改（本次）
1. **原点/几何**：改 front-edge origin（牌坊前缘在原点，向 −Y_UE 纵深）；裁掉牌坊前 12 m 空场（ground 112→98 m），bbox 112→**98 m**；`finalize(origin='front')`，`render_previews` 改 bbox 中心相对机位/灯位以适配。
2. **主视觉改夜景近景**：三张预览全部改夜景；主 `night.png` 为牌坊+「回民街」大匾前景 1/3 的近景（相机距牌坊 ~11 m，23 mm），门洞内街道、摊车、灯笼、招牌、人群一路纵深；`front.png` 稍平视；`f34.png` 为俯视 3/4 夜景。compare 主图 = `night.png`，inset = `f34.png`（3/4 夜景）；白天空场/灰天全部弃用。
3. **加烟火气**：新增 5 辆自建小吃摊车（红柳烤肉/肉夹馍/麻酱凉皮/甑糕/biangbiang面：木/铁/金红条纹棚、发光小横招、炭槽烤串、蒸笼叠层、汤锅/勺、暖灯、蒸汽面片）；新增 19 位 mint CC0 人物（减面至 ~1.6k/位）；扫描 P_* 道具减面 12k–25k→1.2–1.7k；灯光重调：初版 R2 渲染过曝（曝光 1.45、灯能过高），逐项降到 0.72 曝光/300–4200 W 并移近机位消除前景黑边；去掉体积雾（全局体积散射导致夜渲 >15 分钟不可接受，改蒸汽面片+点光营造烟火气，如实说明）。
4. **加密立面**：近入口 4 铺加第二排竖招（10 面）+ 铺前小灯笼 8 只；摊车 5 面小横招；牌坊+回坊照壁保持。
5. **参考图**：保留干净 TripAdvisor 夜市街口实拍作主参考；Alamy 2 张带水印仅作内部摊车/烤串/蒸笼细节参考（compare 左下/右下小图），README 展示时请以 TripAdvisor 主图为准（或裁掉下排两张）。
6. **诚实说明**：人物为低模 CC0 人物（19 位、~1.6k tris/位，非照片级人群）；摊车为程序化结构+实模道具/贴图；未做「西蜀第一街」招牌（西蜀属成都，不符合西安；改为「回民街」「回坊」「西安回坊」「老字号」等真实相关匾额）；未使用真实烟雾体积模拟（仅半透明蒸汽面片）。
7. 复检：`night/front/f34` 三图 + compare 已 `read_image` 自检无过曝/黑边/裁切/重叠；GLB 1 mesh node/47 prims/76 imgs/29.6 MB/385,282 tris；bbox 36×98×12.281；manifest 与别名同步。→ **PASS（第 2 轮）**

## 备注 / 素材占比
- 扫描件：Megascans S2_OldShopfront（Decimate 650,941→32,547 tris）+ P_Stove/P_Barrel/P_ClayPitcher/P_Crate（各减面至 1.2–1.7k）。
- CC0 实模：mint `asian-shophouse-row` ×5、`chinese-restaurant` ×5、`chinese-paifang-archway`（重着色 `paifang_xian.glb`）、`wooden-market-stall` ×1；`public/models/people/` 8 个模型 ×19 实例；旧套件 `ARCH_Lantern_Red` ×27、`ARCH_StoneLion` ×2。
- 生成/程序化：`xa_signs_prep.py` 图集（`signs_h.jpg` 10 款、`signs_v.jpg` 8 款）+ `plaque_huiminjie.jpg`；5 辆摊车、灯串吊绳/灯泡、照壁「回坊」、排水沟/路缘/蒸汽面片为程序化结构件；Poly Haven CC0 `brick_pavement_02`/`granite_tile`/`brick_wall_13`/`roof_tiles_14`/`dark_wooden_planks`。
- 面数：mint 建筑/牌坊/人物/摊车约 330k，扫描 S2 32.5k，灯笼 ~45k，其余 ~10k → 385,282 tris。
