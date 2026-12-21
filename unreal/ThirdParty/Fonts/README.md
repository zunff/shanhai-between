# 《山海之间》UI 字体资产（SIL OFL 1.1 · 可再分发）

本目录是运行时 Slate UI 的 **OFL 开源中文字体**资产，用于替换原先从 `C:\Windows\Fonts` 复制、随包再分发的微软雅黑 / 楷体（版权字体）。全部字体均为**上游原始文件、未修改、未重命名、未子集化**，随仓库提交并随安装包分发。

- 预研结论、替换步骤、字宽/基线实测、风险与逐屏验收清单见 [`docs/FONT_PLAN.md`](../../../docs/FONT_PLAN.md)。
- 当前状态：**资产已就绪，源码/脚本尚未切换**（由 lead 统一提交）；下方「建议映射」即 `ShanhaiUI.cpp` 四个 `Make(...)` 的目标文件名。
- 评估用对比图在 `artifacts/fonts/`（被 `.gitignore` 忽略，不入库、不随包）。

## 1. 随包文件清单

| 文件 | 字体 / 字重 | 版本（name 表） | 大小 (bytes) | 建议角色 | 来源 |
|---|---|---|---:|---|---|
| `NotoSansSC-Regular.ttf` | Noto Sans SC Regular（400，静态 TTF） | Version 2.004-H2 | 10,540,644 | `FontRegular` | Google Fonts 官方 CDN（见 §3） |
| `NotoSansSC-Bold.ttf` | Noto Sans SC Bold（700，静态 TTF） | Version 2.004-H2 | 10,530,408 | `FontBold`、`FontNumeric`（复用同一文件） | Google Fonts 官方 CDN（见 §3） |
| `LXGWWenKai-Regular.ttf` | 霞鹜文楷 LXGW WenKai Regular（400，静态 TTF） | Version 1.530; October 18, 2026 | 25,928,940 | `FontDisplay` | `lxgw/LxgwWenKai` 标签 `v1.530` |
| **合计** | 3 个字体文件 | — | **46,999,992**（47.00 MB / 44.82 MiB） | — | — |

许可与校验文件（同目录，随包附带）：

| 文件 | 说明 |
|---|---|
| `OFL.txt` | **汇总许可**：两份上游 OFL 1.1 原文按原样拼接 + 版权清单，供随包/关于页面整体附带 |
| `NotoSansSC-OFL.txt` | Noto Sans SC 上游许可原文（4,388 B，取自 `google/fonts` 的 `ofl/notosanssc/OFL.txt`） |
| `LXGWWenKai-OFL.txt` | 霞鹜文楷上游许可原文（5,171 B，取自 `lxgw/LxgwWenKai@v1.530` 的 `OFL.txt`） |
| `SHA256SUMS.txt` | 字体与许可文件的 SHA-256 与字节数 |

### 资产属性（fontTools 实测）

| 字体 | 字形数 | cmap 码位 | UPM | fsType | usWeightClass | hhea asc / desc / gap (em) | 行高 (em) |
|---|---:|---:|---:|---:|---:|---|---:|
| Noto Sans SC Regular | 30,796 | 30,890 | 1000 | 0（可安装/可嵌入） | 400 | 1.160 / −0.288 / 0.000 | 1.448 |
| Noto Sans SC Bold | 30,796 | 30,890 | 1000 | 0 | 700 | 1.160 / −0.288 / 0.000 | 1.448 |
| LXGW WenKai Regular | 47,336 | 46,926 | 1000 | 0 | 400 | 0.928 / −0.256 / 0.000 | 1.184 |

三者为纯静态 TTF（`glyf` 轮廓，无 `fvar`），文件魔数 `00 01 00 00`，可被 FreeType / UE 5.9 Slate 直接加载。

## 2. 建议角色映射

`unreal/Source/Shanhai/ShanhaiUI.cpp` L97–L100 的四个 `Make(...)`：

