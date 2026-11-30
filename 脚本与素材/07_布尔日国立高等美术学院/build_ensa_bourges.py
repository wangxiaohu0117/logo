# -*- coding: utf-8 -*-
"""布尔日国立高等美术学院(ENSA Bourges)图组制作。
官方标识: 白色字透明PNG "ENSA Bourges"+法文全称 -> 按规则改为黑色。
- icon.png:  100x100 透明底, "ENSA"字母(从主标裁切)按宽度铺满, 黑色
- logo.png:  1177x120 左侧完整黑字标 + 右侧13字中文校名黑字, 均匀分布
- left1.jpg: 640x500 17世纪历史教学楼外观(尖顶塔楼+绿树+天空), 放大锐化再缩小
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\布尔日国立高等美术学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'

# ---------- 1. 官方白色logo -> 黑色 ----------
src_logo = Image.open(os.path.join(BASE, 'Ensa-Bourges-logo-x2.png')).convert('RGBA')
a = np.array(src_logo)
a[:, :, 0], a[:, :, 1], a[:, :, 2] = 29, 29, 27   # 白字改黑, alpha保留字形
logo = Image.fromarray(a, 'RGBA')
logo = logo.crop(logo.getbbox())                   # 367x100 完整黑字标
lw0, lh0 = logo.size
print('完整字标', logo.size, '宽高比', round(lw0/lh0, 2))

# "ENSA" 部分: x 0~145 (主标前4字母), 法文全称在下
ensa = logo.crop((0, 0, 145, 36))
ensa = ensa.crop(ensa.getbbox())
ew0, eh0 = ensa.size
print('ENSA', ensa.size, '宽高比', round(ew0/eh0, 2))

# ---------- 2. icon.png: ENSA按宽度铺满 ----------
W = 96
H = round(eh0 * W / ew0)
ic = ensa.resize((W*4, H*4), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.4, percent=120, threshold=2))
ic = ic.resize((W, H), Image.LANCZOS)
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(ic, ((100-W)//2, (100-H)//2), ic)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 ENSA%dx%d 可见占比%.1f%%' % (W, H, vis/100.0))

# ---------- 3. logo.png: 1177x120 左完整字标 + 右黑字 ----------
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 76
cw = round(lw0 * ch / lh0)
lm = logo.resize((cw, ch), Image.LANCZOS)
canvas.paste(lm, (10, (120-ch)//2), lm)

text = '布尔日国立高等美术学院'      # 11字
x0, x1 = 320, 1130                    # 字标右缘~289, 留~31px空白
n = len(text)
step = (x1 - x0) / (n - 1)
size = 56
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, c in enumerate(text):
    bb = d.textbbox((0, 0), c, font=font)
    tw = bb[2] - bb[0]
    cx = x0 + i * step
    d.text((cx - tw/2, 30), c, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120  %d字 字号%d 字心%d→%d 间距%.1f' % (n, size, x0, x1, step))

# ---------- 4. left1.jpg: 历史教学楼外观, 放大锐化再缩小 ----------
src = Image.open(os.path.join(BASE, 'BoxExt100dpi.jpg')).convert('RGB')
target_ratio = 640/500
crop_w = int(src.height * target_ratio)          # 600x406 -> 裁宽约519
left = (src.width - crop_w)//2
src = src.crop((left, 0, left+crop_w, src.height))
src = ImageEnhance.Color(src).enhance(1.08)
src = ImageEnhance.Contrast(src).enhance(1.04)
big = src.resize((640*3, 500*3), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=140, threshold=2))
small = big.resize((640, 500), Image.LANCZOS)
small = small.filter(ImageFilter.UnsharpMask(radius=1.0, percent=100, threshold=2))
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500')

print('完成 ->', OUT)
