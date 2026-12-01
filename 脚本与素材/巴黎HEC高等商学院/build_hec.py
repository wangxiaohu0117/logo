# -*- coding: utf-8 -*-
"""生成巴黎 HEC 高等商学院三图（icon/logo/left1）。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\巴黎 HEC 高等商学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'


def sharpen(img, times=1, radius=1.5, percent=140):
    for _ in range(times):
        img = img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=2))
    return img


def crop_alpha(im):
    a = np.array(im.split()[3])
    ys, xs = np.where(a > 10)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


# ---------- icon.png：官方字标中提取的大 H（含弧线），按宽度铺满 ----------
h = crop_alpha(Image.open(os.path.join(BASE, 'h_letter.png')).convert('RGBA'))
W = 100
Hh = round(h.height * W / h.width)          # 100 x 74
ic = h.resize((W, Hh), Image.LANCZOS)
ic = sharpen(ic, 1, 1.3, 135)
icon = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
icon.alpha_composite(ic, (0, (100 - Hh) // 2))
icon.save(os.path.join(OUT, 'icon.png'))
print('icon.png', icon.size, 'H', (W, Hh))

# ---------- logo.png ----------
W, H = 1177, 120
canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

# 左侧：官方 HEC PARIS 矢量字标（黑化）
word = crop_alpha(Image.open(os.path.join(BASE, 'wordmark_hec.png')).convert('RGBA'))
mh = 76
mw = round(word.width * mh / word.height)
wm = word.resize((mw, mh), Image.LANCZOS)
wm = sharpen(wm, 1, 1.2, 130)
mx, my = 8, (H - mh) // 2
canvas.alpha_composite(wm, (mx, my))
print('左侧字标', wm.size, '右缘', mx + mw)

# 右侧中文校名：黑字、字心均匀分布（10 字：4 汉字 + HEC 3 字母 + 3 汉字）
text = '巴黎HEC高等商学院'
n = len(text)
x0, x1 = mx + mw + 75, 1110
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

# ---------- left1.jpg：HEC Jouy-en-Josas 标志性城堡 + 草坪 + 蓝天 ----------
photo = Image.open(os.path.join(BASE, 'w_chateau.jpg')).convert('RGB')
target = 640 / 500
sw, sh = photo.size
cw = round(sh * target)
x0c = (sw - cw) // 2
photo = photo.crop((x0c, 0, x0c + cw, sh))
# 3 倍超采样锐化后缩回，避免直接缩小导致模糊
photo = photo.resize((640 * 3, 500 * 3), Image.LANCZOS)
photo = sharpen(photo, 1, 1.5, 135)
photo = photo.resize((640, 500), Image.LANCZOS)
photo = sharpen(photo, 1, 0.8, 110)
photo.save(os.path.join(OUT, 'left1.jpg'), quality=94)
print('left1.jpg', photo.size, '裁切x', x0c, '..', x0c + cw)
print('DONE ->', OUT)
