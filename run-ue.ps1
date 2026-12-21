# 山海之间 · Unreal Engine 5.9 原生 PC 版 —— 一键运行脚本
# 用法:
#   .\run-ue.ps1                 # 默认 1440x900 窗口启动游戏
#   .\run-ue.ps1 -ResX 1920 -ResY 1080
#   .\run-ue.ps1 -Shots          # 自动演示 + 截图（输出到 artifacts\ue\ue-*.png）
param(
    [int]$ResX = 1440,
    [int]$ResY = 900,
    [switch]$Shots,
    [string]$ExtraArgs = ''
)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Proj = Join-Path $Root 'unreal\Shanhai.uproject'
$UnrealDir = Join-Path $Root 'unreal'

# 1) 查找 UE 5.9 安装目录（可用环境变量 UE_ROOT 覆盖）
$UE = $env:UE_ROOT
if (-not $UE) {
    $cands = @(
        (Join-Path $env:USERPROFILE 'Epic Games\UE_5.9'),
        (Join-Path $env:ProgramFiles 'Epic Games\UE_5.9'),
        'C:\Epic Games\UE_5.9', 'D:\Epic Games\UE_5.9', 'D:\UE_5.9'
    )
    foreach ($c in $cands) { if ($c -and (Test-Path (Join-Path $c 'Engine\Binaries\Win64\UnrealEditor.exe'))) { $UE = $c; break } }
}
if (-not $UE -or -not (Test-Path (Join-Path $UE 'Engine\Binaries\Win64\UnrealEditor.exe'))) {
    throw "未找到 Unreal Engine 5.9。请安装 UE 5.9 后设置环境变量 UE_ROOT 指向引擎目录（例如 C:\Users\<you>\Epic Games\UE_5.9）。"
}
$Editor = Join-Path $UE 'Engine\Binaries\Win64\UnrealEditor.exe'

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
# 清理旧的原型字体资产（早期导入的 UFont 位于 /Game/Shanhai 下，会被 AlwaysCook 进包；当前运行时只用 Content\Fonts 的 OFL TTF）
$LegacyFontDir = Join-Path $UnrealDir 'Content\Shanhai\UI\Fonts'
if (Test-Path $LegacyFontDir) { Remove-Item $LegacyFontDir -Recurse -Force }

# 3) 首次运行：导入 / 生成 UE 资产（GLB -> /Game/Shanhai、项目材质、Nanite/HISM 修正；约 5–8 分钟）
$ContentAssets = Join-Path $UnrealDir 'Content\Shanhai'
$NeedAssets = (-not (Test-Path (Join-Path $ContentAssets 'truck'))) -or (-not (Test-Path (Join-Path $ContentAssets 'arch_ex'))) -or (-not (Test-Path (Join-Path $ContentAssets 'Materials\M_Water.uasset')))
if ($NeedAssets) {
    $Cmd = Join-Path $UE 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
    Write-Host '[assets] 首次运行：正在导入 GLB 资产并生成材质/贴图（约 5–8 分钟，只需一次）...'
    foreach ($sc in @('fix_interchange_materials.py', 'make_materials.py', 'import_assets.py', 'fix_imports.py')) {
        & $Cmd $Proj '-run=pythonscript' "-script=$(Join-Path $UnrealDir "scripts\$sc")" -unattended -nosplash -nopause
        if ($LASTEXITCODE -ne 0) { throw "资产准备失败：$sc（查看上方输出）" }
    }
    Write-Host '[assets] 资产准备完成。'
}
# 3b) 首次运行：导入合成音效（引擎/路噪/汽笛/水乡/摇橹/提示音，约 10 秒）
if (-not (Test-Path (Join-Path $ContentAssets 'Audio\SW_Engine.uasset'))) {
    $Cmd = Join-Path $UE 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
    Write-Host '[assets] 导入合成音效（约 10 秒）...'
    & $Cmd $Proj '-run=pythonscript' "-script=$(Join-Path $UnrealDir 'scripts\import_audio.py')" -unattended -nosplash -nopause
}

# 4) 首次运行：若尚未编译游戏模块则自动编译（需要 VS2022 C++ 桌面工具链 + Windows SDK）
$Dll = Join-Path $UnrealDir 'Binaries\Win64\UnrealEditor-Shanhai.dll'
if (-not (Test-Path $Dll)) {
    Write-Host '[build] 首次运行，正在编译 C++ 游戏模块（约 1-3 分钟）...'
    & (Join-Path $UE 'Engine\Build\BatchFiles\Build.bat') ShanhaiEditor Win64 Development "-Project=$Proj" -WaitMutex -FromMsBuild
    if ($LASTEXITCODE -ne 0) { throw '编译失败，请查看上方输出。' }
}

# 5) 启动
$Log = Join-Path $Root 'artifacts\ue\run.log'
New-Item -ItemType Directory -Force -Path (Split-Path $Log) | Out-Null
$argList = @("`"$Proj`"", '-game', '-windowed', "-ResX=$ResX", "-ResY=$ResY", '-nosplash', '-log', "-abslog=$Log")
if ($Shots) { $argList += @('-ShanhaiScript=shots', '-DisableAllScreenMessages') }
if ($ExtraArgs) { $argList += $ExtraArgs.Split(' ') }
Start-Process -FilePath $Editor -ArgumentList $argList -WorkingDirectory $UnrealDir
Write-Host "山海之间 已启动（UE 5.9，${ResX}x${ResY}）。日志: $Log"
if ($Shots) { Write-Host '自动演示中，截图输出到 artifacts\ue\ue-*.png（单次约 1–3 分钟，首次需编译着色器）。' }
