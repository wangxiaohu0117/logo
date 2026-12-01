# -*- coding: utf-8 -*-
"""生成摩诃蒙固佛教大学三图（icon/logo/left1）。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\摩诃蒙固佛教大学'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'


def sharpen(img, times=1, radius=1.5, percent=140):
    for _ in range(times):
        img = img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=2))
    return img


# ---------- icon.png：官方竖版彩色校徽（王冠+盾牌+法轮），按高度铺满 ----------
em = Image.open(os.path.join(BASE, 'emblem.png')).convert('RGBA')
H = 100
w = round(em.width * H / em.height)              # 约 67 x 100
ic = em.resize((w * 4, H * 4), Image.LANCZOS)
ic = sharpen(ic, 1, 1.4, 135)
ic = ic.resize((w, H), Image.LANCZOS)
icon = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
icon.alpha_composite(ic, ((100 - w) // 2, 0))
icon.save(os.path.join(OUT, 'icon.png'))
print('icon.png', icon.size, 'emblem', (w, H))

# ---------- logo.png ----------
W, H = 1177, 120
canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

# 左侧：官方彩色竖版校徽（图形保留品牌色，参照 ENMP/泰国院校先例）
mh = 112
mw = round(em.width * mh / em.height)            # 约 75
em_big = em.resize((mw * 4, mh * 4), Image.LANCZOS)
em_big = sharpen(em_big, 1, 1.3, 130)
em_big = em_big.resize((mw, mh), Image.LANCZOS)
mx, my = 12, (H - mh) // 2
canvas.alpha_composite(em_big, (mx, my))
print('左侧校徽', (mw, mh), '右缘', mx + mw)

# 右侧中文校名：黑字、字心均匀分布（8字）
text = '摩诃蒙固佛教大学'
n = len(text)
x0, x1 = mx + mw + 60, 1112
step = (x1 - x0) / (n - 1)
size = 78
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, ch in enumerate(text):
    cx = x0 + i * step
    b = d.textbbox((0, 0), ch, font=font)
    tw, th = b[2] - b[0], b[3] - b[1]
    d.text((cx - tw / 2, (H - th) / 2 - b[1]), ch, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png', canvas.size, '字', n, '字号', size, 'x0/x1', round(x0, 1), x1)

# ---------- left1.jpg：官网泰式尖顶主楼+棕榈树+天空（1.28 居中裁切，提亮增强） ----------
photo = Image.open(os.path.join(BASE, 'campus_raw.jpg')).convert('RGB')
target = 640 / 500
sw, sh = photo.size
cw = round(sh * target)
x0c = (sw - cw) // 2
photo = photo.crop((x0c, 0, x0c + cw, sh))
# 提亮偏暗逆光照片
photo = ImageEnhance.Brightness(photo).enhance(1.18)
photo = ImageEnhance.Contrast(photo).enhance(1.06)
photo = ImageEnhance.Color(photo).enhance(1.12)
photo = photo.resize((640 * 3, 500 * 3), Image.LANCZOS)
photo = sharpen(photo, 1, 1.5, 135)
photo = photo.resize((640, 500), Image.LANCZOS)
photo = sharpen(photo, 1, 0.8, 110)
photo.save(os.path.join(OUT, 'left1.jpg'), quality=94)
print('left1.jpg', photo.size, '裁切x', x0c, '..', x0c + cw)
print('DONE ->', OUT)
