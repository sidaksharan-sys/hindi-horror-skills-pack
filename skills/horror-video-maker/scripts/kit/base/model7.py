from model6 import *
def sheet_pose(name,sit,h=.030):
    a=sit*1.42;c,s=np.cos(a),np.sin(a)
    # torso direction from hip: lying -> -z, sitting -> +y
    D=np.array([0,s,-c]);N=np.array([0,c,s])  # D along torso, N chest normal (up when lying, +z when sitting)
    def f(P):
        q=[P[0],P[1]*D[1]+P[2]*D[2],P[1]*N[1]+P[2]*N[2]]
        d=smin(ell(q,(0,.62,.02),(.40,.62,.17)),cap(q,(-.36,1.02,0),(.36,1.02,0),.13,.13),.14)
        d=smin(d,cap(q,(-.44,.95,0),(-.47,.15,.03),.10,.08),.10);d=smin(d,cap(q,(.44,.95,0),(.47,.15,.03),.10,.08),.10)
        hd=ell(q,(0,1.47,.05),(.245,.30,.26));d=smin(d,hd,.10+.20*sit)
        d=smin(d,sph(q,(0,1.42,.315),.028),.07)
        for x in(-.10,.10):d=smax(d,-ell(q,(x,1.49,.325),(.068,.060,.095)),.05)
        d=smax(d,-ell(q,(0,1.31,.31),(.060,.085,.085)),.04)
        for x in(-.15,.15):d=smin(d,cap(P,(x,.02,0),(x*1.05,-.0,1.42),.15,.10),.12);d=smin(d,cap(P,(x*1.05,.0,1.45),(x*1.15,.27,1.52),.09,.07),.10)
        L=1.80
        m=np.sqrt(np.maximum(np.abs(P[0])-.50,0)**2+np.maximum(np.abs(P[2])-L+.02,0)**2+np.maximum(np.abs(P[1]+.33)-.18,0)**2)-.05
        d=smin(d,m,.13)
        # cloth tension folds
        w=np.sin(P[0]*21+3*np.sin(P[2]*2.3)+P[1]*5)*.006+np.sin(P[2]*15+4*P[0]+P[1]*13)*.005+.018*nz(P,3.2,4,3)
        th=np.arctan2(q[0],q[2]+.05);nf=1-ss(.30,.10,np.sqrt(q[0]**2+(q[1]-1.45)**2))*(q[2]>0)
        w=w+(.030*np.abs(np.sin(th*5+1.3*np.sin(q[1]*3.1)+q[1]*1.2))**.7-.016+.010*np.sin(th*13+q[1]*4))*nf*ss(1.75,1.25,q[1])*(.45+.75*sit)
        w=w+.022*np.sin((P[0]+P[2])*24)*ss(-.12,-.45,P[1])
        return smax(d-w,-(P[1]+.52+.03*np.sin(P[2]*7+P[0]*5)),.02)
    v,n,t=march(f,(-.72,-.6,-2.0),(.72,2.0,2.0),h);save(name,v,n,t)
def text(name,s,fontp,px=150,h=1.):
    from PIL import Image,ImageDraw,ImageFont
    f=ImageFont.truetype(fontp,px);b=f.getbbox(s);im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8));ImageDraw.Draw(im).text((4-b[0],4-b[1]),s,font=f,fill=255);A=np.array(im)>127;H,W=A.shape;k=h/H;V=[];T=[]
    for y in range(H):
        r=np.flatnonzero(np.diff(np.concatenate([[0],A[y].astype(int),[0]])))
        for x0,x1 in zip(r[::2],r[1::2]):
            n=max(1,int((x1-x0)/12));xs=np.linspace(x0,x1,n+1)
            for i in range(n):
                o=len(V);X0,X1=(xs[i]-W/2)*k,(xs[i+1]-W/2)*k;Y0,Y1=(H/2-y-1)*k,(H/2-y)*k;V+=[(X0,Y0,0),(X1,Y0,0),(X1,Y1,0),(X0,Y1,0)];T+=[(o,o+1,o+2),(o,o+2,o+3)]
    V=np.array(V,np.float32);save(name,V,np.tile(np.array([0,0,1],np.float32),(len(V),1)),np.array(T))
