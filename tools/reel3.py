import json, glob, math, subprocess, zipfile, os, tempfile
import numpy as np
from lib import *
import lib, reel2 as R
DA=f"{ROOT}/da"; os.makedirs(DA,exist_ok=True)
if not glob.glob(f"{DA}/chatgpt-icon*") or not os.path.exists(f"{DA}/computer.mp4"):
    z=f"{ROOT}/da.zip"; dl("https://raw.githubusercontent.com/ar0rafi99/logicloom-social/main/design-asset-2.zip",z)
    with zipfile.ZipFile(z) as zf:
        for n in zf.namelist():
            b=os.path.basename(n)
            if b.startswith("chatgpt-icon") or b=="computer.mp4": open(f"{DA}/{b}","wb").write(zf.read(n))
FL="https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/"
def emo(name,fn):
    p=f"{DA}/{fn}.png"; dl(FL+name.replace(" ","%20")+"/3D/"+fn+".png",p); return Image.open(p).convert("RGBA")
WJ='[["Most",0.0,0.36],["people",0.36,0.54],["use",0.54,0.9],["chat",0.9,1.1],["GPT",1.1,1.52],["just",1.52,2.04],["for",2.04,2.22],["basic",2.22,2.58],["questions,",2.58,3.08],["but",3.62,4.06],["they\'re",4.06,4.24],["missing",4.24,4.46],["out",4.46,4.72],["on",4.72,4.92],["three",4.92,5.26],["seriously",5.26,5.76],["useful",5.76,6.44],["features.",6.44,6.96],["First,",8.12,8.12],["custom",8.38,8.7],["instructions.",8.7,9.1],["Set",10.08,10.18],["your",10.18,10.32],["preferences",10.32,10.64],["once,",10.64,11.12],["and",11.52,11.6],["chat",11.6,11.78],["GPT",11.78,12.2],["can",12.2,12.5],["follow",12.5,12.82],["them",12.82,13.1],["in",13.1,13.22],["future",13.22,13.38],["conversations.",13.38,13.88],["Second,",15.22,15.22],["file",15.6,15.88],["analysis.",15.88,16.4],["Upload",17.16,17.28],["a",17.28,17.44],["PDF,",17.44,17.82],["spreadsheet,",18.28,18.46],["or",18.7,19.0],["document,",19.0,19.34],["and",19.7,19.84],["ask",19.84,20.0],["questions",20.0,20.32],["about",20.32,20.74],["it.",20.74,20.88],["Third,",21.6,21.6],["image",21.98,22.3],["understanding.",22.3,22.74],["Upload",23.68,23.68],["a",23.68,23.82],["picture",23.82,24.12],["and",24.12,24.52],["ask",24.52,24.8],["chat",24.8,25.02],["GPT",25.02,25.42],["to",25.42,25.78],["explain",25.78,26.06],["or",26.06,26.54],["analyze",26.54,26.88],["it.",26.88,27.24],["These",27.24,27.76],["features",27.76,28.16],["can",28.16,28.42],["save",28.42,28.72],["you",28.72,28.88],["hours",28.88,29.32],["of",29.32,29.62],["work.",29.62,29.88],["Stop",30.56,30.56],["using",30.56,30.86],["AI",30.86,31.14],["only",31.14,31.56],["for",31.56,31.82],["simple",31.82,32.1],["questions.",32.1,32.58],["Explore",33.52,33.52],["what",33.52,33.84],["it",33.84,33.94],["can",33.94,34.06],["actually",34.06,34.56],["do.",34.56,34.92],["Follow",35.64,35.66],["for",35.66,35.94],["more",35.94,36.1],["AI",36.1,36.38],["tips.",36.38,36.72]]'
def prep(wl):
    out=[];i=0
    while i<len(wl):
        w,s,e=wl[i]
        if w=="chat" and i+1<len(wl) and wl[i+1][0]=="GPT": out.append(["ChatGPT",s,wl[i+1][2]]); i+=2; continue
        out.append([w.strip(".,"),s,e]); i+=1
    return out
