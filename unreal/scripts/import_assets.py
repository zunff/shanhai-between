# Import Blender GLB hero assets into UE 5.9 as StaticMeshes + Materials + Textures.
# Run: UnrealEditor-Cmd.exe Shanhai.uproject -run=pythonscript -script=import_assets.py -unattended -nosplash -nopause
import unreal, os, json, time

ROOT = r"C:/code/driver"
MODELS = ROOT + "/public/models"
DEST = "/Game/Shanhai"
INL_PATH = ROOT + "/unreal/Source/Shanhai/ShanhaiAssets.generated.inl"
MANIFEST_OUT = ROOT + "/unreal/scripts/imported_assets.json"

def log(*a):
    unreal.log("SHANHAI_IMP " + " ".join(str(x) for x in a))

# key -> source glb (relative to public/models)
ITEMS = [
    ("truck/tractor", "truck/tractor.glb"),
    # M5 P1: realistic domestic tractor (Shacman X6000 4x2, CC BY 4.0, SHANHAI livery, 4 WHEEL_ nodes; merged 8-mesh
    # variant: body + 2 decals + badge + 4 wheels -> 12 visible components instead of 101).
    # truck/tractor above stays as the fallback when this group is not imported.
    ("truck/tractor_shacman", "truck/m5/shacman_tractor.glb"),
    ("truck/trailer", "truck/trailer.glb"),
    # M5: three distinguishable Plan B trailers (box / reefer / flatbed, kingpin-root contract identical to truck/trailer).
    # truck/trailer above stays as the legacy fallback for old Content / old saves.
    ("truck/trailer_box", "truck/m5/trailer_box.glb"),
    ("truck/trailer_reefer", "truck/m5/trailer_reefer.glb"),
    ("truck/trailer_flatbed", "truck/m5/trailer_flatbed.glb"),
    ("truck/cab_interior", "truck/cab_interior.glb"),
    ("ship/boat", "ship/boat.glb"),
    ("ship/wheelhouse", "ship/wheelhouse.glb"),
    ("ship/sampan", "sampan.glb"),
]
for name in ["pine", "fir", "maple", "ginkgo", "camphor", "willow", "bamboo", "shrub", "grass", "reeds", "flowers", "rock"]:
    p = MODELS + "/vegetation/" + name + ".glb"
    if os.path.exists(p):
        ITEMS.append(("veg/" + name, "vegetation/" + name + ".glb"))

# Additional optional groups (architecture / bridges / logistics) - auto-discovered
EXTRA_GLOBS = [
    ("arch_kit", "architecture/kit"),
    ("arch_ex", "architecture/examples"),
    ("bridge_kit", "bridges/kit"),
    ("bridge", "bridges"),
    ("log_kit", "logistics/kit"),
    ("logi", "logistics"),
    ("veh", "vehicles"),
    ("bld", "city_assets"),   # M3.2 buildings: real CC0 PBR mint.gg architecture for the 山海城 district
    ("ppl", "people"),        # M3.2 street life: real CC0 PBR mint.gg pedestrians / family / shop staff (single-file GLBs)
    ("prop", "props"),        # M3.2 street life: Poly Haven CC0 photoscanned props (gltf -> GLB, textures embedded)
    ("scan", "scanned"),      # M3.2 old street: Quixel Megascans scanned street houses assembled in Blender (S1/S2/S3)
    ("landmark", "landmarks"), # M4 landmarks: public/models/landmarks/<city>/<slug>.glb -> key "landmark/<city>/<slug>" (recursive)
]
for prefix, sub in EXTRA_GLOBS:
    d = MODELS + "/" + sub
    if os.path.isdir(d):
        if prefix == "landmark":
            # M4: landmarks live in per-city sub-folders (chongqing/ xian/ chengdu/), key keeps "<city>/<slug>"
            for root, _dirs, files in os.walk(d):
                for f in sorted(files):
                    if f.lower().endswith(".glb"):
                        rel = os.path.relpath(os.path.join(root, f), d).replace("\\", "/")
                        key = prefix + "/" + rel[:-4]
                        ITEMS.append((key, sub + "/" + rel))
            continue
        for f in sorted(os.listdir(d)):
            if f.lower().endswith(".glb"):
                key = prefix + "/" + f[:-4]
                ITEMS.append((key, sub + "/" + f))

