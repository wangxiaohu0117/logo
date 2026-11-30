# -*- coding: utf-8 -*-
"""按字符宽度分配弧长, 精确重建环形标志 (矢量级清晰)
每个字符径向朝外, 字符间留固定间隙."""
from PIL import Image
import numpy as np, math

word = Image.open('logo_black.png').convert('RGBA')
a=np.array(word.getchannel('A'))
colsum=(a>128).sum(axis=0)
runs=[];s=None
for x,v in enumerate(colsum):
    if v>0 and s is None:s=x
    elif v==0 and s is not None:runs.append((s,x-1));s=None
if s is not None:runs.append((s,len(colsum)-1))
chars=[]
for x0,x1 in runs:
    c=word.crop((x0,0,x1+1,word.height));bb=c.getbbox()
    chars.append(c.crop(bb) if bb else c)
N=len(chars)
print('字符数',N,'宽度',[c.width for c in chars])

# 字符按弧长比例分配角度; 目标字高Hc, 半径R使总周长≈字符总宽+间隙
S=1400;cx=cy=S/2
HC=200  # 环形字符高度(像素)
GAP=25  # 字符间隙
# 每字符缩放后的宽度
widths=[]
for ch in chars:
    sc=HC/ch.height
    widths.append(ch.width*sc)
total_w=sum(widths)+GAP*N
R=total_w/(2*math.pi)  # 周长=总宽
print('半径',round(R,1),'总宽',round(total_w,1))
out=Image.new('RGBA',(S,S),(0,0,0,0))
# 起点: 顶部 (-90度), 顺时针
theta=-90-180/N  # 让字符0居中在顶部附近
for i,ch in enumerate(chars):
    char_w=widths[i]
    # 字符中心角度: 从起点按累计弧长推进
    arc_before=sum(widths[:i])+GAP*i
    arc_center=arc_before+char_w/2
    theta_i=-90 + math.degrees(arc_center/R) - 180*(1)  # 调整使i=0在顶部
    # 简化: 直接让第一个字符中心在-90
    theta_i=-90 + math.degrees((arc_center - widths[0]/2)/R)
    rad=math.radians(theta_i)
    sc=HC/ch.height
    ch2=ch.resize((int(ch.width*sc),HC),Image.LANCZOS)
    # 字符头朝外: 顶部(θ=-90)不转; 右侧(θ=0)头朝右需转-90; PIL逆时针正 => rot=-(θ+90)
    rot=-(theta_i+90)
    ch2=ch2.rotate(rot,resample=Image.BICUBIC,expand=True,fillcolor=(0,0,0,0))
    px=cx+R*math.cos(rad)-ch2.width/2
    py=cy+R*math.sin(rad)-ch2.height/2
    out.alpha_composite(ch2,(int(px),int(py)))
bbox=out.getbbox();out=out.crop(bbox);out.save('ring_vector.png')
print('环形输出',out.size)
bg=Image.new('RGBA',out.size,(235,235,235,255));bg.alpha_composite(out)
v=bg.convert('RGB');v.thumbnail((360,360));v.save('pv_ring_vector3.png')
