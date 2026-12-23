// Tiere und Pflanzentiere der Tiefsee-Landschaft (eingebunden von tiefsee-szene.cpp)
static F punkt(F u,F v,F nu,F nv,F r){F a=u*nu,b=v*nv;F i=floorf(b);a+=.5f*((int)i&1);a-=floorf(a)+.5f;b-=i+.5f;return expf(-(a*a*4+b*b*4)/(r*r));}
// Seefeder: Stiel, Fiederblaetter mit Polypen, Lichtwelle vom Fuss zur Spitze
static void seefeder(V f,F s,F dreh,F neig,V farbe,V licht,F ph,int run){
 V x(cosf(dreh),0,sinf(dreh)),z(-sinf(dreh),0,cosf(dreh));vector<V> c={f-V(0,.1f*s,0),f+V(0,.16f*s,0)+x*(neig*.02f*s),f+V(0,.50f*s,0)+x*(neig*.10f*s),f+V(0,.84f*s,0)+x*(neig*.30f*s),f+V(0,1.02f*s,0)+x*(neig*.56f*s)};auto k=kurve(c,16);Bahn b(k);
 rohr(k,[&](F u){return s*(.034f*(1-.75f*u)+.020f*expf(-powf((u-.16f)/.09f,2)));},[&](F u,F v,V p,V n,Fr&r){r.a=farbe*(.75f+.25f*sinf(u*90));r.haut=.5f;r.eigen=.7f;r.glanz=.15f;r.e=licht*(.10f*ss(.2f,.4f,u));r.ph=ph-u*1.15f;r.run=run;return true;},12);
 int N=26;for(int i=0;i<N;i++)for(int q=-1;q<2;q+=2){F t=.25f+.74f*(i+(q>0?.25f:0))/N;V P,T,B,C;b.bei(t,P,T,B,C);F e=(t-.25f)/.75f;F l=s*.36f*powf(sinf(PI*powf(e,.72f)*.93f+.12f),.8f);V aus=nrm(z*(F)q+x*-.38f*(1-.2f*e));V auf=T;F w=s*.040f,j=U(-.12f,.12f);
  netz(14,4,[=](F u,F v){F a=u*(.95f+j);V m=P+aus*(l*sinf(a)/.95f*1.05f)+auf*(l*(.30f*u+.55f*u*u));F br=w*(1-.55f*u*u)*(1+.14f*sinf(u*55));return m+auf*((v-.5f)*2*br)+x*(-br*.9f*(v-.5f)*(v-.5f)*4);},
   [=](F u,F v,V p,V n,Fr&r){F po=powf(fabsf(sinf(u*PI*9)),6)*ss(.55f,.95f,v);r.a=mi(farbe,V(.85f,.78f,.70f),.65f*po+.12f);r.haut=.8f;r.eigen=.38f;r.glanz=.1f;r.e=licht*(.12f+1.5f*po);r.ph=ph-(t+.10f*u)*1.15f;r.run=run;return true;});}
 for(int i=0;i<6;i++){V P,T,B,C;F t=.32f+.13f*i;b.bei(t,P,T,B,C);leuchte(P-x*(.10f*s),licht,.030f*s*s,ph-t*1.15f,run);}}
// Bambuskoralle: verzweigte Aeste mit leuchtenden Polypen
static void ast(V p,V d,F l,F r,int t,F weg,V licht,F ph,int run,V eb){vector<V> c={p};V q=p,e=d;int n=4;for(int i=0;i<n;i++){e=nrm(e+V(U(-.16f,.16f),.10f,U(-.10f,.10f)));q=q+e*(l/n);c.push_back(q);}auto k=kurve(c,6);F r1=r*(t?.72f:.35f);F sd=U(0,9);
 rohr(k,[=](F u){return mi(r,r1,u)*(1+.18f*powf(fabsf(sinf(u*l*42+sd)),8));},[=](F u,F v,V p,V n,Fr&r_){F g=powf(fabsf(sinf(u*l*11+sd)),18);r_.a=mi(V(.62f,.55f,.48f),V(.22f,.13f,.10f),g);r_.haut=.35f;r_.eigen=.30f;r_.glanz=.12f;F o=punkt(u+sd,v,l*34,5,.42f);r_.e=licht*(1.5f*o*(t<4?1:.3f));r_.ph=ph-(weg+u*l)*.62f;r_.run=run;return true;},9);
 if(t<4&&U()<.8f)leuchte(q+V(0,0,-.05f),licht,.0062f,ph-(weg+l)*.62f,run);
 if(!t)return;int m=U()<.35f?3:2;for(int i=0;i<m;i++){F a=(i-(m-1)*.5f)*U(.55f,.85f)+U(-.12f,.12f);V s=kreuz(e,eb);V g=nrm(e*cosf(a)+s*sinf(a)+eb*U(-.28f,.28f));ast(q,g,l*U(.66f,.86f),r1,t-1,weg+l,licht,ph,run,eb);}}
