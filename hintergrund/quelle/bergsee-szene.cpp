// Eigene 3D-Szene (Bergsee) -> G-Buffer fuer das Pixelbild. Aufruf: ./szene ausgabe.bin [spp]
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
using namespace std;typedef float F;
struct V{F x,y,z;V(F a=0,F b=0,F c=0):x(a),y(b),z(c){}};
static V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}static V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}static V operator*(V a,F s){return V(a.x*s,a.y*s,a.z*s);}
static F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static F len(V a){return sqrtf(dot(a,a));}static V nrm(V a){return a*(1/(len(a)+1e-9f));}
static F cl(F x,F a=0,F b=1){return min(max(x,a),b);}static F ss(F a,F b,F x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}static F mx(F a,F b,F t){return a+(b-a)*t;}
static F h3(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;n=(n^(n>>13))*1274126177u;n^=n>>16;return (n&0xffffff)/16777216.f;}
static F n3(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);F a=p.x-X,b=p.y-Y,c=p.z-Z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 return mx(mx(mx(h3(X,Y,Z),h3(X+1,Y,Z),a),mx(h3(X,Y+1,Z),h3(X+1,Y+1,Z),a),b),mx(mx(h3(X,Y,Z+1),h3(X+1,Y,Z+1),a),mx(h3(X,Y+1,Z+1),h3(X+1,Y+1,Z+1),a),b),c);}
static F fbm(V p,int o){F s=0,a=.5;for(int i=0;i<o;i++){s+=a*n3(p);p=V(p.x*2.03f+7.1f,p.y*2.03f+3.3f,p.z*2.03f+1.7f);a*=.5f;}return s;}
static F rid(V p,int o){F s=0,a=.5,w=1;for(int i=0;i<o;i++){F n=1-fabsf(2*n3(p)-1);n*=n;s+=a*n*w;w=cl(n*1.6f);p=V(p.x*2.07f+5.1f,p.y*2.07f+9.3f,p.z*2.07f+2.7f);a*=.5f;}return s;}
// Felsfacetten: Abstand zu zufaelligen Ebenen je Zelle
static F facet(V p){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);F b1=9,v=0,b2=9;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)for(int k=-1;k<2;k++){int a=X+i,b=Y+j,c=Z+k;V q(a+h3(a,b,c),b+h3(a+31,b,c),c+h3(a,b+57,c));V d=p-q;F r=dot(d,d);if(r<b1){b2=b1;b1=r;V n(h3(a,b,c+91)-.5f,h3(a+7,b,c+13)-.5f,h3(a+3,b+5,c)-.5f);v=dot(d,n)*1.5f+h3(a+11,b+3,c+7)*.5f;}else if(r<b2)b2=r;}
 F e=sqrtf(b2)-sqrtf(b1);return v-.35f*(1-ss(0,.12f,e));}
