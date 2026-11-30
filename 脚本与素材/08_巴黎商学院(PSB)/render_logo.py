import re
from PIL import Image, ImageDraw
import svg_render_full as sr

def render_svg(fn, scale, out, fill=(29,29,27,255), pad=6):
    s=open(fn,encoding='utf-8').read()
    vb=re.search(r'viewBox="([^"]+)"',s).group(1)
    x0,y0,x1,y1=[float(v) for v in vb.replace(',',' ').split()]
    W=int((x1-x0)*scale)+pad*2; H=int((y1-y0)*scale)+pad*2
    img=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    def tx(px,py): return ((px-x0)*scale+pad, (py-y0)*scale+pad)
    n=0
    for dd in re.findall(r'<path[^>]*\sd="([^"]+)"',s):
        for sub in sr.parse_path(dd):
            if len(sub)<3: continue
            d.polygon([tx(px,py) for px,py in sub], fill=fill); n+=1
    for pts_s in re.findall(r'<polygon[^>]*points="([^"]+)"',s):
        nums=[float(v) for v in re.findall(r'[-+]?\d*\.\d+|[-+]?\d+',pts_s)]
        pts=[tx(nums[k],nums[k+1]) for k in range(0,len(nums),2)]
        if len(pts)>=3: d.polygon(pts,fill=fill); n+=1
    bbox=img.getbbox()
    if bbox: img=img.crop(bbox)
    img.save(out)
    print(fn,'->',out,img.size,'subpaths',n)
    return img

render_svg('theme_logo.svg',8,'theme_black.png')
render_svg('logo_bleu.svg',4,'logo_black.png')
