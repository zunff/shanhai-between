# Rebuild ONLY the M_Water material (deep matte river-teal) without touching the other materials.
# Run: UnrealEditor-Cmd.exe Shanhai.uproject -run=pythonscript -script=rebuild_water_material.py -unattended -nosplash -nopause
# Rationale: the old M_Water (roughness 0.055 / specular 0.85 mirror) rendered as a white sheet at grazing angles under the
# golden-hour sky (M4 visual QA P0). make_materials.py::make_water() carries the same new constants for full rebuilds.
import unreal, os

ROOT = r"C:/code/driver"
ART = ROOT + "/unreal/art_src"
DEST_TEX = "/Game/Shanhai/Textures"
DEST_MAT = "/Game/Shanhai/Materials"

def log(*a):
    unreal.log("SHANHAI_MAT " + " ".join(str(x) for x in a))

at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

def const(mat, value, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, x, y)
    e.set_editor_property('r', value)
    return e

def const3(mat, rgb, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, x, y)
    e.set_editor_property('constant', unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    return e

def finish(mat):
    try:
        mel.recompile_material(mat)
    except Exception as e:
        pass  # no renderer in commandlet: shaders compile lazily when the game loads the material
    eal.save_loaded_asset(mat)

def main():
    name = "M_Water"
    full = DEST_MAT + "/" + name
    if eal.does_asset_exist(full):
        eal.delete_asset(full)
    mat = at.create_asset(name, DEST_MAT, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property('two_sided', False)
    norm_tex = unreal.load_asset(DEST_TEX + "/T_WaterNormal")
    if not norm_tex:
        log("T_WaterNormal missing - abort")
        return
    # animated ripple normal layers (two panners blended)
    tc = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -980, 0)
    tc.set_editor_property('u_tiling', 14.0)
    tc.set_editor_property('v_tiling', 14.0)
    pan = mel.create_material_expression(mat, unreal.MaterialExpressionPanner, -760, 0)
    pan.set_editor_property('speed_x', 0.028)
    pan.set_editor_property('speed_y', 0.017)
    mel.connect_material_expressions(tc, '', pan, 'Coordinate')
    ts = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -520, 0)
    ts.set_editor_property('texture', norm_tex)
    ts.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(pan, '', ts, 'UVs')
    tc2 = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, -980, 320)
    tc2.set_editor_property('u_tiling', 5.5)
    tc2.set_editor_property('v_tiling', 5.5)
    pan2 = mel.create_material_expression(mat, unreal.MaterialExpressionPanner, -760, 320)
    pan2.set_editor_property('speed_x', -0.013)
    pan2.set_editor_property('speed_y', 0.022)
    mel.connect_material_expressions(tc2, '', pan2, 'Coordinate')
    ts2 = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, -520, 320)
    ts2.set_editor_property('texture', norm_tex)
    ts2.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(pan2, '', ts2, 'UVs')
    lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -220, 140)
    mel.connect_material_expressions(ts, 'RGB', lerp, 'A')
    mel.connect_material_expressions(ts2, 'RGB', lerp, 'B')
    lerp.set_editor_property('const_alpha', 0.55)
    mel.connect_material_property(lerp, '', unreal.MaterialProperty.MP_NORMAL)
    # deep river-teal, broad soft sheen (see file header / make_materials.py)
    base = const3(mat, (0.012, 0.058, 0.072), -200, -160)
    mel.connect_material_property(base, '', unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(const(mat, 0.34, -200, -60), '', unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(const(mat, 0.0, -200, 20), '', unreal.MaterialProperty.MP_METALLIC)
    mel.connect_material_property(const(mat, 0.28, -200, -20), '', unreal.MaterialProperty.MP_SPECULAR)
    em = const3(mat, (0.010, 0.042, 0.056), -200, 80)
    mel.connect_material_property(em, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    finish(mat)
    log("REBUILT", name, "base=(0.012,0.058,0.072) rough=0.34 spec=0.28")

main()
