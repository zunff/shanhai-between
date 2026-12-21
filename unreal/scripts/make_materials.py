# Create Unreal materials + import CC0 textures and generated signage / water normal maps.
# Run with UnrealEditor-Cmd.exe -run=pythonscript -script=make_materials.py
import unreal, os, math, struct, zlib, json

ROOT = r"C:/code/driver"
# The 9 CC0 texture sets actually used by the materials below are vendored (CC0 1.0) in assets/cc0_used/,
# so a fresh clone can rebuild all project materials without the external download cache.
EXT = ROOT + "/assets/cc0_used"
ART = ROOT + "/unreal/art_src"
DEST_TEX = "/Game/Shanhai/Textures"
DEST_MAT = "/Game/Shanhai/Materials"
os.makedirs(ART, exist_ok=True)

def log(*a):
    unreal.log("SHANHAI_MAT " + " ".join(str(x) for x in a))

at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

# ----------------------------------------------------------------------------- texture import
def import_texture(filepath, name, normal=False):
    task = unreal.AssetImportTask()
    task.set_editor_property('filename', filepath)
    task.set_editor_property('destination_path', DEST_TEX)
    task.set_editor_property('destination_name', name)
    task.set_editor_property('automated', True)
    task.set_editor_property('replace_existing', True)
    task.set_editor_property('save', False)
    at.import_asset_tasks([task])
    tex = unreal.load_asset(DEST_TEX + "/" + name)
    if not tex:
        log("TEXTURE IMPORT FAILED", name)
        return None
    if normal:
        tex.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP)
        tex.set_editor_property('srgb', False)
        tex.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP)
    else:
        tex.set_editor_property('srgb', True)
    eal.save_loaded_asset(tex)
    return tex

def tex_path(slug, suffix):
    d = os.path.join(EXT, slug).replace("\\", "/")
    if os.path.isdir(d):
        for f in os.listdir(d):
            if suffix in f.lower():
                return d + "/" + f
    # flat vendored subset (assets/cc0_used/<slug>_<suffix>.jpg)
    if os.path.isdir(EXT):
        for f in os.listdir(EXT):
            if f.startswith(slug + "_") and suffix in f.lower():
                return EXT.replace("\\", "/") + "/" + f
    return None

