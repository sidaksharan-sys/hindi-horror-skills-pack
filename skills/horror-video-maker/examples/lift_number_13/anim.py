import sys, numpy as np, subprocess
from body import *
FPS=24
def env(name):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'aud/{name}.mp3','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32);h=160;n=len(x)//h;e=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1));br=np.sqrt((np.diff(x[:n*h],prepend=0).reshape(n,h)**2).mean(1))/(e+1e-4);k=np.hanning(9);k/=k.sum();e=np.convolve(e,k,'same');br=np.convolve(br,k,'same');return np.clip(e/np.percentile(e,95),0,1.2),br
A={n:env(n) for n in('riya','kid','guard')}
LN=[('riya',0,3.45,.4),('kid',0,2.5,4.1),('guard',0,2.55,6.9),('riya',5.25,8.1,9.6),('guard',4.15,7.65,12.7),('riya',9.2,11.5,16.4),('kid',5.2,8.3,18.9),('guard',9.2,12.2,22.2),('riya',12.5,15.2,25.3),('kid',10.7,13.7,28.2),('guard',13.65,16.1,31.5),('riya',16.05,18.28,36.0),('kid',18.6,22.6,41.6)]
def lips(who,T,g=1.):
    for n,a,b,t0 in LN:
        if n==who and t0<=T<t0+b-a:
            e,br=A[n];i=min(len(e)-1,int((a+T-t0+.02)*100));v=e[i];return dict(jaw=float(.22*g*v**.8*(1 if v>.06 else 0)),pucker=float(np.clip((.42-br[i])*2.2,0,1)*min(1,v*2.5)))
    return dict(jaw=0,pucker=0)
def S_(a,b,x): t=np.clip((x-a)/(b-a),0,1);return float(t*t*(3-2*t))
def lerp(a,b,t): return tuple(np.array(a,float)*(1-t)+np.array(b,float)*t)
def wob(t,s=0,f=1.): return .5*np.sin(t*1.7*f+s)+.3*np.sin(t*2.9*f+s*2.1)+.2*np.sin(t*5.3*f+s*3.3)
def blinks(T,ts): return max([0]+[1-S_(.03,.10,abs(T-b)) for b in ts])
def hh(c,T,a=.010,s=0): return tuple(np.array(c,float)+a*np.array([wob(T,s),wob(T,s+4),wob(T,s+8)]))
def box(f,mat,c,s,q,R=None): f.I('slab',mat,Tm(R,c)@Tm(None,(0,0,0),s),[s[0],s[1],s[2],c[1],0,0,0,0]+list(q))
ST=[.40,.43,.44,1.15,.8]
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}
SP=dict(a=(0,1,0),g=(0,0,0),d=(0,-1,0),f=(-.5,.5,1),b=(.5,.5,1),e=(-.5,-.5,1),c=(.5,-.5,1))
def disp(f,M,num,h=.11,k=5.,c=(1.,.07,.03)):
    s=str(num)
    for i,ch in enumerate(s):
        ox=(i-(len(s)-1)/2)*h*1.75
        for g in SEG[ch]:
            x,y,v=SP[g];f.I('cube',15,M@Tm(None,(ox+x*h,y*h,.012),(.024,h*.80,.01) if v else (h*.80,.024,.01)),[0]*8+[.05,0,0]+[k*q for q in c])
def flick(T):
    v=1.
    for a,b in((6.6,6.75),(12.4,12.62),(18.72,18.95),(21.95,22.2),(27.2,27.42),(27.6,27.7),(33.6,33.75),(33.85,34.02)):
        if a<=T<b:v=.12
    if 25<T<28 or 34<T<38.5: v*=.55+.45*(np.sin(T*37)*np.sin(T*23+1)>-.35)
    return v*(1+.02*np.sin(T*50))
def floorno(T):
    for t,n in((27.9,13),(25.6,12),(22.4,11),(18.9,10),(15.6,9),(12.6,8),(9.5,7),(6.9,6),(3.6,5),(0,4)):
        if T>=t:return n