W_=prep(json.loads(WJ))
def chunk(a,b): return [(w,s) for w,s,e in W_ if a-0.01<=s<b]
T_END=37.9
SC={"A":(0,7.85),"B":(7.85,14.95),"C":(14.95,21.3),"D":(21.3,27.2),"E":(27.2,30.3),"F":(30.3,35.4),"G":(35.4,T_END)}
def load(pat): return Image.open(glob.glob(f"{DA}/{pat}")[0]).convert("RGBA")
CHATGPT=load("chatgpt-icon*"); SHOCK=emo("Face screaming in fear","face_screaming_in_fear_3d"); JOY=emo("Beaming face with smiling eyes","beaming_face_with_smiling_eyes_3d"); ROLL=emo("Face with rolling eyes","face_with_rolling_eyes_3d")
def key_line(im):
    a=np.asarray(im.convert("RGB")).astype(float); mn=a.min(axis=2); alpha=np.clip((255-mn)*1.2,0,255); af=np.maximum(alpha,1)/255
    c=np.clip((a-255*(1-af[...,None]))/af[...,None],0,255); dark=c.mean(axis=2)<80; c[dark]=[240,244,248]
    return Image.fromarray(np.dstack([c,alpha]).astype("uint8"),"RGBA")
_tmp=tempfile.mkdtemp(); subprocess.run([FFMPEG,"-loglevel","error","-y","-i",f"{DA}/computer.mp4","-vf","fps=25",f"{_tmp}/c%03d.png"])
COMP=[key_line(Image.open(p)) for p in sorted(glob.glob(f"{_tmp}/c*.png"))]
def sprite(im,img,cx,cy,size,rot=0,alpha=1.0):
    s=img.resize((size,int(size*img.height/img.width)),Image.LANCZOS)
    if rot: s=s.rotate(rot,expand=True,resample=Image.BICUBIC)
    if alpha<1: s=s.copy(); s.putalpha(s.getchannel("A").point(lambda v:int(v*alpha)))
    im.paste(s,(int(cx-s.width/2),int(cy-s.height/2)),s)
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
def cap(im,t,a,b,hl,y,size=84,color=WHITE):
    if a-0.15<=t<b+0.35: kin(im,chunk(a,b),hl,y,t,size,color)
def label(im,txt,t,t0,y,col=GOLD,size=60):
    p=ease((t-t0)/0.35)
    if p>0:
        l=Image.new("RGBA",(RW,100),(0,0,0,0)); ImageDraw.Draw(l).text((RW/2,50),txt,font=FT(BEBAS,size),fill=col+(int(255*p),),anchor="mm"); im.paste(l,(0,int(y-(1-p)*20)),l)
def card(im,box,fill=CARD,outline=(34,56,76),r=34,w=3):
    ImageDraw.Draw(im,"RGBA").rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=w)
def pop(t,t0,dur=0.5): return back((t-t0)/dur)
def scene_A(im,t,lt):
    p=pop(t,0.2)
    if p>0.02: sprite(im,CHATGPT,RW/2,640,int(280*p))
    d=ImageDraw.Draw(im,"RGBA")
    for i,(txt,x,yy) in enumerate([("What is AI?",300,880),("Write an email",780,820),("Define a word",360,980)]):
        q=ease((t-0.9-i*0.45)/0.4); fo=1-ease((t-4.0)/0.4)
        if q>0 and fo>0:
            f=FT(PS,38); w=d.textlength(txt,font=f)+60; a=int(230*q*fo); d.rounded_rectangle([x-w/2,yy-30-(1-q)*30,x+w/2,yy+30-(1-q)*30],radius=30,fill=(30,48,70,a),outline=(70,110,140,a),width=2); d.text((x,yy-(1-q)*30),txt,font=f,fill=(220,230,240,a),anchor="mm")
    if t>4.2:
        q=pop(t,4.2,0.45); sprite(im,SHOCK,RW/2+230,560,int(270*max(q,0.02)),rot=math.sin(t*14)*6)
    cap(im,t,0,3.3,"ChatGPT",1080); cap(im,t,3.6,7.5,"three seriously useful features",1080)
def settings_card(im,t,lt):
    card(im,(90,640,990,1180)); d=ImageDraw.Draw(im,"RGBA"); sprite(im,CHATGPT,160,720,70); d.text((215,720),"Custom instructions",font=FT(PS,38),fill=WHITE,anchor="lm")
    d.text((130,810),"How should ChatGPT respond?",font=FT(PR,30),fill=SILVER)
    d.rounded_rectangle([130,860,950,1020],radius=22,fill=(10,18,30),outline=TEAL,width=2)
    txt="Keep answers short and in simple English."; n=int(max(0,t-9.5)*24); shown=txt[:n]
    for k,l in enumerate(wrap(d,shown+("|" if (t*2)%1<0.6 and n<len(txt) else ""),FT(PR,34),780)[:2]): d.text((155,880+k*50),l,font=FT(PR,34),fill=(230,240,245))
    d.text((130,1090),"Use for all new chats",font=FT(PR,32),fill=WHITE,anchor="lm"); on=ease((t-12.6)/0.3)
    d.rounded_rectangle([780,1062,930,1118],radius=28,fill=(60,70,85) if on<0.5 else TEAL); d.ellipse([786+on*88,1068,786+on*88+44,1112],fill=WHITE)
