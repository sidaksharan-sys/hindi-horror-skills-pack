from sets import *
import scene
scene.KIND.update(beard=1,flameb=4,hair_hang=7,hair_girl=7,man=1,chu=1,stache=1,skirt=6,veil=7,hair_long=7)
Tm=T
def ik(a,b,l1,l2,pole):
    a=np.array(a,float);b=np.array(b,float);d=b-a;L=np.linalg.norm(d);L2=min(L,(l1+l2)*.999);u=d/(L+1e-9);b=a+u*L2;c=(l1*l1-l2*l2+L2*L2)/(2*L2);h=np.sqrt(max(l1*l1-c*c,0));p=np.array(pole,float);p-=u*(p@u);p/=np.linalg.norm(p)+1e-9;return a+u*c+p*h,b
def look(z,up=(0,1,0)):
    z=np.array(z,float);z/=np.linalg.norm(z);x=np.cross(up,z);x/=np.linalg.norm(x)+1e-9;return np.stack([x,np.cross(z,x),z],1)
def segm(f,B,name,mat,a,b,L0,q,up=(0,0,1),s=1.):
    d=np.array(b)-np.array(a);L=np.linalg.norm(d);f.I(name,mat,B@Tm(look(d,up),a,(s,s,L/L0)),q)
def head(f,Hd,who,face):
    k=dict(jaw=0,smile=0,brow=0,worry=0,stretch=0,squint=0,pucker=0,gaze=(0,0),blink=0,lid=0,dead=0,pupil=.22,iris=(.13,.055,.022),fang=False,white=0,tears=0,tone=0,glow=0,burn=0,hair=(.025,.018,.014));k.update(face)
    man=who=='man';boy=who=='boy';old=who=='dadi';d=[k['jaw']-.022,k['smile'],k['brow'],k['worry'],k['stretch'],k['squint'],k['pucker'],0]
    B_=2+k['burn'] if k['burn']>0 else 0;sk=[k['tone'],.35 if man else 0 if boy else 1. if old else .55,k['dead'],B_,2 if old else 1,1 if who=='chu' else 0,k['tears'],1. if man else 0]
    f.I(who,0,Hd,d+sk)
    f.I('brow_boy' if man or boy else 'brow_old',2,Hd,[0,0,k['brow'],k['worry'],0,0,0,0,.022,.015,.011] if man or boy else [0,0,k['brow'],k['worry'],0,0,0,0,.50,.48,.45] if old else [0,0,k['brow'],k['worry'],0,0,0,0,.012,.010,.010])
    if man: f.I('stache',2,Hd,d+[.030,.021,.016]);f.I('hair_boy',2,Hd@Tm(None,(0,-.03,-.03),(1.0,.93,1.0)),[0]*8+[.025,.018,.014])
    if boy and k.get('girl')==1:f.I('hair_girl',2,Hd,[k.get('ht',0)*1.3,.15,0,0,0,0,0,0]+list(k['hair']))
    elif boy and k.get('girl')==2:
        f.I('pigtails',2,Hd,[0]*8+list(k['hair']))
        for sx in(-1,1):f.I('bow',3,Hd@Tm(ry(sx*.9)@rz(-sx*.2),(sx*.86,.62,-.36),1.15),[0]*8+[.55,.02,.03,0,0,0,0,3])
    elif boy and k['burn']<.5:f.I('hair_boy',2,Hd,[0]*8+list(k['hair']))
    if old and not k.get('bare'):f.I('stache',2,Hd,d+[.55,.53,.50]);f.I('beard',2,Hd,d+[.55,.53,.50])
    tu,tl=('fangu','fangl') if k['fang'] else ('teethu','teethl');f.I(tu,12,Hd,[0]*8+[.95 if k['fang'] else .35]);f.I(tl,12,Hd,d+[.95 if k['fang'] else .35])
    for sx in(-1,1):
        E=Hd@Tm(None,(sx*.345,.10,.545));g=k['gaze']
        f.I('eye',1,E@Tm(ry(g[0]+sx*.03)@rx(-g[1]),(0,0,0),.245),[0]*8+list((.62,.60,.55) if k['white'] else k['iris'])+[k['pupil'],0,k['glow']])
        s2=[0]*8+[k['tone'],.5 if not boy else 0,k['dead'],B_,0,0,k['tears']*.9,0];b=k['blink'];up=(-.50-.55*k['lid']-.45*g[1])*(1-b)+.20*b;lo=(.52+.25*k['lid']-.30*g[1]-.35*k['squint'])*(1-b)+.12*b
        f.I('lidu',0,E@Tm(rz(sx*(-.10-.12*k['worry']))@rx(up)),s2);f.I('lidl',0,E@Tm(rz(-sx*.05)@rx(lo)),s2)