PM=Tm(ry(np.pi/2),(-1.83,0,.95))   # panel frame on left wall
def panel(f,T,hit=0):
    f.I('cube',10,PM@Tm(None,(0,2.75,.02),(.72,2.5,.05)),[0]*8+[.22,.225,.23]);f.I('cube',15,PM@Tm(None,(0,3.66,.05),(.52,.36,.02)),[0]*8+[.01,.004,.004,0,0,0]);disp(f,PM@Tm(None,(0,3.66,.055)),floorno(T))
    for j in range(5):
        for i in range(7): f.I('cube',15,PM@Tm(rz(.78),(-.18+.06*i,3.12+.055*j,.05),(.026,.026,.012)),[0]*8+[.004,.004,.005,0,0,0])
    tk=any(n=='guard' and t0<=T<t0+b-a for n,a,b,t0 in LN);f.I('cube',15,PM@Tm(None,(.27,3.40,.05),(.035,.035,.02)),[0]*8+[.05,.0,.0]+([5.,.2,.1] if tk and int(T*9)%3 else [.15,0,0]))
    n=0
    for j in range(6):
        for i in range(2):
            n+=1;c=PM@Tm(None,(-.14+.28*i,1.75+.21*j,.05));lit=T>25.2 and int(T*7+n*1.7)%3==0;f.I('cube',10,c@Tm(None,(0,0,0),(.17,.15,.035)),[0]*8+[.33,.33,.32]);disp(f,c@Tm(None,(0,0,.012)),n,.030,.0 if not lit else 3.,(1.,.45,.08)) if lit else f.I('cube',15,c@Tm(None,(0,0,.018),(.075,.075,.006)),[0]*8+[.10,.09,.07,0,0,0])
def lift(f,T,door=0.,front=True,left=True,back=True,right=True,k=1.,ceil=True,key=True,out=None):
    fl=flick(T)*k;W=1.9;H=5.0
    box(f,22,(0,-.05,0),(3.9,.1,3.9),[.20,.20,.19,.62,.055,.058,.06])
    if back:box(f,21,(0,H/2,-W-.05),(3.9,H,.1),ST);f.I('cube',10,Tm(None,(0,1.95,-W+.10),(3.3,.07,.07)),[0]*8+[.42,.42,.41])
    if right:box(f,21,(W+.05,H/2,0),(.1,H,3.9),ST);f.I('cube',10,Tm(None,(W-.10,1.95,-.1),(.07,.07,3.2)),[0]*8+[.42,.42,.41])
    if left:box(f,21,(-W-.05,H/2,0),(.1,H,3.9),ST);panel(f,T)
    if ceil:
        box(f,21,(0,H+.05,0),(3.9,.1,3.9),[.16,.17,.17,1.3,.9]);f.I('cube',15,Tm(None,(0,H-.03,0),(1.7,.06,.62)),[0]*8+[.5,.5,.5]+[2.9*fl,3.5*fl,3.1*fl])
        for z in(-.36,.36):f.I('cube',10,Tm(None,(0,H-.06,z),(1.86,.12,.06)),[0]*8+[.1,.1,.1])
    if front:
        for s in(-1,1):box(f,21,(s*1.55,H/2,W+.08),(.7,H,.16),ST)
        box(f,21,(0,4.55,W+.08),(2.6,.9,.16),ST)
        for s in(-1,1):box(f,21,(s*(.61+1.12*door),2.05,W+.12),(1.22,4.1,.06),[.34,.37,.38,.61,1.])
    if key:
        f.light((0,H-.15,.1),(0,0,-.1),84,tuple(np.array([5.6,6.9,5.7])*fl),1.5,.0035*fl,1536,16);f.light((0,1.2,0),(0,3,0),180,tuple(np.array([.20,.26,.22])*fl),2.2,0,0)
    f.light((-1.3,3.6,.95),(0,2,0),180,(.42,.02,.012),.6,0,0)
    f.amb((.012,.017,.017),(.010,.013,.013));f.fog((.006,.011,.011),.03)