| 代码角色 | 当前（Windows 版权字体） | 替换为（本目录） | 说明 |
|---|---|---|---|
| `FontRegular` | `msyh.ttc`（微软雅黑 Regular） | `NotoSansSC-Regular.ttf` | 正文/说明/小字；中文等宽 1em，字形更清晰，覆盖 `✓` |
| `FontBold` | `msyhbd.ttc`（微软雅黑 Bold） | `NotoSansSC-Bold.ttf` | 标题/按钮/强调；700 是 Medium/SemiBold/Bold/Black 中墨量最接近雅黑 Bold 的（中文 −8~−17%，数字 −0.1%） |
| `FontDisplay` | `simkai.ttf`（楷体） | `LXGWWenKai-Regular.ttf` | Hero 标题、公司名、页眉、合同名、结算标题、暂停标题；楷体气质与字重最接近 SimKai 的 OFL 字体 |
| `FontNumeric` | `msyhbd.ttc`（微软雅黑 Bold） | `NotoSansSC-Bold.ttf` | 与 `FontBold` 复用同一文件（不额外占体积）；金额/速度/等级数字较雅黑 Bold 窄约 4–5%，更不易溢出 |

覆盖实测：对 `unreal/Source/Shanhai` 源码语料（任务基线 763 字符；截至 11:50 含并行货损改动的 847 字符 = 726 汉字 + 121 其他符号/ASCII）及 GB2312 6,763 字，三个文件缺字均为 **0**；当前雅黑缺 `✓`/`⇒`，楷体还缺 `¥`/`²`/`−`。详见 `docs/FONT_PLAN.md` §3.5。

**不推荐的直接替换**：`NotoSerifSC-Bold.ttf`（思源宋体 Bold，14.78 MB，OFL）——宋体/明朝体气质与当前楷体差异大、墨量约 2 倍、Slate 预测首行基线下移 0.151em（104 px 标题 ≈ +15.7 px）、行高 +25.9%，属重新设计标题而非平滑替换；仅建议作为备选（见 `docs/FONT_PLAN.md`），**未放入本目录**。

**可选备选**：同仓库同标签的 `LXGWWenKai-Medium.ttf`（25,800,076 B，字重略粗一档）可原样替换 `LXGWWenKai-Regular.ttf` 作为 `FontDisplay`；二者宽度、度量完全一致，仅换文件名。未随包以控制体积。

## 3. 来源与可复现下载（2026-12-21，Asia/Hong_Kong）

> 本机 `hosts` 将 `github.com` / `raw.githubusercontent.com` 等指向 `127.0.0.1`；GitHub 通过本机 relay 可达，Google Fonts CDN 直连可达。以下 URL 为实际取值来源。

### 3.1 Noto Sans SC Regular / Bold（静态字重）

- 上游项目：Noto CJK（Adobe + Google）· `google/fonts` 目录 `ofl/notosanssc`（`METADATA.pb`: license `OFL`，source repository `https://github.com/notofonts/noto-cjk`，source commit `523d033d6cb47f4a80c58a35753646f5c3608a78`）。
- 获取方式：向 Google Fonts CSS API v2 请求 TTF（无浏览器 UA 时返回 `format('truetype')` 的**静态单字重**文件，非 VF、非 woff2 子集）：

```powershell
# 列出各字重对应的官方 TTF URL
curl.exe -sS "https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;500;600;700;900&display=swap"
```

实际下载的两个文件（`v41`）：

| 文件 | 官方 URL | 大小 (B) | SHA-256 |
|---|---|---:|---|
| `NotoSansSC-Regular.ttf` | `https://fonts.gstatic.com/s/notosanssc/v41/k3kCo84MPvpLmixcA63oeAL7Iqp5IZJF9bmaG9_FnYw.ttf` | 10,540,644 | `450625c8d46ab3df97b7904ded955ec2746d17ec76740cb1e91d1ba63a0f89af` |
| `NotoSansSC-Bold.ttf` | `https://fonts.gstatic.com/s/notosanssc/v41/k3kCo84MPvpLmixcA63oeAL7Iqp5IZJF9bmaGzjCnYw.ttf` | 10,530,408 | `0066a522a1ac007c1d72bc4fccb114f80ff7294641c78cead9715bd14d43b9ea` |

