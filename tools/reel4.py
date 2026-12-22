import os, sys, json, glob, math, subprocess, tempfile, zipfile
import numpy as np
from lib import *
import lib, reel2 as R
AS=f"{ROOT}/as"; os.makedirs(AS,exist_ok=True)
RAWB="https://raw.githubusercontent.com/ar0rafi99/logicloom-social/main/"
def ensure():
    if not os.path.exists(f"{AS}/chatbot.mp4"):
        z=f"{AS}/d3.zip"; dl(RAWB+"Design-asset03.zip",z)
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                b=os.path.basename(n)
                if b.endswith(".mp4"): open(f"{AS}/{b}","wb").write(zf.read(n))
    for f in ("14893813_1080_1920_30fps.mp4","15432956_1080_1920_30fps.mp4"): dl(RAWB+f,f"{AS}/{f}")
    need=["soundreality-boom-impact-645942.mp3","universfield-mouse-click-351398.mp3","alex_kizenkov-panned-sweep-punchy-hit-642184.mp3"]
    if any(not os.path.exists(f"{AUDIO}/{n}") for n in need):
        z=f"{AS}/sfx.zip"; dl(RAWB+"SFX.zip",z)
        with zipfile.ZipFile(z) as zf:
            for n in zf.namelist():
                if os.path.basename(n) in need: open(f"{AUDIO}/{os.path.basename(n)}","wb").write(zf.read(n))
ensure()
SFXX=dict(lib.SFX); SFXX.update({"boom":"soundreality-boom-impact-645942.mp3","click":"universfield-mouse-click-351398.mp3","sweep":"alex_kizenkov-panned-sweep-punchy-hit-642184.mp3"})
SFXL=dict(lib.SFXLEN); SFXL.update({"boom":1.6,"click":0.5,"sweep":1.0})
def pop(t,t0,dur=0.5): return back((t-t0)/dur)
def sprite(im,img,cx,cy,size,rot=0,alpha=1.0):
    s=img.resize((size,int(size*img.height/img.width)),Image.LANCZOS)
    if rot: s=s.rotate(rot,expand=True,resample=Image.BICUBIC)
    if alpha<1: s=s.copy(); s.putalpha(s.getchannel("A").point(lambda v:int(v*alpha)))
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
def card(im,box,fill=CARD,outline=(34,56,76),r=34,w=3): ImageDraw.Draw(im,"RGBA").rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=w)
def label(im,txt,t,t0,y,col=GOLD,size=60):
    p=ease((t-t0)/0.35)
    if p>0:
        l=Image.new("RGBA",(RW,100),(0,0,0,0)); ImageDraw.Draw(l).text((RW/2,50),txt,font=FT(BEBAS,size),fill=col+(int(255*p),),anchor="mm"); im.paste(l,(0,int(y-(1-p)*20)),l)
def kin(im,words,hl,y,t,size=84,color=WHITE,maxw=940):
    if not words: return
    f=FT(PB,size); lay,h,hidx=R.words_layout(" ".join(w for w,_ in words),hl,f,maxw); d=ImageDraw.Draw(im,"RGBA"); spans={}
    for i,w,x,yy,wl,ish in lay:
        if ish: spans.setdefault(yy,[]).append((i,x,wl))
    for yy,sp in spans.items():
        st=words[min(i for i,_,_ in sp)][1]; p=ease((t-st)/0.3)
        if p>0:
            x1=min(x for _,x,_ in sp)-22; x2=max(x+wl for _,x,wl in sp)+22; d.rounded_rectangle([x1,y+yy-6,x1+(x2-x1)*p,y+yy+size*1.12],radius=22,fill=GOLD+(255,))
    for i,w,x,yy,wl,ish in lay:
        p=ease((t-words[i][1])/0.25)
        if p<=0: continue
        col=(24,20,10) if ish else color; l2=Image.new("RGBA",(int(wl)+40,int(size*1.5)),(0,0,0,0)); ImageDraw.Draw(l2).text((20,0),w,font=f,fill=col+(int(255*p),)); im.paste(l2,(int(x-20),int(y+yy+(1-p)*26)),l2)
FL="https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/"
def emo(name,fn):
    p=f"{AS}/{fn}.png"; dl(FL+name.replace(" ","%20")+"/3D/"+fn+".png",p); return Image.open(p).convert("RGBA")
