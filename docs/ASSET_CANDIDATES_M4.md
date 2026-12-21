# M4 多城市 · 免费素材候选清单（Fab / Megascans / mint.gg / Poly Haven）

> 调研：**m4-scout**，2026-12-22 01:36–02:05 HKT（~25 分钟时间盒）。范围：重庆 / 西安 / 成都的**地标** + **街区通用件**。
> 原则：**只列免费**；付费件不列。所有 Fab 条目已在搜索 API 中核对 `isFree=true` 或 `startingPrice.price=0`；Megascans 是 **$0（Personal / Professional，Fab Standard License）**，不是付费包。
> 交付物：本文（入库）；`artifacts/m4_pool/fab_wishlist.txt`（lead 登录 Edge 批量下）；`artifacts/m4_pool/search_raw.json`（全量搜索结果）；`artifacts/m4_pool/shortlist.json`（本表精选，含缩略图 URL）；`artifacts/m4_pool/thumbs/<uid>.jpg`（Fab 预览，已看图）；`artifacts/m4_pool/mint_scout/`（已下 29 个 CC0 GLB，约 50.4 MiB）+ `mint_scout_manifest.json` + `mint_prev/<slug>.webp`。

## 0. 一眼结论（TL;DR）

- **西安·兵马俑**有真正可用的写实整件：Fab 免费 **Terracotta Warrior**（Pixol3d，CC-BY，站俑）+ **Chinese Kneeling Archer Qin Dynasty Raw Scan**（JordanFry3D，秦代跪射俑扫描）。两者都看过图，是本次最超值的发现；mint.gg 的 `terracotta-warrior-statue`/`ancient-chinese-warrior` 是低模备选（背景/远景）。
- **中式石狮、乾隆香炉、成都竹椅、鸱吻、石灯笼、香炉/鼎、石柱**：Fab 全站免费里有若干**真扫描/写实整件**（见 §1.1，已逐张看图确认）；比自拼细节强，建议直接收编。
- **回民街/锦里/茶馆小件**：Megascans 的 **Historic Bazaar** 系列（Kettle / Basket / Sack / Pot / Jug / Lamp / Cabinet / Container / Fan）+ 已有的 Shrine Roof、纸灯笼、陶壶、旧炉，能拼出一整桌市集；另有木拱桥、石桥、石灯、狛犬（石狮）、竹竿、长凳、木凳等（§2）。
- **mint.gg**：已下 29 个 CC0 GLB 到 `mint_scout/`（熊猫、竹、石狮、舞狮、单轨、缆车、高架站、廊桥、石拱桥、悬索桥、玻璃塔、商场、夜市/小吃车、茶具、面点、自行车/三轮等）。**但 mint.gg 全是低模/风格化**（如大雁塔是 4 层橙墙青瓦低模、熊猫是光滑玩偶感、廊桥是红色小木桥、单轨是蓝白科幻舱）→ 只作体块/远景/重涂，不能当写实 hero。mint_xian 已另下 20 件，本文不重复计入。
- **没有找到的（诚实缺口）**：写实整件的**重庆来福士/洪崖洞/长江索道/盘龙立交**、**西安完整城墙·永宁门/钟楼/鼓楼/大雁塔**、**成都安顺廊桥/环球中心/IFS 熊猫**、写实**单轨列车**、写实**整只熊猫**。这些只能「CC0 低模体块 + 现有扫描件/arch_kit 拼装」，或由 lead 继续在登录态 Fab/Sketchfab 人工深挖。**不要期待一个 uid 直接搞定这些 hero**。

**统计**：Fab 搜索合并去重后 **3086** 条 listing、**304** 次关键词查询（Quixel Megascans 卖家 + 全站 `is_free=true`，含二轮定向补搜）；精选 **58** 条（Fab 全站免费 20、Megascans 免费 38）；wishlist 35 行（P0 12 / P1 23）。

---

## 一、整件地标 / 古建 / 熊猫 / 兵马俑 / 桥 / 车 — P0 清单（Fab 免费 + mint.gg 已下）

### 1.1 Fab 全站免费（非 Megascans；许可=CC-BY 或 Fab 免费 Standard）

> 格式说明：`converted-files` = Fab 素材页 Download 弹窗里的转码档（通常可选 **glb High**）；`gltf` = GLTF 档；`fbx/obj/blender` 明确列出。**大小线索**是搜索 API 的格式区间（low–high 质量/含源文件），实际 GLB High 一般落在区间内，**以下载弹窗为准**。**本地预览**：`artifacts/m4_pool/thumbs/<uid>.jpg`（已下，可用 `read_image` 看）；表内「预览」是远程 URL。`P2` 为看图后降级的备选，**不写入 wishlist**。

