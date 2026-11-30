# -*- coding: utf-8 -*-
"""巴黎塞尔吉国立高等艺术学院 ENSAPC 图组: icon.png / logo.png / left1.jpg"""
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\巴黎塞尔吉国立高等艺术学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'

# ---------- 1. icon.png: 左侧 ENSAPC字样+空心方框 标志 ----------
word = Image.open(os.path.join(BASE, 'logo_black.png')).convert('RGBA')
# 左侧标志区 x0-475 (ENSAPC字样 y0-113 + 方框 y146-622)
mark = word.crop((0, 0, 480, word.height))
mb = mark.getbbox(); mark = mark.crop(mb)
mw, mh = mark.size
print('标志区', mark.size, '宽高比', round(mw/mh, 2))
# 超采样锐化后按高度铺满
big = mark.resize((mw*3, mh*3), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.2, percent=110, threshold=2))
H = 100
W = round(big.width * H / big.height)
ic = big.resize((W, H), Image.LANCZOS)
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(ic, ((100-W)//2, (100-H)//2), ic)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 标志%dx%d 可见占比%.1f%%' % (W, H, vis/100.0))

# ---------- 2. logo.png: 左侧完整标志 + 右侧校名黑字 ----------
w0, h0 = word.size
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 88
cw = round(w0 * ch / h0)
wm = word.resize((cw, ch), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=0.8, percent=90, threshold=2))
canvas.paste(wm, (10, (120-ch)//2), wm)
print('左侧标志', cw, 'x', ch, '右缘', 10+cw)

text = '巴黎塞尔吉国立高等艺术学院'   # 13字
x0, x1 = 380, 1140
n = len(text)
step = (x1 - x0) / (n - 1)
size = 50
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, c in enumerate(text):
    cx = x0 + i*step
    bb = d.textbbox((0, 0), c, font=font)
    cw2 = bb[2]-bb[0]
    d.text((cx-cw2/2, (120-size)//2-4), c, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120 %d字 字号%d 字心间距%.1f' % (n, size, step))

# ---------- 3. left1.jpg: 玻璃幕墙教学楼 ----------
src = Image.open(os.path.join(BASE, 'cand/c7.jpg')).convert('RGB')  # 1800x1200
sw, sh = src.size
target = 640/500
crop_w = round(sh*target)  # 按高度裁 1.28
left = (sw-crop_w)//2
src = src.crop((left, 0, left+crop_w, sh))
big = src.resize((640*3, 500*3), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.6, percent=130, threshold=2))
small = big.resize((640, 500), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.0, percent=80, threshold=2))
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500 源裁切', (crop_w, sh), 'from', (sw, sh))
print('DONE ->', OUT)
