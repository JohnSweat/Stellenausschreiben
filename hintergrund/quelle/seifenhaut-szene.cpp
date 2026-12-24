// Seifenhaut in Grossaufnahme. Wirbel ruehren eine geschichtete Haut um; gerechnet wird nur ihre Dicke.
// Aufruf: ./szene ausgabe.bin Breite Hoehe Feinheit
// Ausgabe je Pixel 6 Werte: cos und sin der Dicke (als Stelle im Farblauf), cos und sin der Lichtwelle, Relief, Deckung
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <random>
#include <algorithm>
using namespace std;typedef float F;const F PI=3.14159265f;
static F cl(F x,F a=0,F b=1){return min(max(x,a),b);}static F ss(F a,F b,F x){F t=cl((x-a)/(b-a));return t*t*(3-2*t);}
static F h2(int x,int y,int s){unsigned h=x*374761393u+y*668265263u+s*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffffff)/16777215.f;}
static F n2(F x,F y,int s){int X=floorf(x),Y=floorf(y);F a=x-X,b=y-Y;a=a*a*a*(a*(a*6-15)+10);b=b*b*b*(b*(b*6-15)+10);F p=h2(X,Y,s),q=h2(X+1,Y,s),r=h2(X,Y+1,s),t=h2(X+1,Y+1,s);return p+(q-p)*a+(r-p)*b+(p-q-r+t)*a*b;}
static F fb(F x,F y,int s,int o){F r=0,a=.5f;for(int i=0;i<o;i++){r+=a*n2(x,y,s+i);x=x*2.03f+3.1f;y=y*2.03f+1.7f;a*=.5f;}return r;}
struct Wi{F x,y,g,r;};                                  // Wirbel: Ort, Staerke, Kernradius; Bildhoehe = 1
const int GX=560,GY=340,ZT=260;const F RX=.30f,RY=.25f; // Stroemungsgitter mit Rand
static vector<F> feld;
static void wirbeln(){mt19937 g(29);auto U=[&](F a,F b){return uniform_real_distribution<F>(a,b)(g);};vector<Wi> w;
 // grosse ruhige Wirbel, dazwischen Paare, die Pilzformen ziehen
 w={{.34f,.56f,.034f,.17f},{1.24f,.40f,-.046f,.22f},{.80f,.86f,-.020f,.13f},{1.62f,.80f,.030f,.17f},{.10f,.12f,-.016f,.13f},{.80f,.20f,.016f,.12f}};
 for(int i=0;i<13;i++){F x=U(-.1f,1.9f),y=U(0,1),a=U(0,2*PI),r=U(.030f,.060f),s=U(.0040f,.0095f);w.push_back({x+cosf(a)*r,y+sinf(a)*r,s,r*.8f});w.push_back({x-cosf(a)*r,y-sinf(a)*r,-s,r*.8f});}
 feld.resize((size_t)ZT*GX*GY*2);const F dt=.0105f;
 for(int t=0;t<ZT;t++){auto ge=[&](F x,F y,F&u,F&v,int ich){u=v=0;for(int i=0;i<(int)w.size();i++)if(i!=ich){F dx=x-w[i].x,dy=y-w[i].y,q=dx*dx+dy*dy;F k=w[i].g*(1-expf(-q/(w[i].r*w[i].r)))/(q+1e-6f);u-=dy*k;v+=dx*k;}};
  #pragma omp parallel for
  for(int j=0;j<GY;j++)for(int i=0;i<GX;i++){F u,v;ge(-RX+(F)i/(GX-1)*(1.7778f+2*RX),-RY+(F)j/(GY-1)*(1+2*RY),u,v,-1);F*f=&feld[((size_t)t*GX*GY+j*GX+i)*2];f[0]=u*dt*6;f[1]=v*dt*6;}
  vector<Wi> o=w;for(int i=0;i<(int)w.size();i++){F u,v;ge(w[i].x,w[i].y,u,v,i);o[i].x+=u*dt*6;o[i].y+=v*dt*6;}w=o;}}
