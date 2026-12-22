# -*- coding: utf-8 -*-
# M5 weather-time materials: wet/puddle road, rain streak particles, cab windshield rain, night-aware city glow.
# Run (after make_materials.py; needs T_M_Road_D / T_M_Road_N / T_WaterNormal):
#   UnrealEditor-Cmd.exe Shanhai.uproject -run=pythonscript -script=make_weather_materials.py -unattended -nosplash -nopause
# Textures come from unreal/art_src/make_weather_textures.py (run that external Python script first).
import unreal, os

ROOT = r"C:/code/driver"
ART = ROOT + "/unreal/art_src"
DEST_TEX = "/Game/Shanhai/Textures"
DEST_MAT = "/Game/Shanhai/Materials"

at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary


def log(*a):
    unreal.log("SHANHAI_WMAT " + " ".join(str(x) for x in a))


# ----------------------------------------------------------------------------- texture import
def import_texture(filepath, name, normal=False, srgb=True):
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
    else:
        tex.set_editor_property('srgb', srgb)
    eal.save_loaded_asset(tex)
    return tex


# ----------------------------------------------------------------------------- expression helpers
def make_material(name, two_sided=False, unlit=False, translucent=False):
    full = DEST_MAT + "/" + name
    if eal.does_asset_exist(full):
        eal.delete_asset(full)
    mat = at.create_asset(name, DEST_MAT, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property('two_sided', two_sided)
    if unlit:
        mat.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    if translucent:
        mat.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
    return mat


def const(mat, value, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionConstant, x, y)
    e.set_editor_property('r', value)
    return e


def const2(mat, a, b, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionConstant2Vector, x, y)
    e.set_editor_property('r', a)
    e.set_editor_property('g', b)
    return e


def const3(mat, rgb, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionConstant3Vector, x, y)
    e.set_editor_property('constant', unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
    return e


def scalar(mat, name, value, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionScalarParameter, x, y)
    e.set_editor_property('parameter_name', name)
    e.set_editor_property('default_value', value)
    return e


def tex_coord(mat, x, y, u=1.0, v=1.0):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionTextureCoordinate, x, y)
    e.set_editor_property('u_tiling', u)
    e.set_editor_property('v_tiling', v)
    return e


def tex_sample(mat, tex, x, y, normal=False, uv=None):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionTextureSample, x, y)
    e.set_editor_property('texture', tex)
    e.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR)
    if uv is not None:
        mel.connect_material_expressions(uv, '', e, 'UVs')
    return e


def op2(mat, cls, a, b, x, y, a_pin='', b_pin=''):
    e = mel.create_material_expression(mat, cls, x, y)
    if a is not None:
        mel.connect_material_expressions(a, a_pin, e, 'A')
    if b is not None:
        mel.connect_material_expressions(b, b_pin, e, 'B')
    return e


def mul(mat, a, b, x, y, a_pin='', b_pin=''):
    return op2(mat, unreal.MaterialExpressionMultiply, a, b, x, y, a_pin, b_pin)


def add(mat, a, b, x, y, a_pin='', b_pin=''):
    return op2(mat, unreal.MaterialExpressionAdd, a, b, x, y, a_pin, b_pin)


def sub(mat, a, b, x, y, a_pin='', b_pin=''):
    return op2(mat, unreal.MaterialExpressionSubtract, a, b, x, y, a_pin, b_pin)


def saturate(mat, a, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionSaturate, x, y)
    mel.connect_material_expressions(a, '', e, '')
    return e


def absv(mat, a, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionAbs, x, y)
    mel.connect_material_expressions(a, '', e, '')
    return e


def lerp(mat, a, b, alpha, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionLinearInterpolate, x, y)
    mel.connect_material_expressions(a, '', e, 'A')
    mel.connect_material_expressions(b, '', e, 'B')
    if alpha is not None:
        mel.connect_material_expressions(alpha, '', e, 'Alpha')
    return e


def mask(mat, a, r, g, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionComponentMask, x, y)
    e.set_editor_property('r', r)
    e.set_editor_property('g', g)
    e.set_editor_property('b', False)
    e.set_editor_property('a', False)
    mel.connect_material_expressions(a, '', e, '')
    return e


def panner(mat, coord, sx, sy, x, y):
    e = mel.create_material_expression(mat, unreal.MaterialExpressionPanner, x, y)
    e.set_editor_property('speed_x', sx)
    e.set_editor_property('speed_y', sy)
    mel.connect_material_expressions(coord, '', e, 'Coordinate')
    return e


def finish(mat):
    try:
        mel.recompile_material(mat)
    except Exception as e:
        log("recompile skipped:", e)
    eal.save_loaded_asset(mat)


