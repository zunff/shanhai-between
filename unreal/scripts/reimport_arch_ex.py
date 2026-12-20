# Re-import only the 7 architecture example GLBs (architecture-kit re-exported them with roof tiles).
# Keeps the existing generated manifest / inl untouched (paths and keys are unchanged).
# Run: UnrealEditor-Cmd.exe Shanhai.uproject -run=pythonscript -script=scripts/reimport_arch_ex.py -unattended -nosplash -nopause
import unreal, os, time

ROOT = "C:/code/driver"
SRC_DIR = ROOT + "/public/models/architecture/examples"
DEST = "/Game/Shanhai/arch_ex"

def log(*a):
    unreal.log("SHANHAI_REIMP " + " ".join(str(x) for x in a))

at = unreal.AssetToolsHelpers.get_asset_tools()
ar = unreal.AssetRegistryHelpers.get_asset_registry()
names = ['House_A', 'House_B', 'House_C', 'House_D', 'TeaHouse', 'Pagoda', 'DockGate']
for name in names:
    src = SRC_DIR + "/" + name + ".glb"
    dest_path = DEST + "/" + name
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
        meshes = [a for a in ar.get_assets_by_path(dest_path, recursive=True) if str(a.asset_class_path.asset_name) == 'StaticMesh']
        log("REIMPORTED %-10s meshes=%d  %.1fs" % (name, len(meshes), time.time() - t0))
    except Exception as e:
        log("FAILED", name, str(e)[:160])
log("DONE")
