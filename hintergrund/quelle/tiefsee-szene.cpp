// Tiefsee-Landschaft mit leuchtenden Tieren, komplett aus Code.
// Aufruf: ./szene ausgabe.bin Breite Hoehe Feinheit(1|2)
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
static int W,H,S,BW,BH;static F FK;                    // FK: Brennweite in Pufferpixeln
struct G{F z=1e9f;V n,a,e;F ph=0;int run=0;F glanz=0,haut=0,eigen=0;};      // naechste feste Flaeche
struct A{F v[15];};                                    // Grund RGB, zwei Laeufe
static vector<G> gb;static vector<A> ac;
struct L{V p,c;F ph;int run;};static vector<L> li;      // Lichter der Tiere
static void leuchte(V p,V c,F st,F ph,int run){li.push_back({p,c*st,ph,run});}
static V welt(F px,F py,F z){return V((px-960)/1000*z,-(py-540)/1000*z,z);}
static void lauf(A&a,int run,V c,F ph){F w=lum(c);F*v=a.v+3+run*6;v[0]+=c.x;v[1]+=c.y;v[2]+=c.z;v[3]+=w*cosf(2*PI*ph);v[4]+=w*sinf(2*PI*ph);v[5]+=w;}

// ---------- Wasser ----------
static V sicht(F z){return ex(V(-.150f,-.054f,-.038f)*z);}
static V wasser(V d){F o=cl(d.y*1.05f+.42f);F q=expf(-powf((d.x+.10f)/.62f,2));return V(.0006f,.0026f,.0076f)+V(.0018f,.0190f,.0390f)*(o*o*(.35f+.65f*q))+V(.0010f,.0090f,.0165f)*(expf(-powf((d.y-.06f)/.16f,2))*(.3f+.7f*expf(-powf((d.x+.05f)/.42f,2))));}
static const V OBEN(.013f,.048f,.084f);
static V umgebung(V n){return OBEN*powf(cl(.5f+.5f*n.y),1.6f)+V(.002f,.007f,.014f);}

// ---------- Gelaende ----------
struct Turm{F x,z,r,h;};static const vector<Turm> tuerme={{-9.5f,17,2.1f,6.6f},{-5.6f,24,1.5f,5.6f},{8.8f,20,2.3f,7.4f},{4.4f,29,1.8f,5.4f},{13.5f,16,1.8f,5.2f},{-1.2f,36,3.0f,6.2f},{-14.5f,27,3.0f,9.5f},{15.5f,31,3.6f,11.f}};
static F smin(F a,F b,F k){F h=max(k-fabsf(a-b),0.f)/k;return min(a,b)-h*h*k*.25f;}
static F hoehe(F x,F z){F m=.5f*sinf(z*.33f);F s=fabsf(x-m);F h=-2.35f+.75f*(fbm(V(x*.33f,3,z*.33f),4)-.45f)+.02f*max(0.f,z-8);
 F r=ss(2.3f+.1f*z,4.8f+.16f*z,s);F v=(x<m?3.0f:2.3f)*(.55f+.75f*n3(V(x*.35f+4,9,z*.42f)));return h+r*v;}
static F gel(V p,int o){F d=(p.y-hoehe(p.x,p.z))*.62f;
 for(auto&t:tuerme){F q=(p.y+2.4f)/t.h;F r=t.r*(1.15f-.75f*cl(q,-.2f,1))+.35f*sinf(p.y*1.7f+t.x);F e=max(sqrtf((p.x-t.x)*(p.x-t.x)+(p.z-t.z)*(p.z-t.z))-r,(p.y+2.4f-t.h)*.8f);d=smin(d,e*.8f,1.2f);}
 {V q(p.x+3.7f,(p.y+2.5f)*.80f,(p.z-12.5f)+.35f*(p.x+3.7f));F a=sqrtf(q.x*q.x+q.y*q.y)-2.35f;d=smin(d,(sqrtf(a*a+q.z*q.z)-.52f-.16f*sinf(q.x*2.1f+1))*.8f,.8f);}   // Felsbogen
 if(d>1.1f)return d-.42f;
 F g=.62f*(grat(V(p.x*.80f,p.y*1.25f,p.z*.80f),o)-.42f)+.10f*(n3(V(p.x*1.1f,p.y*6.5f,p.z*1.1f))-.5f);return d-g*(.45f+.55f*ss(-2.3f,-1.2f,p.y));}
