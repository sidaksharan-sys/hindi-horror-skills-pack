// Tiny software 3D renderer: visibility buffer raster, shadow maps, procedural materials, fog glow, SSAO, DOF, bloom.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <string>
#include <cstring>
#include <algorithm>
#include <omp.h>
using namespace std;
struct V{float x,y,z;V(float a=0):x(a),y(a),z(a){}V(float a,float b,float c):x(a),y(b),z(c){}};
static inline V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V operator*(V a,V b){return V(a.x*b.x,a.y*b.y,a.z*b.z);} static inline V operator*(V a,float s){return V(a.x*s,a.y*s,a.z*s);}
static inline V& operator+=(V&a,V b){a=a+b;return a;}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(V a){return sqrtf(dot(a,a));} static inline V norm(V a){return a*(1.f/(len(a)+1e-12f));}
static inline float cl(float x,float a=0,float b=1){return x<a?a:x>b?b:x;} static inline float ss(float a,float b,float x){float t=cl((x-a)/(b-a));return t*t*(3-2*t);}
static inline float mx(float a,float b,float t){return a+(b-a)*t;} static inline V mx(V a,V b,float t){return a+(b-a)*t;}
// ---- noise with derivatives
static float HT[4096]; static unsigned char PM[512];
static inline float h3(int x,int y,int z){return HT[(PM[(PM[(PM[x&255]+y)&255]+z)&255]*16+((x^y^z)&15))&4095];}
static inline float vn(V p,V&d){int ix=(int)floorf(p.x),iy=(int)floorf(p.y),iz=(int)floorf(p.z);float fx=p.x-ix,fy=p.y-iy,fz=p.z-iz;
 float ux=fx*fx*fx*(fx*(fx*6-15)+10),uy=fy*fy*fy*(fy*(fy*6-15)+10),uz=fz*fz*fz*(fz*(fz*6-15)+10);
 float dx=30*fx*fx*(fx*(fx-2)+1),dy=30*fy*fy*(fy*(fy-2)+1),dz=30*fz*fz*(fz*(fz-2)+1);
 float a=h3(ix,iy,iz),b=h3(ix+1,iy,iz),c=h3(ix,iy+1,iz),e=h3(ix+1,iy+1,iz),f=h3(ix,iy,iz+1),g=h3(ix+1,iy,iz+1),h=h3(ix,iy+1,iz+1),i=h3(ix+1,iy+1,iz+1);
 float k0=a,k1=b-a,k2=c-a,k3=f-a,k4=a-b-c+e,k5=a-c-f+h,k6=a-b-f+g,k7=-a+b+c-e+f-g-h+i;
 d=V(dx*(k1+k4*uy+k6*uz+k7*uy*uz),dy*(k2+k5*uz+k4*ux+k7*uz*ux),dz*(k3+k6*ux+k5*uy+k7*ux*uy));
 return k0+k1*ux+k2*uy+k3*uz+k4*ux*uy+k5*uy*uz+k6*uz*ux+k7*ux*uy*uz;}
static inline float vn(V p){V d;return vn(p,d);}
static inline float fbm(V p,int o,V&g){float s=0,a=.5f,f=1;g=V(0);for(int i=0;i<o;i++){V d;s+=a*vn(p*f+V(i*17.3f,i*9.1f,i*5.7f),d);g+=d*(a*f);a*=.5f;f*=2.03f;}return s;}
static inline float fbm(V p,int o){V g;return fbm(p,o,g);}
// worley-ish cracks: distance to cell edge (2d)
static inline float crack(float x,float y,float&id){int ix=(int)floorf(x),iy=(int)floorf(y);float d1=9,d2=9;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){float cx=ix+i+.5f+.42f*h3(ix+i,iy+j,3),cy=iy+j+.5f+.42f*h3(ix+i,iy+j,7);float d=(cx-x)*(cx-x)+(cy-y)*(cy-y);if(d<d1){d2=d1;d1=d;id=h3(ix+i,iy+j,11);}else if(d<d2)d2=d;}return sqrtf(d2)-sqrtf(d1);}
// ---- data
struct Mesh{int nv,nt;vector<V>p,n;vector<float>a;vector<int>t;int kind;};
struct Inst{int m,mat;float M[12];float q[16];int flags;vector<V>w,wn;int base;};
struct Light{V p,d;float co;V c;float r,scat;int sh;vector<float>z;V X,Y,Z;float f;float soft;};
static vector<Mesh>G;static vector<string>GN;
static int W,H;
static V xf(const float*M,V p){return V(M[0]*p.x+M[1]*p.y+M[2]*p.z+M[3],M[4]*p.x+M[5]*p.y+M[6]*p.z+M[7],M[8]*p.x+M[9]*p.y+M[10]*p.z+M[11]);}
static V xd(const float*M,V p){return V(M[0]*p.x+M[1]*p.y+M[2]*p.z,M[4]*p.x+M[5]*p.y+M[6]*p.z,M[8]*p.x+M[9]*p.y+M[10]*p.z);}
static inline float gs(float dx,float dy,float r){return expf(-(dx*dx+dy*dy)/(r*r));}
// head deform: q0 jaw(rad) q1 smile q2 browUp q3 worry(inner up)/-anger q4 stretch q5 squint q6 pucker
static V deform(int kind,V p,const float*q){
 if(kind==1||kind==2||kind==3){ // 1 head, 2 lower teeth/tongue, 3 brows
  float ax=fabsf(p.x),sx=p.x<0?-1:1;V p0=p;
  float up=gs(ax-.36f,p.y-.50f,.26f)*ss(.2f,.5f,p.z); float in=gs(ax-.12f,p.y-.45f,.2f)*ss(.2f,.5f,p.z);
  if(kind==3){up=1;in=ss(.42f,.12f,ax);}
  p.y+=q[2]*.11f*up+q[3]*.10f*in; if(q[3]<0)p.x+=sx*q[3]*.03f*in;
  if(kind!=3){float c=gs(ax-.25f,p.y+.62f,.17f)*ss(.2f,.45f,p.z);p.x+=sx*c*.085f*q[1];p.y+=c*.12f*q[1];p.z-=c*.04f*fabsf(q[1]);
   float ck=gs(ax-.42f,p.y+.25f,.2f)*ss(.2f,.45f,p.z);if(q[1]>0){p.y+=ck*.06f*q[1];p.z+=ck*.05f*q[1];p.x+=sx*ck*.02f*q[1];}
   float pk=gs(p.x,p.y+.62f,.3f)*ss(.3f,.5f,p.z);p.x*=1-.28f*q[6]*pk;p.z+=.06f*q[6]*pk;
   float h=mx(.010f,.36f,ss(.19f,.44f,ax));float w=kind==2?1.f:ss(-.62f+h,-.62f-h,p0.y)*ss(-.45f,.12f,p0.z);
   {float nl=ss(-1.0f,-.68f,p0.y)*ss(-.50f,-.60f,p0.y)*ss(.36f,.22f,ax)*ss(.45f,.7f,p0.z);float k=cl(ax/.235f);if(kind!=2)w*=1-.62f*k*k*k*nl;if(kind==1&&q[0]>0){float u=ss(-.635f,-.60f,p0.y)*ss(-.34f,-.56f,p0.y)*ss(.45f,.7f,p0.z)*max(0.f,1-k*k);p.y+=q[0]*.13f*u;}}
   float an=q[0]*w,cy=-.12f,cz=-.12f;float y=p.y-cy,z=p.z-cz,co=cosf(an),si=sinf(an);p.y=cy+y*co-z*si;p.z=cz+y*si+z*co;
   if(q[4]>0&&w>0)p.y-=q[4]*w*.5f;
   if(q[0]>.15f){float nar=(q[0]-.15f)*gs(0,p.y+.7f,.5f)*ss(.2f,.5f,p.z);p.x*=1-.22f*nar;}
  }
 }else if(kind==4){ // flame sway
  float k=p.y>0?p.y*p.y:0;p.x+=k*q[0];p.z+=k*q[1];p.y*=1+q[2];
 }else if(kind==6){ // skirt sway
  float k=ss(-4.4f,-8.4f,p.y);float th=atan2f(p.x,p.z);p.x+=k*(q[1]*sinf(q[0]+p.y*.7f)*.35f+.05f*q[1]*sinf(q[0]*1.7f+th*3));p.z+=k*(q[2]*.5f+q[1]*.18f*sinf(q[0]*.8f+1.3f+p.y*.6f));
 }else if(kind==7){ // long hair / veil sway
  float k=q[3]>0?ss(1.2f,5.5f,p.y):ss(-.6f,-6.5f,p.y);p.x+=k*q[1]*.45f*sinf(q[0]+p.y*.55f);p.z+=k*(q[2]+q[1]*.25f*sinf(q[0]*.7f+p.y*.8f+1));
 }else if(kind==5){ // cloth breathing
  p.y+=q[0]*.03f*ss(-1.6f,.2f,p.y);p.x*=1+q[0]*.012f;p.z*=1+q[0]*.02f;
 }
 return p;}
