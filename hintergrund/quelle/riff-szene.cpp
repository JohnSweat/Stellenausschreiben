// Seichtes Riff, komplett aus Code: bei Tag mit Sonne, bei Nacht mit Mondlicht und leuchtenden Korallen.
// Aufruf: ./szene ausgabe.bin Breite Hoehe Feinheit(1|2) tag|nacht
// Ausgabe je Pixel 15 Werte: Grundbild RGB, dann je Lichtlauf (A, B): RGB, Summe cos, Summe sin, Gewicht
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <random>
#include <functional>
#include <algorithm>
using namespace std;typedef float F;
struct V{F x,y,z;V(F a=0,F b=0,F c=0):x(a),y(b),z(c){}V operator+(V o)const{return V(x+o.x,y+o.y,z+o.z);}V operator-(V o)const{return V(x-o.x,y-o.y,z-o.z);}V operator*(F s)const{return V(x*s,y*s,z*s);}V operator*(V o)const{return V(x*o.x,y*o.y,z*o.z);}};
static F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static V kreuz(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static F len(V a){return sqrtf(dot(a,a));}static V nrm(V a){return a*(1/max(len(a),1e-9f));}static F cl(F x,F a=0,F b=1){return min(max(x,a),b);}
static F ss(F a,F b,F x){F t=cl((x-a)/(b-a));return t*t*(3-2*t);}static F mi(F a,F b,F t){return a+(b-a)*t;}static V mi(V a,V b,F t){return a+(b-a)*t;}
static V ex(V a){return V(expf(a.x),expf(a.y),expf(a.z));}static F lum(V a){return .25f*a.x+.45f*a.y+.30f*a.z;}
const F PI=3.14159265f;
static F h3(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffffff)/16777215.f;}
static F n3(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);F a=p.x-X,b=p.y-Y,c=p.z-Z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 return mi(mi(mi(h3(X,Y,Z),h3(X+1,Y,Z),a),mi(h3(X,Y+1,Z),h3(X+1,Y+1,Z),a),b),mi(mi(h3(X,Y,Z+1),h3(X+1,Y,Z+1),a),mi(h3(X,Y+1,Z+1),h3(X+1,Y+1,Z+1),a),b),c);}
static F fbm(V p,int o){F s=0,a=.5f;for(int i=0;i<o;i++){s+=a*n3(p);p=V(p.x*1.72f+p.z*1.1f+7,p.y*2.03f+3,p.z*1.72f-p.x*1.1f+1);a*=.5f;}return s;}
static F grat(V p,int o){F s=0,a=.5f;for(int i=0;i<o;i++){F q=1-fabsf(2*n3(p)-1);s+=a*q*q;p=V(p.x*1.72f+p.z*1.1f+7,p.y*2.03f+3,p.z*1.72f-p.x*1.1f+1);a*=.5f;}return s;}

// ---------- Puffer ----------
static int W,H,S,BW,BH;static F FK;static bool NACHT=false;
struct G{F z=1e9f;V n,a,e;F ph=0,glanz=0,haut=0,ao=1;};    // naechste feste Flaeche
struct A{F v[15];};                                    // Grund RGB, zwei Laeufe
static vector<G> gb;static vector<A> ac;
struct L{V p,c;F ph;};static vector<L> li;              // Lichter der Nacht (Lauf B)
static void leuchte(V p,V c,F st,F ph){if(NACHT)li.push_back({p,c*st,ph});}
static V welt(F px,F py,F z){return V((px-960)/1000*z,-(py-540)/1000*z,z);}
static void lauf(A&a,int run,V c,F x,F y){F w=lum(c);F*v=a.v+3+run*6;v[0]+=c.x;v[1]+=c.y;v[2]+=c.z;v[3]+=w*x;v[4]+=w*y;v[5]+=w;}
struct Takt{F mi=9,ma=-9,x=0,y=0,s=0;static const int N=12;                // Helligkeit ueber einen Umlauf -> Grundwert, Hub, Stelle im Lauf
 void add(int k,F i){mi=min(mi,i);ma=max(ma,i);s+=i;x+=i*cosf(2*PI*k/N);y+=i*sinf(2*PI*k/N);}
 F hub()const{return ma-mi;}void fertig(){F g=max(s-N*mi,1e-5f);x/=g;y/=g;F l=sqrtf(x*x+y*y);F f=l>1e-5f?min(1.f,l*1.35f)/l:0;x*=f;y*=f;}};

