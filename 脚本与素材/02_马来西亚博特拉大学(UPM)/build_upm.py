# -*- coding: utf-8 -*-
"""马来西亚博特拉大学图组制作。
素材: 官网3543px高清彩色logo -> 抠背景得到透明盾徽; 探校实拍礼堂照。
思路: 高清源 + 高质量重采样/锐化 -> 清晰成品; 文字黑色; 按字数均匀字距。"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os

BASE = r'C:\Users\Administrator\WorkBuddy\2026-11-25-16-57-07\tmp_um\upm'
OUT = r'C:\Users\Administrator\Desktop\3\马来西亚博特拉大学'
os.makedirs(OUT, exist_ok=True)

# ---------- 1. 高清透明盾徽 ----------
crest = Image.open(os.path.join(BASE, 'upm_crest_hd.png')).convert('RGBA')
bbox = crest.getbbox()
crest = crest.crop(bbox)                       # 紧贴内容的盾徽
cw0, ch0 = crest.size
print('盾徽内容尺寸', crest.size, '宽高比', round(cw0/ch0, 3))
# 高质量锐化(源已足够高清, 轻锐化提升边缘)
crest = crest.filter(ImageFilter.UnsharpMask(radius=1.0, percent=90, threshold=2))

# ---------- 2. icon.png: 高度铺满100 ----------
H = 100
W = round(cw0 * H / ch0)
icon_c = crest.resize((W, H), Image.LANCZOS)
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(icon_c, ((100 - W)//2, (100 - H)//2), icon_c)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png %dx%d 盾徽%dx%d 可见占比%.1f%%' % (100, 100, W, H, vis/100))

# ---------- 3. logo.png: 1177x120 左徽 + 右黑字 ----------
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 100
cw = round(cw0 * ch / ch0)
cr = crest.resize((cw, ch), Image.LANCZOS)
canvas.paste(cr, (20, (120-ch)//2), cr)

text = '马来西亚博特拉大学'   # 9字
n = len(text)
font = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 92)
draw = ImageDraw.Draw(canvas)
# 对齐样例区间: 样例8字字心214.5~1072.5; 9字按可用宽度均匀分布
x0, x1 = 205.0, 1130.0
step = (x1 - x0) / (n - 1)
for i, c in enumerate(text):
    b = draw.textbbox((0, 0), c, font=font)
    tw, th = b[2]-b[0], b[3]-b[1]
    cx = x0 + i*step
    draw.text((cx - tw/2, 60 - th/2 - b[1]), c, font=font, fill=(0,0,0,255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120 字数%d 字心间距%.1f 首字心%.0f 末字心%.0f' % (n, step, x0, x1))

# ---------- 4. left1.jpg: 礼堂照提亮+清晰化 -> 640x500 ----------
src = Image.open(os.path.join(BASE, 'image-67-1024x768.png')).convert('RGB')
# 原图偏暗(逆光), 提亮阴影与整体
src = ImageEnhance.Brightness(src).enhance(1.28)
src = ImageEnhance.Contrast(src).enhance(1.06)
src = ImageEnhance.Color(src).enhance(1.08)
# 裁切: 减少天空占比, 突出建筑主体, 目标比例640:500=1.28
sw, sh = src.size                      # 1024x768
target_ratio = 640/500
ch2 = int(sh*0.88)                     # 取下方88%高度
cw2 = int(ch2*target_ratio)
cx = (sw-cw2)//2
cy = sh-ch2
crop = src.crop((cx, cy, cx+cw2, cy+ch2))
# 先放大锐化再缩回(用户要求: 先清晰化再缩小)
big = crop.resize((cw2*3, ch2*3), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=130, threshold=3))
small = big.resize((640, 500), Image.LANCZOS)
small = ImageEnhance.Contrast(small).enhance(1.02)
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500 裁切框', (cx, cy, cx+cw2, cy+ch2))
print('全部完成 ->', OUT)
