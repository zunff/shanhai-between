# 《山海之间》OFL 字体替换方案（已实施 · 2026-12-21 12:50）

> 日期：2026-12-21 · 负责人：font-scout（task-17）· **实施：font-switch（task-18，2026-12-21 12:50）· 状态：已实施并全量验证（源码/脚本已切换、7 脚本重拍、逐屏校验、截图/文档同步；结果见文末 §10）**。
> 本任务只新增了 `unreal/ThirdParty/Fonts/**`、`docs/FONT_PLAN.md`、`artifacts/fonts/**`（后者被 `.gitignore` 忽略）；未改动任何源码、脚本、现有文档，未构建、未运行 UE，未 git 提交。
> 本文所有 UE 行为来自 UE 5.9 源码阅读；字宽/覆盖/基线为 fontTools + HarfBuzz + Pillow 对字体文件的离线实测；**最终观感与排版必须按 §6 实机截图验收**。

---

## 0. 结论速览

| 槽位（ShanhaiUI.cpp） | 现状（Windows 版权字体） | 推荐替换（本仓库 `unreal/ThirdParty/Fonts/`） | 大小 | 许可 |
|---|---|---|---:|---|
| `FontRegular` | `msyh.ttc`（微软雅黑 Regular） | **`NotoSansSC-Regular.ttf`**（Noto Sans SC Regular 400，静态 TTF，v2.004-H2） | 10,540,644 B | SIL OFL 1.1 |
| `FontBold` | `msyhbd.ttc`（微软雅黑 Bold） | **`NotoSansSC-Bold.ttf`**（Noto Sans SC Bold 700，静态 TTF，v2.004-H2） | 10,530,408 B | SIL OFL 1.1 |
| `FontDisplay` | `simkai.ttf`（楷体） | **`LXGWWenKai-Regular.ttf`**（霞鹜文楷 LXGW WenKai Regular 400，v1.530） | 25,928,940 B | SIL OFL 1.1 |
| `FontNumeric` | `msyhbd.ttc`（微软雅黑 Bold） | **`NotoSansSC-Bold.ttf`**（复用上表 Bold 同一文件） | —（不重复占体积） | SIL OFL 1.1 |
| **合计** | 4 个文件共 58,113,428 B（55.42 MiB） | **3 个字体文件共 46,999,992 B（47.00 MB / 44.82 MiB）**；连同 OFL/README/SHA256 共 47,034,570 B | **−11,113,436 B（−10.60 MiB）** | 全部 OFL |

**三句话结论**

1. **正文/粗体/数字用 Noto Sans SC 静态 Regular + Bold**：Google Fonts 官方静态 TTF，覆盖源码全部 UI 字符（任务基线 763 字符；含并行货损改动的 847 字符快照同样 0 缺字；还补上了当前雅黑缺失的 `✓` 与货损新增的 `⇒`/`≥`/`−`）；Bold 700 在 500/600/700/900 里墨量最接近雅黑 Bold（中文 −8%~−17%，数字 −0.1%）；数字较雅黑窄 4–5%，对结算/HUD 更安全。
2. **Display 选霞鹜文楷 LXGW WenKai Regular，而不是 Noto Serif SC Bold**：霞鹜文楷是楷体骨架，和当前 SimKai 的气质/字重最接近，中文等宽不变，`·` 为窄点（0.35em），基线预测仅上移 0.072em（104px ≈ −7.5px）、行高 +3.8%；思源宋体 Bold 属宋体/明朝体，墨量约 2 倍、基线下移 0.151em（104px ≈ +15.7px）、行高 +25.9%，是「重做标题设计」而非平滑替换。同仓库 `LXGWWenKai-Medium.ttf`（25.80 MB）可作备选（仅换文件名）。
3. **唯一明确的横向溢出风险是 `ShanhaiUI.cpp` L372 的底部提示行**（FontRegular 10.5px，x=720 起，含 12 个 `·`）：654.9px → 692.3px（+37.5px），终点从 x≈1375 推到 x≈1412，越过 1408 安全线、距 1440 仅剩 28px。最简处理：只把该行（及实机中贴边的 Regular/Bold 文案）里 `·` 两侧空白收紧（`\s*·\s*` → `·`，Noto 全角点自带留白）→ 626.5px，反而比现在短 28px。**不要对 `FontDisplay`（霞鹜文楷）文案做此替换**，它是窄点，收紧会过挤。
4. **合规关键一步**：`DefaultGame.ini` L29 的 `+DirectoriesToAlwaysStageAsNonUFS=(Path="Fonts")` 会**整目录**暂存 `unreal/Content/Fonts/`。该目录当前还留着旧的 `msyh.ttc/msyhbd.ttc/simkai.ttf/simhei.ttf`（已被 `.gitignore` 忽略但仍在磁盘上）。切换脚本必须**先清旧文件再复制 OFL 字体**，否则旧版权字体仍会进包（见 §4.2/§4.3 清理片段与 §6.3 校验）。打包后还必须把 OFL 文本随包附带（`NOTICES.txt` 由 UAT 每次用引擎 FreeType 声明覆盖，必须在其后追加，见 §4.4）。

**交付物**

- `unreal/ThirdParty/Fonts/`：3 个原样 TTF + `OFL.txt`（汇总许可）+ `NotoSansSC-OFL.txt` + `LXGWWenKai-OFL.txt` + `README.md` + `SHA256SUMS.txt`（8 个文件，47,034,570 B）。
- `docs/FONT_PLAN.md`（本文）。
- `artifacts/fonts/`（**不入库**）：`preview-01-display.png`、`preview-02-ui-context.png`、`preview-03-metrics.png` + `_work/`（分析脚本、下载的候选、字体元数据 JSON）+ `_pydeps/`（临时装的 fontTools/uharfbuzz，不改系统环境）。

---

## 1. 现状盘点

> **行号说明**：本文基线行号取自 2026-12-21 11:17 工作区。并行「货损系统」改动已使 `ShanhaiUI.cpp` 在字体块之前增加 1 行（截至 11:50：字体块在 **L98–L101**（原 L97–L100）、L372→**L373**、L324→**L325**、L276→**L277** 等 `Text` 行整体 +1，且合入前可能继续变化）。修改时请以**行内文本/符号**定位，不要只认行号；`run-ue.ps1` / `package.ps1` / `DefaultGame.ini` / `.gitignore` 行号未变。

### 1.1 运行时字体加载与随包路径

| 位置 | 现状 | 结论 |
|---|---|---|
| `unreal/Source/Shanhai/ShanhaiUI.cpp` L89–102 `SShanhaiOverlay::Construct` | `Dir = ProjectContentDir()/Fonts`；`Make(File)` = `MakeShared<FStandaloneCompositeFont>(FName("Regular"), Dir/File, EFontHinting::Default, EFontLoadingPolicy::LazyLoad)`；L97 `FontRegular=Make("msyh.ttc")`、L98 `FontBold=Make("msyhbd.ttc")`、L99 `FontDisplay=Make("simkai.ttf")`、L100 `FontNumeric=Make("msyhbd.ttc")` | 仅这 4 行需要改；全部 194 处 `Text(...)` 都经 `FontOf(F,Size)` 取 `FName("Regular")`（L133–137），不用改。`ShanhaiUI.h` 只持有 4 个 `TSharedPtr<FStandaloneCompositeFont>`，不用改。 |
| `run-ue.ps1` L32–43 | 从 `C:\Windows\Fonts` 复制 `msyh.ttc/msyhbd.ttc/simkai.ttf/simhei.ttf` 到 `unreal/Content/Fonts` | 改为从 `unreal\ThirdParty\Fonts` 复制 OFL 资产 + 清理旧文件。 |
| `package.ps1` L15–20 | 同样从 Windows\Fonts 补齐 `unreal/Content/Fonts` | 同上；并在 UAT 成功后追加许可（§4.4）。 |
| `unreal/Config/DefaultGame.ini` L29 | `+DirectoriesToAlwaysStageAsNonUFS=(Path="Fonts")` | **无需改**：已把 `unreal/Content/Fonts/` 整目录以 NonUFS 方式暂存到 `<包>/Shanhai/Content/Fonts/`，TTF 与许可文本都会随包。 |
| `.gitignore` L28–29、L35 | `unreal/Content/Fonts/` 忽略；`artifacts/` 忽略；`unreal/ThirdParty/Fonts`、`docs/FONT_PLAN.md` **未被忽略**（已用 `git check-ignore -v` 验证） | **无需改**。字体本体进 `unreal/ThirdParty/Fonts/` 提交；运行期副本 `unreal/Content/Fonts/` 与 `artifacts/` 仍不入库。 |
| 现有打包产物（切换前证据） | `artifacts/package/Windows/Manifest_NonUFSFiles_Win64.txt` 列出 `Shanhai/Content/Fonts/{msyh.ttc,msyhbd.ttc,simhei.ttf,simkai.ttf}` 4 个字体；`artifacts/package/Windows/NOTICES.txt` 仅有 FreeType 声明 | 证明现包确实在再分发 4 个版权字体（其中 `simhei.ttf` 运行时 UI 根本没用到，却因整目录暂存被带入包）；换字体后既合规又少带 9.7MB。 |

`Text(...)` 的实现（L143–150）用 `TextW = Measure(Str, FI)`，`PX = X − TW*Align`（0 左/0.5 中/1 右），`MakeText(..., PG(PX, Y, TW+8, Size*1.9), ...)`。所以：

- 文本实际宽度 = `Measure(Str, FI)`，与本文的「候选 px」对应；`TW+8` 只是绘制框宽度，不会裁切文字。
- 右对齐/居中文本的基准点是 X；宽度变化会让右对齐文本向左生长、居中文本向两侧对称生长。
- 垂直位置只给 `Y`（顶）+ 字体自身度量决定基线（见 §2.6），改字体会带来垂直位移。

### 1.2 本机中文字体盘点（`C:\Windows\Fonts`）

| 文件 | 大小 (B) | 字体 / 版本 / 许可 | 可用性 |
|---|---:|---|---|
| `NotoSansSC-VF.ttf` | 17,773,244 | Noto Sans SC 可变字体；`Version 2.04;241114210130;non-release`；name13 声明 SIL OFL 1.1、fsType 0；name0 `© 2014-2021 Adobe ... Reserved Font Name 'Source'`；PS 名 **`NotoSansSC-Thin`**；`fvar` 轴 `wght 100–900`、**默认 100**；实例 Thin/Light/DemiLight/Regular/Medium/Bold/Black；31,036 字形、30,890 cmap | **不建议直接使用**：Slate 不读 `wght` 轴，FreeType 只取默认实例 → 实际渲染为 **Thin 100**，无法得到 Regular/Bold。且是 Windows 预装的 `non-release` 版。 |
| `NotoSerifSC-VF.ttf` | 25,129,160 | Noto Serif SC 可变字体；`Version 2.02;241114204558;non-release`；OFL 1.1、fsType 0；PS 名 **`NotoSerifSC-ExtraLight`**；`fvar` 轴 `wght 200–900`、**默认 200**；实例 ExtraLight/Light/Regular/Medium/SemiBold/Bold/Black；31,058 字形、30,928 cmap | 同上：默认渲染为 **ExtraLight 200**；不可用于 display 替换。 |
| `msyh.ttc` / `msyhbd.ttc` / `msyhl.ttc` | 19,704,352 / 16,883,552 / 12,189,612 | Microsoft YaHei（微软雅黑）v6.31 | 版权字体，不可再分发；当前 Regular/Bold/Numeric 来源。 |
| `simkai.ttf` / `simhei.ttf` / `simsun.ttc` / `Deng*.ttf` 等 | 11,779,732 / 9,745,792 / … | 中易楷体/黑体/宋体、等线等 | 版权字体，不可再分发；当前 Display 来源（simkai）。`simhei` 运行时未用、仅被旧复制列表带入。 |

结论：本机除 Windows 预装的 Noto **可变**字体外，没有其他 OFL 中文字体；而 VF 在 UE 5.9 Slate 下不可按字重选取，所以必须引入**静态字重**。Google Fonts 官方 CDN（`fonts.gstatic.com`）与 GitHub（经本机 relay）均可下载，已取得官方静态 TTF 与官方 OFL 文本（来源/哈希见 `unreal/ThirdParty/Fonts/README.md` §3）。

---

## 2. UE 5.9 Slate 独立字体支持核查（源码结论）

