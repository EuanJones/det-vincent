# 用法：在專案根目錄執行 python3 source/scripts/logo_pixel.py；由 logo_orig.png 重畫 320/200/120/80 格像素 logo（古銅金屬）。
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
src=Image.open('source/raw/logo_orig.png').convert('RGBA')
A=np.array(src)[...,3].astype(float)/255
RGBA=np.array(src)
LUM=RGBA[...,0]*.3+RGBA[...,1]*.59+RGBA[...,2]*.11
FILL=((RGBA[...,3]>128)&(LUM>90)).astype(np.uint8)*255
def sil(cols,thr=None):
    thr=thr or (.36 if cols>250 else .24 if cols>150 else .14)
    minsz=10 if cols>200 else 4
    rows=round(cols*src.height/src.width)
    a=np.array(Image.fromarray(FILL).resize((cols,rows),Image.BOX)).astype(float)/255
    m=a>=thr
    lab,n=ndi.label(m,structure=np.ones((3,3)))
    sz=ndi.sum(m,lab,range(1,n+1))
    for i,s in enumerate(sz,1):
        if s<minsz: m[lab==i]=False
    holes=ndi.binary_fill_holes(m)&~m
    lab,n=ndi.label(holes)
    for i in range(1,n+1):
        if (lab==i).sum()<=3: m[lab==i]=True
    return m
OUT=(0x14,0x0b,0x06)
BANDS=[(0.00,(0xf2,0xdb,0xa8)),(0.09,(0xdc,0xae,0x68)),(0.30,(0xb0,0x78,0x34)),(0.50,(0x8a,0x56,0x24)),
       (0.58,(0xa8,0x6e,0x2e)),(0.70,(0xcf,0x9a,0x56)),(0.86,(0x7a,0x4a,0x22))]
HI=(0xfd,0xee,0xc4); LO=(0x4e,0x2a,0x12)
def lerp_idx(t):
    i=0
    for k,(s,_) in enumerate(BANDS):
        if t>=s:i=k
    return i
def make(cols,orad,path):
    fill=sil(cols); rows=fill.shape[0]
    cross=ndi.generate_binary_structure(2,1)
    m=ndi.binary_dilation(fill,structure=cross,iterations=orad)
    out=m&~fill
    ys,xs=np.nonzero(fill)
    y0,y1=ys.min(),ys.max()
    img=np.zeros((rows+0,cols,4),np.uint8)
    img[out]=OUT+(255,)
    for y,x in zip(ys,xs):
        t=(y-y0)/(y1-y0+1)
        k=lerp_idx(t)
        # 帶與帶交界用棋盤抖動，讓金屬反光比較柔
        if k+1<len(BANDS) and (BANDS[k+1][0]-t)*(y1-y0+1)<1.0 and (x+y)%2==0: k+=1
        c=BANDS[k][1]
        up=not fill[y-1,x] if y>0 else True
        lf=not fill[y,x-1] if x>0 else True
        dn=not fill[y+1,x] if y<rows-1 else True
        rt=not fill[y,x+1] if x<cols-1 else True
        if (up or lf) and not (dn or rt): c=HI if k in(0,1,2) else tuple(min(255,int(v*1.25)) for v in c)
        elif (dn or rt) and not (up or lf): c=tuple(int(v*.72) for v in c)
        img[y,x]=c+(255,)
    Image.fromarray(img).save(path)
    big=Image.fromarray(img).resize((cols*4,rows*4),Image.NEAREST)
    bg=Image.new('RGBA',big.size,(18,30,38,255)); bg.alpha_composite(big); bg.save(path.replace('.png','_prev.png'))
    print(path,cols,rows)
make(320,2,'assets/logo.png')
make(120,1,'assets/logo_s.png')
make(200,1,'assets/logo_m.png')
make(80,1,'assets/logo_t.png')
