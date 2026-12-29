import numpy as np, sys
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(7)
def grid(lo,hi,h):
    ax=[np.arange(l,u+h,h,dtype=np.float32) for l,u in zip(lo,hi)]
    return np.meshgrid(*ax,indexing='ij',sparse=True)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def sph(P,c,r): return np.sqrt((P[0]-c[0])**2+(P[1]-c[1])**2+(P[2]-c[2])**2)-r
def ell(P,c,r,rot=None):
    x,y,z=P[0]-c[0],P[1]-c[1],P[2]-c[2]
    if rot is not None: x,y,z=[rot[0][i]*x+rot[1][i]*y+rot[2][i]*z for i in range(3)]
    k0=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); k1=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)
    return k0*(k0-1)/(k1+1e-6)
def cap(P,a,b,r1,r2):
    a=np.array(a,np.float32);b=np.array(b,np.float32);d=b-a
    t=np.clip(((P[0]-a[0])*d[0]+(P[1]-a[1])*d[1]+(P[2]-a[2])*d[2])/(d@d+1e-9),0,1)
    return np.sqrt((P[0]-a[0]-t*d[0])**2+(P[1]-a[1]-t*d[1])**2+(P[2]-a[2]-t*d[2])**2)-(r1+(r2-r1)*t)
def rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nz(P,f,seed=0,oct=3):
    # cheap smooth pseudo noise from sines
    r=np.random.default_rng(seed); s=0;a=1
    for o in range(oct):
        for k in range(4):
            d=r.normal(size=3);d/=np.linalg.norm(d);d*=f*(1.9**o)*r.uniform(.7,1.3)
            s=s+a*np.sin(P[0]*d[0]+P[1]*d[1]+P[2]*d[2]+r.uniform(0,6.28))
        a*=.5
    return s/4
def save(name,v,n,t,aux=None):
    v=np.asarray(v,np.float32);n=np.asarray(n,np.float32);t=np.asarray(t,np.int32)
    if aux is None: aux=np.zeros((len(v),4),np.float32)
    with open(f'mesh/{name}.bin','wb') as f:
        np.array([len(v),len(t)],np.int32).tofile(f);v.tofile(f);n.tofile(f);np.asarray(aux,np.float32).tofile(f);t.tofile(f)
    print(name,len(v),len(t),v.min(0).round(2),v.max(0).round(2),flush=True)
def march(fn,lo,hi,h):
    P=grid(lo,hi,h); D=np.asarray(fn(P)); D=np.broadcast_to(D,(P[0].size,P[1].size,P[2].size)).astype(np.float32)
    v,t,n,_=marching_cubes(D,0,spacing=(h,h,h)); v=v+np.array(lo,np.float32)
    n=norms(v,t)
    # orient outward: sample sdf gradient sign through skimage normals
    e=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); vol=(np.einsum('ij,ij->i',v[t[:,0]],e)).sum()
    if vol<0: t=t[:,::-1]; n=-n
    return v,n,t
def norms(v,t):
    e=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); n=np.zeros_like(v)
    for k in range(3): 
        for c in range(3): n[:,c]+=np.bincount(t[:,k],e[:,c],len(v)).astype(np.float32)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def VP(v): return [v[:,0],v[:,1],v[:,2]]
EX,EY,EZ,ER=.345,.10,.545,.245
def lips_d(P,old):
    ax=np.abs(P[0]); w=.235 if not old else .25
    t=np.clip(ax/w,0,1); dz=np.sqrt((P[2]-(.905-.16*t**2-(.02 if old else 0)))**2)
    ru=(.036 if not old else .030)*np.sqrt(np.clip(1-t**2.4,0.02,1)); rl=(.047 if not old else .034)*np.sqrt(np.clip(1-t**2,0.02,1))
    yu=-.572+.012*t-.03*t**3-(.012*np.exp(-(ax/.05)**2)); yl=-.668+.05*t**2
    ex=np.maximum(ax-w,0)
    du=np.sqrt((P[1]-yu)**2+dz**2+ex**2)-ru; dl=np.sqrt((P[1]-yl)**2+dz**2+ex**2)-rl
    return du,dl
