import numpy as np, subprocess, os
from model import rx,ry,rz
KIND=dict(boy=1,dadi=1,brow_boy=3,brow_old=3,teethl=2,fangl=2,flame=4)
def T(R=None,t=(0,0,0),s=1.):
    M=np.eye(4);R=np.eye(3) if R is None else R;M[:3,:3]=R@np.diag(np.broadcast_to(s,3));M[:3,3]=t;return M
SKINB=dict(tone=0,age=0,dead=0,ash=0,hair=1,bindi=0)
class Fr:
    def __init__(s,sc): s.o=[];s.sc=sc
    def cam(s,e,t,fov=35,roll=0,fd=None,ap=6):
        if fd is None: fd=np.linalg.norm(np.subtract(t,e))
        s.e=np.array(e,float);s.o.append('CAM %f %f %f %f %f %f %f %f %f %f'%(*e,*t,fov,roll,fd,ap))
    def fog(s,c,d): s.o.append('FOG %f %f %f %f'%(*c,d))
    def amb(s,a,b): s.o.append('AMB %f %f %f %f %f %f'%(*a,*b))
    def sky(s,m): s.o.append('SKY 1 %f %f %f'%tuple(m))
    def post(s,ex=1,vig=.35,gr=.03,tm=0,sat=1.05,red=0,fade=1): s.o.append('POST %f %f %f %f %f %f %f'%(ex,vig,gr,tm,sat,red,fade))
    def light(s,p,t,cone,c,r,scat=0,sh=1024,soft=10): s.o.append('L %f %f %f %f %f %f %f %f %f %f %f %f %d %f'%(*p,*t,np.cos(np.radians(cone)) if cone<180 else -1.1,*c,r,scat,sh,soft))
    def I(s,name,mat,M,q=(),fl=0): s.o.append('I %d %d %d '%(s.sc.mid(name),mat,fl)+' '.join('%.5f'%x for x in M[:3].ravel())+' %d '%len(q)+' '.join('%.4f'%x for x in q))
    def P(s,p,r,c): s.o.append('P %f %f %f %f %f %f %f'%(*p,r,*c))
    def txt(s): return 'F\n'+'\n'.join(s.o)+'\nE\n'
    # ---- props
    def diya(s,p,t,sc=1.,pw=9,lit=True,seed=0):
        M=T(None,p,sc);s.I('diya',8,M)
        s.I('disc',15,T(None,(p[0],p[1]-.07*sc,p[2]),.27*sc),[0]*8+[.10,.045,.01,0,0,0])
        if lit:
            a=np.sin(t*7.1+seed)*.10+np.sin(t*13.7+seed*2)*.06;b=np.sin(t*5.3+seed*3)*.08
            s.I('flame',9,T(None,(p[0],p[1]+.02*sc,p[2]+.36*sc),(.62*sc,.60*sc*(1+.08*np.sin(t*11+seed)),.62*sc)),[a,b,.05*np.sin(t*17+seed),0,0,0,0,0,pw],1)
    def char(s,who,pos=(0,0,0),yaw=0,sc=1.,h=(0,0,0),jaw=0,smile=0,brow=0,worry=0,stretch=0,squint=0,pucker=0,gaze=(0,0),blink=0,lid=0,breath=0,tone=0,dead=0,ash=0,black=0,glow=0,pupil=.22,fangs=False,body=True,cloth=None,hood=None,eyes=1.,loose=False,bodyyaw=None,iris=None,lean=0,scarf=True):
        old=who=='dadi';by=yaw if bodyyaw is None else bodyyaw;pv=np.array([0,-4.9,0]);Lm=T(rx(lean),pv-rx(lean)@pv);B=T(ry(by),pos,sc)@Lm
        R=ry(h[0])@rx(h[1])@rz(h[2]);piv=np.array([0,-1.0,-.12]);Hd=T(ry(yaw),pos,sc)@Lm@T(R,piv-R@piv)
        s.H=Hd
        d=[jaw-.022,smile,brow,worry,stretch,squint,pucker,0]
        s.I(who,0,Hd,d+[tone,1. if old else 0,dead,ash,(2 if old else 1),1 if old else 0])
        hc=(.055,.050,.050) if (old and not loose) else (.020,.013,.010) if not loose else (.010,.010,.012)
        s.I(('hair_loose' if loose else 'hair_old') if old else 'hair_boy',2,Hd,[0]*8+list(hc))
        s.I('brow_old' if old else 'brow_boy',2,Hd,[0,0,brow,worry,0,0,0,0]+([.10,.095,.09] if old else [.016,.010,.008]))
        tu,tl=('fangu','fangl') if fangs else ('teethu','teethl')
        s.I(tu,12,Hd,[0]*8+[.9 if fangs else .55 if old else .1]);s.I(tl,12,Hd,d+[.9 if fangs else .55 if old else .1])
        ir=iris if iris is not None else ((.30,.34,.33) if old else (.13,.055,.022))
        for sx in(-1,1):
            E=Hd@T(None,(sx*.345,.10,.545))
            s.I('eye',1,E@T(ry(gaze[0]+sx*.03)@rx(-gaze[1]),(0,0,0),.245*eyes),[0]*8+list(ir)+[pupil,black,glow])
            sk=[0]*8+[tone,1. if old else 0,dead,ash,0,0]
            up=-(.62+.55*lid)*(1-blink)+.16*blink-gaze[1]*.35*(1-blink)*-1*0-(-gaze[1])*0
            up=(-.50-.55*lid-.45*gaze[1])*(1-blink)+.20*blink; lo=(.52+.25*lid-.30*gaze[1]-.35*squint)*(1-blink)+.12*blink
            tilt=sx*(-.10-.12*worry)
            s.I('lidu',0,E@T(rz(tilt)@rx(up),(0,0,0),1.0),sk);s.I('lidl',0,E@T(rz(-sx*.05)@rx(lo),(0,0,0),1.0),sk)
        if body:
            c=cloth or ((.36,.030,.022) if not old else (.030,.105,.045));ac=tuple(np.array(cloth)*.8) if cloth is not None else (.85,.55,.16) if not old else (.62,.50,.22)
            s.I(('shawl_dadi' if hood is not False else 'shawl_boy') if old else 'shawl_boy',3,B,[breath*1.,0,0,0,0,0,0,0,*c,1,*ac,4.2]) 
            s.I('torso',3,B,[breath,0,0,0,0,0,0,0,*((.20,.13,.075) if not old else (.022,.050,.030) if cloth is None else tuple(np.array(cloth)*.75)),2 if not old else 0,.42,.30,.18,4.0])
        return Hd
    def limb(s,a,b,sc=1,col=(.2,.13,.075),pat=2):
        a=np.array(a,float);b=np.array(b,float);z=b-a;L=np.linalg.norm(z);z/=L;x=np.cross((0,1,0),z);x/=np.linalg.norm(x)+1e-9;y=np.cross(z,x);R=np.stack([x,y,z],1)
        s.I('arm',3,T(R,a,(sc,sc,L/2.0)),[0]*8+[*col,pat,.42,.30,.18,4.0])
class Scene:
    def __init__(s): s.names=[];s.fr=[]
    def mid(s,n):
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def frame(s): f=Fr(s);s.fr.append(f);return f
    def write(s,path):
        body=''.join(f.txt() for f in s.fr)
        kd=lambda n:KIND.get(n,5 if n.startswith(('shawl','torso')) else 0)
        open(path,'w').write('%d\n'%len(s.names)+'\n'.join('%s %d'%(n,kd(n)) for n in s.names)+'\n'+body)
    def still(s,out,W=720,H=1280,timing=True):
        s.write('out/_c.txt');subprocess.run(['./r','mesh','out/_c.txt',str(W),str(H),'out/_c.raw']+(['t'] if timing else []),check=True)
        from PIL import Image;d=np.fromfile('out/_c.raw',np.uint8).reshape(-1,H,W,3);ims=[Image.fromarray(x) for x in d];S=Image.new('RGB',(W*len(ims),H));[S.paste(m,(i*W,0)) for i,m in enumerate(ims)];S.save(out)