KH=[.215,.165,.085]
def walkfeet(ph,stride=1.25,lift=.55):
    # returns ankle pos (x,y above ground,z), pitch for both feet in body coords (moving forward)
    o=[]
    for s,p in((1,ph),(-1,ph+.5)):
        u=p%1.
        if u<.58: k=u/.58;z=stride*(.5-k);y=0;pt=.25*max(0,(k-.75)/.25)-.22*max(0,1-k/.15)
        else: k=(u-.58)/.42;kk=k*k*(3-2*k);z=stride*(-.5+kk);y=lift*np.sin(np.pi*k)**1.2;pt=.55*(1-k)*np.sin(np.pi*min(1,k+.25))-.22*k
        o.append((s*.36,y,z,pt))
    return o
def man(f,pos,yaw=0,sc=.36,ph=None,h=(0,0,0),face={},R=None,L=None,lamp=None,t=0,rev=False,cap=True,lean=0,stride=1.25,hands=('h_relax','h_grip'),crouch=0,dead=0,feet=None,hs=.80,who='man',kh=None,pant=None,gear=True,burn=0,strapc=None,hat='cap',frock=None,shoes=None,sehra=None,bride=False,lap=None,base=None,hatc=(.42,.075,.030)):
    KH=kh or [.215,.165,.085];G=-9.2;bob=0 if ph is None else .10*np.cos(ph*4*np.pi)-.08;py=9.2+bob-crouch
    B=(Tm(ry(yaw),pos,sc) if base is None else base@Tm(None,(0,0,0),sc))@Tm(None,(0,py if base is None else 0,0));f.Bm=B;LM=Tm(rx(lean));pv=np.array([0,-4.8,0]);BU=B@Tm(rx(lean),pv-rx(lean)@pv)@Tm(ry(0 if ph is None else .10*np.sin(ph*2*np.pi)))
    ft=feet or ([(.40,0,.05,0),(-.40,0,-.10,0)] if ph is None else walkfeet(ph,stride));kq=[0]*8+list(KH)+[.5];pq=[0]*8+list(pant or KH)+[.5];sk=[0]*8+[0,.35 if who!='boy' else 0,dead,2+burn if burn>0 else 0,0,0,0,0]
    f.sole=[]
    for x,y,z,pt in ft:
        s=np.sign(x);a=np.array([x,-9.2-(bob-crouch)+.27+y+.10*abs(pt),z]);hp=np.array([s*.42,-4.75,0]);kn,an=ik(hp,a,2.05,1.98,(s*.12,0,1))
        segm(f,B,'thigh',20,hp,kn,2.05,pq);segm(f,B,'shin',20,kn,an+(0,.12,0),2.0,pq)
        F=B@Tm(ry(s*.12+(np.pi if rev else 0))@rx(pt if not rev else -pt),an);f.I('foot',0,F@Tm(None,(0,0,0),(1.25*s,1.12,1.25)),sk)
    f.I('shirt',20,BU,kq)
    if lap:f.I('lap',3,B,[0]*8+list(lap[0])+[1]+list(lap[1])+[1.5])
    if frock:f.I('skirt',3,B@Tm(None,(0,-1.9,0),(1.12,.52*frock[0],1.12)),[t*1.2,.25,0,0,0,0,0,0]+list(frock[1])+[frock[2]]+list(frock[3])+[2.4])
    if strapc:f.I('strap',3,BU,[0]*8+list(strapc)+[2,.45,.40,.34,7.])
    if gear:f.I('belt',3,BU,[0]*8+[.05,.028,.016,0,0,0,0,3]);f.I('strap',3,BU,[0]*8+[.10,.055,.028,0,0,0,0,3]);f.I('bag',3,BU@Tm(rz(-.08)@ry(-1.35),(-1.06,-4.95,.05),(.92,1,.92)),[0]*8+[.13,.07,.033,0,0,0,0,3])
    sw=0 if ph is None else np.sin(ph*2*np.pi)
    dt={1:(1.18,-5.05,.10-.75*sw),-1:(-1.22,-5.0,.15+.75*sw)}
    for s,tg in((1,L),(-1,R)):
        sh=np.array([s*1.02,-2.18,0]);g=np.array(tg if tg is not None else dt[s],float);el,wr=ik(sh,g,1.5,1.45,(s*.5,-.4,-1));segm(f,BU,'uarm',20,sh,el,1.5,kq);segm(f,BU,'farm',20,el,wr,1.45,kq)
        d=wr-el;hn=hands[0] if s==1 else hands[1];f.hand=getattr(f,'hand',{});HM=BU@Tm(look(d,(s*1.,0,.15) if abs(d[1])>.6*np.linalg.norm(d) else (0,1,0)),wr+d/np.linalg.norm(d)*.18,(.70*s,.70,.70));f.I(hn,0,HM,sk);f.hand[s]=(HM@np.array([0,-.12,.55,1]))[:3]
    piv=np.array([0,-1.0,-.12]);Rm=ry(h[0])@rx(h[1])@rz(h[2]);nk=np.array([0,-1.55,-.10]);Hd=BU@Tm(None,nk-hs*nk+np.array([0,-.34,0]),hs)@Tm(Rm,piv-Rm@piv);head(f,Hd,who,{**dict(dead=dead,burn=burn),**face});f.Hm=Hd
    if cap and hat=='turban':f.I('turban',3,Hd,[0]*8+list(hatc)+[0,0,0,0,3])
    elif cap:f.I('cap',20,Hd@Tm(rx(-.05),(0,.03,.0),1.0),[0]*8+[.14,.105,.05,.2])
    if sehra is not None:
        pv=np.array([0,.80,.95]);X=rx(-sehra[0])@rz(sehra[1] if len(sehra)>1 else 0);SM=Hd@Tm(X,pv-X@pv+np.array([0,.02+.10*np.sin(min(1.57,sehra[0])),.0]))
        f.I('sehra_a',17,SM,[0]*8+[.80,.76,.62]);f.I('sehra_b',17,SM,[0]*8+[.80,.23,.02])
        f.I('eye',10,Hd@Tm(None,(0,1.02,1.0),(.13,.16,.07)),[0]*8+[.75,.50,.13])
    if bride:
        f.I('ring',10,Hd@Tm(ry(.5),(-.13,-.36,1.02),(1.05,1.05,.7)),[0]*8+[.80,.52,.13]);f.I('eye',10,Hd@Tm(None,(0,.93,.78),.075),[0]*8+[.80,.52,.13])
        for i in range(5):f.I('eye',10,Hd@Tm(None,(0,1.0+.075*i,.745-.055*i-.012*i*i),.032),[0]*8+[.80,.52,.13])
        for i in range(13):
            a=-1.15+2.3*i/12;f.I('eye',10,BU@Tm(None,(.62*np.sin(a),-1.98-.40*np.cos(a),.18+.62*np.cos(a)*.62),(.075,.09,.05)),[0]*8+[.80,.52,.13])
        f.I('veil',3,Hd,[t*1.3+.6,.18,0,0,0,0,0,0]+[.30,.010,.014,3,.75,.48,.10,3.2])
    if lamp is not None: # lantern hangs from right hand
        p=f.hand[-1];lit=lamp;lantern(f,p,sc*1.12,t,lit)
    return BU