static V gnor(V p,F e,int o){return nrm(V(gel(p+V(e,0,0),o)-gel(p-V(e,0,0),o),gel(p+V(0,e,0),o)-gel(p-V(0,e,0),o),gel(p+V(0,0,e),o)-gel(p-V(0,0,e),o)));}
static F boden(F x,F z){F y=5;for(int i=0;i<200;i++){F d=gel(V(x,y,z),5);if(d<.004f)break;y-=max(d*.7f,.004f);if(y<-4)break;}return y;}
static void gelaende(){
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<BH;j++)for(int i=0;i<BW;i++){V d(((i+.5f)-BW*.5f)/FK,-((j+.5f)-BH*.5f)/FK,1);F l=len(d);d=d*(1/l);F t=2.2f;bool hit=false;
  for(int k=0;k<230&&t<46;k++){F x=gel(d*t,t<14?5:4);if(x<.0011f*t){hit=true;break;}t+=max(x*.72f,.0012f*t);}
  if(!hit)continue;V p=d*t;V n=gnor(p,.0016f*t+.002f,t<12?7:6);F ao=1;for(int k=1;k<5;k++){F h=.09f*k*k;ao-=cl((h*.75f-gel(p+n*h,4))/h)*.21f;}ao=cl(ao,.08f);
  G&g=gb[j*BW+i];g.z=d.z*t;g.n=n;F sed=ss(.55f,.88f,n.y+.35f*(n3(p*3)-.5f));F f=fbm(p*2.3f,4);
  V a=mi(V(.20f,.17f,.16f),V(.36f,.31f,.27f),f*1.2f);F k1=ss(.56f,.70f,fbm(p*1.9f+V(9,2,5),4));a=mi(a,V(.42f,.17f,.15f),k1*.75f);F k2=ss(.60f,.72f,fbm(p*2.6f+V(1,22,5),4));a=mi(a,V(.40f,.36f,.15f),k2*.6f);
  a=mi(a,V(.50f,.47f,.42f)*(.8f+.4f*n3(p*42)),sed*.85f);g.a=a*(.65f+.6f*n3(p*17))*ao;g.glanz=.03f;}}

// ---------- Dreiecksnetze aus Formeln ----------
struct Fr{V a;F al=1;V e;F ph=0;int run=0;F glanz=.1f,haut=.0f,eigen=0;};   // Farbe, Deckung, Leuchten, Stelle im Lauf
typedef function<V(F,F)> Form;typedef function<bool(F,F,V,V,Fr&)> Haut;
static bool klar=false;                                                 // false: fest, true: durchsichtig
static V beleuchte(V p,V n,V a,F haut,F glanz,F eigen,A*o){            // Umgebungslicht zurueck, Tierlicht direkt in die Laeufe
 V v=nrm(p*-1);V b=a*(umgebung(n)+V(.10f,.115f,.13f)*(eigen*(.35f+.65f*cl(dot(n,nrm(V(-.35f,.75f,-.6f)))))));
 F s=powf(cl(dot(n,nrm(v+nrm(V(-.2f,1,-.2f))))),40);b=b+OBEN*(s*glanz*3);
 if(o)for(auto&l:li){V d=l.p-p;F q=dot(d,d);if(q>30)continue;F r=sqrtf(q);d=d*(1/max(r,1e-5f));F w=dot(n,d);w=haut>0?cl((w+haut)/(1+haut)):cl(w);F at=expf(-.22f*r)/(q+.012f);F sp=glanz>0?powf(cl(dot(n,nrm(v+d))),50)*glanz*4:0;V c=l.c*((V(1,1,1)*sp+a*w)*at);if(lum(c)>1e-6f)lauf(*o,l.run,c,l.ph);}
 return b;}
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
    if(!klar){g.z=z;g.n=n;g.a=r.a;g.e=r.e;g.ph=r.ph;g.run=r.run;g.glanz=r.glanz;g.haut=r.haut;g.eigen=r.eigen;}
    else{A&o=ac[y*BW+x];F al=cl(r.al);for(int k=0;k<15;k++)o.v[k]*=1-al;A t{};V b=beleuchte(p,n,r.a,.6f,r.glanz,r.eigen,&t);V T=sicht(z);b=b*T+wasser(nrm(p))*(V(1,1,1)-T);o.v[0]+=b.x*al;o.v[1]+=b.y*al;o.v[2]+=b.z*al;
     for(int k=0;k<2;k++){F*v=t.v+3+k*6,*w=o.v+3+k*6;w[0]+=v[0]*T.x*al;w[1]+=v[1]*T.y*al;w[2]+=v[2]*T.z*al;for(int m=3;m<6;m++)w[m]+=v[m]*T.y*al;}
     if(lum(r.e)>0)lauf(o,r.run,r.e*T,r.ph);}}}}}