static void koralle(F x,F z,F s,int t,V licht,F ph,int run){ast(V(x,boden(x,z)-.04f,z),V(U(-.1f,.1f),1,0),s,.034f*s/.42f,t,0,licht,ph,run,nrm(V(U(-.3f,.3f),0,-1)));}
// Roehrenschwaemme ohne Licht, Fuellung fuer den Boden
static void schwamm(F x,F z,F s){V fa=mi(V(.50f,.44f,.36f),V(.50f,.22f,.16f),U());int m=3+(int)(U()*5);for(int i=0;i<m;i++){F a=U(0,2*PI),q=U(.15f,.65f)*s;F X=x+cosf(a)*q,Z=z+sinf(a)*q;V f(X,boden(X,Z)-.06f*s,Z);V d=nrm(V(cosf(a)*.45f+U(-.2f,.2f),1,sinf(a)*.45f));F l=s*U(.7f,1.9f),r=s*U(.13f,.22f),sd=U(0,50);
 vector<V> c={f,f+d*(l*.5f)+V(U(-.1f,.1f)*s,0,0),f+d*l+V(0,.18f*l,0)};Bahn b(kurve(c,10));netz(44,30,[=](F u,F v){V P,T,N,B;F t=u<.8f?u/.8f:1-(u-.8f)*1.2f;b.bei(t,P,T,N,B);F w=v*2*PI;F R=r*(.62f+.45f*powf(t,.7f)+.10f*sinf(t*9+sd))*(u<.8f?1:.74f)*(1+.10f*sinf(w*3+sd+t*4)+.05f*sinf(w*8+t*20));return P+N*(cosf(w)*R)+B*(sinf(w)*R);},
  [=](F u,F v,V p,V n,Fr&r_){r_.a=fa*(.35f+.9f*fbm(p*(7/s),4))*(u<.8f?.35f+.65f*u/.8f:.25f);r_.haut=.3f;r_.eigen=.2f;return true;});}}
// Koerper aus Querschnitten entlang der x-Achse
struct Q5{F x,y,h,b,k;};                               // Lage, Hoehe, halbe Hoehe, halbe Breite, Kippung
static Q5 quer(const vector<Q5>&q,F u){F f=cl(u)*(q.size()-1);int i=min((int)f,(int)q.size()-2);f-=i;auto g=[&](F Q5::*m){F a=i?q[i-1].*m:2*q[0].*m-q[1].*m,b=q[i].*m,c=q[i+1].*m,d=i+2<(int)q.size()?q[i+2].*m:2*q[i+1].*m-q[i].*m;return .5f*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f*f*f);};return {g(&Q5::x),g(&Q5::y),max(g(&Q5::h),.001f),max(g(&Q5::b),.001f),g(&Q5::k)};}
static V ring(const Q5&q,F a){F y=cosf(a)*q.h,z=sinf(a)*q.b;return V(q.x-y*sinf(q.k),q.y+y*cosf(q.k),z);}
static void flosse(const K&k,V a0,V a1,V b0,V b1,int st,V fa,F bg,F al){ // Kante a0-a1 am Koerper, b0-b1 aussen, mit Strahlen
 netz(24,24,[=](F u,F v){V p=mi(mi(a0,a1,v),mi(b0,b1,v),u);F z=1-.12f*u*powf(fabsf(cosf(v*st*PI)),2);p=mi(mi(a0,a1,v),p,z);p.z+=bg*sinf(u*2.2f)*sinf(v*5+1)+.012f*u*sinf(v*st*2*PI);return k.w(p);},
  [=](F u,F v,V p,V n,Fr&r){F s=powf(fabsf(cosf(v*st*PI)),10);r.a=fa*(.55f+1.1f*s);r.al=al*(.35f+.65f*s)*(1-.35f*u);r.haut=.9f;r.eigen=.7f;r.glanz=.15f;return true;});}
static void auge(const K&k,V m,F r,V iris){V c=k.w(m);F R=r*k.s;netz(28,40,[=](F u,F v){F t=u*PI,a=v*2*PI;return c+V(sinf(t)*cosf(a),cosf(t),sinf(t)*sinf(a))*R;},[=](F u,F v,V p,V n,Fr&f){V w=nrm(c*-1+k.r(V(.35f,.1f,0))*1.2f);F q=dot(nrm(p-c),w);f.a=q>.86f?V(.004f,.004f,.006f):q>.60f?iris*(.7f+.3f*n3((p-c)*(60/R))):V(.02f,.02f,.03f);f.glanz=1.3f;f.eigen=1.2f;return true;});}

