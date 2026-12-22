<#
.SYNOPSIS
  山海之间 · 打包产物品牌化校验（DEF-19 / 应用图标）— 只读，不改任何 exe。

.DESCRIPTION
  对一个或多个打包输出目录（...\Windows 或其上级目录）逐个 exe 校验：
   1) pe_brand.py --verify：VS_VERSION_INFO（FileVersion=0.10.0.0 / ProductVersion=0.10.0 / 产品名 / 公司 / 版权 /
       FileDescription / OriginalFilename / InternalName / VS_FIXEDFILEINFO）、RT_GROUP_ICON + RT_ICON 与
       unreal\art_src\app_icon\app.ico 逐字节一致、PE 头/节表与 .rsrc 正常（需 Python 3.8+；可用 -Python 或 DSH_PYTHON 指定）。
    2) .NET [System.Diagnostics.FileVersionInfo]::GetVersionInfo：Windows 自己的版本回读（与资源管理器「属性→详细信息」同源）。
    3) user32 ExtractIconExW / PrivateExtractIconsW：系统实际能取出的图标个数（应为 1）与 16/32/48/64/256 px 图标；
       抽出的图标存为 PNG，可直接用图片查看器确认是「山海之间」新图标（不是 UE 默认图标）。
  任一项不符 → 退出码 1。校验结果不修改任何目标文件（只写 -ExtractDir 下的 PNG）。

.EXAMPLE
  .\tools\win\verify_brand.ps1 -Out artifacts\package, artifacts\package_shipping
  .\tools\win\verify_brand.ps1 -Out "artifacts\package,artifacts\package_shipping" -ExtractDir artifacts\ue\brand-verify
  .\tools\win\verify_brand.ps1 -Out artifacts\ue\brandtest\work\dev -ExtractDir artifacts\ue\brandtest\extracted2
  .\tools\win\verify_brand.ps1 -Out artifacts\package -SkipPeBrand      # 只做 .NET + Shell 图标校验

.NOTES
  需要 Windows PowerShell 5.1+ 或 PowerShell 7。ExtractIconExW 来自 shell32.dll，PrivateExtractIconsW 来自 user32.dll。
#>
param(
    [Parameter(Mandatory = $true)][string[]]$Out,
    [string]$Version = '0.10.0',
    [string]$Product = '山海之间 / Shanhai Between',
    [string]$Company = 'Shanhai Workshop',
    [string]$Copyright = '© 2026 Shanhai Workshop',
    [string]$InternalName = 'Shanhai',
    [string]$ExtractDir = '',
    [string]$Python = '',
    [switch]$SkipPeBrand
)