源码根：`C:\Users\zunff\Epic Games\UE_5.9\Engine\Source\Runtime\SlateCore\`（下称 `SlateCore/`）。以下行号为该版本实测。

### 2.1 加载路径与格式支持：TTF / OTF / TTC 都支持，静态 TTF 最稳

- `FStandaloneCompositeFont`（`Public/Fonts/CompositeFont.h` L495–511）继承 `FCompositeFont`；构造时把单个文件放进 `DefaultTypeface`（L443–450 / L503–506），typeface 名由调用方给（本项目为 `FName("Regular")`）。
- `FFontData` 保存 `FontFilename / Hinting / LoadingPolicy / SubFaceIndex`（`CompositeFont.h` L153–156、L248–290；`Private/Fonts/CompositeFont.cpp` L125–138）。`SubFaceIndex` 默认 0，`FStandaloneCompositeFont` 构造函数**不暴露**它 → TTC/OTC 只会取 face 0。
- `FCompositeFontCache::GetFontFace`（`Private/Fonts/FontCacheCompositeFont.cpp` L695–749、L840）在 `LazyLoad` 时把整个文件读入内存（`FFileHelper::LoadFileToArray`），再用 `IsFontFileName || IsFontFileData` 检查，随后交给 `FFreeTypeFace`：
  - 后缀白名单（L123–126）：`.ttf .ttc .otf .otc .woff .woff2`；
  - 魔数嗅探（L128–135）：`00 01 00 00`（TrueType）、`OTTO`（CFF OpenType）、`ttcf`（TTC/OTC）、`wOFF`、`wOF2`；
  - `FT_New_Memory_Face`（`FontCacheFreeType.cpp` L455；流式为 `FT_Open_Face` L501），失败会 ensure 并置空 face。
- 本项目拟用的 3 个文件均为 `00 01 00 00` 的 TrueType 静态 TTF（单 face），天然命中白名单；**不采用 TTC/OTC**，避免 face 0 取错。OTF（CFF）由 FreeType 支持、魔数 `OTTO` 亦在白名单内，但无必要改用 OTF。

### 2.2 可变字体：不支持轴选择/命名实例（不可直接用本机 VF）

- 整个 `SlateCore` 中没有 `FT_Get_MM_Var` / `FT_Set_Var_*` / `FT_Set_Named_Instance` / `FT_Set_Var_Design_Coordinates` 等调用（全文检索仅见 `FT_New_Memory_Face`、`FT_Open_Face` 等固定 face 加载）。
- 因此 FreeType 加载 VF 时只得到默认实例：本机 `NotoSansSC-VF.ttf` → **Thin 100**；`NotoSerifSC-VF.ttf` → **ExtraLight 200**。`FSlateFontInfo` 也没有 wght 轴/字重参数。
- 结论：**必须用静态字重 TTF**（Regular 400 / Bold 700 各一个文件，分别映射到不同槽位）。

### 2.3 字重选择与合成粗体：没有自动粗体，Bold 必须是独立文件

- `FSlateFontInfo`（`Public/Fonts/SlateFontInfo.h` L161–187）字段为 `CompositeFont/FontObject`、`OutlineSettings`、`TypefaceFontName`、`Size`、`LetterSpacing`、`FontFallback`，**没有 Weight/Bold 标志**；`USlateFontInfo` 的 `TypefaceFontName` 只是同 typeface 内的名字键。
- 本项目 4 个角色都是独立 `FStandaloneCompositeFont`，各自只有一个 `"Regular"` typeface 条目；`FontOf` 永远传 `FName("Regular")`。
- FreeType 字形加载 flags 仅追加 `FT_LOAD_COLOR`、`FT_LOAD_NO_BITMAP` 与 hinting 目标（`SlateFontRenderer.cpp` L58–83 `AppendGlyphFlags`）；**没有** `FT_LOAD_EMBOLDEN` / `FT_Outline_Embolden` / 合成粗体逻辑。`OutlineSettings` 只是描边（本项目未用）。
- 结论：`FontRegular`、`FontBold`、`FontNumeric` 要各自 `Make(...)` 指向对应静态字重文件（`FontBold` 与 `FontNumeric` 可指向同一 `NotoSansSC-Bold.ttf`）；Slate 不会替你把 Regular 加粗。

### 2.4 缺字回退：独立字体没有系统字体回退；打包版连 last-resort 都没有

- `FCompositeFont` 有 `FallbackTypeface`（`CompositeFont.h` L464–466），但 `FStandaloneCompositeFont` 构造后为空；`FCompositeFontCache::GetFontDataForCodepoint`（`FontCacheCompositeFont.cpp` L611–693）只在 typeface/subtypeface 间查找，找不到就落到默认 typeface 再碰运气。
- `FSlateFontRenderer::GetFontFaceForCodepoint`（`SlateFontRenderer.cpp` L355–418）：若码位 glyph index 为 0，仅当 `FLegacySlateFontInfoCache::IsLastResortFontAvailable()` 时尝试 `Engine/Content/SlateDebug/Fonts/LastResort.ttf`（L388–409）；而 `LegacySlateFontInfoCache.cpp` L49–53 明确 `bIsLastResortFontAvailable = !FPlatformProperties::RequiresCookedData() && FileExists(...)` → **打包后的 cooked 独立游戏不可用**。此路径是旧版遗留，不应用于本项目的自定义字体。
- 结论：**缺字不会回退到微软雅黑/系统字体**，必须保证所选字体覆盖所有 UI 文案。实测见 §3.5：候选全部覆盖；当前雅黑反而缺 `✓`（U+2713，`ShanhaiUI.cpp` L663 航程打勾用 FontBold），楷体缺 `¥/²/✓`。

### 2.5 塑形与宽度测量：中文+拉丁默认走 kerning-only；不会启用 `pwid` 等替代字形

- 默认 `Slate.DefaultTextShapingMethod = Auto`（`FontCache.cpp` L58–63、L108–116）。`FSlateTextShaper::PerformTextShaping`（`SlateTextShaper.cpp` L147–285）：`Auto` 只有在文本含 RTL、组合附加符、复杂脚本（印度系/泰/高棉等）或代理对时才转 HarfBuzz 全塑形（L155–274）；**中文 + ASCII/全角标点不属于这些范围 → 实际走 `PerformKerningOnlyTextShaping`**（L336+）：逐字符 `FT_Get_Char_Index` + FreeType 步进 + `FT_Get_Kerning`。
- 即便走 HarfBuzz 全塑形，启用的特性也只有 `kern`（字体有 kerning 时）与 `liga`（无字距扩展时）（L734–777）→ 不会启用 `pwid`/`hwid`/`chws` 等，字形步进取字体默认 cmap/hmtx。
- 结论：宽度按**默认字形的 hmtx 步进 + kerning** 计算即可（本文用 uharfbuzz 默认 `kern+liga` 与 fontTools 双重核对；Pillow `getlength` 同值）。Noto Sans SC 的 `·` 默认就是 **1.0em 全角**，没有可依赖的窄点替代。

### 2.6 垂直布局：首行基线 = Y + (hhea.ascent + lineGap) × 字号；行高 = (asc − desc + gap) × 字号

- `ElementBatcher.cpp` L1442：`Y = PosY − Entry.VerticalOffset + ((MaxHeight + Entry.GlobalDescender) * InvBitmapRenderScale)`；`SlateTextShaper.cpp` L318–320 取 `TextBaseline = GetDescender(...)`、`MaxHeight = GetScaledHeight(...)`；`GetDescender/GetAscender/GetScaledHeight` 见 `FontCacheFreeType.cpp` L258–301（Metrics 布局用 `InFace->ascender/descender/height`，即 hhea 值）；`SlateFontRenderer.cpp` L224–242 `GetBaseline` 返回 descender。
- 推导：单行文本首行基线距 `Y`（顶）的距离 = `MaxHeight + GlobalDescender` = `height + descender` = **hhea.ascent + lineGap**（× 字号）。`FStandaloneCompositeFont` 未用 `FSlateFontInfo.FontObject` 的 ascent/descent override（`FontUtils.cpp` L12–17，本项目的 `FontObject` 为空），所以完全由字体 hhea 指标决定。
- 结论：换字体会改变 (a) 每个字形相对 `Y` 的垂直位置（基线位移 = Δ(asc+gap)×字号）；(b) 行高（多行/换行时行距）；(c) 文本在按钮/胶囊/行背景中的视觉居中。**Noto 各字重度量完全一致、霞鹜 Regular/Medium 完全一致**，同族混排不会彼此错位；位移只相对旧版字体的位置、手绘边框/图标/分隔线。预测值见 §3.7，验收见 §6。

### 2.7 小结表

| 问题 | 结论 | 源码依据 |
|---|---|---|
| TTF / OTF / TTC 支持？ | 都支持；TTC 只取 face 0；本项目用单 face 静态 TTF | `FontCacheCompositeFont.cpp` L123–135、L719–747；`FontCacheFreeType.cpp` L455/L501 |
| 可变字体？ | 不支持选轴/命名实例，只渲染默认实例（本机 VF = Thin / ExtraLight） | 无 `FT_Get_MM_Var`/`FT_Set_Var_*` 调用；字体 `fvar` 实测 |
| 自动粗体 / 按 weight 选字？ | 无；Bold/Numeric 必须指向独立静态字重文件 | `SlateFontInfo.h` L161–187；`SlateFontRenderer.cpp` L58–83 |
| 缺字回退系统字体？ | 不会；打包版没有可用 last-resort | `FontCacheCompositeFont.cpp` L611–693；`SlateFontRenderer.cpp` L388–409；`LegacySlateFontInfoCache.cpp` L49–53 |
| 字宽怎么算？ | 中文/拉丁 UI 文本走 kerning-only；默认 hmtx + kern；不启用 `pwid` | `SlateTextShaper.cpp` L155–282、L336+、L734–777 |
| 垂直位置怎么算？ | 首行基线 = Y + (hhea.ascent+lineGap)×Size；行高 = (asc−desc+gap)×Size | `ElementBatcher.cpp` L1442；`SlateTextShaper.cpp` L318–320；`FontCacheFreeType.cpp` L258–301 |

---

## 3. 候选评估与实测数据

### 3.1 文件与版本（fontTools 读取 name/OS2/fvar/hhea）

| 文件 | 字体名 / 风格（name 1/2） | 版本（name 5） | 字重 | 字形 / cmap | UPM | fsType | hhea asc/desc/gap (em) | 大小 (B) |
|---|---|---|---|---:|---:|---:|---|---:|
| `NotoSansSC-Regular.ttf` | Noto Sans SC / Regular | Version 2.004-H2 | 400 | 30,796 / 30,890 | 1000 | 0 | 1.160 / −0.288 / 0.000 | 10,540,644 |
| `NotoSansSC-Bold.ttf` | Noto Sans SC / Bold | Version 2.004-H2 | 700 | 30,796 / 30,890 | 1000 | 0 | 1.160 / −0.288 / 0.000 | 10,530,408 |
| `LXGWWenKai-Regular.ttf` | LXGW WenKai / Regular | Version 1.530; October 18, 2026 | 400 | 47,336 / 46,926 | 1000 | 0 | 0.928 / −0.256 / 0.000 | 25,928,940 |
| （对照）`NotoSansSC-Medium/SemiBold/Black.ttf` | Noto Sans SC / … | Version 2.004-H2 | 500/600/900 | 30,796 / 30,890 | 1000 | 0 | 1.160 / −0.288 / 0.000 | ≈10.52–10.53 MB 各 |
| （备选）`NotoSerifSC-Bold.ttf` | Noto Serif SC / Bold | Version 2.003-H1 | 700 | 30,819 / 30,928 | 1000 | 0 | 1.151 / −0.286 / 0.000 | 14,784,324 |
| （备选）`LXGWWenKai-Medium.ttf` | LXGW WenKai Medium / Regular | Version 1.530; October 18, 2026 | 500 | 47,336 / 46,926 | 1000 | 0 | 0.928 / −0.256 / 0.000 | 25,800,076 |
| 当前 `msyh.ttc`(face0) / `msyhbd.ttc`(face0) | Microsoft YaHei / Regular、Bold | Version 6.31 | 400/700 | — / — | 2048 | — | 1.058 / −0.262 / 0.000 | 19,704,352 / 16,883,552 |
| 当前 `simkai.ttf` | KaiTi / Regular | Version 5.03 | 400 | — / 28,522 | 256 | — | 0.859 / −0.141 / 0.141 | 11,779,732 |

- 三个交付文件 `fsType=0`（Installable Embedding，无限制）；无 `fvar`，均为 `glyf` 静态 TTF。
- 颜色/描边/下划线等 Slate 特性不受影响；`FontDisplay` 与 `FontBold` 分开文件即分别字重。

### 3.2 Bold 字重选择：Noto Sans SC Bold 700（墨量实测）

用 Pillow 以真实 UI 字号把文案渲染到 8-bit 灰度画布，统计前景像素总覆盖（墨量），以当前 `msyhbd` 为 100%：

| 候选 | 中文样本（24px 副标 / 31px 卡片标题 / 21px 品牌 / 12px 粗体小字 / 17px 合同名 / 11px 粗体） | 数字 28px `¥ 30,000` | 判断 |
|---|---|---|---|
| `NotoSansSC-Medium` 500 | −21.4% ~ −32.1% | −19.3% | 明显偏细 |
| `NotoSansSC-SemiBold` 600 | −15.5% ~ −25.1% | −9.4% | 偏细（小字强调会弱） |
| **`NotoSansSC-Bold` 700** | **−8.2% ~ −16.7%** | **−0.1%** | **最接近；推荐** |
| `NotoSansSC-Black` 900 | −1.7% ~ +11.6% | +12.2% | 数字偏重 12%、中文个别更重；不作主映射 |

> 结论：`FontBold`、`FontNumeric` 都用 `NotoSansSC-Bold.ttf`（700）。Noto Bold 中文墨量仍比雅黑 Bold 略轻 8–17%，但在候选中最近；视觉上更干净、几何化，属于可接受的字体重绘差异。若实机觉得偏轻，可试 SemiBold 只会更轻，不建议；不要用 Black。

### 3.3 Display：霞鹜文楷 vs Noto Serif SC Bold（及 Regular vs Medium）

| 维度（相对当前 `simkai` = 100%） | 霞鹜文楷 Regular | 霞鹜文楷 Medium | Noto Serif SC SemiBold（对照） | Noto Serif SC Bold |
|---|---|---|---|---|
| 气质 | 楷体骨架（Klee 系），最接近 SimKai | 同左、略厚重 | 宋体/明朝体，编辑/碑刻感 | 同左、更重 |
| 墨量（104px `山海之间` / 38px 成就 / 28px 今日 / 46px 休息） | 135%–149% | 163%–180% | 163%–183% | 192%–213% |
| 中文单字宽度 | 100（1em，与 SimKai 同） | 同 | 同 | 同 |
| `·` 宽 | 0.35em（窄点） | 0.35em | 0.335em | 0.335em |
| ` ` 宽 | 0.35em（SimKai 0.50em） | 同 | 0.25em | 0.25em |
| 首行基线相对 SimKai | **−0.072em（上移）** | −0.072em | +0.141em（下移） | **+0.151em（下移）** |
| 行高 | 1.184em（+3.8%） | 1.184em | 1.437em（+25.9%） | 1.437em（+25.9%） |
| 104px 标题预测基线位移 | **−7.5px** | −7.5px | +14.7px | **+15.7px** |
| 38px 页眉预测位移 | −2.7px | −2.7px | +5.4px | +5.7px |
| 包含 ` · ` 的 Display 串宽度（如 23px `山路冷链 · 鲜货直达`） | 230 → **208.2px（−9.5%）** | 208.2px | — | 230 → 203.2px（−11.6%） |
| 文件大小 | 25.93 MB | 25.80 MB | 14.78 MB | 14.78 MB |
| 结论 | **推荐** | 可选备选（略粗） | 不作直接替换 | 备选，需重排标题；不建议本次用 |

- **为什么选 Regular 而不是 Medium**：在 `preview-01-display.png` 的 2× 对照里，Regular 的笔画粗细与 SimKai 最接近；Medium 在 104px 标题上已明显比 SimKai 厚一档（墨量 163–180% vs Regular 135–149%）。Medium 的优势是小字号（23–28px）在暗底上更醒目；若实机截图认为 Regular 在 23px 合同名/28px 页眉偏轻，可无痛换 Medium（同宽度/同基线/同文件大小级，仅改文件名）。**因此备选只需替换一个文件，不需要改布局。**
- **为什么不用 Noto Serif SC Bold 直接换**：(1) 字体性格从「手写楷体」变「厚重宋体」，主菜单 104px Hero、暂停「休息一下」、结算标题都会变成另一种视觉语言；(2) 墨量翻倍，暗底上会更抢眼；(3) 基线 +15.7px、行高 +30.8px（104px），Hero 标题可能压到副标（副标 Y=300），必须逐个重调标题 Y 与间距；(4) 体积上，若拿它替换 LXGW 则 3 文件 35.86 MB（更小），但同时保留两者会到 61.78 MB 超出 60 MB 预算。若主美确实想走「宋体标题」方向，可把它作为第二阶段重设计，而不是本次合规替换。
- **宽字距拉丁眉题**：`S H A N H A I   L O G I S T I C S   ·   H U B` 等眉题用 `FontBold`，换 Noto 后会变窄约 9–12%（见 §3.6），属观感变化、不溢出。

### 3.4 对比预览（Pillow 生成，`artifacts/fonts/`，不入库）

| 文件 | 内容 | 关键观察 |
|---|---|---|
| `artifacts/fonts/preview-01-display.png`（1440×1450） | 上：104px「山海之间」四行（SimKai / 霞鹜 Regular / 霞鹜 Medium / Noto Serif Bold）+ 基线参考；下：46/40/38/28/23px 真实 Display 文案四列对照 | 霞鹜 Regular 最接近 SimKai 的楷体气质与字重；Medium 略厚；Noto Serif Bold 明显变宋体、变重、基线更低；「山路冷链 · 鲜货直达」在霞鹜下更紧凑（208 vs 230px） |
| `artifacts/fonts/preview-02-ui-context.png`（1440×1500） | 按 1440×900 设计坐标重绘「联运车库」片段：上=当前 Windows 字体，下=推荐 OFL；含 `·` 分隔行、`¥ 30,000`、`Lv.1`、合同行、按钮、L372 底部提示行 + 1408 安全线；底部：FontBold 五档字重同基线对照 | 推荐版正文更清爽；`·` 周围明显变宽（L372 终点 1412 越过安全线）；L372 是唯一贴边风险；数字略窄；Noto Bold 700 字重最接近雅黑 Bold；全角 `·` 与雅黑窄点的差异肉眼可见 |
| `artifacts/fonts/preview-03-metrics.png`（1440×1720） | A 单字步进表；B 14 条实机文案宽度条图（含 688px 安全线）；C 三段映射的基线/行高预测；D 推荐卡片与体积 | 一张图汇总 §3.5–§3.7 全部数据，可直接给 lead/主美看 |

> 预览里的 `·`、`✓`、`¥` 由真实字体文件渲染；但 Pillow 的抗锯齿/hinting 与 Slate 的 FreeType 参数（`EFontHinting::Default` → `FT_LOAD_TARGET_NORMAL` + `FT_LOAD_NO_BITMAP`）不完全相同，**像素级观感以实机为准**；宽度/度量数据一致。

### 3.5 字形覆盖（源码语料 + GB2312）

语料：`unreal/Source/Shanhai/*.{cpp,h,inl}` 共 22 个文件。**任务开始时（11:17）**去重后 **763 个字符** = 647 个汉字（U+3400–U+9FFF）+ 116 个其他字符（其中非 ASCII 符号/标点 23 个：`¥ ° ± ² · × π – — Ⅱ → ≈ ≤ ✓ 、 。 「 」 （ ） ， ： ；`，其余为 ASCII 可见字符）。**复核当前工作区（约 11:50，含并行货损系统开发中改动）**：**847 个字符 = 726 个汉字 + 121 个其他**，新增 `≥ − ⇒ §` 等符号（货损提示「货物完好：≥90% 完好 …」「超速 · 限 90 km/h · 冷机升温 −%.1f%/秒」「鲜货重损 …」等）。另测 GB2312 全部 6,763 个汉字。

> 并行改动仍在进行：合并前请以最终工作区重跑 `artifacts/fonts/_work/coverage.py`（见 §8.2）。两份快照下 Noto Sans SC / Noto Serif SC / 霞鹜文楷的缺字均为 **0**，GB2312 缺字均为 **0**；当前系统字体在货损改动后新增缺字 `⇒`（U+21D2）。

| 字体 | cmap 码位 | 源码缺字 | 其中汉字 | GB2312 缺字 | 备注 |
|---|---:|---:|---:|---:|---|
| `msyh`（当前 Regular） | 29,905 | 1 → **2** | 0 | 0 | 缺 `✓` U+2713；货损改动后还缺 `⇒` U+21D2 |
| `msyhbd`（当前 Bold/Numeric） | 29,888 | 1 → **2** | 0 | 0 | 缺 `✓` U+2713；货损改动后还缺 `⇒` U+21D2 |
| `simkai`（当前 Display） | 28,522 | 3 → **5** | 0 | 0 | 缺 `¥`、`²`、`✓`、`⇒`、`−`（U+2212） |
| `simhei` | 28,522 | 3 | 0 | 0 | 缺 `¥`、`²`、`✓`（运行时未用） |
| `NotoSansSC-Regular / Medium / SemiBold / Bold / Black` | 30,890 | **0** | 0 | **0** | `✓` 宽 0.68–0.75em；`¥` 0.55–0.61em |
| `NotoSerifSC-SemiBold / Bold / Black` | 30,928 | **0** | 0 | **0** | `✓` 0.69em；`¥` 0.60em |
| `LXGWWenKai-Regular / Medium` | 46,926 | **0** | 0 | **0** | `✓` 1.00em；`¥` 0.60em |
| 本机 VF 两个 | 30,890 / 30,928 | 0 | 0 | 0 | 覆盖没问题，但默认字重不可用（§2.2） |

- 任务基线中唯一被当前字体缺失的字符是 `✓`（`ShanhaiUI.cpp` L663 航程阶段打勾，用 `FontBold`）；并行货损改动又引入 `⇒`（结算/对比箭头）等。换 Noto Sans SC 后 `✓`（0.72em）、`⇒`、`≥`、`−` 均有真实字形（货损新增的 22 个字符在候选字体中缺字 0），**顺带修掉这些潜在缺字**。无 `□/�` 风险。
- 动态文案来源：公司名/品牌色/合同标题/货物/场站/成就/天气等全部是源码内固定字符串；数字由 `FText::AsNumber` 生成（千分位逗号、数字、`¥`、`Lv.`、`XP`、`km`、`t`、`%`、`°`、`→` 等均在覆盖内）。当前没有玩家自由输入文本。
- 复跑：`artifacts/fonts/_work/coverage.py`（读取候选字体 + 扫源码）。未来新增文案后建议重跑，或对新增字符单独检查 cmap。

### 3.6 字宽实测

#### 3.6.1 单字步进（字号 100px 的像素宽 = 1/100 em；HarfBuzz 默认 `kern+liga`）

| 字体 | 0 | A | W | 空格 | ¥ | **·** | — | × | **✓** | 中文 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `msyh`（当前 Regular） | 59 | 70 | 102 | 30 | 59 | **24** | 108 | 74 | **缺** | 100 |
| `msyhbd`（当前 Bold/Numeric） | 62 | 75 | 108 | 30 | 62 | **44** | 108 | 76 | **缺** | 100 |
| `simkai`（当前 Display） | 50 | 50 | 50 | 50 | 缺 | 100 | 100 | 100 | 缺 | 100 |
| `NotoSansSC-Regular` | 56 | 61 | 88 | 22 | 55 | **100** | 90 | 100 | 68 | 100 |
| `NotoSansSC-SemiBold` | 58 | 63 | 90 | 23 | 59 | 100 | 91 | 100 | 71 | 100 |
| **`NotoSansSC-Bold`** | 59 | 64 | 92 | 23 | 59 | **100** | 91 | 100 | 72 | 100 |
| `NotoSansSC-Black` | 61 | 66 | 94 | 23 | 61 | 100 | 92 | 100 | 75 | 100 |
| `NotoSerifSC-Bold` | 59 | 74 | 110 | 25 | 60 | **34** | 92 | 100 | 69 | 100 |
| **`LXGWWenKai-Regular`** | 60 | 69 | 88 | 35 | 60 | **35** | 100 | 60 | 100 | 100 |
| `LXGWWenKai-Medium` | 60 | 68 | 89 | 35 | 61 | 35 | 101 | 60 | 100 | 100 |

要点：

- **中文都是 1em 等宽**（含全角标点），所以纯中文句子宽度不变（如 16.5px 正文 462.0 → 462.0px；104px「山海之间」416.0 → 416.0px；38px「成就与经营」190px 不变）。
- **`·` 是最大变量**：Noto Sans SC 为 1.0em 全角，雅黑 Regular 仅 0.24em、Bold 0.44em。配合空格从 0.30em 缩到 0.22–0.23em：
  - `" · "`（单空格）：Regular 0.833 → 1.448em（**+0.615em/处**）；Bold 1.035 → 1.454em（**+0.419em/处**）。
  - `"  ·  "`（双空格）：Regular 1.424 → 1.896em（**+0.472em/处**）；Bold 1.631 → 1.908em（**+0.277em/处**）。
  - 一个 12px 文案里 3 个 ` · ` 约 +10~15px；长提示行叠加 12 个点就是 +37.5px。
- **拉丁/数字/空格普遍变窄**：数字 56–59 vs 雅黑 59/62（Regular 数字 −5%、Bold 数字 −5%）；`W` 88/92 vs 102/108（−14%）；`A` 61/64 vs 70/75；空格 22/23 vs 30。这抵消了一部分 `·` 增量（如 L324 仅 +4.4%，L373 −1.1%）。
- **`×` 全角化**：74/76 → 100（+0.24em），用于 `6 × 4` 等短语，出现频次低，单处 12px 约 +3px。
- **`—` 收窄**：108 → 90/91（−0.17em），装饰性破折号略短。
- **`✓`**：当前缺字；Noto 0.68–0.72em，霞鹜 1.0em。`Ⅱ` 各字体均 1.0em。

#### 3.6.2 真实 UI 文案宽度（按源码字号；当前 → 候选）

| 角色 | 字号 px | 源码行 | 文案（节选） | 当前 px | 候选 px | Δpx | Δ% |
|---|---:|---|---|---:|---:|---:|---:|
| **Regular** | 10.5 | **L372** | `W / S 选择合同 · 1–6 直选 · Enter 接单出发 · Esc 返回 \| 投资：… R 线路图`（x=720 起） | **654.9** | **692.3** | **+37.5** | **+5.7%** ⚠ |
| Regular | 11.5 | L324 | `6 份合同 · 选一份启程 · 洁净抵达拿全额零磕碰奖励 · 累计 XP 解锁更高等级合同` | 405.1 | 422.9 | +17.8 | +4.4% |
| Regular | 12.5 | L276 | `联运车库 · 调度台   ·   品牌 山海橙` | 189.3 | 200.2 | +10.9 | +5.8% |
| Regular | 10.5 | L260 | `   ·   E  交互   ·   C  切换视角   ·   H  鸣笛   ·   Esc  暂停`（菜单底栏 Regular 段，x=196） | 251.3 | 259.2 | +7.9 | +3.1% |
| Regular | 16.5 | L200 | `把一车冷链鲜货送进暮色里的云岭，或撑着漕船穿过三座古桥。`（纯中文） | 462.0 | 462.0 | 0.0 | 0.0% |
| Regular | 9.5 | L189 | `S H A N H A I   B E T W E E N`（宽字距拉丁） | 130.7 | 116.5 | −14.1 | −10.8% |
| Bold | 24.0 | L199 | `公路与运河模拟  ·  不赶时间的两种远方`（Hero 副标） | 423.1 | 429.8 | +6.7 | +1.6% |
| Bold | 17.0 | L337 | `山路冷链 · 鲜货直达`（合同行标题） | 153.6 | 160.7 | +7.1 | +4.6% |
| Bold | 14.5 | L384 | `山海城配 · 早班鲜达 · 出发`（Toast 标题） | 175.0 | 187.2 | +12.1 | +6.9% |
| Bold | 10.5 | L553 | `每趟被动 +¥260 / 名   ·   合计 +¥780 / 趟`（右对齐于 1316） | 203.9 | 193.2 | −10.7 | −5.2% |
| Numeric | 28.0 | L282 | `¥ 30,000`（营运资金） | 119.9 | 114.6 | −5.4 | −4.5% |
| Numeric | 36.0 | L875 | `¥ 2,784`（结算酬劳） | 132.0 | 126.1 | −5.9 | −4.5% |
| Display | 23.0 | L315 | `山路冷链 · 鲜货直达`（本程合同，霞鹜） | 230.0 | 208.2 | −21.8 | −9.5% |
| Display | 104.0 | L198 | `山海之间`（Hero，霞鹜） | 416.0 | 416.0 | 0.0 | 0.0% |

**全量字面量扫描**（`ShanhaiUI.cpp` 中 172 条 `TEXT("…")` 字面量，去重后逐一按 Regular/Bold/Display/Numeric 映射算 em 宽度）：

- Regular 映射：最大增幅 **L372 +3.71em**；其次 L324 **+1.55em**；再往后 L743（HUD 按键图例 `进车 · 转舵 · 倒车` / `油门 · 转向 · 刹车`）+1.23em（各约 +14px，X 递增排布，行宽余量充足）、L477 +0.91em、L276 +0.91em、L478 +0.84em、L260 +0.75em。**除 L372 外，没有起点 x 靠右且长度接近右边界的 Regular 文案。**
- Bold 映射：全字面量最大 +1.62em 仍是 L372（实际非 Bold 角色）、+0.95em 是 L324（非 Bold）；实际 Bold 文案中最大为 Toast 标题（L384，+0.84em → 14.5px 下 +12.1px）、17px 合同名（+0.42em → +7.1px）、24px Hero 副标（+0.28em → +6.7px）。
- Display 映射（霞鹜）：纯中文串宽度完全不变；含 ` · ` 的串因窄点变短（如 23px 合同名 −21.8px）；无增长导致的溢出风险。
- Numeric 映射（复用 Noto Bold）：金额/速度/评级/比例全部变窄 2.5–5.5%（`0 / 8` 因空格/斜杠 −12.2%），右对齐数值向右回收、居中速度更余裕，无溢出风险。
- 其它贴右/长行实测：L496 地图底注 556.6→546.9（−9.7，终点 1347→1337）；L566 Ledger 底注 534.9→539.1（+4.2，终点 1235→1239）；L493 地图副标右对齐 92.2→93.5（向左多 1.3px）；L404 12px 地图副标 101.1→106.8；L883 结算底注 239.0→236.8；L836 暂停底注 211.2→207.2；L197 眉题 395.2→349.0（−46.2，−11.7%）；L261 10.5→9.0px 眉题 300.1→272.8（−27.3）；L402 地图眉题 248.3→224.4（−23.9）。均安全，后三者只是右端留白变多（左对齐）。

**L372 的精确处理（推荐方案，一行字符串改动）**

> **并行「货损系统」新增 UI 宽度复核（11:50 工作区快照，未提交）**：① HUD 左下 `CargoAlert` 胶囊（固定 320px，x=28..348，文字 x=52 Bold 12px）：「超速 · 限 90 km/h · 冷机升温 −1.4%/秒」222.9→225.7px（+2.8，终点 275→278，距胶囊右沿 70px）；「鲜货重损 · 送达将扣 25% 基础运费」189.5→192.6px（+3.1）→ 安全；② 结算/提示「货物完好：≥90% 完好（不扣款） · 60–89% 轻损（扣 10% 基础运费） · <60% 重损（扣 25%） · 易碎怕磕碰/急刹/急转 · 温控怕持续超速」@10px Regular 居中 x=720、y=770：614.7→632.8px（+18.1，+2.9%），范围约 404–1036，左右余量充足 → 安全；③ 暂停副标「计时已暂停 · 碰撞、车况与货物保持原样」@12.5 Regular 居中：222.9→230.6px（+7.7）→ 安全；④ 新增结果标题「货损抵达 / 微损抵达 / 货损靠泊 / 微损靠泊」为纯中文 Display，等宽不变；⑤ 新增字符 `⇒ − ≥ §` 等候选全部覆盖（当前雅黑缺 `⇒`，楷体缺 `⇒ −`）。货损分支仍在改动中，合并后请重跑 §3.5 覆盖与 §6 截图。

- 原行（L372，完整文案）：`W / S 选择合同  ·  1 – 6 直选  ·  Enter 接单出发  ·  Esc 返回   |   投资：Z 动力 · X 油箱 · C 舒适 · V 车库   · B 司机 · A 成就 · T 天气 · R 线路图`
- 方案：只对 Regular/Bold 渲染且实机贴边的字符串，把 `·` 两侧空白收紧（正则 `\s*·\s*` → `·`）。对 L372 变换后：
  `W / S 选择合同·1 – 6 直选·Enter 接单出发·Esc 返回   |   投资：Z 动力·X 油箱·C 舒适·V 车库·B 司机·A 成就·T 天气·R 线路图`
- 实测宽度：**Noto Regular 10.5px 下 626.5px**（当前 654.9px → 新 626.5px，比现在短 28.4px；终点 x≈1346.5，安全线内 61px）。Noto 的全角 `·` 自带左右留白，去掉手打空格后视觉间距约等于常规分隔点，不会粘字。
- 其它行先不改；实机截图后只对实际贴边的行做同样处理（比如若 L324 或某 HUD 行在特定分辨率下偏挤，可同样收紧；实测 L324 收紧后 407.5px ≈ 当前 405.1px）。
- **不要**对 `FontDisplay`（霞鹜文楷）文案做收紧：它的 `·` 是 0.35em 窄点 + 0.35em 空格，` · ` 只有 1.05em，收紧到 `·` 会变成 0.35em，过挤；也不要全局替换整份源码的 `·`。

### 3.7 基线 / 行高预测（Slate Metrics 布局，按字体 hhea 指标推算）

| 映射 | 当前 asc+gap / 行高 | 候选 asc+gap / 行高 | Δ基线 | 12px | 17px | 24px | 38px | 46px | 54px | 104px | 行高变化 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Regular / Bold / Numeric：msyh → Noto Sans SC | 1.058 / 1.320em | 1.160 / 1.448em | **+0.102em（下移）** | +1.22 | +1.73 | +2.45 | +3.88 | +4.69 | +5.51 | +10.61 | +0.128em（+9.7%） |
| Display（推荐）：SimKai → 霞鹜文楷 Regular/Medium | 1.000 / 1.141em | 0.928 / 1.184em | **−0.072em（上移）** | −0.86 | −1.22 | −1.73 | −2.74 | −3.31 | −3.89 | −7.49 | +0.043em（+3.8%） |
| Display（备选）：SimKai → Noto Serif SC Bold | 1.000 / 1.141em | 1.151 / 1.437em | **+0.151em（下移）** | +1.81 | +2.57 | +3.62 | +5.74 | +6.95 | +8.15 | +15.70 | +0.296em（+25.9%） |

> 表中「12/17/24/…px」列为该字号下首行基线的预测位移（+ 向下、− 向上）。公式：位移 = (候选 (hhea.ascent+lineGap) − 当前) × 字号。具体高频字号：Noto 正文 10.5px→+1.07px、11.5→+1.17、12.5→+1.28、14.5→+1.48、16.5→+1.68、21→+2.14、28→+2.86、31→+3.16、36→+3.67、44→+4.49；霞鹜 Display 23px→−1.66、28→−2.02、34→−2.45、40→−2.88、104→−7.49；Noto Serif Bold 23px→+3.47、28→+4.23、40→+6.04、46→+6.95、104→+15.70。

**影响评估**

- 正文整体下移约 0.10em：10–17px 文案约 1–1.7px，24px 副标约 2.4px，按钮文字 14–17px 约 1.4–1.7px；视觉上多数会显得更「居中」或略低。**Regular/Bold/Numeric 三者度量完全一致**，同一行混排（如标签 Bold + 数值 Numeric）不会相对错位；同一按钮/胶囊里的 Bold 与 Regular 也一致。
- Display 上移 0.072em：104px Hero 上移约 7.5px（标题与副标间距反而多 ~7.5px，更安全）；23–46px 标题上移 1.7–3.3px，可能相对手绘的分隔线/图标显得略高，必要时逐个把该 `Text` 的 `Y` 加回 `round(0.072×Size)`（如 104px +7.5、46px +3.3、38px +2.7、28px +2.0、23px +1.7）即可恢复旧基线。**不要预先改**，先看截图。
- 行高变化只影响多行折行文本；当前 UI 基本是逐行 `MakeText`，单行位置由首行基线决定，不受 `Size*1.9` 绘制框高度影响。`MaxHeight` 也用于 `TextW` 以外的高度测量（输入框等未用）。
- 「评级」大字 `A/B/C/S`（L852，FontBold 54px）下移约 +5.5px，若它相对圆环/底板偏下，单独把该 `Y` 减 5–6px 或把其容器补齐；先看截图。

---

## 4. 最小改动步骤（给 lead；精确到文件与行）

> 总改动：**1 个 C++ 文件 4 行 + 2 个 ps1 的字体块 + 1 个 ps1 打包后许可步骤 +（仅当 L372 实机贴边时）1 行字符串**。`ShanhaiUI.h`、`DefaultGame.ini`、`.gitignore` 均不改。

### 4.1 `unreal/Source/Shanhai/ShanhaiUI.cpp` L97–100（现工作区 L98–101；按 `FontRegular = Make` 定位）

```diff
 	FontRegular = Make(TEXT("msyh.ttc"));
 	FontBold = Make(TEXT("msyhbd.ttc"));
 	FontDisplay = Make(TEXT("simkai.ttf"));
 	FontNumeric = Make(TEXT("msyhbd.ttc"));
```

改为：

```cpp
	// OFL 1.1 UI fonts from unreal/ThirdParty/Fonts (staged into Content/Fonts at run/package time).
	// Each role MUST point at its own static weight file: Slate does not synthesize bold or read variable-font axes.
	FontRegular = Make(TEXT("NotoSansSC-Regular.ttf"));
	FontBold = Make(TEXT("NotoSansSC-Bold.ttf"));
	FontDisplay = Make(TEXT("LXGWWenKai-Regular.ttf"));
	FontNumeric = Make(TEXT("NotoSansSC-Bold.ttf"));
```

- 文件名大小写与 `unreal/ThirdParty/Fonts/` 完全一致；`Make` 的 `FName("Regular")`、`EFontHinting::Default`、`EFontLoadingPolicy::LazyLoad` 均不变；`Dir` 仍为 `ProjectContentDir()/Fonts`。
- （可选，若实机判定 L372 贴边）L372 的 `TEXT("…")` 按 §3.6.2 收紧 `·` 两侧空格；只改字符串，字号/坐标/对齐不变。

### 4.2 `run-ue.ps1` L32–43：改为从 `unreal\ThirdParty\Fonts` 复制并清理旧字体

> 用 UTF-8（无 BOM）保存。先关闭正在运行的游戏/编辑器（否则旧字体被占用，`Remove-Item` 会失败并中止脚本）。

```powershell
# 2) 字体：OFL 1.1 开源中文字体随仓库分发（unreal\ThirdParty\Fonts）。
#    仅复制到本机运行目录 unreal\Content\Fonts（仍不入库）；并清理旧的 Windows 版权字体，避免被 NonUFS 整目录打进包。
$FontSrc = Join-Path $UnrealDir 'ThirdParty\Fonts'
$FontDir = Join-Path $UnrealDir 'Content\Fonts'
$FontAssets = @(
    'NotoSansSC-Regular.ttf', 'NotoSansSC-Bold.ttf', 'LXGWWenKai-Regular.ttf',
    'OFL.txt', 'NotoSansSC-OFL.txt', 'LXGWWenKai-OFL.txt', 'README.md', 'SHA256SUMS.txt'
)
New-Item -ItemType Directory -Force -Path $FontDir | Out-Null
# 清理不在白名单内的旧文件（msyh.ttc / msyhbd.ttc / simkai.ttf / simhei.ttf 等）
Get-ChildItem $FontDir -File | Where-Object { $FontAssets -notcontains $_.Name } | Remove-Item -Force
foreach ($f in $FontAssets) {
    $src = Join-Path $FontSrc $f
    if (-not (Test-Path $src)) { throw "缺少 OFL 字体资产: $src（请检查 git 是否完整检出 unreal/ThirdParty/Fonts）" }
    Copy-Item $src (Join-Path $FontDir $f) -Force
}
foreach ($f in @('NotoSansSC-Regular.ttf', 'NotoSansSC-Bold.ttf', 'LXGWWenKai-Regular.ttf')) {
    if (-not (Test-Path (Join-Path $FontDir $f))) { throw "缺少运行时字体 $f" }
}
```

- 这样 `unreal/Content/Fonts/` 只会有 8 个文件（3 TTF + 5 许可/说明），不再包含任何版权字体；缺失资产会立刻抛错而不是静默回退到旧字体。

### 4.3 `package.ps1` L15–20：同样替换字体块

```powershell
# 打包前把 OFL 字体与许可从仓库资产同步到 unreal\Content\Fonts（不入库；由 NonUFS 整目录暂存进包）
$FontSrc = Join-Path $Root 'unreal\ThirdParty\Fonts'
$FontDir = Join-Path $Root 'unreal\Content\Fonts'
$FontAssets = @(
    'NotoSansSC-Regular.ttf', 'NotoSansSC-Bold.ttf', 'LXGWWenKai-Regular.ttf',
    'OFL.txt', 'NotoSansSC-OFL.txt', 'LXGWWenKai-OFL.txt', 'README.md', 'SHA256SUMS.txt'
)
New-Item -ItemType Directory -Force -Path $FontDir | Out-Null
Get-ChildItem $FontDir -File | Where-Object { $FontAssets -notcontains $_.Name } | Remove-Item -Force
foreach ($f in $FontAssets) {
    $src = Join-Path $FontSrc $f
    if (-not (Test-Path $src)) { throw "缺少 OFL 字体资产: $src" }
    Copy-Item $src (Join-Path $FontDir $f) -Force
}
```

> 若担心 `Remove-Item` 误删，可先打印白名单外文件确认只有旧的 `msyh.ttc / msyhbd.ttc / simkai.ttf / simhei.ttf`（以及上次复制残留的 `.txt`）再执行；白名单机制保证幂等。

### 4.4 `package.ps1`：UAT 结束后追加许可与顶层 `Licenses/Fonts/`

UAT 每次 Stage 都会用 `Engine/Source/ThirdParty/Licenses/NOTICES.txt` 重写包根的 `NOTICES.txt`（`CopyBuildToStagingDirectory.Automation.cs` L1864–1875），**不能**通过项目配置把字体许可塞进去；必须在 `RunUAT.bat` 成功（L23 检查）之后、`Write-Host "打包完成…"`（L24）之前追加：

```powershell
# 打包后合规：OFL 文本随包（1) 已在 Shanhai/Content/Fonts/ 内；(2) 顶层再放一份 Licenses\Fonts\；(3) 追加进 NOTICES.txt
$WinOut = Join-Path $Out 'Windows'
$LicDir = Join-Path $WinOut 'Licenses\Fonts'
New-Item -ItemType Directory -Force -Path $LicDir | Out-Null
foreach ($f in @('OFL.txt', 'NotoSansSC-OFL.txt', 'LXGWWenKai-OFL.txt', 'README.md', 'SHA256SUMS.txt')) {
    Copy-Item (Join-Path $Root "unreal\ThirdParty\Fonts\$f") (Join-Path $LicDir $f) -Force
}
$NoticePath = Join-Path $WinOut 'NOTICES.txt'
$OflText = [System.IO.File]::ReadAllText((Join-Path $Root 'unreal\ThirdParty\Fonts\OFL.txt'), [System.Text.Encoding]::UTF8)
$NoticeBlock = "`r`n`r`n================ UI FONTS / SIL OPEN FONT LICENSE 1.1 ================`r`n$OflText`r`n"
[System.IO.File]::AppendAllText($NoticePath, $NoticeBlock, (New-Object System.Text.UTF8Encoding($false)))
```

- 追加前可判断 `NOTICES.txt` 是否已含 `SIL OPEN FONT LICENSE` 关键字（正常重打包 UAT 会覆盖，无需去重；若多次手工追加，可按标记截断后重加）。
- `Shanhai/Content/Fonts/` 内已有 `OFL.txt` 等（来自 §4.3 的 8 文件白名单）→ 即使只拷 `Shanhai/` 子目录，许可也随字体同在。顶层 `Licenses/Fonts/` 与 `NOTICES.txt` 是额外的可见合规副本。
- 可选：商店详情/关于页面的「开源许可」处放 `OFL.txt` 全文或链接；`docs/RELEASE_CHECKLIST.md` 等现有文档由 lead 统一补（本次未改）。

### 4.5 `DefaultGame.ini` / `.gitignore`：均无需改动（已验证）

- `DefaultGame.ini` L29 已把 `Fonts` 整目录 NonUFS 暂存：新 `Content/Fonts` 里的 3 个 TTF + 5 个许可/说明文件都会进 `<包>/Shanhai/Content/Fonts/`；`Manifest_NonUFSFiles_Win64.txt` 将列出 8 条（替换原先 4 条）。
- `.gitignore`：`unreal/ThirdParty/Fonts/**` 与 `docs/FONT_PLAN.md` 不在忽略规则中；`unreal/Content/Fonts/`（L29）与 `artifacts/`（L35）继续忽略。已实测：
  - `git check-ignore -v unreal/ThirdParty/Fonts/NotoSansSC-Regular.ttf docs/FONT_PLAN.md` → 无输出（未忽略，可提交）。
  - `git check-ignore -v unreal/Content/Fonts/NotoSansSC-Regular.ttf artifacts/fonts/preview-01-display.png` → 分别命中 `.gitignore:29` 与 `.gitignore:35`。
- 提交：`git add unreal/ThirdParty/Fonts docs/FONT_PLAN.md` + 上述源码/脚本改动；不要 `git add -f unreal/Content/Fonts`。最大单文件 25.9 MB < GitHub 100 MB 限制，47 MB 仓库增量可直存，无需 LFS。

### 4.6 构建与运行验证命令

1. **先重编 C++ 模块**：`run-ue.ps1` 仅在 `unreal\Binaries\Win64\UnrealEditor-Shanhai.dll` 不存在时才调用 `Build.bat`（L65–70），改完 `ShanhaiUI.cpp` 不会自动重编。先执行（与脚本内相同命令）：

```powershell
$UE = "$env:USERPROFILE\Epic Games\UE_5.9"   # 若 UE_ROOT 不同请替换
& "$UE\Engine\Build\BatchFiles\Build.bat" ShanhaiEditor Win64 Development "-Project=C:\code\driver\unreal\Shanhai.uproject" -WaitMutex -FromMsbuild
```

   （若提示 target 名不同，用 `-Project` 方式由 UBT 推导；本仓库既有脚本用 `ShanhaiEditor Win64 Development`。）预期 1–3 分钟；若增量异常慢，确认没有并行 `UnrealEditor.exe` 占用。

2. **开发版自动截图**（每条命令会 `Start-Process` 后立即返回；请等游戏自动退出/截图输出完再跑下一条；截图在 `artifacts\ue\`，日志 `artifacts\ue\run.log`）：

```powershell
.\run-ue.ps1 -Shots                                              # 16 张：菜单/两章 HUD/驾驶室/靠台/结算/回菜单
.\run-ue.ps1 -ExtraArgs '-ShanhaiScript=garage'                  # 车库/合同板/购买/Toast/结算/Ledger/Map（约 13+ 张）
.\run-ue.ps1 -ExtraArgs '-ShanhaiScript=city'                    # 城市合同板/街景/驾驶室/江景/月台/结算/Map（11 张）
.\run-ue.ps1 -ExtraArgs '-ShanhaiScript=cockpit'                 # 第一人称/环视/F4 面板/宽 FOV（5 张：ue-ck-01…05）
.\run-ue.ps1 -ExtraArgs '-ShanhaiScript=coast'                   # 海岸合同板/HUD/驾驶室/结算（6 张）
.\run-ue.ps1 -ExtraArgs '-ShanhaiScript=highway'                 # 高速 HUD/驾驶室/结算（6 张）
.\run-ue.ps1 -ExtraArgs '-ShanhaiScript=weather'                 # 天气时段车库里/夜间驾驶室（6 张）
```

   暂停界面没有被自动脚本覆盖：手动启动 `.\run-ue.ps1`，进入任一章节后按 `Esc` 截图检查「休息一下」面板（或由 lead 临时加一个截图步骤）。

3. **重打包**：`.\package.ps1`（增量约 2.5–6 分钟；若改了很多资源/首次全量约 13 分钟）。成功后按 §6.3 校验包内容与 `NOTICES.txt`。
4. **打包版冒烟**（直接运行独立 exe；输出在 `artifacts\package\Windows\artifacts\ue\`）：

```powershell
.\artifacts\package\Windows\Shanhai.exe -windowed -ResX=1440 -ResY=900 -ShanhaiScript=shots
.\artifacts\package\Windows\Shanhai.exe -windowed -ResX=1440 -ResY=900 -ShanhaiScript=garage
```

5. **日志检查**（任一次运行后）：

```powershell
Select-String artifacts\ue\run.log -Pattern 'Could not find Glyph|Using fallback font|FT_Open_Face failed|FT_New_Memory_Face failed|failed to load font|LogSlate.*Warning'
```

   预期无字体加载/缺字 warning；若出现 `Could not find Glyph Index`，按 §3.5 方法查缺字并补字体/改文案。

### 4.7 回退方案（分级）

| 级别 | 触发 | 操作 | 影响 |
|---|---|---|---|
| **L1 · 观感微调（推荐首选）** | 霞鹜 Regular 在 23–28px 偏轻/偏细 | 从 `lxgw/LxgwWenKai@v1.530` 取 `fonts/TTF/LXGWWenKai-Medium.ttf`（25,800,076 B，OFL 同许可），放入 `unreal/ThirdParty/Fonts/`，把 `ShanhaiUI.cpp` L99 与两个脚本的字体文件名改为 `LXGWWenKai-Medium.ttf`，重编/重打 | 宽度、基线、行高与 Regular 完全相同 → 不需改布局；总大小 −128,864 B；只是略粗一档（更接近 SimKai 厚笔画）。 |
| **L1 · 文案贴边** | L372 或其它 Regular/Bold 行贴边/截断 | 只对该行 `TEXT("…")` 做 `·` 两侧空白收紧（§3.6.2）；或拆成两行/缩短。Display 文案不动 | 该行变短，回到安全线内；不动字体与字号 |
| **L1 · 垂直位置** | 个别标题/按钮/评级相对边框偏高或偏低 | 按 §3.7 预测，把该处 `Text(...)` 的 `Y` 加/减 `round(Δem×Size)`（如 Display 标题 +0.072×Size；评级 A 54px −5.5px）；只调确有截图的项 | 局部 1–8px 平移，不动其它布局 |
| **L2 · Display 改走宋体（不推荐直接换）** | 主美明确要宋体标题 | 用 `NotoSerifSC-Bold.ttf`（14.78 MB，OFL）替换 `FontDisplay`，补 `NotoSerifSC-OFL.txt`（或仅作暂存评估），按 §3.7 基线 +0.151em / 行高 +25.9% 重排所有 Display 文案（Hero/暂停/结算/页眉/公司名/合同名），逐屏复核 | 设计语言变化大；3 文件总量 35.86 MB（若同时保留 LXGW 则 61.78 MB 超预算）；耗时约 +1–2 小时重排 |
| **L3 · 整体回退到旧字体（仅内部应急，不可用于公开发布）** | 实机出现无法短期解决的严重问题 | 用 `git restore` 仅回退本任务涉及的 3 个文件（注意：若期间有其他 agent 对 `run-ue.ps1/package.ps1` 有改动，优先用反向 patch 而非整文件 restore）；把 4 个旧字体从 `C:\Windows\Fonts` 复制回 `unreal/Content/Fonts`（或运行旧版复制块）；重编、重打包 | 回到版权字体再分发状态 → **仅作为内部临时验证，公开发布不可保留**；`ThirdParty/Fonts` 可留在仓库不影响旧字体运行 |

回退后都需重跑对应截图与打包校验；字体资产本身可保留（不影响旧代码，因为旧代码只引用旧文件名）。

### 4.8 预计耗时（本机 4 核 i3 / RTX 3050 Laptop 参考）

| 阶段 | 预计 | 说明 |
|---|---|---|
| 资产/许可/文档 | 已完成 | 字体已放好；无需重新下载 |
| 应用代码/脚本改动 | 5–10 分钟 | 4 行 + 两段 PowerShell + 打包后许可块 |
| 重编 `ShanhaiEditor` 增量 | 1–3 分钟 | 只改 `ShanhaiUI.cpp` 一个 TU + 链接 350MB DLL（参考 run-ue.ps1 首次编译 1–3 分钟） |
| 开发版自动截图（shots/garage/cockpit/coast/highway/weather/city 共 7 轮） | 每轮启动+演示约 1–2 分钟（`shots` 约 64–90 秒；`garage` 约 1–1.5 分钟；其余更短）；合计约 **8–12 分钟** | DDC 已缓存时；不含着色器首次编译 |
| 人工逐屏评审 + 微调（L372 收紧、必要 Y 微调、拍暂停/F4） | **25–40 分钟** | 重点 L372、L197/261/402 眉题变短、Hero 基线、评级/按钮居中、HUD |
| 重打包（增量，改 1 个 cpp + 新增 NonUFS 文件） | 约 **3–6 分钟**（首次全量约 13 分钟） | README 记录近期增量 2.5–5.7 分钟 |
| 打包版冒烟（shots + garage）+ 包内容/许可校验 | 约 4–6 分钟 | 直接跑 exe，约 64–90 秒/轮 + 检查清单 |
| **合计（开发+验收，不含首次全量打包）** | **约 50–80 分钟** | 其中真正必须由 lead 操作/盯屏约 20–30 分钟，其余是构建/运行等待 |

---

## 5. 风险清单与缓解

| # | 风险 | 实测/预测 | 等级 | 缓解 |
|---|---|---|---|---|
| R1 | **L372 底部提示行变宽贴边** | 654.9→692.3px（+37.5），终点 1375→1412，越 1408 安全线 4px、距 1440 仅 28px | **高（确定发生）** | §3.6.2 收紧该行 `·` 两侧空白 → 626.5px；或接受但确认不截断（不推荐）；实机看 1440×900 与 16:10/16:9 窗口 |
| R2 | 其它含 `·` 的常规/粗体行变宽 | 全量 172 字面量扫描：L372 之外 Regular ≤ +1.55em（L324 +17.8px，但右侧余量 ~340px）；Bold 实际最大为 Toast +12.1px、合同名 +7.1px、Hero 副标 +6.7px；其余贴右行多为变窄；并行货损新增的 CargoAlert 胶囊/货物完好说明/暂停副标经快照复核均安全（§3.6.2） | 中 | 逐屏看 §6；若某行贴边按 R1 同法收紧；货损分支合入后对新增长行再扫一遍 |
| R3 | 垂直基线变化导致文字在按钮/边框/图标中偏上或偏下 | 正文下移 0.102em（10–24px → 1–2.5px；评级 54px → 5.5px）；Display 上移 0.072em（104px → 7.5px）；行高 +9.7% / +3.8% | 中 | 实机逐屏核对；必要时按 §4.7 L1 对个别 `Text` 的 `Y` 做 1–8px 补偿；同族混排无相对错位 |
| R4 | 宽字距英文眉题/装饰行变短 | L197 −46.2px（−11.7%）、L261 −27.3px、L402 −23.9px、品牌副标 −14.1px；不溢出，只是右侧留白变大/视觉密度降低 | 低（观感） | 接受（右侧留白）；如要求保持原宽，可只对眉题使用 `FontRegular`/加空格或单独指定字距（属可选美化，不在最小改动内） |
| R5 | 分隔点 `·` 变全角、观感变松 | Noto `·` 1.0em + 空格 0.22em，`" · "` 由 0.833/1.035em 变 1.448/1.454em | 中（观感） | 这是 Noto Sans SC/Source Han Sans 的默认中文标点设计，整体更疏朗；如某些行嫌松，按 R1 收紧；**不要对霞鹜 Display 做同样处理** |
| R6 | 缺字/豆腐块 | 候选对源码 763 字符（含货损改动后 847 字符）+ GB2312 6763 全 0 缺字；还补上当前缺的 `✓` 与货损新增的 `⇒`/`≥`/`−`；无系统回退（§2.4） | 低（已实测 0） | 新增文案后重跑覆盖检查；若出现缺字，优先换文案或用覆盖更广的霞鹜；不要指望回退 |
| R7 | **旧版权字体仍留在 `unreal/Content/Fonts/` 被整目录打进包** | `+DirectoriesToAlwaysStageAsNonUFS=(Path="Fonts")` 整目录暂存；旧包已含 4 个版权字体；旧字体仍在本机磁盘 | **高（合规一票否决）** | §4.2/§4.3 先清理再复制；§6.3 用 `Manifest_NonUFSFiles` 与全包搜索 `msyh\|simkai\|simhei` 双重确认；重打包后检查 `Shanhai/Content/Fonts` 与 `artifacts/package` 不含旧字体 |
| R8 | 许可未随包/被 UAT 覆盖 | 包内 `NOTICES.txt` 现只有 FreeType；UAT 每次用引擎文件重写 | 高（合规） | §4.4 在 UAT 后追加 + `Licenses/Fonts/` 副本 + `Shanhai/Content/Fonts/` 内已带 OFL；打包后检查 `NOTICES.txt` 含 `SIL OPEN FONT LICENSE` 与两份版权行 |
| R9 | 未在真实 UE 实机验证 | 本任务按要求未构建/未运行；UE 结论来自源码，宽度来自 HarfBuzz/Pillow 模拟；Pillow `Size` 整数取整与 Slate 浮点字号/Subpixel 渲染略有差异 | 中 | 按 §4.6 重编 + §6 逐屏截图验收；实机若比预测差 1–2px，以实机为准做 L1 微调 |
| R10 | `run-ue.ps1` 不自动重编 DLL，误以为改完即生效 | L65–70 仅 DLL 缺失时编译 | 中（流程） | §4.6 第 1 步显式 `Build.bat`；修改脚本后确认输出 `[build]` 或构建日志 |
| R11 | 白名单清理误删/脚本在旧字体被占用时报错 | 游戏运行时 `Remove-Item` 失败 → 脚本 `$ErrorActionPreference='Stop'` 中止 | 低 | 先关闭所有游戏/编辑器实例再跑脚本；清理只针对白名单外文件，白名单文件用 `Copy-Item -Force` 覆盖 |
| R12 | 构建期贴图脚本仍用系统字体（msyhbd/simhei/impact/arial） | `unreal/scripts/make_materials.py`、`gen_art_assets.py`、`art_src/make_city_signs.py` 把字栅格化进 PNG；只在制作阶段运行，不随包分发字体文件 | 低（合规范围） | 运行时字体已全部 OFL；README/发布说明中如实披露「贴图为已栅格化位图，不含字体文件」；若未来要在非 Windows 环境重建贴图，另立任务替换这些脚本字体（可复用本目录 Noto Sans SC/霞鹜，Impact/Arial 需另找 OFL 拉丁替代） |
| R13 | 体积/内存 | 字体文件从 58.11 MB → 47.00 MB（−11.11 MB）；运行时 LazyLoad 首次使用时整文件载入内存（3 文件 47 MB；若 Bold/Numeric 各建 face 最坏 +10.5 MB），与旧 58 MB 同量级 | 低 | 无需处理；若极限优化可删 LXGW 未用字形子集，但会触发 OFL 保留名/修改条款，不建议为省 10MB 引入合规复杂度 |
| R14 | 字体文件被误修改/重命名导致 OFL 保留名问题 | 交付文件与上游字节一致（SHA256 记录在 `SHA256SUMS.txt`） | 低 | 不要用 fontTools 重存/子集化/改 name 表后仍沿用原名；如必须修改，按 OFL 改名并复核附加许可 |

---

## 6. 逐屏验收清单

### 6.1 通用检查（每张截图都要过）

- [ ] 无缺字方框 `□`、问号、乱码或空白字；尤其 `✓`（航程勾）、`¥`、`·`、`→`、`×`、`—`、`Ⅱ`、`°`、`²`、`π`、`≤`、`≈`。
- [ ] 文字不超出屏幕/不被右边缘或面板边框裁切；右对齐/居中元素没有压到相邻图标或分隔线。
- [ ] 标题类（FontDisplay）不压到副标/分隔线；按钮/胶囊内文字视觉居中；同一行 Bold 标签与 Numeric 数值基线一致。
- [ ] 无 `LogSlate` 字体加载/缺字 warning（`artifacts\ue\run.log`）。
- [ ] 与现有基线截图（`docs/screenshots/`）逐张对比字体性格/位置差异，记录可接受项与需微调项。

### 6.2 分屏清单

| 画面 | 触发 / 脚本（输出前缀） | 对应基线截图（当前字体） | 重点检查 | 风险 |
|---|---|---|---|---|
| 主菜单 Hero / 章节卡片 | `shots`（`ue-01/08…`） | `01-menu.png`、`08-menu-again.png` | 104px「山海之间」：霞鹜 Regular 是否够醒目（偏轻则换 Medium）；标题基线上移 ~7.5px 后与副标间距；24px 副标 +6.7px 宽度；正文 16.5px 基线 +1.7px；卡片标题 31px「卡车模拟器 / 运河船舶模拟器」；右上 `¥ 154,948`（Numeric/Bold 右对齐变窄）；底部 `WASD 驾驶…` 与右对齐 PROLOGUE 行（变短 ~27px）；眉题 `— A SLOW JOURNEY…` 变短 46px 是否仍协调；三枚 Key 胶囊内文字居中 | 中 |
| 联运车库 Hub | `garage`（`ue-gr-*`） | `23-garage-hub.png`、`24-garage-locked.png`、`25-garage-after-run.png`、`26-garage-investments.png`、`27-garage-invested.png`、`30-garage-brand.png`、`31-garage-noon.png` | 左卡：公司名 40px 霞鹜；副标「联运车库 · 调度台 · 品牌 山海橙」+10.9px；`¥ 30,000`、`Lv.1`、`XP 0 / 600`；四列统计；经营纪要两行；右板：`今日可接合同` 28px 霞鹜；L324 副标 +17.8px（右侧余量 ~320px）；6 行合同名 Bold 17px（+7px，仍距路线列 ~130px）；行内 meta/route/note 小字；右对齐价格（变窄 4.3%）；投资按钮与 `¥3,200` 等；底部 **L372 提示行**（核心！若未收紧应在 x≈1412 贴边；收紧后终点 ≈1346）；L373 第二行 | **高** |
| 车库 Toast（购买/未解锁/资金不足/已接单/天气） | `garage`、`weather`；另手动触发 | `24-garage-locked.png`、`31-garage-noon.png` 等 | Toast 背景宽 = clamp(440+6.5×副标字符数, 420, 760)，与字体无关；标题 Bold 14.5px 含 `·` 时 +6~12px（如「山海城配 · 早班鲜达 · 出发」175→187px）；实测 8 条最长副标在当前/候选均远小于内宽（如 281→290px vs 614px）；确认长副标不溢出胶囊、左侧色条不压字、Toast 居中位置正常 | 中 |
| Ledger 成就与经营 | `garage`（`ue-lg-*`） | `28-ledger-achievements.png`、`29-ledger-brand.png` | 页眉「成就与经营」38px 霞鹜（上移 2.7px）；公司名「山海联运」34px 霞鹜；左列 Label Regular 12px / Value Bold 12.5px 右对齐（+1.3px 宽/右端不动，左端向左 ~0–7px，与 label 仍有余量）；右列成就名 15.5px Bold、说明 10.5px Regular、进度数值 Numeric 12px（变窄）；司机名册；底部 L566 提示 +4.2px（终点 1239，安全）；`品牌色 · 山海橙` 胶囊 | 中 |
| 航线图 Route Map | `garage`（`ue-map-01-routes.png`）或 `city` | `43-route-map.png`、`54-city-map.png` | 标题「航线网络图」38px 霞鹜；眉题 L402 变短 24px；站点名 Bold 15–17px（+1.5–1.7px）、说明 Regular 9.5–10px；6 个线路胶囊内文字（含 `¥` 数字，Numeric 变窄；胶囊固定宽 250–306px，实测最宽增长 ~+9px，余量充足）；底部图例 L487/L489/L492（Regular/Bold 10px）；L496 底注 −9.7px；右对齐 `全路网 5 线 6 单 · MapSub`（左端向左 1.3px，注意与左侧图例间距） | 中 |
| 合同板 / 城市/海岸/高速合同板 | `garage`、`city`、`coast`、`highway`、`weather` | `37-coast-board.png`、`44-city-board.png` 等 | 同车库右板；合同标题/价格/副标；底部提示行（各模式可能有独立长提示，实机确认是否贴边）；`夜路建材 · 高速夜航` 锁定态 | 中 |
| 公路 HUD（卡车驾驶） | `shots`（`ue-02…07`）、`highway`、`coast`、`city`、`weather` | `02-truck-start/03-chase/04-close/05-cab/06-bay/07-result`、`17–22`、`38–42`、`45–53`、`32–36` | 顶部 `U.Title`（Bold 24px，可能含 `·` 与数字）宽度；`U.ModeTag` 11.5px；时间/剩余（右对齐 Bold 12px）；速度 Numeric 44px「88」+ `km/h` Regular 9.5px 居中于速度弧；档位 Bold 11.5px；`自动巡航`；阶段列表 `✓` 与货损新增 `⇒`/`≥`/`−` 现在应正常显示（此前雅黑缺 `✓`/`⇒`）；**货损新增**：左下 CargoAlert 胶囊（固定 320px，Bold 12px，预测 +2.8~3.1px，终点 ~278 < 348）、`货物完好：…` 10px 居中行（+18.1px → 404–1036）、状态卡 Meter 的 `货物` 标签/百分比（Numeric/Bold 混排）；Toast 标题/副标；靠台 `E` 提示（`InteractText` Bold 16px 居中于 540–900 胶囊）；`驾驶座调节` F4 面板标题 18px Bold 等 | 中 |
| 运河 HUD / 靠泊 | `shots`（`ue-09…16`） | `09–16`、`13-canal-fp-yanyu.png` | 同上（船速/档位/阶段）；「枫桥号 · 内河货船」Bold 9.5px（含 `·` +0.4em 级别）；阶段 `✓`；靠泊提示；窄屏下 toast/说明 | 中 |
| F4 驾驶座调节面板 | `cockpit`（`ue-ck-04-f4menu.png`）；手动第一人称按 F4 | 无独立基线（`18-highway-cockpit.png` 为驾驶室视野） | 标题 `驾驶座调节` 18px Bold + `ETS2 式 · F4 关闭` 10.5px Regular；选项 Label 12.5px Regular/Bold 与值 12.5px 右对齐（`FOV 80°` 等）；底部操作提示 11px Regular；文字都在深色面板内、不被描边/滑块遮挡 | 中 |
| 第一人称座舱 / 环视 | `cockpit`（`ue-ck-01-fp/02-lookleft/03-lookright/04-f4menu/05-wide`）、`shots` 中第一人称 | `18-highway-cockpit.png`、`35-weather-night-cockpit.png`、`40-coast-cockpit.png`、`48-city-cockpit.png` | HUD 叠加文字（顶部标题、速度/档位、视角提示 `C · 视角`、`Ⅱ`、按键提示）在复杂背景上的可读性；F4 面板；无文字遮挡后视镜关键区域 | 中 |
| 暂停面板 | **手动**：游戏中按 `Esc`（自动脚本未覆盖） | 无（可对照 README 描述） | 46px「休息一下」霞鹜（预测上移 3.3px）；眉题 `R E S T   A   W H I L E` 变短；正文 14px `路还长，风景不会跑。`；`计时已暂停 · 碰撞与车况保持原样`（Bold/Regular 混排，+~4px）；两个大按钮「继续旅程 / 回到主菜单」及 `Esc`/`M` 小标；底部 WASD 提示；确认按钮文字在胶囊内居中 | 中 |
| 结算 Result（公路/运河/高速/海岸/城市） | `shots`、`garage`、`highway`、`coast`、`city` | `07-truck-result.png`、`16-canal-result.png`、`22-highway-result.png`、`27b-invested-result.png`、`42-coast-result.png`、`53-city-result.png` | 评级大字 `A/B/C/S`（FontBold 54px，下移 5.5px、墨量 −8~−17%）在圆环/底板中的居中；38px 标题「稳稳抵达/丝滑抵达/平安抵达」霞鹜（上移 2.7px）；ResultSub 13px Regular；逐项 Label Regular 14.5px 与 Value Bold 15.5px 右对齐（值左端向左 ~7px，注意与 label 间距）；36px 金额 Numeric（变窄 5.9px）；`本程结算 · SETTLED` 眉题；`再来一趟 · R` / `回到车库 · Enter` 按钮；底部两行提示 | 中 |
| 主菜单/各页 Toast 与提示 | 各脚本；另手动触发资金不足/音量/成就解锁 | 见上 | Toast 背景按字符数而非实测宽度；标题宽度 +6~12px、副标 +0–9px 后仍在胶囊内（样本内宽余量 >300px）；如出现极长新副标，改为按 `TextW` 实测或加宽公式 | 低 |
| 返回主菜单 / 再入车库 | `shots` 的 `08-menu-again.png`、`garage` 末张 | `08-menu-again.png` | 确认多次切换状态后字体资源无异常（LazyLoad 缓存）、无异常空白/重影 | 低 |

### 6.3 打包产物合规校验（发布前必做）

```powershell
$w = 'C:\code\driver\artifacts\package\Windows'
# 1) 暂存目录只应有 3 个 OFL TTF + 5 个许可/说明，不得有任何版权字体
Get-ChildItem "$w\Shanhai\Content\Fonts" | Select-Object Name, Length
# 2) NonUFS 清单应列出 8 条 Fonts 文件（3 TTF + OFL.txt/NotoSansSC-OFL.txt/LXGWWenKai-OFL.txt/README.md/SHA256SUMS.txt）
Select-String "$w\Manifest_NonUFSFiles_Win64.txt" -Pattern 'Content/Fonts/'
# 3) 整包搜索旧字体文件名：应为空
Get-ChildItem $w -Recurse -File | Where-Object { $_.Name -match '^(msyh|msyhbd|msyhl|simkai|simhei|simsun|Deng)' } | Select-Object FullName
# 4) NOTICES.txt 应含 FreeType 声明 + 两套 OFL 原文
Select-String "$w\NOTICES.txt" -Pattern 'FreeType|SIL OPEN FONT LICENSE|Copyright 2014-2021 Adobe|Copyright 2021-2026 LXGW'
# 5) 顶层 Licenses\Fonts\ 副本与哈希
Get-ChildItem "$w\Licenses\Fonts" | Select-Object Name, Length
# 6) SHA256 核对（与 SHA256SUMS.txt 前 3 行对照）
Get-FileHash "$w\Shanhai\Content\Fonts\NotoSansSC-Regular.ttf","$w\Shanhai\Content\Fonts\NotoSansSC-Bold.ttf","$w\Shanhai\Content\Fonts\LXGWWenKai-Regular.ttf" -Algorithm SHA256 | ForEach-Object { "$($_.Hash.ToLower())  $([IO.Path]::GetFileName($_.Path))" }
```

- [ ] 1) 恰好 8 个文件；无 `msyh* / simkai.ttf / simhei.ttf`。
- [ ] 2) 清单中字体为 `NotoSansSC-Regular.ttf`、`NotoSansSC-Bold.ttf`、`LXGWWenKai-Regular.ttf` 与 5 个文本文件；无旧 4 字体。
- [ ] 3) 整包（含 `Shanhai/Binaries`、`Engine`、`Content` 等）无旧字体文件名；`Shanhai/Content/Fonts` 内 TTF 的 SHA-256 与 `SHA256SUMS.txt` 一致。
- [ ] 4) `NOTICES.txt` 含 FreeType + 两套 OFL 原文（`SIL OPEN FONT LICENSE` 出现 ≥3 次或至少 2 套版权行）；顶层 `Licenses\Fonts\` 有 5 个文件。
- [ ] 5) 打包版实跑 `shots` + `garage` 通过，截图与开发版观感一致；日志无缺字/加载 warning。
- [ ] 6) 最终仓库 `git status` 不含 `unreal/Content/Fonts`、`artifacts/`；待提交项仅 `unreal/ThirdParty/Fonts/**`、`docs/FONT_PLAN.md` + 改动后的 `ShanhaiUI.cpp`/`run-ue.ps1`/`package.ps1`。建议更新 README 的「许可与来源 / 已知限制-字体」与发布清单（由 lead 统一改，本次未动现有文档）。

---

## 7. 许可与合规

| 项 | 内容 |
|---|---|
| 许可 | 两个字体项目均为 **SIL Open Font License, Version 1.1**；`fsType=0`；允许随商业软件捆绑、再分发（含出售整体产品），不得单独出售字体，须随附版权声明与许可文本，修改版不得使用保留字体名 |
| 随仓库文件 | `unreal/ThirdParty/Fonts/OFL.txt`（汇总：两份原文 + 版权清单 + 中文说明）、`NotoSansSC-OFL.txt`（4,388 B，上游原文）、`LXGWWenKai-OFL.txt`（5,171 B，上游原文）、`SHA256SUMS.txt`、`README.md` |
| 随包位置 | ① `<包>/Shanhai/Content/Fonts/`（NonUFS 整目录，含 TTF + OFL/README/SHA）；② `<包>/Licenses/Fonts/`（顶层副本，§4.4）；③ `<包>/NOTICES.txt` 追加两套 OFL 原文（UAT 生成后追加） |
| 原样分发 | 3 个 TTF 与上游字节一致（SHA-256：Regular `450625c8…f89af`、Bold `0066a522…43b9ea`、LXGW Regular `2d73eea9…8a7fc8b`，详见 `SHA256SUMS.txt`）；未改字形/name/cmap，未子集化，保留名条款不触发 |
| 不得做的事 | 不要单独售卖字体；不要用 fontTools 重写/子集化后仍保留 `Noto`/`霞鹜`/`LXGW` 等名称（OFL 保留名 + LXGW 附加许可）；不要暗示 Google/Adobe/LXGW 对游戏的背书；不要把旧 `msyh/simkai/simhei` 重新打进包 |
| 仍存在的构建期字体 | `unreal/scripts/make_materials.py`、`gen_art_assets.py`、`unreal/art_src/make_city_signs.py` 仍调用 `C:/Windows/Fonts/{msyhbd.ttc,simhei.ttf,impact.ttf,arial.ttf,arialbd.ttf}` 栅格化车身/招牌/贴图 → 产出为 PNG/材质位图，**不随包分发字体文件**，属制作工具依赖而非再分发；如发布审核要求全链路开源，可另开任务把这些脚本也迁到本目录 OFL 字体（拉丁粗体可找 OFL 替代）并重生贴图（耗时较长，不建议本次做） |
| 商标/署名 | Noto 为 Google 商标、Source 为 Adobe 保留名、LXGW/霞鹜为 LXGW 保留名；游戏致谢/许可页可写「UI 字体：Noto Sans SC（© 2014–2021 Adobe，SIL OFL 1.1）、霞鹜文楷 LXGW WenKai（© 2021–2026 LXGW / © 2020 The Klee Project Authors，SIL OFL 1.1）」 |

---

## 8. 交付物与复现信息

### 8.1 本次新建的文件

| 路径 | 大小 (B) | 入库？ | 说明 |
|---|---:|---|---|
| `unreal/ThirdParty/Fonts/NotoSansSC-Regular.ttf` | 10,540,644 | ✅ | Noto Sans SC Regular 400 静态 TTF |
| `unreal/ThirdParty/Fonts/NotoSansSC-Bold.ttf` | 10,530,408 | ✅ | Noto Sans SC Bold 700 静态 TTF |
| `unreal/ThirdParty/Fonts/LXGWWenKai-Regular.ttf` | 25,928,940 | ✅ | 霞鹜文楷 Regular v1.530 |
| `unreal/ThirdParty/Fonts/OFL.txt` | 11,782 | ✅ | 汇总 OFL 许可（两份原文 + 版权/说明） |
| `unreal/ThirdParty/Fonts/NotoSansSC-OFL.txt` | 4,388 | ✅ | 上游原文（google/fonts） |
| `unreal/ThirdParty/Fonts/LXGWWenKai-OFL.txt` | 5,171 | ✅ | 上游原文（lxgw/LxgwWenKai@v1.530） |
| `unreal/ThirdParty/Fonts/README.md` | 12,541 | ✅ | 字体/来源/许可/映射/下载复现 |
| `unreal/ThirdParty/Fonts/SHA256SUMS.txt` | 696 | ✅ | 上述文件 SHA-256 与字节数 |
| `docs/FONT_PLAN.md` | 本文件 | ✅ | 方案、实测、风险、步骤、验收 |
| `artifacts/fonts/preview-01-display.png` | 318,317 | ❌（忽略） | Display 字体 104px 与实机字号对照 |
| `artifacts/fonts/preview-02-ui-context.png` | 372,100 | ❌ | 车库 UI 片段当前 vs 推荐 + 五档 Bold 字重 |
| `artifacts/fonts/preview-03-metrics.png` | 482,950 | ❌ | 步进表 / 宽度条图 / 基线 / 推荐卡（覆盖一栏含货损复核后的 847 字符快照） |
| `artifacts/fonts/_work/**`、`_pydeps/**` | ≈216 MB | ❌ | 候选字体下载、分析脚本、Pillow 预览生成脚本、临时 pip 包（fontTools 4.69.1、uharfbuzz、brotli）；不改系统环境、不入库、不随包 |

> 未修改任何现有文件（`git status` 中本任务只新增 `unreal/ThirdParty/Fonts/**` 与 `docs/FONT_PLAN.md`；`artifacts/**` 被忽略不可见）。`run-ue.ps1`/`package.ps1`/`ShanhaiUI.cpp` 的改动留给 lead 按 §4 执行；若其它 agent 同时改了这些文件，用按行 patch 而不是整文件覆盖。

### 8.2 复现清单（artifacts/fonts/_work/）

| 脚本 | 作用 |
|---|---|
| `preview_lib.py` | 字体路径/调色板/HarfBuzz 宽度/hhea 度量/Pillow 绘制辅助 |
| `preview01.py` / `preview02.py` / `preview03.py` | 生成 3 张预览图到 `artifacts/fonts/` |
| `coverage.py` | 当前源码语料（基线 763 → 含货损快照 847 字符）+ GB2312 6763 对全部候选/VF/系统字体的缺字统计（输出 `coverage.json`）；`cargo_diff_probe.py` / `cargo_widths.py` 为并行货损新增 UI 的覆盖与字宽复核快照 |
| `width_samples.py` / `extra_metrics.py` / `extra_lines.py` / `toast_probe.py` | 真实文案宽度、紧凑 `·` 变体、其它贴右行、Toast 适配 |
| `ink_mass.py` | Bold 各字重与 Display 候选的墨量对照 |
| `vmetrics.py` / `inspect_vf.py` / `inspect_candidates.py` | hhea/OS2/fvar/name 元数据 |
| `make_license.py` | 生成 `OFL.txt`、`SHA256SUMS.txt` |

### 8.3 复跑一个小验证（可选）

```powershell
# 用随仓库字体再生成一次预览（需 Pillow；本机用 dsh runtime python + artifacts/fonts/_pydeps）
& 'C:\Users\zunff\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' artifacts\fonts\_work\preview03.py
# 校验交付字体未被改动
Get-FileHash unreal\ThirdParty\Fonts\*.ttf -Algorithm SHA256
```

---

## 9. 结论与建议（给 lead 的一句话版）

**采用「Noto Sans SC Regular + Noto Sans SC Bold（Bold/Numeric 共用）+ 霞鹜文楷 Regular（Display）」三文件 47.00 MB 方案，已备齐 OFL 原文/来源/哈希/预览；切换只改 4 行字体名 + 两段字体复制脚本 + 打包后追加许可。实机验收第一优先级是 L372 提示行（收紧 `·` 空白即可解决），其次是正文基线下移 ~0.10em 与 Display 上移 ~0.072em 的逐屏观感，以及重打包后确认包内不再含任何 `msyh/simkai/simhei` 旧字体。Display 不建议用 Noto Serif SC Bold 直接替换；若主美偏好宋体再单独立项重排。**

---

## 10. 实施结果（2026-12-21 12:50，font-switch / task-18）

> 本节记录 §4 方案的实际落地与偏差；§1–§9 为预研原文（其中行号/预测为 task-17 时点，已由本节实施结果覆盖）。

### 10.1 实际改动（提交到 `main`）

| 文件 | 实际改动 |
|---|---|
| `unreal/Source/Shanhai/ShanhaiUI.cpp` | §4.1 的 4 个 `Make(...)` 槽位 + 注释原样落地（`NotoSansSC-Regular.ttf` / `NotoSansSC-Bold.ttf` / `LXGWWenKai-Regular.ttf` / `NotoSansSC-Bold.ttf`）。**另收紧车库底栏提示行（原 L372 → 现 L387）**：`\s*·\s* → ·` 仅作用于该 `FontRegular` 10.5px 字符串（`W / S 选择合同·1 – 6 直选·Enter 接单出发·Esc 返回   \|   投资：Z 动力·X 油箱·C 舒适·V 车库·B 司机·A 成就·T 天气·R 线路图`）；未改任何 `FontDisplay`（霞鹜）文案，未改字号/坐标/对齐，未做任何 Y 偏移或字重替换。 |
| `run-ue.ps1` | §4.2 字体块原样落地（白名单清理 + 从 `unreal\ThirdParty\Fonts` 复制 8 文件 + 缺失即 `throw`）。**额外**：原文件为 UTF-8 无 BOM；在 Windows PowerShell 5.1 下新增的中文字符串会导致解析错误（`Parser::ParseFile` 5 errors），故补 UTF-8 BOM（`package.ps1` 原已有 BOM）；改后 AST 0 error，并实际执行 `.\run-ue.ps1 -ExtraArgs '-ShanhaiScript=cockpit'` 与 `'-ShanhaiScript=cruise'` 两轮均通过。 |
| `package.ps1` | §4.3 字体块 + §4.4 UAT 成功后许可块（`Licenses\Fonts\` 5 文件 + `NOTICES.txt` 追加 OFL 全文）均落地，保留 UTF-8 BOM。**未执行整包 `package.ps1`**（按分工由 lead 统一重打包）；已做 AST 解析（0 error）、字体块独立执行（`Content/Fonts` 保持 8 文件）与许可块隔离临时目录模拟实测（5 文件、`NOTICES.txt` 保留模拟 FreeType 声明并追加 OFL、`SIL OPEN FONT LICENSE` ×3）。 |
| `unreal/Content/Fonts/`（不入库） | 旧 4 版权字体先备份到 `artifacts/ue/old-fonts-backup/`，再清除；现仅 3 TTF + 5 文本（`OFL.txt`、`NotoSansSC-OFL.txt`、`LXGWWenKai-OFL.txt`、`README.md`、`SHA256SUMS.txt`）。 |
| `docs/screenshots/` | 66 张 PNG 全部为新字体 1440×900 实拍：01–63 共 64 张按映射由本轮 `artifacts/ue/ue-*.png` 覆盖（哈希全部与旧图不同）；新增 `64-cruise-hud.png`、`65-pause.png`（新字体真机手动截图，1442×932 窗口裁去标题栏/边框）。旧字体 64 张备份 `artifacts/ue/old-font-screenshots-backup/`（ignored）。 |
| `README.md` / `docs/ROADMAP_V2.md` / 本文 | README 新增「界面字体 · OFL 1.1 开源替换」章节 + 验收记录 + 已知问题/许可/结构更新；ROADMAP M5.1 `[~]`、M5.2 字体合规、§6 12:50 日志、§7 审计；本文顶部状态 + 本节。**未改** `STORE_PAGE / CHANGELOG / QA_CHECKLIST / RELEASE_* / PERF_*`（由 release-materials 统一复核）。 |

- **额外发现（预研未覆盖）**：本机 `unreal/Content/Shanhai/UI/Fonts/{YaHei,YaHeiBold,SimHei}.uasset`（早期导入的 UFont 资产，约 46 MB，当前源码/脚本零引用）因位于 AlwaysCook 的 `/Game/Shanhai` 下，会被整目录 cook 进 pak：旧包 `Manifest_UFSFiles_Win64.txt` 实际含 6 条 `Shanhai/Content/Shanhai/UI/Fonts/{YaHeiBold,YaHei,SimHei}.{uasset,ufont}`。已备份到 `artifacts/ue/old-fonts-backup/Shanhai-UI-Fonts/` 并从本机删除；`run-ue.ps1` 与 `package.ps1` 在字体块后加入守卫（`Content/Shanhai/UI/Fonts` 存在即整目录删除，已用空壳目录实测）。**重打包后除 §6.3 外还须校验**：`Manifest_UFSFiles_Win64.txt` 无 `UI/Fonts`、整包/pak 搜索 `YaHei|SimHei|.ufont` 为 0、`Manifest_NonUFSFiles_Win64.txt` 仅 8 条字体文件（3 TTF + 5 文本）。

### 10.2 构建与实机验证结果

- **构建**：`Build.bat ShanhaiEditor Win64 Development -Project=C:\code\driver\unreal\Shanhai.uproject -WaitMutex -FromMsBuild` → `Result: Succeeded`（增量 8 s；仅 `ShanhaiUI.cpp` 编译 + 链接；`artifacts/ue/font-build.log`）。
- **字体加载**：各轮日志均有 `Freetype font face in memory successfully created … Content/Fonts/NotoSansSC-Bold.ttf / NotoSansSC-Regular.ttf / LXGWWenKai-Regular.ttf`；**11 份日志全部 0 `Fatal` / 0 `Assertion failed` / 0 `Ensure condition failed` / 0 `Save failed` / 0 `Could not find Glyph` / 0 `LogSlate` warning**（切换前 `m52-shots.log` 的 4 条 `U+2713` 回退警告已消失）。

| 脚本 | 产出 | 结果（日志 `artifacts/ue/font-*.log`） |
|---|---|---|
| `shots` | 16 张 `ue-01…16` | `reward=2588/1971`（94 s）；旧字体缺字告警消失 |
| `garage` | 14 张 `ue-gr-01…10 / ue-lg-01…03 / ue-map-01` | 两次 `reward=3386`（`brand -> 松绿 (2)`、`Company -> 海港急送`，62 s） |
| `highway` | 6 张 `ue-hw-01…06` | `reward=3386`（53 s） |
| `weather` | 6 张 `ue-wx-00…05` | `Weather -> 1`（45 s） |
| `coast` | 6 张 `ue-co-00…05` | `reward=2804`（48 s） |
| `city` | 11 张 `ue-ct-00…10` | `reward=3236`（62 s） |
| `cargo`（干净档） | 9 张 `ue-cg-00…08` | 先备份并清空 `Saved/shanhai_career.json*` + `shanhai_save.txt`（`Save fresh career … money=17156`）；`reward=2260/3060/1975/2092`、`cargo=100/94/40/87`、`cargoGrade=0/0/2/1`、`cargoPenalty=0/0/525/168`、`cargoOver=0.0/0.0/0.0/4.2`；`Cargo brake: dmg=6.0 integrity=94.0` ×1、`Cargo hit: dmg=20.0 integrity=80.0/60.0/40.0 hits=1/2/3`；9 次写档全 `Save backup`+`Save ok`（69 s） |
| `cockpit`（经 `run-ue.ps1`） | 5 张 `ue-ck-01…05` | 41 s；验证改后 `run-ue.ps1` 端到端；F4「驾驶座调节」面板正常 |
| `cruise`（经 `run-ue.ps1`） | 自检日志 | 53 s；Truck `14.42/14.43/14.43 m/s（52.0 km/h）`、松开 `13.14 / 12.52`；Canal `5.40×3（19.4 km/h）`、松开 `4.00 / 3.43`；全部 `hits=0`；存档 SHA-256 未变 |

- 7 脚本全部 `cargo=100 cargoGrade=0 cargoPenalty=0 cargoOver=0.0`，金额/事件与切换前逐项一致。`cargo` 跑完已从 `artifacts/ue/orig-save/` 还原原 Lv.6 存档并清除 cargo 产生的 `.bak`，还原后 SHA-256 与切换前一致（`shanhai_career.json` `72ABABD9F603F827…`、`shanhai_save.txt` `3423884D376D6CB9…`）。
- 真机手动（Cua 窗口定向输入，新字体）：`artifacts/ue/font-manual.log`：按 `1` → 按住 `W` 5 s → 松开 → `F` → `Cruise ON mode=Truck speed=14.61 minSpeed=4.00`，HUD「自动巡航」徽标 + 52 km/h + Toast「自动巡航 已开启 / 保持约 50 km/h · W 油门 / S 刹车 / Space 手刹或再按 F 取消」；`font-manual-pause.log`：重新启动 → `1` → 2.6 s 后 `Esc` → 干净暂停页（0 km/h、车况/鲜货 100%）。对应 `docs/screenshots/64-cruise-hud.png`、`65-pause.png`。

### 10.3 逐屏验收与实际偏差（对照 §3 / §6）

1. **实际渲染宽度比 §3.6 预测约大 1.3×**：旧字体下车库底栏 L372/L387 实机宽约 860px（预测 654.9px），收紧后约 830px（预测 626.5px）；即“未收紧会到 x≈1412 越 1408 安全线”在 1440×900 实机上并未发生（旧版本就在安全线内）。但按 §4.7 L1 仍保留 `·` 收紧：收紧后比旧字体还短约 30px、居中后终点 ≈x1135，留白更稳，观感略紧凑但清晰可读（已放大核对）。
2. **`·` 变全角**：正文/标题/HUD 中 `" · "` 间距普遍变宽、更疏朗；实机逐张确认无因此溢出/裁切（包括最长 HUD 副标、Toast 副标、结算底注、Ledger 底注、地图说明、暂停副标）。仅车库底栏这一条 10.5px 长行收紧；其余未改。
3. **Display（霞鹜文楷 Regular）**：Hero `山海之间`、`今日可接合同`、合同名、`成就与经营`、`航线网络图`、结算 `丝滑抵达/货损抵达/微损抵达/丝滑靠泊`、暂停 `休息一下` 等实机基线与手绘边框/分隔线/副标关系正常，未做 §3.7 的 Y 补偿，也未换 Medium（Regular 字重观感已足够；更饱满但气质一致）。
4. **字形覆盖**：`✓`（运河「航程 · 三桥一渡」已完成项，实拍 `11-canal-tongji.png`）、`≥`/`<`（车库「货物完好」底注）、`− 525 货损`/`− 168 货损`（结算拆解）、`−3.0%/秒`（超速告警）、`→`、`×`、`°`、`¥`、`Ⅱ` 全部真实字形；无 `□`/`?`/乱码/空白字。
5. **无其他溢出/基线错位**：主菜单、车库 6 行板 + 投资卡 + Toast、Ledger、航线图、公路/高速/海岸/城市/运河 HUD（含高度/速度弧/状态卡/按键卡）、CargoAlert pill、5 种结算页、第一人称/环视、F4 驾驶座面板、暂停页均通过；评级 `S/A/B` 大字在圆环内居中正常；金额/数字右对齐变窄无问题。
6. **唯一遗留（非字体缺陷）**：`artifacts/package/Windows` 仍是切换前旧包（含旧版权字体、无 OFL、无 M5.2 最新代码），需 lead 重跑 `package.ps1`（脚本已改并自查）后按 §6.3 校验并冒烟；离线贴图/招牌脚本仍用系统字体栅格化位图（不随包分发字体，见 §5 R12）；`docs/STORE_PAGE.md / CHANGELOG.md / QA_CHECKLIST.md / RELEASE_*.md / PERF_*.md` 本轮未改，需发布物料统一复核（字体/许可/截图数量）；⑤ 旧原型 UFont 资产（`Content/Shanhai/UI/Fonts`）已备份删除并加脚本守卫，重打包后须复核 UFS 清单/pak 中 `UI/Fonts|YaHei|SimHei` 为 0。
