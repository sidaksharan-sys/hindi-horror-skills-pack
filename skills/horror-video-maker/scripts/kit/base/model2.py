from model import *
import model as M, sys
def make_head2(name,fn,old,h):
    v,n,t=march(fn,(-1.06,-1.7,-1.02),(1.06,1.34,1.3),h)
    P=VP(v);du,dl=lips_d(P,old);dd=np.minimum(du,dl)
    lip=ss(.022,-.002,dd)*ss(.55,.7,v[:,2])*ss(.262,.22,np.abs(v[:,0]))
    ins=((v[:,1]+.62)/.20)**2+(v[:,0]/.32)**2+((v[:,2]-.48)/.36)**2; inside=ss(1.15,.9,ins)
    q=np.abs(v[:,0]); sl=ss(.05,.03,np.abs(v[:,1]+.62))*ss(.235,.2,q)*ss(.87,.80,v[:,2])*ss(.3,.5,v[:,2]); inside=np.maximum(inside,sl)
    sock=np.exp(-(((q-EX)/.30)**2+((v[:,1]-EY)/.27)**2)**1.3)*ss(.2,.45,v[:,2])
    save(name,v,n,t,np.stack([lip*(1-inside),inside,sock,np.zeros(len(v))],1))
def man_sdf():
    b=head_sdf(False)
    def f(P):
        Q=[np.abs(P[0]),P[1],P[2]]; d=b(P)
        d=smin(d,ell(Q,(.42,-.52,.26),(.24,.34,.32)),.16)        # heavy jaw
        d=smin(d,ell(P,(0,-1.0,.46),(.27,.16,.20)),.12)
        cl_=.02;d=np.maximum(d,-ell(P,(0,-.62,.50),(.27,.17,.33)));d=np.maximum(d,-ell(P,(0,-.62,.80),(.225,.017,.34)))
        d=smin(d,ell(P,(0,-.27,1.06),(.135,.105,.11)),.05); d=smin(d,ell(Q,(.135,-.30,.94),(.085,.072,.10)),.04); d=smax(d,-ell(Q,(.066,-.385,.99),(.038,.035,.055)),.025)
        for k in range(3): d=smax(d,-cap(Q,(.22+.03*k,-.13-.055*k,.80),(.50,-.14-.06*k,.66),.009,.007),.028)
        for k,a in enumerate((.3,-.05,-.4)): d=smax(d,-cap(Q,(.62,.10+a*.12,.50),(.75,.12+a*.36,.32),.009,.007),.025)
        fr=ss(.44,.56,P[1])*ss(.95,.80,P[1])*ss(.3,.5,P[2]); d=d-.013*fr*(np.abs(np.sin((P[1]+.03*np.sin(Q[0]*7))*np.pi/.12))**.6-.6)
        return d
    return f
def chu_sdf():
    b=head_sdf(True)
    def f(P):
        Q=[np.abs(P[0]),P[1],P[2]]; d=b(P)
        d=smax(d,-ell(Q,(.60,-.42,.52),(.16,.26,.16)),.16)        # sunken cheeks
        d=smax(d,-ell(Q,(.80,.30,.42),(.16,.22,.22)),.14)         # temples
        # ragged tears continuing from mouth corners
        for k in range(3): d=smax(d,-cap(Q,(.24,-.60-.02*k,.80),(.47,-.42-.10*k,.62),.016,.007),.012)
        return d
    return f
