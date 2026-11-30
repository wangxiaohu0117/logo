# -*- coding: utf-8 -*-
"""按既定思路从原始素材生成马来亚大学三张图片到桌面3文件夹。
思路：高清线稿提供精确轮廓 + 低清彩色图上色 -> 融合出清晰盾徽；
      icon 铺满、logo 黑字按字数均匀排布、left1 先放大锐化再缩小。"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os

SRC = r'C:\Users\Administrator\WorkBuddy\2026-11-25-16-57-07\tmp_um'
OUT = r'C:\Users\Administrator\Desktop\3'

# ---------- 步骤1: 融合生成清晰实心盾徽 ----------
line = Image.open(os.path.join(SRC, 'um_logo_white_vertical.png')).convert('RGBA')
line = line.crop((95, 0, 345, 290))          # 250x290 高清线稿盾徽
la = line.getchannel('A')                    # 精确轮廓
w, h = la.size

# 扫描线奇偶填充 -> 实心盾牌遮罩
fill = Image.new('L', (w, h), 0)
fp, ap = fill.load(), la.load()
for y in range(h):
    xs = [x for x in range(w) if ap[x, y] > 128]
    if len(xs) >= 2:
        for x in range(xs[0], xs[-1] + 1):
            fp[x, y] = 255

# 低清彩色图放大 -> 提供颜色
col = Image.open(os.path.join(SRC, 'um_logo_official.png')).convert('RGBA')
col = col.crop((0, 0, 44, 56)).resize((w, h), Image.LANCZOS)

# 彩色RGB + 实心遮罩 = 盾牌底色
crest = Image.merge('RGBA', (col.getchannel('R'), col.getchannel('G'),
                             col.getchannel('B'), fill))
# 线稿图案叠深色描边 -> 老虎/花/绶带更锐利
detail = Image.new('RGBA', (w, h), (30, 30, 60, 0))
detail.putalpha(la.point(lambda v: int(v * 0.55)))
crest.alpha_composite(detail)
crest = crest.resize((500, 580), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.2, percent=110, threshold=2))

# ---------- 步骤2: icon.png 铺满 100x100 ----------
H = 100
W = round(crest.width * H / crest.height)    # 约 86
icon = crest.resize((W, H), Image.LANCZOS)
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(icon, ((100 - W) // 2, 0), icon)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 盾徽 %dx%d 占比 %.1f%%' % (W, H, vis / 100))

# ---------- 步骤3: logo.png 1177x120 黑字按字数均匀排布 ----------
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 100
cw = round(crest.width * ch / crest.height)
canvas.paste(crest.resize((cw, ch), Image.LANCZOS), (20, 10),
             crest.resize((cw, ch), Image.LANCZOS))
text = '马来亚大学'
n = len(text)
font = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 92)
draw = ImageDraw.Draw(canvas)
step = 155                                    # 字数少 -> 字间距大
x0 = 190
for i, c in enumerate(text):
    bbox = draw.textbbox((0, 0), c, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    cx = x0 + i * step
    draw.text((cx - tw / 2, 60 - th / 2 - bbox[1]), c,
              font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120 %d字 间距%d 黑色' % (n, step))

# ---------- 步骤4: left1.jpg 先放大锐化再缩小 ----------
src = Image.open(r'C:\Users\Administrator\Desktop\4\left1.jpg').convert('RGB')
big = src.resize((src.width * 2, src.height * 2), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.4, percent=100, threshold=3))
small = big.resize((640, 500), Image.LANCZOS)
small = ImageEnhance.Contrast(small).enhance(1.02)
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500 (2x放大锐化后缩小)')

print('全部完成 ->', OUT)