def head_sdf(old):
    def f(P):
        Q=[np.abs(P[0]),P[1],P[2]]
        nar=1.0
        d=ell(P,(0,.46,-.08),(.80,.80,.86))
        d=smin(d,ell(P,(0,.02,.10),(.70,.72,.70)),.18)
        jw=.56 if not old else .47
        d=smin(d,ell(P,(0,-.48,.18),(jw,.56,.52)),.20)
        d=smin(d,ell(P,(0,-1.02,.44),(.20,.17,.20) if not old else (.17,.18,.20)),.22)        # chin
        ck=.24 if not old else .21
        d=smin(d,ell(Q,(.44,-.10,.44),(ck,.20,.26)),.14)                # cheekbones
        if old: d=smax(d,-ell(Q,(.52,-.50,.55),(.17,.26,.17)),.20)     # hollow cheeks
        else: d=smax(d,-ell(Q,(.62,-.52,.52),(.07,.20,.10)),.20)
        d=smin(d,ell(P,(0,-.60,.55),(.30,.24,.30)),.13)                 # muzzle
        # brow ridge
        d=smin(d,cap(Q,(.12,.40,.76),(.55,.40,.56),.085,.06),.13)
        # eye sockets
        d=smax(d,-ell(Q,(EX,EY-.01,EZ+.20),(.255,.225,.26)),.09)
        # nose
        L=.0 if not old else .06
        d=smin(d,cap(P,(0,.27,.76),(0,-.20-L,1.02),.062,.085),.075)
        d=smin(d,ell(P,(0,-.235-L,1.045),(.098,.085,.095)),.05)
        d=smin(d,ell(Q,(.105,-.255-L,.93),(.068,.062,.095)),.045)
        d=smax(d,-ell(Q,(.052,-.315-L,.97),(.032,.035,.055)),.025)
        # philtrum + lips
        d=smax(d,-cap(P,(0,-.36-L,.95),(0,-.50,.935),.018,.022),.04)
        du,dl=lips_d(P,old); d=smin(d,np.minimum(du,dl),.035)
        d=smax(d,-cap(P,(-.10,-.755,.93),(.10,-.755,.93),.03,.03),.06)
        # mouth slit + cavity
        d=smax(d,-ell(P,(0,-.62,.80),(.225,.017,.34)),.012)
        d=smax(d,-ell(P,(0,-.62,.50),(.27,.17,.33)),.03)
        # ears
        R=ry(-.35)@rz(-.12)
        ear=ell(Q,(.80,.02,-.02),(.07,.235,.15),R.T); ear=smax(ear,-ell(Q,(.875,.05,.03),(.05,.15,.085),R.T),.03)
        ear=smin(ear,cap(Q,(.80,-.02,.04),(.84,.12,-.02),.03,.02),.03)
        d=smin(d,ear,.05)
        # neck
        d=smin(d,cap(P,(0,-.75,-.10),(0,-1.75,-.22),.30 if not old else .25,.34 if not old else .28),.13)
        if old:
            for sx in(-1,1):
                for k in range(3): d=smin(d,cap(P,(sx*(.08+.07*k),-1.0,.10-.05*k),(sx*(.05+.08*k),-1.75,.02),.03,.045),.05)
        # wrinkles
        ax=Q[0]
        fr=ss(.42,.55,P[1])*ss(.98,.80,P[1])*ss(.25,.45,P[2])*ss(.62,.40,ax)
        wob=.05*np.sin(ax*7+1)+.02*np.sin(P[0]*13)
        A=.020 if old else .005
        ph=(P[1]+wob)*2*np.pi/.105
        d=d-A*fr*(np.abs(np.sin(ph*.5))**.6-.6)
        # nasolabial fold
        nl=cap(Q,(.17,-.24,.90),(.36,-.66,.66),.018,.02); d=smax(d,-nl+(.0 if old else .012),.05 if old else .06)
        # frown lines between brows
        d=smax(d,-cap(Q,(.045,.33,.88),(.055,.47,.86),.012,.008)+(0 if old else .006),.03)
        if old:
            # crow's feet + bags
            for k,(a) in enumerate((.35,.05,-.25,-.5)):
                d=smax(d,-cap(Q,(.60,.10+a*.12,.50),(.74,.12+a*.38,.32),.010,.008),.025)
            for k in range(3): d=smax(d,-cap(Q,(.20+.03*k,-.125-.055*k,.80),(.50+.02*k,-.13-.07*k,.66),.011,.008),.03)
            for k in range(6):
                a=(k-2.5)*.075; d=smax(d,-cap(P,(a,-.47-.0*k,.93-abs(a)*.35),(a*1.15,-.55,.93-abs(a)*.35),.007,.006),.02)
                d=smax(d,-cap(P,(a,-.70,.92-abs(a)*.35),(a*1.1,-.78,.90-abs(a)*.35),.007,.006),.02)
            for k in range(3): d=smax(d,-cap(Q,(.50-.05*k,-.30-.12*k,.62),(.44-.07*k,-.75-.08*k,.52),.010,.008),.03)
        d=d+.0035*nz(P,9,3,3)+.007*nz(P,3.3,5,2)
        return d
    return f
def make_head(name,old,h):
    v,n,t=march(head_sdf(old),(-1.02,-1.7,-1.02),(1.02,1.34,1.2),h)
    P=VP(v);du,dl=lips_d(P,old);dd=np.minimum(du,dl)
    lip=ss(.022,-.002,dd)*ss(.55,.7,v[:,2])*ss(.262,.22,np.abs(v[:,0]))
    ins=((v[:,1]/1+.62)/.20)**2+(v[:,0]/.32)**2+((v[:,2]-.48)/.36)**2; inside=ss(1.15,.9,ins)
    q=np.abs(v[:,0]); sl=ss(.05,.03,np.abs(v[:,1]+.62))*ss(.235,.2,q)*ss(.87,.80,v[:,2])*ss(.3,.5,v[:,2]); inside=np.maximum(inside,sl)
    sock=np.exp(-(((q-EX)/.30)**2+((v[:,1]-EY)/.27)**2)**1.3)*ss(.2,.45,v[:,2])
    save(name,v,n,t,np.stack([lip*(1-inside),inside,sock,np.zeros(len(v))],1))