// ---------- Wasser und Sonne ----------
static const F YS=3.1f;                                 // Hoehe der Wasseroberflaeche
static const V SO=nrm(V(-.42f,1,-.50f));                // Richtung zur Sonne
static V SF,HI,BO;                                      // Sonne, Himmelslicht von oben, Licht vom Sand
static void stimmung(){if(NACHT){SF=V(.050f,.125f,.230f);HI=V(.012f,.040f,.085f);BO=V(.003f,.010f,.020f);}else{SF=V(1.45f,1.28f,.98f);HI=V(.10f,.25f,.33f);BO=V(.09f,.11f,.09f);}}
static V sicht(F z){return ex(V(-.150f,-.045f,-.034f)*max(z-1.5f,0.f));}
static V wasser(V d){F o=cl(d.y*1.5f+.35f);F q=expf(-powf((d.x+.18f)/.75f,2));V t=mi(V(.006f,.115f,.235f),V(.045f,.370f,.500f),o*(.45f+.55f*q));return NACHT?V(.0015f,.010f,.026f)+t*V(.030f,.050f,.095f):t;}
static F kaus(F x,F z,F T){F wx=x+.35f*sinf(z*1.1f+2*PI*T)*.3f,wz=z+.35f*sinf(x*1.3f+1-2*PI*T)*.3f;wx*=1.65f;wz*=1.65f;int X=floorf(wx),Z=floorf(wz);F a=9,b=9;
 for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){F r=h3(X+i,Z+j,5),p=h3(X+i,Z+j,9);F w=2*PI*(T+r);F dx=X+i+.5f+.30f*(p-.5f)+.36f*cosf(w)-wx,dz=Z+j+.5f+.30f*(r-.5f)+.36f*sinf(w)*(p>.5f?1:-1)-wz;F d=sqrtf(dx*dx+dz*dz);if(d<a){b=a;a=d;}else if(d<b)b=d;}
 F e=b-a;return expf(-e*11)+.30f*expf(-e*3.2f);}

// ---------- Gelaende ----------
struct Turm{F x,z,r,h;};static const vector<Turm> tuerme={{-5.2f,13.5f,1.5f,2.6f},{5.4f,14,1.9f,3.3f},{1.7f,17,1.3f,1.7f},{-9.5f,18,2.4f,4.0f},{9.8f,20,2.6f,4.3f},{-1.8f,23,2.1f,2.6f}};
static F smin(F a,F b,F k){F h=max(k-fabsf(a-b),0.f)/k;return min(a,b)-h*h*k*.25f;}
static F riffig(F x,F z){F m=.35f+.9f*sinf(z*.24f+.4f);F s=x-m;return ss(1.25f+.10f*z,2.8f+.20f*z,s>0?s*.98f:-s*.92f);}   // 0 Sand, 1 Riff
static F hoehe(F x,F z){F r=riffig(x,z);F h=-2.12f+.16f*sinf(x*.5f+z*.3f)+.10f*sinf(z*.9f);F v=(x<0?1.75f:1.55f)*(.45f+.95f*n3(V(x*.42f+4,9,z*.50f)));return h+r*v*(.42f+.58f*ss(3.0f,6.2f,z));}
static F gel(V p,int o){F r=riffig(p.x,p.z);F d=(p.y-hoehe(p.x,p.z))*.66f;
 for(auto&t:tuerme){F q=(p.y+2.3f)/t.h;F R=t.r*(1.1f-.45f*cl(q)*cl(q));F e=sqrtf((p.x-t.x)*(p.x-t.x)+(p.z-t.z)*(p.z-t.z))-R;e=max(e,(p.y+2.3f-t.h)*.8f);if(e<1.2f)r=max(r,1-ss(0,1.2f,e));d=smin(d,e*.8f,.9f);}
 if(d>1.0f)return d-.40f;
 F g=.40f*(grat(V(p.x*1.1f,p.y*1.3f,p.z*1.1f),o)-.42f)*r;
 if(r<.9f){F w=p.x*.35f+p.z*1.0f+.35f*sinf(p.x*1.7f+p.z*.4f)+.25f*n3(V(p.x*1.3f,0,p.z*1.3f));g+=(1-r)*.018f*sinf(w*15)*(1-ss(7,13,p.z));}
 return d-g;}