static void weg(int t,F x,F y,F&u,F&v){F a=cl((x+RX)/(1.7778f+2*RX)*(GX-1),0,GX-1.001f),b=cl((y+RY)/(1+2*RY)*(GY-1),0,GY-1.001f);int i=a,j=b;a-=i;b-=j;F*f=&feld[((size_t)t*GX*GY+j*GX+i)*2];for(int k=0;k<2;k++){F r=(f[k]*(1-a)+f[2+k]*a)*(1-b)+(f[2*GX+k]*(1-a)+f[2*GX+2+k]*a)*b;(k?v:u)=r;}}
static F dicke(F x,F y,F&loch){for(int t=ZT-1;t>=0;t--){F u,v,p,q;weg(t,x,y,u,v);weg(t,x-u*.5f,y-v*.5f,p,q);x-=p;y-=q;}   // zurueck zum Anfang
 F d=1.05f*y+.62f*(fb(x*1.3f,y*1.9f,3,3)-.45f)+.05f*(fb(x*5,y*8,9,3)-.45f);loch=y+.16f*(n2(x*2.4f+5,y*2.4f,40)-.5f)+.05f;return d;}
// Ausgleich der Dicke zwischen Nachbarn: glaettet ueberdrehte Wirbelkerne, die Farbkanten bleiben scharf
static void ausgleich(vector<F>&D,int W,int H,F s){for(int p=0;p<3;p++)for(int ax=0;ax<2;ax++){int R=max(1,(int)(s+.5f)),A=ax?W:H,N=ax?H:W;vector<F> o(D.size());
 #pragma omp parallel for
 for(int a=0;a<A;a++){auto at=[&](int i)->F&{i=min(max(i,0),N-1);return ax?D[(size_t)i*W+a]:D[(size_t)a*W+i];};double z=0;for(int i=-R;i<=R;i++)z+=at(i);for(int i=0;i<N;i++){(ax?o[(size_t)i*W+a]:o[(size_t)a*W+i])=z/(2*R+1);z+=at(i+R+1)-at(i-R);}}
 D.swap(o);}}
int main(int c,char**a){int W=atoi(a[2]),H=atoi(a[3]),S=atoi(a[4]);wirbeln();int BW=W*S,BH=H*S;vector<F> D((size_t)BW*BH),L((size_t)BW*BH);
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<BH;j++)for(int i=0;i<BW;i++)D[(size_t)j*BW+i]=dicke((i+.5f)/BH,(j+.5f)/BH,L[(size_t)j*BW+i]);
 ausgleich(D,BW,BH,H*S/1080.f*5.5f);ausgleich(L,BW,BH,H*S/1080.f*2.f);
 vector<F> o((size_t)W*H*6);
 #pragma omp parallel for
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){F*q=&o[((size_t)j*W+i)*6];for(int b=0;b<S;b++)for(int e=0;e<S;e++){int X=i*S+e,Y=j*S+b;F d=D[(size_t)Y*BW+X],l=L[(size_t)Y*BW+X];q[0]+=cosf(2*PI*d);q[1]+=sinf(2*PI*d);
   auto z=[&](int x,int y){return D[(size_t)min(max(y,0),BH-1)*BW+min(max(x,0),BW-1)];};F gx=(z(X+2*S,Y)-z(X-2*S,Y))*H/4,gy=(z(X,Y+2*S)-z(X,Y-2*S))*H/4;q[4]+=(-gx*.6f-gy*.8f)/sqrtf(1+.02f*(gx*gx+gy*gy))*.05f;q[5]+=ss(.045f,.075f,l);
   F x=(F)X/BH,y=(F)Y/BH;F f=.55f*x+.35f*y+.5f*fb(x*1.1f,y*1.1f,70,2)+.10f*d;q[2]+=cosf(2*PI*f);q[3]+=sinf(2*PI*f);}
  for(int k=0;k<6;k++)q[k]/=S*S;}
 FILE*f=fopen(a[1],"wb");fwrite(o.data(),4,o.size(),f);fclose(f);}
