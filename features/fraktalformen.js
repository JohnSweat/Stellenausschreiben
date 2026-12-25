/* Weitere Formen fuer den endlosen Flug (features/fraktalflug.js). Laeuft auch per file://.
   Jede Form ist um ihr Ziel genau selbstaehnlich: Mal "lupe.faktor" (Drehstreckung) ergibt dasselbe Bild.
   Darum rechnet der Shader immer in derselben Groessenordnung, egal wie tief der Flug schon ist.
   - rational: Einzugsgebiete und Julia-Mengen rationaler Abbildungen. Um einen abstossenden Punkt kehrt das Bild
     nach "periode" Schritten wieder; "reihe" ist die Potenzreihe, die das genau beschreibt (Poincare-Funktion).
   - kugeln: Kreispackung um die Coxeter-Spirale (jeder Kreis beruehrt die drei davor).
   - kristalle: Sierpinski-Dreieck, die Loecher sind geschliffene Dreiecke.
   Die Bilddaten baut hintergrund/quelle/formen.py. */
(function(){
  'use strict';
  const KOPF=`#version 300 es
    precision highp float;precision highp int;
    in vec2 u;out vec4 o;
    uniform vec2 halb,skala;uniform float pixel,dichte,versatz;
    vec2 mal(vec2 a,vec2 b){return vec2(a.x*b.x-a.y*b.y,a.x*b.y+a.y*b.x);}
    vec2 durch(vec2 a,vec2 b){return vec2(dot(a,b),a.y*b.x-a.x*b.y)/dot(b,b);}
    vec2 richtung(vec2 a){return a/max(length(a),1e-30);}
    // phase: Stelle im Farblauf; rand: Abstand zum Rand in Bildpunkten; neigung: fuer das Relief
    struct Stelle{float phase,rand;vec2 neigung;};
    const Stelle LEER=Stelle(0.,0.,vec2(0.));`;
  const FUSS=`
    void main(){
      Stelle s=form(mal(u*vec2(1.,-1.)*halb,skala),pixel*skala);
      if(!(s.rand>0.)){o=vec4(.5,.5,0.,.5);return;}
      float nah=s.rand/(s.rand+.55),f=6.2831853*(s.phase+versatz);
      vec2 n=mal(s.neigung,vec2(skala.x,-skala.y)/length(skala));
      o=vec4(vec2(cos(f),sin(f))*nah*.5+.5,nah,dot(n,vec2(-.6,.8))*nah*.5+.5);
    }`;
  const FORMEN={
    rational:`
      uniform vec2 reihe[20],lambda,faktor;uniform float radius;uniform int newton,grad,periode;
      vec2 hoch(vec2 z,int n){vec2 r=vec2(1.,0.);for(int i=0;i<n;i++) r=mal(r,z);return r;}
      // g: Wert durch Ableitung, L: -log des Betrags. Bekannte Abstandsformel fuer schnell anziehende Punkte
      Stelle ziel(float n,float grad,vec2 g,float L,float zusatz){return Stelle(dichte*(n-log(L/4.6051702)/log(grad))+zusatz,2.*length(g)*L,richtung(g));}
      Stelle form(vec2 w,vec2 dw){
        int n=0;float G=float(grad);
        for(int i=0;i<30&&dot(w,w)>radius*radius;i++){w=durch(w,faktor);dw=durch(dw,faktor);n-=periode;}
        vec2 z=reihe[19],e=vec2(0.);
        for(int i=18;i>=0;i--){e=mal(e,w)+z;z=mal(z,w)+reihe[i];}
        e=mal(e,dw);
        for(int i=0;i<200;i++,n++){
          vec2 v=hoch(z,grad-1),zn=mal(v,z);
          if(newton==0){          // z^n + lambda/z^n
            if(dot(z,z)>1e4) return ziel(float(n),G,durch(z,e),.5*log(dot(z,z)),0.);
            vec2 r=durch(lambda,zn);e=mal(e,durch(G*(zn-r),z));z=zn+r;continue;
          }
          float q=(G-1.)/(2.*G);vec2 a=(zn-vec2(1.,0.))*q;      // Newton-Verfahren fuer z^n = 1; q macht die Naeherung genau quadratisch
          if(dot(a,a)<1e-4) return ziel(float(n),2.,-durch(a,mal(v,e)*G*q),-.5*log(dot(a,a)),atan(z.y,z.x)/6.2831853);
          if(dot(z,z)>1e8/G){z*=(G-1.)/G;e*=(G-1.)/G;continue;} // weit draussen; sonst laufen die Potenzen ueber
          e=mal(e,durch((G-1.)*(zn-vec2(1.,0.)),G*mal(v,z)));z=durch((G-1.)*zn+vec2(1.,0.),G*v);
        }
        return LEER;
      }`,
    kugeln:`
      uniform vec2 faktor;uniform float mitte;
      // Glied n der Spirale: Mitte und Radius
      vec3 glied(int n){float a=atan(faktor.y,faktor.x)*float(n),r=pow(length(faktor),float(n));return vec3(mitte*r*vec2(cos(a),sin(a)),r);}
      vec2 loese(vec2 a,vec2 b,vec2 r){return vec2(r.x*b.y-r.y*a.y,a.x*r.y-b.x*r.x)/(a.x*b.y-a.y*b.x);}
      bool imKreis(vec2 w,vec3 c){vec2 d=w-c.xy;return dot(d,d)<=c.z*c.z;}
      // Liegt w im Kreis durch die drei Beruehrpunkte? Seine Mitte hat gleiche Potenz zu a, b und c.
      bool imZwickel(vec2 w,vec3 a,vec3 b,vec3 c){
        vec2 p=b.xy-a.xy,q=c.xy-a.xy,m=loese(p,q,.5*vec2(dot(p,p)-b.z*b.z+a.z*a.z,dot(q,q)-c.z*c.z+a.z*a.z)),d=w-a.xy-m;
        return dot(d,d)<dot(m,m)-a.z*a.z;
      }
      // Kreis zwischen drei Kreisen, die sich beruehren (Satz von Descartes)
      vec3 fuelle(vec3 a,vec3 b,vec3 c){
        vec3 k=1./vec3(a.z,b.z,c.z);float r=1./(k.x+k.y+k.z+2.*sqrt(k.x*k.y+k.y*k.z+k.z*k.x)),s=(a.z+r)*(a.z+r);
        vec2 p=b.xy-a.xy,q=c.xy-a.xy;
        return vec3(a.xy+loese(p,q,.5*vec2(dot(p,p)+s-(b.z+r)*(b.z+r),dot(q,q)+s-(c.z+r)*(c.z+r))),r);
      }
      Stelle kugel(vec2 w,float punkt,vec3 c){
        vec2 d=(w-c.xy)/c.z;float t=dot(d,d);
        return Stelle(dichte*log2(c.z)+.55*t,(1.-sqrt(t))*c.z/punkt*2.,d*1.4);
      }
      Stelle form(vec2 w,vec2 dw){
        float punkt=length(dw);int mittel=int(floor(log(max(length(w),1e-20))/log(length(faktor))));
        for(int n=mittel-3;n<=mittel+5;n++){vec3 c=glied(n);if(imKreis(w,c)) return kugel(w,punkt,c);}
        for(int n=mittel-5;n<=mittel+4;n++) for(int t=1;t<3;t++){
          vec3 a=glied(n),b=glied(n+t),c=glied(n+3);
          if(!imZwickel(w,a,b,c)) continue;
          for(int i=0;i<40;i++){
            vec3 d=fuelle(a,b,c);
            if(imKreis(w,d)) return kugel(w,punkt,d);
            if(d.z<punkt*.2) return LEER;
            if(imZwickel(w,a,b,d)) c=d;else if(imZwickel(w,b,c,d)) a=d;else b=d;
          }
        }
        return LEER;
      }`,
    kristalle:`
      uniform vec3 ziel;uniform float grob;
      Stelle form(vec2 w,vec2 dw){
        // Abstaende zu den drei Seiten, Summe 1. "grob": so viel groesser als die Sicht ist das aeusserste Dreieck
        const mat3x2 NORMALEN=mat3x2(0.,1.,-.8660254,-.5,.8660254,-.5);
        vec3 b=ziel+(w*NORMALEN)/grob;float seite=grob/length(dw);
        for(int i=0;i<40;i++){
          if(min(b.x,min(b.y,b.z))<0.) return LEER;
          vec3 gross=step(vec3(.5),b);
          if(dot(gross,vec3(1.))<.5){          // Loch: Dreieck auf der Spitze, drei Facetten
            vec3 r=.5-b;float t=min(r.x,min(r.y,r.z));
            vec3 g=clamp(1.-(r-t)*seite,0.,1.);   // am Grat ueber einen Bildpunkt mischen, sonst entstehen Treppen
            return Stelle(dichte*float(i)+1.6*t,t*seite*2.,NORMALEN*g/(g.x+g.y+g.z)*.9);
          }
          b=2.*b-gross;seite*=.5;
          if(seite<.3) return LEER;
        }
        return LEER;
      }`
  };

  /* Groesse und Farbversatz fuer eine Tiefe, zurueckgeholt in den Bereich lupe.von bis lupe.von*|faktor|. */
  function normiere(tiefe,lupe){
    const [x,y]=lupe.faktor,betrag=Math.log(Math.hypot(x,y)),runden=Math.ceil((Math.log(lupe.von)+tiefe*Math.LN2)/betrag);
    const r=Math.exp(runden*betrag-tiefe*Math.LN2),w=runden*Math.atan2(y,x);
    return {skala:[r*Math.cos(w),r*Math.sin(w)],versatz:(runden*lupe.phase)%1};
  }
  /* Setzt alle festen Werte der Form. Ganzzahlige Namen stehen in bild.ganz, alles andere in bild.werte. */
  function setzeWerte(gl,orte,bild){
    const setze=[null,'uniform1fv','uniform2fv','uniform3fv'];
    for(const [name,wert] of Object.entries(bild.ganz)) gl.uniform1i(orte[name],wert);
    for(const [name,{teile,zahlen}] of Object.entries(bild.werte)) gl[setze[teile]](orte[name],zahlen);
    gl.uniform1f(orte.dichte,bild.dichte);
  }
  window.ccFormen={
    normiere,
    art(bild){
      if(!Object.hasOwn(FORMEN,bild.form)) throw new Error('Unbekannte Form: '+bild.form);
      return {
        fragment:KOPF+FORMEN[bild.form]+FUSS,
        namen:['halb','skala','pixel','dichte','versatz',...Object.keys(bild.ganz),...Object.keys(bild.werte)],
        schichten:stufe=>[{tiefe:stufe,anteil:1}],
        richteEin:(gl,orte)=>setzeWerte(gl,orte,bild),
        setzeSchicht(gl,orte,a,{tiefe}){
          const {skala,versatz}=normiere(tiefe,bild.lupe);
          gl.uniform2fv(orte.halb,a.halb);gl.uniform1f(orte.pixel,2*a.halb[0]/a.breite);gl.uniform2fv(orte.skala,skala);gl.uniform1f(orte.versatz,versatz);
        }
      };
    }
  };
})();