# ----------------------------------------------------------------------------- material helpers
def make_material(name, two_sided=False, unlit=False):
    full = DEST_MAT + "/" + name
    if eal.does_asset_exist(full):
        eal.delete_asset(full)
    mat = at.create_asset(name, DEST_MAT, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property('two_sided', two_sided)
    if unlit:
        mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    return mat

def const(mat, value, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, x, y)
    e.set_editor_property('r', value)
    return e

def const3(mat, rgb, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, x, y)
    e.set_editor_property('constant', unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    return e

def tex_sample(mat, tex, x, y, normal=False, unlit=False):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, x, y)
    e.set_editor_property('texture', tex)
    if normal:
        e.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    else:
        e.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    return e

def finish(mat):
    try:
        mel.recompile_material(mat)
    except Exception as e:
        pass  # no renderer in commandlet: shaders compile lazily when the game loads the material
    eal.save_loaded_asset(mat)

def pbr(name, slug=None, diff=None, nor=None, base=(1, 1, 1), rough=0.75, metal=0.0, two_sided=True, unlit=False, emissive=None):
    mat = make_material(name, two_sided, unlit)
    dt = import_texture(tex_path(slug, diff), "T_" + name + "_D") if slug and diff else None
    nt = import_texture(tex_path(slug, nor), "T_" + name + "_N", normal=True) if slug and nor else None
    if unlit:
        c = const3(mat, base, -300, 0)
        mel.connect_material_property(c, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        finish(mat)
        return mat
    if dt:
        ts = tex_sample(mat, dt, -420, -80)
        if tuple(base) != (1, 1, 1):
            mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -180, -80)
            cc = const3(mat, base, -420, 100)
            mel.connect_material_expressions(ts, 'RGB', mul, 'A')
            mel.connect_material_expressions(cc, '', mul, 'B')
            mel.connect_material_property(mul, '', unreal.MaterialProperty.MP_BASE_COLOR)
        else:
            mel.connect_material_property(ts, 'RGB', unreal.MaterialProperty.MP_BASE_COLOR)
    else:
        cc = const3(mat, base, -200, -80)
        mel.connect_material_property(cc, '', unreal.MaterialProperty.MP_BASE_COLOR)
    if nt:
        ns = tex_sample(mat, nt, -420, 160, normal=True)
        mel.connect_material_property(ns, 'RGB', unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(const(mat, rough, -200, 240), '', unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(const(mat, metal, -200, 320), '', unreal.MaterialProperty.MP_METALLIC)
    if emissive:
        ec = const3(mat, emissive, -200, 400)
        mel.connect_material_property(ec, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    finish(mat)
    log("MATERIAL", name)
    return mat

# ----------------------------------------------------------------------------- generated textures are produced by gen_art_assets.py (external Python + Pillow)
Image = ImageDraw = ImageFont = None

def font(path, size, index=0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception as e:
        log("font fail", path, e)
        return ImageFont.load_default()

def make_sign_coldchain():
    W, H = 2048, 288
    img = Image.new("RGB", (W, H), (11, 36, 60))
    d = ImageDraw.Draw(img)
    # subtle diagonal band
    d.polygon([(1320, 0), (1380, 0), (1180, H), (1120, H)], fill=(24, 62, 98))
    d.rectangle([0, 0, W, 8], fill=(255, 158, 78))
    d.rectangle([0, H - 8, W, H], fill=(255, 158, 78))
    f1 = font(r"C:/Windows/Fonts/msyhbd.ttc", 108)
    f2 = font(r"C:/Windows/Fonts/impact.ttf", 78)
    f3 = font(r"C:/Windows/Fonts/msyhbd.ttc", 44)
    f4 = font(r"C:/Windows/Fonts/arial.ttf", 26)
    # logo mark
    d.rectangle([48, 92, 124, 168], fill=(255, 158, 78))
    d.polygon([(86, 104), (116, 152), (56, 152)], fill=(11, 36, 60))
    d.text((150, 72), "山海物流", font=f1, fill=(248, 240, 226))
    d.text((636, 96), "SHANHAI", font=f2, fill=(248, 240, 226))
    d.text((950, 102), "LOGISTICS", font=font(r"C:/Windows/Fonts/impact.ttf", 50), fill=(255, 158, 78))
    d.text((1404, 78), "海港冷链仓", font=f1, fill=(248, 240, 226))
    d.text((1408, 194), "HARBOR COLD CHAIN HUB   ·   SH-0427", font=f4, fill=(197, 213, 226))
    img.save(os.path.join(ART, "sign_coldchain.png"))

def make_sign_yunling():
    W, H = 2048, 288
    img = Image.new("RGB", (W, H), (246, 243, 236))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=(19, 62, 102))
    d.rectangle([0, H - 12, W, H], fill=(255, 158, 78))
    f1 = font(r"C:/Windows/Fonts/msyhbd.ttc", 112)
    f2 = font(r"C:/Windows/Fonts/impact.ttf", 64)
    f3 = font(r"C:/Windows/Fonts/arialbd.ttf", 26)
    d.rectangle([48, 84, 132, 168], fill=(19, 62, 102))
    d.polygon([(90, 96), (124, 154), (56, 154)], fill=(255, 158, 78))
    d.text((158, 58), "云岭配送中心", font=f1, fill=(19, 62, 102))
    d.text((158, 194), "YUNLING DISTRIBUTION CENTER", font=f2, fill=(19, 62, 102))
    d.text((1210, 112), "山海物流", font=font(r"C:/Windows/Fonts/msyhbd.ttc", 88), fill=(255, 158, 78))
    d.text((1220, 212), "SHANHAI LOGISTICS  ·  YL-01", font=f3, fill=(80, 96, 112))
    img.save(os.path.join(ART, "sign_yunling.png"))

def make_water_normal():
    # tileable ripple normal map (DirectX: green down)
    N = 512
    height = [[0.0] * N for _ in range(N)]
    waves = [(3, 2, 0.55, 0.3), (5, -3, 0.35, 1.7), (9, 5, 0.20, 0.4), (-7, 11, 0.15, 2.2), (14, -9, 0.10, 0.9), (21, 17, 0.06, 1.1), (2, 8, 0.25, 2.7), (-11, -4, 0.12, 0.2)]
    for y in range(N):
        for x in range(N):
            u = x / N * 2 * math.pi
            v = y / N * 2 * math.pi
            h = 0.0
            for kx, ky, a, ph in waves:
                h += a * math.sin(kx * u + ky * v + ph)
            height[y][x] = h
    img = Image.new("RGB", (N, N))
    px = img.load()
    strength = 2.6
    for y in range(N):
        for x in range(N):
            hl = height[y][(x - 1) % N]; hr = height[y][(x + 1) % N]
            hd = height[(y + 1) % N][x]; hu = height[(y - 1) % N][x]
            dx = (hr - hl) * strength
            dy = (hd - hu) * strength   # DirectX: green increases downward (y grows downward)
            nx, ny, nz = -dx, -dy, 1.0
            l = math.sqrt(nx * nx + ny * ny + nz * nz)
            nx, ny, nz = nx / l, ny / l, nz / l
            px[x, y] = (int((nx * 0.5 + 0.5) * 255), int((ny * 0.5 + 0.5) * 255), int((nz * 0.5 + 0.5) * 255))
    img.save(os.path.join(ART, "water_normal.png"))

if Image is not None:
    make_sign_coldchain(); make_sign_yunling(); make_water_normal()

# ----------------------------------------------------------------------------- build materials
# ground / road
pbr("M_Grass", "leafy_grass", "diff", "nor_dx", base=(0.82, 0.86, 0.72), rough=0.92, two_sided=False)
pbr("M_Road", "asphalt_02", "diff", "nor_dx", base=(0.82, 0.82, 0.84), rough=0.84, two_sided=False)
pbr("M_Gravel", "gravel_floor_02", "diff", "nor_dx", base=(0.90, 0.86, 0.80), rough=0.93, two_sided=False)
pbr("M_RoadLine", base=(0.93, 0.88, 0.76), rough=0.62, two_sided=True)
pbr("M_Concrete", "gravel_floor_02", "diff", "nor_dx", base=(0.78, 0.78, 0.77), rough=0.90, two_sided=True)
# metal / boxes
pbr("M_Metal", "corrugated_iron_02", "diff", "nor_dx", base=(0.92, 0.94, 0.97), rough=0.55, metal=0.35, two_sided=True)
pbr("M_MetalBlue", base=(0.045, 0.16, 0.29), rough=0.42, metal=0.35, two_sided=True)
pbr("M_MetalOrange", base=(0.92, 0.30, 0.08), rough=0.45, metal=0.15, two_sided=True)
pbr("M_WallWhite", base=(0.80, 0.79, 0.75), rough=0.78, two_sided=True)
pbr("M_RoofDark", base=(0.11, 0.13, 0.16), rough=0.58, metal=0.25, two_sided=True)
pbr("M_MetalGrey", base=(0.42, 0.45, 0.48), rough=0.45, metal=0.65, two_sided=True)
# glow / markers
pbr("M_Gold", base=(1.0, 0.58, 0.20), unlit=True, two_sided=True)
pbr("M_SignColdchain", unlit=False, base=(1, 1, 1), rough=0.5, two_sided=True)  # replaced below with texture version

# rebuild signs as unlit textured materials
def make_unlit_tex_material(name, texfile, texname):
    tex = import_texture(texfile, texname, normal=False)
    full = DEST_MAT + "/" + name
    if eal.does_asset_exist(full):
        eal.delete_asset(full)
    mat = at.create_asset(name, DEST_MAT, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property('two_sided', True)
    mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    ts = tex_sample(mat, tex, -350, 0)
    # Unlit looks best if not over-brightened by tonemapper: scale colour gently.
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -120, 0)
    cc = const3(mat, (0.92, 0.92, 0.92), -350, 140)
    mel.connect_material_expressions(ts, 'RGB', mul, 'A')
    mel.connect_material_expressions(cc, '', mul, 'B')
    mel.connect_material_property(mul, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    finish(mat)
    log("MATERIAL", name)

make_unlit_tex_material("M_SignColdchain", ART + "/sign_coldchain.png", "T_SignColdchain")
make_unlit_tex_material("M_SignYunling", ART + "/sign_yunling.png", "T_SignYunling")

# canal surfaces (CC0 PBR)
pbr("M_QuayWall", "castle_wall_slates", "diff", "nor_dx", base=(1.0, 0.98, 0.94), rough=0.90, two_sided=True)
pbr("M_QuayWalk", "cobblestone_pavement", "diff", "nor_dx", base=(0.96, 0.95, 0.92), rough=0.86, two_sided=False)
pbr("M_Plaster", "worn_mossy_plasterwall", "diff", "nor_dx", base=(1.0, 1.0, 1.0), rough=0.88, two_sided=True)
pbr("M_RoofTile", "grey_roof_tiles", "diff", "nor_dx", base=(1.0, 1.0, 1.0), rough=0.80, two_sided=True)
pbr("M_WoodDeck", "brown_planks_03", "diff", "nor_dx", base=(0.95, 0.90, 0.82), rough=0.80, two_sided=True)
pbr("M_Field", "leafy_grass", "diff", "nor_dx", base=(0.66, 0.74, 0.55), rough=0.94, two_sided=False)

# ----------------------------------------------------------------------------- water material
def make_water():
    name = "M_Water"
    full = DEST_MAT + "/" + name
    if eal.does_asset_exist(full):
        eal.delete_asset(full)
    mat = at.create_asset(name, DEST_MAT, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property('two_sided', False)
    norm_tex = import_texture(ART + "/water_normal.png", "T_WaterNormal", normal=True)
    # coordinate + panner for animated ripples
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
    mel.connect_material_property(ts, 'RGB', unreal.MaterialProperty.MP_NORMAL)
    # second, slower ripple layer blended in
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
    # blend the two normals
    lerp = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, -220, 140)
    mel.connect_material_expressions(ts, 'RGB', lerp, 'A')
    mel.connect_material_expressions(ts2, 'RGB', lerp, 'B')
    lerp.set_editor_property('const_alpha', 0.55)
    mel.connect_material_property(lerp, '', unreal.MaterialProperty.MP_NORMAL)
    # Deep river-teal water with a BROAD, soft sheen (M4 P0 fix: the old roughness 0.055 / specular 0.85 mirror blew out to
    # a white sheet under the golden-hour sky at grazing angles). Roughness 0.34 + specular 0.28 keeps the sky reflection as
    # a faint warm sheen while the base colour / emissive read as dark jade-blue water from any distance.
    base = const3(mat, (0.012, 0.058, 0.072), -200, -160)
    mel.connect_material_property(base, '', unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(const(mat, 0.34, -200, -60), '', unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(const(mat, 0.0, -200, 20), '', unreal.MaterialProperty.MP_METALLIC)
    mel.connect_material_property(const(mat, 0.28, -200, -20), '', unreal.MaterialProperty.MP_SPECULAR)
    # gentle depth tint in emissive so the river still reads as water in the shaded foreground / at dusk
    em = const3(mat, (0.010, 0.042, 0.056), -200, 80)
    mel.connect_material_property(em, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    finish(mat)
    log("MATERIAL", name)

def make_mirror_screen():
    # Live rear-view mirror / e-mirror screen: unlit, samples the SceneCapture render target set by C++ MID.
    name = "M_MirrorScreen"
    full = DEST_MAT + "/" + name
    if eal.does_asset_exist(full):
        eal.delete_asset(full)
    mat = at.create_asset(name, DEST_MAT, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("two_sided", True)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    tex = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSampleParameter2D, -360, 0)
    tex.set_editor_property("parameter_name", "MirrorTex")
    try:
        white = unreal.load_asset("/Engine/EngineResources/WhiteSquareTexture")
        if white:
            tex.set_editor_property("texture", white)
    except Exception as e:
        log("mirror default tex", e)
    # unlit materials output EmissiveColor directly; lift the capture a little so shaded asphalt stays readable
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -120, 0)
    mel.connect_material_expressions(tex, "RGB", mul, "A")
    mel.connect_material_expressions(const3(mat, (1.35, 1.35, 1.35), -300, 180), "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    finish(mat)
    log("MATERIAL", name)

def make_vertex_paint():
    # Lit PBR material whose base colour comes from vertex colours (traffic cars, gantries, highway props).
    name = "M_VertexPaint"
    full = DEST_MAT + "/" + name
    if eal.does_asset_exist(full):
        eal.delete_asset(full)
    mat = at.create_asset(name, DEST_MAT, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("two_sided", True)
    vc = mel.create_material_expression(mat, unreal.MaterialExpressionVertexColor, -320, 0)
    mel.connect_material_property(vc, "RGB", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(const(mat, 0.42, -200, 140), "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(const(mat, 0.12, -200, 220), "", unreal.MaterialProperty.MP_METALLIC)
    finish(mat)
    log("MATERIAL", name)

def make_city_glow():
    # M2.3 山海城: unlit vertex-colour glow (lit windows, neon strips, lamps, traffic lights, tail lights, river reflections).
    name = "M_CityGlow"
    full = DEST_MAT + "/" + name
    if eal.does_asset_exist(full):
        eal.delete_asset(full)
    mat = at.create_asset(name, DEST_MAT, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("two_sided", True)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    vc = mel.create_material_expression(mat, unreal.MaterialExpressionVertexColor, -380, 0)
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -140, 0)
    mel.connect_material_expressions(vc, "RGB", mul, "A")
    mel.connect_material_expressions(const3(mat, (1.18, 1.18, 1.18), -360, 190), "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    finish(mat)
    log("MATERIAL", name)

def make_city_signs():
    # M2.3 山海城: unlit textured sign atlas (unreal/art_src/city_signs.png, generated by art_src/make_city_signs.py).
    name = "M_CitySigns"
    full = DEST_MAT + "/" + name
    if eal.does_asset_exist(full):
        eal.delete_asset(full)
    mat = at.create_asset(name, DEST_MAT, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("two_sided", True)
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    tex = import_texture(ART + "/city_signs.png", "T_CitySigns")
    if tex is None:
        log("city signs texture missing; M_CitySigns skipped")
        return None
    ts = tex_sample(mat, tex, -360, 0)
    mul = mel.create_material_expression(mat, unreal.MaterialExpressionMultiply, -120, 0)
    mel.connect_material_expressions(ts, "RGB", mul, "A")
    mel.connect_material_expressions(const3(mat, (1.0, 1.0, 1.0), -340, 190), "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    finish(mat)
    log("MATERIAL", name)
    return mat

make_mirror_screen()
make_vertex_paint()
make_city_glow()
make_city_signs()
make_water()
log("ALL MATERIALS DONE")
