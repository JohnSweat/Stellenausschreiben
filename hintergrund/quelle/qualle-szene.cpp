// Rippenqualle im Meer, komplett aus Code. Aufruf: ./qualle ausgabe.bin Breite Hoehe Proben
// Ausgabe je Pixel 13 Werte: Licht RGB (dunkles Wasser), Deckung, Lichtlauf 1 (a cos, a sin, a), Lichtlauf 2 (dito), Rippen-Grundglanz, Saum, Dichte
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <random>
#include <algorithm>
using namespace std;typedef float F;const F PI=3.14159265f;
struct V{F x,y,z;V(F a=0,F b=0,F c=0):x(a),y(b),z(c){}};
static V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}static V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}static V operator*(V a,F s){return V(a.x*s,a.y*s,a.z*s);}
static F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static V nrm(V a){return a*(1/sqrtf(dot(a,a)+1e-12f));}
static F cl(F x,F a=0,F b=1){return min(max(x,a),b);}static F ss(F a,F b,F x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static F h3(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*1440662683u;n=(n^(n>>13))*1274126177u;n^=n>>16;return (n&0xffffff)/16777216.f;}
static F n3(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);F a=p.x-X,b=p.y-Y,c=p.z-Z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);auto m=[](F a,F b,F t){return a+(b-a)*t;};
 return m(m(m(h3(X,Y,Z),h3(X+1,Y,Z),a),m(h3(X,Y+1,Z),h3(X+1,Y+1,Z),a),b),m(m(h3(X,Y,Z+1),h3(X+1,Y,Z+1),a),m(h3(X,Y+1,Z+1),h3(X+1,Y+1,Z+1),a),b),c);}
static F fbm(V p,int o){F s=0,a=.5;for(int i=0;i<o;i++){s+=a*n3(p);p=V(p.x*2.03f+7,p.y*2.03f+3,p.z*2.03f+1);a*=.5f;}return s;}
const int K=13;struct P{F v[K];};
struct Q{F cx,cy,s;F tilt,roll,lean;F blur,fern;int seed;};       // Mitte in Pixeln (1920er Raster), Halblaenge
// Koerperform: Radius in Hoehe y (-1 Mund, 1 Scheitel) und Winkel
static F prof(F y){F t=cl(1-powf(fabsf(y),y>0?2.3f:2.9f),0,1);return .600f*powf(t,.52f)*(1-.10f*y)*(1+.03f*sinf(y*5));}
static F rad(F y,F th){F c=cosf(8*th);return prof(y)*(1+(.034f+.030f*ss(-.2f,-.95f,y))*c*ss(1,.8f,fabsf(y))+.05f*ss(-.55f,-.98f,y)*cosf(2*th));}
static F sdf(V p){F r=sqrtf(p.x*p.x+p.z*p.z);if(fabsf(p.y)>=.999f)return max(r-.62f,fabsf(p.y)-.99f)*.7f+.004f;return (r-rad(p.y,atan2f(p.z,p.x)))*(.62f-.34f*ss(.75f,1,fabsf(p.y)));}
static V nor(V p){F e=.002f;return nrm(V(sdf(p+V(e,0,0))-sdf(p-V(e,0,0)),sdf(p+V(0,e,0))-sdf(p-V(0,e,0)),sdf(p+V(0,0,e))-sdf(p-V(0,0,e))));}
static void lauf(P&o,int i,F a,F ph){o.v[i]+=a*cosf(2*PI*ph);o.v[i+1]+=a*sinf(2*PI*ph);o.v[i+2]+=a;}
static void rippe(V p,V n,V d,F st,P&o){F y=p.y;F th=atan2f(p.z,p.x)*8/(2*PI);F k=roundf(th);F dl=(th-k)*2*PI/8*max(prof(y),.02f);int row=((int)k+8)%8;
 F hw=.034f*powf(cl((.93f-y)/.35f),.6f)*powf(cl((y+.80f)/.5f),.6f)+1e-5f;F q=fabsf(dl)/hw;if(q>1.5f||y>.93f||y<-.80f)return;
 F s=y*1.18f+.05f*sinf(y*3);F u=s*46+.42f*q*q;u-=floorf(u);F pl=.30f+.70f*powf(sinf(PI*u),1.6f);F e=ss(1.12f,.80f,q);F nv=fabsf(dot(n,d));
 F a=e*pl*(.62f+.5f*nv)*st;lauf(o,4,a,-s*1.55f+row*.17f+.10f*(dl/hw)+.28f*(1-nv));o.v[10]+=e*(.25f+.75f*pl)*st;}