static V gnor(V p,F e,int o){return nrm(V(gel(p+V(e,0,0),o)-gel(p-V(e,0,0),o),gel(p+V(0,e,0),o)-gel(p-V(0,e,0),o),gel(p+V(0,0,e),o)-gel(p-V(0,0,e),o)));}
static F boden(F x,F z){F y=4;for(int i=0;i<260;i++){F d=gel(V(x,y,z),5);if(d<.003f)break;y-=max(d*.8f,.003f);if(y<-4)break;}return y;}
static void gelaende(){
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<BH;j++)for(int i=0;i<BW;i++){V d(((i+.5f)-BW*.5f)/FK,-((j+.5f)-BH*.5f)/FK,1);F l=len(d);d=d*(1/l);F t=2.0f;bool hit=false;
  for(int k=0;k<200&&t<38;k++){F x=gel(d*t,t<12?5:4);if(x<.0011f*t){hit=true;break;}t+=max(x*.78f,.0012f*t);if(d.y>0&&d.y*t>YS)break;}
  if(!hit)continue;V p=d*t;V n=gnor(p,.0016f*t+.002f,t<12?7:6);F ao=1;for(int k=1;k<5;k++){F h=.08f*k*k;ao-=cl((h*.75f-gel(p+n*h,4))/h)*.21f;}
  G&g=gb[j*BW+i];g.z=d.z*t;g.n=n;g.ao=cl(ao,.12f);F r=riffig(p.x,p.z);for(auto&T:tuerme)r=max(r,1-ss(T.r*.9f,T.r*1.25f,hypotf(p.x-T.x,p.z-T.z)));
  F fels=ss(.25f,.6f,r+.45f*(fbm(p*1.6f,3)-.5f));F f=fbm(p*2.6f,4);V sand=V(.74f,.64f,.46f)*(.80f+.22f*n3(p*34)+.12f*n3(p*7));
  V a=mi(V(.20f,.15f,.14f),V(.38f,.31f,.25f),f*1.2f);                          // Kalk mit Krusten aus Algen und Schwaemmen
  a=mi(a,V(.56f,.14f,.30f),ss(.54f,.66f,fbm(p*2.1f+V(9,2,5),4))*.75f);a=mi(a,V(.30f,.38f,.16f),ss(.54f,.68f,fbm(p*2.9f+V(1,22,5),4))*.65f);a=mi(a,V(.66f,.32f,.07f),ss(.60f,.70f,fbm(p*3.3f+V(31,2,5),4))*.6f);a=mi(a,V(.30f,.15f,.52f),ss(.61f,.70f,fbm(p*2.4f+V(3,52,15),4))*.6f);
  g.a=mi(sand,a*(.6f+.7f*n3(p*19)),fels);g.glanz=.02f;g.e=V(.10f,.55f,.65f)*(fels*.05f*ss(.62f,.75f,fbm(p*4+V(7,7,7),3)));g.ph=p.x*.2f+p.z*.13f;}}

