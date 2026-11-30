# -*- coding: utf-8 -*-
"""法国北加莱公立高等美术学院(ESÄ)图组制作。
官方标识: 橙底白字方形标志 "esä" + 法文全称(55zs/官网素材)。
- icon.png:  100x100 透明底, 橙色方形标志高度铺满
- logo.png:  1177x120 左标志 + 右侧11字中文校名黑字, 按字数均匀分布
- left1.jpg: 640x500 校园建筑外观照(带esa招牌的红砖楼+蓝天绿树), 先放大锐化再缩小
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\北加莱公立高等美术学院'
os.makedirs(OUT, exist_ok=True)

FONT = r'C:\Windows\Fonts\msyhbd.ttc'

# ---------- 1. 官方标志: 裁掉白边, 取橙色方形 ----------
flag = Image.open(os.path.join(BASE, 'esa_logo.png')).convert('RGBA')
bbox = flag.getbbox()
flag = flag.crop(bbox)
fw0, fh0 = flag.size
print('标志内容尺寸', flag.size, '宽高比', round(fw0 / fh0, 3))
# 轻锐化提升边缘
flag = flag.filter(ImageFilter.UnsharpMask(radius=1.0, percent=90, threshold=2))

# ---------- 2. icon.png: 按高度铺满100 ----------
H = 100
W = round(fw0 * H / fh0)          # 方形标志约 100x100
ic = flag.resize((W, H), Image.LANCZOS)
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(ic, ((100 - W) // 2, (100 - H) // 2), ic)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 标志%dx%d 可见占比%.1f%%' % (W, H, vis / 100.0))

# ---------- 3. logo.png: 1177x120 左标志 + 右黑字 ----------
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 100
cw = round(fw0 * ch / fh0)
fr = flag.resize((cw, ch), Image.LANCZOS)
canvas.paste(fr, ((cw + 20) // 2 - 10, (120 - ch) // 2), fr)   # 左侧留边约10

text = '北加莱公立高等美术学院'      # 11字
x0, x1 = 200, 1130                   # 字心区间
n = len(text)
step = (x1 - x0) / (n - 1)
size = 56
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, c in enumerate(text):
    bb = d.textbbox((0, 0), c, font=font)
    tw = bb[2] - bb[0]
    cx = x0 + i * step
    d.text((cx - tw / 2, 24), c, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120  %d字 字号%d 字心间距%.1f' % (n, size, step))

# ---------- 4. left1.jpg: 校园建筑外观, 先放大锐化再缩小 ----------
src = Image.open(os.path.join(BASE, 'campus.jpg')).convert('RGB')
# 目标比例 640:500 = 1.28, 原图 600x346=1.73, 居中裁中间主体(建筑+招牌+蓝天绿树)
target_ratio = 640 / 500
crop_w = int(src.height * target_ratio)           # ≈443
left = (src.width - crop_w) // 2
src = src.crop((left, 0, left + crop_w, src.height))
# 轻微提亮增强色彩
src = ImageEnhance.Color(src).enhance(1.08)
src = ImageEnhance.Contrast(src).enhance(1.04)
# 3倍放大 -> 锐化 -> 缩回640x500
big = src.resize((640 * 3, 500 * 3), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=140, threshold=2))
small = big.resize((640, 500), Image.LANCZOS)
# 缩回后再补一次轻锐化, 消除放大导致的边缘发软
small = small.filter(ImageFilter.UnsharpMask(radius=1.0, percent=110, threshold=2))
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500')

print('完成 ->', OUT)
