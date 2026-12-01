# -*- coding: utf-8 -*-
"""生成 AICP 巴黎国际剪裁学院三图（icon/logo/left1）。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\巴黎国际剪裁学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'


def sharpen(img, times=1, radius=1.5, percent=140):
    for _ in range(times):
        img = img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=2))
    return img


# ---------- icon.png：官方 AICP 字标（黑色），宽字标按宽度铺满 ----------
em = Image.open(os.path.join(BASE, 'emblem.png')).convert('RGBA')
W = 100
h = round(em.height * W / em.width)               # AICP 约 100×30
ic = em.resize((W * 6, h * 6), Image.LANCZOS)
ic = sharpen(ic, 1, 1.4, 135)
ic = ic.resize((W, h), Image.LANCZOS)
icon = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
icon.alpha_composite(ic, ((100 - W) // 2, (100 - h) // 2))
icon.save(os.path.join(OUT, 'icon.png'))
print('icon.png', icon.size, 'AICP字标', (W, h))

# ---------- logo.png ----------
W, H = 1177, 120
canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

# 左侧：官方字标 AICP + ACADÉMIE INTERNATIONALE DE COUPE DE PARIS（黑色，比例6.2）
wm = Image.open(os.path.join(BASE, 'wordmark.png')).convert('RGBA')
mh = 46
mw = round(wm.width * mh / wm.height)             # 约 286
wm_big = wm.resize((mw * 4, mh * 4), Image.LANCZOS)
wm_big = sharpen(wm_big, 1, 1.3, 130)
wm_big = wm_big.resize((mw, mh), Image.LANCZOS)
mx, my = 12, (H - mh) // 2
canvas.alpha_composite(wm_big, (mx, my))
print('左侧字标', (mw, mh), '右缘', mx + mw)

# 右侧中文校名：黑字、字心均匀分布（8字）
text = '巴黎国际剪裁学院'
n = len(text)
x0, x1 = mx + mw + 62, 1112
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

# ---------- left1.jpg：AICP 所在大道高清街景（林荫人行道+白色建筑+蓝天） ----------
# 注：官网仅有 PDF 里的 229×158 低清校舍正立面（放大后过糊），
# 改用 Wikimedia 同地址（41 bd du Général Martial Valin）高清街景，清晰且绿化表现力强。
photo = Image.open(os.path.join(BASE, 'street_CF2618.jpg')).convert('RGB')
sw, sh = photo.size
cw = round(sh * (640 / 500))
x0c = (sw - cw) // 2
photo = photo.crop((x0c, 0, x0c + cw, sh))
photo = photo.resize((640 * 3, 500 * 3), Image.LANCZOS)
photo = sharpen(photo, 1, 1.5, 135)
photo = photo.resize((640, 500), Image.LANCZOS)
photo = sharpen(photo, 1, 0.8, 110)
photo.save(os.path.join(OUT, 'left1.jpg'), quality=94)
print('left1.jpg', photo.size, '裁切x', x0c, '..', x0c + cw)
print('DONE ->', OUT)