// ---------- Schatten: Hoehe des obersten Hindernisses, entlang der Sonne auf y=0 geschoben ----------
static const int SN=3072;static const F SX=-13,SZ=1,SG=24;static vector<F> sk;
static void skp(V p,F&a,F&b){a=(p.x-p.y*SO.x/SO.y-SX)/SG*SN;b=(p.z-p.y*SO.z/SO.y-SZ)/SG*SN;}
static F schatten(V p,V n){V q=p+n*.012f;F a,b;skp(q,a,b);F s=0;int c=0;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){int x=(int)a+i,y=(int)b+j;if(x<0||y<0||x>=SN||y>=SN)continue;F h=sk[y*SN+x]-q.y;s+=h>.020f?1-ss(1.2f,3.2f,h)*.6f:0;c++;}F r=c?1-s/c:1;
 F t=.05f;F k=1;for(int i=0;i<14&&r>0;i++){F d=gel(q+SO*t,3);k=min(k,.5f+d*7/t*.5f);if(k<=0)break;t+=cl(d,.05f,.4f);if(q.y+SO.y*t>1.6f)break;}return r*ss(0,1,k);}

// ---------- Dreiecksnetze aus Formeln ----------
struct Fr{V a,e;F ph=0,glanz=.1f,haut=.0f,ao=1;};         // Farbe, Leuchten bei Nacht, Stelle im Lauf
typedef function<V(F,F)> Form;typedef function<bool(F,F,V,V,Fr&)> Haut;
static void netz(int nu,int nv,const Form&f,const Haut&h){
 int NU=nu+1,NV=nv+1;vector<V> P(NU*NV),N(NU*NV);
 #pragma omp parallel for
 for(int i=0;i<NU;i++)for(int j=0;j<NV;j++){F u=(F)i/nu,v=(F)j/nv,e=1e-3f;P[i*NV+j]=f(u,v);F u0=max(u-e,0.f),u1=min(u+e,1.f);V a=f(u1,v)-f(u0,v),b=f(u,v+e)-f(u,v-e);N[i*NV+j]=nrm(kreuz(a,b));}
 F y0=1e9,y1=-1e9;vector<F> sx(NU*NV),sy(NU*NV);for(int k=0;k<NU*NV;k++){F z=max(P[k].z,.2f);sx[k]=P[k].x/z*FK+BW*.5f;sy[k]=-P[k].y/z*FK+BH*.5f;y0=min(y0,sy[k]);y1=max(y1,sy[k]);}
 int a0=max(0,(int)y0),a1=min(BH-1,(int)y1+1);if(a1<a0)return;const int BD=24;
 #pragma omp parallel for schedule(dynamic,1)
 for(int bd=0;bd<=(a1-a0)/BD;bd++){int b0=a0+bd*BD,b1=min(a1,b0+BD-1);
  for(int i=0;i<nu;i++)for(int j=0;j<nv;j++)for(int q=0;q<2;q++){int k0=i*NV+j,k1=q?k0+NV+1:k0+NV,k2=q?k0+1:k0+NV+1;
   F Y0=min(sy[k0],min(sy[k1],sy[k2])),Y1=max(sy[k0],max(sy[k1],sy[k2]));if(Y1<b0||Y0>b1+1)continue;F X0=min(sx[k0],min(sx[k1],sx[k2])),X1=max(sx[k0],max(sx[k1],sx[k2]));if(X1<0||X0>BW)continue;
   if(P[k0].z<.5f)continue;F ar=(sx[k1]-sx[k0])*(sy[k2]-sy[k0])-(sx[k2]-sx[k0])*(sy[k1]-sy[k0]);if(fabsf(ar)<1e-7f)continue;F ia=1/ar;
   for(int y=max(b0,(int)ceilf(Y0-.5f));y<=min(b1,(int)floorf(Y1-.5f));y++)for(int x=max(0,(int)ceilf(X0-.5f));x<=min(BW-1,(int)floorf(X1-.5f));x++){F px=x+.5f,py=y+.5f;
    F w1=((px-sx[k0])*(sy[k2]-sy[k0])-(sx[k2]-sx[k0])*(py-sy[k0]))*ia,w2=((sx[k1]-sx[k0])*(py-sy[k0])-(px-sx[k0])*(sy[k1]-sy[k0]))*ia,w0=1-w1-w2;if(w0<0||w1<0||w2<0||(w0==0&&ar<0)||(w1==0&&ar<0)||(w2==0&&ar<0))continue;
    F z0=w0/P[k0].z,z1=w1/P[k1].z,z2=w2/P[k2].z,z=1/(z0+z1+z2);G&g=gb[y*BW+x];if(z>=g.z)continue;z0*=z;z1*=z;z2*=z;
    F u=(i+(z1+(q?0:z2))+(q?z1*0:0))/nu,v;if(q){u=(i+z1)/nu;v=(j+z1+z2)/nv;}else{u=(i+z1+z2)/nu;v=(j+z2)/nv;}
    V p=P[k0]*z0+P[k1]*z1+P[k2]*z2,n=nrm(N[k0]*z0+N[k1]*z1+N[k2]*z2);if(dot(n,p)>0)n=n*-1;Fr r;if(!h(u,v,p,n,r))continue;
    g.z=z;g.n=n;g.a=r.a;g.e=r.e;g.ph=r.ph;g.glanz=r.glanz;g.haut=r.haut;g.ao=r.ao;}}}
 for(int i=0;i<nu;i++)for(int j=0;j<nv;j++)for(int q=0;q<2;q++){int k[3]={i*NV+j,q?i*NV+j+NV+1:i*NV+j+NV,q?i*NV+j+1:i*NV+j+NV+1};F a[3],b[3];for(int m=0;m<3;m++)skp(P[k[m]],a[m],b[m]);
  F ar=(a[1]-a[0])*(b[2]-b[0])-(a[2]-a[0])*(b[1]-b[0]);int x0=max(0,(int)min(a[0],min(a[1],a[2]))),x1=min(SN-1,(int)max(a[0],max(a[1],a[2]))),y0=max(0,(int)min(b[0],min(b[1],b[2]))),y1=min(SN-1,(int)max(b[0],max(b[1],b[2])));F h=(P[k[0]].y+P[k[1]].y+P[k[2]].y)/3;
  if(x1-x0>400||y1-y0>400)continue;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){if(x1-x0>1&&y1-y0>1){F px=x+.5f,py=y+.5f;F w1=((px-a[0])*(b[2]-b[0])-(a[2]-a[0])*(py-b[0]))/ar,w2=((a[1]-a[0])*(py-b[0])-(px-a[0])*(b[1]-b[0]))/ar;if(w1<-.05f||w2<-.05f||w1+w2>1.05f)continue;}sk[y*SN+x]=max(sk[y*SN+x],h);}}}
