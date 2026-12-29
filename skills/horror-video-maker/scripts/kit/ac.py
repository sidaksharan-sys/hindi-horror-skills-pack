import sys, os, numpy as np, subprocess
sys.path.insert(0,'.')
from body import *
FPS=24
A={};LN=[];SH=[]
def env(name):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f'aud/{name}.mp3','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32);h=160;n=len(x)//h;e=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1));br=np.sqrt((np.diff(x[:n*h],prepend=0).reshape(n,h)**2).mean(1))/(e+1e-4);k=np.hanning(9);k/=k.sum();e=np.convolve(e,k,'same');br=np.convolve(br,k,'same');return np.clip(e/np.percentile(e,95),0,1.2),br
def setlines(L): LN[:]=L;[A.__setitem__(n,env(n)) for n in {l[0] for l in L}]
def lips(who,T,g=1.15):
    for n,a,b,t0 in LN:
        if n==who and t0<=T<t0+b-a:
            e,br=A[n];i=min(len(e)-1,int((a+T-t0+.02)*100));v=e[i];return dict(jaw=float(.22*g*v**.8*(1 if v>.06 else 0)),pucker=float(np.clip((.42-br[i])*2.2,0,1)*min(1,v*2.5)))
    return dict(jaw=0,pucker=0)
def lp(who,T,face): return lips(who,T) if 'jaw' not in face else {}
def S_(a,b,x): t=np.clip((x-a)/(b-a),0,1);return float(t*t*(3-2*t))
def lerp(a,b,t): return tuple(np.array(a,float)*(1-t)+np.array(b,float)*t)
def wob(t,s=0,f=1.): return .5*np.sin(t*1.7*f+s)+.3*np.sin(t*2.9*f+s*2.1)+.2*np.sin(t*5.3*f+s*3.3)
def blinks(T,ts): return max([0]+[1-S_(.03,.10,abs(T-b)) for b in ts])
def hh(c,T,a=.010,s=0): return tuple(np.array(c,float)+a*np.array([wob(T,s),wob(T,s+4),wob(T,s+8)]))
def fire(T,s=0): return 1+.10*np.sin(T*9+s)+.07*np.sin(T*21.7+s)+.06*np.sin(T*4.3+s)
def box(f,mat,c,s,q,R=None): f.I('slab',mat,Tm(R,c)@Tm(None,(0,0,0),s),[s[0],s[1],s[2],c[1],0,0,0,0]+list(q))
def cube(f,mat,c,s,q,R=None): f.I('cube',mat,Tm(R,c)@Tm(None,(0,0,0),s),[0]*8+list(q))
def rod(f,a,b,r,q,mat=10): a=np.array(a,float);b=np.array(b,float);d=b-a;L=np.linalg.norm(d);R=look(d,(0,1,0) if abs(d[1])<.9*L else (0,0,1));f.I('cyl',mat,Tm(R@rx(np.pi/2),a)@Tm(None,(0,0,0),(r,L,r)),[0]*8+list(q))
def fill(f,p,k=1.,c=(1.,.68,.45),r=1.6): f.light(p,(0,0,0),180,tuple(np.array(c)*k*.75),r,0,0)
def cam(f,T,c0,c1,u,t0,t1=None,fov=40,roll=0,foc=None,ap=5,sh=.009,ff=1.):
    c=lerp(c0,c1,u);t=lerp(t0,t1 or t0,u);f.cam(hh(c,T,sh),t,fov,roll,float(np.linalg.norm(np.subtract(c,foc or t))),ap)
def jit(T,sd=0): return np.random.default_rng(int(T*24)+sd).normal(size=3)
def black(f,t,T): f.cam((0,2,5),(0,2,0),40);f.amb((0,0,0),(0,0,0));f.post(1,.3,.012,T,1,0,0.)
def embers(f,T,c,n=40,box=(1.6,3,1.6),seed=1,sp=.55,r=.018,col=(2.6,.75,.12)):
    g=np.random.default_rng(seed)
    for i in range(n):
        p=g.uniform(-1,1,3)*box;ph=g.uniform(0,6);y=(p[1]+g.uniform(.5,1.3)*sp*T*2+box[1])%(2*box[1])-box[1];k=.4+.6*(.5+.5*np.sin(T*g.uniform(4,9)+ph));f.P((c[0]+p[0]+.35*np.sin(T*1.1+ph)+.15*y,c[1]+y,c[2]+p[2]+.3*np.cos(T*.9+ph)),r*g.uniform(.4,1.2),tuple(k*q for q in col))
def dust(f,T,c,n=40,box=(2,1.6,2),seed=3,k=.10,r=.010,col=(1,1,1)):
    g=np.random.default_rng(seed)
    for i in range(n):
        p=g.uniform(-1,1,3)*box;ph=g.uniform(0,6,3);f.P(tuple(np.array(c)+p+.18*np.sin(T*.35+ph)),r*g.uniform(.4,1.3),tuple(k*q*(.5+.5*np.sin(T+ph[0])) for q in col))
def build(times,only=None):
    S=Scene()
    for T0 in times:
        for i,(a,b,fn) in enumerate(SH):
            if (only is None and a<=T0+1e-6<b) or only==i: f=S.frame();fn(f,T0-a,T0);break
    return S
def hh_(w): return w*9//16 if os.path.exists('LONG') else w*16//9   # frame height: a LONG file in the film folder means 16:9
def main():
    if len(sys.argv)<2:return
    if sys.argv[1]=='sheet':
        ts=[float(x) for x in sys.argv[3].split(',')];w=int(sys.argv[4]);build(ts).still(sys.argv[2],w,hh_(w),False)
    elif sys.argv[1]=='shot':
        i=int(sys.argv[2]);w=int(sys.argv[3]);a,b,fn=SH[i];build([k/FPS for k in range(int(np.ceil(a*FPS-1e-6)),int(np.ceil(b*FPS-1e-6)))],i).write(f'out/sc{i:02d}_{w}.txt')