def lantern(f,p,s,t,lit=1.,swing=.10,on=True):
    a=swing*np.sin(t*4.4);M=Tm(rz(a)@rx(swing*.7*np.sin(t*3.1)),p)@Tm(None,(0,-1.03*s,0),s);f.I('lantern',10,M,[0]*8+[.16,.12,.085]);f.I('lhandle',10,M,[0]*8+[.20,.16,.12]);c=(M@np.array([0,-.22,0,1]))[:3];f.lampc=c
    if lit>0:f.I('flame',9,M@Tm(None,(0,-.36,0),(.62,.50*(1+.1*np.sin(t*13)),.62)),[.12*np.sin(t*7),.1*np.sin(t*5.3),0,0,0,0,0,0,8*lit],1)
def churail(f,pos,yaw=0,sc=.36,h=(0,0,0),face={},R=None,L=None,t=0,sway=.5,feet=None,ph=None,lean=0,rev=True,veil=True,hands=('h_reach','h_claw'),hs=.74,wind=(0,0),lower=True,hang=False,hair=True):
    bob=0 if ph is None else .06*np.cos(ph*4*np.pi);B=pos if isinstance(pos,np.ndarray) and pos.shape==(4,4) else Tm(ry(yaw),pos,sc)@Tm(None,(0,9.2+bob,0));pv=np.array([0,-4.4,0]);BU=B@Tm(rx(lean),pv-rx(lean)@pv)
    sk=[0]*8+[0,.45,1.,0,0,0,0,0];red=[.088,.006,.009];gold=[.62,.40,.10]
    if lower:
        ft=feet or ([(.30,0,.0,0),(-.30,0,.06,0)] if ph is None else walkfeet(ph,.9,.30))
        for x,y,z,pt in ft:
            s=np.sign(x);a=np.array([x,-9.2-bob+.27+y,z]);hp=np.array([s*.3,-4.9,0]);kn,an=ik(hp,a,2.05,1.95,(0,0,1));segm(f,B,'b_shin',0,kn,an+(0,.02,0),2.0,sk)
            F=B@Tm(ry(s*.10+(np.pi if rev else 0))@rx(-pt),an);f.I('foot_c',0,F@Tm(None,(0,0,0),(1.2*s,1.1,1.25)),sk);f.I('payal',10,B@Tm(None,an+(0,.20,0),.95),[0]*8+[.62,.60,.56])
        f.I('skirt',3,B,[t*1.6,sway,wind[1],0,0,0,0,0]+red+[3]+gold+[2.])
    f.I('blouse',3,BU,[0]*8+[.13,.008,.012,1]+gold+[5.])
    for s,tg in((1,L),(-1,R)):
        sh=np.array([s*.86,-2.12,0]);g=np.array(tg if tg is not None else (s*1.05,-5.7,.25),float);el,wr=ik(sh,g,1.75,1.85,(s*.6,-.2,-1));segm(f,BU,'uarm',3,sh,sh+(el-sh)*.42,1.5,[0]*8+[.13,.008,.012,0,0,0,0,4],s=.70);segm(f,BU,'b_uarm',0,sh,el,1.5,sk);segm(f,BU,'b_farm',0,el,wr,1.45,sk)
        d=(wr-el)/np.linalg.norm(wr-el);hn=hands[0] if s==1 else hands[1];Rr=look(d,(s*1.,0,.2) if abs(d[1])>.6 else (0,1,0));f.I(hn,0,BU@Tm(Rr,wr+d*.20,(.82*s,.82,.92)),sk)
        for q in range(5): f.I('ring',10,BU@Tm(Rr,wr-d*(.10+.075*q),.92),[0]*8+list([(.62,.40,.10),(.40,.02,.02)][q%2]))
    segm(f,BU,'b_uarm',0,(0,-2.25,-.05),(0,-1.45,-.08),1.5,sk,s=1.75)
    piv=np.array([0,-1.0,-.12]);Rm=ry(h[0])@rx(h[1])@rz(h[2]);nk=np.array([0,-1.55,-.10]);H0=BU@Tm(None,nk-hs*nk+np.array([0,.06,0]),hs);Hd=H0@Tm(Rm,piv-Rm@piv);f.Hc=Hd
    head(f,Hd,'chu',{**dict(dead=1.,white=1,tears=1.,pupil=.085,fang=True,worry=-.5,lid=.45,smile=.5,glow=0),**face})
    f.I('ring',10,Hd@Tm(ry(.5),(-.13,-.36,1.02),(1.05,1.05,.7)),[0]*8+[.75,.50,.13])
    f.I('eye',10,Hd@Tm(None,(0,.93,.70),.055),[0]*8+[.75,.50,.13])
    if hair:f.I('hair_long',2,Hd,[t*1.3,.35+sway*.5,wind[0],0,0,0,0,0,.012,.010,.011])
    if veil:f.I('veil',3,Hd,[t*1.3+.6,.30+sway*.5,wind[0]-.15,0,0,0,0,0]+red+[3]+gold+[3.2])