def lid(name,up):
    s=1 if up else -1; R=.268
    def f(P):
        r=np.sqrt(P[0]**2+P[1]**2+P[2]**2); d=np.abs(r-R)-.020
        d=smax(d,-(s*P[1]),.022); d=np.maximum(d,-P[2]-.10)
        # rim roll
        rim=np.sqrt((np.sqrt(P[0]**2+P[2]**2)-R-.004)**2+(P[1]-s*.010)**2)-.020; rim=np.maximum(rim,-P[2]-.02)
        d=smin(d,rim,.02)
        d=d-.006*np.sin((s*P[1])*70)*ss(.08,.14,s*P[1])
        return d
    v,n,t=march(f,(-.32,-.32,-.14),(.32,.32,.32),.0085)
    a=np.zeros((len(v),4)); a[:,2]=ss(.05,.0,s*v[:,1])*.9+.25; save(name,v,n,t,a)
def uvsphere(name,nu=64,nv=48,fn=None):
    V=[];T=[]
    for j in range(nv+1):
        th=np.pi*j/nv
        for i in range(nu): ph=2*np.pi*i/nu; V.append((np.sin(th)*np.cos(ph),np.cos(th),np.sin(th)*np.sin(ph)))
    for j in range(nv):
        for i in range(nu): a=j*nu+i;b=j*nu+(i+1)%nu;c=a+nu;d=b+nu;T+=[(a,b,c),(b,d,c)]
    V=np.array(V,np.float32);T=np.array(T); 
    if fn is not None: V=fn(V)
    save(name,V,norms(V,T),T)
def tubes(paths,sides=5):
    V=[];T=[];A=[];o=0
    for pts,rad,tag in paths:
        pts=np.asarray(pts,float);n=len(pts);tan=np.gradient(pts,axis=0);tan/=np.linalg.norm(tan,axis=1,keepdims=True)+1e-9
        up=np.array([.3,1,.2]);
        for i in range(n):
            a=np.cross(tan[i],up);a/=np.linalg.norm(a)+1e-9;b=np.cross(tan[i],a)
            for k in range(sides): th=2*np.pi*k/sides; V.append(pts[i]+rad[i]*(np.cos(th)*a+np.sin(th)*b)); A.append((0,0,0,tag))
        for i in range(n-1):
            for k in range(sides): p=o+i*sides+k;q=o+i*sides+(k+1)%sides; T+=[(p,p+sides,q),(q,p+sides,q+sides)]
        o+=n*sides
    V=np.array(V,np.float32);T=np.array(T)[:,::-1];return V,norms(V,T),T,np.array(A,np.float32)
def scalp(d): # direction -> surface point on cranium
    d=d/np.linalg.norm(d); c=np.array([0,.40,-.06]); r=1/np.sqrt((d[0]/.80)**2+(d[1]/.86)**2+(d[2]/.88)**2); return c+d*r
def hair_boy():
    P=[]
    N=1500
    for i in range(N):
        y=1-(i+.5)/N*1.15; r=np.sqrt(max(0,1-y*y)); ph=i*2.39996+rng.normal()*.1; d=np.array([r*np.cos(ph),y,r*np.sin(ph)])
        # hairline
        if d[2]>.25 and y<.46+.20*(1-abs(d[0]))-.05*rng.random(): continue
        if d[2]>-.05 and y<.20 and abs(d[0])>.5 and d[2]>.0 and y<.02: continue
        if y<-.10: continue
        # flow: from crown forward and to the side
        flow=np.array([.55+.25*rng.normal(),-.10,.75 if d[2]>-.2 else -.4]) if y>.35 else np.array([.10*np.sign(d[0]),-1,.12*rng.normal()+(.15 if d[2]>0 else -.1)])
        L=(.34 if y>.35 else .20)*rng.uniform(.75,1.35); lift=.085*rng.uniform(.6,1.6) if y>.35 else .03*rng.uniform(.5,1.5)
        pts=[];rad=[];cur=d.copy();n=6;R0=.026*rng.uniform(.7,1.25)
        for k in range(n):
            s=k/(n-1);base=scalp(cur);nn=cur/np.linalg.norm(cur);pts.append(base+nn*(lift*np.sin(np.pi*min(1,s*.95+.05))**.8+.012)+np.array([0,-.03*s*s,0])); rad.append(R0*(1-s**2.2)+.002)
            fl=flow-nn*(flow@nn);cur=cur+fl*(L/n)+rng.normal(size=3)*.012;cur/=np.linalg.norm(cur)
        P.append((pts,rad,rng.random()))
    # forehead fringe
    for i in range(60):
        x=rng.uniform(-.55,.6); d=np.array([x,.62+.05*rng.normal(),.72]);pts=[];rad=[];cur=d/np.linalg.norm(d);flow=np.array([.75,-.35-.3*rng.random(),.15])
        for k in range(6): s=k/5;pts.append(scalp(cur)*1.0+cur*(.05+.05*np.sin(np.pi*s)));rad.append(.022*(1-s**2)+.002);fl=flow-cur*(flow@cur);cur=cur+fl*.06;cur/=np.linalg.norm(cur)
        P.append((pts,rad,.5))
    V,n,T,A=tubes(P,5);save('hair_boy',V,n,T,A)