def icon_anim(name,size=340):
    d=tempfile.mkdtemp(); subprocess.run([FFMPEG,"-loglevel","error","-y","-i",f"{AS}/{name}.mp4","-vf",f"fps=25,scale={size}:{size}",f"{d}/f%03d.png"])
    mask=Image.new("L",(size,size),0); ImageDraw.Draw(mask).rounded_rectangle([0,0,size-1,size-1],radius=int(size*.2),fill=255); out=[]
    for p in sorted(glob.glob(f"{d}/f*.png")): im=Image.open(p).convert("RGBA"); im.putalpha(mask); out.append(im)
    return out
CHAT=icon_anim("chatbot"); AIW=icon_anim("coding"); FOLW=icon_anim("follow-us")
def af(fr,t,t0=0): return fr[int(max(0,t-t0)*25)%len(fr)]
THINK=emo("Thinking face","thinking_face_3d"); STAR=emo("Star-struck","star-struck_3d")
class BRoll:
    def __init__(s,path,secs=10):
        s.dir=tempfile.mkdtemp(); subprocess.run([FFMPEG,"-loglevel","error","-y","-t",str(secs),"-i",path,"-vf","scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=24","-q:v","6",f"{s.dir}/f%04d.jpg"])
        s.n=len(glob.glob(f"{s.dir}/f*.jpg"))
    def frame(s,t,t0): return Image.open(f"{s.dir}/f{int(max(0,t-t0)*24)%s.n+1:04d}.jpg").convert("RGB")
BR1=BRoll(f"{AS}/14893813_1080_1920_30fps.mp4"); BR2=BRoll(f"{AS}/15432956_1080_1920_30fps.mp4",3)
def dimmed(br,t,t0,a=0.74): return Image.blend(br.frame(t,t0),Image.new("RGB",(RW,RH),(6,16,28)),a)
WJ='[["Think",0.0,0.24],["chatbots",0.24,0.86],["and",0.86,1.18],["AI",1.18,1.44],["agents",1.44,1.98],["are",1.98,2.24],["the",2.24,2.36],["same",2.36,2.66],["thing?",2.66,2.98],["Not",3.62,4.26],["exactly.",4.26,4.56],["A",5.62,5.7],["chatbot",5.7,6.24],["mainly",6.24,6.64],["answers",6.64,7.24],["your",7.24,7.48],["questions.",7.48,7.88],["You",8.68,8.76],["ask",8.76,8.96],["something,",8.96,9.44],["and",9.8,9.96],["it",9.96,10.04],["responds.",10.04,10.36],["But",11.38,11.46],["an",11.46,11.56],["AI",11.56,11.9],["agent",11.9,12.48],["can",12.48,12.74],["do",12.74,12.92],["much",12.92,13.26],["more.",13.26,13.68],["Here\'s",21.38,21.54],["a",21.54,21.62],["simple",21.62,21.84],["example.",21.84,22.3],["A",23.04,23.1],["chatbot",23.1,23.66],["can",23.66,23.9],["explain",23.9,24.18],["how",24.18,24.62],["to",24.62,24.76],["organize",24.76,25.08],["your",25.08,25.4],["emails.",25.4,25.7],["An",26.24,26.6],["AI",26.6,26.88],["agent",26.88,27.46],["can",27.46,27.72],["help",27.72,27.92],["organize",27.92,28.34],["them",28.34,28.74],["using",28.74,29.0],["connected",29.0,29.52],["tools.",29.52,29.98],["The",30.84,30.94],["biggest",30.94,31.24],["difference?",31.24,31.66],["Chatbots",32.42,32.84],["respond.",32.84,33.38],["AI",34.34,34.5],["agents",34.5,35.08],["can",35.08,35.38],["take",35.38,35.62],["action.",35.62,36.02],["And",36.84,36.92],["that\'s",36.92,37.36],["where",37.36,37.5],["things",37.5,37.74],["get",37.74,37.94],["interesting.",37.94,38.22],["Follow",39.4,39.4],["for",39.4,39.64],["more",39.64,39.86],["tech",39.86,40.14],["insights.",40.14,40.46]]'
W2=[(w.strip(".,"),s) for w,s,e in json.loads(WJ)]
def chunk(a,b): return [(w,s) for w,s in W2 if a-0.01<=s<b]
def cap(im,t,a,b,hl,y,size=84,color=WHITE):
    if a-0.12<=t<b+0.4: kin(im,chunk(a,b),hl,y,t,size,color,maxw=960)
