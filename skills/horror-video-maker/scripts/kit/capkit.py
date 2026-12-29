# Shared finishing: Roman-letter captions, subscribe popup, AI with Anshu creator credit.
import subprocess,os,sys,math
from PIL import Image,ImageDraw,ImageFont
import glob
def _find():
    dirs=('/data/user/0/ai.antigem/files/home/projects/.agents/skills/lokkatha-horror/assets','/data/user/0/ai.antigem/files/home/projects/lemo-opuscar/films/brahmarakshas-vs-wendigo-part2/fonts','/data/user/0/ai.antigem/files/home/projects/horror_story_studio/sookhe_kuen_2d/fonts','/data/user/0/ai.antigem/files/usr/share/fonts','/usr/share/fonts','/Library/Fonts','/System/Library/Fonts',os.path.expanduser('~/.fonts'),'C:/Windows/Fonts')
    fs=[f for d in dirs if os.path.isdir(d) for f in glob.glob(d+'/**/*.*',recursive=True) if f.lower().endswith(('.ttf','.otf'))]
    for n in('Montserrat[wght]','Montserrat-Black','Montserrat','Poppins-Bold','NotoSansDevanagari','DejaVuSans-Bold','arialbd','Arial Bold'):
        for f in fs:
            if n.lower() in os.path.basename(f).lower() and 'italic' not in f.lower(): return f
    return fs[0]
FONT=_find()
def font(sz,w=900):
    f=ImageFont.truetype(FONT,sz)
    try:f.set_variation_by_axes([w])
    except Exception:pass
    return f
COL=dict(W=(246,246,246),Y=(255,210,74),R=(255,84,70),G=(178,236,132),B=(150,205,255))
def cap(t,c,sz,path):
    while True:
        f=font(sz);S=Image.new('RGBA',(1020,280));d=ImageDraw.Draw(S);b=d.multiline_textbbox((510,140),t,font=f,anchor='mm',align='center',spacing=6,stroke_width=9)
        if b[2]-b[0]<=990 or sz<40:break
        sz-=4
    d.multiline_text((515,147),t,font=f,anchor='mm',align='center',spacing=6,stroke_width=10,fill=(0,0,0,150),stroke_fill=(0,0,0,150))
    d.multiline_text((510,140),t,font=f,anchor='mm',align='center',spacing=6,stroke_width=8,fill=COL[c]+(255,),stroke_fill=(6,6,8,255));S.save(path)