def hair_old(name,loose):
    P=[]
    for side in(-1,1):
        for i in range(620):
            z=rng.uniform(-.75,1.12); s0=np.array([side*rng.uniform(.0,.05),1.0,z*1.05]);cur=s0/np.linalg.norm(s0);pts=[];rad=[];n=10 if loose else 8;L=1.5+.2*rng.random()
            for k in range(n):
                s=k/(n-1);pts.append(scalp(cur)+cur*(.022+.02*rng.random()*0+.012*np.sin(9*s+i)));rad.append(.019*(1-.6*s));flow=np.array([side*.9,-.75,-.35-.25*max(0,z)]);fl=flow-cur*(flow@cur);fl/=np.linalg.norm(fl)+1e-6;cur=cur+fl*(L/n);cur/=np.linalg.norm(cur)
                if cur[1]<-.25: break
            if loose and rng.random()<.8 and len(pts)>3:
                e=pts[-1].copy();o=rng.normal(size=2)*.05
                for k in range(9): e=e+np.array([side*(.02 if k<3 else 0)+.02*rng.normal()+o[0]*.1,-.24,.045*np.sin(k*.6+i)+(.05 if z>.2 else 0)]);pts.append(e.copy());rad.append(.016*(1-k/9.5))
            if len(pts)>2:P.append((pts,rad,rng.random()))
    if loose:
        for i in range(1500):
            a=rng.uniform(-2.15,2.15);el=rng.uniform(.15,1.35);sd=np.array([np.sin(a)*np.cos(el),np.sin(el),-np.cos(a)*np.cos(el)-.05]);cur=sd/np.linalg.norm(sd);pts=[];rad=[];lf=rng.uniform(.02,.075);R0=rng.uniform(.016,.026)
            for k in range(14):
                pts.append(scalp(cur)*1.0+cur*lf);rad.append(R0);flow=np.array([.10*np.sign(cur[0]),-1,.10]);fl=flow-cur*(flow@cur);fl/=np.linalg.norm(fl)+1e-6;cur=cur+fl*.13+rng.normal(size=3)*.008;cur/=np.linalg.norm(cur)
                if cur[1]<-.12:break
            e=pts[-1].copy();ln=rng.integers(6,11);o=rng.normal(size=2)*.03
            for k in range(ln): e=e+np.array([o[0]+.012*rng.normal(),-.20,o[1]*.5+.02*np.sin(k*.8+i)]);pts.append(e.copy());rad.append(R0*(1-(k+1)/(ln+.5)))
            P.append((pts,rad,rng.random()))
    V,n,T,A=tubes(P,5);save(name,V,n,T,A)
def brows(name,old):
    P=[]
    for side in(-1,1):
        for i in range(420 if not old else 200):
            u=rng.random();x=.10+.50*u;y=.335+.085*np.sin(np.pi*min(1,u*1.15))-.05*u*u+rng.normal()*.018*(1-.5*u);z=.868-.42*x*x*1.45-.02
            L=.085*rng.uniform(.7,1.2);dirv=np.array([.75+.3*u,.55*(1-1.5*u)+.1*rng.normal(),-.35*u]);dirv/=np.linalg.norm(dirv)
            b=np.array([x,y,z]);pts=[b+dirv*L*k/3+np.array([0,0,.022*np.sin(np.pi*k/3)]) for k in range(4)];pts=[p*np.array([side,1,1]) for p in pts];P.append((pts,[.006,.0068,.005,.0015],rng.random()))
    V,n,T,A=tubes(P,4);save(name,V,n,T,A)
def teeth(name,up,mon=False):
    s=1 if up else -1
    def f(P):
        d=9.
        k=7
        for i in range(k):
            a=(i-(k-1)/2)/((k-1)/2); x=.160*a; z=.775-.17*a*a; w=.027 if not mon else .021; hh=(.046 if abs(a)<.9 else .038) if not mon else ((.070+.045*((i*7)%3)/2) if up else (.045+.03*((i*5)%3)/2))
            c=(x,-.60+s*(hh*.55)-(.0 if up else .055),z)
            e=ell(P,c,(w,hh,.026)); d=np.minimum(d,e)
        yy=-.60+s*(.075 if not mon else .09)-(0 if up else .055)
        g=np.minimum(cap(P,(-.12,yy,.60),(0,yy,.70),.035,.04),cap(P,(.12,yy,.60),(0,yy,.70),.035,.04))
        return np.minimum(d,g)
    v,n,t=march(f,(-.27,-.95,.5),(.27,-.35,.88),.0085); a=np.zeros((len(v),4)); save(name,v,n,t,a)
