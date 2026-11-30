# -*- coding: utf-8 -*-
"""波尔多国立高等建筑与景观学院(ENSAP Bordeaux)图组制作。
官方标识: ensap-logo-black.svg 矢量字标(ENSAP主标+眼睛/三角/旗帜图形+BORDEAUX+法文全称, 黑色)。
- icon.png:  100x100 透明底, ENSAP 主标铺满(按宽度), 黑色
- logo.png:  1177x120 左侧字标 + 右侧11字中文校名黑字, 均匀分布
- left1.jpg: 640x500 标志性金字塔教学楼外观(蓝天+橙金斜面+绿树草坪), 先放大锐化再缩小
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os
from svg_render_full import render

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\波尔多国立高等建筑与景观学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'
INK = (29, 29, 27, 255)

# ---------- 1. 渲染官方 SVG 字标 ----------
word, bbox = render(os.path.join(BASE, 'ensap-logo-black.svg'),
                   os.path.join(BASE, 'ensap_wordmark.png'), scale=6)
word = word.crop(bbox)                      # 11553x3027 完整字标
w0, h0 = word.size
print('完整字标', word.size, '宽高比', round(w0/h0, 2))

# ---------- 2. icon.png: 官方favicon的"AP"图案(抠白底+蓝改黑), 放大锐化后铺满 ----------
import numpy as np
fav = Image.open(os.path.join(BASE, 'favicon.png')).convert('RGBA')
arr = np.array(fav).astype(float)
rgb, alpha = arr[:, :, :3], arr[:, :, 3]
# 蓝字转黑: 用蓝色的强度(蓝-红差)做新alpha, 白底变透明
strength = np.clip((rgb[:, :, 2] - rgb[:, :, 0]) / 200.0, 0, 1)
out = np.zeros_like(arr)
out[:, :, 0], out[:, :, 1], out[:, :, 2] = 29, 29, 27
out[:, :, 3] = alpha / 255.0 * strength * 255
ap = Image.fromarray(out.astype('uint8'), 'RGBA')
ap = ap.crop(ap.getbbox())                          # 紧贴AP内容
# 先放大锐化再缩小(保证清晰)
ap2 = ap.resize((ap.width*4, ap.height*4), Image.LANCZOS)
ap2 = ap2.filter(ImageFilter.UnsharpMask(radius=1.5, percent=130, threshold=2))
ap2 = ap2.resize((ap.width*2, ap.height*2), Image.LANCZOS)
# 按宽度铺满96, 高度按比例居中
W = 96
H = round(ap.height * W / ap.width)
ic = ap2.resize((W, H), Image.LANCZOS)
ic = ic.filter(ImageFilter.UnsharpMask(radius=0.8, percent=90, threshold=2))
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(ic, ((100-W)//2, (100-H)//2), ic)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 AP图案%dx%d 可见占比%.1f%%' % (W, H, vis/100.0))

# ---------- 3. logo.png: 1177x120 左完整字标 + 右黑字 ----------
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 58                                  # 字标高58, 宽约221, 右缘约231
cw = round(w0 * ch / h0)
wm = word.resize((cw, ch), Image.LANCZOS)
canvas.paste(wm, (10, (120-ch)//2), wm)

text = '波尔多国立高等建筑与景观学院'    # 14字
x0, x1 = 270, 1130                        # 字标右缘~231, 留~39px空白再起字
n = len(text)
step = (x1 - x0) / (n - 1)
size = 50
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, c in enumerate(text):
    bb = d.textbbox((0, 0), c, font=font)
    tw = bb[2] - bb[0]
    cx = x0 + i * step
    d.text((cx - tw/2, 30), c, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120  %d字 字号%d 字心%d→%d 间距%.1f' % (n, size, x0, x1, step))

# ---------- 4. left1.jpg: 金字塔教学楼, 先放大锐化再缩小 ----------
src = Image.open(os.path.join(BASE, 'pyr4.jpg')).convert('RGB')
# 目标 640:500=1.28, 原图1200x1600=0.75(竖图), 裁上部建筑主体区
# 保留金字塔尖+斜面+绿树, 裁成竖向偏高再居中
crop_h = int(src.width / (640/500))       # 由宽度反推需要的高度 ≈938
top = int(src.height*0.08)                 # 从上部8%开始, 保留塔尖天空
src = src.crop((0, top, src.width, top+crop_h))
src = ImageEnhance.Color(src).enhance(1.06)
src = ImageEnhance.Contrast(src).enhance(1.03)
big = src.resize((640*3, 500*3), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=140, threshold=2))
small = big.resize((640, 500), Image.LANCZOS)
small = small.filter(ImageFilter.UnsharpMask(radius=1.0, percent=100, threshold=2))
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500')

print('完成 ->', OUT)