// Anglerfisch
static K kA;static V koeder;static vector<Q5> qA;
static void angler(){kA=achs(welt(430,655,4.55f),.92f,-.42f,.06f,0);const K&k=kA;
 qA={{-.02f,.02f,.05f,.05f,.45f},{.20f,.03f,.17f,.15f,.48f},{.43f,.075f,.255f,.27f,.72f},{.545f,.095f,.300f,.310f,.76f},{.52f,.085f,.355f,.355f,.70f},{.35f,.05f,.445f,.415f,.46f},{.10f,.03f,.500f,.43f,.18f},{-.16f,.02f,.455f,.38f,.05f},{-.42f,.02f,.330f,.26f,0},{-.64f,.03f,.195f,.135f,0},{-.80f,.04f,.125f,.07f,0},{-.92f,.04f,.105f,.03f,0}};
 netz(200,160,[&](F u,F v){Q5 q=quer(qA,u);F a=v*2*PI;V p=ring(q,a);F w=ss(.30f,.42f,u)*ss(1,.85f,u);F b=.020f*(fbm(V(p.x*7,p.y*7,p.z*7),4)-.5f)+.010f*(grat(V(p.x*15,p.y*15,p.z*15),3)-.4f);V r=nrm(V(0,cosf(a),sinf(a)));p=p+r*(b*w);
   p=p+r*(-.030f*expf(-powf((u-.47f)/.012f,2))*ss(-.3f,.4f,cosf(a+.5f))); // Kiemenfurche
   return k.w(p);},
  [&](F u,F v,V p,V n,Fr&r){bool in=u<.275f;F f=fbm(p*9,4);r.a=in?mi(V(.012f,.006f,.008f),V(.20f,.055f,.05f),ss(.10f,.27f,u)):mi(V(.060f,.042f,.036f),V(.20f,.135f,.10f),f);if(!in)r.a=r.a*(1+.6f*ss(.05f,-.6f,cosf(v*2*PI)));r.glanz=in?.35f:.30f;r.haut=.18f;r.eigen=in?.35f:.95f;return true;});
 // Zaehne am Rand des Mauls
 mt19937 g(4);auto R=[&](F a,F b){return uniform_real_distribution<F>(a,b)(g);};
 for(int e=0;e<2;e++)for(int i=0;i<30;i++){F a=(i+R(-.3f,.3f))/30*2*PI;F st=fabsf(cosf(a));if(st<.22f)continue;Q5 q=quer(qA,e?.262f:.285f);V b=ring(q,a);Q5 q2=q;V vor(cosf(.76f),sinf(.76f),0);V mitte(q.x,q.y,0);V ri=nrm(vor*.75f+nrm(mitte-b)*(.55f+R(0,.3f)));F l=(cosf(a)<0?.21f:.15f)*R(.45f,1.15f)*(e?.75f:1)*(.55f+.45f*st);F r=.011f+.028f*l;
  vector<V> c;for(int m=0;m<=8;m++){F t=m/8.f;c.push_back(k.w(b+ri*(l*t)+nrm(mitte-b)*(l*.22f*t*t)));}rohr(c,[=](F u){return r*kA.s*(1-u*.96f);},[](F u,F v,V p,V n,Fr&f){f.a=mi(V(.50f,.42f,.34f),V(.90f,.92f,.90f),u);f.haut=.5f;f.glanz=.7f;f.eigen=1.1f;return true;},8);}
 auge(k,V(.155f,.370f,-.295f),.036f,V(.35f,.42f,.40f));
 // Angel mit Koeder
 vector<V> c={V(.17f,.46f,0),V(.24f,.68f,-.02f),V(.44f,.90f,-.05f),V(.70f,.93f,-.08f),V(.88f,.78f,-.10f),V(.93f,.63f,-.10f)};for(auto&p:c)p=k.w(p);koeder=k.w(V(.935f,.575f,-.10f));auto b=kurve(c,14);
 rohr(b,[](F u){return .017f*(1-.55f*u)*kA.s;},[](F u,F v,V p,V n,Fr&f){f.a=V(.20f,.13f,.10f)*(.8f+.4f*sinf(u*140));f.haut=.5f;f.eigen=1.f;f.glanz=.3f;f.e=CYAN*(.35f*ss(.75f,1,u));f.ph=.12f;return true;},10);
 V kd=koeder;F s=k.s;netz(30,30,[=](F u,F v){F t=u*PI,a=v*2*PI,r=.062f*s*(1+.12f*sinf(a*5)*sinf(t));return kd+V(sinf(t)*cosf(a)*r,cosf(t)*r*1.18f,sinf(t)*sinf(a)*r);},[](F u,F v,V p,V n,Fr&f){f.a=V(.6f,.7f,.7f);F q=1-fre(p,n,1.2f);f.e=mi(CYAN*1.3f,V(1.5f,2.3f,2.4f),q);f.ph=0;return true;});
 leuchte(koeder+V(0,0,-.06f),CYAN,.60f,0,0);
 for(int i=0;i<9;i++){F a=i*.7f;vector<V> f;V p=kd+V(cosf(a)*.03f,-.05f,sinf(a)*.03f)*s,d(cosf(a)*.5f,-.6f,sinf(a)*.4f);for(int m=0;m<14;m++){f.push_back(p);d=nrm(d+V(R(-.3f,.3f),-.12f,0));p=p+d*(.015f*s);}rohr(f,[=](F u){return .0045f*s*(1-.6f*u);},[=](F u,F v,V p,V n,Fr&f){f.a=V(.4f,.5f,.5f);f.e=CYAN*(.9f*(1-u)+1.6f*ss(.88f,1,u));f.ph=-.18f*u;return true;},6);}}