def hand(name,curl,spread,thin,nail,h=.016,thumb=.6):
    # palm in xz plane, fingers toward +z, palm facing -y. length ~1.1
    segs=[]; base=[(-.17,.02,.42),(-.06,.03,.47),(.055,.025,.46),(.16,.01,.40)];L=[.36,.42,.40,.31]
    for i,(b,l) in enumerate(zip(base,L)):
        a=(i-1.5)*spread; p=np.array(b);pit=0;r=.052*thin
        for k,ln in enumerate((.46,.32,.26)):
            c=curl[i] if np.ndim(curl) else curl; pit+=c*(.55 if k==0 else .9); dv=np.array([np.sin(a)*np.cos(pit),-np.sin(pit),np.cos(a)*np.cos(pit)]); q=p+dv*ln*l*(1.25 if thin<.85 else 1); segs.append((p,q,r,r*.90,False)); p=q;r*=.90
        if nail: segs.append((p,p+dv*nail,r*.72,.006,True))
    tb=np.array([-.20,-.02,.10]);p=tb;a=-thumb;pit=.25
    for k,ln in enumerate((.20,.17,.13)): dv=np.array([np.sin(a),-np.sin(pit),np.cos(a)]);dv/=np.linalg.norm(dv);q=p+dv*ln;segs.append((p,q,.062*thin,.055*thin,False));p=q;a+=.25;pit+=.2
    if nail: segs.append((p,p+dv*nail*.8,.04*thin,.006,True))
    def f(P):
        d=ell(P,(0,0,.22),(.215*(.9+.1*thin),.075*(.6+.4*thin),.29)); d=smin(d,cap(P,(0,0,.0),(0,0,-.45),.105*thin,.10*thin),.10)
        for a,b,r1,r2,nl in segs: d=smin(d,cap(P,a,b,r1,r2),.012 if nl else .03)
        for (a,b,r1,r2,nl) in segs:
            if not nl: d=smin(d,sph(P,b,r2*1.10),.02) if thin<.85 else d
        if thin<.85:
            for b in base: d=smin(d,cap(P,(b[0]*.5,.05,.0),(b[0],b[1]+.035,b[2]),.012,.02),.03)
        return d+.003*nz(P,16,9,2)
    allp=np.array([s[1] for s in segs]);lo=np.minimum(allp.min(0),(-.36,-.12,-.5))-.09;hi=np.maximum(allp.max(0),(.3,.12,.5))+.09
    v,n,t=march(f,lo,hi,h);a=np.zeros((len(v),4))
    if nail:
        m=np.full(len(v),9.);
        for s in segs:
            if s[4]: m=np.minimum(m,cap(VP(v),s[0],s[1],s[2],s[3]))
        a[:,1]=ss(.012,.0,m)*.85
    save(name,v,n,t,a)
def shawl(name,seed,hood=False,h=.024):
    r=np.random.default_rng(seed)
    def rings(P):
        d=9.;th=np.arctan2(P[0],P[2]+.12)
        for k,(y,A,B,rr,tx,tz) in enumerate([(-1.16,.60,.56,.205,.18,.10),(-1.40,.80,.68,.235,.10,-.12),(-1.66,1.02,.80,.27,.05,.08)]):
            yy=P[1]-y-tx*(P[2]+.12)*(-1)-tz*P[0]-.035*np.sin(3*th+k*2+seed); q=np.sqrt((P[0]/A)**2+((P[2]+.12)/B)**2);rad=(q-1)*np.sqrt(A*B)
            fold=.040*np.sin(np.arctan2(yy,rad)*4+th*2.2+k*1.7+1.2*np.sin(th*2+k))+.020*np.sin(np.arctan2(yy,rad)*9+th*5+k)
            d=smin(d,np.sqrt(rad**2+(yy*1.05)**2)-rr-fold,.05)
        return d
    def f(P):
        d=rings(P)
        body=ell(P,(0,-2.35,-.12),(1.28,1.05,.74)); th=np.arctan2(P[0],P[2]+.12); body=body-.030*np.sin(th*14+2.5*np.sin(P[1]*2.2))*ss(-1.5,-2.0,P[1])
        d=smin(d,body,.10)
        if hood:
            S=[P[0],P[1]-.30,P[2]+.10];o=ell(S,(0,0,0),(1.02,1.16,1.10)); fol=.022*np.sin(np.arctan2(P[0],P[1]-.2)*9+4*P[2])
            sh=np.abs(o-fol)-.030; sh=smax(sh,(P[2]-(.50-.10*np.abs(P[0])+.14*ss(.4,1.3,P[1])))*.9,.04)
            sh=smax(sh,-.30-P[1],.06)
            rr_=1.02-.20*np.exp(-((P[1]+.85)/.42)**2)+.26*ss(-1.0,-1.7,P[1]); q=np.sqrt((P[0]/rr_)**2+((P[2]+.10)/(.95+.15*ss(-1.,-1.7,P[1])))**2)
            cu=np.abs((q-1)*1.0-.03*np.sin(th*8+2*P[1]))-.034; cu=smax(cu,(P[2]-(.42+.16*ss(-.2,-1.0,P[1]))),.04); cu=smax(cu,P[1]-.02,.03); cu=smax(cu,-1.75-P[1],.05)
            d=smin(d,smin(sh,cu,.10),.09)
        return d+.006*nz(P,6,seed,2)
    hi=1.62 if hood else -.75
    v,n,t=march(f,(-1.55,-3.0,-1.4),(1.55,hi,1.05),h);a=np.zeros((len(v),4));th=np.arctan2(v[:,0],v[:,2]+.12)
    a[:,3]=np.clip((v[:,1]+2.02+.10*np.sin(th*2.0)+.05*np.sin(th*5))*1.6+.5,0,1)
    if hood:
        e=np.abs(v[:,2]-(.47-.10*np.abs(v[:,0])+.14*ss(.4,1.3,v[:,1])));m=v[:,1]>-.9; a[:,3]=np.where(m,np.clip(.5+e*2.2-.02,0,1),a[:,3])
    save(name,v,n,t,a)
