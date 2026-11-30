# -*- coding: utf-8 -*-
"""巴黎市工业物理化学学院 ESPCI Paris 三图生成脚本
icon.png 100x100 RGBA / logo.png 1177x120 RGBA / left1.jpg 640x500 RGB
规范: 标志文字黑色; icon尽量铺满; logo右侧校名按字数均匀字距; 先放大锐化再缩小。
素材来自 espci.psl.eu 官方: favicon盾徽 / footer-logo字标 / campus_espci建筑照
"""
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\巴黎市工业物理化学学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'

# ---------- 1. icon.png: 官方彩色盾徽按高度铺满 ----------
ic = Image.open(os.path.join(BASE, 'favicon_crest.png')).convert('RGBA')
iw, ih = ic.size
ic_big = ic.resize((iw*5, ih*5), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.4, percent=130, threshold=2))
H = 98
W = round(iw * H / ih)
ic2 = ic_big.resize((W, H), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=0.7, percent=80, threshold=2))
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(ic2, ((100-W)//2, (100-H)//2), ic2)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 盾徽%dx%d 可见占比%.1f%%' % (W, H, vis/100.0))

# ---------- 2. logo.png: 左侧官方字标 + 右侧中文校名黑字 ----------
word = Image.open(os.path.join(BASE, 'wordmark_black.png')).convert('RGBA')
w0, h0 = word.size
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 56
cw = round(w0 * ch / h0)
wm = word.resize((cw*3, ch*3), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.0, percent=90, threshold=2)).resize((cw, ch), Image.LANCZOS)
canvas.paste(wm, (6, (120-ch)//2), wm)
print('左侧字标', cw, 'x', ch, '右缘', 6+cw)

text = '巴黎市工业物理化学学院'   # 11字
x0, x1 = 425, 1110
n = len(text)
step = (x1 - x0) / (n - 1)
size = 68
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, ch_ in enumerate(text):
    cx = x0 + i * step
    tw = d.textlength(ch_, font=font)
    d.text((cx - tw/2, (120-size)//2 - 4), ch_, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120 %d字 字心%d→%d 间距%.1f 字号%d' % (n, x0, x1, step, size))

# ---------- 3. left1.jpg: ESPCI主教学楼鸟瞰(红砖+玻璃+绿树+黄昏天空) ----------
src = Image.open(os.path.join(BASE, 'c1.jpg')).convert('RGB')
sw, sh = src.size
# 按1.28比例居中裁切, 保留主楼+天空+绿树
target = 640/500
crop_w = min(sw, int(sh*target))
crop_h = min(sh, int(crop_w/target))
left = (sw-crop_w)//2
top = max(0, int((sh-crop_h)*0.45))
crop = src.crop((left, top, left+crop_w, top+crop_h))
big = crop.resize((640*3, 500*3), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=140, threshold=2))
small = big.resize((640, 500), Image.LANCZOS)
small = small.filter(ImageFilter.UnsharpMask(radius=0.7, percent=100, threshold=2))
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500 源%d x %d 裁切(%d,%d,%d,%d)' % (sw, sh, left, top, left+crop_w, top+crop_h))
print('DONE ->', OUT)
