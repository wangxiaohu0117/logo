# -*- coding: utf-8 -*-
"""SVG 渲染器（增强版）: 支持 polygon 元素 + path 的 M/L/H/V/C/S/Z 及小写相对命令。
用于把 ENSAP Bordeaux 官方 ensap-logo-black.svg 矢量渲染为任意分辨率透明 PNG。"""
import re
from PIL import Image, ImageDraw

TOKEN_RE = re.compile(r'[MmLlHhVvCcSsQqTtZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?')


def bezier3(p0, p1, p2, p3, n=20):
    x0, y0 = p0; x1, y1 = p1; x2, y2 = p2; x3, y3 = p3
    out = []
    for k in range(1, n + 1):
        t = k / n; mt = 1 - t
        px = mt**3*x0 + 3*mt*mt*t*x1 + 3*mt*t*t*x2 + t**3*x3
        py = mt**3*y0 + 3*mt*mt*t*y1 + 3*mt*t*t*y2 + t**3*y3
        out.append((px, py))
    return out


def parse_path(d):
    tokens = TOKEN_RE.findall(d)
    subs, cur = [], []
    i = 0; x = y = 0.0; sx = sy = 0.0; cmd = None
    last_ctrl = None   # 用于 S 命令的反射控制点
    while i < len(tokens):
        t = tokens[i]
        if t.isalpha():
            cmd = t; i += 1
            if cmd in 'Zz':
                if cur: subs.append(cur[:]); cur = []
                x, y = sx, sy
                last_ctrl = None
                continue
        if cmd is None:
            i += 1; continue
        rel = cmd.islower(); up = cmd.upper()
        if up == 'M':
            nx = float(tokens[i]); ny = float(tokens[i+1]); i += 2
            if rel: nx += x; ny += y
            if cur: subs.append(cur[:]); cur = []
            x, y = nx, ny; sx, sy = x, y
            cur.append((x, y))
            cmd = 'l' if rel else 'L'; last_ctrl = None
        elif up == 'L':
            nx = float(tokens[i]); ny = float(tokens[i+1]); i += 2
            if rel: nx += x; ny += y
            x, y = nx, ny; cur.append((x, y)); last_ctrl = None
        elif up == 'H':
            nx = float(tokens[i]); i += 1
            if rel: nx += x
            x = nx; cur.append((x, y)); last_ctrl = None
        elif up == 'V':
            ny = float(tokens[i]); i += 1
            if rel: ny += y
            y = ny; cur.append((x, y)); last_ctrl = None
        elif up == 'C':
            x1 = float(tokens[i]); y1 = float(tokens[i+1])
            x2 = float(tokens[i+2]); y2 = float(tokens[i+3])
            x3 = float(tokens[i+4]); y3 = float(tokens[i+5]); i += 6
            if rel:
                x1 += x; y1 += y; x2 += x; y2 += y; x3 += x; y3 += y
            cur.extend(bezier3((x, y), (x1, y1), (x2, y2), (x3, y3)))
            last_ctrl = (x2, y2); x, y = x3, y3
        elif up == 'S':
            x2 = float(tokens[i]); y2 = float(tokens[i+1])
            x3 = float(tokens[i+2]); y3 = float(tokens[i+3]); i += 4
            if rel:
                x2 += x; y2 += y; x3 += x; y3 += y
            if last_ctrl:
                x1 = 2*x - last_ctrl[0]; y1 = 2*y - last_ctrl[1]
            else:
                x1, y1 = x, y
            cur.extend(bezier3((x, y), (x1, y1), (x2, y2), (x3, y3)))
            last_ctrl = (x2, y2); x, y = x3, y3
        elif up == 'Q':  # 二次贝塞尔转三次
            qx = float(tokens[i]); qy = float(tokens[i+1])
            x3 = float(tokens[i+2]); y3 = float(tokens[i+3]); i += 4
            if rel: qx += x; qy += y; x3 += x; y3 += y
            x1 = x + 2.0/3*(qx-x); y1 = y + 2.0/3*(qy-y)
            x2 = x3 + 2.0/3*(qx-x3); y2 = y3 + 2.0/3*(qy-y3)
            cur.extend(bezier3((x, y), (x1, y1), (x2, y2), (x3, y3)))
            last_ctrl = (x2, y2); x, y = x3, y3
        else:
            i += 1
    if cur: subs.append(cur)
    return subs


def render(svg_path, out_png, scale=10, color=(29, 29, 27, 255), padding=4):
    s = open(svg_path, encoding='utf-8').read()
    m = re.search(r'viewBox="\s*[\d.]+\s+[\d.]+\s+([\d.]+)\s+([\d.]+)"', s)
    if not m:
        m = re.search(r'width="([\d.]+)"\s+height="([\d.]+)"', s)
    vw, vh = float(m.group(1)), float(m.group(2))
    W = int(vw*scale)+padding*2; H = int(vh*scale)+padding*2
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # polygon 元素
    for pts_s in re.findall(r'<polygon[^>]*points="([^"]+)"', s):
        nums = [float(v) for v in re.findall(r'[-+]?\d*\.\d+|[-+]?\d+', pts_s)]
        pts = [(nums[k]*scale+padding, nums[k+1]*scale+padding) for k in range(0, len(nums), 2)]
        if len(pts) >= 3: draw.polygon(pts, fill=color)
    # path 元素
    for d in re.findall(r'<path[^>]*\sd="([^"]+)"', s):
        for sub in parse_path(d):
            if len(sub) < 3: continue
            pts = [(px*scale+padding, py*scale+padding) for px, py in sub]
            draw.polygon(pts, fill=color)
    img.save(out_png)
    return img, img.getbbox()


if __name__ == '__main__':
    img, bbox = render('ensap-logo-black.svg', 'ensap_wordmark.png', scale=6)
    print('画布', img.size, 'bbox', bbox)
    c = img.crop(bbox); print('裁切后', c.size)
    bg = Image.new('RGBA', c.size, (255, 255, 255, 255)); bg.alpha_composite(c)
    bg.convert('RGB').save('view_wordmark.png')