at = unreal.AssetToolsHelpers.get_asset_tools()
ar = unreal.AssetRegistryHelpers.get_asset_registry()

def sanitize(name):
    out = []
    for ch in name:
        if ch.isalnum() or ch == '_':
            out.append(ch)
        else:
            out.append('_')
    s = ''.join(out)
    if not s or s[0].isdigit():
        s = "A_" + s
    return s

only = os.environ.get("SHANHAI_IMPORT_ONLY", "")
if only:
    wanted = set(only.split(","))
    ITEMS = [it for it in ITEMS if it[0] in wanted or any(it[0].startswith(w) for w in wanted)]

glb_meshes = {}
t_start = time.time()
for key, rel in ITEMS:
    src = os.path.join(MODELS, rel.replace("/", os.sep))
    if not os.path.exists(src):
        log("MISSING", key, src)
        continue
    parts = key.split("/")
    cat = sanitize(parts[0])
    name = sanitize(parts[-1] if len(parts) == 1 else "_".join(parts[1:]))
    dest_path = DEST + "/" + cat + "/" + name
    t0 = time.time()
    task = unreal.AssetImportTask()
    task.set_editor_property('filename', src)
    task.set_editor_property('destination_path', dest_path)
    task.set_editor_property('destination_name', name)
    task.set_editor_property('automated', True)
    task.set_editor_property('replace_existing', True)
    task.set_editor_property('replace_existing_settings', True)
    task.set_editor_property('save', True)
    try:
        at.import_asset_tasks([task])
    except Exception as e:
        log("IMPORT EXC", key, e)
        continue
    assets = ar.get_assets_by_path(dest_path, recursive=True)
    meshes = []
    for a in assets:
        if str(a.asset_class_path.asset_name) == 'StaticMesh':
            pkg = str(a.package_name)
            obj = str(a.asset_name)
            meshes.append(pkg + "." + obj)
    meshes.sort()
    glb_meshes[key] = meshes
    log("IMPORTED %-28s meshes=%d assets=%d  %.1fs" % (key, len(meshes), len(assets), time.time() - t0))

# merge with the existing manifest so partial runs (SHANHAI_IMPORT_ONLY=...) keep every other group's entries.
# Full runs overwrite the groups they re-import; untouched groups survive either way.
merged = {}
try:
    if os.path.exists(MANIFEST_OUT):
        with open(MANIFEST_OUT, 'r', encoding='utf-8') as f:
            merged = json.load(f)
except Exception as e:
    log("existing manifest unreadable (starting fresh)", e)
    merged = {}
kept = len(merged)
for key, meshes in glb_meshes.items():
    if meshes:
        merged[key] = meshes
    else:
        log("WARN no meshes imported for", key, "- keeping previous manifest entry if any")

# write manifest json
try:
    with open(MANIFEST_OUT, 'w', encoding='utf-8') as f:
        json.dump(merged, f, indent=1, ensure_ascii=False)
except Exception as e:
    log("manifest write failed", e)

# write generated include (always from the merged manifest: old groups + this run's groups)
try:
    lines = []
    lines.append("// AUTO-GENERATED by unreal/scripts/import_assets.py — do not edit by hand.")
    lines.append("// Maps GLB group keys to imported StaticMesh object paths.")
    lines.append("struct FShanhaiGlbMeshEntry { const TCHAR* Key; const TCHAR* Mesh; };")
    lines.append("static const FShanhaiGlbMeshEntry GShanhaiGlbMeshes[] = {")
    for key in sorted(merged.keys()):
        for m in merged[key]:
            lines.append('\t{ TEXT("%s"), TEXT("%s") },' % (key, m))
    lines.append("};")
    with open(INL_PATH, 'w', encoding='utf-8', newline='') as f:
        f.write("\r\n".join(lines) + "\r\n")  # keep the committed CRLF line endings so partial imports produce a minimal diff
    log("wrote", INL_PATH, "entries", sum(len(v) for v in merged.values()), "groups", len(merged), "(kept", kept, "from prior manifest, imported", len(glb_meshes), "this run)")
except Exception as e:
    log("inl write failed", e)

log("ALL DONE in %.1fs imported_groups=%d merged_groups=%d" % (time.time() - t_start, len(glb_meshes), len(merged)))
