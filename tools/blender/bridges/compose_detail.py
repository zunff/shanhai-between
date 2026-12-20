from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
W=2400; TOP=92; IMG=800; BOT=154; H=TOP+IMG+BOT
sheet=Image.new("RGB",(W,H),(12,15,19)); d=ImageDraw.Draw(sheet)
for y in range(TOP):
    t=y/(TOP-1); d.line([(0,y),(W,y)], fill=(int(20-10*t),int(31-14*t),int(42-18*t)))
fb=ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 32)
fr=ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 19)
ft=ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 20)
fk=ImageFont.truetype(r"C:\Windows\Fonts\simkai.ttf", 48)
d.text((34, 24), "运河三桥 · 通航净空特写", font=fk, fill=(240,236,224))
d.text((W-34, 28), "船型包络 5.5 m（宽）× 6.9 m（水线以上高）  ·  水面 z = 0  ·  桥沿 X 横跨 · 船沿 +Z 行驶", font=fr, fill=(200,208,218), anchor="ra")
d.text((W-34, 58), "《山海之间》UE5 美术重制 · 通济桥 / 烟雨廊桥 / 虹桥 · 水面 z=0 · 跨中 x=0, y=0", font=fr, fill=(224,150,84), anchor="ra")
d.line([(0,TOP-2),(W,TOP-2)], fill=(224,118,34), width=2)
items=[("tongji", "01  通济桥  TONGJI BRIDGE",
        ["单孔石拱 · 拱脚净跨 16.00 m · 拱顶内弧 7.90 m",
         "船顶平面净宽 8.24 m · 竖向余量 +1.00 m · 每舷 +1.37 m"]),
       ("yanyu", "02  烟雨廊桥  YANYU COVERED BRIDGE",
        ["石墩木构 · 中跨净宽 11.36 m（石墩 x=±6.6） · 梁底 7.90 m",
         "竖向余量 +1.00 m · 每舷 +2.93 m · 桥墩不落航道中心"]),
       ("hongqiao", "03  虹桥  HONGQIAO STEEL ARCH BRIDGE",
        ["朱红钢拱 · 拱跨 34 m · 跨中桥底 8.96 m · 桥下无墩无吊杆",
         "竖向余量 +2.06 m · x=±4.5 处底 8.29 m · 船顶截面净宽 ≥32 m"])]
src=Path(r"C:\code\driver\tools\blender\bridges\_wip")
for i,(k,t,subs) in enumerate(items):
    im=Image.open(src/f"detail_{k}.png").convert("RGB")
    if im.size!=(IMG,IMG): im=im.resize((IMG,IMG), Image.LANCZOS)
    sheet.paste(im,(i*IMG, TOP))
    if i>0: d.line([(i*IMG, TOP),(i*IMG, TOP+IMG)], fill=(12,15,19), width=4)
for y in range(TOP+IMG, H):
    t=(y-(TOP+IMG))/(H-(TOP+IMG)-1); d.line([(0,y),(W,y)], fill=(int(14+6*t),int(19+8*t),int(25+10*t)))
for i,(k,t,subs) in enumerate(items):
    x=i*IMG+28
    d.rectangle([i*IMG, TOP+IMG, i*IMG+7, TOP+IMG+20], fill=(226,118,34))
    d.text((x, TOP+IMG+16), t, font=fb, fill=(242,238,226))
    for j,s in enumerate(subs):
        d.text((x, TOP+IMG+66+j*32), s, font=ft, fill=(198,207,218) if j else (226,232,238))
out=Path(r"C:\code\driver\public\models\bridges\previews\bridge_arches_detail.png")
sheet.save(out, optimize=True)
print("saved", out, out.stat().st_size, sheet.size)