static void anglerFlossen(){const K&k=kA;V f(.20f,.13f,.105f);
 flosse(k,V(-.44f,.32f,0),V(-.78f,.15f,0),V(-.66f,.62f,0),V(-1.02f,.34f,0),10,f,.03f,.85f);flosse(k,V(-.50f,-.27f,0),V(-.78f,-.08f,0),V(-.70f,-.50f,0),V(-1.0f,-.26f,0),6,f,.03f,.85f);
 flosse(k,V(-.90f,.145f,0),V(-.90f,-.065f,0),V(-1.34f,.34f,.03f),V(-1.34f,-.27f,.03f),9,f,.05f,.9f);flosse(k,V(-.14f,.06f,-.40f),V(-.17f,-.12f,-.385f),V(-.40f,.16f,-.56f),V(-.42f,-.22f,-.53f),11,f,.03f,.9f);}

// Leuchtkalmar: Kopf vorn bei +x, Mantelspitze bei -x
static void kalmar(V o,F s,F dreh,F neig,F roll,F ph){K k=achs(o,s,dreh,neig,roll);int sd=U(0,999);
 vector<Q5> q={{-1.0f,0,.004f,.004f,0},{-.86f,0,.060f,.060f,0},{-.62f,0,.120f,.122f,0},{-.34f,0,.158f,.160f,0},{-.08f,0,.166f,.168f,0},{.05f,0,.160f,.162f,0},{.07f,0,.120f,.122f,0},{.10f,0,.100f,.108f,0},{.20f,0,.118f,.130f,0},{.30f,0,.100f,.112f,0},{.38f,0,.062f,.070f,0}};
 V rot(.42f,.135f,.10f);netz(110,64,[&](F u,F v){return k.w(ring(quer(q,u),v*2*PI));},[&](F u,F v,V p,V n,Fr&r){F fl=ss(.52f,.70f,n3(V(u*70,v*46,sd)));F ba=ss(.2f,-.7f,cosf(v*2*PI));r.a=mi(V(.60f,.44f,.40f),rot,.35f+.6f*fl)*(1-.35f*ba);r.haut=.55f;r.glanz=.45f;r.eigen=1.f;F z=punkt(u,v,46,30,.30f)*(n3(V(floorf(u*46),floorf(v*30),sd))>.38f?1:0);r.e=BLAU*(1.9f*z*(.18f+.82f*ba));r.ph=ph+u*.9f;r.run=1;return true;});
 for(int e=-1;e<2;e+=2)auge(k,V(.20f,.015f,.118f*e),.056f,V(.45f,.52f,.55f));
 for(int i=0;i<8;i++){F a=(i+.5f)/8*2*PI;vector<V> c;V p(.36f,cosf(a)*.045f,sinf(a)*.05f),d=nrm(V(1,cosf(a)*.55f,sinf(a)*.55f));F l=.56f*U(.85f,1.1f),w=U(0,6);for(int m=0;m<=30;m++){c.push_back(k.w(p));F t=m/30.f;d=nrm(d+V(.02f,-cosf(a)*.045f+.05f*sinf(t*7+w),-sinf(a)*.045f+.03f*cosf(t*6+w)));p=p+d*(l/30);}
  bool sp=(i==3||i==4);rohr(c,[=](F u){return k.s*(.026f*(1-.82f*u)+(sp?.010f*expf(-powf((u-.95f)/.05f,2)):0));},[=](F u,F v,V p,V n,Fr&r){r.a=mi(V(.55f,.38f,.34f),rot,.5f+.5f*sinf(u*60));r.haut=.6f;r.eigen=1;r.glanz=.35f;r.e=BLAU*(.8f*punkt(u,v,20,3,.3f)*.6f);if(sp){F t=ss(.86f,.90f,u);r.e=r.e+V(.7f,1.5f,2.6f)*t;}r.ph=ph+.95f+u*.1f;r.run=1;return true;},9);if(sp)leuchte(c[28],BLAU,.060f*s,ph+1.05f,1);}
 leuchte(k.w(V(-.2f,-.26f,0)),BLAU,.020f*s,ph+.45f,1);leuchte(k.w(V(-.6f,-.24f,0)),BLAU,.014f*s,ph+.2f,1);}
