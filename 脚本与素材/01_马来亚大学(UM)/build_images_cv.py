# -*- coding: utf-8 -*-
"""用 OpenCV 高清线稿引导重建 + 高质量重采样生成三张图到桌面3。
关键: 彩色低清盾徽上采样后, 用高清线稿 alpha 做保边引导, 得到锐利清晰盾徽。"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os

SRC = r'C:\Users\Administrator\WorkBuddy\2026-11-25-16-57-07\tmp_um'
OUT = r'C:\Users\Administrator\Desktop\3'
SCALE = 6  # 超采样倍数, 先在超高分辨率做再缩小

def guided_filter(guide, src, radius=8, eps=1e-3):
    """边缘引导滤波: 让src的颜色沿guide(高清结构)平滑, 保留锐利边缘"""
    guide = guide.astype(np.float32) / 255.0
    src = src.astype(np.float32) / 255.0
    mean_g = cv2.boxFilter(guide, -1, (radius, radius))
    mean_s = cv2.boxFilter(src, -1, (radius, radius))
    corr_gg = cv2.boxFilter(guide * guide, -1, (radius, radius))
    corr_gs = cv2.boxFilter(guide * src, -1, (radius, radius))
    var_g = corr_gg - mean_g * mean_g
    cov_gs = corr_gs - mean_g * mean_s
    a = cov_gs / (var_g + eps)
    b = mean_s - a * mean_g
    mean_a = cv2.boxFilter(a, -1, (radius, radius))
    mean_b = cv2.boxFilter(b, -1, (radius, radius))
    out = mean_a * guide + mean_b
    return np.clip(out * 255, 0, 255).astype(np.uint8)

# ---------- 1. 高清线稿 alpha (250x290) ----------
line = cv2.imread(os.path.join(SRC, 'um_logo_white_vertical.png'), cv2.IMREAD_UNCHANGED)
la = line[0:290, 95:345, 3]              # 精确轮廓
h, w = la.shape

# 扫描线奇偶填充 -> 实心盾牌遮罩
filled = np.zeros((h, w), np.uint8)
for y in range(h):
    xs = np.where(la[y] > 128)[0]
    if len(xs) >= 2:
        filled[y, xs[0]:xs[-1] + 1] = 255

# 线稿图案(内部细节): alpha在图案处较高, 用于叠加描边
pattern = la.astype(np.float32) / 255.0

# ---------- 2. 低清彩色图上采样 ----------
col = cv2.imread(os.path.join(SRC, 'um_logo_official.png'), cv2.IMREAD_UNCHANGED)
col_crop = col[0:56, 0:44, :3]           # BGR 44x56
# 高质量上采样到线稿尺寸
col_up = cv2.resize(col_crop, (w, h), interpolation=cv2.INTER_CUBIC)

# CLAHE 局部对比度增强: 提升颜色鲜明度与边缘对比
lab = cv2.cvtColor(col_up, cv2.COLOR_BGR2LAB)
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4))
lab[:, :, 0] = clahe.apply(lab[:, :, 0])
col_up = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

# 用高清线稿做引导滤波, 让颜色贴合清晰轮廓 (分别在B/G/R通道)
for c in range(3):
    col_up[:, :, c] = guided_filter(la, col_up[:, :, c], radius=6, eps=0.002)

# ---------- 3. 合成: 彩色 + 实心遮罩 + 线稿描边 ----------
rgba = np.zeros((h, w, 4), np.uint8)
rgba[:, :, :3] = col_up
rgba[:, :, 3] = filled
crest = Image.fromarray(cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA))

# 叠加高清线稿的深色描边细节 (老虎/花/绶带), 提升图案锐利度
detail = Image.new('RGBA', (w, h), (25, 25, 55, 0))
alpha_detail = Image.fromarray((pattern * 0.6 * 255).astype(np.uint8))
detail.putalpha(alpha_detail)
crest.alpha_composite(detail)

# ---------- 4. 超采样放大 + 自适应锐化 ----------
crest_big = crest.resize((w * SCALE, h * SCALE), Image.LANCZOS)
crest_big = crest_big.filter(ImageFilter.UnsharpMask(radius=1.5, percent=140, threshold=2))

# ---------- 5. icon.png 铺满 ----------
H = 100
W = round(crest_big.width * H / crest_big.height)
icon = crest_big.resize((W, H), Image.LANCZOS)
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(icon, ((100 - W) // 2, 0), icon)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 盾徽 %dx%d 占比 %.1f%%' % (W, H, vis / 100))

# ---------- 6. logo.png ----------
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 100
cw = round(crest_big.width * ch / crest_big.height)
cr = crest_big.resize((cw, ch), Image.LANCZOS)
canvas.paste(cr, (20, 10), cr)
text = '马来亚大学'
n = len(text)
font = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 92)
draw = ImageDraw.Draw(canvas)
step = 155
x0 = 190
for i, c in enumerate(text):
    bbox = draw.textbbox((0, 0), c, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    cx = x0 + i * step
    draw.text((cx - tw / 2, 60 - th / 2 - bbox[1]), c,
              font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120 黑字间距%d' % step)

# ---------- 7. left1.jpg ----------
src = Image.open(r'C:\Users\Administrator\Desktop\4\left1.jpg').convert('RGB')
big = src.resize((src.width * 3, src.height * 3), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=130, threshold=3))
small = big.resize((640, 500), Image.LANCZOS)
small = ImageEnhance.Contrast(small).enhance(1.03)
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500')
print('完成 ->', OUT)
