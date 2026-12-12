import io, os, sys, math, json, subprocess, urllib.request, zipfile
import cairosvg, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
ROOT=os.environ.get("LL_ROOT","/home/claude/s"); FFMPEG=os.environ.get("LL_FFMPEG","ffmpeg")
FONTS=f"{ROOT}/fonts"; ICONS=f"{ROOT}/icons"; AUDIO=f"{ROOT}/audio"; OUT=f"{ROOT}/out"
for d in (FONTS,ICONS,AUDIO,OUT): os.makedirs(d,exist_ok=True)
def dl(url,dest):
    if os.path.exists(dest) and os.path.getsize(dest)>0: return True
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=60); open(dest,"wb").write(r.read()); return True
    except Exception: return False
def ensure_assets():
    G="https://raw.githubusercontent.com/google/fonts/main/ofl/"
    for p in ["russoone/RussoOne-Regular.ttf","bebasneue/BebasNeue-Regular.ttf","spacemono/SpaceMono-Bold.ttf","poppins/Poppins-Bold.ttf","poppins/Poppins-Regular.ttf","poppins/Poppins-SemiBold.ttf"]: dl(G+p,f"{FONTS}/{os.path.basename(p)}")
    for n in "git github python javascript react vuedotjs nextdotjs vercel figma html5 css linux claude googlegemini anthropic facebook upwork fiverr googlechrome nodedotjs cplusplus producthunt ycombinator".split(): dl(f"https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{n}.svg",f"{ICONS}/{n}.svg")
    if not os.path.exists(f"{ROOT}/logo.png") or not os.path.exists(f"{AUDIO}/hitslab-soft-background-626448.mp3"):
        z=f"{ROOT}/el.zip"
        if dl("https://raw.githubusercontent.com/ar0rafi99/logicloom-social/main/editing%20elements%20(2).zip",z):
            with zipfile.ZipFile(z) as zf:
                for n in zf.namelist():
                    b=os.path.basename(n)
                    if b=="my logo.png": open(f"{ROOT}/logo.png","wb").write(zf.read(n))
                    elif b.endswith(".mp3") and "(1)" not in b: open(f"{AUDIO}/{b}","wb").write(zf.read(n))
ensure_assets()
def FT(n,s): return ImageFont.truetype(f"{FONTS}/{n}",s)
RUSSO="RussoOne-Regular.ttf"; BEBAS="BebasNeue-Regular.ttf"; MONO="SpaceMono-Bold.ttf"; PB="Poppins-Bold.ttf"; PS="Poppins-SemiBold.ttf"; PR="Poppins-Regular.ttf"
BG1=(6,11,20); BG2=(10,26,38); TEAL=(20,227,198); GOLD=(240,190,80); WHITE=(240,244,248); SILVER=(160,172,186); CARD=(14,24,38); RED=(255,95,86); GREEN=(80,220,120)
LOGO=Image.open(f"{ROOT}/logo.png").convert("RGBA")
BRAND={"git":"#F05032","github":"#0d1117","python":"#3776AB","javascript":"#F7DF1E","react":"#61DAFB","vuedotjs":"#4FC08D","nextdotjs":"#000000","vercel":"#000000","figma":"#F24E1E","html5":"#E34F26","css":"#1572B6","linux":"#000000","claude":"#D97757","googlegemini":"#8E75B2","anthropic":"#000000","facebook":"#1877F2","upwork":"#14A800","fiverr":"#1DBF73","googlechrome":"#4285F4","nodedotjs":"#339933","cplusplus":"#00599C","producthunt":"#DA552F","ycombinator":"#F0652F"}
DARKTILE={"react","vuedotjs"}
_ic={}
def icon(name,size,color=None):
    k=(name,size,color)
    if k in _ic: return _ic[k]
    p=f"{ICONS}/{name}.svg"
    if not os.path.exists(p): _ic[k]=None; return None
    svg=open(p).read().replace("<svg ",f"<svg fill='{color or BRAND.get(name,'#ffffff')}' ",1)
    im=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=size,output_height=size))).convert("RGBA"); _ic[k]=im; return im
