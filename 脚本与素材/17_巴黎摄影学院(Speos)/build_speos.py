# -*- coding: utf-8 -*-
"""生成巴黎摄影学院 Spéos 三图（icon/logo/left1）。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\巴黎摄影学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'


def sharpen(img, times=1, radius=1.5, percent=140):
    for _ in range(times):
        img = img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=2))
    return img


# ---------- icon.png：官方 favicon 黑色 S 字母（抠白底），按高度铺满 ----------
src = Image.open(os.path.join(BASE, 'favicon_s_black.png')).convert('RGBA')
a = np.array(src)
al = a[:, :, 3]
ys, xs = np.where(al > 10)
mark = src.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
H = 100
w = round(mark.width * H / mark.height)
icon_resized = mark.resize((w, H), Image.LANCZOS)
icon_resized = sharpen(icon_resized, 1, 1.4, 135)
icon = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
icon.alpha_composite(icon_resized, ((100 - w) // 2, 0))
icon.save(os.path.join(OUT, 'icon.png'))
print('icon.png', icon.size, 'S', (w, H))

# ---------- logo.png ----------
W, H = 1177, 120
canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

# 左侧：官方 Spéos 字标（Chrome 高清渲染，保留黑字+红é品牌色）
word = Image.open(os.path.join(BASE, 'wordmark_speos.png')).convert('RGBA')
w0, h0 = word.size
mh = 74
mw = round(w0 * mh / h0)
wm = word.resize((mw, mh), Image.LANCZOS)
wm = sharpen(wm, 1, 1.2, 130)
mx, my = 10, (H - mh) // 2
canvas.alpha_composite(wm, (mx, my))
print('左侧字标', wm.size, '右缘', mx + mw)

# 右侧中文校名：黑字、字心均匀分布（6字）
text = '巴黎摄影学院'
n = len(text)
x0, x1 = mx + mw + 62, 1110
step = (x1 - x0) / (n - 1)
size = 92
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, ch in enumerate(text):
    cx = x0 + i * step
    b = d.textbbox((0, 0), ch, font=font)
    tw, th = b[2] - b[0], b[3] - b[1]
    d.text((cx - tw / 2, (H - th) / 2 - b[1]), ch, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png', canvas.size, '字', n, '字号', size, 'x0/x1', round(x0, 1), x1)

# ---------- left1.jpg：官网埃菲尔铁塔+樱花+摄影师环境照（建筑+绿化+天空） ----------
photo = Image.open(os.path.join(BASE, 'EM-20260326-0073-1024x683.jpg')).convert('RGB')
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
print('left1.jpg', photo.size, '裁切x', x0c, '..', x0c + cw)
print('DONE ->', OUT)