def scene_B(im,t,lt):
    label(im,"FEATURE 1",t,8.0,300)
    kin(im,chunk(8.3,9.2),"custom instructions",400,t,size=82,maxw=1000)
    if t>8.5: settings_card(im,t,lt)
    cap(im,t,10.0,14.0,"preferences once",1260,size=70)
def file_card(im,x,y,ext,col,s=1.0):
    d=ImageDraw.Draw(im,"RGBA"); w,h=int(200*s),int(250*s); d.rounded_rectangle([x-w/2,y-h/2,x+w/2,y+h/2],radius=22,fill=(245,247,250,255)); d.rounded_rectangle([x-w/2+20,y-h/2+24,x+w/2-20,y-h/2+24+int(56*s)],radius=14,fill=col)
    d.text((x,y-h/2+24+int(28*s)),ext,font=FT(PB,int(34*s)),fill=WHITE,anchor="mm")
    for k in range(3): d.rounded_rectangle([x-w/2+24,y-h/2+120*s+k*34*s,x+w/2-24-(k*18),y-h/2+134*s+k*34*s],radius=7,fill=(205,212,222))
def scene_C(im,t,lt):
    label(im,"FEATURE 2",t,15.0,300); kin(im,chunk(15.5,16.5),"file analysis",400,t,size=96,maxw=1000)
    p=ease((t-15.8)/0.5)
    if p>0 and COMP:
        fr=COMP[int((t*25)%len(COMP))]; sprite(im,fr,230,830,int(340*p))
    p2=pop(t,16.0)
    if p2>0.02: sprite(im,CHATGPT,830,830,int(250*p2))
    d=ImageDraw.Draw(im,"RGBA")
    for i,(ext,col) in enumerate([("PDF",(220,70,60)),("XLSX",(40,150,90)),("DOC",(50,110,210))]):
        t0=17.2+i*0.7; q=ease((t-t0)/0.8)
        if 0<q<1: file_card(im,430+q*200,830,ext,col,0.55)
    if t>17.0:
        for k in range(3):
            a=int(200*((math.sin(t*5-k)+1)/2)); d.polygon([(470+k*50,960),(500+k*50,980),(470+k*50,1000)],fill=GOLD+(a,))
    q=ease((t-19.9)/0.4)
    if q>0:
        d.rounded_rectangle([150,1040+(1-q)*30,720,1130+(1-q)*30],radius=36,fill=(14,150,135,int(255*q))); d.text((190,1085+(1-q)*30),"Summarize this report",font=FT(PS,36),fill=(255,255,255,int(255*q)),anchor="lm")
    cap(im,t,17.1,21.0,"ask questions",1260,size=70)
def scene_D(im,t,lt):
    label(im,"FEATURE 3",t,21.2,300); kin(im,chunk(21.9,22.9),"image understanding",400,t,size=78,maxw=1000)
    card(im,(170,620,910,1110),fill=(20,34,52)); d=ImageDraw.Draw(im,"RGBA")
    sky=Image.new("RGB",(700,440),(0,0,0)); sd=ImageDraw.Draw(sky)
    for y in range(440): sd.line([(0,y),(700,y)],fill=(int(250-y*0.2),int(150+y*0.1),int(90+y*0.3)))
    sd.ellipse([470,90,590,210],fill=(255,230,150)); sd.polygon([(0,440),(200,190),(400,440)],fill=(70,60,100)); sd.polygon([(250,440),(480,250),(700,440)],fill=(50,45,80))
    im.paste(sky,(190,640))
    sc=ease((t-23.0)/3.0)
    if 23.0<t<26.2: d.rectangle([190,640+sc*440-4,890,640+sc*440+4],fill=TEAL+(230,))
    for tt,(x1,y1,x2,y2,lab) in [(24.0,(655,720,785,850,"sun")),(24.8,(250,820,600,1080,"mountains"))]:
        q=ease((t-tt)/0.3)
        if q>0:
            d.rounded_rectangle([x1,y1,x2,y2],radius=8,outline=GOLD+(int(255*q),),width=5); f=FT(PS,28); w=d.textlength(lab,font=f)+30; d.rounded_rectangle([x1,y1-44,x1+w,y1-6],radius=8,fill=GOLD+(int(255*q),)); d.text((x1+15,y1-25),lab,font=f,fill=(24,20,10),anchor="lm")
    cap(im,t,23.6,27.3,"explain or analyze",1260,size=70)
