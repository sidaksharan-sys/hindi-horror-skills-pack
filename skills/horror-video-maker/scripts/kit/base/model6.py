from model5 import *
def lap():
    def f(P):
        d=9e9
        for s in(-1,1):d=np.minimum(d,cap(P,(s*.42,-4.95,-.1),(s*.52,-4.85,1.85),.66,.62))
        d=smin(d,ell(P,(0,-5.1,1.2),(1.0,.55,1.1)),.3)
        y=P[1];k=np.clip((-4.9-y)/2.75,0,1);th=np.arctan2(P[0],P[2]-1.75);fo=(.05+.16*k)*np.sin(th*13+2*np.sin(th*3))+.05*k*np.sin(th*29)
        e=np.sqrt((P[0]/(1.12+.42*k))**2+((P[2]-1.75)/(.62+.42*k))**2)-1;q=np.maximum(e*(.62+.3*k)-fo*.6,np.maximum(y+4.95,-7.62-y))
        return smin(d,q,.25)
    v,n,t=march(f,(-1.95,-7.75,-1.),(1.95,-4.0,3.2),.05);save('lap',v,n,t)
