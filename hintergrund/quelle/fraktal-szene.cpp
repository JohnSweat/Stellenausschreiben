// Mandelbrot- und Julia-Mengen fuer fraktal.py. Je Bildpunkt sechs feste Werte:
// cos/sin der Stelle im Farblauf (Schritte bis zur Flucht), cos/sin der Stelle in der Lichtwelle (Streifenmittel), Relief, Naehe zum Rand.
// Aufruf: fraktal ziel.bin W H S  mx my breite drehung schritte dichte streifen welle [jx jy]
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
using namespace std;typedef double D;
struct P{float f,w,r,l;bool innen;};
int main(int c,char**a){
 int W=atoi(a[2]),H=atoi(a[3]),S=atoi(a[4]);D mx=atof(a[5]),my=atof(a[6]),br=atof(a[7]),dr=atof(a[8])*M_PI/180;int N=atoi(a[9]);D di=atof(a[10]),st=atof(a[11]),we=atof(a[12]);
 bool ju=c>14;D jx=ju?atof(a[13]):0,jy=ju?atof(a[14]):0,cd=cos(dr),sd=sin(dr),px=br/W;vector<float> o((size_t)W*H*6);
 auto punkt=[&](D x,D y)->P{
  D X=mx+x*cd-y*sd,Y=my+x*sd+y*cd,zx=ju?X:0,zy=ju?Y:0,cx=ju?jx:X,cy=ju?jy:Y,dx=ju?1:0,dy=0,s=0,s0=0,ox=0,oy=0,per=0;int n=0,pn=1,pz=0;
  if(!ju){D q=(cx-.25)*(cx-.25)+cy*cy;if(q*(q+cx-.25)<.25*cy*cy||(cx+1)*(cx+1)+cy*cy<.0625)return{0,0,0,0,true};}
  for(;n<N;n++){D m=zx*zx+zy*zy;if(m>1e6)break;
   D t=2*(zx*dx-zy*dy)+(ju?0:1);dy=2*(zx*dy+zy*dx);dx=t;t=zx*zx-zy*zy+cx;zy=2*zx*zy+cy;zx=t;
   s0=s;m=zx*zx+zy*zy;if(n>0){D q=m>0?zy/sqrt(m):0,p=m>0?zx/sqrt(m):1;D v=st==2?2*q*p:st==3?q*(3-4*q*q):4*q*p*(1-2*q*q);s+=.5+.5*v;}
   if(zx==ox&&zy==oy)return{0,0,0,0,true};if(++pz==pn){pz=0;pn*=2;ox=zx;oy=zy;}}
  if(n>=N)return{0,0,0,0,true};
  D m=zx*zx+zy*zy,lr=.5*log(m),g=1-log2(lr/log(1e3)),nu=n+g;   // stetige Zahl der Schritte
  D sa=n>1?s/n:0,sb=n>2?s0/(n-1):sa,gg=min(max(g,0.),1.),sm=sb+(sa-sb)*gg*gg*(3-2*gg);
  D dm=dx*dx+dy*dy,ux=(zx*dx+zy*dy)/dm,uy=(zy*dx-zx*dy)/dm,ul=hypot(ux,uy);ux/=ul;uy/=ul;
  D vx=ux*cd+uy*sd,vy=-ux*sd+uy*cd;                              // Neigung im gedrehten Bild
  D de=2*sqrt(m/dm)*lr;return{(float)(di*log2(max(nu,1.))),(float)(we*sm),(float)(-.6*vx-.8*vy),(float)(de/px),false};};
 #pragma omp parallel for schedule(dynamic,2)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){float*q=&o[((size_t)j*W+i)*6];for(int b=0;b<S;b++)for(int e=0;e<S;e++){
   P p=punkt((i+(e+.5)/S-W*.5)*px,(j+(b+.5)/S-H*.5)*px);if(p.innen)continue;
   D k=p.l/(p.l+.55);q[0]+=cos(2*M_PI*p.f)*k;q[1]+=sin(2*M_PI*p.f)*k;q[2]+=cos(2*M_PI*p.w)*k;q[3]+=sin(2*M_PI*p.w)*k;q[4]+=p.r*k;q[5]+=k;}
  for(int k=0;k<6;k++)q[k]/=S*S;}
 FILE*f=fopen(a[1],"wb");fwrite(o.data(),4,o.size(),f);fclose(f);}