static void prep(Inst&I){Mesh&m=G[I.m];I.w.resize(m.nv);I.wn.resize(m.nv);
 if(m.kind==0){float s=1.f/(cbrtf(fabsf(I.M[0]*(I.M[5]*I.M[10]-I.M[6]*I.M[9])-I.M[1]*(I.M[4]*I.M[10]-I.M[6]*I.M[8])+I.M[2]*(I.M[4]*I.M[9]-I.M[5]*I.M[8])))+1e-9f);(void)s;
  #pragma omp parallel for schedule(static)
  for(int i=0;i<m.nv;i++){I.w[i]=xf(I.M,m.p[i]);I.wn[i]=xd(I.M,m.n[i]);}
 }else{
  #pragma omp parallel for schedule(static)
  for(int i=0;i<m.nv;i++){I.w[i]=xf(I.M,deform(m.kind,m.p[i],I.q));I.wn[i]=V(0);}
  for(int i=0;i<m.nt;i++){int a=m.t[3*i],b=m.t[3*i+1],c=m.t[3*i+2];V n=cross(I.w[b]-I.w[a],I.w[c]-I.w[a]);I.wn[a]+=n;I.wn[b]+=n;I.wn[c]+=n;}
 }}
// raster in camera space X right, Y up, Z forward
template<class F> static void raster(const vector<Inst>&S,V o,V X,V Y,V Z,float f,int w,int h,vector<float>&zb,int y0,int y1,bool shadow,F put){
 vector<float>sx,sy,sz;
 for(size_t k=0;k<S.size();k++){const Inst&I=S[k];if(shadow&&(I.flags&1))continue;if(!shadow&&(I.flags&2))continue;const Mesh&m=G[I.m];sx.resize(m.nv);sy.resize(m.nv);sz.resize(m.nv);
  for(int i=0;i<m.nv;i++){V d=I.w[i]-o;float z=dot(d,Z);sz[i]=z;float iz=z>.02f?1.f/z:0;sx[i]=w*.5f+f*dot(d,X)*iz;sy[i]=h*.5f-f*dot(d,Y)*iz;}
  for(int t=0;t<m.nt;t++){int a=m.t[3*t],b=m.t[3*t+1],c=m.t[3*t+2];if(sz[a]<.03f||sz[b]<.03f||sz[c]<.03f)continue;
   float ay=sy[a],by=sy[b],cy=sy[c];float mny=min(ay,min(by,cy)),mxy=max(ay,max(by,cy));if(mxy<y0||mny>=y1)continue;
   float ax=sx[a],bx=sx[b],cx=sx[c];float mnx=min(ax,min(bx,cx)),mxx=max(ax,max(bx,cx));if(mxx<0||mnx>=w)continue;
   float ar=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);if(fabsf(ar)<1e-9f)continue;float ia=1/ar;
   int px0=max(0,(int)ceilf(mnx-.5f)),px1=min(w-1,(int)floorf(mxx-.5f)),py0=max(y0,(int)ceilf(mny-.5f)),py1=min(y1-1,(int)floorf(mxy-.5f));
   if(px1<px0||py1<py0)continue;
   float iza=1/sz[a],izb=1/sz[b],izc=1/sz[c];
   float dbx=(cy-ay)*ia,dcx=-(by-ay)*ia;
   for(int y=py0;y<=py1;y++){float fy=y+.5f-ay;float fx=px0+.5f-ax;float u=(fx*(cy-ay)-fy*(cx-ax))*ia,v=(fy*(bx-ax)-fx*(by-ay))*ia;float*zr=&zb[(size_t)y*w];
    for(int x=px0;x<=px1;x++,u+=dbx,v+=dcx){if(u<-1e-5f||v<-1e-5f||u+v>1.00001f)continue;float iz=iza+(izb-iza)*u+(izc-iza)*v;if(iz>zr[x]){zr[x]=iz;put(x,y,(int)k,t);}}}
  }}}
static float shadowAt(const Light&L,V p,V n,int seed){V d=p+n*.018f-L.p;float z=dot(d,L.Z);if(z<.05f)return 1;int N=(int)sqrtf((float)L.z.size());float u=N*.5f+L.f*dot(d,L.X)/z,v=N*.5f-L.f*dot(d,L.Y)/z;if(u<2||v<2||u>N-3||v>N-3)return 1;
 float bias=.02f+z*.004f;float a=seed*2.399963f;float R=L.soft*N/1024.f;
 // blocker estimate
 float bz=0;int bc=0;for(int i=0;i<6;i++){float r=R*2.2f*sqrtf((i+.5f)/6),t=a+i*2.399963f;int x=(int)(u+r*cosf(t)),y=(int)(v+r*sinf(t));if(x<0||y<0||x>=N||y>=N)continue;float iz=L.z[(size_t)y*N+x];if(iz>0&&1/iz<z-bias){bz+=1/iz;bc++;}}
 if(!bc)return 1;bz/=bc;float pr=cl((z-bz)/bz*R*3.2f,1.1f,R*3.f);float s=0;const int K=18;
 for(int i=0;i<K;i++){float r=pr*sqrtf((i+.5f)/K),t=a*1.7f+i*2.399963f;int x=(int)(u+r*cosf(t)),y=(int)(v+r*sinf(t));if(x<0||y<0||x>=N||y>=N){s+=1;continue;}float iz=L.z[(size_t)y*N+x];s+=(iz<=0||1/iz>=z-bias)?1:0;}
 return s/K;}