- 许可原文：`https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/notosanssc/OFL.txt`（即 `google/fonts` 的 `ofl/notosanssc/OFL.txt`；`raw.githubusercontent.com` 被 hosts 拦截，经 jsDelivr 取同一文件）→ 本目录 `NotoSansSC-OFL.txt`，4,388 B，SHA-256 `1c05c68c34f9708415aada51f17e1b0092d2cea709bf4a94cd38114f9e73d7d9`。
- 字体 name 表版权行：`(c) 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'.`；名称 `Noto Sans SC` / `Noto Sans SC Bold`，PS 名 `NotoSansSC-Regular` / `NotoSansSC-Bold`。

复现命令（PowerShell）：

```powershell
$u = 'https://fonts.gstatic.com/s/notosanssc/v41/'
Invoke-WebRequest ($u + 'k3kCo84MPvpLmixcA63oeAL7Iqp5IZJF9bmaG9_FnYw.ttf') -OutFile 'NotoSansSC-Regular.ttf'
Invoke-WebRequest ($u + 'k3kCo84MPvpLmixcA63oeAL7Iqp5IZJF9bmaGzjCnYw.ttf')   -OutFile 'NotoSansSC-Bold.ttf'
Invoke-WebRequest 'https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/notosanssc/OFL.txt' -OutFile 'NotoSansSC-OFL.txt'
Get-FileHash NotoSansSC-Regular.ttf,NotoSansSC-Bold.ttf -Algorithm SHA256   # 对照 SHA256SUMS.txt
```

### 3.2 霞鹜文楷 LXGW WenKai Regular（v1.530）

- 上游仓库：`https://github.com/lxgw/LxgwWenKai`，标签 `v1.530`（commit `4becfb4d5cf0c92cfdb60a6e9b504bda43315325`），发布页 `https://github.com/lxgw/LxgwWenKai/releases/tag/v1.530`。
- 路径：`fonts/TTF/LXGWWenKai-Regular.ttf`、`OFL.txt`（同标签）。镜像可达：`https://cdn.jsdelivr.net/gh/lxgw/LxgwWenKai@v1.530/fonts/TTF/LXGWWenKai-Regular.ttf`（本机经 GitHub 稀疏克隆取标签原文）。
- 大小 25,928,940 B；SHA-256 `2d73eea94ad808999d90c0000c239a84a33b09d4bc6ab6c5b8bbf1eda8a7fc8b`。
- 许可原文 `OFL.txt`（5,171 B，SHA-256 `1a25e35da1031c6c3436fde545bb9cb5aca954e9873afe510c834b8b79bd21a0`）→ 本目录 `LXGWWenKai-OFL.txt`。
- 版权行（name 表与 OFL 一致）：`Copyright 2021-2026 LXGW (https://github.com/lxgw/LxgwWenKai), with Reserved Font Name '霞鹜', '霞鶩', '落霞孤鹜', '落霞孤鶩' and 'LXGW'. [ADDITIONAL PERMISSION] ...` + `Copyright 2020 The Klee Project Authors (https://github.com/fontworks-fonts/Klee)`；名称 `LXGW WenKai`，PS 名 `LXGWWenKai-Regular`。

> LXGW WenKai 的 OFL 附加许可允许在「未修改源码」的重编译版本或仅用于 Web 交付的子集/格式转换中继续使用保留字体名；本目录为**上游原样 TTF**，未触发改名条件。若未来要子集化/改字形，须先读 `LXGWWenKai-OFL.txt` 的保留名与附加许可条款（重命名 + 不在桌面字体平台分发等）。

### 3.3 仅评估、未随包（记录以便复核）