def forest(f,t=0,g=True,side=0):
    f.I('path',18,Tm(),[0]*8);
    if g:f.I('grass',16,Tm())
    for n,x,z,r,k in(('tree1',-3.8,3.5,3.3,1.25),('tree2',3.9,1.0,2.5,1.2),('tree1',4.6,7.5,2.2,1.35),('tree2',-4.4,8.8,.2,1.4),('tree1',-4.9,-3.5,1.2,1.3),('tree2',4.8,-5.,.4,1.3),('tree1',-3.9,14.5,.7,1.5),('tree2',4.4,14,3.4,1.5),('tree1',6.5,20,5,1.8),('tree2',-6.5,20,1.4,1.8),('tree1',3.9,-11.5,3.0,1.4),('tree2',-4.6,-10.5,.1,1.4)):
        if side==0 or side*x>0: f.I(n,16,Tm(ry(r),(x,0,z),k))
def moonl(f,d,k=1.,fogc=(.010,.018,.036),fogd=.05,sz=10,c=(0,0,0),amb=1.):
    m=np.array(d,float);m/=np.linalg.norm(m);f.sky(m);f.light(m*24+np.array(c),(c[0],c[1]+.5,c[2]),sz*1.6,tuple(np.array([.85,1.35,2.8])*k),0,0,1536,5);f.amb(tuple(np.array([.016,.026,.056])*amb),tuple(np.array([.008,.010,.017])*amb));f.fog(fogc,fogd)
_PV=np.fromfile('mesh/path.bin',np.float32,420*420*3,offset=8).reshape(420,420,3)
def gh(x,z):
    i=np.abs(_PV[:,0,0]-x).argmin();j=np.abs(_PV[0,:,2]-z).argmin();return float(_PV[max(0,i-2):i+3,max(0,j-1):j+2,1].max())
def prints(f,z0,z1,step=.62,x0=0.,sc=.40,yaw=0,skip=()):
    z=z0;i=0
    while z<=z1+1e-6:
        s=1 if i%2 else -1
        if i not in skip: f.I('print',19,Tm(ry(yaw+s*.10),((X:=.35*np.sin(z*.22)+x0+s*.15),max(gh(X,z),gh(X,z+.12),gh(X,z+.25))+.022,z+0*s),(sc*1.15*s,sc*1.6,sc*1.15)))
        z+=step;i+=1
