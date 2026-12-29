from scene import *
MOON=np.array([.30,.34,1.]);
def night(f,mdir=(.35,.38,1.),t=0,k=1.,fogd=.045):
    m=np.array(mdir,float);m/=np.linalg.norm(m);f.sky(m);f.light(m*22+np.array([0,1,0]),(0,1,0),24,tuple(np.array([.85,1.35,2.9])*k),0,.0,1536,5)
    f.light((-7,6,-9),(0,1,0),180,(.045,.075,.17),0,0,0);f.amb((.016,.026,.060),(.008,.009,.016));f.fog((.010,.017,.042),fogd)
def wellset(f,t=0,ropey=-1.6,gnd=True,rope=True):
    if gnd:f.I('ground',7,T())
    f.I('well',5,T());f.I('shaft',5,T(),(),2 if False else 0);f.I('disc',14,T(None,(0,-6.2,0),1.12))
    for sx in(-1,1): f.I('post',4,T(rz(sx*.03),(sx*1.32,2.25,0),(1,1.0,1)),[0]*8+[9,1.6,9,1])
    f.I('beam',4,T(rz(np.pi/2+.02),(0,3.72,0)),[0]*8+[9,1.6,9,1]);f.I('pulley',4,T(rx(t*.2),(0,3.28,0)),[0]*8+[8,8,8,.9])
    if not rope: return
    sw=.05*np.sin(t*1.3);f.I('rope',13,T(rz(sw),(0,3.30,.36),(1,3.3-ropey,1)));
def trees(f):
    for n,x,z,r,s in(('tree1',-5.5,6.5,.3,1.15),('tree2',5.8,8.5,2.,1.3),('tree1',-8.5,-5,2.4,1.2),('tree2',7,-4,4,1.1),('tree1',1.8,12.5,1.2,1.3)): f.I(n,16,T(ry(r),(x,0,z),s))
def house(f,t=0,pos=(0,0,-11),yaw=0,lamp=1.):
    B=T(ry(yaw),pos);f.I('wall_front',6,B,[0]*8+[1.25,1]);f.I('thatch',11,B@T(None,(0,3.75,-.1),(1.25,1.1,1.1)))
    for sx in(-1,1):f.I('post',4,B@T(None,(sx*1.08,1.45,.16),(1.2,.98,1.2)),[0]*8+[9,1.6,9,1.1])
    f.I('beam',4,B@T(rz(np.pi/2),(0,3.0,.16),(1.5,.72,1.5)),[0]*8+[9,1.6,9,1.1])
    f.I('wall_back',6,B@T(None,(0,0,-4.2)),[0]*8+[1.6,1]);p=(B@np.array([.0,1.7,-1.6,1]))[:3];q=(B@np.array([0,.7,5,1]))[:3]
    fl=1+.10*np.sin(t*9)+.06*np.sin(t*23);f.light(p,q,62,tuple(np.array([9,3.9,1.3])*lamp*fl),1.9,.016*lamp,768,10)