static vector<V> kurve(const vector<V>&c,int m){vector<V> o;int n=c.size();for(int i=0;i<n-1;i++){V a=i?c[i-1]:c[0]*2-c[1],b=c[i],e=c[i+1],f=i+2<n?c[i+2]:c[n-1]*2-c[n-2];for(int k=0;k<m;k++){F t=(F)k/m;o.push_back((b*2+(e-a)*t+(a*2-b*5+e*4-f)*(t*t)+(b*3-a-e*3+f)*(t*t*t))*.5f);}}o.push_back(c[n-1]);return o;}
struct Bahn{vector<V> p,t,n,b;Bahn(const vector<V>&q):p(q){int m=p.size();t.resize(m);n.resize(m);b.resize(m);V r(0.13f,.2f,-1);for(int i=0;i<m;i++){t[i]=nrm(p[min(i+1,m-1)]-p[max(i-1,0)]);r=nrm(r-t[i]*dot(r,t[i]));n[i]=r;b[i]=kreuz(t[i],r);}}
 void bei(F u,V&P,V&T,V&N,V&B)const{F f=cl(u)*(p.size()-1);int i=min((int)f,(int)p.size()-2);f-=i;P=mi(p[i],p[i+1],f);T=nrm(mi(t[i],t[i+1],f));N=nrm(mi(n[i],n[i+1],f));B=nrm(mi(b[i],b[i+1],f));}};
