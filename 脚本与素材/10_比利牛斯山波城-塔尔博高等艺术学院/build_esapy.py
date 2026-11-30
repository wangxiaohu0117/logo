# -*- coding: utf-8 -*-
"""比利牛斯山波城-塔尔博高等艺术学院 ESAD Pyrénées 图组
icon.png / logo.png / left1.jpg"""
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import numpy as np
import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\比利牛斯山波城-塔尔博高等艺术学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'

# ---------- 1. icon.png: 官方favicon环形 esad.pyrénées 标志铺满 ----------
# 官方 apple-touch-icon 是设计师绘制的环形字标(浅蓝底黑字), 忠实还原其布局
apple = Image.open(os.path.join(BASE, 'apple.png')).convert('RGBA')
a = np.array(apple).astype(float)
rgb = a[:, :, :3]
bg = np.array([173, 209, 225], float)   # 官方浅蓝底
dist = np.sqrt(((rgb-bg)**2).sum(axis=2))
alpha = np.clip((dist-50)/70, 0, 1)     # 距背景色越远=黑字, 软边抗锯齿
out = np.zeros_like(a, dtype=np.uint8)
out[:, :, 0] = 29; out[:, :, 1] = 29; out[:, :, 2] = 27  # 按要求改黑
out[:, :, 3] = (alpha*255).astype(np.uint8)
ring = Image.fromarray(out, 'RGBA')
ring = ring.crop(ring.getbbox())
rw, rh = ring.size
# 5倍超采样放大+强锐化, 再缩回98并补一次锐化 (技术增强清晰度)
big = ring.resize((rw*5, rh*5), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=2.0, percent=180, threshold=1))
ic = big.resize((98, 98), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=0.6, percent=120, threshold=1))
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(ic, ((100-98)//2, (100-98)//2), ic)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 环形标志98x98 可见占比%.1f%%' % (vis/100.0))

# ---------- 2. logo.png: 左侧字标 + 右侧校名黑字 ----------
word = Image.open(os.path.join(BASE, 'logo_black.png')).convert('RGBA')
w0, h0 = word.size
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 50  # 字标很扁(11:1), 高度50时宽度约556
cw = round(w0 * ch / h0)
wm = word.resize((cw, ch), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=0.7, percent=80, threshold=2))
canvas.paste(wm, (8, (120-ch)//2), wm)
print('左侧字标', cw, 'x', ch, '右缘', 8+cw)

# 校名: 用用户给的全称, 去掉连接号的空格
text = '比利牛斯山波城-塔尔博高等艺术学院'
x0, x1 = 596, 1140
n = len(text)
step = (x1 - x0) / (n - 1)
size = 38
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, c in enumerate(text):
    cx = x0 + i*step
    bb = d.textbbox((0, 0), c, font=font)
    cw2 = bb[2]-bb[0]
    d.text((cx-cw2/2, (120-size)//2-2), c, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120 %d字 字号%d 字心间距%.1f' % (n, size, step))

# ---------- 3. left1.jpg: 比利牛斯山Ossau峰环境照 ----------
src = Image.open(os.path.join(BASE, 'campus_mountain1.jpg')).convert('RGB')  # 3648x2736
sw, sh = src.size
target = 640/500
crop_h = round(sw/target)
if crop_h <= sh:
    top = (sh-crop_h)//2
    src = src.crop((0, top, sw, top+crop_h))
else:
    crop_w = round(sh*target)
    left = (sw-crop_w)//2
    src = src.crop((left, 0, left+crop_w, sh))
big = src.resize((640*3, 500*3), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.6, percent=130, threshold=2))
small = big.resize((640, 500), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.0, percent=80, threshold=2))
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500 源', (sw, sh))
print('DONE ->', OUT)
