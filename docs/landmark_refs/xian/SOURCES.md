# 西安地标 · 参考图与素材来源清单（landmark-xian）

> 口径：真实城市名 + 真实地标；项目暂不售卖、仅作原型，商业发行前需复核图像/建筑版权。参考图仅用于内部对照与验收，不随游戏资产分发。
> 抓取说明（2026-12-22）：本机直连 `commons.wikimedia.org / upload.wikimedia.org` 超时，Wikimedia Commons 原图通过 `wsrv.nl` 图片代理（`Special:FilePath`）取回；其余参考图来自公开可访问的旅游/新闻/图库页面（Trip.com CDN、Klook、intoTravelChina、TravelChinaGuide、Odynovo、LocationScout、Alamy 预览、TripAdvisor 旅行者照片、National Geographic）。带 Alamy / Dreamstime / iStock 水印的缩略图仅作构图/灯光/招牌参考，不进入成品 GLB。
> 抓取脚本：`tools/blender/landmarks/xa_refs.py`、`xa_refs2.py`；目录 `_refs_catalog*.json` 记录每张图的来源 URL 与字节数。城墙夜景已改用 Pexels 清晰实拍（原两张带水印缩略图已删除）。

## 1. 参考图清单

| 文件 | 地标 | 内容/看点 | 来源 / 作者 / 许可 |
|---|---|---|---|
| `xa_citywall_ref_aerial.jpg` | 西安城墙·永宁门 | 白天航拍：永宁门城楼+箭楼+瓮城院落+护城河+两侧城墙走向 | Klook 活动页配图（Private Day Tour to Daming Palace, Xi'an City Wall, Yongning Gate…）`res.klook.com`；© Klook/原作者，仅参考 |
| `xa_citywall_ref_night.jpg` | 西安城墙·永宁门 | 夜景实拍：金光照亮的城门楼（重檐）、青砖城墙与灯笼、广场铺地 | Pexels 图 #37342000（摄影：biravencrow，Pexels License，免费可商用/可改编）；`https://www.pexels.com/photo/37342000/` |
| `xa_citywall_ref_night2.jpg` | 西安城墙·永宁门 | 夜景近景：青砖券洞拱圈 + 城楼三重檐金红灯光 + 檐下红灯笼（低角度仰拍） | Pexels 图 #39921658（摄影：mochiblink，Pexels License）；`https://www.pexels.com/photo/39921658/` |
| `xa_giant_pagoda_ref.jpg` | 大雁塔 | 白天近景：七层方形砖塔、逐层收分、叠涩砖檐、券门、塔刹；前景树影 | Wikimedia Commons `File:Giant Wild Goose Pagoda.jpg`（作者 Alex Kwok / Citycat，2006，own work；许可见 Commons 文件页）`https://commons.wikimedia.org/wiki/File:Giant_Wild_Goose_Pagoda.jpg` |
| `xa_giant_pagoda_ref_1.jpg` | 大雁塔 | 白天远景（仰拍）：整塔剪影与收分曲线、塔前广场石栏 | Trip.com 用户/官方图 `ak-d.tripcdn.com/images/1mi1512000tcu74goDB26_Q90.jpg`；© Trip.com/原作者，仅参考 |
| `xa_giant_pagoda_ref_2.jpg` | 大雁塔 | 白天侧景：砖塔暖灰黄色调、檐下阴影、每层券门 | Trip.com 图 `ak-d.tripcdn.com/images/1mi6n12000tcu7a378D9F.jpg`；© Trip.com/原作者，仅参考 |
| `xa_giant_pagoda_ref_night.jpg` | 大雁塔 | 蓝调夜景：整塔被暖金色泛光打亮、轮廓剪影 | Wikimedia Commons `File:Dayan "Big Wild Goose" Pagoda (9911446125).jpg`（Flickr 导入；许可见 Commons 文件页） |
| `xa_giant_pagoda_ref_night_fountain.jpg` | 大雁塔 | 夜景竖图：塔身金色泛光 + 北广场音乐喷泉暖光 | Trip.com 图 `ak-d.tripcdn.com/images/1mi5w12000tnd10wuB14D.jpg`；© Trip.com/原作者，仅参考 |
| `xa_bell_drum_tower_ref.jpg` | 钟楼 | 白天正侧面：三重檐（下檐回廊+中檐+歇山主顶）、灰绿琉璃瓦、红柱、金宝顶、灰砖台基与券洞 | intoTravelChina 文章图 `intotravelchina.com/upload/1/article/1769417358970.webp`；© 原作者，仅参考 |
| `xa_bell_drum_tower_ref_1.jpg` | 钟楼 | 白天街景：台基四面券洞、环岛车流、檐下红灯笼与旗 | TravelChinaGuide `travelchinaguide.com/images/xian/bell-tower.jpg`；© TravelChinaGuide，仅参考 |
| `xa_bell_drum_tower_ref_night.jpg` | 钟楼 | 夜景：暖金色泛光、红灯笼、台基轮廓灯带 | Odynovo Tours `media.odynovotours.com/article/78000/bell-tower-at-night_75359.jpg`；© Odynovo，仅参考 |
| `xa_bell_drum_tower_ref_drum.jpg` / `_drum_night.jpg` | 鼓楼 | 夜景：鼓楼（体量更宽、三重檐）金光+红灯笼+台基照明 | LocationScout `images.locationscout.net/2021/04/drum-tower-xian-china-ghvy.jpg`；© LocationScout，仅参考 |
| `xa_muslim_street_ref.jpg` | 回民街 | 夜市摊位近景：暖光灯泡、成串干辣椒/肉串、蒸腾热气、中文店招 | Alamy 预览图 KW4EX1（Vendors at the Muslim Quarter night market, Huimin Street）；© Alamy，**仅内部存档，已从 compare/README 移除**（带水印） |
| `xa_muslim_street_ref_1.jpg` | 回民街 | 夜市烤肉摊：红灯笼、蓝底/黄字招牌、围坐食客 | Alamy 预览图 ANGP2J（Night food market in the Muslim Quarter）；© Alamy，**仅内部存档，已从 compare/README 移除**（带水印） |
| `xa_muslim_street_ref_night_market.jpg` | 回民街 | 夜市街口全景：成排金/红/黑底中文店招、红灯笼、人流 | TripAdvisor 旅行者照片 `dynamic-media-cdn.tripadvisor.com/media/photo-o/19/06/d2/f9/muslim-market.jpg`；© 原作者，仅参考 |
| `xa_terracotta_ref.jpg` | 兵马俑·一号坑 | 白天全景：大跨度钢屋架展厅+采光带、夯土隔梁、成列陶俑方阵 | Wikimedia Commons `File:51714-Terracota-Army.jpg`（Pit 1 全景；许可见 Commons 文件页） |
| `xa_terracotta_ref_2.jpg` | 兵马俑·一号坑 | 俯拍：坑内成排成列的陶俑方阵（密集军阵参考，干净无水印） | Pexels Photo 29767812（“Terracotta Army statues in Xi'an, depicting ancient Chinese warriors…”，Jan Dvorak；https://www.pexels.com/photo/terracotta-army-statues-in-xi-an-china-29767812 ）— Pexels License（免费使用，无需署名；此处署名） |
| `xa_terracotta_ref_3.jpg` | 兵马俑·一号坑 | 近景：坑道内一列列武士俑（发髻/铠甲/面容/土壁），前景—纵深构图参考（干净无水印） | Pexels Photo 28844766（“Terracotta Army Soldiers in Xi'an China”；https://www.pexels.com/photo/terracotta-army-soldiers-in-xi-an-china-28844766 ）— Pexels License |

