from lib import *
import lib
def red_bg():
    a=np.linspace(0,1,RH)[:,None,None]; c1=np.array((70,10,16))[None,None,:]; c2=np.array((26,6,12))[None,None,:]
    im=Image.fromarray((c1+(c2-c1)*a).repeat(RW,axis=1).astype("uint8"))
    g=Image.new("RGB",(RW,RH),(0,0,0)); ImageDraw.Draw(g).ellipse([100,500,1000,1500],fill=(80,20,26)); im=ImageChops.add(im,g.filter(ImageFilter.GaussianBlur(220))); return im
_red=None
def bgf(kind):
    global _red
    if kind=="red":
        if _red is None: _red=red_bg()
        return _red.copy()
    return rbg()
def words_layout(text,hl,font,maxw,x0=70,y0=0,gap=1.25):
    dm=ImageDraw.Draw(Image.new("RGB",(10,10))); words=text.split(); hs=hl.split() if hl else []
    hidx=set()
    for i in range(len(words)-len(hs)+1):
        if hs and words[i:i+len(hs)]==hs: hidx=set(range(i,i+len(hs))); break
    sp=dm.textlength(" ",font=font); lines=[[]]; cur=0
    for i,w in enumerate(words):
        wl=dm.textlength(w,font=font)
        if cur+wl>maxw and lines[-1]: lines.append([]); cur=0
        lines[-1].append((i,w,wl)); cur+=wl+sp
    out=[]; y=y0; lh=int(font.size*gap)
    for ln in lines:
        tw=sum(w[2] for w in ln)+sp*(len(ln)-1); x=(RW-tw)/2
        for i,w,wl in ln: out.append((i,w,x,y,wl,i in hidx)); x+=wl+sp
        y+=lh
    return out,len(lines)*lh,hidx
