from model4 import *
def beads(p0,p1fn,n,r0,sub=5,jit=.0,r=None):
    pts=[];rad=[]
    for i in range(n):
        for k in range(sub):
            u=(i+k/sub)/n;pts.append(p1fn(u));rad.append(r0*(.35+.85*np.sin(np.pi*(k+.5)/sub))*(1 if r is None else 1+jit*r[i]))
    return pts,rad,.5
def sehra():
    g=np.random.default_rng(3)
    for name,off in(('sehra_a',0),('sehra_b',1)):
        P=[]
        for i in range(off,31,2):
            x=-.86+1.72*i/30;z=.99*np.sqrt(max(.02,1-(x/1.02)**2))+.16;L=g.uniform(1.75,2.15)*(1-.18*abs(x));ph=g.uniform(0,6)
            fn=lambda u,x=x,z=z,L=L,ph=ph:np.array([x*(1+.05*u)+.012*np.sin(u*9+ph),.80-L*u,z+.10*np.sin(min(1,u*2)*1.57)+.012*np.cos(u*8+ph)])
            P.append(beads(None,fn,24 if off else 30,.034 if off else .026,4))
        V,n,T,A=tubes(P,6);save(name,V,n,T,A)
def mala():
    P=[beads(None,lambda u:np.array([.02*np.sin(u*7),-u,.02*np.cos(u*6)]),26,.040,5)];V,n,T,A=tubes(P,9);save('mala',V,n,T,A)
def petals():
    g=np.random.default_rng(5);P=[]
    V=[];T=[]
    for i in range(420):
        p=np.array([g.uniform(-1,1),g.uniform(0,.02),g.uniform(-1,1)]);a=g.uniform(0,6.28);t=g.normal(size=2)*.35;s=g.uniform(.025,.045);R=ry(a)@rx(t[0])@rz(t[1]);o=len(V)
        for q in((0,0,-1),(.7,.12,-.3),(.6,.15,.6),(0,.03,.9),(-.6,.15,.6),(-.7,.12,-.3)):V.append(p+R@(np.array(q)*s))
        T+=[(o,o+1,o+2),(o,o+2,o+3),(o,o+3,o+4),(o,o+4,o+5)]
    V=np.array(V,np.float32);T=np.array(T);save('petals',V,norms(V,T),T)
def cyl(name,r,L,n=24,m=14):
    V=[];T=[]
    for j in range(m+1):
        for i in range(n):th=2*np.pi*i/n;V.append((r*np.cos(th),L*j/m,r*np.sin(th)))
    for j in range(m):
        for i in range(n):a=j*n+i;b=j*n+(i+1)%n;T+=[(a,a+n,b),(b,a+n,b+n)]
    V=np.array(V,np.float32);T=np.array(T);save(name,V,norms(V,T),T)