def torso(name,h=.035):
    def f(P):
        th=np.arctan2(P[0],P[2]);d=cap(P,(0,-1.7,-.1),(0,-4.6,-.05),.72,.98);d=ell([P[0]/1.15,P[1],P[2]/.85],(0,-3.2,0),(.98,2.1,.95));d=d-.04*np.sin(th*11+2*np.sin(P[1]*1.5))
        return smax(d,-4.9-P[1],.05)+.01*nz(P,4,2,2)
    v,n,t=march(f,(-1.5,-5.1,-1.3),(1.5,-1.0,1.3),h);save(name,v,n,t)
def arm(name,h=.03):
    # unit arm along +z from 0 to 2 with sleeve
    def f(P):
        d=cap(P,(0,0,0),(0,0,1.9),.27,.19); return d-.02*np.sin(P[2]*13+2*np.sin(np.arctan2(P[0],P[1])))-.015*np.sin(P[2]*29+np.arctan2(P[0],P[1])*2)
    v,n,t=march(f,(-.4,-.4,-.35),(.4,.4,2.15),h);save(name,v,n,t)
def well():
    # ring: outer r 1.45 inner 1.05 height 1.15 (y 0..1.15), blocks
    def f(P):
        r=np.sqrt(P[0]**2+P[2]**2);th=np.arctan2(P[0],P[2]);y=P[1]
        d=np.maximum(np.maximum(r-1.45,1.05-r),np.maximum(y-1.15,-.4-y))
        row=np.floor((y+.06)/.30);N=14;a=(th/(2*np.pi)*N+.5*(row%2));fa=np.abs(a-np.floor(a)-.5);gy=np.abs((y+.06)/.30-row-.5)*.30;ga=(.5-fa)*2*np.pi/N*1.3
        gy=.15-gy; g=np.minimum(ga,gy); top=np.where(y>1.02,ga,g)
        rnd=np.sin(row*12.9+np.floor(a)*78.2)*.5; d=d+.055*np.exp(-(top/.028)**2)-.018*rnd
        return d+.016*nz(P,6,4,3)
    v,n,t=march(f,(-1.6,-.45,-1.6),(1.6,1.3,1.6),.021);a=np.zeros((len(v),4));th=np.arctan2(v[:,0],v[:,2]);row=np.floor((v[:,1]+.06)/.30);k=np.floor(th/(2*np.pi)*14+.5*(row%2));a[:,3]=.5+.5*np.sin(row*31.7+k*57.3);save('well',v,n,t,a)
    # shaft: inside wall going down
    V=[];T=[];nu=140;nv=170
    for j in range(nv+1):
        y=.95-9.*(j/nv)**1.25
        for i in range(nu):
            th=2*np.pi*i/nu;row=np.floor(y/.42);aa=th/(2*np.pi)*12+.5*(row%2);ga=(.5-abs(aa-np.floor(aa)-.5));gy=(.5-abs(y/.42-row-.5));g=min(ga*.55,gy*.42)
            r=1.06+.07*np.exp(-(g/.035)**2)+.03*np.sin(row*12.9+np.floor(aa)*78.2)+.012*np.sin(th*23+y*9);V.append((r*np.sin(th),y,r*np.cos(th)))
    for j in range(nv):
        for i in range(nu): a=j*nu+i;b=j*nu+(i+1)%nu;T+=[(a,b,a+nu),(b,b+nu,a+nu)]
    V=np.array(V,np.float32);T=np.array(T);n=norms(V,T)
    if (n[:,0]*V[:,0]+n[:,2]*V[:,2]).mean()>0:T=T[:,::-1];n=-n
    a=np.zeros((len(V),4));a[:,3]=.5;save('shaft',V,n,T,a)