def hair_long(name='hair_long',front=True):
    P=[];r=np.random.default_rng(5)
    for i in range(980):
        if i<760: a=r.uniform(-2.35,2.35);el=r.uniform(.05,1.40);sd=np.array([np.sin(a)*np.cos(el),np.sin(el),-np.cos(a)*np.cos(el)])
        else:
            s=r.choice([-1,1]);sd=np.array([s*r.uniform(.02,.35),1.,r.uniform(.1,1.05)])
        cur=sd/np.linalg.norm(sd);pts=[];rad=[];lf=r.uniform(.02,.085);R0=r.uniform(.028,.050);s=np.sign(cur[0]) or 1
        for k in range(18):
            pts.append(scalp(cur)+cur*lf);rad.append(R0);flow=np.array([(.85 if i>=760 else .12)*s,-1,(-.35 if i>=760 else .10)]);fl=flow-cur*(flow@cur);fl/=np.linalg.norm(fl)+1e-6;cur=cur+fl*.13+r.normal(size=3)*.010;cur/=np.linalg.norm(cur)
            if cur[1]<-.14:break
        e=pts[-1].copy();L=r.uniform(3.2,7.2);n=15;o=r.normal(size=2)*.010-np.array([.020*np.sign(e[0])*max(0,abs(e[0])-.5),0]);ph=r.uniform(0,6)
        for k in range(n): u=(k+1)/n;e=e+np.array([o[0]+.045*np.sin(k*.75+ph),-L/n,o[1]*.6+.022*np.cos(k*.8+ph)-(.02 if e[2]<0 else -.012)]);pts.append(e.copy());rad.append(R0*(1-u**2.5)+.0015)
        P.append((pts,rad,r.random()))
    for i in range(19): # strands across the face
        x=r.normal()*.30;p=np.array([x*.5,1.16,.45]);pts=[p];rad=[.020];n=16;L=r.uniform(1.6,3.6);ph=r.uniform(0,6)
        for k in range(n): u=(k+1)/n;y=1.16-L*u;z=1.02+.14*np.sin(min(1,u*2.2)*1.57)-.20*max(0,y-.45)+.03*np.sin(ph+k*.6);pts.append(np.array([x*(.5+u*1.3)+.03*np.sin(k*.7+ph),y,z]));rad.append(.020*(1-u**2)+.001)
        P.append((pts,rad,.5))
    V,n,T,A=tubes(P,4);save(name,V,n,T,A)
def hair_hang(name='hair_hang'):
    P=[];r=np.random.default_rng(8)
    for i in range(760):
        a=r.uniform(-np.pi,np.pi);el=r.uniform(.05,1.45);sd=np.array([np.sin(a)*np.cos(el),np.sin(el),-np.cos(a)*np.cos(el)])
        if sd[2]>.45 and sd[1]<.62: continue
        cur=sd/np.linalg.norm(sd);pts=[];rad=[];R0=r.uniform(.026,.046);b=scalp(cur);pts=[b*1.0];rad=[R0];d=cur*.6+np.array([0,.4,0]);L=r.uniform(2.0,5.2);n=18;e=b.copy();ph=r.uniform(0,6)
        for k in range(n): u=(k+1)/n;w=min(1,u*3.2);dr=d*(1-w)*.6+np.array([-.10*e[0]*w,1,-.10*e[2]*w]);dr/=np.linalg.norm(dr);e=e+dr*L/n+np.array([.018*np.sin(k*.9+ph),0,.018*np.cos(k*.8+ph)]);pts.append(e.copy());rad.append(R0*(1-u**2.5)+.0015)
        P.append((pts,rad,r.random()))
    V,n,T,A=tubes(P,4);save(name,V,n,T,A)
def sheet(name,fn,nu,nv,cut):
    u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv),indexing='ij');V=fn(u.ravel(),v.ravel()).astype(np.float32);i=np.arange(nu-1)[:,None];j=np.arange(nv-1)[None];a=(i*nv+j).ravel();T=np.concatenate([np.stack([a,a+nv,a+1],1),np.stack([a+1,a+nv,a+nv+1],1)]);keep=cut(u.ravel(),v.ravel(),V);T=T[keep[T].all(1)]
    A=np.zeros((len(V),4));A[:,3]=np.clip((v.ravel()-.90)*5+.5,0,1);return V,T,A
def skirt():
    def fn(u,v):
        th=u*2*np.pi;y=-4.25-4.05*v;r=.50+.95*v**1.15;pl=.035+.13*v;r=r+pl*np.sin(th*17+.8*np.sin(v*5))+.05*v*np.sin(th*5+2)+.03*np.sin(th*31+v*9);return np.stack([r*np.sin(th),y,r*np.cos(th)*.9],1)
    def cut(u,v,V):
        P=[V[:,0],V[:,1]*.35,V[:,2]];n=nz(P,4.5,21,3);n2=nz([V[:,0]+.12*np.sin(V[:,1]*9),V[:,1]*.55+.1*np.sin(V[:,0]*11),V[:,2]],4.2,33,4);return (v<.965+.30*n-.07)&~((n2>.56)&(v>.40))
    V,T,A=sheet('skirt',fn,520,170,cut);save('skirt',V,norms(V,T),T,A)