def tile(im,xy,size,name,label=None):
    d=ImageDraw.Draw(im); x,y=xy; dark=name in DARKTILE
    d.rounded_rectangle([x,y,x+size,y+size],radius=int(size*.22),fill=(18,30,46) if dark else (240,244,248))
    ic=icon(name,int(size*.6)) if name else None
    if ic: im.paste(ic,(x+int(size*.2),y+int(size*.2)),ic)
    else: d.text((x+size/2,y+size/2),(label or "?")[:1].upper(),font=FT(RUSSO,int(size*.5)),fill=(14,150,135),anchor="mm")
def wrap(d,t,f,mw):
    L=[];c=""
    for w in t.split():
        x=(c+" "+w).strip()
        if d.textlength(x,font=f)<=mw: c=x
        else:
            if c: L.append(c)
            c=w
    if c: L.append(c)
    return L
def fitf(d,t,name,size,mw,mn=20):
    while size>mn and d.textlength(t,font=FT(name,size))>mw: size-=1
    return FT(name,size)
W=1080
def bg(dots=True):
    im=Image.new("RGB",(W,W),BG1); d=ImageDraw.Draw(im)
    for y in range(W):
        t=y/W; d.line([(0,y),(W,y)],fill=tuple(int(BG1[i]+(BG2[i]-BG1[i])*t) for i in range(3)))
    g=Image.new("RGB",(W,W),(0,0,0)); ImageDraw.Draw(g).ellipse([600,-300,1400,500],fill=(8,64,62))
    im=ImageChops.add(im,g.filter(ImageFilter.GaussianBlur(130)))
    if dots:
        d=ImageDraw.Draw(im)
        for x in range(40,W,54):
            for y in range(40,W,54): d.ellipse([x-1,y-1,x+1,y+1],fill=(26,44,60))
    return im
def paste_logo(im,xy,h):
    l=LOGO.resize((int(LOGO.width*h/LOGO.height),h),Image.LANCZOS); im.paste(l,xy,l); return l.width
def header(im,badge=None,ic=None):
    paste_logo(im,(60,44),74); d=ImageDraw.Draw(im)
    if ic: tile(im,(W-60-96,40),96,ic)
    if badge:
        d.rounded_rectangle([W-60-250,52,W-60,112],radius=30,fill=GOLD); d.text((W-60-125,82),badge,font=FT(BEBAS,46),fill=(20,20,20),anchor="mm")
def footer(im,txt="Follow @logicloom.tech"):
    d=ImageDraw.Draw(im); d.line([(60,985),(W-60,985)],fill=(30,48,66),width=2); d.text((60,1012),txt,font=FT(PR,28),fill=SILVER)
    w=int(LOGO.width*44/LOGO.height); paste_logo(im,(W-60-w,1006),44)
def title_block(im,kicker,title,y=160,size=84):
    d=ImageDraw.Draw(im); d.text((60,y),kicker.upper(),font=FT(BEBAS,44),fill=GOLD); y+=55
    for s in (size,size-12,size-24):
        L=wrap(d,title,FT(RUSSO,s),W-120)
        if len(L)<=2: break
    for l in L: d.text((60,y),l,font=FT(RUSSO,s),fill=WHITE); y+=int(s*1.2)
    return y+10
def T_code(p):
    im=bg(); d=ImageDraw.Draw(im); header(im,ic=p.get("icon")); y=title_block(im,p["kicker"],p["title"])
    x0,y0,x1,y1=60,max(y+10,430),W-60,900
    d.rounded_rectangle([x0,y0,x1,y1],radius=28,fill=(13,17,23),outline=(40,60,80),width=2)
    for i,c in enumerate([RED,GOLD,GREEN]): d.ellipse([x0+28+i*34,y0+26,x0+48+i*34,y0+46],fill=c)
    d.text((x1-30,y0+36),p.get("win","terminal"),font=FT(PR,24),fill=SILVER,anchor="rm")
    n=len(p["lines"]); step=min(44,int((y1-y0-110)/max(n,1))); f=FT(MONO,32); yy=y0+85
    col={"c":(110,130,150),"g":TEAL,"r":(255,140,120),"n":WHITE}
    for t,k in p["lines"]:
        if t: d.text((x0+40,yy),t,font=f,fill=col[k])
        yy+=step
    if p.get("warn"):
        w=int(d.textlength(p["warn"],font=FT(PS,26)))+50; d.rounded_rectangle([60,920,60+w,968],radius=24,fill=(60,28,28),outline=RED,width=2); d.text((60+w/2,944),p["warn"],font=FT(PS,26),fill=(255,170,160),anchor="mm")
    footer(im); return im