def beam(name,r,L,h=.03,sq=True,seed=1):
    def f(P):
        if sq: d=np.maximum(np.abs(P[0])-r,np.abs(P[2])-r);d=smax(d,np.abs(P[1])-L,.03)
        else: d=np.maximum(np.sqrt(P[0]**2+P[2]**2)-r,np.abs(P[1])-L)
        return d+.10*r*nz([P[0]*2,P[1]*.8,P[2]*2],4/max(r,.1)*.35,seed,3)
    v,n,t=march(f,(-r*1.4,-L-.1,-r*1.4),(r*1.4,L+.1,r*1.4),h);save(name,v,n,t)
def ground(name='ground',S=16,N=360):
    g=np.linspace(-1,1,N);g=np.sign(g)*np.abs(g)**1.5*S;x,z=np.meshgrid(g,g,indexing='ij');P=[x,0*x,z];y=.05*nz(P,1.1,3,3)+.10*nz(P,.35,8,2)*ss(2,6,np.sqrt(x**2+z**2));r=np.sqrt(x**2+z**2)
    y=np.where((r<1.3)&(name=='ground'),-.3,y);V=np.stack([x,y,z],-1).reshape(-1,3).astype(np.float32);i=np.arange(N-1);a=(i[:,None]*N+i[None]).ravel();T=np.concatenate([np.stack([a,a+1,a+N],1),np.stack([a+1,a+N+1,a+N],1)])
    if name=='ground': rr=np.sqrt(V[:,0]**2+V[:,2]**2); T=T[(rr[T]>1.18).all(1)]
    save(name,V,norms(V,T),T)
def floor(name='floor',S=8,N=200):
    g=np.linspace(-S,S,N);x,z=np.meshgrid(g,g,indexing='ij');y=.03*nz([x,0*x,z],1.4,3,3);V=np.stack([x,y,z],-1).reshape(-1,3).astype(np.float32);i=np.arange(N-1);a=(i[:,None]*N+i[None]).ravel();T=np.concatenate([np.stack([a,a+1,a+N],1),np.stack([a+1,a+N+1,a+N],1)]);save(name,V,norms(V,T),T)
def wall(name,W,H_,door=None,niche=None,h=.05):
    def f(P):
        d=np.maximum(np.maximum(np.abs(P[0])-W,np.abs(P[1]-H_/2)-H_/2),np.abs(P[2])-.28)
        d=d+.035*nz(P,1.6,6,3)
        if door: dd=np.maximum(np.maximum(np.abs(P[0]-door[0])-door[1],P[1]-door[2]),-1-P[1]);d=smax(d,-dd,.08)
        if niche: dd=ell(P,(niche[0],niche[1],.30),(.55,.62,.42));dd=np.maximum(dd,niche[1]-.22-P[1]);d=smax(d,-dd,.05)
        return d
    v,n,t=march(f,(-W-.1,-.1,-.45),(W+.1,H_+.1,.45),h);save(name,v,n,t)
def diya():
    def f(P):
        r=np.sqrt(P[0]**2+P[2]**2);sp=ss(.1,.5,P[2])*np.exp(-(P[0]/.10)**2)*.09
        d=ell(P,(0,0,0),(.34,.20,.34));d=np.maximum(d,P[1]-.045+sp*.2);d=smin(d,cap(P,(0,-.02,.25),(0,.03,.40),.07,.045),.06);d=smax(d,-ell(P,(0,.09,0),(.29,.17,.29)),.02);d=smax(d,-cap(P,(0,.09,.2),(0,.085,.42),.045,.03),.02);d=smin(d,np.maximum(r-.15,np.abs(P[1]+.18)-.03),.04);return d+.004*nz(P,14,3,2)
    v,n,t=march(f,(-.45,-.26,-.45),(.45,.16,.55),.012);save('diya',v,n,t)
    save_flame()
def save_flame():
    V=[];T=[];nu=20;nv=26
    for j in range(nv+1):
        y=j/nv;r=.155*np.sin(np.pi*min(1,(y*.98+.02))**.62)**1.15*(1-y*.35)
        for i in range(nu):th=2*np.pi*i/nu;V.append((r*np.cos(th),y,r*np.sin(th)))
    for j in range(nv):
        for i in range(nu):a=j*nu+i;b=j*nu+(i+1)%nu;T+=[(a,a+nu,b),(b,a+nu,b+nu)]
    V=np.array(V,np.float32);T=np.array(T);save('flame',V,norms(V,T),T)
def tree(name,seed):
    r=np.random.default_rng(seed);P=[]
    def br(p,d,L,rad,dep):
        n=6;pts=[p];cur=p.copy();dd=d.copy()
        for k in range(n):dd=dd+r.normal(size=3)*.16+np.array([0,.03,0]);dd/=np.linalg.norm(dd);cur=cur+dd*L/n;pts.append(cur.copy())
        P.append((pts,np.linspace(rad,rad*.62,n+1),.5))
        if dep==0:return
        for i in range(3 if dep>1 else 4):
            k=r.integers(2,n+1);a=r.normal(size=3);a-=dd*(a@dd);a/=np.linalg.norm(a);nd=dd*.65+a*.75;nd/=np.linalg.norm(nd);br(pts[k],nd,L*r.uniform(.55,.8),rad*.52,dep-1)
        br(pts[-1],dd,L*.7,rad*.62,dep-1)
    br(np.array([0.,-.2,0]),np.array([.08,1,.05]),3.0,.30,4)
    V,n,T,A=tubes(P,6);save(name,V,n,T,A)