static void quallePix(const Q&q,F px,F py,P&o){
 // lokale Achsen
 F ct=cosf(q.tilt),sT=sinf(q.tilt),cl_=cosf(q.lean),sl=sinf(q.lean),cr=cosf(q.roll),sr=sinf(q.roll);
 auto loc=[&](V w){V a(ct*w.x+sT*w.y,-sT*w.x+ct*w.y,w.z);V b(a.x,cl_*a.y+sl*a.z,-sl*a.y+cl_*a.z);return V(cr*b.x+sr*b.z,b.y,-sr*b.x+cr*b.z);};
 F ux=(px-q.cx)/q.s,uy=-(py-q.cy)/q.s;if(ux*ux+uy*uy>1.25f)return;V d=loc(V(0,0,1)),ro=loc(V(ux,uy,-1.6f));V Ld=loc(nrm(V(-.55f,.80f,.25f))),Lh=loc(nrm(nrm(V(-.55f,.72f,-.55f))-V(0,0,1)));
 F t=0;bool hit=false;F mind=1;for(int i=0;i<260&&t<3.2f;i++){F x=sdf(ro+d*t);mind=min(mind,x);if(x<.0006f){hit=true;break;}t+=max(x,.0006f);}
 if(!hit)return;
 V p=ro+d*t,n=nor(p);F t1=t+.02f;for(int i=0;i<160&&t1<3.4f;i++){F x=-sdf(ro+d*t1);if(x<.0004f&&t1>t+.03f)break;t1+=max(x,.004f);}V p2=ro+d*t1,n2=nor(p2);F th=t1-t;
 F nv=fabsf(dot(n,d)),nv2=fabsf(dot(n2,d));F fr=powf(1-nv,3.6f),fr2=powf(1-nv2,4.2f);F lt=.5f+.5f*dot(n,Ld),lt2=.5f+.5f*dot(n2*-1,Ld);
 F saum=fr*(.25f+.95f*lt*lt)+.35f*fr2*(.3f+.7f*(1-lt2));o.v[11]+=saum;
 F sp=powf(max(0.f,dot(n,Lh)),150)*1.1f+powf(max(0.f,dot(n,Lh)),26)*.12f;F wob=.7f+.6f*fbm(p*5,3);
 // Inneres: Schlund, Kanaele, Trichter, Tentakelwurzeln
 F gel=0;V warm;F kan=0;const int S=72;F dt=th/S;for(int i=0;i<S;i++){V x=ro+d*(t+(i+.5f)*dt);F r=sqrtf(x.x*x.x+x.z*x.z);F R=max(prof(x.y),.01f);
  gel+=dt*(.5f+.7f*fbm(x*4+V(3,q.seed,1),3));
  F yy=(x.y+.28f)/.62f;if(fabsf(yy)<1){F w=powf(1-yy*yy,.5f);F a=x.x/(.055f+.07f*w),b=x.z/(.10f+.17f*w);F e=sqrtf(a*a+b*b)-w;F sh=expf(-e*e*70);F fal=.65f+.35f*sinf(atan2f(b,a)*22+x.y*8);warm=warm+V(1.f,.42f,.30f)*(dt*sh*5.2f*fal*(.6f+.8f*fbm(x*9,2)))+V(.9f,.25f,.35f)*(dt*(e<0?.22f:0));}
  F f=(x.x*x.x+x.z*x.z)/(.05f*.05f)+(x.y-.42f)*(x.y-.42f)/(.10f*.10f);warm=warm+V(1.f,.72f,.42f)*(dt*3.2f*expf(-f*1.2f));
  for(int s=-1;s<2;s+=2){F ax=x.x-s*.27f,g=ax*ax/(.055f*.055f)+(x.y-.12f-.5f*s*ax)*(x.y-.12f-.5f*s*ax)/(.20f*.20f)+x.z*x.z/(.05f*.05f);warm=warm+V(1.f,.38f,.34f)*(dt*4.2f*expf(-g*1.1f)*(.7f+.6f*n3(x*30)));}
  F tk=atan2f(x.z,x.x)*8/(2*PI);F dk=(tk-roundf(tk))*2*PI/8*r;F dr=r-R*.90f;F yk=ss(.95f,.8f,x.y)*ss(-.86f,-.7f,x.y);kan+=dt*expf(-(dk*dk+dr*dr*.6f)/(.0125f*.0125f))*yk*9;
  F dy=x.y-(.42f+.10f*sinf(r*7));kan+=dt*expf(-(dk*dk+dy*dy)/(.011f*.011f))*ss(R*.92f,R*.8f,r)*5;}
 V blau(.08f,.40f,.92f),eis(.50f,.86f,1.f);
 V c=blau*(gel*.17f*wob)+eis*(saum*.80f)+warm*.62f+V(.35f,.75f,.95f)*(kan*.46f)+V(1,1,1)*sp;
 o.v[0]+=c.x;o.v[1]+=c.y;o.v[2]+=c.z;F deck=cl(.22f+.42f*saum+.10f*th+.35f*(warm.x)*.5f+sp);o.v[3]+=(1-o.v[3])*deck;o.v[12]+=th;
 rippe(p2,n2,d,.34f,o);rippe(p,n,d,1.f,o);
 // Lichtnetz auf der Haut
 F cx=fbm(V(p.x*3.4f+2,p.y*2.6f+q.seed,p.z*3.4f),3);lauf(o,7,.10f*(1-nv*.5f)*lt*1.2f,cx*2.6f+p.y*.5f);}