const F WFX=9.5f,WFZ=83;const F HXC=15.6f,HZC=37.f;
static F strx(F z){return -1.2f+1.6f*sinf(z*.33f+.6f);}            // Bachmitte
static F wlev(F z){ if(z>24)return 0; F t=(24-z);F s=0;const F st[4]={.4f,2.9f,5.2f,7.6f};const F hh[4]={1.0f,1.25f,1.1f,1.3f};for(int i=0;i<4;i++)s+=hh[i]*ss(st[i],st[i]+.75f,t);return -s-.05f*t;}
static F ground(F x,F z){
 V q(x,0,z);F n=fbm(q*.09f,4)-.5f,m=fbm(q*.45f+V(9,0,3),4)-.5f;
 F cx=2+3*sinf(z*.045f);F wl=mx(9,25,ss(20,46,z))-6*ss(66,84,z)+n*9,wr=mx(8,13.5f,ss(20,34,z))+9*ss(48,66,z)-3*ss(70,86,z)+n*8;
 F dx=x-cx;F d=dx<0?-dx-wl:dx-wr;
 F bank=mx(-2.5f,1.1f,ss(-3.2f,1.0f,d))+max(0.f,d)*.13f+m*.9f*ss(-1,2,d);
 // Haenge und Waende
 F hl=mx(9,30,ss(24,62,z)),hr=mx(3,40,ss(38,70,z));
 F far=dx<0?ss(3,17,d):ss(9,22,d);F wall=(dx<0?hl:hr)*far*(1+.7f*n)+(dx<0?max(0.f,d-14)*.6f:max(0.f,d-20)*.7f);
 F h=bank+wall;
 // Rueckwand mit Haengetal
 F bw=ss(79,86.5f,z+2.5f*n+.10f*fabsf(x-WFX)*(-1)+3*m);F top=mx(17,33,ss(-26,20,x))+8*n;F gap=expf(-powf((x-WFX)/5.2f,2));top-=5.5f*gap;
 h=mx(h,max(h,top+max(0.f,z-88)*.12f*(1-gap)),bw);
 F led=ss(79.6f,81.6f,z+1.2f*m)*ss(17,7,fabsf(x-WFX));h=max(h,mx(h,12.5f+3*m,led*(1-bw)));
 // Bachbett im Vordergrund
 if(z<26){F w=mx(3.1f,4.6f,ss(24,14,z));F s=ss(w+1.7f,w-.4f,fabsf(x-strx(z)));F low=wlev(z)-.75f+m*.6f;F side=wlev(z)+.55f+.16f*max(0.f,fabsf(x-strx(z))-w)*(1.4f)+m*1.1f;F k=ss(26,22.5f,z);h=mx(h,mx(max(side,h-3.2f*k),low,s),k);}
 {F q=sqrtf((x-HXC)*(x-HXC)+(z-HZC)*(z-HZC)*.8f);h=mx(1.25f,h,ss(4.2f,8.5f,q));}
 return h;}
static F massif(F x,F z){V q(x*.0115f+.4f*n3(V(x*.02f,1,z*.02f)),2.2f,z*.0115f);F r=rid(q,8);F env=expf(-powf((x+62)/72,2))*1.08f+.62f*expf(-powf((x-95)/70,2))+.55f*expf(-powf((x+215)/70,2));return (14+108*r)*env*ss(140,235,z)*ss(420,250,z);}
struct B{V c;F r;V s;};static vector<B> bs;
static F tree(V p,F&mat,F H,F R,int seed){ // Fichte: Etagen haengender Aeste
 F r=sqrtf(p.x*p.x+p.z*p.z),t=p.y/H;if(t<0)return max(-p.y,r-.1f*R);F a=atan2f(p.z,p.x);
 F lay=H*2.1f/R+3;F u=t*lay+.55f*sinf(a*3+seed)+.35f*sinf(a*7+seed*2.f+floorf(t*lay)*2.4f);F sw=u-floorf(u);
 F rr=R*powf(max(0.f,1-t),.85f)*(1.02f-.55f*sw)*(.84f+.16f*sinf(a*(9)+floorf(u)*1.7f+seed));
 if(t<.09f)rr=min(rr,.07f*R+.0f);return max((r-max(rr,.02f*R))*.42f,(p.y-H)*.6f);}
