from model3 import *
def quad(name,n=2):
    V=[];T=[]
    for s in(0,):
        for j in range(n+1):
            for i in range(n+1): V.append((i/n-.5,j/n-.5,0))
    for j in range(n):
        for i in range(n): a=j*(n+1)+i;b=a+1;c=a+n+1;d=c+1;T+=[(a,b,c),(b,d,c)]
    V=np.array(V,np.float32);T=np.array(T);save(name,V,np.tile(np.array([0,0,1],np.float32),(len(V),1)),T)
def cube(name='cube',k=1):
    V=[];N=[];T=[]
    for ax in range(3):
        for s in(-1,1):
            n=np.zeros(3);n[ax]=s;u=np.zeros(3);u[(ax+1)%3]=1;w=np.cross(n,u);o=len(V)
            for j in range(k+1):
                for i in range(k+1): V.append((n+u*(2*i/k-1)+w*(2*j/k-1))*.5);N.append(n)
            for j in range(k):
                for i in range(k): p=o+j*(k+1)+i;q=p+1;c=p+k+1;d=c+1;T+=[(p,q,d),(p,d,c)]
    save(name,np.array(V,np.float32),np.array(N,np.float32),np.array(T))
def pigtails():
    P=[];r=np.random.default_rng(21)
    for i in range(1500):   # combed scalp hair, centre parting, pulled to two bunches
        s=r.choice([-1,1]);a=r.uniform(-1.9,1.9);el=r.uniform(-.05,1.5);sd=np.array([abs(np.sin(a)*np.cos(el))*s+.03*s,np.sin(el),-np.cos(a)*np.cos(el)]);cur=sd/np.linalg.norm(sd)
        if cur[2]>.35 and cur[1]<.55: continue
        tg=np.array([s*.86,.28,-.42]);tg/=np.linalg.norm(tg);pts=[];rad=[];R0=r.uniform(.022,.034);lf=r.uniform(.015,.05);n=9
        for k in range(n):
            u=k/(n-1);c=cur*(1-u)+tg*u;c/=np.linalg.norm(c);pts.append(scalp(c)+c*(lf+.05*u));rad.append(R0)
        P.append((pts,rad,r.random()))
    for i in range(420):    # the two tails
        s=1 if i%2 else -1;b=np.array([s*.80,.60,-.42]);d=np.array([s*.9,.10,-.25])+r.normal(size=3)*.35;d/=np.linalg.norm(d);pts=[b];rad=[.02];e=b.copy();L=r.uniform(1.1,1.75);n=11;ph=r.uniform(0,6);R0=r.uniform(.022,.036)
        for k in range(n): u=(k+1)/n;v=d*(1-u)**1.5*1.1+np.array([s*.05,-1.1*min(1,u*2.2),0]);v/=np.linalg.norm(v);e=e+v*L/n+np.array([.014*np.sin(k+ph),0,.014*np.cos(k*.9+ph)]);pts.append(e.copy());rad.append(R0*(1-u**3)+.002)
        P.append((pts,rad,r.random()))
    for i in range(210):   # straight fringe
        x=r.uniform(-.62,.62);c=np.array([x*.5,1.,.35]);c/=np.linalg.norm(c);pts=[];rad=[];n=9;y1=.42+r.normal()*.03
        for k in range(n):
            u=k/(n-1);d=np.array([x*(.55+.6*u),1.0*(1-u)+(y1-.40)*u*1.0+.10*u,.35+.75*u]);d/=np.linalg.norm(d);pts.append(scalp(d)+d*(.05+.03*np.sin(np.pi*u)));rad.append(.026*(1-.5*u**4))
        P.append((pts,rad,r.random()))
    V,n,T,A=tubes(P,4);save('pigtails',V,n,T,A)
def bow():
    def f(P):
        d=sph(P,(0,0,0),.07)
        for s in(-1,1): d=smin(d,smax(ell(P,(s*.17,.05,0),(.17,.13,.06)),-ell(P,(s*.19,.05,.05),(.10,.07,.05)),.02),.03);d=smin(d,cap(P,(s*.04,-.05,0),(s*.13,-.26,.02),.035,.05),.02)
        return d
    v,n,t=march(f,(-.42,-.4,-.15),(.42,.25,.15),.014);save('bow',v,n,t)
def hair_girl():
    P=[];r=np.random.default_rng(15)
    for i in range(1250):
        side=i>=700
        if side: s=r.choice([-1,1]);sd=np.array([s*r.uniform(.02,.12),1.,r.uniform(-.2,.98)])
        else: a=r.uniform(-1.75,1.75);el=r.uniform(.0,1.45);sd=np.array([np.sin(a)*np.cos(el),np.sin(el),-np.cos(a)*np.cos(el)])
        cur=sd/np.linalg.norm(sd);s=np.sign(cur[0]) or 1;pts=[];rad=[];lf=r.uniform(.02,.075);R0=r.uniform(.026,.042)
        for k in range(22):
            pts.append(scalp(cur)+cur*lf);rad.append(R0);flow=np.array([1.0*s,-.55,-.62-.5*max(0,cur[2])]) if side else np.array([.12*s,-1,-.05]);fl=flow-cur*(flow@cur);fl/=np.linalg.norm(fl)+1e-6;cur=cur+fl*.12+r.normal(size=3)*.008;cur/=np.linalg.norm(cur)
            if cur[1]<-.10 or (side and cur[1]<.12):break
        e=pts[-1].copy();L=r.uniform(1.7,2.7);n=12;o=r.normal(size=2)*.008;ph=r.uniform(0,6)
        for k in range(n): u=(k+1)/n;e=e+np.array([o[0]+.03*np.sin(k*.8+ph)*.6-.012*np.sign(e[0]),-L/n,o[1]+.02*np.cos(k*.8+ph)-.03*(e[2]>-.35)]);pts.append(e.copy());rad.append(R0*(1-u**3)+.0015)
        P.append((pts,rad,r.random()))
    V,n,T,A=tubes(P,4);save('hair_girl',V,n,T,A)