struct Kal{V o;F s,d,n,r,p;};static const vector<Kal> kal={{welt(1575,655,5.2f),.62f,2.75f,.34f,.35f,.0f},{welt(1770,470,6.6f),.60f,2.65f,.42f,.2f,.36f},{welt(1405,795,6.4f),.56f,2.9f,.25f,.5f,.66f}};
static void kalmarFlossen(){for(auto&a:kal){K k=achs(a.o,a.s,a.d,a.n,a.r);for(int e=-1;e<2;e+=2)netz(26,40,[=](F u,F v){F x=-.98f+.60f*v;F b=.34f*powf(sinf(PI*powf(v,.62f)),.75f);F m=.02f+.125f*powf(v,.7f);return k.w(V(x-.10f*u,.03f+.05f*sinf(u*2.4f+v*5),e*(m+b*u)));},[=](F u,F v,V p,V n,Fr&r){r.a=V(.62f,.36f,.32f);r.al=.62f*(1-.55f*u)+.2f*ss(.9f,1,u);r.haut=.9f;r.eigen=1;r.glanz=.3f;return true;});}}

// Laternenfische
struct La{V o;F s,d,n,p;};static vector<La> lat;
static void laterne(const La&a){K k=achs(a.o,a.s,a.d,a.n,0);vector<Q5> q={{.50f,-.01f,.012f,.010f,0},{.46f,0,.070f,.045f,0},{.36f,.005f,.125f,.075f,0},{.20f,.01f,.150f,.085f,0},{0,.01f,.140f,.075f,0},{-.20f,.01f,.100f,.050f,0},{-.38f,.01f,.055f,.026f,0},{-.50f,.01f,.045f,.010f,0}};
 netz(60,40,[&](F u,F v){return k.w(ring(quer(q,u),v*2*PI));},[&](F u,F v,V p,V n,Fr&r){F c=cosf(v*2*PI);F sch=.75f+.35f*sinf(u*120+(((int)(v*40))&1)*PI);r.a=mi(V(.60f,.62f,.62f),V(.13f,.15f,.18f),ss(-.1f,.8f,c))*sch;r.glanz=.8f;r.haut=.2f;r.eigen=1.f;F z=0;F lv=fabsf(v-.5f)*2;for(int j=0;j<2;j++){F du=u*22-floorf(u*22)-.5f,dv=(lv-(j?.20f:.44f))*9;z+=expf(-(du*du*16+dv*dv*5));}r.e=V(.35f,.95f,1.f)*(1.9f*z*ss(.12f,.2f,u)*ss(.95f,.85f,u));r.ph=a.p+u*.35f;r.run=1;return true;});
 for(int e=-1;e<2;e+=2)auge(k,V(.375f,.035f,.062f*e),.050f,V(.5f,.6f,.6f));leuchte(k.w(V(.05f,-.22f,-.08f)),V(.2f,.75f,1),.010f*a.s,a.p+.15f,1);}
static void laternenFlossen(){V f(.45f,.48f,.5f);for(auto&a:lat){K k=achs(a.o,a.s,a.d,a.n,0);flosse(k,V(-.48f,.05f,0),V(-.48f,.0f,0),V(-.74f,.19f,0),V(-.60f,.03f,0),5,f,.01f,.8f);flosse(k,V(-.48f,.02f,0),V(-.48f,-.03f,0),V(-.60f,-.01f,0),V(-.74f,-.17f,0),5,f,.01f,.8f);flosse(k,V(.10f,.15f,0),V(-.12f,.12f,0),V(.0f,.28f,0),V(-.18f,.17f,0),6,f,.01f,.7f);flosse(k,V(-.08f,-.12f,0),V(-.30f,-.07f,0),V(-.16f,-.22f,0),V(-.35f,-.11f,0),6,f,.01f,.7f);flosse(k,V(.18f,-.05f,-.08f),V(.17f,-.09f,-.07f),V(-.02f,-.13f,-.13f),V(.0f,-.19f,-.12f),4,f,.01f,.8f);}}

