# fetch_cc0.ps1 — download the CC0 source textures used by the Fengqiao wheelhouse kit.
# Sources: Poly Haven (CC0 1.0 Universal) and ambientCG (CC0 1.0 Universal).
# Usage (from repo root):   pwsh tools/blender/ship-interior/fetch_cc0.ps1
# Files land in tools/blender/ship-interior/textures/ph and .../textures/acg ; then run process_cc0.py.
$ProgressPreference = 'SilentlyContinue'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$tex = Join-Path $here 'textures'
$phDir = Join-Path $tex 'ph'
$acgDir = Join-Path $tex 'acg'
New-Item -ItemType Directory -Force -Path $phDir, $acgDir | Out-Null

# ---- Poly Haven (CC0) : 1K JPG diffuse / roughness / GL normal maps -----------------
$phIds = @('dark_wood', 'rosewood_veneer1', 'teak_veneer', 'wood_floor_deck', 'brown_leather', 'rough_linen', 'quatrefoil_jacquard_fabric')
$phMaps = @{ 'Diffuse' = 'diff'; 'Rough' = 'rough'; 'nor_gl' = 'nor_gl' }
foreach ($id in $phIds) {
    $meta = Invoke-RestMethod -Uri "https://api.polyhaven.com/files/$id" -TimeoutSec 40
    foreach ($m in $phMaps.Keys) {
        $node = $meta.$m.'1k'.jpg
        if ($node -and $node.url) {
            $dest = Join-Path $phDir ($id + '_' + $phMaps[$m] + '_1k.jpg')
            if (-not (Test-Path $dest)) { Invoke-WebRequest -Uri $node.url -OutFile $dest -TimeoutSec 90 }
        }
    }
}

# ---- ambientCG (CC0) : 1K-JPG metal materials (recoloured to brass by process_cc0.py) ----
foreach ($id in @('Metal009', 'Metal001')) {
    $dir = Join-Path $acgDir $id
    $zip = Join-Path $acgDir ($id + '_1K-JPG.zip')
    if (-not (Test-Path $zip)) { Invoke-WebRequest -Uri "https://ambientcg.com/get?file=${id}_1K-JPG.zip" -OutFile $zip -TimeoutSec 120 }
    if (-not (Test-Path $dir)) { Expand-Archive -Path $zip -DestinationPath $dir -Force }
}
Write-Host 'CC0 sources downloaded. Next: python gen_textures.py ; python process_cc0.py'
