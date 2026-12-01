# -*- coding: utf-8 -*-
"""生成泰国也拉伊斯兰大学三图（icon/logo/left1）。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\也拉伊斯兰大学'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'


def sharpen(img, times=1, radius=1.5, percent=140):
    for _ in range(times):
        img = img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=2))
    return img


# ---------- icon.png：官方圆形校徽（白底已抠透明），超采样铺满 ----------
em = Image.open(os.path.join(BASE, 'emblem.png')).convert('RGBA')
S = 6
em_hi = em.resize((em.width * S, em.height * S), Image.LANCZOS)
em_hi = sharpen(em_hi, 1, 1.5, 145)
em_hi = em_hi.resize((100, 100), Image.LANCZOS)
em_hi = sharpen(em_hi, 1, 0.7, 120)
icon = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
icon.alpha_composite(em_hi, (0, 0))
icon.save(os.path.join(OUT, 'icon.png'))
print('icon.png', icon.size)

# ---------- logo.png ----------
W, H = 1177, 120
canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

# 左侧：官方彩色校徽（图形保留品牌色）
mh = 112
mw = mh                                  # 近正方形
em_big = em.resize((mw * 5, mh * 5), Image.LANCZOS)
em_big = sharpen(em_big, 1, 1.4, 140)
em_big = em_big.resize((mw, mh), Image.LANCZOS)
mx, my = 10, (H - mh) // 2
canvas.alpha_composite(em_big, (mx, my))
print('左侧校徽', (mw, mh), '右缘', mx + mw)

# 右侧中文校名：黑字、字心均匀分布（7字）
text = '也拉伊斯兰大学'
n = len(text)
x0, x1 = mx + mw + 55, 1110
step = (x1 - x0) / (n - 1)
size = 88
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, ch in enumerate(text):
    cx = x0 + i * step
    b = d.textbbox((0, 0), ch, font=font)
    tw, th = b[2] - b[0], b[3] - b[1]
    d.text((cx - tw / 2, (H - th) / 2 - b[1]), ch, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png', canvas.size, '字', n, '字号', size, 'x0/x1', round(x0, 1), x1)

# ---------- left1.jpg：官网校园主建筑（泰式蓝顶+拱门+草坪+蓝天） ----------
photo = Image.open(os.path.join(BASE, 'campus_raw.jpg')).convert('RGB')
# 原图裁白框后 376×288（1.306），按1.28居中裁
target = 640 / 500
sw, sh = photo.size
cw = round(sh * target)
x0c = (sw - cw) // 2
photo = photo.crop((x0c, 0, x0c + cw, sh))
# 轻微提亮+增色
photo = ImageEnhance.Brightness(photo).enhance(1.06)
photo = ImageEnhance.Contrast(photo).enhance(1.05)
photo = ImageEnhance.Color(photo).enhance(1.08)
# 6倍放大锐化再缩回（源图仅369px宽，用超采样提升边缘清晰度）
photo = photo.resize((640 * 4, 500 * 4), Image.LANCZOS)
photo = sharpen(photo, 1, 1.6, 145)
photo = photo.resize((640, 500), Image.LANCZOS)
photo = sharpen(photo, 1, 0.8, 115)
photo.save(os.path.join(OUT, 'left1.jpg'), quality=94)
print('left1.jpg', photo.size, '裁切x', x0c, '..', x0c + cw)
print('DONE ->', OUT)
