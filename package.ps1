# 山海之间 · UE 5.9 Windows 打包脚本（BuildCookRun → artifacts\package\Windows\Shanhai.exe）
# 用法: .\package.ps1            （Development，默认）
# 说明: 首次打包在 4 核 i3 上约 13 分钟（SM5+SM6 着色器 + 3471 个包 cook）；增量打包会快一些。
param([string]$Config = 'Development', [string]$Out = '')
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Proj = Join-Path $Root 'unreal\Shanhai.uproject'
$UE = $env:UE_ROOT
if (-not $UE) {
    foreach ($c in @((Join-Path $env:USERPROFILE 'Epic Games\UE_5.9'), (Join-Path $env:ProgramFiles 'Epic Games\UE_5.9'), 'C:\Epic Games\UE_5.9', 'D:\Epic Games\UE_5.9')) {
        if ($c -and (Test-Path (Join-Path $c 'Engine\Build\BatchFiles\RunUAT.bat'))) { $UE = $c; break }
    }
}
if (-not $UE) { throw '未找到 UE 5.9，请设置 UE_ROOT。' }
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
# 清理旧的原型字体资产（早期导入的 UFont 位于 /Game/Shanhai 下，会被 AlwaysCook 暂存进包；当前运行时只用 Content\Fonts 的 OFL TTF）
$LegacyFontDir = Join-Path $Root 'unreal\Content\Shanhai\UI\Fonts'
if (Test-Path $LegacyFontDir) { Remove-Item $LegacyFontDir -Recurse -Force }
if (-not $Out) { $Out = Join-Path $Root 'artifacts\package' } elseif (-not [System.IO.Path]::IsPathRooted($Out)) { $Out = Join-Path $Root $Out }
& (Join-Path $UE 'Engine\Build\BatchFiles\RunUAT.bat') BuildCookRun "-project=$Proj" -noP4 -platform=Win64 "-clientconfig=$Config" -build -cook -stage -pak -archive "-archivedirectory=$Out" -utf8output -unattended -nocompileeditor -skipbuildeditor -nodebuginfo
if ($LASTEXITCODE -ne 0) { throw "打包失败（exit $LASTEXITCODE）" }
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
Write-Host "打包完成: $(Join-Path $Out 'Windows\Shanhai.exe')"
Write-Host "字体许可: $(Join-Path $WinOut 'Licenses\Fonts')"