# ============================================================================= 1) M_RoadWeather
# Wet asphalt + shallow puddles. Same base asphalt maps as M_Road (so Wet=0 matches the dry road exactly),
# roughness drops with `Wet` and with a world-tiled puddle mask; puddles darken the base colour, blend in a
# ripple normal (T_WaterNormal) and raise specular so SSR / sky reflection reads as standing water.
def make_road_weather():
    name = "M_RoadWeather"
    mat = make_material(name, two_sided=False)
    road_d = unreal.load_asset(DEST_TEX + "/T_M_Road_D")
    road_n = unreal.load_asset(DEST_TEX + "/T_M_Road_N")
    ripple_n = unreal.load_asset(DEST_TEX + "/T_WaterNormal")
    puddle_t = import_texture(ART + "/puddle_mask.png", "T_PuddleMask")
    if not road_d or not road_n or not puddle_t:
        log("M_RoadWeather: missing source textures", bool(road_d), bool(road_n), bool(puddle_t))
        return
    uv = tex_coord(mat, -1900, -300)
    wet = scalar(mat, "Wet", 0.0, -1900, 900)

    rd = tex_sample(mat, road_d, -1500, -420, uv=uv)
    rn = tex_sample(mat, road_n, -1500, 220, normal=True, uv=uv)

    # puddle mask: road UV (Lat/6, S/6) scaled to a ~14 m tile
    muv = mul(mat, uv, const2(mat, 0.42, 0.42, -1700, -60), -1500, -70)
    msk = tex_sample(mat, puddle_t, -1250, -90, uv=muv)
    # pm = saturate((mask.R - 0.56) * 5.5); puddle = pm * Wet
    pm = saturate(mat, mul(mat, sub(mat, msk, const(mat, 0.56, -1050, -100), -930, -95, a_pin='R'), const(mat, 5.5, -1050, -30), -820, -80), -690, -80)
    puddle = mul(mat, pm, wet, -530, -40)

    # roughness: lerp(0.84, 0.20, Wet) -> lerp(., 0.045, puddle)
    rough_wet = lerp(mat, const(mat, 0.84, -1050, 120), const(mat, 0.20, -1050, 190), wet, -760, 140)
    rough = lerp(mat, rough_wet, const(mat, 0.045, -520, 200), puddle, -380, 150)

    # base colour: asphaltRGB * 0.82 * lerp(1.0, 0.62, Wet) * lerp(1, 0.52, puddle)
    tint_wet = lerp(mat, const(mat, 1.0, -1050, 330), const(mat, 0.62, -1050, 400), wet, -760, 350)
    tint = lerp(mat, tint_wet, const(mat, 0.52, -520, 420), puddle, -380, 360)
    tint82 = mul(mat, tint, const(mat, 0.82, -520, 500), -200, 390)
    base = mul(mat, rd, tint82, -40, 380, a_pin='RGB')

    # normal: asphalt normal blended to animated ripple in puddles
    ruv = mul(mat, uv, const2(mat, 3.0, 3.0, -1700, 600), -1500, 590)
    rpan = panner(mat, ruv, 0.030, 0.016, -1320, 590)
    rip = tex_sample(mat, ripple_n, -1080, 560, normal=True, uv=rpan)
    rip_a = mul(mat, puddle, const(mat, 0.82, -900, 760), -700, 690)
    normal = lerp(mat, rn, rip, rip_a, -300, 600)

    # specular: 0.5 -> 0.9 in puddles
    spec = lerp(mat, const(mat, 0.5, -700, 900), const(mat, 0.92, -520, 960), puddle, -360, 880)

    mel.connect_material_property(base, '', unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(normal, '', unreal.MaterialProperty.MP_NORMAL)
    mel.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(spec, '', unreal.MaterialProperty.MP_SPECULAR)
    mel.connect_material_property(const(mat, 0.0, -360, 1000), '', unreal.MaterialProperty.MP_METALLIC)
    finish(mat)
    log("MATERIAL", name)


# ============================================================================= 2) M_RainStreak
# Unlit translucent vertical streak for the camera-space rain particle quads (vertex colours unused; alpha from sprite).
def make_rain_streak():
    name = "M_RainStreak"
    mat = make_material(name, two_sided=True, unlit=True, translucent=True)
    t = import_texture(ART + "/rain_streak.png", "T_RainStreak")
    if not t:
        return
    ts = tex_sample(mat, t, -700, 0)
    opacity = scalar(mat, "Opacity", 0.55, -700, 320)
    bright = scalar(mat, "Brightness", 1.0, -700, 520)
    op = mul(mat, ts, opacity, -380, 120, a_pin='A')
    em = mul(mat, ts, bright, -380, -80, a_pin='RGB')
    tint = const3(mat, (0.86, 0.91, 1.0), -700, 700)
    em2 = mul(mat, em, tint, -160, -60)
    mel.connect_material_property(em2, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(op, '', unreal.MaterialProperty.MP_OPACITY)
    finish(mat)
    log("MATERIAL", name)


# ============================================================================= 3) M_WindshieldRain
# First-person cab glass layer: flowing droplets/rivulets (T_WindshieldRain) with a wiper-cleared strip.
# Wiper cleared test = a capsule/box around the blade ray in UV space:
#   dx = (u - 0.44) * 3.03, dy = 1 - v      (pivot at truck X=-12 / glass bottom; 66 cm glass height)
#   t = dx*DirX + dy*DirY  (along the blade), s = -dx*DirY + dy*DirX (across the blade)
#   cleared = saturate(1 - |s|*15) * saturate((t-0.06)*25) * saturate((0.98-t)*20) * WiperCleared
# DirX/DirY = sin/cos of the wiper angle, written every frame from C++.
def make_windshield_rain():
    name = "M_WindshieldRain"
    mat = make_material(name, two_sided=True, unlit=True, translucent=True)
    t = import_texture(ART + "/windshield_rain.png", "T_WindshieldRain")
    if not t:
        return
    uv = tex_coord(mat, -2100, -300)
    opacity = scalar(mat, "Opacity", 1.6, -2100, 1000)
    bright = scalar(mat, "Brightness", 0.85, -2100, 1120)
    dirx = scalar(mat, "WiperDirX", 0.0, -2100, 1240)
    diry = scalar(mat, "WiperDirY", 1.0, -2100, 1360)
    wclear = scalar(mat, "WiperCleared", 0.0, -2100, 1480)

    # flowing rain sample (tile twice across, 1.35 down; slow downward pan)
    fuv = mul(mat, uv, const2(mat, 2.0, 1.35, -1800, 0), -1600, -20)
    pan = panner(mat, fuv, 0.006, 0.050, -1420, -20)
    rain = tex_sample(mat, t, -1180, -40, uv=pan)

    # dx, dy in blade space
    u = mask(mat, uv, True, False, -1800, 220)
    v = mask(mat, uv, False, True, -1800, 340)
    dx = mul(mat, sub(mat, u, const(mat, 0.44, -1600, 250), -1440, 240), const(mat, 3.03, -1600, 320), -1280, 250)
    dy = sub(mat, const(mat, 1.0, -1600, 430), v, -1420, 400)

    t_along = add(mat, mul(mat, dx, dirx, -1050, 250), mul(mat, dy, diry, -1050, 380), -860, 310)
    s_cross = add(mat, mul(mat, dx, mul(mat, diry, const(mat, -1.0, -1230, 560), -1100, 560), -940, 520),
                  mul(mat, dy, dirx, -1050, 640), -820, 560)
    abs_s = absv(mat, s_cross, -660, 560)
    clear_s = saturate(mat, sub(mat, const(mat, 1.0, -500, 520), mul(mat, abs_s, const(mat, 15.0, -660, 650), -480, 620), -340, 540), -200, 540)
    clear_t1 = saturate(mat, mul(mat, sub(mat, t_along, const(mat, 0.06, -660, 760), -500, 750), const(mat, 25.0, -660, 830), -340, 750), -200, 760)
    clear_t2 = saturate(mat, mul(mat, sub(mat, const(mat, 0.98, -660, 940), t_along, -500, 900), const(mat, 20.0, -660, 1010), -340, 900), -200, 900)
    cleared = mul(mat, mul(mat, clear_s, clear_t1, -40, 680), mul(mat, clear_t2, wclear, -40, 930), 130, 760)
    keep = sub(mat, const(mat, 1.0, 250, 680), mul(mat, cleared, const(mat, 0.95, 130, 930), 300, 800), 470, 720)

    alpha = mul(mat, mul(mat, rain, opacity, -420, 80, a_pin='A'), keep, 650, 100)
    em = mul(mat, mul(mat, rain, bright, -420, -80, a_pin='RGB'), const3(mat, (0.88, 0.93, 1.0), -700, -220), -160, -90)
    mel.connect_material_property(em, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.connect_material_property(alpha, '', unreal.MaterialProperty.MP_OPACITY)
    finish(mat)
    log("MATERIAL", name)


# ============================================================================= 4) M_CityGlowWeather
# M_CityGlow with a scalar `Glow` multiplier so the weather director can dim window/neon/lamp glow in daylight
# and push it up at night / in rain & fog.
def make_city_glow_weather():
    name = "M_CityGlowWeather"
    mat = make_material(name, two_sided=True, unlit=True)
    vc = mel.create_material_expression(mat, unreal.MaterialExpressionVertexColor, -420, 0)
    glow = scalar(mat, "Glow", 1.18, -420, 220)
    m = mul(mat, vc, glow, -160, 60, a_pin='RGB')
    mel.connect_material_property(m, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    finish(mat)
    log("MATERIAL", name)


make_road_weather()
make_rain_streak()
make_windshield_rain()
make_city_glow_weather()
log("ALL WEATHER MATERIALS DONE")