| 字体文件 | 版本 | 大小 | 来源 URL | 结论 |
|---|---|---:|---|---|
| `NotoSerifSC-Bold.ttf` | 2.003-H1 | 14,784,324 B | `https://fonts.gstatic.com/s/notoserifsc/v36/H4cyBXePl9DZ0Xe7gG9cyOj7uK2-n-D2rd4FY7RlrCWv.ttf`（Google Fonts CSS API `family=Noto+Serif+SC:wght@600;700;900`；`v36`） | Display 备选，不推荐直接替换；许可 `ofl/notoserifsc/OFL.txt`（`gf_ofl_notoserifsc_OFL.txt`） |
| `NotoSansSC-Medium/SemiBold/Black.ttf` | 2.004-H2 | 各 ≈10.52–10.53 MB | 同上 `Noto+Sans+SC:wght@400;500;600;700;900` CSS 对应 URL | 仅字重对照；Bold 700 最接近雅黑 Bold |
| `LXGWWenKai-Medium.ttf` | 1.530 | 25,800,076 B | `lxgw/LxgwWenKai@v1.530` → `fonts/TTF/LXGWWenKai-Medium.ttf` | `FontDisplay` 可选备选（同度量，仅换文件名） |
| 本机 `C:\Windows\Fonts\NotoSansSC-VF.ttf` | `Version 2.04;...;non-release` | 17,773,244 B | 随 Windows 预装（非官方发布版） | **不可直接使用**：VF 默认实例是 `wght=100` Thin（PS 名 `NotoSansSC-Thin`）；Slate 无轴选择 API（详见 FONT_PLAN） |
| 本机 `C:\Windows\Fonts\NotoSerifSC-VF.ttf` | `Version 2.02;...;non-release` | 25,129,160 B | 随 Windows 预装 | 同上，VF 默认 `wght=200` ExtraLight（`NotoSerifSC-ExtraLight`）；且非发布版、体量大 |

## 4. 许可与合规要点

- **SIL Open Font License 1.1**：允许免费使用、研究、修改、再分发（含随商业软件捆绑与出售），前提是：
  1. 字体文件与上述版权声明、许可文本一同分发 → 本目录 `NotoSansSC-OFL.txt`、`LXGWWenKai-OFL.txt`、`OFL.txt`；**打包时必须随包附带**（计划见 `docs/FONT_PLAN.md` §5）。
  2. 不得单独出售字体本身 → 本项目随游戏整体分发，合规。
  3. 不得在修改版中使用保留字体名 → **本目录文件保持上游原样**，未改名/未修改，不触发；不要用 fontTools 等重写字形后仍沿用原名。
  4. 字体按「AS IS」提供，无担保 → 免责声明已在许可原文中。
- **不暗示背书**：不得用 Noto / Google / Adobe / LXGW 名义为游戏背书；README/致谢中仅作事实性来源说明。
- **包内不应再出现版权字体**：`unreal/Content/Fonts/` 现有 `msyh.ttc / msyhbd.ttc / simkai.ttf / simhei.ttf` 是历史本机复制物（已 gitignore）；`DefaultGame.ini` 的 `+DirectoriesToAlwaysStageAsNonUFS=(Path="Fonts")` 会把该目录**整目录**打进包，所以切换脚本时必须先清掉旧文件（`docs/FONT_PLAN.md` §4 有清理片段与验证清单）。
- **构建期字体 ≠ 随包字体**：`unreal/scripts/make_materials.py`、`gen_art_assets.py`、`unreal/art_src/make_city_signs.py` 仍用 Windows 字体（msyhbd / simhei / impact / arial）把文字栅格化进车身/招牌 PNG。这些脚本只在制作阶段运行，产出是位图贴图，不随包分发字体文件；本次范围只替换运行时 Slate UI 字体。若要在非 Windows 环境重建贴图或彻底去 Windows 字体依赖，需另行替换这些脚本的字体路径（不在本任务内）。

## 5. 安装/使用提示

- `ShanhaiUI.cpp` L92–L96 从 `FPaths::ProjectContentDir() / TEXT("Fonts")` 按文件名加载；四个 `Make(...)` 均以 typeface 名 `"Regular"` 创建 `FStandaloneCompositeFont`，所以**每个角色必须各自指向对应静态字重文件**（Slate 不会按 `usWeightClass` 自动选粗体，也不会合成粗体/VF 轴）。
- `run-ue.ps1` / `package.ps1` 应改为从本目录复制到 `unreal/Content/Fonts/`（TTF + 许可），并清理旧字体；`Content/Fonts` 仍在 `.gitignore` 中，`unreal/ThirdParty/Fonts/**` 未被忽略，可直接 `git add`。
- 具体 4 处代码行、脚本片段、打包后许可位置、回退步骤与逐屏验收项：见 [`docs/FONT_PLAN.md`](../../../docs/FONT_PLAN.md)。
