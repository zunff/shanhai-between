# 回民街 / 钟鼓楼夜市（Muslim Quarter Night Market）复刻规划
- 真实对象：西安莲湖区北院门—北广济街一带的回坊美食街，钟鼓楼后约 100 m 的夜间步行街；青石板路两侧密布清真小吃店、红灯笼、金/红底中文招牌与摊位，是西安最有烟火气的夜市地标。
- 参考图：`xa_muslim_street_ref.jpg`（摊位近景：暖光灯泡、成串干辣椒、蒸汽）；`_ref_1.jpg`（烤肉摊：红灯笼、蓝底黄字招牌）；`_ref_night_market.jpg`（夜市街口：成排中文店招、红灯笼、人流）。
- 真实尺寸：步行街宽约 8–10 m，两侧 1–3 层铺面，长约 500 m；复刻取约 110 m 街段。
- 复刻目标 bbox：约 110 m（东西街长）× 26 m（含两侧铺面进深/牌坊）× 约 13 m 高。
- 关键识别特征（验收逐条对）：
  ① 约 100 m 长的青石板步行街，两侧连续 1–3 层中式铺面（灰砖/灰泥/木门窗）；
  ② 金/红/黑底中文店招密集：回民街、羊肉泡馍、肉夹馍、凉皮、甑糕、biangbiang面、烤肉、酸梅汤、泡馍、腊牛肉、柿子饼、镜糕 等（图集生成，暖光自发光）；
  ③ 街口牌坊（回民街）+ 成串红灯笼/暖黄灯泡灯串横跨街道；
  ④ 夜市摊位：木棚/推车+木桶/木箱/陶壶/老炉/蒸笼/熏鱼/辣椒串等真实扫描道具；
  ⑤ 夜间暖光氛围：招牌 LED 发光、灯笼红、灯泡暖黄、蒸汽（预览用雾效/体积感）、暗蓝夜空。
- 结构拆分 & 素材映射：
  | 部件 | 扫描件/CC0/套件 | 来源 | 处理 |
  |---|---|---|---|
  | 两侧铺面 | `public/models/scanned/S1_OldPlasterHouse/S2_OldShopfront/S3_NarrowTownhouse`（Megascans 扫描件）+ mint `asian-shophouse-row`、`chinese-restaurant`、`ancient-chinese-house`、`chinese-courtyard-house` | 扫描件 / mint CC0 | 沿街两侧错落排布、局部镜像/缩放 |
  | 街口牌坊 | `paifang_xian.glb`（mint `chinese-paifang-archway` 重着色） | mint CC0 | 放大至约 11 m 跨街 |
  | 店招图集 | Pillow 生成 2048×1024 招牌图集（10–12 块不同底色/字体）贴于门楣发光板 | 自生成（允许） | 自发光 2–3，暖光 |
  | 灯笼/灯串 | `ARCH_Lantern_Red`、`P_DecoLantern`、自发光灯泡串 | 旧套件/扫描件 + 程序化 | 沿街悬挂，暖光自发光 |
  | 摊位道具 | 扫描 `P_Barrel/P_Crate/P_ClayPitcher/P_Stove/P_SmokedFish/P_RopeCoil/P_DecoLantern`、mint `wooden-market-stall`、`street-food-kiosk` | 扫描件 / mint CC0 | 街两侧与路中摊位 |
  | 地面 | Poly Haven `brick_pavement_02` 青石板 + 路缘石 | Poly Haven CC0 | 真实 PBR |
- 程序化部分声明：地面/路缘/灯串/招牌图集/摊位木架/蒸汽（预览）等允许；主要建筑体量与道具全部为扫描件/CC0 实模。
- 朝向/原点/尺度：街沿 X 向展开，主入口/牌坊在 −Y 侧正对观众，底 z=0，X/Y 居中；米制。
- 贴图/体积预算：≤1024²，≤80 MB，tris ≤400 k（控制 S1–S3 重复与减面）。
- 夜景设计：整条街设 10+ 盏暖色点光/聚光模拟店铺灯与灯串；招牌与灯笼自发光；夜雾/蒸汽用体积散射或半透明面片（预览）。
- 风险/替代方案：S1–S3 单件 20 MB 较重→每件只用 1 次并降采样；店面不够→mint 楼补位；tris 过高→重复的 mint 件保留、扫描件限 1–2 件。

## 落地修正（第 1 轮交付）
- 街沿 **Y 向**（入口牌坊在 −Y 正面、朝 +Y 纵深 100 m），总 bbox 36×112×12.28 m；x=±8 m 为铺面立面线（街宽 16 m）；中央石板带+两侧青石铺地。
- S1/S3 原始 56–71 万 tris，未入库；仅 S2_OldShopfront 减面 65 万→3.25 万 tris 收编（入口左侧），其余 10 栋铺面用 mint CC0 asian-shophouse-row / chinese-restaurant 实例。
- 店招：横招 10 款/14 块（signs_h.jpg）+ 竖招 8 款/14 面（signs_v.jpg）+ 牌坊回民街匾 + 街尾回坊照壁；红灯笼 25 只（7 排灯串×3+入口/街尾各 2）+ 暖黄灯泡 4/排；木摊 2 + 扫描炉/木桶/陶壶；石狮 2。
- 输出 1 mesh node / 31 primitives（place_asset 改为模板缓存共享网格）；26 MB、40.9 万 tris；previews front/f34/night、compare（f34+夜景小图）、review PASS。
