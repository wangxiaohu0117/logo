# -*- coding: utf-8 -*-
"""巴黎高等视听制作学院 ESRA 三图生成脚本
icon.png 100x100 RGBA / logo.png 1177x120 RGBA / left1.jpg 640x500 RGB
规范: 标志文字黑色; icon尽量铺满; logo右侧校名按字数均匀字距; 先放大锐化再缩小。
素材来自 esra.edu 官方: Logo-ESRA-transparent.webp / Photo-Campus-ESRA-Paris.webp
"""
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import os

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = r'C:\Users\Administrator\Desktop\3\巴黎高等视听制作学院'
os.makedirs(OUT, exist_ok=True)
FONT = r'C:\Windows\Fonts\msyhbd.ttc'

# ---------- 1. icon.png: 官方ESRA标志(黑化字+三色条)按宽度铺满 ----------
ic = Image.open(os.path.join(BASE, 'esra_smart.png')).convert('RGBA')
# 超采样放大锐化后再缩到目标, 保证清晰
iw, ih = ic.size
ic_big = ic.resize((iw*5, ih*5), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.4, percent=130, threshold=2))
W = 98
H = round(ic_big.height * W / ic_big.width)
if H > 98:
    H = 98
    W = round(ic_big.width * H / ic_big.height)
ic2 = ic_big.resize((W, H), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=0.7, percent=80, threshold=2))
canvas = Image.new('RGBA', (100, 100), (0, 0, 0, 0))
canvas.paste(ic2, ((100-W)//2, (100-H)//2), ic2)
canvas.save(os.path.join(OUT, 'icon.png'))
vis = sum(1 for p in canvas.getdata() if p[3] > 0)
print('icon.png 100x100 图形%dx%d 可见占比%.1f%%' % (W, H, vis/100.0))

# ---------- 2. logo.png: 左侧官方字标 + 右侧中文校名黑字 ----------
word = Image.open(os.path.join(BASE, 'esra_smart.png')).convert('RGBA')
w0, h0 = word.size
canvas = Image.new('RGBA', (1177, 120), (0, 0, 0, 0))
ch = 92
cw = round(w0 * ch / h0)
wm = word.resize((cw*3, ch*3), Image.LANCZOS).filter(
    ImageFilter.UnsharpMask(radius=1.0, percent=90, threshold=2)).resize((cw, ch), Image.LANCZOS)
canvas.paste(wm, (8, (120-ch)//2), wm)
print('左侧字标', cw, 'x', ch, '右缘', 8+cw)

text = '巴黎高等视听制作学院'   # 10字
# 对齐参照样例视觉密度: 字高约92px, 字心均分, 两侧留白均衡
x0, x1 = 205, 1100
n = len(text)
step = (x1 - x0) / (n - 1)
size = 92
font = ImageFont.truetype(FONT, size)
d = ImageDraw.Draw(canvas)
for i, ch_ in enumerate(text):
    cx = x0 + i * step
    tw = d.textlength(ch_, font=font)
    d.text((cx - tw/2, (120-size)//2 - 4), ch_, font=font, fill=(0, 0, 0, 255))
canvas.save(os.path.join(OUT, 'logo.png'))
print('logo.png 1177x120 字心%d→%d 间距%.1f 字号%d' % (x0, x1, step, size))

# ---------- 3. left1.jpg: 埃菲尔铁塔 + 秋叶 + 城市天际线 ----------
src = Image.open(os.path.join(BASE, 'Photo-Campus-ESRA-Paris.webp')).convert('RGB')
sw, sh = src.size
crop = src.crop((0, 260, sw, 260+430))   # C_low方案: 保留塔身+塔基+秋叶+城市
# 3倍放大锐化 -> 缩回 -> 补锐化
big = crop.resize((640*3, 500*3), Image.LANCZOS)
big = big.filter(ImageFilter.UnsharpMask(radius=1.6, percent=140, threshold=2))
small = big.resize((640, 500), Image.LANCZOS)
small = small.filter(ImageFilter.UnsharpMask(radius=0.7, percent=100, threshold=2))
small.save(os.path.join(OUT, 'left1.jpg'), quality=95)
print('left1.jpg 640x500 源%d x %d 裁切(top=260,h=430)' % (sw, sh))
print('DONE ->', OUT)
