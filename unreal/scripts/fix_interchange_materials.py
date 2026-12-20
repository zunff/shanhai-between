# Fresh-machine helper: the glTF Interchange pipeline parents every imported material instance to
# shared base materials under /InterchangeAssets/gltf/ (M_Default, M_ClearCoat, ...). Those base
# materials lack the "Used with instanced static meshes" usage flag, which makes HISM vegetation
# fall back to the default grey material during gameplay.
# This script enables that flag on the two engine base materials and saves them.
# Run once on a fresh UE 5.9 install (after opening/importing the project), with:
#   UnrealEditor-Cmd.exe Shanhai.uproject -run=pythonscript -script=scripts/fix_interchange_materials.py -unattended -nosplash -nopause
import unreal

def log(*a):
    unreal.log("SHANHAI_FIX_MAT " + " ".join(str(x) for x in a))

eal = unreal.EditorAssetLibrary
for path in ['/InterchangeAssets/gltf/M_Default', '/InterchangeAssets/gltf/M_ClearCoat']:
    mat = unreal.load_asset(path)
    if not mat:
        log("missing", path)
        continue
    try:
        if not mat.get_editor_property('used_with_instanced_static_meshes'):
            mat.set_editor_property('used_with_instanced_static_meshes', True)
            ok = eal.save_loaded_asset(mat)
            log("patched", path, "saved=", ok)
        else:
            log("already ok", path)
    except Exception as e:
        log("error", path, str(e)[:160])
log("DONE")