RK=dict(kh=(.50,.27,.030),pant=(.40,.36,.30));RF=[1.10,(.50,.27,.030),1,(.60,.10,.05)]
def riya(f,T,pos=(-.62,0,.35),yaw=0,h=(0,0,0),R=None,L=None,face={},**k):
    return man(f,pos,yaw,.345,h=h,R=R,L=L,t=T,who='boy',gear=False,cap=False,frock=RF,hands=('h_relax','h_relax'),face={**dict(girl=1,ht=T,hair=(.018,.012,.010),worry=.45,iris=(.12,.055,.022),tone=0),**face,**lips('riya',T,1.15)},**{**RK,**k})
KS=.245
def kid(f,T,pos=(1.22,0,-1.22),yaw=2.36,h=(0,0,0),face={},R=None,L=None,**k):
    return man(f,pos,yaw,KS,h=h,R=R,L=L,t=T,who='boy',gear=False,cap=False,hs=1.12,kh=(.50,.40,.40),pant=(.42,.33,.30),frock=[.92,(.50,.36,.37),2,(.36,.10,.12)],hands=('h_relax','h_relax'),dead=k.pop('dead',.75),face={**dict(girl=2,hair=(.012,.010,.012),dead=.75,iris=(.004,.004,.004),pupil=.75,worry=-.2),**face,**lips('kid',T,1.15)},**k)
def guard(f,T,pos=(0,0,3.2),yaw=np.pi,h=(0,0,0),face={},R=None,L=None,**k):
    return man(f,pos,yaw,.37,h=h,R=R,L=L,t=T,who='man',kh=(.12,.14,.20),pant=(.05,.055,.075),dead=1.,hands=k.pop('hands',('h_relax','h_relax')),face={**dict(dead=1.,white=1,pupil=.08,fang=True,worry=-.5,glow=.5),**face},**k)
def corridor(f,T,k=1.):
    box(f,22,(0,-.05,6.),(5,.1,8),[.13,.13,.12,.62,.035,.035,.036])
    for s in(-1,1):box(f,23,(s*2.5,2.5,6.),(.1,5,8),[.16,.19,.17,1.9,.05,.075,.065])
    box(f,23,(0,2.5,10.),(5,5,.1),[.16,.19,.17,1.9,.05,.075,.065])
def fill(f,p,k=1.,c=(.85,1.05,1.),r=1.6): f.light(p,(0,0,0),180,tuple(np.array(c)*k*.75),r,0,0)
def look_(T): return (.0,0)
# ------------------------------------------------ shots
def s1(f,t,T):
    u=S_(-.5,4.0,t);f.cam(hh(lerp((.25,2.7,7.2),(.10,2.75,4.2),u),T,.012),lerp((.0,2.4,0),(-.02,2.25,-.6),u),48,0,lerp((7.0,),(4.4,),u)[0],2);lift(f,T,door=1.-.0*u);corridor(f,T)
    tr=S_(.2,1.0,t);riya(f,T,yaw=.9*tr,h=(.75*tr,.10*tr,.05));kid(f,T,h=(0,.12,0));fill(f,(-.2,2.8,2.6),.9);f.post(1.35,.5,.02,T,.88)
def s2(f,t,T):
    u=S_(0,2.8,t);f.cam(hh(lerp((-.10,2.1,.55),(.28,2.06,.0),u),T,.008),(1.22,1.93,-1.22),43,.02*u,lerp((2.2,),(1.55,),u)[0],6);lift(f,T,front=False,left=False);kid(f,T,h=(.03*np.sin(T*23)*S_(1.8,2.2,t),.10,.10*S_(.5,2.4,t)));fill(f,(-.1,2.6,.2),.8);f.post(1.3,.5,.02,T,.85)