def veil():
    def fn(u,v):
        a=(u-.5)*2*1.95 # angle around, 0=back
        s=v*8.0;R=1.02
        # over crown then hang
        ph=np.minimum(s/1.35,1.32);y0=.42+1.02*np.cos(ph);rad=1.02*np.sin(ph);h=np.maximum(0,s-1.35*1.32);y=y0-h;rad=rad+.04*h+.05*np.sin(a*9+1.5*np.sin(h*.8))*np.minimum(1,h*.6)
        x=rad*np.sin(a)*1.0;z=-rad*np.cos(a)-.06;return np.stack([x,y,z+.02*np.sin(a*15+h)],1)
    def cut(u,v,V): P=[V[:,0],V[:,1]*.4,V[:,2]];n=nz(P,4,41,3);n2=nz([V[:,0],V[:,1],V[:,2]],3,43,3);return (v<.93+.22*n)&~((n2>.50)&(v>.35))
    V,T,A=sheet('veil',fn,300,260,cut);u=np.repeat(np.linspace(0,1,300),260);A[:,3]=np.clip(.5+(np.minimum(u,1-u)-.03)*8,0,1);save('veil',V,norms(V,T),T,A)
def blouse():
    def f(P):
        d=ell(P,(0,-2.65,0),(.78,.95,.46));d=smin(d,cap([np.abs(P[0]),P[1],P[2]],(.25,-1.95,0),(.80,-2.10,0),.22,.20),.12);d=smin(d,ell(P,(0,-4.0,0),(.52,.85,.36)),.2);d=smin(d,ell([np.abs(P[0]),P[1],P[2]],(.30,-2.75,.30),(.28,.30,.22)),.12);th=np.arctan2(P[0],P[2])
        return d-.018*np.sin(P[1]*13+2*np.sin(th*2))+.008*nz(P,6,3,2)
    v,n,t=march(f,(-1.2,-5.0,-.7),(1.2,-1.5,.8),.028);save('blouse',v,n,t)
def shirt():
    def f(P):
        Q=[np.abs(P[0]),P[1],P[2]]
        d=ell(P,(0,-3.0,.0),(.98,1.25,.62));d=smin(d,cap(Q,(.30,-1.98,-.02),(.95,-2.16,0),.27,.27),.16);d=smin(d,ell(P,(0,-4.35,.03),(.86,1.05,.60)),.25);d=smin(d,ell(P,(0,-3.9,.28),(.62,.62,.46)),.2)
        th=np.arctan2(P[0],P[2]);d=d-.012*np.sin(P[1]*8+3*np.sin(th*1.5+1))*ss(-3.2,-4.4,P[1])-.008*np.sin(P[1]*15+th*5)
        # placket + buttons + pockets
        fr=P[2]>0;d=np.where(fr,d-.022*ss(.115,.095,np.abs(P[0])),d)
        for k in range(5): d=smin(d,sph(P,(0,-2.35-.48*k,.60+.04*np.sin(k*1.1)+(.10 if k in(2,3) else 0)),.045),.01)
        px=np.maximum(np.abs(Q[0]-.46)-.23,np.abs(P[1]+2.95)-.25);d=np.where(fr,d-.026*ss(.02,-.02,px),d);fl=np.maximum(np.abs(Q[0]-.46)-.25,np.abs(P[1]+2.76)-.08);d=np.where(fr,d-.02*ss(.02,-.02,fl),d)
        # collar
        c=ell(P,(0,-1.72,-.04),(.50,.17,.46));c=np.maximum(c,-ell(P,(0,-1.70,-.02),(.40,.4,.36)));c=smax(c,-(cap(P,(0,-1.75,.5),(0,-1.45,.7),.10,.2)),.03);d=smin(d,c,.03)
        d=smax(d,-5.25-P[1],.04)
        return d+.008*nz(P,5,8,2)
    v,n,t=march(f,(-1.35,-5.4,-.8),(1.35,-1.4,1.0),.027);save('shirt',v,n,t)
