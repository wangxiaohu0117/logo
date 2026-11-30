# -*- coding: utf-8 -*-
"""最终方案: 人工版纯色盾徽(干净配色) + 高清线稿精确alpha(锐利边缘) 融合。
用高清线稿重定义边缘, 消除人工版100px的锯齿, 得到纯色块且锐利的盾徽。"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os

SRC = r'C:\Users\Administrator\WorkBuddy\2026-11-25-16-57-07\tmp_um'
OUT = r'C:\Users\Administrator\Desktop\3'
TARGET_W, TARGET_H = 300, 375   # 高清工作尺寸

# ---------- 1. 人工版纯色盾徽 (83x98, 配色干净) ----------
human = Image.open(r'C:\Users\Administrator\Desktop\4\icon.png').convert('RGBA')
human = human.crop(human.getbbox())          # 83x98 纯色盾徽
# 上采样到工作尺寸
human_big = human.resize((TARGET_W, TARGET_H), Image.LANCZOS)
ha = np.array(human_big)

# ---------- 2. 高清线稿精确轮廓 ----------
line = cv2.imread(os.path.join(SRC, 'um_logo_white_vertical.png'), cv2.IMREAD_UNCHANGED)
la_full = line[0:290, 95:345, 3]
ys, xs = np.where(la_full > 128)
la_crop = la_full[ys.min():ys.max()+1, xs.min():xs.max()+1]   # 222x278 精确盾徽
# 缩放到工作尺寸
la = cv2.resize(la_crop, (TARGET_W, TARGET_H), interpolation=cv2.INTER_AREA)

# ---------- 3. 扫描线填充生成实心盾牌遮罩 ----------
filled = np.zeros((TARGET_H, TARGET_W), np.uint8)
for y in range(TARGET_H):
    xx = np.where(la[y] > 128)[0]
    if len(xx) >= 2:
        # 盾形被内部横线分割, 取整体左右边界填充
        filled[y, xx[0]:xx[-1]+1] = 255
# 形态学轻微平滑边缘
kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
filled = cv2.morphologyEx(filled, cv2.MORPH_CLOSE, kernel)

# ---------- 4. 用线稿alpha锐利化人工版颜色 ----------
# 人工版颜色已经干净, 只需用高清线稿的alpha重建边缘
# 取人工版颜色, alpha用高清线稿精确轮廓
# ha 来自PIL, 通道顺序是正确的 RGB, 直接组合即可, 不做BGR->RGB转换
rgba = np.zeros((TARGET_H, TARGET_W, 4), np.uint8)
rgba[:, :, 0] = ha[:, :, 0]   # R
rgba[:, :, 1] = ha[:, :, 1]   # G
rgba[:, :, 2] = ha[:, :, 2]   # B
rgba[:, :, 3] = filled
crest = Image.fromarray(rgba)

# 叠加线稿细节: 用高清线稿的图案轮廓增强老虎/花/绶带边缘
# 线稿alpha在图案线条处高, 用它做轻微的暗色描边提升锐利度
pattern = la.astype(np.float32) / 255.0
detail = Image.new('RGBA', (TARGET_W, TARGET_H), (20, 20, 50, 0))
detail.putalpha(Image.fromarray((pattern * 0.35 * 255).astype(np.uint8)))
crest.alpha_composite(detail)

# ---------- 5. 锐化 ----------
crest = crest.filter(ImageFilter.UnsharpMask(radius=1.2, percent=120, threshold=2))

# ---------- 6. icon.png 铺满 ----------
H = 100
W = round(TARGET_W * H / TARGET_H)     # 80
icon = crest.resize((W, H), Image.LANCZOS)
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(icon, ((100 - W) // 2, 0), icon)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 盾徽 %dx%d 占比 %.1f%%' % (W, H, vis/100))

# ---------- 7. logo.png ----------
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 100
cw = round(TARGET_W * ch / TARGET_H)
cr = crest.resize((cw, ch), Image.LANCZOS)
canvas.paste(cr, (20, 10), cr)
text = '马来亚大学'; n = len(text)
font = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 92)
draw = ImageDraw.Draw(canvas)
step = 155
x0 = 190
for i, c in enumerate(text):
    bbox = draw.textbbox((0, 0), c, font=font)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    cx = x0 + i*step
    draw.text((cx-tw/2, 60-th/2-bbox[1]), c, font=font, fill=(0,0,0,255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 完成')

# ---------- 8. left1.jpg ----------
src = Image.open(r'C:\Users\Administrator\Desktop\4\left1.jpg').convert('RGB')
big = src.resize((src.width*3, src.height*3), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=130, threshold=3))
small = big.resize((640,500), Image.LANCZOS)
small = ImageEnhance.Contrast(small).enhance(1.03)
small.save(os.path.join(OUT,'left1.jpg'), quality=95)
print('left1.jpg 完成')
print('全部完成')
