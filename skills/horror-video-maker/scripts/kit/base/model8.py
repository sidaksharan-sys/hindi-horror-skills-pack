from model7 import *
def seat():
    def f(P):
        a=ell(P,(0,.62,.02),(9,9,9));q=[np.abs(P[0])-.60,np.abs(P[1]-.72)-.12,np.abs(P[2]-.05)-.46];rb=lambda q,r:np.sqrt(np.maximum(q[0],0)**2+np.maximum(q[1],0)**2+np.maximum(q[2],0)**2)+np.minimum(np.maximum(q[0],np.maximum(q[1],q[2])),0)-r
        d=rb(q,.07);z=P[2]+.52+.14*(P[1]-.7);q=[np.abs(P[0])-.60,np.abs(P[1]-1.32)-.50,np.abs(z)-.07];d=smin(d,rb(q,.07),.05)
        g=np.abs(((P[0]+.3)/.30)%1-.5);return d+.018*ss(.40,.5,g)+.010*nz(P,4,3,2)
    v,n,t=march(f,(-.76,.45,-.85),(.76,2.45,.68),.03);save('seat',v,n,t)