static void rohr(const vector<V>&q,function<F(F)> r,const Haut&h,int nv=10){Bahn b(q);netz(q.size()-1,nv,[&](F u,F v){V P,T,N,B;b.bei(u,P,T,N,B);F a=v*2*PI,R=r(u);return P+N*(cosf(a)*R)+B*(sinf(a)*R);},h);}
struct K{V o,x,y,z;F s;V w(V p)const{return o+(x*p.x+y*p.y+z*p.z)*s;}V r(V p)const{return x*p.x+y*p.y+z*p.z;}};   // Achsenkreuz eines Tieres
static K achs(V o,F s,F dreh,F neig,F roll){F a=cosf(dreh),b=sinf(dreh),c=cosf(neig),d=sinf(neig),e=cosf(roll),f=sinf(roll);V x(a*c,d,b*c),y(-a*d,c,-b*d),z(-b,0,a);return {o,x,y*e+z*f,z*e-y*f,s};}
static mt19937 zg(11);static F U(){return uniform_real_distribution<F>(0,1)(zg);}static F U(F a,F b){return a+(b-a)*U();}
// Koerper aus Querschnitten entlang der x-Achse
struct Q5{F x,y,h,b,k;};                               // Lage, Hoehe, halbe Hoehe, halbe Breite, Kippung
static Q5 quer(const vector<Q5>&q,F u){F f=cl(u)*(q.size()-1);int i=min((int)f,(int)q.size()-2);f-=i;auto g=[&](F Q5::*m){F a=i?q[i-1].*m:2*q[0].*m-q[1].*m,b=q[i].*m,c=q[i+1].*m,d=i+2<(int)q.size()?q[i+2].*m:2*q[i+1].*m-q[i].*m;return .5f*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f*f*f);};return {g(&Q5::x),g(&Q5::y),max(g(&Q5::h),.001f),max(g(&Q5::b),.001f),g(&Q5::k)};}
static V ring(const Q5&q,F a){F y=cosf(a)*q.h,z=sinf(a)*q.b;return V(q.x-y*sinf(q.k),q.y+y*cosf(q.k),z);}

#include "riff-tiere.h"
// ---------- Licht ----------
static void wellen(F x,F z,F T,F&gx,F&gz){gx=gz=0;for(int i=0;i<11;i++){F w=h3(i,3,1)*2*PI,k=1.7f*powf(1.36f,i),a=.50f/powf(1.16f,i);F c=cosf((x*cosf(w)+z*sinf(w))*k+2*PI*(T*(1+i/4)+h3(i,5,2)))*a;gx+=c*cosf(w);gz+=c*sinf(w);}}
static void licht(int i,int j){G&g=gb[j*BW+i];A&o=ac[j*BW+i];V d(((i+.5f)-BW*.5f)/FK,-((j+.5f)-BH*.5f)/FK,1);V dn=nrm(d),w=wasser(dn);
 if(g.z>1e8f){V b=w;if(dn.y>.02f){F t=YS/dn.y;V p=dn*t;V T=sicht(p.z);Takt k;for(int m=0;m<Takt::N;m++){F gx,gz;wellen(p.x,p.z,(F)m/Takt::N,gx,gz);F s=gz*.75f+gx*.35f;k.add(m,ss(.55f,1.7f,s)+.13f*ss(-.9f,1.f,s));}k.fertig();   // Wasseroberflaeche von unten
   V c=NACHT?V(.10f,.22f,.36f):V(1.05f,1.35f,1.30f);b=b+c*T*(k.mi+.25f*k.hub());lauf(o,1,c*T*(k.hub()*.95f),k.x,k.y);}
  o.v[0]=b.x;o.v[1]=b.y;o.v[2]=b.z;return;}
 V p=d*g.z,T=sicht(g.z),v=dn*-1;F nl=dot(g.n,SO);nl=g.haut>0?cl((nl+g.haut)/(1+g.haut)):cl(nl);F sch=nl>0?schatten(p,g.n):0;F tief=expf(-.10f*(YS-p.y));V so=SF*(nl*sch*tief);
 V b=g.a*(so*.62f+(HI*(.35f+.65f*cl(.5f+.5f*g.n.y))+BO*cl(.5f-.5f*g.n.y))*g.ao);F sp=powf(cl(dot(g.n,nrm(v+SO))),42)*g.glanz*sch;b=b+SF*(sp*1.4f);
 if(nl*sch>.01f&&g.z<24){F x=p.x-p.y*SO.x/SO.y,z=p.z-p.y*SO.z/SO.y;Takt k;for(int m=0;m<Takt::N;m++)k.add(m,kaus(x,z,(F)m/Takt::N));k.fertig();F st=1-ss(9,23,g.z);b=b+g.a*so*(k.mi*st);lauf(o,0,(g.a+V(1,1,1)*(g.glanz*.25f))*so*T*(2.1f*k.hub()*st),k.x,k.y);}
 if(NACHT){for(auto&l:li){V q=l.p-p;F r2=dot(q,q);if(r2>9)continue;F r=sqrtf(r2);F c=cl((dot(g.n,q)/max(r,1e-4f)+g.haut)/(1+g.haut));V e=l.c*g.a*(c*expf(-.4f*r)/(r2+.015f));if(lum(e)>1e-6f)lauf(o,1,e*T,cosf(2*PI*l.ph),sinf(2*PI*l.ph));}
  if(lum(g.e)>0)lauf(o,1,g.e*T,cosf(2*PI*g.ph),sinf(2*PI*g.ph));}
 b=b*T+w*(V(1,1,1)-T);o.v[0]=b.x;o.v[1]=b.y;o.v[2]=b.z;}