struct Buf{int w,h;vector<P> d;Buf(int a,int b):w(a),h(b),d(a*b){}};
static F SC=1;
static void tupf(Buf&b,F x,F y,F r,const F*v){ // weicher Punkt mit Gewicht v
 x*=SC;y*=SC;r=max(r*SC,.55f);int X0=max(0,(int)floorf(x-2.6f*r)),X1=min(b.w-1,(int)ceilf(x+2.6f*r)),Y0=max(0,(int)floorf(y-2.6f*r)),Y1=min(b.h-1,(int)ceilf(y+2.6f*r));
 for(int j=Y0;j<=Y1;j++)for(int i=X0;i<=X1;i++){F q=((i+.5f-x)*(i+.5f-x)+(j+.5f-y)*(j+.5f-y))/(r*r);if(q>6.5f)continue;F g=expf(-q);P&p=b.d[j*b.w+i];for(int k=0;k<K;k++)p.v[k]+=v[k]*g;}}
typedef pair<F,F> Pt;
static vector<Pt> kurve(const vector<Pt>&c,F st){vector<Pt> o;int n=c.size();for(int i=0;i<n-1;i++){Pt a=c[max(0,i-1)],b=c[i],e=c[i+1],f=c[min(n-1,i+2)];F l=hypotf(e.first-b.first,e.second-b.second);int m=max(2,(int)(l/st));for(int k=0;k<m;k++){F t=(F)k/m;auto g=[&](F p0,F p1,F p2,F p3){return .5f*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t);};o.push_back({g(a.first,b.first,e.first,f.first),g(a.second,b.second,e.second,f.second)});}}return o;}
static void tentakel(Buf&b,vector<Pt> c,F br,F hell,int seed,F side){mt19937 g(seed);uniform_real_distribution<F> U(0,1);auto K_=kurve(c,.7f);int n=K_.size();F L=n*.7f;
 auto pt=[&](F x,F y,F r,F a,F ph,V col){F v[K]={0};v[0]=col.x*a;v[1]=col.y*a;v[2]=col.z*a;v[3]=a*.25f;F q=a*1.25f;v[7]=q*cosf(2*PI*ph);v[8]=q*sinf(2*PI*ph);v[9]=q;tupf(b,x,y,r,v);};
 for(int i=0;i<n;i++){F f=(F)i/n,s=i*.7f;F w=br*(1-.68f*f)*(.85f+.3f*n3(V(i*.02f,seed,0)));F a=hell*.15f*(1-.5f*f)*ss(50*br/2,150*br/2,s)*ss(1,.93f,f);pt(K_[i].first,K_[i].second,w,a,-f*L/520,V(1.f,.60f,.56f));}
 const F ZIEL=2.02f;                                   // Stroemung: nach unten, leicht links
 for(F s=95*br/2;s<L-6;s+=1.7f+2.6f*U(g)){int i=min(n-2,(int)(s/.7f));F f=(F)i/n;F tx=K_[i+1].first-K_[i].first,ty=K_[i+1].second-K_[i].second;F w0=atan2f(ty,tx);F a1=w0+1.35f,a2=w0-1.35f;F w=sinf(a1)>sinf(a2)?a1:a2;w+=.5f*(U(g)-.5f);
  F grp=n3(V(s*.021f,seed*3.f,1));F l=(26+230*powf(grp,1.7f)*(.5f+.7f*U(g)))*br/2.3f*(1-.45f*f)*ss(95*br/2,230*br/2,s);F x=K_[i].first,y=K_[i].second,h=.35f+.65f*U(g),p1=U(g)*6;int m=l/.8f;F fr=.018f+.02f*U(g);
  for(int k=0;k<m;k++){F q=(F)k/max(m,1);F zd=ZIEL+.55f*sinf(p1*.12f+s*.006f+k*.011f)-w;w+=zd*fr*.75f+.010f*sinf(k*.045f+p1);x+=cosf(w)*.8f;y+=sinf(w)*.8f;pt(x,y,.55f*br/2.3f*(1-.45f*q)+.12f,hell*.060f*h*powf(1-q,.8f),-f*L/520-q*l/420,V(.62f,.74f,.98f));}}}
