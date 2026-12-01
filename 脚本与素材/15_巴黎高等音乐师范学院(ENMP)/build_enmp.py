# -*- coding: utf-8 -*-
"""生成巴黎高等音乐师范学院 ENMP 三图（icon/logo/left1）。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from svg_render_color import render_color

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\巴黎高等音乐师范学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'


def sharpen(img, times=1, radius=1.5, percent=140):
    for _ in range(times):
        img = img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=2))
    return img


# ---------- 图形标志（官方 logo_icon.svg 彩色渲染，高清） ----------
icon_img, bbox = render_color(os.path.join(BASE, 'logo_icon.svg'),
                              os.path.join(BASE, 'icon_icon_raw.png'), scale=20)
icon_mark = icon_img.crop(bbox)   # 透明背景、彩色图形标志

# ---------- icon.png：图形标志按高度铺满 100x100（保留品牌色） ----------
H = 100
w = round(icon_mark.width * H / icon_mark.height)
icon_resized = icon_mark.resize((w, H), Image.LANCZOS)
icon_resized = sharpen(icon_resized, 1, 1.4, 135)
icon = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
icon.alpha_composite(icon_resized, ((100 - w) // 2, 0))
icon.save(os.path.join(OUT, 'icon.png'))
print('icon.png', icon.size, 'mark', (w, H))

# ---------- logo.png ----------
W, H = 1177, 120
canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

# 左侧：图形标志（按高度92）
mh = 110
mw = round(icon_mark.width * mh / icon_mark.height)
mark = icon_mark.resize((mw, mh), Image.LANCZOS)
mark = sharpen(mark, 1, 1.4, 135)
mx, my = 8, (H - mh) // 2
canvas.alpha_composite(mark, (mx, my))
print('左侧标志', mark.size, '右缘', mx + mw)

# 右侧中文校名：黑字、字心均匀分布
text = '巴黎高等音乐师范学院'
n = len(text)
x0, x1 = mx + mw + 62, 1105
step = (x1 - x0) / (n - 1)
size = 80
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, ch in enumerate(text):
    cx = x0 + i * step
    b = d.textbbox((0, 0), ch, font=font)
    tw, th = b[2] - b[0], b[3] - b[1]
    d.text((cx - tw / 2, (H - th) / 2 - b[1]), ch, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png', canvas.size, '字', n, '字号', size, 'x0/x1', round(x0, 1), x1)

# ---------- left1.jpg：Wikimedia ENMP 校舍建筑照（建筑+绿树+天空） ----------
photo = Image.open(os.path.join(BASE, 'w_enmp.jpg')).convert('RGB')
target = 640 / 500
sw, sh = photo.size
cw = round(sh * target)
x0c = (sw - cw) // 2
photo = photo.crop((x0c, 0, x0c + cw, sh))
# 3倍放大锐化再缩回
photo = photo.resize((photo.width * 3, photo.height * 3), Image.LANCZOS)
photo = sharpen(photo, 1, 1.5, 135)
photo = photo.resize((640, 500), Image.LANCZOS)
photo = sharpen(photo, 1, 0.8, 110)
photo.save(os.path.join(OUT, 'left1.jpg'), quality=94)
print('left1.jpg', photo.size)
print('DONE ->', OUT)