def seg(name,r1,r2,L,fold,flare=0,h=.026,bare=False,ell_=1.):
    def f(P):
        t=np.clip(P[2]/L,0,1);r=r1+(r2-r1)*t+flare*ss(.7,1.,t);q=np.sqrt(P[0]**2+(P[1]*ell_)**2);d=np.sqrt(q**2+(P[2]-t*L)**2)-r;th=np.arctan2(P[0],P[1])
        if bare: d=d-.03*np.exp(-((t-.30)/.2)**2)*r1/.2
        return d-fold*np.sin(P[2]*9+2*np.sin(th+1))-fold*.6*np.sin(P[2]*21+th*2)+(.004*nz(P,11,6,2) if bare else 0)
    m=max(r1,r2)+flare+.1;v,n,t=march(f,(-m,-m,-m),(m,m,L+m),h);save(name,v,n,t)
def foot(name,thin=1.,nail=0):
    toes=[(-.13,.62,.075),(-.045,.66,.052),(.025,.635,.048),(.088,.59,.044),(.145,.53,.042)]
    def f(P):
        d=cap(P,(0,.02,-.02),(0,.32,-.03),.125*thin,.115*thin);d=smin(d,ell(P,(.01,-.13,-.13),(.125*thin,.13,.15)),.08);d=smin(d,cap(P,(0,-.06,0),(-.01,-.17,.42),.12*thin,.085),.10);d=smin(d,ell(P,(-.005,-.185,.42),(.175*(.6+.4*thin),.065,.17)),.07)
        for x,z,r in toes: d=smin(d,cap(P,(x*.95,-.17,z-.20),(x,-.205,z),r*.85,r),.025);
        if nail:
            for x,z,r in toes: d=smin(d,cap(P,(x,-.195,z+.02),(x*1.05,-.225,z+.02+nail),r*.6,.006),.012)
        if thin<1:
            for x,z,r in toes: d=smin(d,cap(P,(x*.4,-.02,.12),(x*.95,-.115,z-.18),.012,.016),.03)
        return smax(d,-.255-P[1],.02)+.003*nz(P,14,3,2)
    v,n,t=march(f,(-.3,-.30,-.35),(.3,.48,.95),.0125);a=np.zeros((len(v),4))
    if nail:a[:,1]=ss(.66,.72,v[:,2]-np.interp(v[:,0],[-.13,-.045,.025,.088,.145],[-.0,.04,.015,-.03,-.09]))*.9
    save(name,v,n,t,a)
def footprint():
    N=90;x,z=np.meshgrid(np.linspace(-.30,.30,N),np.linspace(-.42,.86,int(N*2)),indexing='ij');P=[x,0*x,z]
    d=np.sqrt(((x-.01)/.13)**2+((z+.16)/.16)**2)-1;d=np.minimum(d*.14,(np.sqrt(((x+.005)/.17)**2+((z-.40)/.17)**2)-1)*.17);d=smin(d,cap([x,0*x,z],(.05,0,-.1),(.06,0,.35),.075,.09),.05)
    for tx,tz,r in [(-.13,.66,.07),(-.045,.70,.048),(.025,.675,.045),(.088,.63,.040),(.145,.57,.038)]: d=np.minimum(d,np.sqrt((x-tx)**2+(z-tz)**2)-r)
    d=d+.012*nz([x,0*x,z],14,3,2);y=.028*np.exp(-((d-.018)/.022)**2)-.030*ss(.0,-.05,d);V=np.stack([x,y+.004,z],-1).reshape(-1,3).astype(np.float32);nv=2*N;i=np.arange(N-1)[:,None];j=np.arange(nv-1)[None];a=(i*nv+j).ravel();T=np.concatenate([np.stack([a,a+1,a+nv],1),np.stack([a+1,a+nv+1,a+nv],1)]);k=(d<.045).ravel();T=T[k[T].all(1)];save('print',V,norms(V,T),T)
def cap_():
    def f(P):
        a=.16;y=P[1]*np.cos(a)-P[2]*np.sin(a)*0;Pz=P[2]
        band=np.maximum(np.sqrt((P[0]/.86)**2+((Pz+.04)/.92)**2)*.89-.89,np.abs(P[1]-.80)-.13);top=ell(P,(0,1.02,.0),(1.05,.20,1.10));d=smin(band,top,.08);d=smax(d,-np.maximum(np.sqrt((P[0]/.80)**2+((Pz+.04)/.86)**2)*.83-.83,P[1]-.93),.02)
        vis=np.maximum(np.abs(P[1]-(.70-.32*np.maximum(Pz-.78,0)-.10*P[0]**2))-.022,np.sqrt((P[0]/.74)**2+((Pz-.62)/.62)**2)*.68-.68);vis=np.maximum(vis,-(np.sqrt((P[0]/.82)**2+((Pz+.04)/.88)**2)*.85-.85));d=np.minimum(d,vis);d=smin(d,ell(P,(0,.86,.90),(.12,.13,.05)),.02);return d+.004*nz(P,7,2,2)
    v,n,t=march(f,(-1.15,.40,-1.2),(1.15,1.30,1.35),.018);save('cap',v,n,t)