int main(int c,char**v){W=atoi(v[2]);H=atoi(v[3]);S=atoi(v[4]);NACHT=v[5][0]=='n';BW=W*S;BH=H*S;FK=1000.f*W/1920*S;gb.resize((size_t)BW*BH);ac.resize((size_t)BW*BH);sk.assign(SN*SN,-9);stimmung();
 gelaende();fprintf(stderr,"Gelaende fertig\n");aufstellung();fprintf(stderr,"Riff besiedelt, %d Lichter\n",(int)li.size());
 #pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<BH;j++)for(int i=0;i<BW;i++)licht(i,j);
 vector<A> out(W*H);
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){A&o=out[j*W+i];F z=0;for(int a=0;a<S;a++)for(int b=0;b<S;b++){int q=(j*S+a)*BW+i*S+b;for(int k=0;k<15;k++)o.v[k]+=ac[q].v[k]/(S*S);z+=min(gb[q].z,30.f)/(S*S);}
  F X=(i+.5f)*1920/W,Y=(j+.5f)*1920/W;F an=atan2f(X-520,Y+760)*180/PI,ti=hypotf(X-520,Y+760);F s=0;for(int k=0;k<3;k++)s+=ss(.52f,.92f,n3(V(an*(.55f+.5f*k)+k*20,k*7,1)))*(k?.5f:1);      // Lichtbahnen
  s*=(1-expf(-z*.10f))*expf(-max(ti-760,0.f)/720)*(NACHT?.05f:.20f);F ph=an*.13f+.3f*sinf(an*.6f);lauf(o,1,V(.55f,.95f,1.f)*s,cosf(2*PI*ph),sinf(2*PI*ph));
  if(NACHT){V d=nrm(V((i+.5f-W*.5f)/(FK/S),-(j+.5f-H*.5f)/(FK/S),1));F D=z/d.z;for(auto&l:li){F t0=dot(l.p,d);V q=l.p-d*t0;F h=sqrtf(dot(q,q)+.0012f);if(h>1.6f)continue;F g=(atanf((D-t0)/h)+atanf(t0/h))/h*expf(-h*2.f)*.0045f;lauf(o,1,l.c*sicht(l.p.z)*g,cosf(2*PI*l.ph),sinf(2*PI*l.ph));}}}
 FILE*f=fopen(v[1],"wb");fwrite(out.data(),sizeof(A),out.size(),f);fclose(f);}
