# -*- coding: utf-8 -*-
"""生成布列塔尼欧洲高等艺术学院 EESAB 三图（icon/logo/left1）。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\布列塔尼欧洲高等艺术学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'


def sharpen(img, times=1, radius=1.5, percent=140):
    for _ in range(times):
        img = img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=2))
    return img


# ---------- 官方图形标志（四条放射线扇形，黑色透明底） ----------
src = Image.open(os.path.join(BASE, 'essab-logo-black.c5a2de5.png')).convert('RGBA')
a = np.array(src)
al = a[:, :, 3]
ys, xs = np.where(al > 10)
mark = src.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
# 确保全黑（官方已是黑色，保险起见 RGB 置 0 保留 alpha）
ma = np.array(mark)
ma[:, :, :3] = 0
mark = Image.fromarray(ma)
# 放射线线条偏细，用 3x3 膨胀加粗 alpha 让标志更醒目
from PIL import ImageFilter
alpha = mark.getchannel('A').filter(ImageFilter.MaxFilter(3))
mark.putalpha(alpha)
print('标志主体', mark.size)

# ---------- icon.png：标志按高度铺满 100x100 ----------
H = 100
w = round(mark.width * H / mark.height)
icon_resized = mark.resize((w, H), Image.LANCZOS)
icon_resized = sharpen(icon_resized, 1, 1.4, 135)
icon = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
icon.alpha_composite(icon_resized, ((100 - w) // 2, 0))
icon.save(os.path.join(OUT, 'icon.png'))
print('icon.png', icon.size, 'mark', (w, H))

# ---------- logo.png ----------
W, H = 1177, 120
canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

# 左侧：图形标志（按高度 104）
mh = 104
mw = round(mark.width * mh / mark.height)
m = mark.resize((mw, mh), Image.LANCZOS)
m = sharpen(m, 1, 1.4, 135)
mx, my = 8, (H - mh) // 2
canvas.alpha_composite(m, (mx, my))
print('左侧标志', m.size, '右缘', mx + mw)

# 右侧中文校名：黑字、字心均匀分布（12字）
text = '布列塔尼欧洲高等艺术学院'
n = len(text)
x0, x1 = mx + mw + 55, 1110
step = (x1 - x0) / (n - 1)
size = 72
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, ch in enumerate(text):
    cx = x0 + i * step
    b = d.textbbox((0, 0), ch, font=font)
    tw, th = b[2] - b[0], b[3] - b[1]
    d.text((cx - tw / 2, (H - th) / 2 - b[1]), ch, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png', canvas.size, '字', n, '字号', size, 'x0/x1', round(x0, 1), x1)

# ---------- left1.jpg：Wikimedia Lorient 校区建筑照（建筑+绿化+天空） ----------
photo = Image.open(os.path.join(BASE, 'w_lorient1.jpg')).convert('RGB')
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
