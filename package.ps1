# 山海之间 · UE 5.9 Windows 打包脚本（BuildCookRun → artifacts\package\Windows\Shanhai.exe）
# 用法: .\package.ps1            （Development，默认）
# 说明: 首次打包在 4 核 i3 上约 13 分钟（SM5+SM6 着色器 + 3471 个包 cook）；增量打包会快一些。
param([string]$Config = 'Development')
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
# 打包前确保字体已在本机 Content\Fonts（不入库；from Windows\Fonts）
$FontDir = Join-Path $Root 'unreal\Content\Fonts'; New-Item -ItemType Directory -Force -Path $FontDir | Out-Null
foreach ($f in @('msyh.ttc', 'msyhbd.ttc', 'simkai.ttf', 'simhei.ttf')) {
    $src = Join-Path $env:WINDIR "Fonts\$f"; $dst = Join-Path $FontDir $f
    if ((Test-Path $src) -and -not (Test-Path $dst)) { Copy-Item $src $dst -Force }
}
$Out = Join-Path $Root 'artifacts\package'
& (Join-Path $UE 'Engine\Build\BatchFiles\RunUAT.bat') BuildCookRun "-project=$Proj" -noP4 -platform=Win64 "-clientconfig=$Config" -build -cook -stage -pak -archive "-archivedirectory=$Out" -utf8output -unattended -nocompileeditor -skipbuildeditor -nodebuginfo
if ($LASTEXITCODE -ne 0) { throw "打包失败（exit $LASTEXITCODE）" }
Write-Host "打包完成: $(Join-Path $Out 'Windows\Shanhai.exe')"
