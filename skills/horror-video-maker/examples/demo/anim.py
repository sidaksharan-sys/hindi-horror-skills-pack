# 13-second demo film: shows every building block (dialogue, lips, props, dead make-up, jumpscare, ending to the viewer).
import sys;sys.path.insert(0,'../kit')
import ac;from ac import *
# (voice clip, start in clip, end in clip, start in film)
setlines([('ladka',0,1.6,.6),('chacha',0,2.4,2.6),('chacha',2.6,5.0,8.6)])
WA=(1.,.66,.36)
def world(f,T,k=1.):
    m=np.array([-.35,.40,-1.]);m/=np.linalg.norm(m);f.sky(m)                       # moon direction
    f.light(m*24,(0,.5,0),20,tuple(np.array([.75,1.75,2.1])*k),0,0,1536,5)          # moonlight, casts shadows
    f.amb((.012,.030,.034),(.008,.014,.014));f.fog((.016,.040,.044),.06)
    f.I('ground2',18,Tm())
    for n,x,z,r,s in(('tree1',-5.2,-6.5,.3,1.35),('tree2',5.6,-7.5,2.,1.4),('tree1',1.5,-13,1.2,1.5)):f.I(n,16,Tm(ry(r),(x,0,z),s))
    for i,(x,z) in enumerate(((-3.4,-4.),(-1.2,-5.2),(1.4,-4.6),(3.5,-4.4))):f.I('hstone',5,Tm(ry(.2*np.sin(i*3))@rz(.08*np.sin(i*5)),(x,-.05,z)),[0]*8)
def lamp(f,p,T,k=1.): lantern(f,p,.42,T,1.,.05);f.light(tuple(f.lampc+np.array([0,.05,.1])),(p[0],0,p[2]),180,tuple(np.array([4.6,2.3,.8])*fire(T)*k),1.15,.006*k,0)
def ladka(f,T,face={},**k): return man(f,k.pop('pos',(.62,0,.3)),k.pop('yaw',-.5),.35,t=T,who='boy',gear=False,cap=False,kh=(.30,.13,.045),pant=(.07,.08,.10),face={**dict(worry=.5),**face,**lp('ladka',T,face)},**k)
def chacha(f,T,face={},d=0.,**k): return man(f,k.pop('pos',(-.62,0,.3)),k.pop('yaw',.5),.36,t=T,who='dadi',gear=False,hat='turban',hatc=(.30,.05,.03),kh=(.20,.17,.12),pant=(.15,.13,.10),dead=d,face={**dict(iris=(.36,.42,.42),worry=.1,dead=d*.95),**face,**lp('chacha',T,face)},**k)
def s1(f,t,T):
    u=S_(-.3,2.5,t);cam(f,T,(.3,2.3,6.6),(.05,2.45,5.0),u,(0,1.95,0),None,46,0,ap=2.5);world(f,T);ladka(f,T,h=(-.2,0,0));chacha(f,T,h=(.2,.1,0));lamp(f,(0,1.6,.7),T);f.post(1.45,.5,.02,T,.95)
def s2(f,t,T): # the old man answers; his face slowly dies
    u=S_(0,2.9,t);d=S_(1.4,2.7,t);cam(f,T,(-.25,2.95,2.35),(-.40,2.98,1.80),u,(-.62,2.9,.3),None,41,.03*u,ap=5);world(f,T);chacha(f,T,d=d,yaw=.2,h=(.05,.02,.10*d),face=dict(smile=.7*d,iris=lerp((.36,.42,.42),(.66,.72,.70),d),pupil=.2-.11*d,glow=.5*d));f.light((.2,2.0,1.7),(-.6,2.9,.3),60,tuple(np.array([4.2,2.2,.8])*fire(T)),1.4,0,1024,14);f.post(1.35,.55,.022,T,.9)
def s3(f,t,T): # jumpscare: 1.5 s, camera shake, strobe, black at the end
    q=jit(T);sh=.05;dz=.42*S_(0,.16,t)+.20*S_(.2,1.,t)+.28*S_(1.05,1.38,t);f.cam((q[0]*sh,3.0+q[1]*sh,2.0),(q[0]*sh,2.95+q[1]*sh,0),44,q[2]*sh*1.6,1.4-dz,3);world(f,T,.3)
    chacha(f,T,pos=(0,-.05,dz),yaw=0,d=1.,h=(q[0]*.08,-.12,q[2]*.12),R=(-1.15,-1.5,2.1),L=(1.15,-1.5,2.1),hands=('h_claw','h_claw'),face=dict(fang=True,white=1,jaw=.42+.14*S_(0,.15,t)+.05*np.sin(T*41),worry=-.9,lid=.95,glow=1.3,pupil=.06,stretch=.05))
    on=1+.5*(int(T*24)%4==0);f.light((-.3,1.8,1.8),(0,3.,.2),75,tuple(np.array([5.0,4.0,2.8])*on),1.2,0,1024,12);f.post(1.15,.5,.04,T,1,.10,1-S_(1.32,1.4,t))
def s5(f,t,T): # ending: he looks at YOU
    u=S_(-.2,3.5,t);cam(f,T,(.2,2.4,5.2),(-.15,2.75,2.9),u,(-.1,2.1,0),(-.3,2.7,.3),46,0,ap=3);world(f,T);ladka(f,T,yaw=0,dead=1.,h=(.03*np.sin(T*2),.0,.12),face=dict(dead=.95,white=1,pupil=.09,glow=.6,smile=.5*S_(1,2,t)));chacha(f,T,d=.3,yaw=.1,h=(.05,.0,-.06),face=dict(smile=.6*S_(1.8,2.8,t)));lamp(f,(0,1.6,.8),T);f.post(1.45,.52,.02,T,.92)
ac.SH[:]=SH=[(0,2.5,s1),(2.5,5.4,s2),(5.4,6.9,s3),(6.9,7.5,black),(7.5,13.,s5)]
if __name__=='__main__': main()