struct Sf{V a,e,g;float ro,sp,sss,trans;float ao;};
static V skinTone(int k){switch(k){case 1:return V(.50f,.27f,.155f);case 2:return V(.40f,.36f,.33f);default:return V(.56f,.30f,.17f);}}
static void material(int mat,V p,V n,const float*q,const float*ax,Sf&s,float tm){s.a=V(.5f);s.e=V(0);s.g=V(0);s.ro=.8f;s.sp=.04f;s.sss=0;s.trans=0;s.ao=1;V g;
 switch(mat){
 case 0:{ // skin q8 tone, q9 age, q10 dead, q11 ash
  float age=q[9],dead=q[10];V b=skinTone((int)q[8]);b=mx(b,V(.33f,.34f,.35f),dead);
  float f1=fbm(p*3.1f,4,g);b=b*(1+.35f*f1);V gb;float f2=fbm(p*11.f,3,gb);b=b*(1+.16f*f2);
  // warm nose/cheek/ears
  float red=gs(fabsf(p.x)-.42f,p.y+.2f,.24f)*ss(.2f,.6f,p.z)+gs(p.x,p.y+.22f,.16f)*ss(.7f,1.f,p.z)+ss(.78f,.95f,fabsf(p.x))*.7f;b=mx(b,b*V(1.22f,.80f,.72f),cl(red)*(1-dead)*.8f);
  // freckles / age spots
  float fr=vn(p*22.f+V(3,1,7));float fk=ss(.62f,.8f,fr)*(gs(fabsf(p.x)-.35f,p.y+.12f,.35f)*.7f+age*.8f);b=mx(b,b*V(.45f,.36f,.32f),cl(fk)*.7f);
  b=mx(b,mx(V(.42f,.12f,.09f),V(.20f,.09f,.09f),dead),ax[0]*.75f); // lips
  b=mx(b,b*mx(V(.42f,.30f,.30f),V(.10f,.08f,.09f),dead),cl(ax[2]*(.55f+.5f*age+.6f*dead))); // sockets
  // pores + fine wrinkles (stretched noise)
  V g3;vn(p*62.f,g3);s.g+=g3*(.11f);V g4;vn(p*27.f+V(5),g4);s.g+=g4*.10f;s.g+=gb*.16f;
  if(age>0){V q2(p.x*4.f,p.y*30.f+4*vn(p*4.f),p.z*4.f);V d;float w=vn(q2,d);float wm=age*(ss(.25f,.6f,p.y)*.9f+.35f+.8f*gs(fabsf(p.x)-.62f,p.y-.08f,.24f));s.g+=V(d.x*.1f,d.y*.55f,d.z*.1f)*wm;b=b*(1-.22f*wm*ss(.1f,-.5f,w));
   V q3(p.x*26.f+3*vn(p*5.f),p.y*5.f,p.z*5.f);float w2=vn(q3,d);float wl=age*ss(-.45f,-.8f,p.y)*.8f;s.g+=V(d.x*.5f,d.y*.08f,0)*wl;(void)w2;}
  if(dead>0){float id;float c=crack(p.x*4.2f+1.2f*vn(p*3.f),p.y*4.2f+1.2f*vn(p*3.f+V(9)),id);float k=ss(.09f,.0f,c)*dead*ss(-.2f,.35f,vn(p*2.2f)+.35f);b=mx(b,V(.05f,.035f,.04f),k*.9f);s.g+=V(vn(p*40.f),vn(p*40.f+V(3)),0)*k*2.f;
   float vv=fabsf(vn(p*5.f+V(2)));b=mx(b,V(.16f,.15f,.22f),ss(.07f,.0f,vv)*dead*.45f);}
  if(q[11]>1.5f){float w=q[11]-2;float id;V pw=p*3.4f+V(vn(p*5.f),vn(p*5.f+V(4)),0)*.35f;float c=crack(pw.x+pw.z*.6f,pw.y,id);float c2=crack(pw.x*2.6f+3,pw.y*2.6f+pw.z,id);float hot=.55f+.45f*vn(V(p.x*2.2f,p.y*2.2f-tm*.8f,p.z*2.2f+tm*.5f));V ch=mx(V(.020f,.015f,.013f),V(.10f,.085f,.075f),ss(-.1f,.5f,f1+f2*.5f));b=mx(b,ch,w);float k=ss(.075f,.0f,c)+.5f*ss(.05f,.0f,c2);s.e+=V(3.4f,.72f,.07f)*(k*hot*w*(1-ax[1]));s.g+=gb*.5f*w;}
  else if(q[11]>0){float k=ss(-.15f,.25f,f1+.2f)*q[11];b=mx(b,V(.5f,.48f,.45f),k*.6f);}
  if(q[12]>0){ // hair painted scalp mask above hairline
   float hl=.80f-.30f*ss(.15f,.9f,fabsf(p.x))+.05f*vn(p*9.f)-1.1f*ss(.35f,-.25f,p.z);float k=ss(hl-.05f,hl+.07f,p.y)*ss(-.55f,-.2f,p.y+ss(.1f,-.2f,p.z)*.5f);b=mx(b,q[12]>1.5f?V(.22f,.21f,.20f):V(.022f,.015f,.012f),k);}
  if(q[14]>0){float ex=fabsf(p.x)-.345f;float dr=ss(.0f,-.10f,p.y)*ss(-1.0f,-.35f,p.y+.25f*vn(V(p.x*9,1,3)));float ln=vn(V(p.x*26.f,p.y*1.3f,2.f));float k=dr*ss(.20f,.05f,fabsf(ex))*ss(-.12f,.25f,ln)+.9f*expf(-(ex*ex+(p.y-.08f)*(p.y-.08f))/.062f);b=mx(b,V(.012f,.009f,.011f),cl(k*q[14])*ss(.2f,.5f,p.z));}
  if(q[15]>0){float k=ss(-.38f,-.58f,p.y)*ss(-.1f,.3f,p.z)*(1-ax[0])*(.55f+.25f*vn(p*31.f));k=max(k,ss(-.30f,-.62f,p.y)*ss(-.1f,.4f,p.z)*(1-ax[0])*.35f);b=mx(b,V(.045f,.04f,.04f),k*q[15]*.8f);}
  if(q[13]>0){float r=len(V(p.x,p.y-.60f,0));if(p.z>.3f)b=mx(b,V(.42f,.02f,.02f),ss(.058f,.046f,r));}
  b=mx(b,V(.10f,.012f,.012f),ax[1]); // mouth interior
  s.a=b;s.ro=mx(.52f,.38f,cl(ax[0]+red*.35f));s.sp=.045f;s.sss=.9f*(1-.55f*dead)*(1-ax[1]);s.ao=1-.75f*ax[1];break;}
 case 1:{ // eyeball unit sphere, +z front. q8 iris r,g,b q11 pupil size q12 dead(black) q13 glow
  V u=norm(p);float a=acosf(cl(u.z,-1,1));V wh=V(.80f,.74f,.66f);float ph=atan2f(u.y,u.x);float v=fabsf(vn(V(cosf(ph)*3.5f+a*1.5f,sinf(ph)*3.5f,a*5.f)));wh=mx(wh,V(.55f,.10f,.07f),ss(.05f,0.f,v)*ss(.55f,1.25f,a)*.75f);wh=mx(wh,V(.62f,.34f,.24f),ss(.7f,1.35f,a)*.7f);
  float ir=.50f,pu=q[11];V ic(q[8],q[9],q[10]);ic=ic*(1+.6f*vn(V(cosf(ph)*9,sinf(ph)*9,a*3.f)));ic=mx(ic*1.6f,ic*.35f,ss(.25f,ir,a));V c=mx(ic,wh,ss(ir-.02f,ir+.03f,a));c=mx(V(.004f),c,ss(pu-.02f,pu+.02f,a));
  if(q[12]>0){V bk=V(.012f,.010f,.012f);V c2=mx(V(q[8],q[9],q[10]),bk,ss(.10f,.16f,a));c=mx(c,c2,q[12]);s.e=V(q[8],q[9],q[10])*(ss(.17f,.08f,a)*q[13]);}
  s.a=c;s.ro=.09f;s.sp=.06f;break;}
 case 2:{ // hair
  V b(q[8],q[9],q[10]);float f=vn(V(p.x*30,p.y*7,p.z*30));b=b*(1+.6f*f);V d;vn(V(p.x*60,p.y*6,p.z*60),d);s.g=V(d.x,d.y*.1f,d.z)*.35f;s.a=b;s.ro=.42f;s.sp=.09f;break;}
 case 3:{ // cloth: q8-10 color, q11 pattern(0 none 1 flowers 2 checks), q12-14 accent, q15 scale
  V b(q[8],q[9],q[10]),ac(q[12],q[13],q[14]);float sc=q[15];float f=fbm(p*2.4f,3,g);b=b*(1+.35f*f);float th=atan2f(p.x,p.z);float uu=th*sc*1.1f,vv=p.y*sc;
  if((int)q[11]==1){float fx=uu-floorf(uu)-.5f,fy=vv-floorf(vv)-.5f;float r=sqrtf(fx*fx+fy*fy),a=atan2f(fy,fx);float pet=.20f+.09f*cosf(5*a);float k=ss(.035f,.012f,fabsf(r-pet))+ss(.055f,.035f,r);b=mx(b,ac,cl(k)*.26f);}
  if((int)q[11]==2){float a=fabsf(uu-floorf(uu)-.5f),c=fabsf(vv-floorf(vv)-.5f);float k=ss(.07f,.045f,a)+ss(.07f,.045f,c);b=mx(b,ac,cl(k)*.55f);b=b*(1-.25f*(ss(.2f,.24f,a)+ss(.2f,.24f,c)));}
  if((int)q[11]==3){float k=ss(.06f,.04f,fabsf(ax[3]-.5f));b=mx(b,ac,k*.9f);float k2=ss(.03f,.02f,fabsf(ax[3]-.34f));b=mx(b,ac*V(.9f,.5f,.3f),k2*.9f);}
  float wv=sinf(uu*95.f)*sinf(vv*95.f);b=b*(1+.10f*wv);V d;vn(p*70.f,d);s.g=d*.14f+g*.12f;s.a=b;s.ro=.9f;s.sp=.02f;s.sss=.15f;break;}
 case 4:{ // wood
  V u(p.x*q[8],p.y*q[9],p.z*q[10]);V d;float f=fbm(V(u.x+.6f*vn(p*1.7f),u.y,u.z),4,d);float gr=vn(u*3.f);V b=mx(V(.16f,.075f,.035f),V(.33f,.17f,.08f),cl(.5f+.9f*f));b=b*(1-.45f*ss(.15f,.5f,gr));s.a=b*(q[11]>0?q[11]:1);s.g=V(d.x*q[8],d.y*q[9],d.z*q[10])*.16f;s.ro=.75f;break;}
 case 5:{ // stone blocks (bump from mesh) with moss
  float f=fbm(p*2.6f,5,g);V b=mx(V(.17f,.165f,.17f),V(.36f,.33f,.30f),cl(.5f+.9f*f));b=b*(1+.35f*(ax[3]-.5f));V g2;vn(p*15.f,g2);float ms=ss(.05f,.4f,vn(p*1.6f+V(4))+.25f*n.y);b=mx(b,V(.07f,.10f,.045f),ms*.6f);s.a=b;s.g=g*.42f+g2*.35f;s.ro=.82f;s.sp=.045f;break;}
 case 6:{ // mud wall with folk border, x-y in rest space
  float f=fbm(p*1.5f,5,g);V b=mx(V(.34f,.125f,.055f),V(.52f,.235f,.115f),cl(.5f+f));V g2;vn(p*9.f,g2);float id;float c=crack(p.x*.8f+.5f*vn(p*1.3f),p.y*.8f+.5f*vn(p*1.3f+V(8)),id);float k=ss(.035f,.0f,c)*ss(.0f,.3f,vn(p*.8f+V(3)));b=mx(b,V(.05f,.02f,.012f),k);
  float y=p.y-q[8];float wob=.02f*vn(p*6.f);V wt(.62f,.56f,.47f);float wear=ss(-.45f,.0f,vn(p*5.f)+.15f);
  if(q[9]>0){float x=p.x+p.z;if(y<0)b=b*V(.62f,.36f,.33f);float m=ss(.035f,.02f,fabsf(y+wob));float tri=fabsf(x*1.6f-floorf(x*1.6f)-.5f)*2;m=max(m,ss(.035f,.02f,fabsf(y-.16f-.30f*tri+wob)));float dx=(x*1.6f-floorf(x*1.6f)-.5f)/1.6f;m=max(m,ss(.06f,.045f,sqrtf(dx*dx+(y-.62f)*(y-.62f))));b=mx(b,wt,m*wear*.85f);}
  s.a=b;s.g=g*.5f+g2*.22f;s.ro=.92f;s.sp=.02f;break;}
 case 7:{ // cracked ground
  float f=fbm(V(p.x,0,p.z)*1.3f,5,g);V b=mx(V(.20f,.125f,.075f),V(.40f,.27f,.17f),cl(.5f+.9f*f));float wx=p.x*1.5f+.55f*vn(p*1.7f),wz=p.z*1.5f+.55f*vn(p*1.7f+V(8));float id,i2;float e=.02f;float c=crack(wx,wz,id);float k=ss(.09f,.0f,c);
  float cx=ss(.09f,0,crack(wx+e,wz,i2)),cz=ss(.09f,0,crack(wx,wz+e,i2));s.g+=V((k-cx)/e,0,(k-cz)/e)*.05f;b=b*(1+.25f*id);b=mx(b,V(.03f,.018f,.012f),k*.85f);V g2;vn(p*21.f,g2);s.g+=g*.3f+g2*.3f;s.a=b;s.ro=.9f;s.sp=.03f;break;}
 case 8:{float f=fbm(p*6.f,4,g);s.a=V(.50f,.19f,.09f)*(1+.5f*f);s.g=g*.2f;s.ro=.7f;break;}
 case 9:{ // flame
  float y=cl(p.y);V c=mx(V(1.f,.62f,.22f),V(1.f,.34f,.05f),ss(.35f,1.f,y));c=mx(V(.25f,.35f,1.f)*.5f,c,ss(.0f,.18f,y));s.a=V(0);s.e=c*(q[8]*(1.15f-.5f*y));break;}
 case 10:{V b(q[8],q[9],q[10]);float f=fbm(p*7.f,3,g);s.a=b*(1+.35f*f);s.g=g*.05f;s.ro=.28f;s.sp=.6f;break;}
 case 11:{V d;float f=vn(V(p.x*34.f,p.y*2.2f,p.z*2.2f),d);float f2=fbm(p*1.6f,3);s.a=mx(V(.11f,.085f,.055f),V(.38f,.29f,.17f),cl(.5f+.7f*f+.4f*f2));s.g=V(d.x*2.2f,d.y*.1f,d.z*.1f)*.35f;s.ro=.95f;s.sp=.02f;break;}
 case 12:{float f=vn(p*9.f);V b=mx(V(.62f,.55f,.40f),V(.33f,.24f,.12f),cl(q[8]+.3f*f));s.a=b;s.ro=.25f;s.sp=.06f;s.sss=.3f;break;}
 case 13:{V d;float a=atan2f(p.x,p.z);float r=sinf(p.y*60.f+a*2);s.a=V(.36f,.26f,.14f)*(1+.4f*r);s.g=V(0,cosf(p.y*60.f+a*2)*.6f,0);s.ro=.95f;break;}
 case 14:{V d;vn(V(p.x*3.f+tm*.6f,0,p.z*3.f),d);V d2;vn(V(p.x*9.f-tm,1,p.z*9.f),d2);s.a=V(.004f,.007f,.010f);s.g=V(d.x*.18f+d2.x*.03f,0,d.z*.18f+d2.z*.03f);s.ro=.06f;s.sp=.5f;break;}
 case 15:{s.a=V(q[8],q[9],q[10]);s.e=V(q[11],q[12],q[13]);s.ro=.9f;break;}
 case 16:{V d;float f=fbm(V(p.x*7,p.y*1.6f,p.z*7),4,d);s.a=mx(V(.05f,.04f,.035f),V(.17f,.13f,.10f),cl(.5f+f));s.g=V(d.x*7,d.y*1.6f,d.z*7)*.10f;s.ro=.9f;break;}
 case 18:{ // wet mud path
  float f=fbm(V(p.x,0,p.z)*1.6f,5,g);V b=mx(V(.070f,.047f,.030f),V(.20f,.135f,.085f),cl(.5f+.9f*f));V g2;float f2=fbm(V(p.x,0,p.z)*7.f,3,g2);b=b*(1+.4f*f2);float wet=ss(.06f,-.05f,p.y+.05f*f);b=b*mx(1.f,.45f,wet);float w2=ss(-.035f,-.07f,p.y+.03f*f);s.g=(g*.55f+g2*.8f)*(1-.93f*w2);V d;vn(V(p.x*5.f+tm*.5f,0,p.z*5.f),d);s.g+=d*(.05f*w2);s.a=mx(b,V(.010f,.012f,.016f),w2);s.ro=mx(mx(.85f,.36f,wet),.07f,w2);s.sp=mx(.035f,.10f,max(wet*.5f,w2));break;}
 case 19:{ // wet footprint
  V d;float f=vn(p*9.f,d);float rim=ss(.004f,.026f,p.y);s.a=mx(V(.010f,.007f,.006f),V(.16f,.11f,.07f),rim)*(1+.5f*f);s.g=d*.12f;s.ro=.20f;s.sp=.10f;break;}
 case 20:{ // khaki uniform
  V b(q[8],q[9],q[10]);float f=fbm(p*2.2f,4,g);b=b*(1+.45f*f);float dirt=ss(-4.f,-8.8f,p.y)*q[11];b=mx(b,V(.10f,.07f,.045f),dirt*cl(.6f+f));V d;vn(p*60.f,d);V d2;fbm(V(p.x*5,p.y*2.2f,p.z*5),3,d2);s.g=d*.12f+V(d2.x*5,d2.y*2.2f,d2.z*5)*.09f;s.a=b;s.ro=.9f;s.sp=.02f;s.sss=.1f;break;}
 case 21:{ // brushed steel panel; q8-10 tint q11 panel width q12 grime
  if(q[0]!=0)p=V(p.x*q[0],p.y*q[1]+q[3],p.z*q[2]);
  V d;float f=vn(V(p.x*3.f,p.y*90.f,p.z*3.f),d);float u=(fabsf(p.x)>fabsf(p.z)*50?p.z:p.x);float w=q[11]>0?q[11]:1.f;float k=u/w-floorf(u/w);float gap=ss(.018f,.006f,min(k,1-k)*w)+ss(.02f,.008f,fabsf(p.y-1.55f));gap=cl(gap);
  float gr=fbm(V(p.x*1.6f,p.y*.7f,p.z*1.6f),5);V g3;float dr=ss(.05f,.55f,fbm(V(p.x*7.f,p.y*.6f,p.z*7.f),4,g3))*ss(3.6f,.2f,p.y)*q[12];float sm=ss(.12f,.5f,gr)*q[12];
  V b=V(q[8],q[9],q[10])*(1+.10f*f+.25f*gr);b=mx(b,V(.13f,.075f,.035f),dr*.75f);b=mx(b,b*.35f,sm*.8f);b=mx(b,V(.012f),gap);s.a=b;s.g=V(d.x*.02f,d.y*2.f,d.z*.02f)*.012f+V(gr)*.02f;s.ro=.30f+.35f*dr+.2f*sm;s.sp=.45f*(1-gap)*(1-.7f*dr);break;}
 case 22:{ // tiles q8-10 a, q11 size, q12-14 b
  if(q[0]!=0)p=V(p.x*q[0],p.y*q[1]+q[3],p.z*q[2]);
  float z=q[11]>0?q[11]:.6f;float a=p.x/z,b2=p.z/z;int ia=(int)floorf(a),ib=(int)floorf(b2);float fa=a-ia,fb=b2-ib;float gr=ss(.035f,.015f,min(min(fa,1-fa),min(fb,1-fb)));float f=fbm(V(p.x*2.3f,p.y,p.z*2.3f),5,g);V c=((ia+ib)&1)?V(q[8],q[9],q[10]):V(q[12],q[13],q[14]);c=c*(1+.12f*h3(ia,ib,3));float st=ss(.05f,.5f,f);c=mx(c,c*.35f+V(.02f,.012f,.005f),st);c=mx(c,V(.02f),gr);V d;vn(p*30.f,d);s.a=c;s.g=g*.02f+d*.01f;s.ro=.22f+.5f*st+.4f*gr;s.sp=.10f*(1-gr);break;}
 case 23:{ // painted old wall two-tone q8-10 top q12-14 bottom, q11 split
  if(q[0]!=0)p=V(p.x*q[0],p.y*q[1]+q[3],p.z*q[2]);
  float f=fbm(p*1.3f,5,g);V d;float f2=fbm(p*6.f,4,d);float sp=q[11];V c=p.y>sp?V(q[8],q[9],q[10]):V(q[12],q[13],q[14]);float ln=ss(.05f,.03f,fabsf(p.y-sp));c=mx(c,V(.05f,.03f,.025f),ln);c=c*(1+.18f*f2);float pe=ss(.16f,.22f,f+.25f*f2);c=mx(c,V(.17f,.155f,.14f)*(1+.4f*f2),pe);float dr=ss(.0f,.6f,fbm(V(p.x*5.f,p.y*.35f,p.z*5.f),4))*.7f;c=c*(1-dr);s.a=c;s.g=d*.05f+g*.06f;s.ro=.8f-.2f*(1-pe);s.sp=.04f;break;}
 case 17:{ // marigold
  V d;vn(p*30.f,d);s.g=d*.5f;s.a=V(q[8],q[9],q[10])*(1+.4f*vn(p*14.f));s.ro=.85f;s.sss=.5f;break;}
 }}