T_END=41.6
SC={"hook":(0,5.3),"chat":(5.3,11.0),"agent":(11.0,21.0),"ex":(21.0,30.3),"diff":(30.3,36.6),"int":(36.6,38.7),"out":(38.7,T_END)}
def bubble(im,t,t0,text,who,y,w=700):
    q=ease((t-t0)/0.35)
    if q<=0: return
    d=ImageDraw.Draw(im,"RGBA"); f=FT(PR,36); L=wrap(d,text,f,w-60); h=len(L)*50+36; ww=int(max(d.textlength(l,font=f) for l in L))+60
    x=RW-130-ww if who=="u" else 220; yy=y+(1-q)*24; a=int(255*q)
    d.rounded_rectangle([x,yy,x+ww,yy+h],radius=30,fill=(14,150,135,a) if who=="u" else (48,58,76,a))
    for i,l in enumerate(L): d.text((x+30,yy+18+i*50),l,font=f,fill=(255,255,255,a))
    if who=="b": sprite(im,af(CHAT,t,t0),150,yy+40,int(90*q))
def ic_target(d,cx,cy,r,col):
    for k,rr in enumerate((r,r*0.66,r*0.33)): d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],outline=col,width=6) if k<2 else d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr],fill=col)
def ic_steps(d,cx,cy,r,col):
    for k in range(3): d.rounded_rectangle([cx-r+k*r*0.5,cy+r*0.6-k*r*0.6-r*0.28,cx+r*0.2+k*r*0.45,cy+r*0.6-k*r*0.6],radius=8,fill=col)
def ic_tool(d,cx,cy,r,col):
    for k in range(8):
        a=k*math.pi/4; d.line([(cx+math.cos(a)*r*0.55,cy+math.sin(a)*r*0.55),(cx+math.cos(a)*r,cy+math.sin(a)*r)],fill=col,width=10)
    d.ellipse([cx-r*0.7,cy-r*0.7,cx+r*0.7,cy+r*0.7],outline=col,width=9); d.ellipse([cx-r*0.28,cy-r*0.28,cx+r*0.28,cy+r*0.28],fill=col)
def ic_check(d,cx,cy,r,col,w=10):
    d.line([(cx-r*0.7,cy),(cx-r*0.2,cy+r*0.55)],fill=col,width=w); d.line([(cx-r*0.2,cy+r*0.55),(cx+r*0.8,cy-r*0.55)],fill=col,width=w)
def s_hook(im,t):
    q=pop(t,-0.15,0.4)
    if q>0.02: sprite(im,THINK,RW/2,410,int(230*q),rot=math.sin(t*5)*4)
    d=ImageDraw.Draw(im,"RGBA")
    for fr,cx,lab,dl in ((CHAT,290,"Chatbot",-0.1),(AIW,790,"AI agent",-0.02)):
        q=pop(t,dl,0.4)
        if q>0.02: sprite(im,af(fr,t),cx,780,int(340*q))
        if q>0.6: d.text((cx,990),lab,font=FT(PB,46),fill=WHITE,anchor="mm")
    q=pop(t,0.05,0.4)
    if q>0.02: r=int(58*q); d.ellipse([540-r,780-r,540+r,780+r],fill=GOLD+(255,),outline=BG1,width=6); d.text((540,780),"VS",font=FT(RUSSO,int(50*q)),fill=(20,20,20),anchor="mm")
    cap(im,t,0,3.2,"the same thing?",1160,size=82); cap(im,t,3.5,5.6,"Not exactly",1160,size=100)
def s_chat(im,t):
    label(im,"CHATBOT",t,5.3,300); card(im,(90,500,990,1130))
    bubble(im,t,5.9,"How do I organize my emails?","u",560); bubble(im,t,9.9,"Sure! Create folders, use filters, and unsubscribe from newsletters.","b",760)
    cap(im,t,5.5,8.0,"answers your questions",1260,size=72); cap(im,t,8.6,10.7,"responds",1260,size=72)
