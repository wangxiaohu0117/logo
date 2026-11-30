# -*- coding: utf-8 -*-
"""巴黎商学院 PSB 图组: icon.png / logo.png / left1.jpg"""
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\巴黎商学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'

# ---------- 1. icon.png: 埃菲尔铁塔图形按高度铺满 ----------
tower = Image.open(os.path.join(BASE, 'tower_icon_src.png')).convert('RGBA')
# 超采样放大锐化再缩回目标, 保证清晰
tw, th = tower.size
tower_big = tower.resize((tw*4, th*4), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.4, percent=130, threshold=2))
H = 100
W = round(tower_big.width * H / tower_big.height)
ic = tower_big.resize((W, H), Image.LANCZOS)
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(ic, ((100-W)//2, (100-H)//2), ic)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 图形%dx%d 可见占比%.1f%%' % (W, H, vis/100.0))

# ---------- 2. logo.png: 左侧完整字标 + 右侧校名黑字 ----------
word = Image.open(os.path.join(BASE, 'logo_black.png')).convert('RGBA')
w0, h0 = word.size
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 96
cw = round(w0 * ch / h0)
wm = word.resize((cw, ch), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=0.8, percent=90, threshold=2))
canvas.paste(wm, (10, (120-ch)//2), wm)
print('左侧字标', cw, 'x', ch, '右缘', 10+cw)

text = '巴黎商学院'
x0, x1 = 355, 1120
n = len(text)
step = (x1 - x0) / (n - 1)
size = 74
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, c in enumerate(text):
    cx = x0 + i*step
    bb = d.textbbox((0, 0), c, font=font)
    cw2 = bb[2]-bb[0]
    d.text((cx-cw2/2, (120-size)//2-4), c, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120  %d字 字号%d 字心间距%.1f' % (n, size, step))

# ---------- 3. left1.jpg: 新校区建筑照 ----------
src = Image.open(os.path.join(BASE, 'delta_webp.webp')).convert('RGB')
sw, sh = src.size
# 目标 640x500 = 1.28, 源更宽, 按高度裁 1.28 比例取中间
target = 640/500
crop_h = sh
crop_w = round(sh*target)
left = (sw-crop_w)//2
src = src.crop((left, 0, left+crop_w, crop_h))
big = src.resize((640*3, 500*3), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.6, percent=130, threshold=2))
small = big.resize((640, 500), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.0, percent=80, threshold=2))
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500  源裁切', (crop_w, crop_h), 'from', (sw, sh))
print('DONE ->', OUT)