// Kronenqualle (Atolla): Lichtring laeuft um den Schirm
static void krone(V o,F s,F dreh,F neig,F roll,F ph,int seed){K k=achs(o,s,dreh,neig,roll);const int N=22;mt19937 g(seed);auto R=[&](F a,F b){return uniform_real_distribution<F>(a,b)(g);};
 auto form=[=](F u,F v,F in){F a=v*2*PI;F lp=.5f+.5f*cosf(a*N);F lh=.5f+.5f*cosf(a*N*2);F r,y;
  if(u<.5f){F t=u/.5f;r=.60f*sinf(t*PI*.5f);y=.40f*cosf(t*PI*.5f)+.10f;}
  else if(u<.60f){F t=(u-.5f)/.1f;r=.60f+.05f*t;y=.10f-.09f*sinf(t*PI)-.05f*t;}
  else if(u<.82f){F t=(u-.6f)/.22f;r=.65f+.20f*t;y=.05f+(.052f*powf(lp,.6f))*sinf(t*PI*.86f+.1f)-.085f*t*t;}
  else{F t=(u-.82f)/.18f;r=.85f+.20f*t*(.62f+.38f*powf(lh,.45f));y=-.035f-.14f*t-.12f*t*t+.03f*lp*(1-t);}
  r*=1+.015f*sinf(a*3+seed);return V(r*cosf(a)*(1-in*.05f),y*(1-in*.25f)-in*.05f,r*sinf(a)*(1-in*.05f));};
 // Tentakel hinter dem Schirm zuerst
 for(int i=0;i<N;i++){F a=(i+.5f)/N*2*PI;bool lang=i==(seed==1?13:5);F l=lang?3.3f:R(.75f,1.25f);vector<V> c;V p(.86f*cosf(a),-.05f,.86f*sinf(a)),d=nrm(V(cosf(a),.10f,sinf(a)));F w=R(0,6);int n=lang?120:44;V zug=k.r(V(1,0,0));(void)zug;
  for(int m=0;m<=n;m++){c.push_back(k.w(p));F t=(F)m/n;d=nrm(d+V(lang?-.020f:0,-.050f*(1-.5f*t)*(lang?.35f:1),0)*(44.f/n*1.1f)+V(sinf(t*(lang?13:6)+w),cosf(t*(lang?11:7)+w*2)*.8f,cosf(t*6+w))*(lang?.045f:.050f));p=p+d*(l/n);}
  rohr(c,[=](F u){return s*(lang?.030f:.021f)*(1-.72f*u);},[=](F u,F v,V p,V n,Fr&r){r.a=mi(V(.62f,.08f,.07f),V(.75f,.32f,.26f),.5f+.5f*sinf(u*l*70));r.al=.55f+.35f*fre(p,n,1.5f);r.haut=.9f;r.eigen=1.2f;r.glanz=.35f;r.e=BLAU*((.10f+.30f*fre(p,n,2))*(1-u)*(lang?.9f:1.f));r.ph=ph+a/(2*PI)*2-u*l*.55f;return true;},10);}
 for(int lage=1;lage>=0;lage--){
  if(!lage)netz(60,90,[=](F u,F v){F a=v*2*PI,t=u*PI;F r=.40f*sinf(t)*(1+.17f*cosf(a*4));return k.w(V(r*cosf(a),.08f+.13f*cosf(t),r*sinf(a)));},[=](F u,F v,V p,V n,Fr&r){r.a=V(.50f,.030f,.030f)*(.6f+.8f*fbm(p*(9/s),3));r.al=.62f;r.haut=.7f;r.eigen=1.2f;r.glanz=.2f;return true;});
  netz(190,22*28,[=](F u,F v){return k.w(form(u,v,lage));},[=](F u,F v,V p,V n,Fr&r){F a=v*2*PI;F lp=.5f+.5f*cosf(a*N);F f=fre(p,n,2.f);F rad=powf(.5f+.5f*cosf(a*N*3),3);F fk=fbm(p*(16/s),3);
   V rt=u<.5f?mi(V(.60f,.07f,.06f),V(.85f,.34f,.28f),.55f*rad*(u/.5f)):u<.6f?V(.42f,.03f,.03f):mi(V(.75f,.16f,.12f),V(.95f,.55f,.45f),.6f*powf(lp,3));r.a=rt*(.65f+.6f*fk);
   r.al=(u<.5f?.26f+.12f*rad:u<.6f?.55f:u<.82f?.36f+.22f*(1-lp):.28f+.3f*ss(.97f,1,u))+.42f*f;if(lage)r.al*=.75f;r.haut=.8f;r.eigen=1.45f;r.glanz=.75f;
   F ri=expf(-powf((u-.555f)/.026f,2)),sp=powf(lp,9)*ss(.56f,.62f,u)*ss(.99f,.74f,u),st=powf(.5f+.5f*cosf(a*N),30)*ss(.16f,.5f,u)*ss(.56f,.5f,u);
   r.e=(BLAU*(1.45f*ri+.95f*sp+.42f*st)+V(.5f,.9f,1.2f)*(.75f*ri*ri*ri))*(lage?.35f:1.f);r.ph=ph+a/(2*PI)*2-(u-.55f)*.7f;return true;});}}
static void kroneLicht(V o,F s,F dreh,F neig,F roll,F ph){K k=achs(o,s,dreh,neig,roll);for(int i=0;i<16;i++){F a=i/16.f*2*PI;leuchte(k.w(V(.68f*cosf(a),.10f,.68f*sinf(a))),BLAU,.021f*s*s,ph+a/PI,0);}}