def s_agent(im,t):
    kin(im,chunk(11.3,13.8),"much more",330,t,size=78,maxw=960)
    d=ImageDraw.Draw(im,"RGBA")
    for i,(txt,t0,fn) in enumerate([("Understand a goal",14.4,ic_target),("Plan multiple steps",16.05,ic_steps),("Use tools",17.75,ic_tool),("Complete tasks",19.1,ic_check)]):
        q=ease((t-t0)/0.4)
        if q<=0: continue
        y=560+i*175; x=100+(1-q)*160; a=int(255*q)
        d.rounded_rectangle([x,y,x+880,y+140],radius=30,fill=(14,24,38,int(235*q)),outline=TEAL+(a,),width=3)
        d.ellipse([x+26,y+22,x+122,y+118],fill=TEAL+(a,)); fn(d,x+74,y+70,34,(6,20,26,a))
        d.text((x+160,y+70),txt,font=FT(PB,50),fill=(255,255,255,a),anchor="lm")
def s_ex(im,t):
    label(im,"SIMPLE EXAMPLE",t,21.1,300)
    d=ImageDraw.Draw(im,"RGBA")
    card(im,(90,400,990,830)); sprite(im,af(CHAT,t),190,490,100); d.text((260,490),"CHATBOT",font=FT(PB,44),fill=GOLD,anchor="lm")
    for i,(txt,t0) in enumerate([("Explains how to organize emails",23.2),("1. Make folders  2. Use filters",24.3)]):
        q=ease((t-t0)/0.4)
        if q>0: d.text((140,600+i*80+(1-q)*20),txt,font=FT(PS,38),fill=(235,240,245,int(255*q)),anchor="lm")
    card(im,(90,870,990,1440)); sprite(im,af(AIW,t),190,960,100); d.text((260,960),"AI AGENT",font=FT(PB,44),fill=TEAL,anchor="lm")
    rows=[("Invoice","Work",27.0),("Newsletter","Read later",27.6),("Client reply","Clients",28.2),("Promo","Spam",28.8)]
    for i,(sub,fol,t0) in enumerate(rows):
        q=ease((t-t0)/0.35)
        if q<=0: continue
        y=1040+i*98; a=int(255*q)
        d.rounded_rectangle([130+(1-q)*80,y,950,y+82],radius=20,fill=(24,38,56,a)); d.rounded_rectangle([160+(1-q)*80,y+22,206+(1-q)*80,y+58],radius=6,outline=(200,210,220,a),width=3)
        d.text((230+(1-q)*80,y+41),sub,font=FT(PS,34),fill=(255,255,255,a),anchor="lm")
        done=ease((t-(t0+0.7))/0.3)
        d.rounded_rectangle([640,y+14,900,y+68],radius=27,fill=(14,150,135,int(255*done))); d.text((770,y+41),fol,font=FT(PS,30),fill=(255,255,255,int(255*done)),anchor="mm")
        if done>0.5: ic_check(d,925,y+41,18,(110,235,190,255),w=6)
    cap(im,t,23.0,25.8,"explain",1500,size=56); cap(im,t,26.2,30.1,"connected tools",1500,size=56)
def s_diff(im,t):
    kin(im,chunk(30.8,31.8),"difference?",330,t,size=84,maxw=960)
    d=ImageDraw.Draw(im,"RGBA")
    q=pop(t,32.3,0.45)
    if q>0.02: sprite(im,af(CHAT,t),300,720,int(280*q))
    if t>32.5:
        p=ease((t-32.5)/0.4); d.text((520,720),"RESPOND",font=FT(PB,96),fill=(200,210,220,int(255*p)),anchor="lm")
    q=pop(t,34.3,0.45)
    if q>0.02: sprite(im,af(AIW,t),300,1080,int(280*q))
    if t>34.4:
        p=ease((t-34.4)/0.35); d.text((520,1080),"ACT",font=FT(PB,150),fill=GOLD+(int(255*p),),anchor="lm")
    cap(im,t,34.3,36.1,"take action",1330,size=66)
def s_int(im,t):
    q=pop(t,36.8,0.5)
    if q>0.02: sprite(im,STAR,RW/2,700,int(380*q),rot=math.sin(t*9)*4)
    cap(im,t,36.8,38.4,"interesting",1060,size=90)