$ErrorActionPreference = 'Stop'
# -Out accepts a PowerShell array (-Out a, b) or a single comma/semicolon separated string (-Out "a,b" from cmd / -File).
$OutList = New-Object System.Collections.ArrayList
foreach ($o in $Out) {
    foreach ($part in @($o -split '[,;]')) {
        $p = $part.Trim()
        if ($p) { [void]$OutList.Add($p) }
    }
}
if ($OutList.Count -eq 0) { throw '未提供有效的 -Out 输出目录' }
Add-Type -AssemblyName System.Drawing
if (-not ('BrandVerifyNative' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class BrandVerifyNative {
    [DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    public static extern uint PrivateExtractIconsW(string lpszFile, int nIconIndex, int cxIcon, int cyIcon, IntPtr[] phicon, uint[] piconid, uint nIcons, uint flags);
    [DllImport("shell32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    public static extern uint ExtractIconExW(string lpszFile, int nIconIndex, IntPtr[] phiconLarge, IntPtr[] phiconSmall, uint nIcons);
    [DllImport("user32.dll", SetLastError = true)]
    public static extern bool DestroyIcon(IntPtr hIcon);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    public static extern IntPtr LoadLibraryExW(string lpLibFileName, IntPtr hFile, uint dwFlags);
    [DllImport("kernel32.dll", SetLastError = true)]
    public static extern bool FreeLibrary(IntPtr hModule);
    public static bool CanMapAsDatafile(string path) {
        IntPtr h = LoadLibraryExW(path, IntPtr.Zero, 0x2 | 0x20);
        if (h == IntPtr.Zero) return false;
        FreeLibrary(h);
        return true;
    }
}
'@
}

$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$DescLauncher = '山海之间 · 启动器'
$DescGame = '山海之间 · 中国公路模拟'
$Tool = Join-Path $PSScriptRoot 'pe_brand.py'
$Ico = Join-Path $RepoRoot 'unreal\art_src\app_icon\app.ico'
$IconDir = Join-Path $RepoRoot 'unreal\art_src\app_icon'
if (-not $ExtractDir) { $ExtractDir = Join-Path $RepoRoot 'artifacts\ue\brand-verify' }
$ExtractDir = [System.IO.Path]::GetFullPath($ExtractDir)

# Expected .NET version fields from -Version (1–4 numeric parts; padded to 4 for FileVersion).
$verParts = @($Version.Split('.') | ForEach-Object { [int]$_ })
while ($verParts.Count -lt 4) { $verParts += 0 }
$ExpFileVersion = ($verParts -join '.')

$failures = New-Object System.Collections.ArrayList
$checked = 0
$pythonCmd = $null
$pythonPrefix = @()

function Add-Failure([string]$msg) {
    [void]$failures.Add($msg)
    Write-Output "[verify] FAIL: $msg"
}

if ($SkipPeBrand) {
    Write-Output '[verify] 已指定 -SkipPeBrand：跳过 pe_brand.py 逐字节资源校验，仅做 .NET 版本信息 + Shell 图标校验。'
} else {
    if (-not (Test-Path -LiteralPath $Tool)) { Add-Failure "缺少工具 $Tool" }
    if (-not (Test-Path -LiteralPath $Ico)) { Add-Failure "缺少图标 $Ico（可先运行 unreal\art_src\make_app_icon.py 生成）" }
    # Python 3.8+：-Python > DSH_PYTHON > DSH_HOME/自带运行时 > USERPROFILE/.dsh > PATH
    $candidates = New-Object System.Collections.ArrayList
    if ($Python) { [void]$candidates.Add(@($Python)) }
    elseif ($env:DSH_PYTHON) { [void]$candidates.Add(@($env:DSH_PYTHON)) }
    if ($env:DSH_HOME) { [void]$candidates.Add(@((Join-Path $env:DSH_HOME 'dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'))) }
    if ($env:USERPROFILE) { [void]$candidates.Add(@((Join-Path $env:USERPROFILE '.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'))) }
    foreach ($n in @('python', 'python3')) {
        $c = Get-Command $n -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($c) { [void]$candidates.Add(@($c.Source)) }
    }
    $c = Get-Command 'py' -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($c) { [void]$candidates.Add(@($c.Source, '-3')) }
    foreach ($cand in $candidates) {
        $exe0 = [string]$cand[0]
        if (-not $exe0) { continue }
        if (($exe0 -match '[\\/]') -and -not (Test-Path -LiteralPath $exe0)) { continue }
        $rest = @()
        if ($cand.Count -gt 1) { $rest = @($cand[1..($cand.Count - 1)]) }
        try {
            & $exe0 @rest -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>&1 | Out-Null
            if ($LASTEXITCODE -eq 0) { $pythonCmd = $exe0; $pythonPrefix = $rest; break }
        } catch { }
    }
    if (-not $pythonCmd) { Add-Failure '未找到 Python 3.8+（可用 -Python 或 DSH_PYTHON 指定；或 -SkipPeBrand 跳过逐字节校验）' }
}

$extractRootAbs = $ExtractDir
$oldIo = $null
$pyIoChanged = $false
if (-not $SkipPeBrand -and $pythonCmd) {
    $oldIo = $env:PYTHONIOENCODING
    try {
        $enc = 'utf-8'
        try { if ([Console]::OutputEncoding -and [Console]::OutputEncoding.WebName) { $enc = [Console]::OutputEncoding.WebName } } catch { }
        $env:PYTHONIOENCODING = "${enc}:replace"
        $pyIoChanged = $true
    } catch { }
}

foreach ($outSpec in $OutList) {
    Write-Output "[verify] ==== $outSpec ===="
    $full = $null
    try { $full = (Resolve-Path -LiteralPath $outSpec).Path } catch { Add-Failure "输出目录不存在: $outSpec"; continue }
    $win = $null
    if (Test-Path -LiteralPath (Join-Path $full 'Windows\Shanhai.exe')) { $win = Join-Path $full 'Windows' }
    elseif (Test-Path -LiteralPath (Join-Path $full 'Shanhai.exe')) { $win = $full }
    else { Add-Failure "$outSpec 下找不到 Windows\Shanhai.exe（也不是 Windows 目录本身）"; continue }
    if ((Split-Path -Leaf $win) -ieq 'Windows') { $outTag = Split-Path -Leaf (Split-Path -Parent $win) } else { $outTag = Split-Path -Leaf $win }
    if (-not $outTag) { $outTag = 'out' }
    $tagDir = Join-Path $ExtractDir $outTag
    if (-not $SkipPeBrand -and $pythonCmd) { New-Item -ItemType Directory -Force -Path $tagDir | Out-Null }

    $targets = New-Object System.Collections.ArrayList
    $rootExe = Join-Path $win 'Shanhai.exe'
    if (Test-Path -LiteralPath $rootExe) {
        [void]$targets.Add(@{ Exe = $rootExe; Role = 'launcher'; Desc = $DescLauncher; Tag = 'launcher_Shanhai' })
    } else {
        Add-Failure "$outSpec 缺少 root 启动器 $rootExe"
    }
    $gameDir = Join-Path $win 'Shanhai\Binaries\Win64'
    $gameExes = @()
    if (Test-Path -LiteralPath $gameDir) {
        $gameExes = @(Get-ChildItem -LiteralPath $gameDir -Filter '*.exe' -File -ErrorAction SilentlyContinue | Sort-Object Name)
    }
    if ($gameExes.Count -eq 0) {
        Add-Failure "$outSpec 在 $gameDir 下找不到游戏体 *.exe"
    } else {
        foreach ($ge in $gameExes) {
            [void]$targets.Add(@{ Exe = $ge.FullName; Role = 'game'; Desc = $DescGame; Tag = ('game_' + $ge.BaseName) })
        }
    }

    foreach ($t in $targets) {
        $checked++
        $name = Split-Path -Leaf $t.Exe
        $before = $failures.Count
        Write-Output "[verify] -- $($t.Role): $($t.Exe)"
        # 1) pe_brand.py --verify (byte-exact version strings + icon bytes + PE checks)
        if (-not $SkipPeBrand -and $pythonCmd) {
            $vArgs = @()
            $vArgs += $pythonPrefix
            $vArgs += @($Tool, '--verify', '--quiet', '--exe', $t.Exe, '--ico', $Ico, '--version', $Version,
                '--product', $Product, '--company', $Company, '--copyright', $Copyright, '--internal-name', $InternalName,
                '--desc', $t.Desc, '--role', $t.Role)
            & $pythonCmd @vArgs
            if ($LASTEXITCODE -ne 0) { Add-Failure "$name : pe_brand.py --verify 未通过（exit $LASTEXITCODE）" }
            else { Write-Output "[verify]    pe_brand.py --verify: PASS（版本字符串/图标资源逐字节/PE 结构）" }
        }
        # 2) .NET FileVersionInfo (same source as Explorer file properties)
        try {
            $v = [System.Diagnostics.FileVersionInfo]::GetVersionInfo($t.Exe)
            $exp = @(
                @('FileVersion', $ExpFileVersion, $v.FileVersion),
                @('ProductVersion', $Version, $v.ProductVersion),
                @('ProductName', $Product, $v.ProductName),
                @('CompanyName', $Company, $v.CompanyName),
                @('LegalCopyright', $Copyright, $v.LegalCopyright),
                @('FileDescription', $t.Desc, $v.FileDescription),
                @('OriginalFilename', $name, $v.OriginalFilename),
                @('InternalName', $InternalName, $v.InternalName)
            )
            $mismatch = @()
            foreach ($row in $exp) { if ([string]$row[2] -ne [string]$row[1]) { $mismatch += ('{0}: 期望 "{1}" 实际 "{2}"' -f $row[0], $row[1], $row[2]) } }
            if ($v.FileMajorPart -ne $verParts[0] -or $v.FileMinorPart -ne $verParts[1] -or $v.FileBuildPart -ne $verParts[2] -or $v.FilePrivatePart -ne $verParts[3]) {
                $mismatch += ("FileXxxPart: 期望 {0}/{1}/{2}/{3} 实际 {4}/{5}/{6}/{7}" -f $verParts[0], $verParts[1], $verParts[2], $verParts[3], $v.FileMajorPart, $v.FileMinorPart, $v.FileBuildPart, $v.FilePrivatePart)
            }
            if ($mismatch.Count -gt 0) {
                Add-Failure "$name : .NET FileVersionInfo 不符 -> $($mismatch -join '; ')"
            } else {
                Write-Output "[verify]    .NET FileVersionInfo: FileVersion=$($v.FileVersion) ProductVersion=$($v.ProductVersion) ProductName='$($v.ProductName)' CompanyName='$($v.CompanyName)' Description='$($v.FileDescription)' Copyright='$($v.LegalCopyright)' OriginalFilename='$($v.OriginalFilename)' - OK"
            }
        } catch {
            Add-Failure "$name : GetVersionInfo 异常 -> $_"
        }
        # 3) Shell icons: count + actual extraction via PrivateExtractIconsW
        try {
            $datafileOk = [BrandVerifyNative]::CanMapAsDatafile($t.Exe)
            if (-not $datafileOk) { Add-Failure "$name : LoadLibraryEx(AS_DATAFILE) 失败（PE 无法被系统加载）" }
            $iconCount = [BrandVerifyNative]::ExtractIconExW($t.Exe, -1, $null, $null, 0)
            if ($iconCount -ne 1) { Add-Failure "$name : ExtractIconExW 图标组数量应为 1，实际 $iconCount" }
            $parts = @()
            foreach ($s in @(16, 32, 48, 64, 256)) {
                $hicon = New-Object IntPtr[] 1
                $iid = New-Object uint32[] 1
                $got = [BrandVerifyNative]::PrivateExtractIconsW($t.Exe, 0, $s, $s, $hicon, $iid, 1, 0)
                if ($got -lt 1 -or $hicon[0] -eq [IntPtr]::Zero) { Add-Failure "$name : PrivateExtractIconsW ${s}px 失败（err=$([System.Runtime.InteropServices.Marshal]::GetLastWin32Error())）"; continue }
                $icon = [System.Drawing.Icon]::FromHandle($hicon[0])
                $bmp = $icon.ToBitmap()
                if ($bmp.Width -ne $s -or $bmp.Height -ne $s) { Add-Failure "$name : 提取图标 ${s}px 实际尺寸 $($bmp.Width)x$($bmp.Height)" }
                if (-not $SkipPeBrand -and $pythonCmd) {
                    $pngPath = Join-Path $tagDir ("{0}_{1}.png" -f $t.Tag, $s)
                    $bmp.Save($pngPath, [System.Drawing.Imaging.ImageFormat]::Png)
                    $parts += "${s}px->$pngPath"
                } else {
                    $parts += "${s}px"
                }
                $bmp.Dispose(); $icon.Dispose()
                [void][BrandVerifyNative]::DestroyIcon($hicon[0])
            }
            if ($failures.Count -eq $before) {
                Write-Output "[verify]    Shell 图标: ExtractIconExW count=$iconCount; LoadLibraryEx(AS_DATAFILE)=OK; PrivateExtractIconsW 提取 $($parts -join ', ')"
            }
        } catch {
            Add-Failure "$name : 图标/加载校验异常 -> $_"
        }
        if ($failures.Count -eq $before) { Write-Output "[verify]    => $($t.Role) $name : PASS" }
    }
}

if ($pyIoChanged) {
    if ($null -eq $oldIo) { Remove-Item Env:PYTHONIOENCODING -ErrorAction SilentlyContinue } else { $env:PYTHONIOENCODING = $oldIo }
}

if ($failures.Count -gt 0) {
    Write-Output "[verify] 结果: FAIL（$checked 个 exe，$($failures.Count) 项失败）"
    $failures | ForEach-Object { Write-Output "  - $_" }
    exit 1
}
Write-Output "[verify] 结果: OK（$checked 个 exe 全部通过；版本 $Version；-ExtractDir $ExtractDir）"
exit 0