static void weich(Buf&b,F r){r*=SC;if(r<.5f)return;for(int pass=0;pass<3;pass++){int R=max(1,(int)(r*.6f));for(int ax=0;ax<2;ax++){vector<P> o(b.d.size());int A=ax?b.w:b.h,L=ax?b.h:b.w;
 #pragma omp parallel for
 for(int a=0;a<A;a++){P s{};auto at=[&](int i)->P&{i=min(max(i,0),L-1);return ax?b.d[i*b.w+a]:b.d[a*b.w+i];};for(int i=-R;i<=R;i++)for(int k=0;k<K;k++)s.v[k]+=at(i).v[k];for(int i=0;i<L;i++){P&t=ax?o[i*b.w+a]:o[a*b.w+i];for(int k=0;k<K;k++)t.v[k]=s.v[k]/(2*R+1);P&x=at(i+R+1),&y=at(i-R);for(int k=0;k<K;k++)s.v[k]+=x.v[k]-y.v[k];}}
 b.d.swap(o);}}}
int main(int c,char**v){int W=atoi(v[2]),H=atoi(v[3]),spp=atoi(v[4]);SC=W/1920.f;
 vector<Q> qs={{1700,905,74,-.9f,.5f,.35f,7.f,.55f,5},{835,150,62,.75f,.2f,-.3f,8.f,.50f,8},{395,330,150,.52f,.9f,.30f,2.6f,.30f,3},{1235,415,322,-.42f,.24f,-.34f,0,0,1}};
 vector<P> ges(W*H);
 for(auto&q:qs){Buf b(W,H);
  F ex=-sinf(-q.tilt);auto T=[&](F lx,F ly)->Pt{F x=lx*cosf(q.tilt)-ly*sinf(q.tilt),y=lx*sinf(q.tilt)+ly*cosf(q.tilt);return {q.cx+x*q.s,q.cy-y*q.s};};
  if(q.s>300){tentakel(b,{T(-.46f,-.16f),T(-.585f,-.34f),{948,640},{905,730},{895,830},{800,925},{600,945},{420,890},{250,905},{110,985},{-40,1010}},2.6f,1.05f,11,1);
   tentakel(b,{T(.47f,-.20f),T(.60f,-.36f),{1470,640},{1560,745},{1500,850},{1490,970},{1560,1100}},2.4f,.95f,12,1);}
  else if(q.s>140){tentakel(b,{T(-.45f,-.15f),T(-.59f,-.33f),{262,480},{215,570},{150,670},{40,730},{-60,745}},1.35f,.9f,13,1);tentakel(b,{T(.46f,-.2f),T(.60f,-.38f),{538,520},{500,600},{535,700},{505,800}},1.3f,.85f,14,-1);}
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){F X=(x+.5f)/SC,YY=(y+.5f)/SC;if(hypotf(X-q.cx,YY-q.cy)>q.s*1.13f)continue;P a{};int g=max(1,(int)sqrtf(spp));for(int i=0;i<g*g;i++)quallePix(q,(x+(i%g+.5f)/g)/SC,(y+(i/g+.5f)/g)/SC,a);for(int k=0;k<K;k++)b.d[y*W+x].v[k]+=a.v[k]/(g*g);}
  weich(b,q.blur);F m=1-q.fern;
  for(int i=0;i<W*H;i++){F dk=cl(b.d[i].v[3]);for(int k=0;k<K;k++){F al=ges[i].v[k];ges[i].v[k]=(k==3)?al+(1-al)*dk*m:al*(1-.55f*dk)+b.d[i].v[k]*m;}}}
 FILE*f=fopen(v[1],"wb");fwrite(ges.data(),sizeof(P),ges.size(),f);fclose(f);}
