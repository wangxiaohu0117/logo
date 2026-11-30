# -*- coding: utf-8 -*-
"""极简SVG路径渲染器: 支持 M/L/H/V/C/Z, 用Pillow绘制填充路径。
把ESIEA官方logo的SVG矢量路径渲染为任意分辨率透明PNG。"""
import re
from PIL import Image, ImageDraw


def parse_path(d):
    """解析path的d属性为若干子路径(每个是点列表), 处理相对命令。"""
    tokens = re.findall(r'[MmLlHhVvCcZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?', d)
    subpaths = []
    cur = []
    i = 0
    x = y = 0.0
    sx = sy = 0.0
    cmd = None
    while i < len(tokens):
        t = tokens[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd in 'Zz':
                if cur:
                    subpaths.append(cur[:])
                    cur = []
                x, y = sx, sy
                continue
        if cmd is None:
            i += 1
            continue
        rel = cmd.islower()
        up = cmd.upper()
        if up == 'M':
            nx = float(tokens[i]); ny = float(tokens[i+1]); i += 2
            if rel: nx += x; ny += y
            if cur:
                subpaths.append(cur[:])
                cur = []
            x, y = nx, ny
            sx, sy = x, y
            cur.append((x, y))
            cmd = 'l' if rel else 'L'   # 后续数字作为L
        elif up == 'L':
            nx = float(tokens[i]); ny = float(tokens[i+1]); i += 2
            if rel: nx += x; ny += y
            x, y = nx, ny
            cur.append((x, y))
        elif up == 'H':
            nx = float(tokens[i]); i += 1
            if rel: nx += x
            x = nx
            cur.append((x, y))
        elif up == 'V':
            ny = float(tokens[i]); i += 1
            if rel: ny += y
            y = ny
            cur.append((x, y))
        elif up == 'C':
            x1 = float(tokens[i]); y1 = float(tokens[i+1])
            x2 = float(tokens[i+2]); y2 = float(tokens[i+3])
            x3 = float(tokens[i+4]); y3 = float(tokens[i+5]); i += 6
            if rel:
                x1 += x; y1 += y; x2 += x; y2 += y; x3 += x; y3 += y
            # 三次贝塞尔采样
            x0, y0 = x, y
            for k in range(1, 17):
                t3 = k/16.0
                mt = 1-t3
                px = mt**3*x0 + 3*mt*mt*t3*x1 + 3*mt*t3*t3*x2 + t3**3*x3
                py = mt**3*y0 + 3*mt*mt*t3*y1 + 3*mt*t3*t3*y2 + t3**3*y3
                cur.append((px, py))
            x, y = x3, y3
        else:
            i += 1
    if cur:
        subpaths.append(cur)
    return subpaths


def render(svg_path, out_png, scale=10, color=(54, 169, 225, 255), padding=4):
    s = open(svg_path, encoding='utf-8').read()
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s)
    vw, vh = float(m.group(1)), float(m.group(2))
    ds = re.findall(r'd="([^"]+)"', s)
    W, H = int(vw*scale)+padding*2, int(vh*scale)+padding*2
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for d in ds:
        for sub in parse_path(d):
            if len(sub) < 3:
                continue
            pts = [(px*scale+padding, py*scale+padding) for px, py in sub]
            draw.polygon(pts, fill=color)
    img.save(out_png)
    # 返回实际内容bbox
    return img, img.getbbox()


if __name__ == '__main__':
    img, bbox = render('Group-13.svg', 'esiea_wordmark.png', scale=12)
    print('渲染画布', img.size, '内容bbox', bbox)
    # 裁切到内容并预览
    c = img.crop(bbox)
    print('裁切后', c.size)
    bg = Image.new('RGBA', c.size, (255,255,255,255))
    bg.alpha_composite(c)
    bg.convert('RGB').save('view_wordmark.png')