static F treeMask(F x,F z){F n=fbm(V(x*.07f+3,1,z*.07f),3);return n;}
static bool trees=true;
struct Hit{F d;int m;};
// Materialien: 1 Fels 2 Wiese 3 Schnee/Massiv 4 Baum 5 Block 6 See 7 Bach 8 Fall 9 Holz 10 Dach 11 Fenster 12 Stein/Kamin 13 Ufersand 14 Stamm
static F box(V p,V b){V q(fabsf(p.x)-b.x,fabsf(p.y)-b.y,fabsf(p.z)-b.z);return len(V(max(q.x,0.f),max(q.y,0.f),max(q.z,0.f)))+min(max(q.x,max(q.y,q.z)),0.f);}
const V HC(HXC,0,HZC);static F HY;const F HA=.50f;
static V hl(V p){p=p-V(HC.x,HY,HC.z);F c=cosf(HA),s=sinf(HA);return V(c*p.x-s*p.z,p.y,s*p.x+c*p.z);}
static Hit hut(V p){V q=hl(p);F bd=len(q-V(0,2,0))-6.5f;if(bd>2)return{bd,9};
 Hit h{box(q-V(0,.5f,0),V(2.75f,.55f,2.1f)),12};F b=box(q-V(0,1.9f,0),V(2.6f,.95f,1.95f));if(b<h.d)h={b,9};
 // Giebel nach vorn (z-), Dach mit Ueberstand
 F ax=fabsf(q.x);F gab=max(max((ax*.62f+(q.y-4.5f))*.85f,fabsf(q.z)-1.95f),2.7f-q.y);if(gab<h.d)h={gab,9};
 F rf=max(max(fabsf((ax*.62f+(q.y-4.62f))*.85f)-.13f,fabsf(q.z)-2.65f),ax-3.45f);if(rf<h.d)h={rf,10};
 F ch=box(q-V(1.3f,4.4f,.5f),V(.33f,.85f,.33f));if(ch<h.d)h={ch,12};
 F bal=max(box(q-V(0,2.75f,-2.3f),V(2.6f,.06f,.35f)),-1.f);if(bal<h.d)h={bal,9};F gl=box(q-V(0,3.15f,-2.62f),V(2.6f,.05f,.04f));if(gl<h.d)h={gl,9};F ba=max(box(q-V(0,2.95f,-2.62f),V(2.6f,.2f,.03f)),.07f-fabsf(fmodf(q.x+10,.4f)-.2f));if(ba<h.d)h={ba*.8f,9};return h;}
static F kant(V p){ // gebrochene Flaechen: Maximum gekippter Saegezaehne
 F a=n3(p*.31f)*2.6f,b=n3(p*.27f+V(9,4,1))*2.6f;F u=p.x*.8f+p.z*.6f+a+p.y*.18f,v=p.y*.55f+b+p.x*.25f,w=p.z*.75f-p.x*.55f+a*.7f-p.y*.12f;
 u-=floorf(u);v-=floorf(v);w-=floorf(w);F tu=min(u*1.35f,(1-u)*3.8f),tv=min(v*1.25f,(1-v)*5),tw=min(w*1.5f,(1-w)*3);return tu*.45f+tv*.3f+tw*.4f-.55f;}