## 2. 模型 / 贴图素材来源（拼装用）

| 素材 | 位置 | 来源 / 许可 | 用于 |
|---|---|---|---|
| Poly Haven PBR 1k：`brick_wall_13`（灰褐砖）、`brick_pavement_02`（石板路）、`roof_tiles_14`（青瓦）、`granite_tile`、`stone_wall_04`、`dark_wood`、`dark_wooden_planks`、`brown_mud_dry`、`brown_mud_02`、`clay_plaster`、`granite_tile` | `artifacts/m4_pool/ph/`（脚本 `artifacts/m4_pool/dl_polyhaven.py`，原始 1k JPG：Diffuse/nor_gl/Rough/ARM） | Poly Haven，CC0（https://polyhaven.com） | 城墙/砖塔/广场/木构/坑壁的程序化结构体（真实扫描 PBR 贴图，非色块） |
| mint.gg CC0：`chinese-palace-hall`（重檐大殿）→ 重着色 `palace_hall_xian.glb`（黄琉璃瓦→深灰绿琉璃瓦、汉白玉→青灰石） | `artifacts/m4_pool/mint_xian/` → `artifacts/m4_pool/xa_tex/` | mint.gg，CC0（https://mint.gg/free-3d-models/chinese-palace-hall） | 永宁门城楼/箭楼、钟楼/鼓楼木构楼阁、唐街楼阁 |
| mint.gg CC0：`chinese-paifang-archway` → `paifang_xian.glb`（重着色灰绿瓦） | 同上 | mint.gg，CC0 | 回民街牌坊 |
| mint.gg CC0：`terracotta-warrior-statue`、`ancient-chinese-warrior` → 重着色陶土 `terracotta_clay.glb` / `ancient_warrior_clay.glb`；`chinese-emperor`（可选） | 同上 | mint.gg，CC0 | 兵马俑阵列（重着色为灰褐陶土） |
| mint.gg CC0：`red-paper-lantern`、`stone-pagoda-lantern`、`wooden-market-stall`、`street-food-kiosk`、`chinese-temple-pavilion`、`chinese-buddhist-temple`、`ancient-chinese-house`、`chinese-pagoda` 等（下载于 `mint_xian/`） | 同上 | mint.gg，CC0 | 灯笼、石灯、摊位、街景（按需） |
| Fab/Megascans 免费 Standard License：`terracotta_warrior_pixol3d.glb`（lead 新下）、`stone_carved_lion_tingtingyang_glb.zip`（lead 新下） | `artifacts/fab_m4/` | Fab / Quixel Megascans 免费 Standard License | 兵马俑主俑、石狮 |
| 旧自建套件 `ARCH_*`（`ARCH_Pagoda_Finial` 塔刹、`ARCH_Lantern_Red` 红灯笼、`ARCH_LanternPost`、`ARCH_StoneLion`、`ARCH_Railing_Meirenkao`、`ARCH_Steps_Stone`、`ARCH_Bracket_Dougong` 等） | `public/models/architecture/kit/` | 项目自建（Blender 程序化几何+自生成贴图，仓库内） | 塔刹、灯笼、狮、栏杆、斗拱等点缀 |
| 既有扫描件 `S1–S3`、`P_*`（木桶/木箱/陶壶/炉/纸灯/石灯等）、`B1/B2/C1/C2` | `public/models/scanned/` | Megascans 扫描件（见 `public/models/scanned/SOURCES.md`） | 回民街店铺/摊位道具、钟鼓楼/城墙点缀 |
| 既有 mint 写实楼 `asian-shophouse-row`、`chinese-restaurant`、`chinese-courtyard-house` 等 24 件 | `public/models/city_assets/` | mint.gg CC0 | 回民街街屋/唐街 |

> 注：`artifacts/` 不入库；重建脚本依赖上述原始件（Fab/mint/Poly Haven）在本机 `artifacts/` 下的路径，成品 GLB 已内嵌全部贴图，可直接使用。贴图统一 ≤1024²（`tools/blender/scanned/downsample_glb.py` 后处理，JPEG q88）。

> 2026-12-22 R2 更新：回民街 compare 左列改为仅 TripAdvisor 游客夜拍（干净）；兵马俑 compare 左列改为 Wikimedia 51714 全景 + Pexels 29767812 / 28844766 两张干净实拍（Pexels License）。原 NatGeo/Alamy 水印参考图已从仓库删除、不再用于 compare/README。
