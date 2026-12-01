# -*- coding: utf-8 -*-
"""彩色 SVG 渲染：逐 path 读取 fill 属性（支持 M/L/H/V/C/S/Q/Z、polygon）。"""
import re
from PIL import Image, ImageDraw
from svg_render_full import parse_path

COLOR_MAP = {
    'black': (0, 0, 0, 255),
    '#009E3D': (0, 158, 61, 255),
    '#E30613': (227, 6, 19, 255),
    '#FED500': (254, 213, 0, 255),
}


def hex_color(s, default=(0, 0, 0, 255)):
    s = (s or '').strip()
    if s in COLOR_MAP:
        return COLOR_MAP[s]
    if s.startswith('#'):
        h = s[1:]
        if len(h) == 6:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
    return default


def render_color(svg_path, out_png, scale=14, padding=4, force_black=False):
    s = open(svg_path, encoding='utf-8').read()
    m = re.search(r'viewBox="\s*[\d.]+\s+[\d.]+\s+([\d.]+)\s+([\d.]+)"', s)
    if not m:
        m = re.search(r'width="([\d.]+)"\s+height="([\d.]+)"', s)
    vw, vh = float(m.group(1)), float(m.group(2))
    W, H = int(vw * scale) + padding * 2, int(vh * scale) + padding * 2
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # polygon 元素（带 fill）
    for tag in re.findall(r'<polygon[^>]*>', s):
        pm = re.search(r'points="([^"]+)"', tag)
        fm = re.search(r'fill="([^"]+)"', tag)
        if not pm:
            continue
        nums = [float(v) for v in re.findall(r'[-+]?\d*\.\d+|[-+]?\d+', pm.group(1))]
        pts = [(nums[k] * scale + padding, nums[k + 1] * scale + padding)
               for k in range(0, len(nums), 2)]
        col = (0, 0, 0, 255) if force_black else hex_color(fm.group(1) if fm else None)
        if len(pts) >= 3:
            draw.polygon(pts, fill=col)

    # path 元素（带 fill）——保留原始 fill 顺序
    for tag in re.findall(r'<path[^>]*>', s):
        dm = re.search(r'\sd="([^"]+)"', tag)
        fm = re.search(r'fill="([^"]+)"', tag)
        if not dm:
            continue
        col = (0, 0, 0, 255) if force_black else hex_color(fm.group(1) if fm else None)
        for sub in parse_path(dm.group(1)):
            if len(sub) < 3:
                continue
            pts = [(px * scale + padding, py * scale + padding) for px, py in sub]
            draw.polygon(pts, fill=col)

    img.save(out_png)
    return img, img.getbbox()


if __name__ == '__main__':
    for name in ['logo', 'logo_icon']:
        img, bbox = render_color(name + '.svg', name + '_color.png', scale=14)
        c = img.crop(bbox)
        print(name, 'canvas', img.size, 'bbox', bbox, 'cropped', c.size)
        bg = Image.new('RGBA', c.size, (255, 255, 255, 255))
        bg.alpha_composite(c)
        bg.convert('RGB').save('view_' + name + '.png')