static vector<V> kurve(const vector<V>&c,int m){vector<V> o;int n=c.size();for(int i=0;i<n-1;i++){V a=i?c[i-1]:c[0]*2-c[1],b=c[i],e=c[i+1],f=i+2<n?c[i+2]:c[n-1]*2-c[n-2];for(int k=0;k<m;k++){F t=(F)k/m;o.push_back((b*2+(e-a)*t+(a*2-b*5+e*4-f)*(t*t)+(b*3-a-e*3+f)*(t*t*t))*.5f);}}o.push_back(c[n-1]);return o;}
struct Bahn{vector<V> p,t,n,b;Bahn(const vector<V>&q):p(q){int m=p.size();t.resize(m);n.resize(m);b.resize(m);V r(0.13f,.2f,-1);for(int i=0;i<m;i++){t[i]=nrm(p[min(i+1,m-1)]-p[max(i-1,0)]);r=nrm(r-t[i]*dot(r,t[i]));n[i]=r;b[i]=kreuz(t[i],r);}}
 void bei(F u,V&P,V&T,V&N,V&B)const{F f=cl(u)*(p.size()-1);int i=min((int)f,(int)p.size()-2);f-=i;P=mi(p[i],p[i+1],f);T=nrm(mi(t[i],t[i+1],f));N=nrm(mi(n[i],n[i+1],f));B=nrm(mi(b[i],b[i+1],f));}};
static void rohr(const vector<V>&q,function<F(F)> r,const Haut&h,int nv=10){Bahn b(q);netz(q.size()-1,nv,[&](F u,F v){V P,T,N,B;b.bei(u,P,T,N,B);F a=v*2*PI,R=r(u);return P+N*(cosf(a)*R)+B*(sinf(a)*R);},h);}
struct K{V o,x,y,z;F s;V w(V p)const{return o+(x*p.x+y*p.y+z*p.z)*s;}V r(V p)const{return x*p.x+y*p.y+z*p.z;}};   // Achsenkreuz eines Tieres
static K achs(V o,F s,F dreh,F neig,F roll){F a=cosf(dreh),b=sinf(dreh),c=cosf(neig),d=sinf(neig),e=cosf(roll),f=sinf(roll);V x(a*c,d,b*c),y(-a*d,c,-b*d),z(-b,0,a);return {o,x,y*e+z*f,z*e-y*f,s};}
static mt19937 zg(11);static F U(){return uniform_real_distribution<F>(0,1)(zg);}static F U(F a,F b){return a+(b-a)*U();}
static F fre(V p,V n,F e){return powf(1-fabsf(dot(n,nrm(p))),e);}

// ---------- Tiere ----------
static const V BLAU(.10f,.46f,1.f),CYAN(.10f,.86f,1.f),GRUEN(.16f,1.f,.52f),TUERK(.10f,.95f,.78f);
#include "tiefsee-tiere.h"
int main(int c,char**v){W=atoi(v[2]);H=atoi(v[3]);S=atoi(v[4]);BW=W*S;BH=H*S;FK=1000.f*W/1920*S;gb.resize((size_t)BW*BH);ac.resize((size_t)BW*BH);
 gelaende();fprintf(stderr,"Gelaende fertig\n");feste();fprintf(stderr,"%d Lichter\n",(int)li.size());
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<BH;j++)for(int i=0;i<BW;i++){G&g=gb[j*BW+i];A&o=ac[j*BW+i];V d(((i+.5f)-BW*.5f)/FK,-((j+.5f)-BH*.5f)/FK,1);if(g.z>1e8f){V w=wasser(nrm(d));o.v[0]=w.x;o.v[1]=w.y;o.v[2]=w.z;continue;}
  V p=d*g.z;A t{};V b=beleuchte(p,g.n,g.a,g.haut,g.glanz,g.eigen,&t);V T=sicht(g.z);if(lum(g.e)>0)lauf(t,g.run,g.e,g.ph);b=b*T+wasser(nrm(d))*(V(1,1,1)-T);o.v[0]=b.x;o.v[1]=b.y;o.v[2]=b.z;for(int k=0;k<2;k++){F*q=t.v+3+k*6,*w=o.v+3+k*6;w[0]=q[0]*T.x;w[1]=q[1]*T.y;w[2]=q[2]*T.z;for(int m=3;m<6;m++)w[m]=q[m]*T.y;}}
 fprintf(stderr,"Licht fertig\n");klar=true;klare();
 vector<A> out(W*H);
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){A&o=out[j*W+i];F z=0;for(int a=0;a<S;a++)for(int b=0;b<S;b++){int q=(j*S+a)*BW+i*S+b;for(int k=0;k<15;k++)o.v[k]+=ac[q].v[k]/(S*S);z+=min(gb[q].z,60.f)/(S*S);}
  V d=nrm(V((i+.5f-W*.5f)/(FK/S),-(j+.5f-H*.5f)/(FK/S),1));F D=z/d.z;                  // Lichthof im Wasser
  for(auto&l:li){F t0=dot(l.p,d);V q=l.p-d*t0;F h=sqrtf(dot(q,q)+.0009f);if(h>3)continue;F s=(atanf((D-t0)/h)+atanf(t0/h))/h;s*=expf(-h*1.5f)*.0085f;V T=sicht(l.p.z);lauf(o,l.run,l.c*T*s,l.ph);}}
 FILE*f=fopen(v[1],"wb");fwrite(out.data(),sizeof(A),out.size(),f);fclose(f);}