// Staatsqualle: Schwimmglocken, dann Stamm mit vielen Einzeltieren und Fangfaeden
static vector<V> staat;static void staatLicht(){staat=kurve({welt(1010,85,8.6f),welt(880,60,8.4f),welt(735,85,8.1f),welt(630,165,7.7f),welt(625,270,7.3f),welt(715,335,7.1f),welt(815,310,7.3f),welt(810,225,7.8f),welt(690,195,8.3f),welt(520,245,8.6f),welt(350,335,8.8f),welt(165,330,9.0f),welt(20,245,9.2f),welt(-90,215,9.4f)},40);int n=staat.size();for(int i=90;i<n;i+=12)leuchte(staat[i]+V(0,-.06f,-.05f),TUERK,.017f,-(F)i/n*4.5f,1);}
static void staatsqualle(){Bahn b(staat);int n=staat.size();mt19937 g(8);auto R=[&](F a,F c){return uniform_real_distribution<F>(a,c)(g);};
 auto glas=[&](V m,V ax,V se,F r,F l,F ph,F st){V z=kreuz(ax,se);netz(20,22,[=](F u,F v){F t=u*PI,a=v*2*PI;F q=r*powf(max(sinf(t),0.f),.7f)*(1+.10f*cosf(a*4));return m+ax*(-cosf(t)*l)+se*(q*cosf(a))+z*(q*sinf(a));},[=](F u,F v,V p,V nn,Fr&f){F e=fre(p,nn,1.6f);f.a=V(.55f,.80f,.88f);f.al=.07f+.50f*e;f.haut=.9f;f.eigen=1.1f;f.glanz=.9f;f.e=TUERK*(st*(.05f+.45f*e));f.ph=ph;f.run=1;return true;});};
 for(int i=n-1;i>=0;i--){F u=(F)i/(n-1),ph=-u*4.5f;V P,T,N,B;b.bei(u,P,T,N,B);
  if(u<.17f){if(i%7==0)for(int q=-1;q<2;q+=2){V ax=nrm(N*.0f+B*(F)q*.9f+T*-.45f);glas(P+ax*.115f,ax,T,.085f,.120f,ph,.45f);}}
  else{F gr=1-.45f*u;if(i%3==0){V ab=nrm(V(0,-1,0)+T*R(-.4f,.4f)+V(0,0,R(-.5f,.5f)));F l=.080f*gr*R(.7f,1.2f);glas(P+ab*(l*.8f),ab,nrm(kreuz(ab,V(.2f,.1f,1))),l*.42f,l,ph,.8f);
    vector<V> c={P,P+ab*(l*.7f),P+ab*(l*1.35f)+V(R(-.01f,.01f),0,0)};rohr(kurve(c,6),[=](F t){return .012f*gr*(.6f+.9f*sinf(t*PI));},[=](F t,F v,V p,V nn,Fr&f){f.a=V(.95f,.42f,.16f);f.al=.85f;f.haut=.9f;f.eigen=1.4f;f.e=TUERK*(1.5f*ss(.72f,1,t));f.ph=ph;f.run=1;return true;},8);
    vector<V> f;V p=P+ab*(l*1.3f),d(0,-1,0);F w=R(0,6),L=R(.25f,.95f)*gr;for(int m=0;m<=26;m++){f.push_back(p);d=nrm(V(.22f*sinf(m*.21f+w)+.10f,-1,.1f*cosf(m*.3f+w)));p=p+d*(L/26);}rohr(f,[](F){return .0042f;},[=](F t,F v,V p,V nn,Fr&f){f.a=V(.6f,.75f,.8f);f.al=.38f*(1-.7f*t);f.haut=1;f.eigen=1;f.e=TUERK*((.10f+.75f*powf(fabsf(sinf(t*L*38)),14))*(1-.6f*t));f.ph=ph-t*L*.8f;f.run=1;return true;},5);}}}
 rohr(staat,[](F u){return .013f*(1-.4f*u);},[](F u,F v,V p,V nn,Fr&f){f.a=V(.85f,.65f,.55f);f.al=.7f;f.haut=.9f;f.eigen=1.2f;f.e=TUERK*.22f;f.ph=-u*4.5f;f.run=1;return true;},8);
 V q=staat[0];glas(q+V(.05f,.02f,0),nrm(staat[0]-staat[4]),V(0,1,0),.03f,.055f,0,.4f);}

