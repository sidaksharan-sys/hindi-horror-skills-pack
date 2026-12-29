from model8 import *
def headstone():
    def f(P):
        r=np.sqrt(P[0]**2+(P[1]-1.05)**2)-.55;b=np.maximum(np.abs(P[0])-.55,np.maximum(P[1]-1.05,-P[1]-.4));d2=np.minimum(r,b);d=smax(d2,np.abs(P[2])-.11,.05)
        d=smin(d,np.maximum(np.maximum(np.abs(P[0])-.72,np.abs(P[1]-.02)-.14),np.abs(P[2])-.26)-.02,.05);ins=smax(np.abs(d2+.12)-.018,.10-P[2],.02);d=smax(d,-ins,.02)
        return d+.030*nz(P,3.4,6,4)
    v,n,t=march(f,(-.85,-.4,-.4),(.85,1.75,.4),.026);save('hstone',v,n,t)
def mound(name,open_=False):
    def f(P):
        d=ell(P,(0,-.05,0),(.72,.50,1.45))
        if open_: d=smax(d,-ell(P,(0,.35,.15),(.36,.55,.62)),.12)
        return d+.10*nz(P,2.6,9,4)+.03*nz(P,9,2,2)
    v,n,t=march(f,(-1.,-.25,-1.75),(1.,.75,1.75),.04);save(name,v,n,t)
def bell():
    def f(P):
        r=np.sqrt(P[0]**2+P[2]**2);y=P[1];R=.10+.10*np.clip((.30-y)/.30,0,1)**1.6+.035*ss(.05,.0,y);d=np.abs(r-R*(1-ss(.27,.36,y)))-.012;d=np.maximum(d,np.maximum(-y,y-.34));d=np.minimum(d,sph(P,(0,.04,0),.040));d=np.minimum(d,cap(P,(0,.05,0),(0,.30,0),.010,.010))
        return np.minimum(d,sph(P,(0,.36,0),.035))
    v,n,t=march(f,(-.28,-.05,-.28),(.28,.42,.28),.010);save('bell',v,n,t)