def s3(f,t,T):
    u=S_(0,2.7,t);f.cam(hh(lerp((-.55,3.05,1.35),(-.80,3.25,1.12),u),T,.007),(-1.83,3.42,.92),50,-.02,lerp((1.35,),(1.08,),u)[0],8);lift(f,T,front=True,door=0,right=False,back=True);fill(f,(-.7,3.3,1.3),.9);f.post(1.35,.5,.02,T,.9)
def rcu(f,T,c0,c1,u,tgt,fov=38,**k):
    c=lerp(c0,c1,u);f.cam(hh(c,T,.009),tgt,fov,k.pop('roll',0),float(np.linalg.norm(np.subtract(c,k.pop('foc',tgt)))),k.pop('ap',6));lift(f,T,**k)
def s4(f,t,T):
    rcu(f,T,(-.30,2.95,2.35),(-.36,2.92,1.95),S_(0,3.1,t),(-.42,2.72,.2),44,front=False,ap=4);p=S_(1.0,1.5,t);riya(f,T,yaw=-.25,h=(-.45+.55*p,-.04,.05*wob(T)),R=lerp((-1.2,-5,.2),(-1.6,-2.9,-.6),p),face=dict(brow=.4,gaze=(-.25+.3*p,.10),blink=blinks(T,[10.7])));kid(f,T,h=(0,.12,.08));fill(f,(-.2,2.9,1.7),1.1);f.post(1.3,.48,.02,T,.88)
def cctv(f,T,u=0):
    f.cam((1.72+.004*np.sin(T*31),4.72,1.72),(-.42,1.35,-.42),64,.02,4.,0)
def cpost(f,T,ex=1.5): f.post(ex*(.93+.07*(int(T*12)%3>0)),.75,.085,T,.12)
def s5(f,t,T): # camera sees her alone
    cctv(f,T);lift(f,T,front=False,right=False,ceil=False);riya(f,T,yaw=-.2,h=(-.3+.9*S_(1.6,2.4,t),-.15,0),R=(-1.5,-3.,.6));f.light((1.5,4.4,1.5),(0,1,0),70,(1.6,1.9,1.7),2.4,0,0);cpost(f,T)
def s6(f,t,T): # terrified, the child now stands right behind her
    rcu(f,T,(-.42,3.0,1.85),(-.50,2.98,1.52),S_(0,2.5,t),(-.42,2.78,.2),42,front=False,ap=4);riya(f,T,yaw=0,h=(.10+.06*wob(T,1),-.02,.02*np.sin(T*31)),face=dict(worry=1.,brow=.5,lid=.7,pupil=.13,gaze=(.55*S_(1.3,1.9,t),0)));kid(f,T,pos=(.32,.62,-.75),yaw=np.pi,h=(0,.10,-.12));fill(f,(-.2,2.9,1.5),1.1);f.post(1.3,.52,.022,T,.85)
def s7(f,t,T): # head turns all the way round, body stays
    u=S_(0,3.3,t);f.cam(hh(lerp((.25,2.05,1.15),(.30,1.98,.62),u),T,.008),(.32,1.99,-.75),44,.03*u,lerp((1.8,),(1.25,),u)[0],6);lift(f,T,front=False,left=False);a=S_(.1,1.6,t);j=.05*np.sin(T*47)*(a>0)*(a<1);kid(f,T,pos=(.32,0,-.75),yaw=np.pi,h=(np.pi*a*.985+j,.06,.22*S_(1.6,2.6,t)),face=dict(smile=.75*S_(1.8,3.0,t),lid=-.1));fill(f,(.1,1.9,.7),1.2);f.post(1.3,.55,.024,T,.8)
def s8(f,t,T):
    sh=.012+.02*S_(.6,1.2,t);f.cam(hh((-.62,3.30,1.28),T*3,sh),(-1.83,3.44,.92),50,.05*wob(T*3),1.2,8);lift(f,T,right=False);fill(f,(-.7,3.3,1.3),.9);f.post(1.35,.55,.03,T,.9)