// Feuerwalze: Roehre aus vielen kleinen Tieren, Lichtwelle laeuft durch
static const V fw0=welt(1520,215,15.f),fw1=welt(1815,95,17.f);
static void walzeLicht(){for(int i=0;i<9;i++)leuchte(mi(fw0,fw1,i/8.f)+V(0,0,-.45f),V(.15f,.80f,1),.060f,-(i/8.f)*1.6f,0);}
static void walze(){vector<V> c={fw0,mi(fw0,fw1,.33f)+V(0,.20f,0),mi(fw0,fw1,.66f)+V(0,.10f,0),fw1};Bahn b(kurve(c,30));
 auto tier=[](F u,F v){F a=u*62,q=v*26,m=0;int I=floorf(a),J=floorf(q);for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){int y=((J+j)%26+26)%26;F x=I+i+.15f+.7f*h3(I+i,y,1)-a,z=J+j+.15f+.7f*h3(I+i,y,2)-q;m=max(m,expf(-(x*x+z*z)*7)*(.35f+.65f*h3(I+i,y,3)));}return m;};
 for(int in=1;in>=0;in--)netz(150,90,[&](F u,F v){V P,T,N,B;b.bei(u,P,T,N,B);F r=.40f*powf(ss(-.05f,.35f,u),.6f)*(1-.12f*u)*(in?.72f:1)*(1+.05f*sinf(u*13));F a=v*2*PI;return P+N*(cosf(a)*r)+B*(sinf(a)*r);},
  [=](F u,F v,V p,V n,Fr&r){F z=tier(u,v),f=fre(p,n,1.8f);r.a=mi(V(.55f,.34f,.36f),V(.90f,.78f,.70f),z);r.al=(.07f+.34f*f+.40f*z)*(in?.5f:1);r.haut=.9f;r.eigen=.9f;r.glanz=.4f;r.e=V(.16f,.85f,1.f)*((.05f+1.7f*z+.22f*f)*(in?.35f:1));r.ph=-u*1.6f;return true;});}

// ---------- Aufstellung ----------
static const V KR=welt(1255,345,4.7f),KR2=welt(330,95,11.f);
static void feste(){
 kroneLicht(KR,.98f,.35f,.30f,-.62f,0);kroneLicht(KR2,.95f,-.3f,-.25f,-.45f,.4f);staatLicht();walzeLicht();angler();for(auto&a:kal)kalmar(a.o,a.s,a.d,a.n,a.r,a.p);
 mt19937 g(21);auto R=[&](F a,F b){return uniform_real_distribution<F>(a,b)(g);};for(int i=0;i<19;i++){F a=R(0,2*PI),q=sqrtf(R(0,1));lat.push_back({welt(1060+q*cosf(a)*255-q*sinf(a)*60,610+q*sinf(a)*78+q*cosf(a)*26,R(7.6f,13.f)),R(.44f,.66f),PI+R(-.35f,.35f),R(-.16f,.10f),R(0,1)});}for(auto&a:lat)laterne(a);
 V ro(.62f,.17f,.15f),or_(.70f,.33f,.13f),vi(.45f,.20f,.42f);
 struct Sf{F px,z,s,d,n;V f,l;F p;};for(auto&a:vector<Sf>{{1165,4.45f,1.06f,.5f,.8f,ro,GRUEN,0},{1075,4.75f,.72f,2.6f,.9f,or_,GRUEN,.2f},{1245,5.0f,.62f,.2f,1.2f,vi,TUERK,.45f},{742,5.0f,.92f,2.8f,.8f,or_,TUERK,.6f},{668,5.5f,.58f,.3f,1.1f,ro,GRUEN,.8f},{1640,4.8f,.84f,2.7f,.9f,ro,TUERK,.3f},{1705,5.5f,.60f,.4f,.8f,or_,GRUEN,.55f},{905,7.6f,.74f,.6f,.8f,vi,GRUEN,.1f},{945,8.3f,.95f,2.5f,.7f,or_,TUERK,.7f},{560,8.6f,.80f,.6f,.8f,ro,GRUEN,.35f},{1345,9.6f,1.0f,.6f,.8f,ro,TUERK,.9f},{1390,10.4f,.72f,2.6f,.9f,vi,TUERK,.1f},{760,11.5f,1.f,2.6f,.8f,or_,GRUEN,.5f},{1120,12.5f,.9f,.5f,.8f,ro,GRUEN,.65f}}){F x=(a.px-960)/1000*a.z;seefeder(V(x,boden(x,a.z),a.z),a.s,a.d,a.n,a.f,a.l,a.p,0);}
 struct Ko{F px,z,s;int t;V l;F p;};for(auto&a:vector<Ko>{{1770,5.1f,.42f,5,BLAU,.1f},{60,4.3f,.36f,5,BLAU,.5f},{1850,6.9f,.46f,5,CYAN,.3f},{240,7.4f,.50f,5,CYAN,.8f},{1590,8.6f,.46f,5,BLAU,.6f},{470,9.6f,.52f,5,BLAU,.2f},{1430,12.f,.55f,4,CYAN,.4f}})koralle((a.px-960)/1000*a.z,a.z,a.s,a.t,a.l,a.p,0);
 for(int i=0;i<20;i++){F z=U(5.0f,12),px=U(0,1920);schwamm((px-960)/1000*z,z,U(.10f,.24f)*(1+.03f*z));}}
static void klare(){walze();krone(KR2,.95f,-.3f,-.25f,-.45f,.4f,2);staatsqualle();laternenFlossen();kalmarFlossen();krone(KR,.98f,.35f,.30f,-.62f,0,1);anglerFlossen();}
