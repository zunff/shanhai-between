# Generate signage + water normal map PNGs (run with a Python that has Pillow + numpy, not UE's bundled python).
import os, math
from PIL import Image, ImageDraw, ImageFont

ROOT = r"C:/code/driver"
ART = ROOT + "/unreal/art_src"
os.makedirs(ART, exist_ok=True)

def font(path, size, index=0):
    try:
        return ImageFont.truetype(path, size, index=index)
    except Exception as e:
        print("font fail", path, e)
        return ImageFont.load_default()

def make_sign_coldchain():
    W, H = 2048, 288
    img = Image.new("RGB", (W, H), (11, 36, 60))
    d = ImageDraw.Draw(img)
    d.polygon([(1320, 0), (1380, 0), (1180, H), (1120, H)], fill=(24, 62, 98))
    d.rectangle([0, 0, W, 8], fill=(255, 158, 78))
    d.rectangle([0, H - 8, W, H], fill=(255, 158, 78))
    f1 = font(r"C:/Windows/Fonts/msyhbd.ttc", 108)
    f2 = font(r"C:/Windows/Fonts/impact.ttf", 78)
    f4 = font(r"C:/Windows/Fonts/arial.ttf", 26)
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
    N = 512
    ys, xs = range(N), range(N)
    waves = [(3, 2, 0.55, 0.3), (5, -3, 0.35, 1.7), (9, 5, 0.20, 0.4), (-7, 11, 0.15, 2.2), (14, -9, 0.10, 0.9), (21, 17, 0.06, 1.1), (2, 8, 0.25, 2.7), (-11, -4, 0.12, 0.2)]
    height = [[0.0] * N for _ in ys]
    for y in ys:
        v = y / N * 2 * math.pi
        for x in xs:
            u = x / N * 2 * math.pi
            h = 0.0
            for kx, ky, a, ph in waves:
                h += a * math.sin(kx * u + ky * v + ph)
            height[y][x] = h
    img = Image.new("RGB", (N, N))
    px = img.load()
    strength = 2.6
    for y in ys:
        for x in xs:
            hl = height[y][(x - 1) % N]; hr = height[y][(x + 1) % N]
            hd = height[(y + 1) % N][x]; hu = height[(y - 1) % N][x]
            dx = (hr - hl) * strength
            dy = (hd - hu) * strength
            nx, ny, nz = -dx, -dy, 1.0
            l = math.sqrt(nx * nx + ny * ny + nz * nz)
            px[x, y] = (int((nx / l * 0.5 + 0.5) * 255), int((ny / l * 0.5 + 0.5) * 255), int((nz / l * 0.5 + 0.5) * 255))
    img.save(os.path.join(ART, "water_normal.png"))

make_sign_coldchain(); make_sign_yunling(); make_water_normal()
print("generated art assets:", os.listdir(ART))