def T_chat(p):
    im=bg(False); d=ImageDraw.Draw(im); header(im,badge=p.get("badge","MEME")); d.text((60,160),p["kicker"].upper(),font=FT(BEBAS,44),fill=GOLD); d.text((60,210),p["title"],font=fitf(d,p["title"],RUSSO,56,W-120),fill=WHITE)
    d.rounded_rectangle([60,300,W-60,945],radius=34,fill=(16,26,40),outline=(34,56,76),width=2)
    d.ellipse([90,325,140,375],fill=(90,100,120)); nm=p.get("left","Client"); d.text((160,350),nm,font=FT(PS,30),fill=WHITE,anchor="lm"); xx=160+d.textlength(nm,font=FT(PS,30))+24
    d.ellipse([xx,343,xx+14,357],fill=GREEN); d.text((xx+26,350),"online",font=FT(PR,24),fill=SILVER,anchor="lm")
    y=410; f=FT(PR,34)
    for who,t in p["msgs"]:
        L=wrap(d,t,f,540); w=max(d.textlength(l,font=f) for l in L)+56; h=len(L)*46+30; x=90 if who=="c" else W-90-w
        d.rounded_rectangle([x,y,x+w,y+h],radius=26,fill=(48,58,76) if who=="c" else (14,150,135))
        for i,l in enumerate(L): d.text((x+28,y+18+i*46),l,font=f,fill=WHITE)
        y+=h+16
    footer(im,p.get("foot","Tag a friend who needs this")); return im
def T_versus(p):
    im=bg(); d=ImageDraw.Draw(im); header(im); y=title_block(im,p["kicker"],p["title"],size=92)
    for i,s in enumerate([p["a"],p["b"]]):
        x=60+i*500; col=s["color"]; d.rounded_rectangle([x,360,x+460,930],radius=32,fill=CARD,outline=col,width=3)
        tile(im,(x+150,395),160,s["icon"],s["name"]); d.text((x+230,590),s["name"],font=FT(PB,50),fill=WHITE,anchor="mm")
        for k,t in enumerate(s["pts"]):
            yy=660+k*82; d.ellipse([x+40,yy-12,x+64,yy+12],fill=col); d.text((x+84,yy),t,font=fitf(d,t,PS,32,350),fill=WHITE,anchor="lm")
    d.ellipse([482,442,598,558],fill=GOLD,outline=BG1,width=8); d.text((540,500),"VS",font=FT(RUSSO,54),fill=(20,20,20),anchor="mm")
    footer(im,p.get("foot","Your pick? Comment below")); return im
def T_poll(p):
    im=bg(); d=ImageDraw.Draw(im); header(im); d.text((60,160),"POLL",font=FT(BEBAS,44),fill=GOLD)
    d.text((60,205),p["l1"],font=FT(RUSSO,80),fill=WHITE); d.text((60,300),p["l2"],font=FT(RUSSO,80),fill=TEAL)
    for i,(l,ic,n,s) in enumerate(p["opts"]):
        y=440+i*172; d.rounded_rectangle([60,y,W-60,y+148],radius=30,fill=CARD,outline=(34,56,76),width=2)
        d.rounded_rectangle([84,y+24,184,y+124],radius=24,fill=(14,24,38),outline=TEAL,width=3); d.text((134,y+76),l,font=FT(RUSSO,58),fill=TEAL,anchor="mm")
        tile(im,(210,y+22),104,ic,n); d.text((345,y+54),n,font=FT(PB,44),fill=WHITE,anchor="lm"); d.text((345,y+102),s,font=FT(PR,28),fill=SILVER,anchor="lm")
    footer(im,"Vote A, B or C in comments"); return im