def credit_badge(path,text='AI with Anshu'):
    W,H=640,120;S=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(S)
    f=font(38,800);b=d.textbbox((W//2,H//2),text,font=f,anchor='mm')
    pw=int((b[2]-b[0])+68);ph=int((b[3]-b[1])+36)
    x0,y0=(W-pw)//2,(H-ph)//2;x1,y1=x0+pw,y0+ph
    d.rounded_rectangle((x0,y0+4,x1,y1+4),ph//2,fill=(0,0,0,110))
    d.rounded_rectangle((x0,y0,x1,y1),ph//2,fill=(14,14,18,185),outline=(255,210,74,210),width=3)
    d.text((W//2,H//2),text,font=f,anchor='mm',fill=(255,255,255,245),stroke_width=2,stroke_fill=(0,0,0,180))
    S.save(path)
def popup(dirp,line='Agli kahani miss mat karna',dur=2.4,fps=24):
    os.makedirs(dirp,exist_ok=True);n=int(dur*fps);W,H=1080,460;clk=1.05
    for i in range(n):
        t=i/fps;S=Image.new('RGBA',(W*2,H*2));d=ImageDraw.Draw(S)
        s=min(1,t/.30);s=1+2.2*(s-1)**3+1.2*(s-1)**2;pr=max(0,1-abs(t-clk)/.10)*.07;s=max(.02,s)*(1-pr)
        on=t>clk;cx,cy=W,H-40;w,h=int(420*s*1.55),int(120*s*1.25)
        c=(205,18,18) if not on else (92,92,98)
        d.rounded_rectangle((cx-w,cy-h+14,cx+w,cy+h+14),h//2+20,fill=(0,0,0,120));d.rounded_rectangle((cx-w,cy-h,cx+w,cy+h),h//2+20,fill=c+(255,),outline=(255,255,255,235),width=max(1,int(7*s)))
        f=font(max(8,int(104*s)),800);d.text((cx-int(70*s),cy),'SUBSCRIBED' if on else 'SUBSCRIBE',font=f,anchor='mm',fill=(255,255,255,255))
        bx,by=cx+int(505*s)+0,cy;a=(math.sin((t-clk)*34)*.35*math.exp(-(t-clk)*2.2)) if on else 0;B=Image.new('RGBA',(300,300));e=ImageDraw.Draw(B)
        e.pieslice((70,50,230,210),180,360,fill=(255,255,255,255));e.rectangle((70,128,230,200),fill=(255,255,255,255));e.polygon([(70,190),(230,190),(258,222),(42,222)],fill=(255,255,255,255));e.ellipse((128,214,172,252),fill=(255,255,255,255));e.ellipse((138,34,162,60),fill=(255,255,255,255))
        z=max(2,int(190*s));B=B.rotate(math.degrees(a),resample=Image.BICUBIC,center=(150,45)).resize((z,z),Image.LANCZOS);S.alpha_composite(B,(int(bx-z/2)+0,int(by-z/2)))
        k=min(1,max(0,(t-.35)/.5));k=1-(1-k)**3
        if t<1.75: # pointer
            px,py=cx+int(180+520*(1-k)),cy+int(60+330*(1-k));q=1-.14*max(0,1-abs(t-clk)/.10);pts=[(0,0),(0,132),(31,104),(53,155),(80,143),(58,94),(99,91)];pp=[(px+x*1.25*q,py+y*1.25*q) for x,y in pts];d.polygon(pp,fill=(255,255,255,255));d.line(pp+[pp[0]],fill=(0,0,0,255),width=8,joint='curve')
        if t>.25 and line: f2=font(92,800);d.text((cx,cy+h+125),line,font=f2,anchor='mm',fill=(255,255,255,int(255*min(1,(t-.25)*5))),stroke_width=9,stroke_fill=(0,0,0,int(230*min(1,(t-.25)*5))))
        S.resize((W,H),Image.LANCZOS).save(f'{dirp}/{i:03d}.png')
    return n
def finish(src,aud,out,caps,total,pop_at,pop_y=760,line='Agli kahani miss mat karna',capy=1400,small=False,work='capwork',pop=True,credit='AI with Anshu'):
    L=os.path.exists('LONG');VW,VH=(1920,1080) if L else (1080,1920)
    if L: pop_y=560 if pop_y==760 else min(pop_y,600);capy=790 if capy==1400 else min(capy,790)
    os.makedirs(work,exist_ok=True);n=popup(work+'/pop',line,max(.1,total-pop_at))
    credit_badge(work+'/credit.png',credit)
    c_start_d=min(3.2,total);c_end_s=max(0,pop_at);c_end_d=max(.5,total-c_end_s);cy=36 if L else 96
    a=['ffmpeg','-y','-v','error','-i',src,'-i',aud,'-framerate','24','-start_number','0','-i',work+'/pop/%03d.png'];f=f'[0:v]scale={VW}:{VH},tpad=stop_mode=clone:stop_duration=5[v0];'
    for i,c in enumerate(caps):
        t,col,s,e=c[:4];sz=c[4] if len(c)>4 else 78;y=min(c[5],790) if L and len(c)>5 else c[5] if len(c)>5 else capy;cap(t,col,sz,f'{work}/c{i:02d}.png');d=e-s
        a+=['-loop','1','-framerate','24','-t','%.3f'%d,'-i',f'{work}/c{i:02d}.png'];f+=f'[{i+3}:v]format=rgba,fade=t=in:d=0.07:alpha=1,fade=t=out:st={max(0,d-.07):.3f}:d=0.07:alpha=1,setpts=PTS-STARTPTS+{s}/TB[p{i}];[v{i}][p{i}]overlay={(VW-1020)//2}:{y}:eof_action=pass[v{i+1}];'
    ci=len(caps)+3
    a+=['-loop','1','-framerate','24','-t','%.3f'%c_start_d,'-i',work+'/credit.png','-loop','1','-framerate','24','-t','%.3f'%c_end_d,'-i',work+'/credit.png']
    f+=f'[{ci}:v]format=rgba,fade=t=in:d=0.25:alpha=1,fade=t=out:st={max(0,c_start_d-0.35):.3f}:d=0.35:alpha=1,setpts=PTS-STARTPTS[cr1];[v{len(caps)}][cr1]overlay={(VW-640)//2}:{cy}:eof_action=pass[vc1];'
    f+=f'[{ci+1}:v]format=rgba,fade=t=in:d=0.25:alpha=1,fade=t=out:st={max(0,c_end_d-0.25):.3f}:d=0.25:alpha=1,setpts=PTS-STARTPTS+{c_end_s}/TB[cr2];[vc1][cr2]overlay={(VW-640)//2}:{cy}:eof_action=pass[vc2];'
    f+=f"[2:v]setpts=PTS-STARTPTS+{pop_at}/TB[pp];[vc2][pp]overlay={(VW-1080)//2}:{pop_y if pop else 5000}:eof_action=pass{f',scale={VW//2}:{VH//2}' if small else ''}[vv];"
    # soft pop + click for the button
    pv=1 if pop else 0
    f+=f"sine=f=520:d=0.09:r=48000,volume='{.5*pv}*exp(-30*t)':eval=frame,adelay={int(pop_at*1000)}:all=1[s1];sine=f=1900:d=0.05:r=48000,volume='{.35*pv}*exp(-60*t)':eval=frame,adelay={int((pop_at+1.05)*1000)}:all=1[s2];[1:a]apad[a0];[a0][s1][s2]amix=inputs=3:normalize=0:duration=first,atrim=0:{total},alimiter=limit=0.88:level=false[aa]"
    a+=['-filter_complex',f,'-map','[vv]','-map','[aa]','-t',str(total),'-c:v','libx264','-preset','medium','-crf','20','-maxrate','9M','-bufsize','14M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',out]
    r=subprocess.run(a,capture_output=True,text=True)
    if r.returncode: print(r.stderr[:1500]);sys.exit(1)
