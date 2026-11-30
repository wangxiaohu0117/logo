# -*- coding: utf-8 -*-
"""巴黎贝尔维尔国立高等建筑学院(ENSA Paris-Belleville)图组制作。
官方标识为文字型 wordmark "énsa–pb"(用官网定制字体 paris-belleville 渲染, 黑色, 无盾徽)。
- icon.png: 两行字标(énsa / –pb)铺满100x100透明底
- logo.png: 1177x120, 左侧单行字标 + 右侧黑色中文校名, 按字数调字距
- left1.jpg: 640x500 彩色校园建筑外观照, 先放大锐化再缩回
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os

BASE = r'C:\Users\Administrator\WorkBuddy\2026-11-25-16-57-07\tmp_um\ensapb'
OUT = r'C:\Users\Administrator\Desktop\3\巴黎贝尔维尔国立高等建筑学院'
os.makedirs(OUT, exist_ok=True)

REG = os.path.join(BASE, 'paris-bellevilleWEB-Regular.ttf')
BOLD = os.path.join(BASE, 'paris-bellevilleWEB-Bold.ttf')
INK = (0, 0, 0, 255)


def tw(draw, s, font):
    b = draw.textbbox((0, 0), s, font=font)
    return b[2] - b[0], b[3] - b[1], b[1]


def render_wordmark(size, two_line=False):
    """渲染官方字标 énsa–pb 为紧贴内容的透明RGBA。énsa常规体, pb粗体。"""
    freg = ImageFont.truetype(REG, size)
    fbold = ImageFont.truetype(BOLD, size)
    probe = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    w1, h1, _ = tw(probe, 'énsa', freg)
    wdash, hdash, _ = tw(probe, '–', freg)
    w2, h2, _ = tw(probe, 'pb', fbold)
    if two_line:
        # 上行 énsa, 下行 –pb, 整体居中
        W = max(w1, wdash + 8 + w2)
        line = max(h1, h2)
        H = line * 2 + int(size * 0.06)
        im = Image.new('RGBA', (W + 12, H + 12), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text(((im.width - w1) / 2, 4 - _), 'énsa', font=freg, fill=INK)
        d.text(((im.width - (wdash + 8 + w2)) / 2, 4 + line - _), '–', font=freg, fill=INK)
        d.text(((im.width - (wdash + 8 + w2)) / 2 + wdash + 8, 4 + line - _), 'pb', font=fbold, fill=INK)
    else:
        gap = int(size * 0.04)
        W = w1 + gap + wdash + gap + w2
        H = max(h1, h2, hdash)
        im = Image.new('RGBA', (W + 12, H + 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        x = 6
        d.text((x, 8 - _), 'énsa', font=freg, fill=INK)
        x += w1 + gap
        d.text((x, 8 - _), '–', font=freg, fill=INK)
        x += wdash + gap
        d.text((x, 8 - _), 'pb', font=fbold, fill=INK)
    bbox = im.getbbox()
    return im.crop(bbox)


# ---------- 1. icon.png: 两行字标铺满 ----------
icon_wm = render_wordmark(150, two_line=True)
icon_wm = icon_wm.filter(ImageFilter.UnsharpMask(radius=1.2, percent=70, threshold=2))
w0, h0 = icon_wm.size
# 按较长边铺满到 ~96, 保持比例
scale = 96 / max(w0, h0)
W = round(w0 * scale); H = round(h0 * scale)
ic = icon_wm.resize((W, H), Image.LANCZOS)
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(ic, ((100 - W) // 2, (100 - H) // 2), ic)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 字标%dx%d 可见占比%.1f%%' % (W, H, vis / 100))

# ---------- 2. logo.png: 1177x120 左字标 + 右黑字 ----------
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
logo_wm = render_wordmark(120, two_line=False)
logo_wm = logo_wm.filter(ImageFilter.UnsharpMask(radius=1.0, percent=60, threshold=2))
wm0_w, wm0_h = logo_wm.size
ch = 60
cw = round(wm0_w * ch / wm0_h)
wm = logo_wm.resize((cw, ch), Image.LANCZOS)
canvas.paste(wm, (18, (120 - ch) // 2), wm)

text = '巴黎贝尔维尔国立高等建筑学院'   # 14字
n = len(text)
font = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 54)
draw = ImageDraw.Draw(canvas)
x0 = 18 + cw + 40
x1 = 1130
step = (x1 - x0) / (n - 1)
for i, c in enumerate(text):
    b = draw.textbbox((0, 0), c, font=font)
    cw2, ch2 = b[2] - b[0], b[3] - b[1]
    cx = x0 + i * step
    draw.text((cx - cw2 / 2, 60 - ch2 / 2 - b[1]), c, font=font, fill=INK)
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120 字标%dx%d 字数%d 字心%.0f->%.0f 间距%.1f' % (cw, ch, n, x0, x1, step))

# ---------- 3. left1.jpg: 彩色校园建筑外观照 ----------
src = Image.open(os.path.join(BASE, 'hub_photo.jpg')).convert('RGB')  # 956x640
crop = src.crop((110, 25, 870, 605))   # 760x580, 建筑+绿树+蓝天, 减底部车辆
# 先放大锐化再缩回(用户规范)
big = crop.resize((crop.width * 3, crop.height * 3), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.5, percent=110, threshold=3))
small = big.resize((640, 500), Image.LANCZOS)
small = ImageEnhance.Color(small).enhance(1.06)
small = ImageEnhance.Contrast(small).enhance(1.03)
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500 源', src.size, '裁切', (110, 25, 870, 605))
print('全部完成 ->', OUT)