static F dispRock(V p,F s){return kant(p*s);}
static Hit map(V p,bool det){
 Hit h{1e9f,1};
 if(p.z<130){F wx=0,wz=0;F steep=ss(1.5f,7,p.y)*ss(26,44,p.z);if(steep>0){V q(p.x*.16f,p.y*.055f,p.z*.16f);F rp=rid(V(p.x*.085f,p.y*.018f,p.z*.085f),3);wx=(fbm(q,3)-.44f)*5*steep;wz=((fbm(q+V(31,7,5),3)-.44f)*4+(rp-.35f)*13)*steep;if(p.z<76)wx+=(p.x>0?1:-1)*(rp-.35f)*-13*steep;}
  F g=ground(p.x+wx,p.z+wz);F kl=ss(.6f,3,p.y)*ss(24,34,p.z);F d=(p.y-g)*mx(.36f,.14f,kl);if(det&&d<1.2f){F k=ss(2.5f,8,p.y)*ss(24,40,p.z);if(k>0)d-=k*(.78f*dispRock(p,.30f)+.30f*dispRock(p+V(3,8,1),.9f));}h={d,1};}
 if(p.z>105){F d=(p.y-massif(p.x,p.z))*.34f;if(d<h.d)h={d,3};}
 // Baeume im Raster
 if(trees&&p.z>25&&p.z<112&&p.y<56){const F C=2.9f;int X=floorf(p.x/C),Z=floorf(p.z/C);for(int i=-1;i<2;i++)for(int k=-1;k<2;k++){int a=X+i,c=Z+k;F r1=h3(a,5,c),r2=h3(a,9,c),r3=h3(a,13,c);F x=(a+.2f+.6f*r1)*C,z=(c+.2f+.6f*r2)*C;
   if(treeMask(x,z)+.12f*r3<.50f)continue;F g=ground(x,z);if(g<1.0f)continue;F gx=ground(x+1,z)-g,gz=ground(x,z+1)-g;if(gx*gx+gz*gz>1.9f)continue;V hq=V(x-HC.x,0,z-HC.z);if(len(hq)<6.2f||(fabsf(x-10)<7&&z<HC.z&&z>22)||(fabsf(x-WFX)<6.5f&&z>76))continue;
   F H=3.2f+3.6f*r3;F m;V q=p-V(x,g-.15f,z);F bd=max(q.y-H,sqrtf(q.x*q.x+q.z*q.z)-1.5f);F d=bd>1.2f?bd*.8f:tree(q,m,H,1.05f+.35f*r1,a*7+c);if(d<h.d)h={d,4};}
  if(h.d>1.2f)h.d=max(1.0f,min(h.d,1.45f));}
 for(auto&b:bs){V q=p-b.c;F bd=len(q)-b.r*1.5f;if(bd>.8f){if(bd<h.d)h={bd,5};continue;}V e(q.x/b.s.x,q.y/b.s.y,q.z/b.s.z);F d=(len(e)-b.r)*.62f;int id=&b-&bs[0];V eq=e*(1/b.r);for(int j=0;j<11;j++){V pn=nrm(V(h3(id,j,1)-.5f,h3(id,j,2)-.36f,h3(id,j,3)-.5f));F pd=(dot(eq,pn)-(.58f+.26f*h3(id,j,4)))*b.r*.62f;d=max(d,pd);}d-=.10f*b.r*(fbm(eq*2.6f+b.c,3)-.44f)+.03f*b.r*(n3(eq*11+b.c)-.5f);if(d<h.d)h={d*.8f,5};}
 {Hit u=hut(p);if(u.d<h.d)h=u;}
 return h;}
static V nor(V p,F e){F d=map(p,true).d;return nrm(V(map(p+V(e,0,0),true).d-map(p-V(e,0,0),true).d,map(p+V(0,e,0),true).d-map(p-V(0,e,0),true).d,map(p+V(0,0,e),true).d-map(p-V(0,0,e),true).d));}
static F shadow(V p,V l,F mxd){F t=.12f,r=1;for(int i=0;i<110&&t<mxd;i++){V q=p+l*t;if(q.y>175)break;F d=map(q,t<4).d;r=min(r,(p.z<100&&p.z>26&&q.y>1?26:11)*d/t+.02f);if(r<.02f)return 0;t+=cl(d*(t>3?2.2f:1),.05f+.03f*t,6);}return ss(0,1,r);}
static F ao(V p,V n){F s=0,w=1,sc=p.z>100?6:1;for(int i=1;i<6;i++){F e=.16f*i*i*sc*.8f;F d=map(p+n*e,false).d/(p.z>26&&p.y>2&&p.z<105?.2f:.42f);s+=w*max(0.f,1-d/e);w*=.62f;}return cl(1-.52f*s);}
const V CAM(0,5,0);const F FO=430,HOR=172;
static bool march(V o,V d,F&t,int&m,F mxt){F pd=0;for(int i=0;i<900&&t<mxt;i++){V p=o+d*t;Hit h=map(p,t<130);if(h.d<.0007f*t){m=h.m;if(h.d<0){F a=t-pd,b=t;for(int k=0;k<9;k++){F c=(a+b)/2;if(map(o+d*c,t<130).d<0)b=c;else a=c;}t=b;}return true;}pd=min(h.d,t>105?9.f:7.f);t+=min(h.d,t>105?9.f:7.f);}return false;}
struct O{F m,t,x,y,z,nx,ny,nz,s1,s2,s3,ao,win;};
static O shade(V p,int m,F t,V L[3]){O o{};o.m=m;o.t=t;o.x=p.x;o.y=p.y;o.z=p.z;V n=nor(p,max(.012f,.0011f*t));o.nx=n.x;o.ny=n.y;o.nz=n.z;F*s=&o.s1;for(int i=0;i<3;i++){F l=max(0.f,dot(n,L[i]));s[i]=l>0?l*shadow(p+n*(.02f+.002f*t),L[i],p.z>100?160:90):0;}o.ao=ao(p,n);
 if(m==9||m==12){V q=hl(p);bool f=q.z<-1.9f,sd=fabsf(q.x)>2.5f;F u=f?q.x:q.z;F v=q.y;F W=0;if(f&&m==9){if(v>1.45f&&v<2.4f&&(fabsf(u-1.45f)<.42f||fabsf(u+1.45f)<.42f))W=(fabsf(fabsf(u)-1.45f)<.05f||fabsf(v-1.95f)<.04f)?2:1;if(v>3.25f&&v<3.95f&&fabsf(u)<.36f)W=(fabsf(u)<.05f)?2:1;if(v>1&&v<2.35f&&fabsf(u)<.38f)W=3;}if(sd&&!f&&v>1.5f&&v<2.35f&&fabsf(u)<.45f)W=fabsf(u)<.05f?2:1;o.win=W;}
 return o;}
