# -*- coding: utf-8 -*-
"""巴黎国立高等美术学院 (Beaux-Arts de Paris / ENSBA) 三图生成脚本
icon.png 100x100 RGBA / logo.png 1177x120 RGBA / left1.jpg 640x500 RGB
规范: 标志文字一律黑色; icon尽量铺满; logo右侧校名按字数均匀字距; 先放大锐化再缩小。
"""
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\巴黎国立高等美术学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'

# ---------- 1. icon.png: 官方A+雕塑侧脸图形按高度铺满 ----------
ic = Image.open(os.path.join(BASE, 'icon_black_evenodd.png')).convert('RGBA')
iw, ih = ic.size
H = 98
W = round(iw * H / ih)
ic = ic.resize((W, H), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=0.8, percent=90, threshold=2))
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(ic, ((100-W)//2, (100-H)//2), ic)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 图形%dx%d 可见占比%.1f%%' % (W, H, vis/100.0))

# ---------- 2. logo.png: 官方字标 + 右侧10字校名 ----------
word = Image.open(os.path.join(BASE, 'wordmark_black.png')).convert('RGBA')
w0, h0 = word.size
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 88
cw = round(w0 * ch / h0)
wm = word.resize((cw, ch), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=0.7, percent=80, threshold=2))
canvas.paste(wm, (10, (120-ch)//2), wm)
print('左侧字标', cw, 'x', ch, '右缘', 10+cw)

text = '巴黎国立高等美术学院'   # 10字
x0, x1 = 350, 1140
n = len(text)
step = (x1 - x0) / (n - 1)
size = 60
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, ch_ in enumerate(text):
    cx = x0 + i * step
    tw = d.textlength(ch_, font=font)
    d.text((cx - tw/2, (120-size)//2 - 4), ch_, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120 字心%d→%d 间距%.1f 字号%d' % (x0, x1, step, size))

# ---------- 3. left1.jpg: 主庭院+Palais des Etudes 教学楼外观 ----------
src = Image.open(os.path.join(BASE, 'cand1.jpg')).convert('RGB')
# 按 1.28 比例居中裁切, 稍微下移重心保留雕塑与建筑立面
sw, sh = src.size
target_ratio = 1.28
cw2 = min(sw, int(sh * target_ratio))
ch2 = min(sh, int(cw2 / target_ratio))
# 垂直略偏上(保留建筑立面与雕塑), 水平居中
left = (sw - cw2)//2
top = max(0, int((sh - ch2) * 0.30))
crop = src.crop((left, top, left+cw2, top+ch2))
# 3倍放大锐化 -> 缩回 -> 补锐化
big = crop.resize((640*3, 500*3), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=140, threshold=2))
small = big.resize((640, 500), Image.LANCZOS)
small = small.filter(ImageFilter.UnsharpMask(radius=0.7, percent=100, threshold=2))
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500 源%d x %d' % (sw, sh))
