# Post-import fixes:
#  - Disable Nanite on imported hero meshes (their glTF material instances have no Nanite usage flag; avoids
#    default-material fallback and keeps older GPUs happy).
#  - Mark vegetation materials as used with instanced static meshes (HISM forests/grass).
import unreal

def log(*a):
    unreal.log("SHANHAI_FIX " + " ".join(str(x) for x in a))

ar = unreal.AssetRegistryHelpers.get_asset_registry()
eal = unreal.EditorAssetLibrary
assets = ar.get_assets_by_path('/Game/Shanhai', recursive=True)
log("total assets", len(assets))

mesh_count = 0
mat_parents = set()
for a in assets:
    cls = str(a.asset_class_path.asset_name)
    pkg = str(a.package_name)
    if cls == 'StaticMesh':
        sm = unreal.load_asset(pkg)
        if not sm:
            continue
        try:
            ns = sm.get_editor_property('nanite_settings')
            if ns.enabled:
                ns.enabled = False
                sm.set_editor_property('nanite_settings', ns)
                eal.save_loaded_asset(sm)
                mesh_count += 1
        except Exception as e:
            log("nanite fix err", pkg, e)
    elif cls == 'MaterialInstanceConstant':
        try:
            mi = unreal.load_asset(pkg)
            parent = mi.get_editor_property('parent') if mi else None
            if parent:
                mat_parents.add(parent.get_path_name())
        except Exception as e:
            pass

log("disabled nanite on", mesh_count, "meshes; unique material parents:", len(mat_parents))
fixed = 0
for path in sorted(mat_parents):
    mat = unreal.load_asset(path)
    if not mat:
        continue
    try:
        changed = False
        for prop in ['used_with_instanced_static_meshes', 'used_with_nanite']:
            try:
                if not mat.get_editor_property(prop):
                    mat.set_editor_property(prop, True)
                    changed = True
            except Exception:
                pass
        if changed:
            eal.save_loaded_asset(mat)
            fixed += 1
    except Exception as e:
        log("mat fix err", path, e)
log("updated usage flags on", fixed, "parent materials")
log("DONE")