def stache():
    P=[];r=np.random.default_rng(3)
    for s in(-1,1):
        for i in range(420):
            u=r.random();x=.02+.36*u;y=-.455-.03*u+.055*np.sin(u*2.6)+r.normal()*.026*(1-.6*u);z=.995-.95*x*x-.02*u;dv=np.array([.9,-.35+.95*u,-.38*u-.05]);dv/=np.linalg.norm(dv);L=.14*r.uniform(.7,1.2)
            b=np.array([x,y,z]);pts=[(b+dv*L*k/3+np.array([0,-.012*np.sin(k),.030*np.sin(np.pi*k/3)]))*np.array([s,1,1]) for k in range(4)];P.append((pts,[.008,.010,.007,.0015],r.random()))
    V,n,T,A=tubes(P,4);save('stache',V,n,T,A)
def lantern():
    def f(P):
        r=np.sqrt(P[0]**2+P[2]**2);y=P[1];d=np.maximum(r-(.26-.10*ss(-.62,-.42,y)),np.abs(y+.56)-.13);d=smin(d,np.maximum(r-.15,np.abs(y+.40)-.05),.03);d=np.minimum(d,np.maximum(r-(.20-.42*np.maximum(y-.36,0)),np.abs(y-.46)-.13));d=smin(d,np.maximum(np.abs(r-.07)-.02,np.abs(y-.62)-.06),.02)
        for k in range(4):
            a=k*np.pi/2+.4;d=np.minimum(d,cap(P,(.235*np.sin(a),-.46,.235*np.cos(a)),(.225*np.sin(a),.36,.225*np.cos(a)),.016,.016))
        for yy in(-.18,.12): d=np.minimum(d,np.sqrt((r-.235)**2+(y-yy)**2)-.012)
        return d
    v,n,t=march(f,(-.32,-.74,-.32),(.32,.74,.32),.0115);save('lantern',v,n,t)
    a=np.linspace(0,np.pi,24);V,n,T,A=tubes([(np.stack([.27*np.cos(a),.42+.60*np.sin(a),0*a],1),[.013]*24,0)],6);save('lhandle',V,n,T,A)
def bag():
    def f(P):
        q=[np.abs(P[0])-.52,np.abs(P[1])-.40,np.abs(P[2])-.16];d=np.sqrt(np.maximum(q[0],0)**2+np.maximum(q[1],0)**2+np.maximum(q[2],0)**2)-.06;fl=[np.abs(P[0])-.55,np.abs(P[1]-.14)-.27,np.abs(P[2]-.20)-.035];d=smin(d,np.maximum(np.maximum(fl[0],fl[1]),fl[2])-.02,.02);d=smin(d,ell(P,(0,-.12,.27),(.09,.06,.035)),.01);return d+.012*nz(P,4,3,3)
    v,n,t=march(f,(-.68,-.56,-.32),(.68,.56,.38),.02);save('bag',v,n,t)
    a=np.linspace(0,1,30);pts=np.array([(-.98,-4.55,.15),(-.75,-3.6,.62),(-.15,-2.7,.72),(.55,-2.0,.40),(.62,-1.85,-.05),(.35,-2.5,-.62),(-.35,-3.5,-.68),(-.9,-4.5,-.25)]);from scipy.interpolate import CubicSpline;c=CubicSpline(np.linspace(0,1,8),pts);V=[];T=[]
    p=c(np.linspace(0,1,70));tn=np.gradient(p,axis=0);tn/=np.linalg.norm(tn,axis=1,keepdims=True);cen=np.array([0,0,0]);out=p-np.array([0,1,0])*p[:,1:2];out/=np.linalg.norm(out,axis=1,keepdims=True)+1e-6;sd=np.cross(tn,out);sd/=np.linalg.norm(sd,axis=1,keepdims=True)
    for q,s,o in zip(p,sd,out): V+=[q+s*.075+o*.03,q-s*.075+o*.03,q-s*.075-o*.01,q+s*.075-o*.01]
    for i in range(69):
        for k in range(4): a_=i*4+k;b=i*4+(k+1)%4;T+=[(a_,b,a_+4),(b,b+4,a_+4)]
    V=np.array(V,np.float32);T=np.array(T);save('strap',V,norms(V,T),T)
