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

# >>> brand block begin >>>
# ---------------------------------------------------------------------------
# 打包后品牌化（DEF-19）：向输出目录的 exe 写入版本资源（0.10.1 + 产品/公司/版权/描述）与应用图标。
#   * 工具：tools\win\pe_brand.py（仅 Python 标准库 ctypes：BeginUpdateResourceW/UpdateResourceW/EndUpdateResourceW）
#   * 目标：$Out\Windows\Shanhai.exe（root 启动器）+ $Out\Windows\Shanhai\Binaries\Win64\*.exe（游戏体）
#   * 开发/Shipping 两分支共用；只改输出目录里的 exe；工具在临时副本上原子写入并回读校验，失败不改原 exe。
#   * 失败/缺依赖只发明确 Warning（[brand] ...），不会静默吞掉；成功时逐个打印 FileVersion/ProductVersion 回读。
#   * 若以后加代码签名：必须先品牌化、再签名（改 PE 资源会使 Authenticode 签名失效）。
# ---------------------------------------------------------------------------
$BrandVersion = '0.10.1'
try {
    $BrandIni = Join-Path $Root 'unreal\Config\DefaultGame.ini'
    if (Test-Path -LiteralPath $BrandIni) {
        $BrandIniText = [System.IO.File]::ReadAllText($BrandIni, [System.Text.Encoding]::UTF8)
        $BrandVerMatch = [regex]::Match($BrandIniText, '(?m)^\s*ProjectVersion\s*=\s*(\d+(?:\.\d+){0,3})\s*$')
        if ($BrandVerMatch.Success) { $BrandVersion = $BrandVerMatch.Groups[1].Value }
        else { Write-Warning "[brand] DefaultGame.ini 未找到 ProjectVersion，回退版本号 $BrandVersion" }
    } else {
        Write-Warning "[brand] 未找到 $BrandIni，回退版本号 $BrandVersion"
    }
} catch {
    Write-Warning "[brand] 读取 DefaultGame.ini ProjectVersion 失败，回退版本号 $BrandVersion : $_"
}
$BrandTool = Join-Path $PSScriptRoot 'tools\win\pe_brand.py'
$BrandIco = Join-Path $PSScriptRoot 'unreal\art_src\app_icon\app.ico'
$BrandProduct = '山海之间 / Shanhai Between'
$BrandCompany = 'Shanhai Workshop'
$BrandCopyright = '© 2026 Shanhai Workshop'
$BrandDescLauncher = '山海之间 · 启动器'
$BrandDescGame = '山海之间 · 中国公路模拟'
$BrandTargets = New-Object System.Collections.ArrayList
$BrandProblems = New-Object System.Collections.ArrayList
$BrandOk = 0

# -- 目标收集：root bootstrap + Win64 下全部 *.exe
$BrandLauncherExe = Join-Path $WinOut 'Shanhai.exe'
if (Test-Path -LiteralPath $BrandLauncherExe) {
    [void]$BrandTargets.Add(@{ Exe = $BrandLauncherExe; Role = 'launcher'; Desc = $BrandDescLauncher })
} else {
    [void]$BrandProblems.Add("缺少 root 启动器 $BrandLauncherExe")
    Write-Warning "[brand] 警告: 找不到 root 启动器 $BrandLauncherExe；启动器不会写入版本/图标（DEF-19 未清）"
}
$BrandGameDir = Join-Path $WinOut 'Shanhai\Binaries\Win64'
$BrandGameExes = @()
if (Test-Path -LiteralPath $BrandGameDir) {
    $BrandGameExes = @(Get-ChildItem -LiteralPath $BrandGameDir -Filter '*.exe' -File -ErrorAction SilentlyContinue | Sort-Object Name)
}
if ($BrandGameExes.Count -eq 0) {
    [void]$BrandProblems.Add("缺少游戏体 $BrandGameDir\*.exe")
    Write-Warning "[brand] 警告: 在 $BrandGameDir 找不到游戏体 *.exe；游戏体不会写入版本/图标（DEF-19 未清）"
} else {
    foreach ($BrandGameExe in $BrandGameExes) {
        [void]$BrandTargets.Add(@{ Exe = $BrandGameExe.FullName; Role = 'game'; Desc = $BrandDescGame })
    }
}

# -- 定位 Python 3.8+：DSH_PYTHON > DSH_HOME/自带运行时 > USERPROFILE/.dsh > PATH 上的 python/python3/py -3
$BrandPy = $null
$BrandPyPrefix = @()
$BrandPyCandidates = New-Object System.Collections.ArrayList
if ($env:DSH_PYTHON) { [void]$BrandPyCandidates.Add(@($env:DSH_PYTHON)) }
if ($env:DSH_HOME) { [void]$BrandPyCandidates.Add(@((Join-Path $env:DSH_HOME 'dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'))) }
if ($env:USERPROFILE) { [void]$BrandPyCandidates.Add(@((Join-Path $env:USERPROFILE '.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'))) }
foreach ($BrandPyName in @('python', 'python3')) {
    $BrandPyCmd = Get-Command $BrandPyName -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($BrandPyCmd) { [void]$BrandPyCandidates.Add(@($BrandPyCmd.Source)) }
}
$BrandPyCmd = Get-Command 'py' -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if ($BrandPyCmd) { [void]$BrandPyCandidates.Add(@($BrandPyCmd.Source, '-3')) }
foreach ($BrandCand in $BrandPyCandidates) {
    $BrandCandExe = [string]$BrandCand[0]
    if (-not $BrandCandExe) { continue }
    if (($BrandCandExe -match '[\\/]') -and -not (Test-Path -LiteralPath $BrandCandExe)) { continue }
    $BrandCandRest = @()
    if ($BrandCand.Count -gt 1) { $BrandCandRest = @($BrandCand[1..($BrandCand.Count - 1)]) }
    try {
        & $BrandCandExe @BrandCandRest -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) { $BrandPy = $BrandCandExe; $BrandPyPrefix = $BrandCandRest; break }
    } catch { }
}