def T_news(p):
    im=bg(); d=ImageDraw.Draw(im); header(im)
    d.rounded_rectangle([60,160,330,216],radius=28,fill=GOLD); d.text((195,188),"TECH NEWS",font=FT(BEBAS,40),fill=(20,20,20),anchor="mm")
    y=250
    for s in (86,76,66):
        L=wrap(d,p["title"],FT(RUSSO,s),W-120)
        if len(L)<=3: break
    for l in L: d.text((60,y),l,font=FT(RUSSO,s),fill=WHITE); y+=int(s*1.2)
    d.line([(60,y+10),(300,y+10)],fill=TEAL,width=6); y+=60
    for t in p["pts"]:
        d.ellipse([60,y+8,92,y+40],fill=TEAL); d.text((76,y+24),"+",font=FT(PB,30),fill=BG1,anchor="mm")
        for k,l in enumerate(wrap(d,t,FT(PS,38),W-220)): d.text((120,y+k*50),l,font=FT(PS,38),fill=WHITE)
        y+=max(1,len(wrap(d,t,FT(PS,38),W-220)))*50+34
    if p.get("tag"):
        w=int(d.textlength(p["tag"],font=FT(PS,30)))+56; d.rounded_rectangle([60,900,60+w,962],radius=31,fill=CARD,outline=TEAL,width=3); d.text((60+w/2,931),p["tag"],font=FT(PS,30),fill=TEAL,anchor="mm")
    footer(im); return im
def T_steps(p):
    im=bg(); d=ImageDraw.Draw(im); header(im,ic=p.get("icon")); y=title_block(im,p["kicker"],p["title"],size=80)+10
    n=len(p["steps"]); gap=min(150,int((965-y)/n)); d.line([(112,y+30),(112,y+gap*(n-1)+30)],fill=(30,70,80),width=6)
    for i,(h,s) in enumerate(p["steps"]):
        cy=y+30+i*gap; d.ellipse([76,cy-36,148,cy+36],fill=TEAL); d.text((112,cy),str(i+1),font=FT(RUSSO,40),fill=BG1,anchor="mm")
        d.text((185,cy-20),h,font=fitf(d,h,PB,42,W-250),fill=WHITE,anchor="lm"); d.text((185,cy+28),s,font=fitf(d,s,PR,28,W-250),fill=SILVER,anchor="lm")
    footer(im); return im