def payal():
    def f(P):
        r=np.sqrt(P[0]**2+P[2]**2);d=np.sqrt((r-.165)**2+P[1]**2)-.020
        for k in range(12): a=k*np.pi/6;d=smin(d,sph(P,(.175*np.sin(a),-.045,.175*np.cos(a)),.030),.008)
        return d
    v,n,t=march(f,(-.24,-.1,-.24),(.24,.05,.24),.009);save('payal',v,n,t)
def belt():
    def f(P):
        q=np.sqrt((P[0]/.90)**2+((P[2]-.02)/.66)**2)*.78-.78;d=np.maximum(np.abs(q)-.045,np.abs(P[1]+4.62)-.10);b=np.maximum(np.maximum(np.abs(P[0])-.14,np.abs(P[1]+4.62)-.13),np.abs(P[2]-.70)-.05);return np.minimum(d,b)
    v,n,t=march(f,(-1.1,-4.8,-.85),(1.1,-4.4,.85),.025);save('belt',v,n,t)
def path():
    S=26;N=420;g=np.linspace(-1,1,N);g=np.sign(g)*np.abs(g)**1.6*S;x,z=np.meshgrid(g*.55,g,indexing='ij');P=[x,0*x,z];c=.35*np.sin(z*.22);w=np.abs(x-c)
    y=(.035*nz(P,2.2,3,3)+.05*nz(P,.7,8,2))*(.35+.65*ss(.7,1.3,w))-.05*ss(1.7,1.0,w)+.30*ss(1.5,3.2,w)*(1+.8*nz(P,.9,5,2))+.035*np.exp(-((w-1.45)/.2)**2)
    V=np.stack([x,y,z],-1).reshape(-1,3).astype(np.float32);i=np.arange(N-1)[:,None];j=np.arange(N-1)[None];a=(i*N+j).ravel();T=np.concatenate([np.stack([a,a+1,a+N],1),np.stack([a+1,a+N+1,a+N],1)]);save('path',V,norms(V,T),T)
def grass():
    P=[];r=np.random.default_rng(9)
    for i in range(3400):
        s=r.choice([-1,1]);x=s*(1.75+abs(r.normal())*1.5);z=r.uniform(-13,13);x+=.35*np.sin(z*.22);h=r.uniform(.25,.95)*(1 if abs(x)>2.2 else .55);y=.0 if abs(x)<2 else .22;b=np.array([x,y,z]);d=np.array([r.normal()*.35,1,r.normal()*.35]);bend=np.array([r.normal()*.4,-.25,r.normal()*.4])
        P.append(([b+d*h*u+bend*h*u*u for u in(0,.35,.7,1.)],[.020,.017,.011,.002],r.random()))
    V,n,T,A=tubes(P,3);save('grass',V,n,T,A)
JOBS=dict(head=lambda:(make_head2('man',man_sdf(),False,.0145),make_head2('chu',chu_sdf(),True,.0135)),hair=lambda:(hair_long(),hair_hang()),cloth=lambda:(skirt(),veil(),blouse(),shirt()),
 limbs=lambda:(seg('thigh',.43,.37,2.05,.006),seg('shin',.365,.29,2.0,.009,.09),seg('uarm',.295,.255,1.5,.007),seg('farm',.255,.215,1.45,.010),seg('b_farm',.135,.095,1.45,0,bare=True,h=.018),seg('b_uarm',.150,.125,1.5,0,bare=True,h=.018),seg('b_shin',.135,.095,2.0,0,bare=True,h=.018)),
 feet=lambda:(foot('foot'),foot('foot_c',.72,.10),footprint()),props=lambda:(cap_(),stache(),lantern(),bag(),payal(),belt()),env=lambda:(path(),grass()))
if __name__=='__main__':
    for j in (sys.argv[1:] or JOBS): JOBS[j]()