static float rd(FILE*f){float x;if(fscanf(f,"%f",&x)!=1){fprintf(stderr,"bad scene\n");exit(1);}return x;}
int main(int c,char**v){ // r meshdir scene W H outpipe
 unsigned s=1234567;auto rn=[&](){s=s*1664525u+1013904223u;return (s>>8)/16777216.f;};for(int i=0;i<4096;i++)HT[i]=rn()*2-1;for(int i=0;i<256;i++)PM[i]=i;for(int i=255;i>0;i--)swap(PM[i],PM[(int)(rn()*(i+1))]);for(int i=0;i<256;i++)PM[256+i]=PM[i];
 string dir=v[1];FILE*sc=fopen(v[2],"r");W=atoi(v[3]);H=atoi(v[4]);FILE*out=fopen(v[5],"wb");bool timing=c>6;
 const float SC=W/1080.f;int n=0;char nm[256];fscanf(sc,"%d",&n);
 for(int i=0;i<n;i++){int kd;fscanf(sc,"%255s %d",nm,&kd);Mesh m;m.kind=kd;FILE*f=fopen((dir+"/"+nm+".bin").c_str(),"rb");if(!f){fprintf(stderr,"no mesh %s\n",nm);return 1;}fread(&m.nv,4,1,f);fread(&m.nt,4,1,f);m.p.resize(m.nv);m.n.resize(m.nv);m.a.resize(m.nv*4);m.t.resize(m.nt*3);fread(m.p.data(),12,m.nv,f);fread(m.n.data(),12,m.nv,f);fread(m.a.data(),16,m.nv,f);fread(m.t.data(),12,m.nt,f);fclose(f);G.push_back(move(m));}
 vector<float>zb(W*H);vector<int>vi(W*H),vt(W*H);vector<V>col(W*H),tmp(W*H);vector<float>dep(W*H);int w2=W/2,h2=H/2;vector<float>ao(w2*h2),ao2(w2*h2);vector<unsigned char>img(W*H*3);
 char tok[64];int fr=0;
 while(fscanf(sc,"%63s",tok)==1){if(strcmp(tok,"F"))continue;double T0=omp_get_wtime();
  V eye,tar;float fov=40,roll=0,fd=5,ap=0;V fog(0);float fogD=0;V at(.02f),ab(.01f);int sky=0;V moon(0,0,1);float expo=1,vig=.35f,grain=.02f,tm=0,sat=1,redw=0,fade=1;float shx=0,shy=0;float rayS=0;
  vector<Light>L;vector<Inst>S;struct P{V p;float r;V c;};vector<P>ps;
  while(fscanf(sc,"%63s",tok)==1&&strcmp(tok,"E")){
   if(!strcmp(tok,"CAM")){eye.x=rd(sc);eye.y=rd(sc);eye.z=rd(sc);tar.x=rd(sc);tar.y=rd(sc);tar.z=rd(sc);fov=rd(sc);roll=rd(sc);fd=rd(sc);ap=rd(sc);}
   else if(!strcmp(tok,"FOG")){fog.x=rd(sc);fog.y=rd(sc);fog.z=rd(sc);fogD=rd(sc);}
   else if(!strcmp(tok,"AMB")){at.x=rd(sc);at.y=rd(sc);at.z=rd(sc);ab.x=rd(sc);ab.y=rd(sc);ab.z=rd(sc);}
   else if(!strcmp(tok,"SKY")){sky=(int)rd(sc);moon.x=rd(sc);moon.y=rd(sc);moon.z=rd(sc);moon=norm(moon);}
   else if(!strcmp(tok,"POST")){expo=rd(sc);vig=rd(sc);grain=rd(sc);tm=rd(sc);sat=rd(sc);redw=rd(sc);fade=rd(sc);}
   else if(!strcmp(tok,"L")){Light l;l.p.x=rd(sc);l.p.y=rd(sc);l.p.z=rd(sc);V q;q.x=rd(sc);q.y=rd(sc);q.z=rd(sc);l.d=norm(q-l.p);l.co=rd(sc);l.c.x=rd(sc);l.c.y=rd(sc);l.c.z=rd(sc);l.r=rd(sc);l.scat=rd(sc);l.sh=(int)rd(sc);l.soft=rd(sc);L.push_back(l);}
   else if(!strcmp(tok,"I")){Inst i;i.m=(int)rd(sc);i.mat=(int)rd(sc);i.flags=(int)rd(sc);for(int k=0;k<12;k++)i.M[k]=rd(sc);int nq=(int)rd(sc);for(int k=0;k<16;k++)i.q[k]=k<nq?rd(sc):0;S.push_back(move(i));}
   else if(!strcmp(tok,"P")){P p;p.p.x=rd(sc);p.p.y=rd(sc);p.p.z=rd(sc);p.r=rd(sc);p.c.x=rd(sc);p.c.y=rd(sc);p.c.z=rd(sc);ps.push_back(p);}
  }
  (void)shx;(void)shy;(void)rayS;
  for(auto&i:S)prep(i);
  V Z=norm(tar-eye),X=norm(cross(Z,V(0,1,0))),Y=cross(X,Z);if(roll!=0){float cr=cosf(roll),sr=sinf(roll);V X2=X*cr+Y*sr;Y=Y*cr-X*sr;X=X2;}
  float foc=H*.5f/tanf(fov*.5f*3.14159265f/180);
  // shadow maps
  for(auto&l:L){l.Z=l.d;l.X=norm(cross(l.Z,fabsf(l.Z.y)>.95f?V(1,0,0):V(0,1,0)));l.Y=cross(l.X,l.Z);if(l.sh){int N=l.sh;l.z.assign((size_t)N*N,0);float half=acosf(cl(l.co,-.2f,1));half=min(half,1.25f);l.f=N*.5f/tanf(half*1.02f);
    #pragma omp parallel for schedule(dynamic,1)
    for(int b=0;b<4;b++)raster(S,l.p,l.X,l.Y,l.Z,l.f,N,N,l.z,b*N/4,(b+1)*N/4,true,[](int,int,int,int){});}}
  double T1=omp_get_wtime();
  fill(zb.begin(),zb.end(),0.f);fill(vi.begin(),vi.end(),-1);
  #pragma omp parallel for schedule(dynamic,1)
  for(int b=0;b<8;b++)raster(S,eye,X,Y,Z,foc,W,H,zb,b*H/8,(b+1)*H/8,false,[&](int x,int y,int k,int t){size_t i=(size_t)y*W+x;vi[i]=k;vt[i]=t;});
  double T2=omp_get_wtime();
  #pragma omp parallel for
  for(int i=0;i<W*H;i++)dep[i]=zb[i]>0?1/zb[i]:1e4f;
  // SSAO half res
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){int X0=x*2,Y0=y*2;float z=dep[Y0*W+X0];if(z>200){ao[y*w2+x]=1;continue;}float R=cl(.30f*foc/z,3,140*SC);float a=h3(x,y,fr&3)*6.28f;float o=0;const int K=11;
   for(int i=0;i<K;i++){float r=R*(i+.7f)/K,t=a+i*2.399963f;float dx=r*cosf(t),dy=r*sinf(t);int xa=X0+(int)dx,ya=Y0+(int)dy,xb=X0-(int)dx,yb=Y0-(int)dy;if(xa<0||ya<0||xb<0||yb<0||xa>=W||ya>=H||xb>=W||yb>=H)continue;float za=dep[ya*W+xa],zc=dep[yb*W+xb];float d=z-.5f*(za+zc);float wr=r*z/foc;float da=min(z-za,1.2f*wr),dc=min(z-zc,1.2f*wr);(void)d;float m=(da+dc)/(2*wr);if(z-za>.9f||z-zc>.9f)m*=.15f;o+=cl(m*1.15f-.04f);}
   ao[y*w2+x]=cl(1-1.5f*o/K);}
  for(int ps2=0;ps2<2;ps2++){
   #pragma omp parallel for
   for(int y=0;y<h2;y++)for(int x=0;x<w2;x++){float z=dep[y*2*W+x*2],s=0,w=0;for(int k=-3;k<=3;k++){int xx=ps2?x:x+k,yy=ps2?y+k:y;if(xx<0||yy<0||xx>=w2||yy>=h2)continue;float zz=dep[yy*2*W+xx*2];float q=fabsf(zz-z)<.05f*z?1.f:0.02f;s+=ao[yy*w2+xx]*q;w+=q;}ao2[y*w2+x]=s/w;}
   swap(ao,ao2);}
  // shade
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;V rd_=norm(Z*foc+X*(x+.5f-W*.5f)+Y*(H*.5f-y-.5f));V C(0);float T=1e3f;
   if(vi[i]<0){if(sky==1){float e=rd_.y;C=mx(V(.012f,.026f,.075f),V(.0025f,.006f,.022f),ss(-.05f,.6f,e));float md=dot(rd_,moon);float an=acosf(cl(md,-1,1));V mp=(rd_-moon*md)*18.f;float cr=fbm(mp+V(3),4);
      float cd=fbm(V(rd_.x*2.4f+tm*.012f,rd_.y*5.f,rd_.z*2.4f),5);float cm=ss(.0f,.5f,cd);C+=V(.18f,.26f,.45f)*(.55f*expf(-an*7.f)+.10f*expf(-an*2.2f));C=mx(C,C*1.2f+V(.010f,.016f,.034f)+V(.16f,.2f,.3f)*expf(-an*4.f)*.5f,cm*.7f);
      float mk=ss(.079f,.076f,an);C=mx(C,V(1.5f,1.42f,1.22f)*(1+.55f*cr),mk*(1-.45f*cm));
      V sp=rd_*190.f;int a=(int)floorf(sp.x),b=(int)floorf(sp.y),d=(int)floorf(sp.z);float hh=h3(a,b,d);if(hh>.985f){V cc(a+.5f,b+.5f,d+.5f);float dd=len(sp-cc);C+=V(.7f,.8f,1.f)*(ss(.35f,.0f,dd)*(hh-.985f)*60*(1-cm)*ss(.0f,.15f,e)*(1-mk));}}
     else C=fog;
   }else{const Inst&I=S[vi[i]];const Mesh&m=G[I.m];int t=vt[i],a=m.t[3*t],b=m.t[3*t+1],c2=m.t[3*t+2];
    V A=I.w[a],B=I.w[b],D=I.w[c2];V e1=B-A,e2=D-A,pv=cross(rd_,e2);float det=dot(e1,pv);float inv=1/(fabsf(det)<1e-14f?1e-14f:det);V tv=eye-A;float u=cl(dot(tv,pv)*inv,-.5f,1.5f);V qv=cross(tv,e1);float vv=cl(dot(rd_,qv)*inv,-.5f,1.5f);float w0=1-u-vv;
    float z=dep[i];T=z/dot(rd_,Z);V wp=eye+rd_*T;V rp=m.p[a]*w0+m.p[b]*u+m.p[c2]*vv;V nn=norm(I.wn[a]*w0+I.wn[b]*u+I.wn[c2]*vv);if(dot(nn,rd_)>0.f&&(I.mat!=0)){if(dot(cross(e1,e2),rd_)*dot(cross(e1,e2),nn)>0)nn=nn*-1;}
    float ax[4];for(int k=0;k<4;k++)ax[k]=cl(m.a[a*4+k]*w0+m.a[b*4+k]*u+m.a[c2*4+k]*vv);
    Sf s;material(I.mat,rp,nn,I.q,ax,s,tm);float detail=ss(11.f,3.f,z*len(V(I.M[0],I.M[4],I.M[8]))>0?z*30.f/foc*12.f/max(.2f,len(V(I.M[0],I.M[4],I.M[8]))):0);(void)detail;
    float pix=z/foc/max(.05f,len(V(I.M[0],I.M[4],I.M[8])));float bf=cl(1.3f-pix*60.f,.12f,1.f);
    V g=xd(I.M,s.g*bf);float gl=len(V(I.M[0],I.M[4],I.M[8]));g=g*(1/max(gl,1e-5f));V N=norm(nn-(g-nn*dot(g,nn))*.55f);
    V Vw=rd_*-1.f;float nv=max(.02f,dot(N,Vw));float aoo=1;{float fx=x*.5f-.25f,fy=y*.5f-.25f;int ix=(int)cl(fx,0,w2-2),iy=(int)cl(fy,0,h2-2);float tx=cl(fx-ix),ty=cl(fy-iy);aoo=mx(mx(ao[iy*w2+ix],ao[iy*w2+ix+1],tx),mx(ao[(iy+1)*w2+ix],ao[(iy+1)*w2+ix+1],tx),ty);}
    aoo*=s.ao;V amb=mx(ab,at,.5f+.5f*N.y);C=s.a*amb*aoo+s.e;float fr0=powf(1-nv,4.f);C+=at*(fr0*.5f*aoo*(1-s.ro*.6f));
    int seed=(x*7+y*13+((x^y)&7)*5+fr*3)&63;
    for(auto&l:L){V ld=l.p-wp;float d2=dot(ld,ld),d=sqrtf(d2);ld=ld*(1/d);float cone=1;if(l.co>-1){float cd=-dot(ld,l.d);cone=ss(l.co,l.co+(1-l.co)*.25f,cd);if(cone<=0)continue;}float att=l.r>0?1.f/(1+d2/(l.r*l.r)):1;float nl=dot(N,ld);float gn=dot(nn,ld);
     if(nl<-.5f)continue;float sh=1;if(l.sh)sh=shadowAt(l,wp,nn,seed);
     V df;if(s.sss>0){float k=s.sss;auto wr=[&](float w){return max(0.f,(nl+w)/((1+w)*(1+w)));};df=V(wr(.42f*k),wr(.16f*k),wr(.08f*k));V shc=V(powf(sh,1-.35f*k),powf(sh,1-.05f*k),sh);df=df*shc;}else df=V(max(0.f,nl)*sh);
     float sao=mx(aoo,1,.45f);C+=s.a*df*l.c*(att*cone*sao);
     if(nl>0&&gn>-.1f&&sh>0){V h=norm(ld+Vw);float nh=max(0.f,dot(N,h)),vh=max(0.f,dot(Vw,h));float al=s.ro*s.ro;float a2=al*al;float dd=nh*nh*(a2-1)+1;float D_=a2/(3.14159f*dd*dd);float k=al*.5f;float G_=1/((nv*(1-k)+k)*(nl*(1-k)+k));float F_=s.sp+(1-s.sp)*powf(1-vh,5.f);float sp=min(D_*G_*.25f*F_,14.f);V sc2=s.sp>.3f?s.a:V(1);C+=l.c*sc2*(sp*nl*sh*att*cone*sao);}
    }
    float fa=1-expf(-T*fogD);C=mx(C,fog,fa);
   }
   for(auto&l:L)if(l.scat>0){V q=eye-l.p;float b=dot(rd_,q),cc=dot(q,q);float sq=1/sqrtf(max(cc-b*b,.0025f));float TT=min(T,60.f);float in=sq*(atanf((TT+b)*sq)-atanf(b*sq));C+=l.c*(l.scat*in);}
   col[i]=C;}
  double T3=omp_get_wtime();
  // particles (soft discs)
  for(auto&p:ps){V d=p.p-eye;float z=dot(d,Z);if(z<.1f)continue;float sx=W*.5f+foc*dot(d,X)/z,sy=H*.5f-foc*dot(d,Y)/z;float coc=ap>0?min(26*SC,fabsf(z-fd)/z*ap*SC):0;float r0=p.r*foc/z,r=max(.8f,r0)+coc*.8f;float am=(r0*r0+.3f)/(r*r);int x0=max(0,(int)(sx-r-1)),x1=min(W-1,(int)(sx+r+1)),y0=max(0,(int)(sy-r-1)),y1=min(H-1,(int)(sy+r+1));for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){if(dep[y*W+x]<z)continue;float q=sqrtf((x+.5f-sx)*(x+.5f-sx)+(y+.5f-sy)*(y+.5f-sy))/r;col[y*W+x]+=p.c*(ss(1.f,.55f,q)*min(1.f,am*3));}}
  // DOF
  if(ap>0){const float RM=24*SC;vector<float>cc(W*H);
   #pragma omp parallel for
   for(int i=0;i<W*H;i++){float z=dep[i];float k=fabsf(z-fd)/z*ap*SC;cc[i]=min(RM,k);}
   int B=16,bw=(W+B-1)/B,bh=(H+B-1)/B;vector<float>mxb(bw*bh,0);for(int y=0;y<H;y++)for(int x=0;x<W;x++){float&q=mxb[(y/B)*bw+x/B];if(cc[y*W+x]>q)q=cc[y*W+x];}
   #pragma omp parallel for schedule(dynamic,8)
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;float m=0;int bx=x/B,by=y/B;for(int j=-2;j<=2;j++)for(int k=-2;k<=2;k++){int a=bx+k,b=by+j;if(a<0||b<0||a>=bw||b>=bh)continue;float q=mxb[b*bw+a];if(q>m&&q>(max(abs(j),abs(k))-1)*B)m=q;}
    if(m<.7f){tmp[i]=col[i];continue;}float z=dep[i];V s=col[i];float w=1;const int K=30;float a0=h3(x,y,5)*3.14f;for(int k=0;k<K;k++){float r=m*sqrtf((k+.5f)/K),t=a0+k*2.399963f;int xx=(int)(x+r*cosf(t)),yy=(int)(y+r*sinf(t));if(xx<0||yy<0||xx>=W||yy>=H)continue;size_t j=(size_t)yy*W+xx;float cj=cc[j];if(dep[j]>z)cj=min(cj,cc[i]*1.5f);float q=ss(r-1.f,r+1.f,cj);if(q<=0)continue;V c3=col[j];float lum=max(c3.x,max(c3.y,c3.z));if(lum>4)c3=c3*(4/lum);s+=c3*q;w+=q;}tmp[i]=s*(1/w);}
   swap(col,tmp);}
  // bloom
  {int bw=W/4,bh=H/4;vector<V>a(bw*bh),b(bw*bh),acc(bw*bh,V(0));
   #pragma omp parallel for
   for(int y=0;y<bh;y++)for(int x=0;x<bw;x++){V s(0);for(int j=0;j<4;j++)for(int k=0;k<4;k++){V q=col[(y*4+j)*W+x*4+k];float l=max(q.x,max(q.y,q.z));float f=max(0.f,l-.55f)/(l+.4f);q=q*f;if(l>12)q=q*(12/l);s+=q;}a[y*bw+x]=s*(1/16.f);}
   float sg[3]={3*SC,9*SC,26*SC},wt[3]={.5f,.32f,.26f};for(int L_=0;L_<3;L_++){int R=(int)(sg[L_]*2.4f)+1;vector<float>kr(R+1);float ks=0;for(int i=0;i<=R;i++){kr[i]=expf(-i*i/(2*sg[L_]*sg[L_]));ks+=i?2*kr[i]:kr[i];}for(auto&q:kr)q/=ks;int st=L_==2?2:1;if(st==2)for(auto&q:kr)q*=2;
    #pragma omp parallel for
    for(int y=0;y<bh;y++)for(int x=0;x<bw;x++){V s=a[y*bw+x]*kr[0];for(int i=st;i<=R;i+=st){s+=a[y*bw+min(bw-1,x+i)]*kr[i];s+=a[y*bw+max(0,x-i)]*kr[i];}b[y*bw+x]=s;}
    #pragma omp parallel for
    for(int y=0;y<bh;y++)for(int x=0;x<bw;x++){V s=b[y*bw+x]*kr[0];for(int i=st;i<=R;i+=st){s+=b[min(bh-1,y+i)*bw+x]*kr[i];s+=b[max(0,y-i)*bw+x]*kr[i];}acc[y*bw+x]+=s*wt[L_];}}
   #pragma omp parallel for
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){float fx=(x+.5f)/4-.5f,fy=(y+.5f)/4-.5f;int ix=(int)cl(floorf(fx),0,bw-2),iy=(int)cl(floorf(fy),0,bh-2);float tx=cl(fx-ix),ty=cl(fy-iy);col[y*W+x]+=mx(mx(acc[iy*bw+ix],acc[iy*bw+ix+1],tx),mx(acc[(iy+1)*bw+ix],acc[(iy+1)*bw+ix+1],tx),ty)*.75f;}}
  // tone + grade
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){V q=col[y*W+x]*expo;float dx=(x+.5f)/W-.5f,dy=(y+.5f)/H-.5f;float r2=dx*dx*1.5f+dy*dy*1.1f;q=q*cl(1-vig*r2*3.0f,.05f,1.f);
   if(redw>0)q=mx(q,q*V(1.5f,.45f,.35f),redw);
   auto tn=[](float a){a*=.78f;return cl((a*(2.51f*a+.03f))/(a*(2.43f*a+.59f)+.14f));};q=V(tn(q.x),tn(q.y),tn(q.z));float l=.3f*q.x+.59f*q.y+.11f*q.z;q=mx(V(l),q,sat);q=q+V(.004f,.006f,.016f)*(1-l)*fade;
   float gr=h3(x+fr*37,y+fr*91,fr)*grain;float*f=&q.x;for(int k=0;k<3;k++){float a=powf(cl(f[k]*fade),1/2.2f)+gr*(1-.5f*l)*fade;img[(y*W+x)*3+k]=(unsigned char)(cl(a)*255+.5f);}}
  fwrite(img.data(),1,img.size(),out);fflush(out);fr++;
  if(timing){double T4=omp_get_wtime();size_t tt=0;for(auto&i:S)tt+=G[i.m].nt;fprintf(stderr,"f%d tris %zu prep+shadow %.2f raster %.2f shade %.2f post %.2f total %.2f\n",fr,tt,T1-T0,T2-T1,T3-T2,T4-T3,T4-T0);}
 }
 return 0;}
