from model2 import *
def turban():
    def f(P):
        th=np.arctan2(P[0],P[2]);d=ell(P,(0,.98,-.06),(1.02,.50,1.04))
        y=P[1]-.98-.30*P[0]*.5;d=d-.05*np.abs(np.sin(y*9+1.2*np.sin(th*1.0)+.4*P[2]))**.7-.012*np.sin(y*36+th*3)
        d=smin(d,cap(P,(.55,1.18,-.72),(.75,.10,-1.02),.16,.10),.10);return smax(d,-ell(P,(0,.50,-.02),(.86,.52,.90)),.03)
    v,n,t=march(f,(-1.3,.0,-1.35),(1.3,1.7,1.2),.022);save('turban',v,n,t)
def beard():
    P=[];r=np.random.default_rng(4)
    for i in range(1500):
        u=r.uniform(-1,1);w=r.random();x=.50*u;y=-.74-.36*w*(1-.4*u*u)+.52*abs(u)**2.2;z=.80-.62*u*u-.10*w+.02
        if abs(x)<.25 and -.72<y: continue
        d=np.array([x*.35,-1,.16]);d/=np.linalg.norm(d);L=r.uniform(.22,.48)*(1-.45*abs(u));b=np.array([x,y,z]);ph=r.uniform(0,6);pts=[b+d*L*k/4+np.array([.022*np.sin(k*1.4+ph),0,.03*np.sin(k*.8)]) for k in range(5)];P.append((pts,[.013,.014,.012,.008,.002],r.random()))
    V,n,T,A=tubes(P,4);save('beard',V,n,T,A)
def boxm(name,sx,sy,sz,amp=.03,planks=0,h=.035):
    def f(P):
        q=[np.abs(P[0])-sx,np.abs(P[1])-sy,np.abs(P[2])-sz];d=np.sqrt(np.maximum(q[0],0)**2+np.maximum(q[1],0)**2+np.maximum(q[2],0)**2)+np.minimum(np.maximum(q[0],np.maximum(q[1],q[2])),0)-.03
        if planks: g=np.abs((P[1]+sy)/planks-np.floor((P[1]+sy)/planks)-.5);d=d+.035*ss(.44,.5,g)
        return d+amp*nz(P,3,5,3)
    v,n,t=march(f,(-sx-.12,-sy-.12,-sz-.12),(sx+.12,sy+.12,sz+.12),h);save(name,v,n,t)
def kettle():
    def f(P):
        r=np.sqrt(P[0]**2+P[2]**2);d=ell(P,(0,.18,0),(.30,.24,.30));d=smax(d,-.0-P[1],.03);d=smin(d,np.maximum(r-.15,np.abs(P[1]-.40)-.025),.03);d=smin(d,sph(P,(0,.47,0),.035),.02);d=smin(d,cap(P,(.24,.14,0),(.50,.40,0),.055,.032),.04)
        q=np.sqrt((np.sqrt(P[0]**2+(P[1]-.42)**2)-.25)**2+P[2]**2)-.018;q=np.maximum(q,.40-P[1]);return np.minimum(d,q)
    v,n,t=march(f,(-.4,-.06,-.4),(.6,.75,.4),.013);save('kettle',v,n,t)
def glass():
    def f(P):
        r=np.sqrt(P[0]**2+P[2]**2);R=.075+.02*P[1]/.2+.004*np.abs(np.sin(np.arctan2(P[0],P[2])*5));d=np.maximum(r-R,np.abs(P[1]-.1)-.1);return smax(d,-np.maximum(r-R+.012,.015-P[1]),.004)
    v,n,t=march(f,(-.13,-.02,-.13),(.13,.22,.13),.006);save('glass',v,n,t)
def logm():
    def f(P): return cap(P,(0,0,-1),(0,0,1),.17,.15)-.03*np.sin(np.arctan2(P[0],P[1])*7+P[2]*2)*.6+.03*nz(P,5,4,3)
    v,n,t=march(f,(-.3,-.3,-1.25),(.3,.3,1.25),.028);save('log',v,n,t)
def flameb():
    V=[];T=[];nu=26;nv=44
    for j in range(nv+1):
        y=j/nv;r=.30*np.sin(np.pi*min(1,(y*.97+.03))**.55)**1.1*(1-y*.3)
        for i in range(nu): th=2*np.pi*i/nu;q=r*(1+.30*np.sin(th*3+y*9)*(.3+y)+.16*np.sin(th*5-y*17));V.append((q*np.cos(th)+.10*np.sin(y*7)*y,y,q*np.sin(th)+.08*np.cos(y*8)*y))
    for j in range(nv):
        for i in range(nu):a=j*nu+i;b=j*nu+(i+1)%nu;T+=[(a,a+nu,b),(b,a+nu,b+nu)]
    V=np.array(V,np.float32);T=np.array(T);save('flameb',V,norms(V,T),T)
if __name__=="__main__": turban();beard();boxm('counter',1.5,.50,.42,planks=.25);boxm('stove',.34,.28,.30,.05);boxm('bench',.9,.05,.20,.015);kettle();glass();logm();flameb()