| 优先级 | 素材（Fab 标题） | 卖家 | Fab uid | 许可 | 格式 | 大小线索 | 对应地标 / 用途 | 推荐理由 | 预览 |
|---|---|---|---|---|---|---|---|---|---|
| **P0** | Bamboo Chair | tingting Yang | `7c4080eb-adb4-48c2-b1b9-e5c4e8bd2e91` | Personal / Professional | fbx,glb,usdz,gltf,additional-files | 154.2–527.4 MB | 成都·宽窄巷子/锦里/杜甫草堂茶馆 — 竹椅（成都茶馆盖碗茶标配） | tingting Yang 免费非遗/古风竹椅，glb/fbx；配盖碗茶桌、茶壶做露天茶馆，是成都“慢生活”识别度最高的小件 | [图](https://media.fab.com/image_previews/gallery_images/3604c5aa-0147-4265-a86a-b2db60ae9bdb/a208e1cb-2fbf-4a7f-8047-570ca960b1b5.jpg) |
| **P0** | Chinese Kneeling Archer Qin Dynasty Raw Scan | JordanFry3D | `2c37d9ff-06bc-4389-9b40-815dfec43bcd` | Personal / Professional | gltf,additional-files,converted-files | 12.2–38.6 MB | 西安·兵马俑（临潼） — 跪射俑（秦代）——军阵第二姿态 | JordanFry3D 秦代跪射俑原始扫描，converted-files+gltf；免费（Personal/Professional 许可）；与站/跪俑、武士俑搭配避免阵列重复 | [图](https://media.fab.com/image_previews/gallery_images/064869b9-7712-44a7-8511-a760e7399ce4/d426a536-07c1-4cad-868f-a2374d221170.jpg) |
| **P0** | Qianlong Emporer Incense Burner | artfletch | `53ff3567-32b9-4869-9751-3ac12d547bb8` | CC-BY | obj,converted-files | 41.0–65.1 MB | 西安·钟鼓楼/回民街、成都·武侯祠 — 乾隆御制香炉（鎏金铜鼎式） | artfletch CC-BY obj 实景扫描；中式皇家香炉，放钟鼓楼广场/祠庙正殿前/大唐不夜城灯阵中心，细节拉满 | [图](https://media.fab.com/image_previews/gallery_images/b1d7713f-e761-4c4f-92e9-ff3e624f487e/0a81e86f-bf98-4940-9139-f2b314484a5f.jpg) |
| **P0** | Stone Carved Lion | tingting Yang | `3069f7ed-b542-4d36-a18e-7e5206fde73a` | Personal / Professional | fbx,glb,gltf,usdz,additional-files | 137.0–464.0 MB | 通用·祠庙/牌坊/银行门前 — 石狮（石雕狮子，左/右成对可镜像） | tingting Yang 免费石狮扫描，glb/gltf/fbx 多格式；中式石狮是祠庙、牌坊、回民街口、宽窄巷子口的刚需，替代罗马/欧洲狮子 | [图](https://media.fab.com/image_previews/gallery_images/2e296d33-ad2a-4cab-9335-40f67a03246c/e333da58-a777-46cb-8209-be55f5335975.jpg) |
| **P0** | Terracotta Warrior | Pixol3d | `8144601b-65aa-43d1-a7e5-1f8a29acb3c9` | CC-BY | blender,converted-files | 14.7–45.6 MB | 西安·兵马俑（临潼） — 兵马俑陶俑整件（可阵列成军阵） | Fab 全站免费 CC-BY；Pixol3d 制作的写实兵马俑，blender+converted-files（含 GLB）；比自拼/扫描快得多，是兵马俑地标的 S 档整件候选 | [图](https://media.fab.com/image_previews/gallery_images/963c359c-3fea-4b1d-9604-73aeea54f552/acd144ad-4086-4db8-8741-7e7b370139c2.jpg) |
| P1 | Bamboo Plant | ProjectDot | `61c87d49-a691-4b1e-bae4-346eab8182f0` | Personal / Professional | glb | 1.8 MB | 成都·熊猫基地/杜甫草堂 — 竹丛（写实竹子，glb） | ProjectDot 免费 glb；Megascans 的 Bamboo Stick 是散件/砍下的竹竿，写实整丛竹用这个补；另有 SM3D 的 Bamboo Plant（040f4612-8362-4e07-a4ba-f1a64b0d9a38） | [图](https://media.fab.com/image_previews/gallery_images/25760a8a-d848-4573-a465-8a470bf1ff82/e675f3dc-e344-4778-87c1-cbf515ba821a.jpg) |
| P1 | Chinese Bridge Ornament | artfletch | `414fafbf-6e4b-4130-9911-82ace77cfcae` | CC-BY | obj,converted-files | 17.5–35.0 MB | 成都·安顺廊桥/九眼桥、西安·护城河桥 — 中式桥栏/桥头雕饰（Chinese Bridge Ornament） | artfletch CC-BY obj 扫描；给廊桥/石拱桥补雕花栏杆或桥头构件 | [图](https://media.fab.com/image_previews/gallery_images/aefda8ba-5283-44f3-b534-b3e66603361f/964bf9c9-eb01-45a8-93eb-da048d7f0956.jpg) |
| P1 | Chinese Censer 118 | SolarSnail | `48d9b3a6-11f4-485e-8ff0-13249c7d3168` | Personal / Professional | fbx | 16.3 MB | 通用·祠庙/钟鼓楼/回民街 — 中式香炉/鼎（SolarSnail 系列，另有 140/176/183 等） | SolarSnail 免费第 1 批中国文物扫描，fbx；按造型挑 1–2 款即可（列表里还有 Chinese Censer 140/147/153/176/183/64/92） | [图](https://media.fab.com/image_previews/gallery_images/f9f97470-3479-4d3f-99b9-11ed8d6dd3c0/601d8e5d-fb24-44dd-8080-a2307dece834.jpg) |
| P1 | Chinese Ding 48 | SolarSnail | `76a9c801-966f-4d5d-be78-5a5ac63053b9` | Personal / Professional | fbx | 19.3 MB | 通用·祠庙/博物馆/广场 — 中式青铜鼎（三足鼎） | SolarSnail 免费，fbx；代表“鼎/礼器”，可放大做广场雕塑或祠庙供器 | [图](https://media.fab.com/image_previews/gallery_images/be6db763-fa62-4bc1-829a-234da288bce9/ec78383e-9204-460b-bd1f-25a75a129657.jpg) |
| P1 | Dragon Chiwen | zhudaoxuan Studio | `b75a455a-584c-433f-92bb-643863f01dc5` | Personal / Professional | fbx | 59.7 MB | 全国·中式瓦顶屋脊 — 鸱吻（Dragon Chiwen 屋脊兽） | zhudaoxuan Studio 免费 fbx；中式古建屋顶正脊两端的吻兽，放大做钟鼓楼/大唐不夜城/洪崖洞屋檐识别细节 | [图](https://media.fab.com/image_previews/gallery_images/166c1d4f-5d82-46e5-b8de-b827ba339425/61b4a812-67b5-49e4-aa35-29bb384df2a4.jpg) |
| P1 | Scan Door Brick Wall Building 7-Freepoly.org | Freepoly | `f88a9979-87f5-4dfa-b744-5cfe91fabcee` | Personal / Professional | fbx,converted-files | 57.0–142.4 MB | 成都·宽窄巷子/锦里、西安·回民街 — 中式青砖门楼/砖墙铺面（Scan Door Brick Wall Building 7） | Freepoly 免费，fbx；青砖墙+木门的中式门脸，做老街立面/院落入口很对味 | [图](https://media.fab.com/image_previews/gallery_images/00780ae3-bdce-4aa2-9a8d-bea013d8f7f9/1f4a2c43-142b-4651-adcd-146d0b577a1f.jpg) |
| P1 | Stone Lantern | tingting Yang | `ac89d8a2-4baf-4c4e-9851-3c3f96def58e` | Personal / Professional | fbx,glb,gltf,usdz,additional-files | 156.1–454.7 MB | 成都·杜甫草堂/锦里、西安·大唐不夜城 — 石灯笼（中式庭院） | tingting Yang 免费石灯笼，glb/fbx；与 Megascans 日式石灯互补，放草堂溪桥/竹径/大唐不夜城步道 | [图](https://media.fab.com/image_previews/gallery_images/9c44cb25-1332-4a4b-98ac-7a31e08d5fc6/4ec1b08c-91a0-48a4-933a-945a6912f3a4.jpg) |
| P1 | Weathered Ancient Stone Pillars with Lion Capitals | Chinese historical architecture | `8c85013e-2ed8-4fca-9226-2b41e50a763f` | Personal / Professional | fbx | 78.1 MB | 西安·钟鼓楼/大雁塔/祠庙 — 带狮首柱头的风化石柱（Ancient Stone Pillars with Lion Capitals） | 卖家“Chinese historical architecture”免费 fbx；直接用于牌坊、祠堂山门、钟鼓楼红柱石础；可复制成柱廊 | [图](https://media.fab.com/image_previews/gallery_images/28aa99da-f771-4704-8151-e8833b90ba03/11f1aab0-0f16-43e8-861d-b3ba5e5cb844.jpg) |
| P1 | Yanmen Pass / CHINA | Arqueomodel3D | `29d5fbe7-1b43-41bd-9302-e56bd527bc09` | CC-BY | obj | 243.4 MB | 西安·城墙/永宁门（及渝陕走廊关隘） — 雁门关城楼/关城整件（中式重檐城楼+砖城台） | Arqueomodel3D 中国雁门关实景摄影测量，CC-BY，obj；中式城门/关楼整件，是 Fab 免费里最接近“西安城墙·永宁门”的整件模型（可改匾额/灯光）；⚠ 已看图=整座雁门关山谷航拍实景（山体+长城+关城+村落烤进一张 mesh），243MB，只做渝陕走廊关隘远景/裁切参考，**不是永宁门整件** | [图](https://media.fab.com/image_previews/gallery_images/d2f69940-bb97-4694-9f6b-9850acf6596e/bb65826d-04ed-486e-a38c-abc03aace7ce.jpg) |
| P2 | A Daoist Alchemy Furnace - PBR Textured | LittleZCoordinate | `92f36a69-8757-491e-8b6a-52e5ca57b490` | Personal / Professional | fbx,converted-files | 10.2–41.7 MB | 通用·道观/祠庙/博物馆 — 道教炼丹炉（铜炉，PBR） | LittleZCoordinate 免费 fbx；当香炉/丹炉/祠庙铜器用；⚠ 缩略图是发光奇幻风格铜炉，非写实；仅作文创/布景 | [图](https://media.fab.com/image_previews/gallery_images/68b34cfa-fc78-4b86-8c36-0b101e779fa4/0af36027-b43a-4970-8dd3-efcafb96be6d.jpg) |
| P2 | Asian Lanterns – Free Low Poly 3D Asset Pack / 3 Lanterns | MXRblend | `ee03e56d-99e8-4fdb-893d-3396e76f6627` | CC-BY | glb | 5.2 MB | 通用·灯串/灯笼装饰 — 亚洲灯笼 3 件套（低模，glb） | MXRblend CC-BY glb；备选灯笼款式（低模），另有 LapaModels Stylized Asian Lanterns 6d6a2b85-eeb5-485d-aab8-172033aa6475 | [图](https://media.fab.com/image_previews/gallery_images/4dab6fe8-93da-49fa-8a58-e7758082f73a/57d59145-ee23-44b4-9903-c20ad7687456.jpg) |
| P2 | Chinese lantern | lennajd | `26361467-9883-47d3-ac86-0db2824df6c0` | CC-BY | fbx | 7.1 MB | 通用·洪崖洞/回民街/宽窄巷子/大唐不夜城 — 中式挂式灯笼（红灯笼灯串） | lennajd CC-BY fbx；逐只悬挂成串，夜景主角；现有 Megascans 纸灯笼 07f8fd7d 可搭配；⚠ FBX 7MB 但缩略图是插画风 HK 街景，模型形态未证实；灯笼优先用 mint red-paper-lantern / Megascans 07f8fd7d | [图](https://media.fab.com/image_previews/gallery_images/332c3904-5ee3-4a3b-8053-2fdbac7fddd4/7d34dd60-6d56-446e-b1ba-eb6f4b7760b7.jpg) |
| P2 | FREE panda bear samurai | Axinovium | `a2ebe0b9-4dd6-475c-bb13-f4a6d9e8f603` | CC-BY | glb,converted-files | 2.9–5.3 MB | 成都·节庆/商圈装饰 — 熊猫武士（风格化 glb） | Axinovium CC-BY glb；偏卡通，仅作 IFS 橱窗/文创店摆件，不用于写实熊猫基地 | [图](https://media.fab.com/image_previews/gallery_images/467ea886-bee5-4bd1-958e-54ca5c4f2035/9ab44e8e-c9a7-4995-9819-0ba27750ac5f.jpg) |
| P2 | HGU_PandaFamily | suzy@jpn | `27e64192-9939-479b-9b74-56b5d5de1a9c` | CC-BY | glb | 10.1 MB | 成都·熊猫基地/IFS 爬墙熊猫 — 熊猫一家（HGU_PandaFamily，含多只熊猫） | suzy@jpn CC-BY glb；Fab 免费里少见的写实熊猫家庭整件，与 mint.gg 的 giant-panda/giant-panda-cub 互补；⚠ 已看图=穿衣服吃面的卡通熊猫一家，仅作文创/节庆雕塑 | [图](https://media.fab.com/image_previews/gallery_images/6742bcc1-e019-458f-a2cd-db19c7ddfece/c22a3313-d629-4e27-b8ca-0f153d82268f.jpg) |
| P2 | Low Poly Chinese Town - Free Sample (5 Models) | EH98 | `612561fe-95c6-46e0-94de-e8c0ebbc3aa1` | Personal / Professional | glb,fbx,obj | 0.1–0.1 MB | 成都/西安·老街补充 — 中式小镇 5 件套（Low Poly Chinese Town 免费样包） | EH98 免费 fbx/glb/obj；低模中式街屋，适合远景/背景填充，勿当 hero | [图](https://media.fab.com/image_previews/gallery_images/376b6f7a-9f03-447b-9fce-3517e22b9a4f/b2e76827-d4cb-4ecb-869a-0553e1855531.jpg) |

### 1.2 mint.gg 已下（CC0 1.0；`artifacts/m4_pool/mint_scout/`，29 件有效 GLB = 52,857,396 B ≈ 50.4 MiB）

> 下载端点：`https://mint.gg/free-3d-models/download/<slug>.glb`（curl，已验 `glTF` 魔数）。**许可：CC0**（mint.gg 免费模型）。预览：`artifacts/m4_pool/mint_prev/<slug>.webp`（远程 `https://mint.gg/free-3d-models/<slug>.webp`）。**质量警告：mint.gg 全部是低模/风格化/纯色贴图，不是照片扫描**；能直接当远景/体块/小道具，当 hero 需重涂、加细节或只用其轮廓。`bamboo-steamer` 端点返回 HTML（~22.9KB 非 GLB），**失败未收**。

| 优先级 | slug（文件 `mint_scout/<slug>.glb`） | 中文名 | 字节 | 适配地标 / 用途 | 看图备注 |
|---|---|---|---|---|---|
| **P0** | `bamboo-grove-cluster` | Bamboo Grove Cluster | 1,811,800 B (1.73 MB) | 成都·熊猫基地/杜甫草堂 — 竹林整丛（1.8MB，可阵列） | 竹林低模丛，适合远景/阵列；近景用 Megascans Bamboo Stick + Fab Bamboo Plant |
| **P0** | `bamboo-steamer` | Bamboo Steamer | — | 成都/重庆·蒸笼 — 竹蒸笼（若可下；本次端点异常） | 风格化低模 |
| **P0** | `covered-wooden-bridge` | Covered Wooden Bridge | 2,993,944 B (2.86 MB) | 成都·安顺廊桥 — 廊桥整件（3.0MB，廊屋+桥体可改造） | 已看图：红色屋顶小木廊桥（园林尺度），**不是安顺廊桥大跨廊桥**；适合草堂/浣溪小桥 |
| **P0** | `giant-panda` | Giant Panda | 1,733,656 B (1.65 MB) | 成都·熊猫基地 — 熊猫基地核心整件（写实大熊猫，1.7MB） | 已看图：黑白熊猫、光滑偏卡通（非扫描）；可当熊猫基地/IFS 雕塑，写实度有限 |
| **P0** | `giant-panda-cub` | Giant Panda Cub | 1,488,528 B (1.42 MB) | 成都·熊猫基地 — 熊猫幼崽（与成年熊猫组家庭/攀爬） | 幼崽同风格低模 |
| **P0** | `monorail-train` | Monorail Train | 1,519,596 B (1.45 MB) | 重庆·李子坝 — 单轨列车整件（1.5MB，穿楼主角） | 已看图：蓝白流线科幻单轨舱，**不是重庆 CRRC 实车**；可改色重涂当轻轨列车基底 |
| **P0** | `red-cable-car-gondola` | Red Cable Car Gondola | 1,867,508 B (1.78 MB) | 重庆·长江索道 — 红色缆车吊厢（1.9MB） | 红色吊厢，长江索道核心识别物（低模，可加索/塔） |
| **P0** | `stone-lion-garden-statue` | Stone Lion Garden Statue | 4,183,240 B (3.99 MB) | 通用·祠庙/银行/牌坊 — 石狮（4.2MB，可放门口成对） | 预览文件异常但 GLB 魔数有效（4.18MB glTF）；实际外形待 Blender 检查 |
| **P0** | `street-food-cart` | Street Food Cart | 1,696,016 B (1.62 MB) | 通用·回民街/锦里/洪崖洞 — 小吃推车（1.7MB） | 已看图：红白棚快餐车（偏美式），需重涂/换道具作小吃摊 |
| P1 | `bamboo-hut` | Bamboo Hut | 3,112,940 B (2.97 MB) | 成都·草堂/熊猫基地/茶铺 — 竹棚/茅屋（3.1MB） | 风格化低模 |
| P1 | `bowl-of-ramen` | Bowl of Ramen | 1,495,380 B (1.43 MB) | 成都/重庆·面馆/小吃摊 — 一碗面（0.7MB级） | 风格化低模 |
| P1 | `ceramic-teapot` | Ceramic Teapot | 1,252,496 B (1.19 MB) | 成都·茶馆/宽窄巷子 — 陶瓷茶壶（盖碗茶/茶馆） | 风格化低模 |
| P1 | `chinese-tea-table` | Chinese Tea Table | 256,592 B (0.24 MB) | 成都·茶馆/宽窄巷子 — 中式茶桌 | 风格化低模 |
| P1 | `chinese-wooden-stool` | Chinese Wooden Stool | 201,632 B (0.19 MB) | 成都·茶馆/西安夜市 — 中式木凳（竹椅替代/摊位） | 风格化低模 |
| P1 | `elevated-metro-station` | Elevated Metro Station | 2,752,124 B (2.62 MB) | 重庆·李子坝/轻轨站 — 高架轻轨站体（站台/雨棚） | 高架轻轨站体，李子坝/沿线站台 |
| P1 | `glass-skyscraper-tower` | Glass Skyscraper Tower | 2,577,020 B (2.46 MB) | 重庆·来福士/成都·双子塔 — 玻璃幕墙塔楼（2.6MB，两城最高楼群） | 低模玻璃塔楼，来福士/双子塔/解放碑塔群体块 |
| P1 | `green-bamboo-stalks` | Green Bamboo Stalks | 1,407,284 B (1.34 MB) | 成都·熊猫基地/草堂 — 近景竹竿/竹叶（1.4MB） | 风格化低模 |
| P1 | `han-dynasty-incense-burner` | Han Dynasty Incense Burner | 790,096 B (0.75 MB) | 西安·博物院/成都·武侯祠 — 汉代博山炉（0.8MB，展陈/祠庙） | 风格化低模 |
| P1 | `modern-shopping-mall` | Modern Shopping Mall | 2,251,716 B (2.15 MB) | 成都·环球中心/重庆·解放碑 — 现代商场整件（2.3MB，可放大） | 低模商场，环球中心/解放碑/春熙路商圈体块 |
| P1 | `night-market-street` | Night Market Street | 2,362,312 B (2.25 MB) | 西安·回民街/成都·锦里 — 夜市街区整件（2.4MB，参考/拆摊） | 风格化低模 |
| P1 | `red-suspension-bridge` | Red Suspension Bridge | 2,788,096 B (2.66 MB) | 重庆·两江/东水门 — 红色悬索桥（2.8MB，改色/参考） | 低模红色悬索桥，可改色做东水门/跨江桥剪影 |
| P1 | `steamed-dumpling` | Steamed Dumpling | 1,048,484 B (1.00 MB) | 通用·蒸点/小吃 — 蒸饺/点心（竹笼/盘） | 风格化低模 |
| P1 | `stone-arch-bridge` | Stone Arch Bridge | 3,314,972 B (3.16 MB) | 成都·九眼桥/草堂溪桥 — 石拱桥（3.3MB） | 风格化低模 |
| P2 | `carbon-steel-wok` | Carbon Steel Wok | 1,152,812 B (1.10 MB) | 重庆/成都·火锅/小炒 — 碳钢炒锅（后厨/摊档） | 风格化低模 |
| P2 | `chinese-lion-dance` | Chinese Lion Dance | 2,656,444 B (2.53 MB) | 成都·太古里/节庆 — 舞狮（2.7MB，节庆/商圈气氛） | 舞狮造型低模，节庆/太古里广场 |
| P2 | `city-commuter-bicycle` | City Commuter Bicycle | 2,239,132 B (2.14 MB) | 通用·街角/巷口 — 城市通勤自行车 | 风格化低模 |
| P2 | `cycle-rickshaw-pedicab` | Cycle Rickshaw Pedicab | 2,261,268 B (2.16 MB) | 通用·老街/景区 — 人力三轮/黄包车（景区接驳） | 风格化低模 |
| P2 | `gyoza-dumplings` | Gyoza Dumplings | 33,460 B (0.03 MB) | 通用·小吃摊 — 煎饺一盘 | 风格化低模 |
| P2 | `udon-noodle-bowl` | Udon Noodle Bowl | 153,824 B (0.15 MB) | 成都/重庆·面馆 — 乌冬面碗（汤面道具） | 风格化低模 |
| P2 | `wooden-chopsticks` | Wooden Chopsticks | 1,455,024 B (1.39 MB) | 通用·餐馆/小吃摊 — 木筷（餐桌细节） | 风格化低模 |

**mint_xian 已有（lead/landmark-xian 已下，未重复计入上面 29 件）**：`ancient-chinese-house`、`ancient-chinese-warrior`、`big-wild-goose-pagoda`、`chinese-buddhist-temple`、`chinese-emperor`、`chinese-garden-pavilion`、`chinese-pagoda`、`chinese-paifang-archway`、`chinese-palace-hall`、`chinese-temple-pavilion`、`forbidden-city-gate`、`great-wall-of-china-diorama`、`great-wall-section`、`red-paper-lantern`、`stone-pagoda-lantern`、`street-food-kiosk`、`temple-of-heaven`、`terracotta-warrior-statue`、`wooden-lantern`、`wooden-market-stall`（20 件，CC0）。其中 `big-wild-goose-pagoda` 已看图 = **4 层橙墙青瓦低模**（不是写实 7 层大雁塔），`chinese-palace-hall` 已看图 = 黄瓦红墙重檐低模，`forbidden-city-gate`/`great-wall-section`/`chinese-pagoda` 同为风格化；直接用于远景/体块，hero 需改造/重涂。

### 1.3 P0 建议（按地标，≤15 条最关键）

| # | 素材 | 来源 / uid | 许可 | 用途 |
|---|---|---|---|---|
| 1 | Terracotta Warrior | Fab 免费 · `8144601b-65aa-43d1-a7e5-1f8a29acb3c9` | CC-BY | 西安兵马俑站俑（写实整件） |
| 2 | Chinese Kneeling Archer Qin Dynasty Raw Scan | Fab 免费 · `2c37d9ff-06bc-4389-9b40-815dfec43bcd` | Fab 免费 | 兵马俑跪射俑（秦代扫描） |
| 3 | Stone Carved Lion | Fab 免费 · `3069f7ed-b542-4d36-a18e-7e5206fde73a` | Fab 免费 | 中式石狮（祠庙/牌坊/街口成对） |
| 4 | Qianlong Emporer Incense Burner | Fab 免费 · `53ff3567-32b9-4869-9751-3ac12d547bb8` | CC-BY | 乾隆香炉（钟鼓楼/武侯祠/回民街） |
| 5 | Bamboo Chair | Fab 免费 · `7c4080eb-adb4-48c2-b1b9-e5c4e8bd2e91` | Fab 免费 | 成都竹椅（宽窄巷子/锦里茶馆） |
| 6 | Bamboo Plant | Fab 免费 · `61c87d49-a691-4b1e-bae4-346eab8182f0` | Fab 免费 | 写实竹丛 glb（熊猫基地/草堂） |
| 7 | Historic Bazaar Kettle / Basket / Sack | Megascans $0 · `268f5b0b…` / `bdbc2f00…` / `c8885ad5…` | Fab $0 | 回民街/夜市摊位三件套 |
| 8 | Japanese Arched Wooden Bridge | Megascans $0 · `b52a182a-d18b-4287-858e-e7c140483ae9` | Fab $0 | 草堂/浣花溪木拱桥；廊桥引桥 |
| 9 | Rock Cliff | Megascans $0 · `22762313-071f-4017-a721-b29c5a2f1a87` | Fab $0 | 洪崖洞崖壁/重庆坡道挡墙 |
| 10 | Japanese Komainu Statue | Megascans $0 · `d2a0a9bf-017e-467e-ad81-d3832aa728fd` | Fab $0 | 石狮/狛犬，补石狮款式 |
| 11 | Bamboo Stick (高) | Megascans $0 · `c87e5220-c070-4eaf-a2ac-06bfc1654aa7` | Fab $0 | 熊猫基地食竹/竹篱 |
| 12 | giant-panda + giant-panda-cub | mint.gg CC0 · `mint_scout/giant-panda.glb`、`giant-panda-cub.glb` | CC0 | 熊猫基地/IFS 熊猫（低模，需加细节） |
| 13 | red-cable-car-gondola + monorail-train | mint.gg CC0 · `mint_scout/red-cable-car-gondola.glb`、`monorail-train.glb` | CC0 | 长江索道吊厢 / 李子坝列车基底（低模重涂） |
| 14 | glass-skyscraper-tower + modern-shopping-mall | mint.gg CC0 · `mint_scout/glass-skyscraper-tower.glb`、`modern-shopping-mall.glb` | CC0 | 来福士/双子塔与商圈体块 |
| 15 | stone-lion-garden-statue + covered-wooden-bridge | mint.gg CC0 · `mint_scout/stone-lion-garden-statue.glb`、`covered-wooden-bridge.glb` | CC0 | 园林石狮/草堂小廊桥（低模） |

---

## 二、Megascans 扫描件补充清单（Quixel Megascans，Fab $0 免费，Fab Standard License）

> 说明：搜索 API 对 Megascans 返回 `isFree=false` 但 `startingPrice.price=0`，许可为 Personal / Professional；按 `docs/FAB_SCANS.md` 既有口径属**免费扫描件**（不得单独转售/再分发原始素材）。下载方式同以前：登录 Edge → 素材页 Download → `converted files → glb → High`。**大小线索**是素材全格式区间（含 FBX/glTF/高模/ZBrush 等，常到 1–2 GB）；**GLB High 通常只有几十 MB**，以弹窗为准。已下的 19 件（Roof Tile、Shrine Roof、Stone Lantern `df421cf4`、Decorative Lantern `07f8fd7d`、Old Stove、Clay Pitcher 等）**不再列出**，见 `docs/FAB_SCANS.md`。

| 优先级 | 素材 | Fab uid | 卖家 | 许可 | 格式 | 大小线索（全格式） | 对应地标 / 用途 | 推荐理由 | 预览 |
|---|---|---|---|---|---|---|---|---|---|
| **P0** | Bamboo Stick | `c87e5220-c070-4eaf-a2ac-06bfc1654aa7` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf,uefn | 0.5–1240.7 MB | 成都·熊猫基地 — 竹竿（高，熊猫食竹） | Megascans Bamboo Stick 系列是熊猫基地/竹篱的关键扫描件：砍下竹竿可成捆摆、给熊猫当口粮、做竹篱 | [图](https://media.fab.com/image_previews/gallery_images/6b30aa1e-5e80-409a-bc4d-6ba97e522b12/98dd3a1a-0beb-496e-b4f8-49ab4399542e.jpg) |
| **P0** | Historic Bazaar Basket Wicker Old 24 | `bdbc2f00-ea8d-48f8-b999-c6019d23fbb0` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf | 2.5–1464.6 MB | 西安·回民街/成都·锦里 — 藤编篮（Bazaar 款） | Historic Bazaar 藤篮；摊位成组堆叠，配 Sack/Pot/Jug 组成一整桌市集货 | [图](https://media.fab.com/image_previews/gallery_images/e963a766-f6d0-4dcc-a6fe-fefb1c303e90/073ce784-a67e-4cd5-be81-da0f049a3199.jpg) |
| **P0** | Historic Bazaar Kettle Clay Old | `268f5b0b-195b-49f8-bba8-abd71207a064` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf | 1.0–1736.4 MB | 西安·回民街/成都·茶馆 — 陶壶/水壶 | Historic Bazaar 摄影测量道具（Bazaar 系列）；市集/茶馆桌面与摊车，配 Old Stove/Clay Pitcher 已下的陶器 | [图](https://media.fab.com/image_previews/gallery_images/ae6ef125-92e4-45be-b723-619254bdf341/d3cb512c-d732-4482-8c06-2d3638550a7b.jpg) |
| **P0** | Historic Bazaar Sack Hemp Old | `c8885ad5-cd6a-4268-a1da-e6d7a95344a9` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf | 2.9–1737.4 MB | 西安·回民街/夜市 — 麻布/麻袋 | Historic Bazaar 麻袋；谷物/香料/干货摊必备，成组摆放 | [图](https://media.fab.com/image_previews/gallery_images/f007f7b2-b2cd-485a-9719-7fab43df293d/2690aa76-deb1-4038-ba0a-883b17fb9bcf.jpg) |
| **P0** | Japanese Arched Wooden Bridge | `b52a182a-d18b-4287-858e-e7c140483ae9` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 2.1–1284.7 MB | 成都·杜甫草堂/浣花溪、安顺廊桥 — 日式木拱桥整件 | 木拱桥扫描（拱桥+木栏），是草堂溪桥/园林桥的直接 S 档整件；也可给廊桥引桥/九眼桥小桥用 | [图](https://media.fab.com/image_previews/gallery_images/a417ee2d-8ce8-4fd8-a6b2-f0bfd0f5735d/d5f8eb60-ae0d-4ee1-9ff9-065a1dbafe8e.jpg) |
| **P0** | Japanese Komainu Statue | `d2a0a9bf-017e-467e-ad81-d3832aa728fd` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 1.7–1223.5 MB | 全国·祠庙/牌坊/银行/宅门 — 石狮/狛犬（右） | 日式神社石狮，造型接近中式石狮；和 tingting Yang 的 Stone Carved Lion 互补，蹲坐姿态做门口成对石狮 | [图](https://media.fab.com/image_previews/gallery_images/19fabf4a-1297-418f-81eb-834ccc0a0d96/f563dc45-10dc-4c73-b799-b29881371aaa.jpg) |
| **P0** | Rock Cliff | `22762313-071f-4017-a721-b29c5a2f1a87` | Quixel Megascans | 免费 $0 / Standard | texture-set,gltf,additional-files | 1.9–1349.1 MB | 重庆·洪崖洞崖壁/山城坡道 — 岩壁扫描（陡崖面） | 牺牲一点“日式/欧美”标签：岩壁是通用自然材质，洪崖洞崖壁/黄桷湾立交边坡/草堂假山都用得上；扫描件拼接比代码山体真实 | [图](https://media.fab.com/image_previews/gallery_images/0052e35e-b6b3-4afa-a800-b7a5c92c5025/d676910f-2e4e-4b1b-8f3d-925a40041837.jpg) |
| P1 | Bamboo Stick | `392e88ac-7c2a-4666-b83e-1867159f5ff7` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf,uefn | 0.4–1068.2 MB | 成都·熊猫基地 — 竹竿（风化） | Bamboo Stick 备选/成组使用 | [图](https://media.fab.com/image_previews/gallery_images/1ddcdbbf-eeab-4014-aa4b-05852afa8e9e/bfe8dc25-cf7f-4a09-9d46-395490f7377a.jpg) |
| P1 | Historic Bazaar Jug Clay Old | `43665af9-696e-45b6-a582-e747e622bcc1` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf | 1.1–2131.9 MB | 西安·回民街/成都·茶馆 — 陶壶/细颈罐 | Historic Bazaar 陶壶；与 Kettle、Pot 区分造型，摆摊面 | [图](https://media.fab.com/image_previews/gallery_images/f5369082-d78d-4be1-bb75-194e7686f107/f67ef010-6be6-44d3-858c-3e67fe05eaeb.jpg) |
| P1 | Historic Bazaar Lamp Metal Old 02 | `6c402960-9b06-46d7-bc94-d94c09651c12` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf | 2.0–1279.6 MB | 西安·回民街/大唐不夜城 — 老式金属油灯/汽灯 | Historic Bazaar 旧金属灯；夜市摊照明与桌面陈设，夜景暖光点光源载体 | [图](https://media.fab.com/image_previews/gallery_images/9a2656b2-4336-478c-aadc-4f4857da760d/afb526a8-f27a-4ef3-86c8-f38edc7465f5.jpg) |
| P1 | Historic Bazaar Pot Clay Old 32 | `46e3a091-e145-4d22-9ea5-c1f519581883` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf | 1.3–1407.5 MB | 西安·回民街/成都·茶馆 — 陶罐（Bazaar 款） | Historic Bazaar 陶罐；摊位/灶台/地面堆叠 | [图](https://media.fab.com/image_previews/gallery_images/21dd431d-b0b6-4ba4-ac4a-cf9fdf0d3a20/6820c084-5a98-4778-85b7-e9db1e018333.jpg) |
| P1 | Incense Burner | `f758fb85-5e68-405b-9946-387687d44e94` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf,uefn | 1.4–1144.4 MB | 祠庙/钟鼓楼/回民街 — 日式金属香炉 | 金属香炉扫描（三重/塔式），给大雁塔/大慈恩寺/武侯祠做香炉，与乾隆香炉互补 | [图](https://media.fab.com/image_previews/gallery_images/c077df20-0856-4052-bff9-ee533c2d647d/a2d3a29b-bc29-479e-ad2d-acf8a1778007.jpg) |
| P1 | Japanese Bridge Railing | `ef12eb56-6c36-4d57-9ecf-84c7e9f8f067` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 1.6–1293.4 MB | 成都·廊桥/园林桥 — 石桥栏板（苔石栏杆） | 石桥栏件，可给自拼廊桥/石拱桥两侧加中式石栏 | [图](https://media.fab.com/image_previews/gallery_images/a75c2f8f-82c6-485b-857c-3c5ff2b9aef1/28ab3f76-80fa-46b6-b844-cbe1b2c7865a.jpg) |
| P1 | Japanese Drum | `e9fc75f2-b09e-4507-842a-bdc42301de6c` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf,uefn | 1.0–1073.5 MB | 西安·钟楼/鼓楼 — 大鼓（日式太鼓） | 给鼓楼/钟鼓楼夜市做“鼓”的实物道具；钟楼用日本 Bell fea26452 作铜钟道具；均属小件补强 | [图](https://media.fab.com/image_previews/gallery_images/a6520300-47a9-469d-8dbb-94b4c546ad7f/58b1132b-87e6-4f6c-8cf6-d968b27fa672.jpg) |
| P1 | Japanese Komainu Statue | `0614eb1c-c732-4495-8e6d-f3b0b13ec978` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 1.6–1266.0 MB | 全国·祠庙/牌坊/宅门 — 石狮/狛犬（另一姿态） | 第二款狛犬，做左右不对称/不同石狮款式 | [图](https://media.fab.com/image_previews/gallery_images/026758b0-f56c-4270-b5b2-98d7bd660c29/6e4cc872-15a3-4f05-95e9-bc792b138981.jpg) |
| P1 | Japanese Stone Bridge | `686407e6-a6ea-4f57-962e-1401bcfd7140` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 1.4–1368.1 MB | 成都·草堂溪桥/西安·护城河小桥 — 日式石拱桥整件 | 石拱桥扫描整件，拱券+石栏，比 fully procedural 石桥真实 | [图](https://media.fab.com/image_previews/gallery_images/ce8d104d-8a95-4af5-81fa-daf40c4c4aa7/762ab848-bace-400c-b44f-566005ffd9dc.jpg) |
| P1 | Japanese Stone Lantern | `3435efc6-08eb-452a-9c3a-b145c1d24f14` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 2.2–1462.7 MB | 西安·大雁塔/大唐不夜城、成都·草堂 — 苔石灯笼（高款） | 已有 df421cf4 石灯（1.52m）；这是另一款高石灯，可成对/成排 | [图](https://media.fab.com/image_previews/gallery_images/a4d0d349-26dd-4a9e-9968-0386338014d8/b162a661-6ca2-49b4-b757-a9f3c82e54b1.jpg) |
| P1 | Rock Cliff | `e303637d-ac85-4b3b-8abd-856191b2e251` | Quixel Megascans | 免费 $0 / Standard | texture-set,gltf,additional-files | 2.1–1514.0 MB | 重庆·洪崖洞崖壁/两江岸线 — 岩壁扫描（锯齿山岩） | 同上，另一块岩壁造型，2–3 块错缝拼接成崖壁 | [图](https://media.fab.com/image_previews/gallery_images/90dd1807-3f69-452a-b89f-c17f2db3807c/5de081c0-9a55-4b95-8bc8-83db0a93fbe4.jpg) |
| P1 | Rock Cliff | `6ae483ea-1395-452a-8cbe-a75591a24583` | Quixel Megascans | 免费 $0 / Standard | texture-set,gltf,additional-files | 1.8–342.6 MB | 重庆·洪崖洞崖壁 — 岩壁扫描（山岩） | 第三块岩壁，做洪崖洞吊脚楼下的崖体/堡坎 | [图](https://media.fab.com/image_previews/gallery_images/63d618f2-aaec-431b-949b-9b15df18e8ce/e45d5099-1013-4ab3-bf46-c5dea4ad8cad.jpg) |
| P1 | Wooden Bench | `11e09273-0eae-4f7b-85b8-f982b46d4cac` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 1.1–1110.3 MB | 成都·茶馆/西安·回民街 — 旧木长凳 | 茶馆/摊位长凳，和竹椅/木桌配套 | [图](https://media.fab.com/image_previews/gallery_images/d46d70a4-b786-4d48-aedb-7e47578cd5f8/4ae460d2-1011-457c-bcd8-3772b619c135.jpg) |
| P1 | Wooden Stool | `f43d4fb0-b8ea-42df-aaaa-f490f5c87634` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 1.0–1326.4 MB | 成都·茶馆/西安·夜市 — 旧木凳 | 土灶/摊前小木凳，可叠放 | [图](https://media.fab.com/image_previews/gallery_images/2ee18786-6c02-4b5b-b595-e26c9ecdf84f/0e76444e-3132-4da6-aa1b-3ddd7f29551a.jpg) |
| P2 | Bamboo Stick | `2e6be7a1-a576-4e9f-85c3-34dc5d445a23` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf,uefn | 0.4–1039.1 MB | 成都·熊猫基地 — 竹竿（细） | Bamboo Stick 备选 | [图](https://media.fab.com/image_previews/gallery_images/5290b838-d243-4cae-baf1-84dbaa63f9f7/4a96461f-9cbd-4d27-afb4-c8c22fa61bd0.jpg) |
| P2 | Ceramic Bowl | `0b5befda-8634-4872-adde-7330c651a893` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf,uefn | 1.0–280.7 MB | 成都·茶馆/成都小吃 — 彩绘陶碗 | 盖碗茶/面碗替代（mint 有更细的面碗），备选 | [图](https://media.fab.com/image_previews/gallery_images/e943ce9b-7b46-45e9-b380-36873e7dff49/0b6cb687-1c57-4f7e-be53-77ba9386992c.jpg) |
| P2 | Clay Pot | `031c9f53-3604-4b84-ac01-9ff78c4bc1c9` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf,uefn | 0.8–271.8 MB | 成都/西安·茶馆/灶台 — 土陶罐 | 乡村陶罐，灶台/墙角/摊边堆叠 | [图](https://media.fab.com/image_previews/gallery_images/b7ab7980-b1cd-4812-b4ec-f9d4a6ea9ce6/e7324a48-7840-447c-84eb-044a35bfd52a.jpg) |
| P2 | Historic Bazaar Cabinet Wood Old | `9c15d8a5-6b70-49f1-b908-6d89232fdd0f` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf | 1.7–2041.4 MB | 西安·回民街/成都·老街铺面 — 旧木柜/货架 | Historic Bazaar 旧木柜；当摊位/铺面货架，摆篮/罐/布 | [图](https://media.fab.com/image_previews/gallery_images/b8b2b069-c505-45d8-bcba-be556d5cca60/0450fa9f-227c-4f36-bb52-689f494ceee8.jpg) |
| P2 | Historic Bazaar Container Wood Old | `f3622901-2a63-42f6-bc31-65d7fc89ac3a` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf | 1.4–1872.6 MB | 西安·回民街/成都·锦里 — 旧木箱/木匣 | Historic Bazaar 旧木容器；摊车/柜顶堆叠 | [图](https://media.fab.com/image_previews/gallery_images/2d2640a6-d3c8-4a2f-87a9-c7fcb98570fb/566db3b9-36c6-45a0-ab99-b5c6950e9365.jpg) |
| P2 | Historic Bazaar Fan Wicker Old | `d96fb4f7-6dc8-48cf-bee4-6054ec37d0be` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf | 2.2–2033.7 MB | 成都·宽窄巷子/西安·回民街 — 藤编扇/簸箕 | Historic Bazaar 藤扇；墙面/摊位挂件，增加市集生活感 | [图](https://media.fab.com/image_previews/gallery_images/f08c1d43-1d21-4eb4-93d9-72bddee49409/95e82003-acdc-4d9b-b858-c7a576ffc088.jpg) |
| P2 | Japanese Bell | `fea26452-e449-4b05-992d-d511caabd212` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf,uefn | 1.1–624.1 MB | 西安·钟楼 — 铜钟道具 | 钟楼内/广场的钟道具（小尺寸放大需注意细节） | [图](https://media.fab.com/image_previews/gallery_images/e3bb4cb2-d2d4-41fd-8e0f-60ecd5a0ad9a/fa39910d-bedf-4d57-809a-594049e33d90.jpg) |
| P2 | Japanese Bridge Railing | `eccebd26-ece9-4587-aef0-a57e0e2b8c5d` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 0.8–1197.4 MB | 成都·廊桥/园林桥 — 木/拱桥栏件 | 木栏/拱桥栏件，给木桥或廊桥引桥补栏 | [图](https://media.fab.com/image_previews/gallery_images/15770d90-1476-49b1-80c8-6a20f4934f43/98011a19-c3f1-4147-944b-becb151dc4e0.jpg) |
| P2 | Japanese Stone Lantern | `7179309b-3da8-4e31-8a81-4c9a71a5fff2` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 1.7–1318.0 MB | 同上 — 苔石灯笼（另一款） | 第三款苔石灯，做步道节奏 | [图](https://media.fab.com/image_previews/gallery_images/9a2c72f0-f51c-4740-a001-d6e9ed198758/75bc5237-aecf-46ea-b009-a49f857f7ed6.jpg) |
| P2 | Japanese Wooden Bridge | `10b8ba2c-3cb0-4522-ab70-a3d80eb7c904` | Quixel Megascans | 免费 $0 / Standard | texture-set,gltf,additional-files | 1.1–857.8 MB | 成都·草堂/园林 — 日式木平桥 | 木平桥整件；草堂/浣花溪湿地小桥备选 | [图](https://media.fab.com/image_previews/gallery_images/905c7094-52ad-4e34-b9e2-814613781ebe/dfe89dd4-7577-4f9f-8fd9-391718719d96.jpg) |
| P2 | Japanese Wooden Lamp | `7af31419-6100-4c67-8ed3-ec36b7b0bc04` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 1.6–1324.8 MB | 西安·回民街/大唐不夜城 — 日式木灯/行灯 | 木框灯箱，做街边灯柱/摊前灯，比日式金属灯笼更素雅 | [图](https://media.fab.com/image_previews/gallery_images/10048573-ca29-4809-bbd4-628b30b32839/9ccd48af-3a80-4bf2-8ec4-94464afe8553.jpg) |
| P2 | Large Clay Jug | `7b1d1561-b32c-4856-9d0e-8f03aa7f2bd3` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf,uefn | 0.8–262.2 MB | 成都·茶馆/灶台 — 大陶壶 | 大陶壶，盛茶/酒/水，茶馆/铺面陈设 | [图](https://media.fab.com/image_previews/gallery_images/b5a2b5fb-d1da-4903-988b-7172f1458534/627e0871-2b6f-4a37-bb84-1c291cac33d1.jpg) |
| P2 | Lucky Bamboo | `6b43bd37-cb84-4225-af43-624e9356ea70` | Quixel Megascans | 免费 $0 / Standard | fbx,additional-files,gltf | 4.5–2560.5 MB | 成都·茶馆/店铺 — 富贵竹（盆栽） | 小盆栽富贵竹，放茶馆/餐厅/店铺门口 | [图](https://media.fab.com/image_previews/gallery_images/d992101c-34bd-4d48-9607-15c2da9aea03/e5c6d7f4-95f9-4e2c-b0cc-90c1bba30b4d.jpg) |
| P2 | Old Decorative Pillar | `9fc4b2eb-e055-4136-a7c3-5256aca4c47e` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 1.5–1094.0 MB | 古建/祠庙 — 旧装饰柱 | 风化雕花柱，做古建走廊/废墟石柱 | [图](https://media.fab.com/image_previews/gallery_images/477ecaa4-bfc0-495a-84cb-a6314a992ec5/358eb6cb-e564-490f-81e8-cdb3ed84715b.jpg) |
| P2 | Roof Tile | `d2d20427-ce69-4e41-bc55-55fcb9fe11fe` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf | 0.9–272.3 MB | 全国·中式屋顶 — 红陶单瓦（已有） | 已下载；可作为瓦屋面散落/修补件，不必重下 | [图](https://media.fab.com/image_previews/gallery_images/7a7e3721-a54f-45b0-a630-814bff7037c0/7303c8de-27c2-4c30-9ebe-c95107d46cf6.jpg) |
| P2 | Roof Tile | `8b7fef37-8efa-4257-a824-1e1194c81d76` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,additional-files,gltf | 1.0–275.4 MB | 全国·中式屋顶 — 陶瓦（另一款） | 不同颜色/磨旧程度的瓦片，做屋顶边角/旧墙瓦顶；Roof Tile 另有 cb26343f/7586e88a | [图](https://media.fab.com/image_previews/gallery_images/6e570070-a62a-4b56-9796-1e842539944e/26e07261-f859-458d-8224-8c57ad4aef00.jpg) |
| P2 | Stone Pillar | `ef9d1118-5f33-4475-87d4-1e663d985b92` | Quixel Megascans | 免费 $0 / Standard | fbx,converted-files,z-brush,additional-files,gltf | 1.4–942.4 MB | 祠庙/牌坊 — 石柱/石墩 | 石质柱件，做牌坊/祠庙石柱（雕刻风格偏欧式，慎用） | [图](https://media.fab.com/image_previews/gallery_images/918c53da-ded3-4331-927f-e233ed45f982/7e4a4a79-602d-4d5e-b39d-296fa0b44830.jpg) |

**Historic Bazaar 系列备选（同系列，均为 Megascans $0，可在 Fab 搜 `Historic Bazaar <词>` 追加）**：`Historic Bazaar Pot Clay Old 23/32/44`、`Jug Metal Old 01/02`、`Bowl Wood Old`、`Rug Fabric Old`、`Pistachio Mixed Dried`、`Dolma Mixed Steamed`、`Banquet Chicken Leg on Skewers` 等——均为市集食物/陈设扫描，本次只验证到搜索命中，未逐件看图；需要更满的摊位再按标题搜。

**其他 Megascans 相关命中（P2/可选，未写入 wishlist）**：Rock Cliff 组合（`e303637d`、`6ae483ea`、`d527dc27`）；Japanese Stone Bridge `686407e6` / Japanese Wooden Bridge `10b8ba2c` / Bridge Railing `ef12eb56`、`eccebd26`；Stone Lantern `3435efc6`、`7179309b`；Japanese Drum `e9fc75f2` / Bell `fea26452`；Japanese Wooden Lamp `7af31419`；Wooden Bench `11e09273`；Wooden Stool `f43d4fb0`；Clay Pot `031c9f53`；Large Clay Jug `7b1d1561`；Roof Tile 其它款 `8b7fef37`、`cb26343f`、`7586e88a`；Stone Pillar `ef9d1118`、`9fc4b2eb`。

---

## 三、各城地标对应推荐（首推 / 次选 / 缺口）

> 符号：🟢 有写实/扫描整件可直接收编；🟡 有 CC0 低模体块或扫描件可拼；🔴 缺口（需自拼或继续找）。

### 重庆（6 地标）
| 地标 | 首推组合（已有 + 新候选） | 评级 / 缺口 |
|---|---|---|
| 洪崖洞 吊脚楼夜景群 | ① **Megascans Rock Cliff**（P0 `22762313` + `e303637d`/`6ae483ea`）做崖壁；② 现有 S1–S3 扫描楼 + Wooden Wall Kit + Shrine Roof/Tile + `docs/ASSET_SHOPPING_LIST.md` 既有吊脚撑木柱；③ mint.gg `bamboo-hut` 只作下层棚屋体块/远景；④ 灯笼串用现有 `07f8fd7d` + mint `red-paper-lantern`（xian已下）+ 程序暖光。 | 🟡 主体仍靠现有扫描件 + rock cliff 新扫描拼；🟢 岩壁 / 木构 / 灯串材料齐。Fab 未找到写实“洪崖洞/吊脚楼整件”。 |
| 解放碑 / 观音桥商圈 | 现有 mint 商场/玻璃楼（shopping-mall-building、glass-office-building、modern-office-building、hong-kong-apartment-tower）+ **mint_scout `modern-shopping-mall`、`glass-skyscraper-tower`** 体块；碑体用现有扫描石基 + 程序化碑身/钟面/题字（图集）；街具用 Poly Haven `street_lamp_01/02`、`metal_trash_can`、`modular_street_seating`；树用 Poly Haven `tree_small_02`/`jacaranda_tree`。 | 🟡 商圈楼群已够；🔴 解放碑/纪念碑没有免费整件（未找到 clock tower/obelisk 合适件）→ 石基 + 自建碑体（可接受，碑体结构简单 + 图集题字）。 |
| 来福士 / 朝天门 | **mint_scout `glass-skyscraper-tower`** ×N 放大/错位 + 现有 glass-office/modern-office 变体；水晶连廊=玻璃盒体 + 栏杆；江岸用 mint `chinese-junk-ship`/现有木船；码头可用 Poly Haven（货箱/绳）。 | 🟡 有玻璃塔低模体块；🔴 无免费 Raffles 曲面塔整件；曲面塔体量需自建 + 玻璃幕墙材质，**不能直接摆一个 uid**。 |
| 李子坝轻轨穿楼 | ① 住宅主体：现有 mint `brick-apartment-building` / `modern-apartment-building` 放大 + 中部开洞（Blender 改）；② 列车：**mint_scout `monorail-train`**（蓝白科幻舱，重涂/加车窗）；③ 站台：**mint_scout `elevated-metro-station`**；④ 轨道梁/柱/隔音屏用扫描混凝土材质 + 程序化结构。 | 🟡 有现成列车/站台低模；🔴 无写实重庆单轨实车/穿楼整件；列车可改色 + 拉长，远景可用。 |
| 长江索道 / 东水门大桥 | ① 索道车厢：**mint_scout `red-cable-car-gondola`**（红色吊厢，核心识别物）；② 桥：**mint_scout `red-suspension-bridge`** 改色/缩放作远桥，或现有 `bridges` 套件 + 程序化斜拉索/桥塔；③ 江岸/码头：现有木船、Rock Cliff。 | 🟡 吊厢有 CC0 低模；🔴 东水门斜拉桥/索道塔架无免费写实整件，桥缆/塔/梁需程序化（SOP 允许结构线材程序化）。 |
| 盘龙 / 黄桷湾立交 | 道路样条（world-core 程序化）叠 4 层 + 护栏/隔音屏/桥墩；绿化用 Poly Haven `shrub_01–04`、`pine_sapling_small`；指路牌用图集生成；桥下可放 Rock Cliff。 | 🔴 无免费立交整件 → 程序化道路 + 真实材质/植被/标牌。 |

### 西安（5 地标 + 渝陕走廊）
| 地标 | 首推组合 | 评级 / 缺口 |
|---|---|---|
| 西安城墙 / 永宁门 | ① 城楼/城门：mint_xian 已下 `forbidden-city-gate`（低模重檐城楼）、`great-wall-section`（低模墙体）、`chinese-palace-hall`；② **Fab 免费 Yanmen Pass `29d5fbe7…`**（P1，已看图：航拍整座关城+山体+长城，243MB）可裁出关楼/城墙段或做渝陕走廊关隘远景；③ **Fab 免费 Dragon Chiwen `b75a455a…`** 鸱吻放城楼正脊；④ 灰砖墙材质：Megascans Brick Wall 系列（搜索命中，材质贴图；需在下载弹窗确认对应格式）+ 现有 `artifacts/scanned`；⑤ 城内街道用现有扫描楼/木门/窗/瓦顶。 | 🟡 有低模城门/城墙 + 实景关城航拍可裁 + 鸱吻/砖材质；🔴 **没有写实永宁门整件**，永宁门重檐城楼+城台需自拼/改造（arch_kit + Shrine roof + forbidden-city-gate 参考）。 |
| 钟楼 + 鼓楼 | mint_xian `chinese-pagoda` / `chinese-palace-hall` / `chinese-temple-pavilion` 作三层楼阁体块/改造；**Dragon Chiwen**（P1）做正脊吻兽；**Weathered Ancient Stone Pillars with Lion Capitals**（P1 `8c85013e…`）做石柱；**Qianlong Incense Burner**（P0 `53ff3567…`）做广场香炉；鼓用 Megascans `Japanese Drum e9fc75f2`、钟用 `Japanese Bell fea26452`（P2 小件）。 | 🟡 有大量中式亭/殿/塔低模 + 写实小件；🔴 无写实钟鼓楼整件（楼体需拼装；金顶/宝顶用现有 arch 套件/程序化）。 |
| 回民街 / 钟鼓楼夜市 | **Megascans Historic Bazaar**：Kettle `268f5b0b…`（P0）、Basket `bdbc2f00…`（P0）、Sack `c8885ad5…`（P0）+ Pot 32/Jug/Lamp/Cabinet/Container/Fan（P1/P2）；**Stone Carved Lion**（P0）街口；**Bamboo Chair** + `chinese-wooden-stool` + `chinese-tea-table` + `ceramic-teapot` 做茶馆/摊前；mint_xian `wooden-market-stall`/`street-food-kiosk`/`night-market-street`；mint_scout `street-food-cart`、`night-market-street`；**red-paper-lantern** + 现有 `07f8fd7d` 灯串。 | 🟢 小件/摊位/灯串最齐的一条街，扫描件+低模+图集可做满；🟡 街屋主体用现有扫描 S1–S3 + mint 铺面排布。 |
| 大雁塔 / 大唐不夜城 | 塔：mint_xian `big-wild-goose-pagoda`（已看图=4 层低模）→ 需改 7 层方形砖塔/加塔刹（或现有 arch_ex Pagoda 改造）；**Stone Lantern** `ac89d8a2…`（P1）+ Megascans Stone Lantern `3435efc6`/`df421cf4`（已有）沿步道成排；**Qianlong Incense Burner** / **Chinese Ding** `76a9c801…`；mint_xian `chinese-palace-hall`/`chinese-buddhist-temple` 做唐风仿古楼阁；mint `chinese-lion-dance` + `red-paper-lantern` + 暖光图集。 | 🟡 低模体量 + 写实石灯/香炉/鸱吻细节；🔴 大雁塔本体需从低模改造为 7 层砖塔，无写实整件；不夜城街区靠现有扫描楼 + 新灯饰排布。 |
| 兵马俑（临潼） | **Terracotta Warrior**（P0 `8144601b…`，CC-BY，已看图写实站俑）+ **Chinese Kneeling Archer Qin Dynasty Raw Scan**（P0 `2c37d9ff…`，已看图跪射俑）+ mint_xian `terracotta-warrior-statue`、`ancient-chinese-warrior`（CC0 低模，补后排/远景）；坑体夯土用现有/扫描黄土材质；坑棚用程序化钢架+现有仓库件；入口可放石狮/香炉。 | 🟢 两件写实兵俑真的可用，阵列 + 低模补位就能成军阵；🔴 无“俑坑大厅/铜车马”整件；夯土材质若需 Megascans 搜 `clay/soil/dirt` 另下。 |
| 渝陕走廊 · 临潼/关隘服务区 | **Yanmen Pass `29d5fbe7…`**（243MB 航拍整景）做关隘远景/山体背景（或裁关城）；Rock Cliff 系列 `22762313`/`e303637d`/`6ae483ea` 做山体；Poly Haven `pine_sapling_medium`/`pine_tree_01`/`shrub_01–04` 做秦岭植被；现有加油站/仓库/龙门吊改服务区；标牌图集生成。 | 🟡 山体/植被/关城远景有素材；🔴 写实隧道口/特大桥/收费站无免费整件（程序化 + 材质）。 |

### 成都（8 地标）
| 地标 | 首推组合 | 评级 / 缺口 |
|---|---|---|
| 春熙路 / 太古里 | 现有 mint 现代楼/商场 + **mint_scout `modern-shopping-mall`、`glass-skyscraper-tower`** 体块；川西低层用现有 asian-shophouse-row / chinese-courtyard-house（CNY 24 已有）；爬墙熊猫/广场雕塑：**mint_scout `giant-panda`**（低模，可放大做 IFS 爬墙熊猫雏形，需重涂/加手脚姿态）或 **Fab HGU_PandaFamily（卡通，P2）**；灯饰 `chinese-lion-dance` + 广告图集。 | 🟡 楼群/低层街区齐；🔴 无写实 IFS 爬墙熊猫（mint panda 只是坐姿低模）→ 需改造/放大，或团队自建熊猫雕塑体。 |
| 宽窄巷子 | 现有 mint `chinese-courtyard-house` ×N + 扫描 S1–S3/木门/旧窗/Shrine 瓦顶 + 灰砖墙材质；**Bamboo Chair**（P0 `7c4080eb…`，已看图写实竹椅）+ **chinese-tea-table** + **chinese-wooden-stool** + **ceramic-teapot**（mint_scout）做露天茶馆；**Stone Lantern** `ac89d8a2…`（P1）；mint_xian `red-paper-lantern` + 现有 `07f8fd7d`；**Chinese Censer** P1 放院落/小祠；**Poly Haven chinese_screen_panels / chinese_cabinet / chinese_console_table** 做室内/檐下陈设。 | 🟢 川西院落/茶馆素材足够拼；🟢 竹椅+茶具已下；🔴 青瓦院墙/砖雕门头无专门整件，靠材质+现有 arch_kit 檐口拼。 |
| 锦里 / 武侯祠 | 祠庙：mint_xian `chinese-buddhist-temple`、`chinese-palace-hall`、`chinese-temple-pavilion` + 现有 chinese-courtyard/restaurant + arch_kit 斗拱 + Shrine 瓦顶；**Qianlong Incense Burner**（P0）+ **Chinese Censer 118** / **Chinese Ding 48**（P1）；**Stone Carved Lion**（P0）×2 门前；**Stone Lantern**；市集用 Historic Bazaar + mint_scout `night-market-street`/`street-food-cart` + 现有木桶/旧炉/陶壶/熏鱼；红墙用程序化砖墙材质/现有红墙（若无可用的红墙贴图）。 | 🟢 祠庙低模+写实香炉/石狮/石灯/摊位小件齐；🔴 写实祠庙大殿仍靠低模+扫描屋面改造。 |
| 安顺廊桥 / 九眼桥 | **诚实结论：mint_scout `covered-wooden-bridge` 只是红色小廊桥低模，不能当安顺廊桥主体**；首推仍走 A 档：现有 `bridges` 套件（虹桥/烟雨廊桥）+ arch_kit 红柱/灰瓦重檐 + 现有扫描瓦顶 + **Fab `Chinese Bridge Ornament 414fafbf…`**（石栏雕饰）+ **Megascans `Japanese Arched Wooden Bridge b52a182a…`**（草堂/引桥）或 **`Japanese Stone Bridge 686407e6`**（九眼桥石拱）+ `red-paper-lantern` 灯串；石墩/桥面用扫描石材。 | 🔴 无写实廊桥整件（本次搜索最大缺口之一）；🟡 有桥栏雕饰/石拱/木拱/瓦顶可拼 A 档；`covered-wooden-bridge` 仅放草堂/小园林。 |
| 天府广场 / 双子塔 | 现有 mint 玻璃塔/现代楼 + **mint_scout `glass-skyscraper-tower`** ×2 对称做双子塔体；广场：Poly Haven `street_lamp_01/02`、`modular_street_seating`、`planter_box_01–03`、`planter_pot_clay`、`potted_plant_01/02`；喷泉无免费整件（未找到 fountain 模型）→ 程序化水池 + 现有水体材质 + 雕塑可用 `chinese-lion-dance`/石狮；地铁出入口可参考 Poly Haven 无 / 用程序化。 | 🟡 塔楼体块+广场街具齐；🔴 双子塔/喷泉/雕塑无写实整件。 |
| 熊猫基地 | **mint_scout `giant-panda` + `giant-panda-cub`**（CC0 低模，已看图：光滑卡通感，**非扫描**）+ **`bamboo-grove-cluster`、`green-bamboo-stalks`、`bamboo-hut`**（低模）+ **Fab `Bamboo Plant` `61c87d49…`**（写实 glb 1.8MB，P1）+ **Megascans `Bamboo Stick` `c87e5220…`** 等（食竹/竹竿，扫描）+ 现有木棚/竹篱/游客；Fab `HGU_PandaFamily` 已看图是卡通拟人，仅文创。 | 🟡 熊猫有低模（可看，但非写实），竹林有写实 glb + 扫描竹竿；🔴 写实大熊猫模型缺口明显（Fab 未找到写实整只）。建议熊猫用 mint 低模 + 重涂/微调毛色，近景靠竹丛/木栈道遮挡。 |
| 环球中心 | 现有 `shopping-mall-building`/`supermarket-building` 放大 + **mint_scout `modern-shopping-mall`** 体块；玻璃穹顶/曲线体量用现有玻璃材质自建或精简；入口广场用 Poly Haven `planter_box_*`/`street_lamp_*`/`fountain` 无；字牌图集生成。 | 🟡 商场体块已有；🔴 无环球中心整件（体量巨大，体块+幕墙+字牌即可识别）。 |
| 杜甫草堂 / 浣花溪 | **mint_scout `bamboo-hut`**（竹棚/茅屋体块）改茅草顶（现有茶棚/茅草材质）+ 现有 chinese-garden-pavilion + arch_ex；**Megascans `Japanese Arched Wooden Bridge b52a182a…`**（P0 写实木拱桥）+ `Japanese Stone Bridge 686407e6`（P1）；**Stone Lantern** `ac89d8a2…`；竹：`bamboo-grove-cluster`/`green-bamboo-stalks` + `Bamboo Plant`；石：Poly Haven `boulder_01`、`rock_moss_set_01/02`；花木：Poly Haven `fern_02`、`shrub_01–04`、`tree_small_02`；茶具：Poly Haven `chinese_tea_table` + mint `ceramic-teapot`。 | 🟢 草堂是低模竹棚 + 写实桥/石灯/竹丛/石头最容易出氛围的一处；🔴 茅草屋无写实整件（现有 B2 木棚改造 + 茅草材质）。 |

### 通用 / 街区补充（跨城）
- **石狮/门口**：Fab `Stone Carved Lion`（写实 P0）×2 + Megascans Komainu ×2 备选 + mint `stone-lion-garden-statue`（远景点位）。
- **香炉/鼎/钟鼓**：Fab Qianlong 香炉（P0）、Chinese Censer 118、Chinese Ding 48、Megascans Incense Burner `f758fb85`、Drum `e9fc75f2`、Bell `fea26452`、Japanese Wooden Lamp `7af31419`。
- **市集/夜市**：Megascans Historic Bazaar（Kettle/Basket/Sack/Pot/Jug/Lamp/Cabinet/Container/Fan）+ 已有 Old Stove/Clay Pitcher/Wooden Barrel/Crate；mint_scout `night-market-street`、`street-food-cart`、`bamboo-steamer`（失败）、`steamed-dumpling`、`bowl-of-ramen`、`wooden-chopsticks`、`carbon-steel-wok`；Poly Haven `chinese_tea_table` 等。
- **茶馆/川味**：Fab Bamboo Chair（写实 P0）+ Poly Haven `chinese_armchair`/`chinese_stool`/`chinese_tea_table`/`chinese_console_table`/`chinese_cabinet`/`chinese_screen_panels`/`chinese_chandelier`/`chinese_commode` + mint_scout `ceramic-teapot`/`chinese-tea-table`/`chinese-wooden-stool`。
- **街具/植被（Poly Haven CC0，§5）**：street_lamp_01/02、exterior_aircon_unit、fire_hydrant、metal_trash_can、modular_street_seating、concrete_road_barrier(_02)、planter_box_01–03、planter_pot_clay、potted_plant_01/02、boulder_01、rock_moss_set_01/02、shrub_01–04、fern_02、pine_sapling_small/medium、pine_tree_01、tree_small_02、jacaranda_tree、lantern_01、wooden_lantern_01、painted_wooden_bench、wooden_picnic_table、folding_wooden_stool、hand_truck、old_tyre、trashbag。
- **桥/车/轨道**：mint_scout `stone-arch-bridge`、`covered-wooden-bridge`、`red-suspension-bridge`、`red-cable-car-gondola`、`monorail-train`、`elevated-metro-station`、`city-commuter-bicycle`、`cycle-rickshaw-pedicab`；Megascans 木拱桥/石桥/桥栏；现有 21 款车可复用。
- **风格化/低模大包（P2，未进 wishlist；除非要整城低模背景）**：Fab `Low Poly Chinese Town - Free Sample (5 Models)` `612561fe-95c6-46e0-94de-e8c0ebbc3aa1`（glb/fbx/obj，0.1MB，低模）、`pagoda and cherry blossom game scene baked` `1053db66-4ab6-4188-9259-067a28a7e7a4`（CC-BY glb，日式樱花塔场景）、`KCISA/KHS` 韩国宫阙/城门（CC-BY 或免费，但**仅 unreal-engine 格式**，Blender 流水线不方便，且是韩式非中式 → 只列作参考，未进 wishlist）。

---

## 四、`fab_wishlist.txt` 使用说明

- **路径**：`C:\code\driver\artifacts\m4_pool\fab_wishlist.txt`（35 行，**P0 12 / P1 23**；全部 Fab 免费，含 Fab 全站免费件 + Megascans $0 扫描件；P2 只在本文档备选，不进 wishlist）。
- **格式**：每行 `uid|标题|卖家|格式|优先级|用途`（UTF-8 无 BOM，LF；标题里的竖线换成 `/` 以免破列）。
- **优先级**：**P0** = 已看图确认的写实整件/不可替代（兵马俑×2、石狮、乾隆香炉、竹椅、Bazaar Kettle/Basket/Sack、木拱桥、Rock Cliff、Komainu、Bamboo Stick）；**P1** = 强烈建议同批下（Bazaar Pot/Jug/Lamp、Second Komainu、石灯、木凳、长凳、Bamboo Stick 备选、石桥/桥栏、Yanmen Pass、石柱、鸱吻、香炉/鼎、竹丛、桥饰、青砖门楼、Bamboo Plant 等）。
- **怎么下**：用**已登录的 Edge** 打开 `https://www.fab.com/listings/<uid>` → **Download** → 弹窗选 `converted files → glb → High`（个别件行位不同，参考 `docs/FAB_SCANS.md` 的 `_raw.glb` 经验）。Megascans 条目搜索里 `isFree=false` 但价格为 **$0**、许可是 Personal/Professional——属免费扫描件，不要被筛选标记误导；**遇到任何显示价格的，停手不要买**。
- **格式注意**：`glb`/`gltf` 可直接用；`fbx`/`obj`/`blender` 需 Blender 导入（Blender 自带 FBX/OBJ；`.blend` 可直接合并）；`converted-files` 在弹窗可选 GLB；仅 `unreal-engine` 的资产（KCISA/KHS 等）不在 wishlist。
- **下载落点建议**：`artifacts/fab_m4/<slug>.glb` + 更新 `docs/FAB_SCANS.md` 台账；**原始件不入库**；拼装成品入 `public/models/` + `SOURCES.md`，并按 AGENTS.md 登记到 `docs/ASSET_SOURCES.md`。
- **许可/署名**：CC-BY 件必须在 `SOURCES.md`/`ASSET_SOURCES.md` 写清作者、标题、URL、许可并署名（如 Pixol3d、Arqueomodel3D、artfletch、JordanFry3D 等）；Fab Standard 免费件可作游戏资产但**不得单独转售/再分发原始素材**；CC0（mint.gg / Poly Haven）无需署名但建议留出处。仅非商业原型，商业发行前复核。
- **大小**：wishlist 不写大小（避免误导），大小线索见 §1.1/§2；特别注意 `Yanmen Pass` 243MB OBJ、`Stone Carved Lion`/`Bamboo Chair`/`Stone Lantern` 的源文件 100–500MB 级，**只下 glb High 并尽快降采样**；已下文件总计可控在 ~1–2 GB 内。

---

## 五、Poly Haven（CC0）候选 — `https://api.polyhaven.com/assets?t=models` 实测可达（522 个模型）

> 许可：**CC0**；网页 `https://polyhaven.com/a/<id>`；文件 API `https://api.polyhaven.com/files/<id>`（gltf/blend/fbx + 贴图，自选分辨率）。全部未下载（artifacts 未占空间），由 lead/地标/世界 agent 按需取。**没找到合适的喷泉/中式雕塑/路灯以外的交通件**（fountain 命中为 0；statue 多为欧美/抽象）。

| 素材 id | 中文名/说明 | 用途 | 链接 |
|---|---|---|---|
| `chinese_armchair` | 中式圈椅/扶手椅（木，2675 tris） | 宽窄巷子/锦里茶馆、老街室内 | [polyhaven.com/a/chinese_armchair](https://polyhaven.com/a/chinese_armchair) |
| `chinese_cabinet` | 中式木柜（15668 tris） | 茶馆/铺面陈设 | [polyhaven.com/a/chinese_cabinet](https://polyhaven.com/a/chinese_cabinet) |
| `chinese_chandelier` | 中式木吊灯/宫灯（7828 tris） | 茶馆/老字号室内暖光 | [polyhaven.com/a/chinese_chandelier](https://polyhaven.com/a/chinese_chandelier) |
| `chinese_commode` | 中式条案/几（6775 tris） | 厅堂/铺面 | [polyhaven.com/a/chinese_commode](https://polyhaven.com/a/chinese_commode) |
| `chinese_console_table` | 中式供桌/条案（13648 tris） | 祠庙/茶馆/门厅 | [polyhaven.com/a/chinese_console_table](https://polyhaven.com/a/chinese_console_table) |
| `chinese_screen_panels` | 中式屏风（784 tris） | 茶馆/宽窄巷子院落 | [polyhaven.com/a/chinese_screen_panels](https://polyhaven.com/a/chinese_screen_panels) |
| `chinese_sofa` | 中式罗汉床/榻（704 tris） | 茶馆/厅堂 | [polyhaven.com/a/chinese_sofa](https://polyhaven.com/a/chinese_sofa) |
| `chinese_stool` | 中式方凳（1090 tris） | 回民街/茶馆/摊位 | [polyhaven.com/a/chinese_stool](https://polyhaven.com/a/chinese_stool) |
| `chinese_tea_table` | 中式茶桌（2508 tris） | 盖碗茶馆核心 | [polyhaven.com/a/chinese_tea_table](https://polyhaven.com/a/chinese_tea_table) |
| `street_lamp_01` | 街道路灯（30610 tris） | 解放碑/春熙路/回民街主街灯 | [polyhaven.com/a/street_lamp_01](https://polyhaven.com/a/street_lamp_01) |
| `street_lamp_02` | 街道路灯二（20338 tris） | 同上，交替 | [polyhaven.com/a/street_lamp_02](https://polyhaven.com/a/street_lamp_02) |
| `exterior_aircon_unit` | 空调外机（18986 tris） | 洪崖洞/山城居民楼/老街立面细节 | [polyhaven.com/a/exterior_aircon_unit](https://polyhaven.com/a/exterior_aircon_unit) |
| `fire_hydrant` | 消防栓（86316 tris） | 已下过同款？可复用/换色 | [polyhaven.com/a/fire_hydrant](https://polyhaven.com/a/fire_hydrant) |
| `metal_trash_can` | 金属垃圾桶（13960 tris） | 广场/步行街 | [polyhaven.com/a/metal_trash_can](https://polyhaven.com/a/metal_trash_can) |
| `modular_street_seating` | 模块化街道座椅（25156 tris） | 春熙路/解放碑/天府广场 | [polyhaven.com/a/modular_street_seating](https://polyhaven.com/a/modular_street_seating) |
| `concrete_road_barrier` | 混凝土防撞墩（80776 tris） | 高架/立交/施工 | [polyhaven.com/a/concrete_road_barrier](https://polyhaven.com/a/concrete_road_barrier) |
| `concrete_road_barrier_02` | 混凝土防撞墩二（42578 tris） | 同上 | [polyhaven.com/a/concrete_road_barrier_02](https://polyhaven.com/a/concrete_road_barrier_02) |
| `planter_box_01` | 木花箱（8094 tris） | 商圈/步行街花箱 | [polyhaven.com/a/planter_box_01](https://polyhaven.com/a/planter_box_01) |
| `planter_box_02` | 木花箱二（10944 tris） | 同上 | [polyhaven.com/a/planter_box_02](https://polyhaven.com/a/planter_box_02) |
| `planter_box_03` | 木花箱三（13112 tris） | 同上 | [polyhaven.com/a/planter_box_03](https://polyhaven.com/a/planter_box_03) |
| `planter_pot_clay` | 陶土花盆（3080 tris） | 街角/店铺门口 | [polyhaven.com/a/planter_pot_clay](https://polyhaven.com/a/planter_pot_clay) |
| `potted_plant_01` | 盆栽植物（96030 tris） | 商圈/茶馆 | [polyhaven.com/a/potted_plant_01](https://polyhaven.com/a/potted_plant_01) |
| `potted_plant_02` | 盆栽植物二（69806 tris） | 同上 | [polyhaven.com/a/potted_plant_02](https://polyhaven.com/a/potted_plant_02) |
| `boulder_01` | 苔藓巨石（123976 tris） | 草堂溪边/洪崖洞山脚/Rock Cliff 补位 | [polyhaven.com/a/boulder_01](https://polyhaven.com/a/boulder_01) |
| `rock_moss_set_01` | 苔石组（63127 tris） | 草堂/锦里/假山 | [polyhaven.com/a/rock_moss_set_01](https://polyhaven.com/a/rock_moss_set_01) |
| `rock_moss_set_02` | 苔石组二（57647 tris） | 同上 | [polyhaven.com/a/rock_moss_set_02](https://polyhaven.com/a/rock_moss_set_02) |
| `shrub_01` | 灌木（282224 tris） | 立交/公园/街边绿化 | [polyhaven.com/a/shrub_01](https://polyhaven.com/a/shrub_01) |
| `shrub_02` | 灌木二（52317 tris） | 同上 | [polyhaven.com/a/shrub_02](https://polyhaven.com/a/shrub_02) |
| `shrub_03` | 灌木三（16955 tris） | 同上 | [polyhaven.com/a/shrub_03](https://polyhaven.com/a/shrub_03) |
| `shrub_04` | 灌木四（47813 tris） | 同上 | [polyhaven.com/a/shrub_04](https://polyhaven.com/a/shrub_04) |
| `fern_02` | 蕨类（6232 tris） | 草堂/竹林下地被 | [polyhaven.com/a/fern_02](https://polyhaven.com/a/fern_02) |
| `pine_sapling_small` | 小松苗（398144 tris） | 渝陕走廊/草堂/山体 | [polyhaven.com/a/pine_sapling_small](https://polyhaven.com/a/pine_sapling_small) |
| `pine_sapling_medium` | 中松苗（9784670 tris） | 山体/公路绿化（高模，慎用） | [polyhaven.com/a/pine_sapling_medium](https://polyhaven.com/a/pine_sapling_medium) |
| `pine_tree_01` | 松树（17427094 tris） | 秦岭/山体远景（极高模，建议 instancing/降面） | [polyhaven.com/a/pine_tree_01](https://polyhaven.com/a/pine_tree_01) |
| `tree_small_02` | 小乔木（4652585 tris） | 街道/公园（高模） | [polyhaven.com/a/tree_small_02](https://polyhaven.com/a/tree_small_02) |
| `jacaranda_tree` | 蓝花楹（312356 tris） | 成都/重庆行道树（可换色） | [polyhaven.com/a/jacaranda_tree](https://polyhaven.com/a/jacaranda_tree) |
| `lantern_01` | 旧金属提灯（33902 tris） | 夜市/古镇灯饰（暖光） | [polyhaven.com/a/lantern_01](https://polyhaven.com/a/lantern_01) |
| `wooden_lantern_01` | 木灯笼（8321 tris） | 老街/回民街/大唐不夜城 | [polyhaven.com/a/wooden_lantern_01](https://polyhaven.com/a/wooden_lantern_01) |
| `painted_wooden_bench` | 彩漆木长凳（630 tris） | 茶馆/街边/摊位 | [polyhaven.com/a/painted_wooden_bench](https://polyhaven.com/a/painted_wooden_bench) |
| `wooden_picnic_table` | 木野餐桌（10210 tris） | 草堂/公园 | [polyhaven.com/a/wooden_picnic_table](https://polyhaven.com/a/wooden_picnic_table) |
| `folding_wooden_stool` | 折叠木凳（6324 tris） | 摊主/茶馆加座 | [polyhaven.com/a/folding_wooden_stool](https://polyhaven.com/a/folding_wooden_stool) |
| `hand_truck` | 手推货车（13220 tris） | 回民街/市场摊位 | [polyhaven.com/a/hand_truck](https://polyhaven.com/a/hand_truck) |
| `old_tyre` | 旧轮胎（2880 tris） | 修车摊/ roadside 小景 | [polyhaven.com/a/old_tyre](https://polyhaven.com/a/old_tyre) |
| `trashbag` | 垃圾袋（4482 tris） | 街角小景 | [polyhaven.com/a/trashbag](https://polyhaven.com/a/trashbag) |

---

## 六、数据文件与方法（可复现）

- **搜索**：headless Edge（`artifacts/edge_scout`，端口 9222，本机空闲）+ `artifacts/cdp.py evalfileto` 在页面内 `fetch`：
  - Megascans：`/i/listings/search?seller=Quixel+Megascans&q=<kw>&count=24`（**117** 个关键词：A 组 59 + B 补充 58；原始 `search_ms_a/b.json`）。
  - 全站免费：`/i/listings/search?q=<kw>&is_free=true&count=48`（**187** 次查询：A 组主清单 59 + C 定向 48+30 + D 补充 50；`search_fab_a/c1/c2/d.json`；另有一次早期 B 批次超时未计入）。
  - 合并去重后 **3086** 条 listing，**304** 次查询；原始 `artifacts/m4_pool/search_raw.json`（含每查询 uid 列表 + 每项 uid/title/seller/isFree/price/licenses/formats(含大小区间)/category/tags(描述线索)/thumb）。**搜索 API 不返回独立 description 字段**：表中「描述线索」= category + tags（已在 raw items 保存 `tags`、`category`、`formats`、`thumb`）；详细描述需打开素材页。
- **筛选**：`is_free=true` 或 `startingPrice.price=0`；剔除 `productType` 非 3D 模型（材质/VFX/教程/脚本）；剔除纯 UE-only（无 glb/fbx/obj/blend）的资产出 wishlist（仍可参考）。
- **看图验证**：下载 58 张精选缩略图到 `artifacts/m4_pool/thumbs/<uid>.jpg`，用 `read_image` 实际查看了：Terracotta Warrior、Kneeling Archer、Yanmen Pass、Stone Carved Lion、Qianlong Incense Burner、Bamboo Chair、HGU_PandaFamily、Chinese lantern、Stone Lantern、Dragon Chiwen、Chinese Censer 118、Daoist Alchemy Furnace + mint 的 big-wild-goose-pagoda、giant-panda、covered-wooden-bridge、monorail-train、terracotta-warrior-statue、chinese-palace-hall、street-food-cart。**看图更正了 4 条判断**（Yanmen Pass 是航拍整景、HGU 熊猫是卡通拟人、Chinese lantern 缩略图是插画、Daoist furnace 是奇幻发光风格），均已在表中标注并调级。
- **mint.gg**：索引 `artifacts/ue/mint_models.json`（9,291 条 slug→url/img）；按 panda/bamboo/bridge/cable/gondola/monorail/tram/subway/skyscraper/mall/food/tea/lantern/statue/bicycle/rickshaw 等正则筛选；下载到 `artifacts/m4_pool/mint_scout/`（不重复 mint_xian 的 20 件）；`glTF` 魔数校验；清单 `mint_scout_manifest.json`（slug/title/用途/优先级/字节/预览/许可=CC0）。失败：`bamboo-steamer`（端点返回 HTML/非 GLB，~22.9KB）。
- **Poly Haven**：`artifacts/m4_pool/polyhaven_models.json`（522 个模型原始元数据）；过滤出中文家具/街具/灯具/岩石/植被/花箱等 40 条推荐（§5）；未下载，全 CC0。
- **未改任何游戏源码、未跑 UE/Blender、未 git commit 其他文件**；headless Edge 在收尾时已杀（仅 `edge_scout` profile 的 msedge），`artifacts/edge_scout` 已删；`artifacts/` 不入库。

## 七、缺口清单（建议 lead 补搜方向）

1. **写实重庆来福士/洪崖洞/长江索道塔/盘龙立交**：Fab 全站免费无；可尝试 Sketchfab（需登录）、BlenderKit 免费档、或接受 A 档拼装。
2. **写实西安永宁门/钟楼/鼓楼/大雁塔整件**：Fab 免费未找到；目前最好的是 mint_xian 低模 + Yanmen Pass 裁切 + 自拼。可搜 `Xi an bell tower`、`Drum Tower Xi an`、`Giant Wild Goose Pagoda`（带空格）在 Fab/Sketchfab。
3. **写实大熊猫/单轨列车/安顺廊桥/环球中心**：mint.gg 均只有低模；写实熊猫是明显缺口（`HGU_PandaFamily` 是卡通，`giant-panda` 光滑低模）。
4. **写实中式祠庙殿堂/城楼屋顶**：mint 低模只够体块；仍依赖现有 arch_kit/arch_ex 自建 + Shrine 瓦顶扫描件 + 新下的鸱吻/石柱/香炉做细节。
5. **Bazaar 扩展与材质**：Historic Bazaar 同系列还有更多 Pot/Jug/Rug/Food（本次只取核心 9 件）；砖墙/红墙/夯土属材质贴图集（Megascans 搜 Brick Wall/Red Wall/Clay），下载弹窗格式选材质时另处理，不占模型 wishlist。