def s_out(im,t):
    p=back((t-38.7)/0.6); w=int(LOGO.width*0.95*max(p,0.05))
    if w>2: l=LOGO.resize((w,int(w*LOGO.height/LOGO.width)),Image.LANCZOS); im.paste(l,((RW-w)//2,500-l.height//2),l)
    q=pop(t,38.95,0.45)
    if q>0.02: sprite(im,af(FOLW,t,38.95),RW/2,900,int(300*q))
    cap(im,t,39.3,41.6,"Follow",1130,size=80)
    d=ImageDraw.Draw(im,"RGBA"); s=1+0.04*math.sin(t*6); q=ease((t-39.9)/0.4)
    if q>0:
        w2=int(640*s); d.rounded_rectangle([RW/2-w2/2,1360,RW/2+w2/2,1460],radius=50,fill=TEAL+(int(255*q),)); d.text((RW/2,1410),"@logicloom.tech",font=FT(PB,44),fill=(6,20,26,int(255*q)),anchor="mm")
SCN={"hook":s_hook,"chat":s_chat,"agent":s_agent,"ex":s_ex,"diff":s_diff,"int":s_int,"out":s_out}
def frame(t):
    for k,(a,b) in SC.items():
        if a<=t<b or (k=="out" and t>=b): break
    if k=="agent": im=dimmed(BR1,t,a)
    elif k=="int": im=dimmed(BR2,t,a,0.78)
    elif k=="diff": im=R.bgf("red")
    else: im=R.bgf("navy")
    SCN[k](im,t); d=ImageDraw.Draw(im,"RGBA")
    w=int(LOGO.width*54/LOGO.height); l=LOGO.resize((w,54),Image.LANCZOS)
    if k!="out": im.paste(l,((RW-w)//2,110),l)
    x=(t-a)/0.28
    if 0<x<1 and t>0.3: sx=-400+x*(RW+800); d.rectangle([sx,0,sx+260,RH],fill=TEAL+(70,))
    d.rectangle([0,0,int(RW*t/T_END),10],fill=TEAL); return im
EVENTS=[(0.05,"pop",0.4),(0.15,"pop",0.35),(3.62,"boom",0.3),(5.3,"sweep",0.25),(5.9,"click",0.5),(9.9,"pop",0.4),(11.0,"sweep",0.25),(14.4,"pop",0.4),(16.05,"pop",0.4),(17.75,"pop",0.4),(19.1,"pop",0.4),(21.0,"sweep",0.25),(23.2,"click",0.4),(27.0,"click",0.35),(27.6,"click",0.35),(28.2,"click",0.35),(28.8,"click",0.35),(30.3,"sweep",0.25),(32.3,"pop",0.45),(34.3,"boom",0.4),(36.6,"sweep",0.25),(36.8,"pop",0.5),(38.7,"whoosh",0.3),(38.95,"notif",0.45)]
def render(path,vo,music="prettyjohn1-corporate-background-music_33sec-483404.mp3"):
    T=T_END; cmd=[FFMPEG,"-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{RW}x{RH}","-r","24","-i","-","-i",vo,"-stream_loop","-1","-i",f"{AUDIO}/{music}"]
    names=list(SFXX)
    for n in names: cmd+=["-i",f"{AUDIO}/{SFXX[n]}"]
    idx={n:3+i for i,n in enumerate(names)}
    fc=[f"[1:a]apad=pad_dur=2,atrim=0:{T},volume=1.0[v]",f"[2:a]atrim=0:{T},asetpts=PTS-STARTPTS,afade=t=in:d=0.6,afade=t=out:st={T-1.5}:d=1.5,volume=0.08[m]"]; labs=["[v]","[m]"]
    for k,(t,n,v) in enumerate(EVENTS):
        L=SFXL[n]; ms=int(t*1000); fc.append(f"[{idx[n]}:a]atrim=0:{L},afade=t=out:st={max(L-0.2,0.01)}:d=0.2,volume={v},adelay={ms}|{ms}[s{k}]"); labs.append(f"[s{k}]")
    fc.append("".join(labs)+f"amix=inputs={len(labs)}:duration=longest:dropout_transition=0:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:{T}[a]")
    cmd+=["-filter_complex",";".join(fc),"-map","0:v","-map","[a]","-c:v","libx264","-preset","superfast","-threads","1","-x264-params","rc-lookahead=8:ref=1:bframes=0","-crf","22","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t",f"{T}","-movflags","+faststart",path]
    pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(int(T*24)): pr.stdin.write(np.asarray(frame(i/24).convert("RGB")).tobytes())
    pr.stdin.close(); pr.wait()