def T_grid(p):
    im=bg(); d=ImageDraw.Draw(im); header(im); y=title_block(im,p["kicker"],p["title"],size=70)+6
    cw=490; ch=int((960-y-2*16)/3)
    for i,(ic,h,sb) in enumerate(p["cells"]):
        x=60+(i%2)*(cw+40); yy=y+(i//2)*(ch+16)
        d.rounded_rectangle([x,yy,x+cw,yy+ch],radius=24,fill=CARD,outline=(34,56,76),width=2)
        if ic: tile(im,(x+20,yy+18),72,ic,h)
        else: d.ellipse([x+20,yy+18,x+92,yy+90],fill=TEAL); d.text((x+56,yy+54),str(i+1),font=FT(RUSSO,36),fill=BG1,anchor="mm")
        d.text((x+110,yy+54),h,font=fitf(d,h,PB,32,cw-128),fill=WHITE,anchor="lm")
        for k,l in enumerate(wrap(d,sb,FT(PR,24),cw-44)[:2]): d.text((x+22,yy+104+k*30),l,font=FT(PR,24),fill=SILVER)
    footer(im); return im
def T_statement(p):
    im=bg(); d=ImageDraw.Draw(im); header(im,ic=p.get("icon")); d.text((60,170),"“",font=FT(RUSSO,300),fill=(14,120,112))
    for s in range(96,50,-4):
        L=wrap(d,p["text"],FT(RUSSO,s),W-120)
        if len(L)*int(s*1.25)<=520: break
    y=330
    for l in L: d.text((60,y),l,font=FT(RUSSO,s),fill=WHITE); y+=int(s*1.25)
    d.line([(60,y+20),(260,y+20)],fill=TEAL,width=6); d.text((60,y+60),p["sub"],font=FT(PS,40),fill=TEAL)
    footer(im); return im
def T_ba(p):
    im=bg(); d=ImageDraw.Draw(im); header(im); y=title_block(im,p["kicker"],p["title"],size=80)+10
    for i,(lab,col,items) in enumerate([(p["bl"],RED,p["bad"]),(p["gl"],GREEN,p["good"])]):
        x=60+i*500; d.rounded_rectangle([x,y,x+460,950],radius=30,fill=CARD,outline=col,width=3)
        d.rounded_rectangle([x+24,y+24,x+24+200,y+80],radius=26,fill=col); d.text((x+124,y+52),lab,font=FT(BEBAS,40),fill=(15,15,15),anchor="mm")
        yy=y+120
        for t in items:
            cx,cy=x+46,yy+22
            if i==0: d.line([(cx-12,cy-12),(cx+12,cy+12)],fill=col,width=6); d.line([(cx-12,cy+12),(cx+12,cy-12)],fill=col,width=6)
            else: d.line([(cx-14,cy),(cx-4,cy+12)],fill=col,width=6); d.line([(cx-4,cy+12),(cx+16,cy-12)],fill=col,width=6)
            L=wrap(d,t,FT(PS,30),340)
            for k,l in enumerate(L): d.text((x+84,yy+k*40),l,font=FT(PS,30),fill=WHITE)
            yy+=max(len(L)*40,50)+34
    footer(im); return im
def T_tweet(p):
    im=bg(False); d=ImageDraw.Draw(im); header(im,badge="MEME")
    d.rounded_rectangle([60,200,W-60,880],radius=36,fill=(16,26,40),outline=(34,56,76),width=2)
    d.ellipse([96,236,184,324],fill=(10,20,30),outline=TEAL,width=3); l=LOGO.resize((66,36)); im.paste(l,(107,262),l)
    d.text((204,260),"LogicLoom",font=FT(PB,36),fill=WHITE); d.text((204,304),"@logicloom.tech",font=FT(PR,28),fill=SILVER)
    paras=p["text"].split("\n\n")
    for s_ in range(60,34,-2):
        f=FT(PS,s_); blocks=[wrap(d,t,f,W-220) for t in paras]
        if sum(len(b_)*int(s_*1.35) for b_ in blocks)+(len(blocks)-1)*int(s_*0.8)<=460: break
    y=370
    for b_ in blocks:
        for ln in b_: d.text((96,y),ln,font=f,fill=WHITE); y+=int(s_*1.35)
        y+=int(s_*0.8)
    d.text((96,820),p.get("meta","Developer humor"),font=FT(PR,26),fill=SILVER)
    footer(im,"Relatable? Tag a dev"); return im
TPL={"code":T_code,"chat":T_chat,"versus":T_versus,"poll":T_poll,"news":T_news,"steps":T_steps,"grid":T_grid,"statement":T_statement,"ba":T_ba,"tweet":T_tweet}
def render_image(p,path): TPL[p["tpl"]](p).convert("RGB").save(path,quality=93)
RW,RH,FPS=1080,1920,24
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x): x=max(0,min(1,x)); c=1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
_rbg=None
def rbg():
    global _rbg
    if _rbg is None:
        a=np.linspace(0,1,RH)[:,None,None]; c1=np.array(BG1)[None,None,:]; c2=np.array(BG2)[None,None,:]
        im=Image.fromarray((c1+(c2-c1)*a).repeat(RW,axis=1).astype("uint8"))
        g=Image.new("RGB",(RW,RH),(0,0,0)); ImageDraw.Draw(g).ellipse([500,-300,1500,700],fill=(8,64,62)); ImageDraw.Draw(g).ellipse([-500,1300,500,2300],fill=(6,40,50))
        im=ImageChops.add(im,g.filter(ImageFilter.GaussianBlur(160))); d=ImageDraw.Draw(im)
        for x in range(40,RW,60):
            for y in range(40,RH,60): d.ellipse([x-1,y-1,x+1,y+1],fill=(24,42,58))
        _rbg=im
    return _rbg.copy()
def layer(h,fn): im=Image.new("RGBA",(RW,h),(0,0,0,0)); fn(ImageDraw.Draw(im),im); return im
def put(base,lay,y,t,t0,dur=0.5,dx=160):
    p=(t-t0)/dur
    if p<=0: return
    e=ease(p)
    if e<0.999:
        lay=lay.copy(); lay.putalpha(lay.getchannel("A").point(lambda v:int(v*e)))
    base.paste(lay,(int(dx*(1-e)),y),lay)