int main(int c,char**v){int spp=c>2?atoi(v[2]):1;const int W=640,H=360;
 HY=ground(HC.x,HC.z)+.1f;srand(4);
 auto bb=[&](F x,F z,F r,F up,F sx=1.15f,F sy=.8f,F sz=1){bs.push_back({V(x,max(ground(x,z),-8.f)+up*r,z),r,V(sx,sy,sz)});};
 for(int i=0;i<46;i++){F z=14.5f+9.8f*h3(i,1,1),sd=h3(i,2,1)<.5f?-1:1,w=mx(3.0f,4.7f,ss(24,14,z));F x=strx(z)+sd*(w+(-.6f+4.6f*h3(i,3,1)));bb(x,z,.35f+.85f*powf(h3(i,4,1),2),.25f);}
 bb(strx(21.2f)+.8f,21.2f,.95f,.75f);bb(strx(18.8f)-1.5f,18.8f,1.0f,.7f);bb(strx(16.6f)+1.7f,16.9f,.9f,.7f);bb(strx(23.2f)-1.6f,23.3f,.7f,.6f);bb(strx(23.4f)+2.4f,23.5f,.6f,.6f);
 bb(-9.4f,18.8f,1.7f,.3f,1.3f,.9f);bb(-6.6f,16.4f,1.0f,.3f);bb(8.8f,17.6f,1.5f,.3f,1.4f,.8f);
 for(int i=0;i<34;i++){F z=27+50*h3(i,1,7),x=(h3(i,2,7)<.5f?-1:1)*(8+16*h3(i,3,7));if(ground(x,z)>-1.2f&&ground(x,z)<1.2f&&len(V(x-HC.x,0,z-HC.z))>5)bb(x,z,.4f+.9f*h3(i,4,7),.3f);}
 for(int i=0;i<16;i++)bb(WFX-8+16*h3(i,1,9),78.6f-4*h3(i,2,9),.7f+1.3f*h3(i,3,9),.2f);
 V L[3]={nrm(V(-.62f,.66f,-.55f)),nrm(V(-.50f,.27f,-.80f)),nrm(V(-.55f,.62f,.05f))};
 vector<O> out(W*H*2);
 #pragma omp parallel for schedule(dynamic,2)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  O best{},r2{};int votes=0;O acc{};
  for(int s=0;s<spp;s++){F ox=spp==1?.5f:(s%2+.5f)/2.f,oy=spp==1?.5f:(s/2+.5f)/2.f;
   V d=nrm(V(x+ox-320,HOR-(y+oy),FO));F t=11;int m=0;bool hit=march(CAM,d,t,m,480);
   // Wasserflaechen analytisch
   F tw=1e9;int wm=0;if(d.y<0){F ts=-CAM.y/d.y;V p=CAM+d*ts;if(p.z>=24.15f&&p.z<100){tw=ts;wm=6;}
     if(!wm||tw>30){F a=11;V q;for(int i=0;i<700;i++){q=CAM+d*a;if(q.z>24.4f)break;if(q.y<wlev(q.z)+.05f*n3(V(q.x*1.6f,0,q.z*1.6f))){tw=a;wm=7;break;}a+=.025f;}}}
   // Wasserfall: zwei gewoelbte Flaechen
   for(int k=0;k<2;k++){F z0=k?79.0f:82.4f;for(int i=0;i<3;i++){F ts=(z0-CAM.z)/d.z;V p=CAM+d*ts;F y0=k?0:13.0f,y1=k?14.2f:30.0f;F hw=(k?4.3f:2.7f)+(k?1.6f:.9f)*(1-(p.y-y0)/(y1-y0))+.5f*(n3(V(p.y*.35f,k*9.f,3))-.5f)*2;z0=(k?79.6f:83.0f)-1.8f*powf(cl((y1-p.y)/(y1-y0)),.6f);if(i==2&&p.y>y0&&p.y<y1&&fabsf(p.x-WFX-(k?.5f:0))<hw&&ts<tw){F e=hw-fabsf(p.x-WFX-(k?.5f:0));if(!hit||ts<t+3.2f)if(e>.25f||h3(x,y,3)<e*4){tw=ts;wm=8;}}}}
   O o{};if(wm&&(tw<t||!hit||(wm==8&&tw<t+3.2f))){V p=CAM+d*tw;o.m=wm;o.t=tw;o.x=p.x;o.y=p.y;o.z=p.z;o.ny=1;for(int i=0;i<3;i++)(&o.s1)[i]=shadow(p+V(0,.1f,wm==8?-1.5f:0),L[i],90);o.ao=1;
     if(wm==6||wm==7){F ta=.0f;// Wassertiefe
       o.win=cl((p.y-ground(p.x,p.z))/2.5f);if(s==0){V n=nrm(V(.012f*(n3(V(p.x*2,0,p.z*.8f))-.5f),1,.02f*(n3(V(p.x*1.1f,5,p.z*1.1f))-.5f)));V rd=d-n*(2*dot(d,n));F tt=.4f;int mm=0;if(wm==6&&march(p,rd,tt,mm,430)){V q=p+rd*tt;if(q.y>0)r2=shade(q,mm,tt+tw,L);if(fabsf(q.z-80)<8&&fabsf(q.x-WFX)<4.5f&&q.y<30&&q.y>0)r2.m=8;}else{r2.m=0;r2.nx=rd.x;r2.ny=rd.y;r2.nz=rd.z;}}}
   }else if(hit)o=shade(CAM+d*t,m,t,L);else{o.m=0;o.nx=d.x;o.ny=d.y;o.nz=d.z;}
   if(s==0)best=o;if(o.m==best.m){votes++;acc.s1+=o.s1;acc.s2+=o.s2;acc.s3+=o.s3;acc.ao+=o.ao;}}
  best.s1=acc.s1/votes;best.s2=acc.s2/votes;best.s3=acc.s3/votes;best.ao=acc.ao/votes;out[y*W+x]=best;out[W*H+y*W+x]=r2;}
 FILE*f=fopen(v[1],"wb");fwrite(out.data(),sizeof(O),out.size(),f);fclose(f);
 printf("Huette %f %f\n",HC.x,HY);}
