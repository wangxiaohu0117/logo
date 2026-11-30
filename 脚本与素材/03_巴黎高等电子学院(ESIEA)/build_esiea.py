# -*- coding: utf-8 -*-
"""巴黎高等电子学院(ESIEA)图组制作。
ESIEA官方标识为纯字母wordmark(蓝色#36A9E1,无盾徽): 用SVG矢量路径渲染高清透明PNG。
流程: 矢量渲染 -> 轻锐化 -> 高质量重采样; 文字黑色; 按字数调字距; 校园照先放大锐化再缩小。"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os
from svg_render import render

BASE = r'C:\Users\Administrator\WorkBuddy\2026-11-25-16-57-07\tmp_um\esiea'
OUT = r'C:\Users\Administrator\Desktop\3\巴黎高等电子学院'
os.makedirs(OUT, exist_ok=True)

# ---------- 1. 矢量渲染官方字母标识 (高清透明) ----------
img, bbox = render(os.path.join(BASE, 'Group-13.svg'),
                   os.path.join(BASE, 'wordmark_hd.png'), scale=16)
wordmark = img.crop(bbox)                      # 紧贴内容的蓝色字母
w0, h0 = wordmark.size
print('字母标识', wordmark.size, '宽高比', round(w0/h0, 2))
wordmark = wordmark.filter(ImageFilter.UnsharpMask(radius=1.0, percent=80, threshold=2))

# ---------- 2. icon.png: 标识宽度铺满100 ----------
# 字母标识很宽(约2.85:1), 按宽度铺满画布, 高度按比例
W = 96
H = round(h0 * W / w0)                         # ~34
ic = wordmark.resize((W, H), Image.LANCZOS)
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(ic, ((100-W)//2, (100-H)//2), ic)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 标识%dx%d 可见占比%.1f%%' % (W, H, vis/100))

# ---------- 3. logo.png: 1177x120 左标识 + 右黑字 ----------
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 70
cw = round(w0 * ch / h0)
wm = wordmark.resize((cw, ch), Image.LANCZOS)
canvas.paste(wm, (18, (120-ch)//2), wm)

text = '巴黎高等电子学院'   # 8字
n = len(text)
font = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 92)
draw = ImageDraw.Draw(canvas)
# 标识右缘约 18+cw; 文字从其后留白开始, 到接近右边界均匀分布
x0 = 18 + cw + 52          # 标识右缘再留足空白, 避免首字压到标识
x1 = 1130
step = (x1 - x0) / (n - 1)
for i, c in enumerate(text):
    b = draw.textbbox((0, 0), c, font=font)
    tw, th = b[2]-b[0], b[3]-b[1]
    cx = x0 + i*step
    draw.text((cx - tw/2, 60 - th/2 - b[1]), c, font=font, fill=(0,0,0,255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120 标识%dx%d 字数%d 字心%.0f->%.0f 间距%.1f' % (cw, ch, n, x0, x1, step))

# ---------- 4. left1.jpg: Laval校园建筑照 ----------
src = Image.open(os.path.join(BASE, 'Campus-esiea-Laval-orig.jpg')).convert('RGB')
# 裁切: 排除前景学生, 保留玻璃幕墙建筑+草坪+蓝天
crop = src.crop((250, 0, 800, 430))            # 550x430
# 放大锐化再缩回(用户要求: 先清晰化再缩小)
big = crop.resize((crop.width*3, crop.height*3), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.5, percent=120, threshold=3))
small = big.resize((640, 500), Image.LANCZOS)
small = ImageEnhance.Color(small).enhance(1.05)
small = ImageEnhance.Contrast(small).enhance(1.03)
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500 裁切', (250,0,800,430))
print('全部完成 ->', OUT)