def s9(f,t,T): # hammers the buttons
    f.cam(hh((-1.70,3.18,1.72),T*2.4,.022),(-.70,2.72,.40),50,-.04,1.5,4);lift(f,T,front=False,left=False);p=.22*abs(np.sin(T*11));riya(f,T,pos=(-.72,0,.42),yaw=-.68,h=(.30*np.sin(T*2.6)+.08,-.03,0),R=(-.55,-2.75,2.25+p),L=(.75,-2.4,2.3-p),face=dict(worry=1.1,brow=.55,lid=.8,pupil=.13,gaze=(.2,0)));kid(f,T,pos=(.55,0,-.75),yaw=-.9,h=(0,-.1,.2),face=dict(smile=.5));fill(f,(-1.5,3.,1.5),1.1);f.post(1.3,.55,.03,T,.85)
def s9b(f,t,T): f.cam(hh((-.95,3.64,.95),T*2,.006),(-1.83,3.66,.93),44,.0,.8,8);lift(f,T,right=False,k=.35);f.post(1.4,.6,.035,T,1.)
def s10(f,t,T): # from her eyes: the child looks up
    u=S_(0,3.2,t);f.cam(hh(lerp((-.38,2.85,.45),(-.20,2.42,.18),u),T,.010),(.30,2.04,-.75),46,-.05*u,lerp((1.45,),(1.0,),u)[0],6);lift(f,T,front=False,left=False);kid(f,T,pos=(.30,0,-.75),yaw=-.50,h=(0,-.38,.18*S_(.3,2.4,t)),face=dict(smile=.45+.4*S_(2.2,3,t),brow=.3,lid=.1));fill(f,(-.3,2.6,.35),1.2);f.post(1.3,.55,.024,T,.8)
def s11(f,t,T): # looks at the speaker
    rcu(f,T,(-1.45,3.12,1.30),(-1.28,3.08,1.02),S_(0,2.7,t),(-.60,2.88,.35),44,front=False,left=False,ap=5);a=S_(.1,1.3,t);riya(f,T,yaw=-.35,h=(.55-1.05*a,-.03,.02*np.sin(T*33)),face=dict(worry=1.1,brow=.5,lid=.9,pupil=.11,tears=1.,gaze=(-.1,0)));kid(f,T,pos=(.55,0,-.55),yaw=-.75,h=(0,-.25,.25),face=dict(smile=.9));fill(f,(-1.2,3.1,1.0),1.);f.post(1.25,.58,.024,T,.8)
def s12(f,t,T): # doors part: he is standing there
    d=S_(.75,2.6,t);u=S_(.2,3.7,t);f.cam(hh(lerp((-.20,3.05,-1.45),(.0,3.0,-.55),u),T*1.6,.014),(.0,2.8,3.),46,.0,lerp((4.4,),(3.2,),u)[0],3);lift(f,T,door=d,back=False,k=.7);corridor(f,T);up=S_(2.5,3.0,t);guard(f,T,pos=(0,0,2.95-.35*S_(2.9,3.8,t)),h=(.03*np.sin(T*41)*up,.75*(1-up)-.05,.30*up),face=dict(smile=.5*up,jaw=.10*S_(3.0,3.8,t),lid=.6));f.light((0,4.6,5.5),(0,1.,3.),60,(1.6,.10,.05),1.6,.02,1024,12);fill(f,(0,2.9,.9),.75*(.2+d));f.post(1.35,.58,.028,T,.9)