def scene_E(im,t,lt):
    q=pop(t,27.5,0.5)
    if q>0.02: sprite(im,JOY,RW/2,720,int(340*q),rot=math.sin(t*9)*4)
    cap(im,t,27.2,30.4,"save you hours",1120,size=88)
def scene_F(im,t,lt):
    q=pop(t,30.8,0.5)
    if q>0.02: sprite(im,ROLL,RW/2,640,int(300*q),rot=math.sin(t*8)*5)
    cap(im,t,30.5,33.2,"only for simple questions",1060,size=88); cap(im,t,33.5,35.4,"actually do",1060,size=88)
def scene_G(im,t,lt):
    p=back((t-35.4)/0.6); w=int(LOGO.width*0.9*max(p,0.05))
    if w>2: l=LOGO.resize((w,int(w*LOGO.height/LOGO.width)),Image.LANCZOS); im.paste(l,((RW-w)//2,640-l.height//2),l)
    cap(im,t,35.6,38,"Follow",880,size=92)
    d=ImageDraw.Draw(im,"RGBA"); s=1+0.04*math.sin(t*6); q=ease((t-36.4)/0.4)
    if q>0:
        w2=int(620*s); d.rounded_rectangle([RW/2-w2/2,1300,RW/2+w2/2,1400],radius=50,fill=TEAL+(int(255*q),)); d.text((RW/2,1350),"@logicloom.tech",font=FT(PB,44),fill=(6,20,26,int(255*q)),anchor="mm")
SCN={"A":scene_A,"B":scene_B,"C":scene_C,"D":scene_D,"E":scene_E,"F":scene_F,"G":scene_G}
def frame(t):
    for k,(a,b) in SC.items():
        if a<=t<b or (k=="G" and t>=b): break
    im=R.bgf("red" if k=="F" else "navy"); SCN[k](im,t,t-a)
    d=ImageDraw.Draw(im,"RGBA")
    w=int(LOGO.width*54/LOGO.height); l=LOGO.resize((w,54),Image.LANCZOS)
    if k not in("G",): im.paste(l,((RW-w)//2,110),l)
    x=(t-a)/0.28
    if 0<x<1: sx=-400+x*(RW+800); d.rectangle([sx,0,sx+260,RH],fill=TEAL+(70,))
    d.rectangle([0,0,int(RW*t/T_END),10],fill=TEAL); return im
EVENTS=[(0.2,"pop",0.4),(0.9,"pop",0.25),(1.35,"pop",0.25),(1.8,"pop",0.25),(4.2,"pop",0.45),(7.85,"whoosh",0.35),(8.5,"pop",0.4),(9.4,"typing",0.3),(14.95,"whoosh",0.35),(15.8,"pop",0.4),(16.0,"pop",0.4),(19.9,"pop",0.4),(21.3,"whoosh",0.35),(22.0,"pop",0.4),(24.0,"pop",0.4),(24.8,"pop",0.4),(27.2,"whoosh",0.35),(27.5,"pop",0.5),(30.3,"whoosh",0.35),(30.8,"pop",0.4),(35.4,"whoosh",0.35),(35.9,"notif",0.4)]
def render(path,vo,music="hitslab-soft-background-626448.mp3"):
    T=T_END; cmd=[FFMPEG,"-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{RW}x{RH}","-r","24","-i","-","-i",vo,"-stream_loop","-1","-i",f"{AUDIO}/{music}"]
    for n in SFX: cmd+=["-i",f"{AUDIO}/{SFX[n]}"]
    idx={n:3+i for i,n in enumerate(SFX)}
    fc=[f"[1:a]apad=pad_dur=2,atrim=0:{T},volume=1.0[v]",f"[2:a]atrim=0:{T},asetpts=PTS-STARTPTS,afade=t=in:d=0.6,afade=t=out:st={T-1.5}:d=1.5,volume=0.09[m]"]; labs=["[v]","[m]"]
    for k,(t,n,v) in enumerate(EVENTS):
        L=SFXLEN[n]; ms=int(t*1000); fc.append(f"[{idx[n]}:a]atrim=0:{L},afade=t=out:st={max(L-0.15,0.01)}:d=0.15,volume={v},adelay={ms}|{ms}[s{k}]"); labs.append(f"[s{k}]")
    fc.append("".join(labs)+f"amix=inputs={len(labs)}:duration=longest:dropout_transition=0:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,atrim=0:{T}[a]")
    cmd+=["-filter_complex",";".join(fc),"-map","0:v","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t",f"{T}","-movflags","+faststart",path]
    pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(int(T*24)): pr.stdin.write(np.asarray(frame(i/24).convert("RGB")).tobytes())
    pr.stdin.close(); pr.wait()
