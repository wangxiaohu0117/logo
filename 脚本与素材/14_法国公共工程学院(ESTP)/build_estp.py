# -*- coding: utf-8 -*-
"""生成法国公共工程学院 ESTP Paris 三图（icon/logo/left1）。"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\法国公共工程学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'


def sharpen(img, times=1, radius=1.5, percent=140):
    for _ in range(times):
        img = img.filter(ImageFilter.UnsharpMask(radius=radius, percent=percent, threshold=2))
    return img


# ---------- 标志源：Wikimedia ESTP_Paris_logo.png (2761x2467, 白底) ----------
src = Image.open(os.path.join(BASE, 'estp_logo.png')).convert('RGB')
a = np.array(src).astype(np.float32)

# 白底 -> 透明 alpha：alpha = 255 - min(rgb)（对橙/深蓝纯色均接近不透明，边缘平滑）
alpha = np.clip(255 - a.min(axis=2), 0, 255).astype(np.uint8)
# 文字全部黑化（规范：文字一律黑色）
black = np.zeros((a.shape[0], a.shape[1], 4), dtype=np.uint8)
black[:, :, 3] = alpha
logo_full = Image.fromarray(black, 'RGBA')

# 各元素 bbox（实测）
B_ESTP = (492, 488, 2270, 1181)     # 橙色大字 ESTP
B_MARK = (492, 488, 2270, 1575)     # ESTP + PARIS（去弧线和标语，避免斜线干扰）

# ---------- icon.png：纯 ESTP 大字，黑化，按宽度铺满 ----------
estp = logo_full.crop(B_ESTP)
# 超采样清晰化
estp = estp.resize((estp.width * 4, estp.height * 4), Image.LANCZOS)
estp = sharpen(estp, 1, 1.6, 150)
estp = estp.resize((100, round(estp.height * 100 / estp.width)), Image.LANCZOS)
icon = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
icon.alpha_composite(estp, (0, (100 - estp.height) // 2))
icon.save(os.path.join(OUT, 'icon.png'))
print('icon.png', icon.size, 'estp h=', estp.height)

# ---------- logo.png ----------
W, H = 1177, 120
canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

# 左侧标志：ESTP + PARIS + 弧线，黑化，按高度压缩
mark = logo_full.crop(B_MARK)
mark = mark.resize((mark.width * 3, mark.height * 3), Image.LANCZOS)
mark = sharpen(mark, 1, 1.5, 140)
mh = 100
mw = round(mark.width * mh / mark.height)
mark = mark.resize((mw, mh), Image.LANCZOS)
mx, my = 8, (H - mh) // 2
canvas.alpha_composite(mark, (mx, my))
print('左侧标志', mark.size, '右缘', mx + mw)

# 右侧中文校名：黑字，字心均匀分布
text = '法国公共工程学院'
n = len(text)
x0, x1 = mx + mw + 62, 1100
step = (x1 - x0) / (n - 1)
size = 88
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, ch in enumerate(text):
    cx = x0 + i * step
    bbox = d.textbbox((0, 0), ch, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text((cx - tw / 2, (H - th) / 2 - bbox[1]), ch, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png', canvas.size, '字', n, '字号', size, 'x0/x1', round(x0, 1), x1)

# ---------- left1.jpg：Wikimedia Cachan 校区建筑照 ----------
photo = Image.open(os.path.join(BASE, 'w_cachan.jpg')).convert('RGB')
# 裁 1.28 比例（640:500），横图按高度居中裁宽度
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