if ($BrandTargets.Count -eq 0) {
    Write-Warning '[brand] 警告: 没有可品牌化的 exe（输出目录结构异常），跳过版本/图标注入'
} elseif (-not (Test-Path -LiteralPath $BrandTool)) {
    [void]$BrandProblems.Add("缺少工具 $BrandTool")
    Write-Warning "[brand] 警告: 找不到品牌化工具 $BrandTool，跳过 exe 版本/图标注入（DEF-19 未清）"
} elseif (-not (Test-Path -LiteralPath $BrandIco)) {
    [void]$BrandProblems.Add("缺少图标 $BrandIco")
    Write-Warning "[brand] 警告: 找不到应用图标 $BrandIco（可运行 unreal\art_src\make_app_icon.py 重新生成），跳过 exe 版本/图标注入（DEF-19 未清）"
} elseif (-not $BrandPy) {
    [void]$BrandProblems.Add('未找到 Python 3.8+（可用环境变量 DSH_PYTHON 指定 python.exe）')
    Write-Warning "[brand] 警告: 未找到可用的 Python 3.8+（可用环境变量 DSH_PYTHON 指定 python.exe），跳过 exe 版本/图标注入（DEF-19 未清）"
} else {
    Write-Host "[brand] 工具: $BrandTool | 图标: $BrandIco | Python: $BrandPy $($BrandPyPrefix -join ' ')"
    Write-Host "[brand] 版本: $BrandVersion · 产品: $BrandProduct · 公司: $BrandCompany · 目标: $($BrandTargets.Count) 个 exe"
    $BrandOldPyIo = $env:PYTHONIOENCODING
    $BrandOldPyUtf8 = $env:PYTHONUTF8
    try {
        # 让 Python 的 stdout/stderr 编码与当前控制台解码一致（本机/pwsh 7 为 utf-8；PS 5.1 中文控制台为 gb2312），避免中文日志乱码
        $BrandOutEnc = 'utf-8'
        try { if ([Console]::OutputEncoding -and [Console]::OutputEncoding.WebName) { $BrandOutEnc = [Console]::OutputEncoding.WebName } } catch { }
        $env:PYTHONIOENCODING = "${BrandOutEnc}:replace"
        $env:PYTHONUTF8 = '1'
        foreach ($BrandTarget in $BrandTargets) {
            $BrandInvokeArgs = @()
            if ($BrandPyPrefix.Count -gt 0) { $BrandInvokeArgs += $BrandPyPrefix }
            $BrandInvokeArgs += @($BrandTool, '--exe', $BrandTarget.Exe, '--ico', $BrandIco, '--version', $BrandVersion,
                '--product', $BrandProduct, '--company', $BrandCompany, '--copyright', $BrandCopyright,
                '--desc', $BrandTarget.Desc, '--role', $BrandTarget.Role)
            $BrandCode = -1
            try {
                & $BrandPy @BrandInvokeArgs
                $BrandCode = $LASTEXITCODE
            } catch {
                Write-Warning "[brand] 调用 pe_brand.py 异常: $($BrandTarget.Exe) : $_"
            }
            if ($BrandCode -eq 0) {
                $BrandOk++
            } else {
                [void]$BrandProblems.Add("$($BrandTarget.Exe)（pe_brand.py exit $BrandCode）")
                Write-Warning "[brand] 失败: $($BrandTarget.Exe) 的版本/图标注入未通过（pe_brand.py exit $BrandCode），该 exe 保持原样或已回滚；DEF-19 未清"
            }
        }
    } finally {
        if ($null -eq $BrandOldPyIo) { Remove-Item Env:PYTHONIOENCODING -ErrorAction SilentlyContinue } else { $env:PYTHONIOENCODING = $BrandOldPyIo }
        if ($null -eq $BrandOldPyUtf8) { Remove-Item Env:PYTHONUTF8 -ErrorAction SilentlyContinue } else { $env:PYTHONUTF8 = $BrandOldPyUtf8 }
    }
}
if ($BrandProblems.Count -gt 0) {
    Write-Warning "[brand] 结果: 未完成（$BrandOk/$($BrandTargets.Count) 个 exe 已写入并通过回读校验）; 待处理: $($BrandProblems -join '; ')"
} elseif ($BrandTargets.Count -gt 0) {
    Write-Host "[brand] 结果: OK（$BrandOk/$($BrandTargets.Count) 个 exe，version $BrandVersion；FileVersion/ProductVersion/图标/PE 均已回读校验）"
}
# <<< brand block end <<<