def thatch(name,W=4.2):
    P=[]
    for i in range(1500):
        x=rng.uniform(-W,W);z=rng.uniform(-.1,1.5);y0=(1.5-z)*.75;L=rng.uniform(.6,1.0);p=np.array([x,y0+rng.uniform(0,.12),z]);d=np.array([rng.normal()*.06,-.60,.80]);d/=np.linalg.norm(d)
        P.append(([p,p+d*L*.5+np.array([0,.02,0]),p+d*L+np.array([0,-.06,0])],[.035,.032,.012],rng.random()))
    V,n,T,A=tubes(P,4);save(name,V,n,T,A)
def rope(name,r=.035,L=1.0,seg=40):
    V,n,T,A=tubes([([(0,-L*k/seg,0) for k in range(seg+1)],[r]*(seg+1),0)],8);save(name,V,n,T,A)
def pulley():
    def f(P):
        r=np.sqrt(P[1]**2+P[2]**2);d=np.maximum(r-.36,np.abs(P[0])-.075);d=smax(d,-(np.sqrt((r-.38)**2+P[0]**2)-.06),.02);d=smax(d,-(np.sqrt((r-.20)**2+(P[0]*.5)**2)-.055)*1.0,.02) if False else d;return smin(d,np.maximum(r-.07,np.abs(P[0])-.24),.02)+.006*nz(P,9,3,2)
    v,n,t=march(f,(-.3,-.45,-.45),(.3,.45,.45),.018);save('pulley',v,n,t)
def disc(name,r=1.,N=60):
    V=[(0,0,0)];T=[]
    for j in range(1,13):
        for i in range(N):th=2*np.pi*i/N;V.append((r*j/12*np.sin(th),0,r*j/12*np.cos(th)))
    for i in range(N):T.append((0,1+i,1+(i+1)%N))
    for j in range(11):
        for i in range(N):a=1+j*N+i;b=1+j*N+(i+1)%N;T+=[(a,a+N,b),(b,a+N,b+N)]
    V=np.array(V,np.float32);save(name,V,np.tile([0,1,0],(len(V),1)),np.array(T))
def ringmesh(name,R=.13,r=.02):
    V=[];T=[]
    for i in range(48):
        a=2*np.pi*i/48
        for k in range(8):b=2*np.pi*k/8;V.append(((R+r*np.cos(b))*np.cos(a),(R+r*np.cos(b))*np.sin(a),r*np.sin(b)))
    for i in range(48):
        for k in range(8):p=i*8+k;q=i*8+(k+1)%8;c=((i+1)%48)*8+k;d=((i+1)%48)*8+(k+1)%8;T+=[(p,c,q),(q,c,d)]
    V=np.array(V,np.float32);T=np.array(T);save(name,V,norms(V,T),T)
JOBS=dict(boy=lambda:make_head('boy',False,.0145),dadi=lambda:make_head('dadi',True,.0135),lids=lambda:(lid('lidu',1),lid('lidl',0)),eye=lambda:uvsphere('eye'),
 hairb=hair_boy,hairo=lambda:(hair_old('hair_old',False),hair_old('hair_loose',True)),brow=lambda:(brows('brow_boy',0),brows('brow_old',1)),
 teeth=lambda:(teeth('teethu',1),teeth('teethl',0),teeth('fangu',1,True),teeth('fangl',0,True)),
 hands=lambda:(hand('h_relax',.35,.10,1.,0),hand('h_grip',[.75,.8,.8,.75],.07,1.,0),hand('h_claw',[.55,.6,.62,.55],.17,.74,.20),hand('h_reach',[.18,.12,.2,.32],.20,.74,.20)),
 shawl=lambda:(shawl('shawl_boy',1),shawl('shawl_dadi',2,True)),torso=lambda:torso('torso'),arm=lambda:arm('arm'),well=well,
 beams=lambda:(beam('post',.09,1.55),beam('beam',.085,1.75),beam('plank',.20,2.2,.04),beam('lintel',.16,1.5,.035)),ground=lambda:(ground(),ground('ground2'),floor()),
 walls=lambda:(wall('wall_back',5.5,5.2,None,(1.55,2.55)),wall('wall_front',5.5,4.2,(0,.95,2.9))),diya=diya,trees=lambda:(tree('tree1',4),tree('tree2',11)),
 misc=lambda:(thatch('thatch'),rope('rope'),pulley(),disc('disc'),ringmesh('ring')))
if __name__=='__main__':
    for j in (sys.argv[1:] or JOBS): JOBS[j]()