def s13(f,t,T):
    q=np.random.default_rng(int(T*24)).normal(size=3);sh=.045;dz=.45*S_(0,.16,t)+.25*S_(.2,1.,t)+.40*S_(1.05,1.38,t);f.cam((q[0]*sh,3.02+q[1]*sh,-.15),(q[0]*sh,2.98+q[1]*sh,3.),46,q[2]*sh*1.4,1.55-dz,3);lift(f,T,door=1,back=False,k=.35,key=False);corridor(f,T)
    guard(f,T,pos=(0,0,1.65-dz),h=(q[0]*.08,-.16,q[2]*.12),R=(-1.15,-1.5,2.1),L=(1.15,-1.5,2.1),hands=('h_claw','h_claw'),face=dict(jaw=.40+.14*S_(0,.15,t)+.05*np.sin(T*41),worry=-.9,lid=.95,glow=1.2,stretch=.05,pupil=.06));on=1+.5*(int(T*24)%4==0);f.light((-.2,2.0,-.1),(0,3.,1.5),75,tuple(np.array([4.6,4.4,3.9])*on),1.2,0,1024,12);f.light((1.,4.4,2.6),(0,3,1.4),80,(3.,.15,.08),1.2,0,0);f.post(1.15,.5,.04,T,1,.12,1-S_(1.32,1.4,t))
def black(f,t,T): f.cam((0,2,5),(0,2,0),40);f.amb((0,0,0),(0,0,0));f.post(1,.3,.012,T,1,0,0.)
def s15(f,t,T): # cctv: three of them face the walls, then look up
    cctv(f,T);T2=5.;lift(f,41 if t<9 else T,front=False,right=False,ceil=False);g=t>.18 and t<.30
    a=[S_(3.0+.12*i,3.35+.12*i,t) for i in range(3)]
    H=lambda b,yaw,i:(b*a[i],(.35*(1-a[i])-.62*a[i]),.12*a[i])
    # look direction towards the camera at (1.72,4.72,1.72)
    def tw(p,yaw): d=np.arctan2(1.72-p[0],1.72-p[2])-yaw;return (d+np.pi)%(2*np.pi)-np.pi
    p=(-1.25,0,-.55);y=-np.pi/2-.2;riya(f,T,pos=p,yaw=y,h=H(tw(p,y),y,0),dead=.9,face=dict(dead=.9,white=1,pupil=.09,smile=.8*a[0],lid=.2,worry=0))
    p=(-.95,0,-1.25);y=np.pi+.3;guard(f,T,pos=p,yaw=y,h=H(tw(p,y),y,1),face=dict(smile=.9*a[1]))
    p=(.05,0,-1.05);y=np.pi-.1;kid(f,T,pos=p,yaw=y,h=H(tw(p,y),y,2),face=dict(smile=.85*a[2],glow=1.2 if a[2]>.5 else 0))
    f.light((1.5,4.4,1.5),(0,1,0),70,(1.6,1.9,1.7),2.4,0,0);cpost(f,T,1.5 if not(2.94<t<3.02 or 5.9<t<6.) else .25)
SH=[(0,4.0,s1),(4.0,6.8,s2),(6.8,9.5,s3),(9.5,12.6,s4),(12.6,16.3,s5),(16.3,18.8,s6),(18.8,22.1,s7),(22.1,25.2,s8),(25.2,27.6,s9),(27.6,28.2,s9b),(28.2,31.3,s10),(31.3,34.0,s11),(34.0,37.9,s12),(37.9,39.3,s13),(39.3,39.9,black),(39.9,47.6,s15)]
def build(times):
    S=Scene()
    for T0 in times:
        for a,b,fn in SH:
            if a<=T0+1e-6<b: f=S.frame();fn(f,T0-a,T0);break
    return S
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        ts=[float(x) for x in sys.argv[3].split(',')];w=int(sys.argv[4]);build(ts).still(sys.argv[2],w,w*16//9,False)
    else:
        i=int(sys.argv[2]);w=int(sys.argv[3]);a,b,fn=SH[i];build([k/FPS for k in range(int(np.ceil(a*FPS-1e-6)),int(np.ceil(b*FPS-1e-6)))]).write(f'out/sc{i:02d}_{w}.txt')