def txt_layer(lines,font,fill,h=None,x=80,gap=1.2):
    h=h or int(len(lines)*font.size*gap)+20
    return layer(h,lambda d,im:[d.text((x,int(i*font.size*gap)),l,font=font,fill=fill) for i,l in enumerate(lines)]),h
class Scene:
    def __init__(s,dur,fn,sfx=()): s.dur=dur; s.fn=fn; s.sfx=list(sfx)
def sc_title(kicker,title,ic=None):
    dm=ImageDraw.Draw(Image.new("RGB",(10,10))); f=FT(RUSSO,100); L=wrap(dm,title,f,RW-160)
    kl,_=txt_layer([kicker.upper()],FT(BEBAS,64),GOLD); tl,th=txt_layer(L,f,WHITE,gap=1.15)
    def fn(t):
        im=rbg(); p=back(t/0.6); w=int(LOGO.width*0.62*max(p,0.05))
        if w>2:
            l=LOGO.resize((w,int(w*LOGO.height/LOGO.width)),Image.LANCZOS); im.paste(l,((RW-w)//2,640-l.height//2),l)
        put(im,kl,900,t,0.5); put(im,tl,980,t,0.7)
        return im
    return Scene(3.2,fn,[(0.0,"pop",0.9),(0.55,"whoosh",0.5)])
def sc_step(i,n,head,sub,ic=None):
    dm=ImageDraw.Draw(Image.new("RGB",(10,10))); hf=FT(RUSSO,104); hl=wrap(dm,head,hf,RW-160); sl=wrap(dm,sub,FT(PS,54),RW-160)
    h_lay,_=txt_layer(hl,hf,WHITE,gap=1.18); s_lay,_=txt_layer(sl,FT(PS,54),SILVER,gap=1.35)
    chip=layer(200,lambda d,im:(d.ellipse([80,20,220,160],fill=TEAL),d.text((150,90),str(i),font=FT(RUSSO,84),fill=BG1,anchor="mm"),d.text((260,90),f"STEP {i} / {n}",font=FT(BEBAS,64),fill=GOLD,anchor="lm")))
    def fn(t):
        im=rbg(); gd=ImageDraw.Draw(im); gd.text((RW-30,1560),str(i),font=FT(RUSSO,760),fill=(14,32,44),anchor='rd'); put(im,chip,520,t,0.0)
        if ic:
            ti=Image.new("RGBA",(RW,260),(0,0,0,0)); tile(ti,(RW//2-110,10),220,ic,head); put(im,ti,760,t,0.15)
        base=1060 if ic else 820
        put(im,h_lay,base,t,0.25); put(im,s_lay,base+len(hl)*int(104*1.18)+30,t,0.55); return im
    return Scene(3.4,fn,[(0.0,"whoosh",0.6),(0.3,"pop",0.7)])
def sc_code(title,lines,ic=None,dur=6.0):
    f=FT(MONO,44); tl,_=txt_layer([title],fitf(ImageDraw.Draw(Image.new("RGB",(10,10))),title,RUSSO,92,RW-160),WHITE)
    col={"c":(110,130,150),"g":TEAL,"r":(255,140,120),"n":WHITE}
    def fn(t):
        im=rbg(); put(im,tl,340,t,0.0)
        d=ImageDraw.Draw(im); x0,y0,x1,y1=60,560,RW-60,560+len(lines)*88+190
        d.rounded_rectangle([x0,y0,x1,y1],radius=34,fill=(13,17,23),outline=(40,60,80),width=3)
        for i,c in enumerate([RED,GOLD,GREEN]): d.ellipse([x0+34+i*40,y0+30,x0+58+i*40,y0+54],fill=c)
        n=int(max(0,t-0.8)*24); y=y0+120
        for tx,k in lines:
            sh=tx[:max(0,n)]; n-=len(tx)
            if sh: d.text((x0+44,y),sh,font=f,fill=col[k])
            y+=88
        return im
    return Scene(dur,fn,[(0.0,"whoosh",0.6),(0.8,"typing",0.8)])
def sc_list(title,items,dur=7.0):
    dm=ImageDraw.Draw(Image.new("RGB",(10,10))); tl,_=txt_layer([title],fitf(dm,title,RUSSO,88,RW-160),WHITE)
    lays=[]
    for ic,name,sub in items:
        def mk(d,im,ic=ic,name=name,sub=sub):
            d.rounded_rectangle([60,0,RW-60,190],radius=34,fill=CARD,outline=(34,56,76),width=3); tile(im,(90,25),140,ic,name)
            d.text((270,70),name,font=FT(PB,52),fill=WHITE,anchor="lm"); d.text((270,130),sub,font=FT(PR,34),fill=SILVER,anchor="lm")
        lays.append(layer(190,mk))
    def fn(t):
        im=rbg(); put(im,tl,300,t,0.0)
        for i,l in enumerate(lays): put(im,l,500+i*255,t,0.7+i*0.7)
        return im
    return Scene(dur,fn,[(0.0,"whoosh",0.6)]+[(0.7+i*0.7,"pop",0.7) for i in range(len(lays))])
def sc_outro(line1,line2="Follow @logicloom.tech"):
    l1,_=txt_layer([line1],FT(RUSSO,86),WHITE); l2,_=txt_layer([line2],FT(PS,52),TEAL)
    def fn(t):
        im=rbg(); p=back(t/0.6); w=int(LOGO.width*(0.8+0.03*math.sin(t*5))*max(p,0.05))
        if w>2:
            l=LOGO.resize((w,int(w*LOGO.height/LOGO.width)),Image.LANCZOS); im.paste(l,((RW-w)//2,770-l.height//2),l)
        put(im,l1,1010,t,0.4); put(im,l2,1140,t,0.7); return im
    return Scene(3.4,fn,[(0.0,"pop",0.9),(0.4,"notif",0.8)])
SFX={"pop":"dragon-studio-pop-402324.mp3","whoosh":"lordsonny-whoosh-cinematic-161021.mp3","typing":"virtualzero-keyboard-typing-fast-371229.mp3","notif":"universfield-new-notification-051-494246.mp3"}
SFXLEN={"pop":0.7,"whoosh":1.0,"typing":4.5,"notif":1.6}
def render_reel(scenes,path,music="hitslab-soft-background-626448.mp3"):
    T=sum(s.dur for s in scenes); ev=[]; t0=0
    for s in scenes:
        for (dt,n,v) in s.sfx: ev.append((t0+dt,n,v))
        t0+=s.dur
    cmd=[FFMPEG,"-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{RW}x{RH}","-r",str(FPS),"-i","-","-stream_loop","-1","-i",f"{AUDIO}/{music}"]
    for n in SFX: cmd+=["-i",f"{AUDIO}/{SFX[n]}"]
    idx={n:2+i for i,n in enumerate(SFX)}
    fc=[f"[1:a]atrim=0:{T},asetpts=PTS-STARTPTS,afade=t=in:d=0.6,afade=t=out:st={T-1.6}:d=1.6,volume=0.20[m]"]; labs=["[m]"]
    for k,(t,n,v) in enumerate(ev):
        L=SFXLEN[n]; ms=int(t*1000); fc.append(f"[{idx[n]}:a]atrim=0:{L},afade=t=out:st={max(L-0.15,0.01)}:d=0.15,volume={v},adelay={ms}|{ms}[s{k}]"); labs.append(f"[s{k}]")
    fc.append("".join(labs)+f"amix=inputs={len(labs)}:duration=longest:dropout_transition=0:normalize=0,atrim=0:{T}[a]")
    cmd+=["-filter_complex",";".join(fc),"-map","0:v","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-t",f"{T}","-movflags","+faststart",path]
    pr=subprocess.Popen(cmd,stdin=subprocess.PIPE); tot=int(T*FPS); f=0
    for s in scenes:
        for i in range(int(s.dur*FPS)):
            im=s.fn(i/FPS); d=ImageDraw.Draw(im); d.rectangle([0,0,int(RW*(f/tot)),10],fill=TEAL)
            pr.stdin.write(np.asarray(im.convert("RGB")).tobytes()); f+=1
    pr.stdin.close(); pr.wait(); return T
