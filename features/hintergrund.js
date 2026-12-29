/* Animierter Hintergrund mit reinem Colour Cycling. Laeuft auch per file://.
   Jeder Bildpunkt behaelt seinen Platz und seine feste Stelle in der Farbtabelle.
   Pro Bild dreht sich nur die Farbtabelle. Nichts wandert, nichts wird neu gemalt.
   Ausnahme: Die Fraktal-Fluege (goldspirale.js bis kristalle.js, Liste FRAKTALE) bewegen sich wirklich, siehe fraktalflug.js und fraktalformen.js.
   Zwei Arten von Bilddaten in window.CC_BILDER:
   - Pixelbild (strand.js): eine Farbnummer je Pixel, 2D-Canvas.
   - glattes Bild (qualle.js): Grundfarbe plus Stelle in zwei Farblaeufen, WebGL.
     Mit "licht" (rifftag.js, riffnacht.js) faerbt der Farblauf das Licht ueber dem Grundbild.
     Mit "film" ist die ganze Farbe Farblauf: Stelle = Dicke der Haut (seifenhaut.js).
   Ein Bild kann mehrere Stimmungen haben (hell, dunkel). */
(function(){
  'use strict';
  async function entpacken(b64){
    const roh=Uint8Array.from(atob(b64),c=>c.charCodeAt(0));
    const strom=new Blob([roh]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
    return new Uint8Array(await new Response(strom).arrayBuffer());
  }
  /* Gemeinsamer Takt: ruft schritt(zeit, dt) hoechstens fps-mal pro Sekunde auf, Pause im verdeckten Tab. */
  function taktgeber(opt,schritt,bewegt){
    let zeit=0,letzte=0,rf=0,an=false,tot=false,lief=false;
    function lauf(jetzt){
      if(!an) return;
      rf=requestAnimationFrame(lauf);
      const dt=jetzt-letzte;
      if(dt<1000/opt.fps-4) return;
      letzte=jetzt;zeit+=Math.min(dt,200)/1000*(opt.tempo||1);schritt(zeit,dt);
    }
    const u={
      zeit:()=>zeit,laeuft:()=>an,
      pause(){an=false;cancelAnimationFrame(rf);},
      weiter(){if(!bewegt||an||tot||document.hidden) return;an=true;letzte=performance.now();rf=requestAnimationFrame(lauf);},
      stopp(){u.pause();tot=true;document.removeEventListener('visibilitychange',sicht);}
    };
    function sicht(){if(document.hidden){lief=an;u.pause();}else if(lief) u.weiter();}
    document.addEventListener('visibilitychange',sicht);
    if(!matchMedia('(prefers-reduced-motion:reduce)').matches) u.weiter();
    return u;
  }
  /* Vorschau: zeigt die laufende Farbtabelle auf einer zweiten Canvas (opt.palette, Klasse "an"). */
  function zeigeFarben(opt,rgba,b){
    const c=opt.palette;if(!c||!c.classList.contains('an')) return;
    const h=Math.ceil(rgba.length/4/b),d=new ImageData(b,h);d.data.set(rgba);
    if(c.width!==b||c.height!==h){c.width=b;c.height=h;}
    c.getContext('2d').putImageData(d,0,0);
  }
  /* Glattes Bild (WebGL). Jeder Bildpunkt hat eine feste Grundfarbe und eine feste
     Stelle in zwei Farblaeufen. Pro Bild dreht sich nur die Farbtabelle (256 x 2). */
  const VS='attribute vec2 p;uniform vec4 s;varying vec2 u;void main(){u=s.xy+(p*vec2(.5,-.5)+.5)*s.zw;gl_Position=vec4(p,0.,1.);}';
  const FS=`precision highp float;varying vec2 u;uniform sampler2D ga,gb,lf,fa,la,lb;uniform float m;uniform vec3 ma,mb;
    vec2 v(vec2 o){vec2 q=clamp(u,.001,.999)*.5;return vec2(texture2D(lf,q+vec2(0.,o.y)).r,texture2D(lf,q+vec2(.5,o.y)).r)*2.-1.;}
    vec4 f(vec2 a,float z){float l=min(length(a),1.);return vec4(texture2D(fa,vec2(atan(a.y,a.x+1e-5)/6.2831853,z)).rgb,pow(l,1.6667));}
    vec3 h(vec3 c,sampler2D l,vec2 a,float z,vec3 mi){float k=min(length(a),1.);
      vec3 p=texture2D(fa,vec2(atan(a.y,a.x+1e-5)/6.2831853,z)).rgb;return 1.-(1.-c)*(1.-texture2D(l,u).rgb*mix(mi,p,k));}
    void main(){vec3 c=mix(texture2D(ga,u).rgb,texture2D(gb,u).rgb,m);
    #ifdef FILM
      vec2 a=v(vec2(0.)),b=v(vec2(0.,.5));vec2 g=c.rg;   // rot: Helligkeit, gruen: Glanz
      c=mix(ma,texture2D(fa,vec2(atan(a.y,a.x+1e-5)/6.2831853,.25)).rgb,min(length(a),1.))*texture2D(fa,vec2(atan(b.y,b.x+1e-5)/6.2831853,.75)).rgb*g.r+g.g;
    #elif defined(LICHT)
      c=h(c,la,v(vec2(0.)),.25,ma);c=h(c,lb,v(vec2(0.,.5)),.75,mb);
    #else
      vec4 a=f(v(vec2(0.)),.25),b=f(v(vec2(0.,.5)),.75);
      c=c*(1.-.3*a.a)+a.rgb*a.a;c=c*(1.-.24*b.a)+b.rgb*b.a*.9;
    #endif
      gl_FragColor=vec4(c,1.);}`;
  const ladeBild=url=>new Promise((ok,fehler)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=fehler;i.src=url;});
  async function glatt(canvas,bild,opt){
    const namen=bild.stimmungen,grund={};
    let jetzt=namen.includes(opt.stimmung)?opt.stimmung:namen[0],vor=jetzt,misch=1,guete=1,ruf=0,still=null,gl=null,ort={},tex={};
    const [lauf,erstes,...licht]=await Promise.all([bild.lauf,bild[jetzt],...(bild.licht||[])].map(ladeBild));
    grund[jetzt]=erstes;
    canvas.style.imageRendering='auto';
    const tab=new Uint8Array(256*2*4).fill(255),mittel=[];
    function tabelle(t){
      bild.laeufe.forEach(({sek,farben},z)=>{
        const alt=farben[vor]||farben,neu=farben[jetzt]||farben,n=neu.length,summe=[0,0,0];   // je Stimmung eine eigene Tabelle moeglich
        for(let i=0;i<256;i++){
          const x=(((i+.5)/256-t/sek)%1+1)%1*n,k=x|0,g=x-k,k1=(k+1)%n,o=(z*256+i)*4;
          for(let c=0;c<3;c++){
            const w=(alt[k%n][c]*(1-g)+alt[k1][c]*g)*(1-misch)+(neu[k%n][c]*(1-g)+neu[k1][c]*g)*misch;
            tab[o+c]=w+.5;summe[c]+=w/65280;
          }
        }
        mittel[z]=summe;
      });
    }
    function textur(quelle){
      const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);
      const P=(k,w)=>gl.texParameteri(gl.TEXTURE_2D,k,w);
      P(gl.TEXTURE_MIN_FILTER,gl.LINEAR);P(gl.TEXTURE_MAG_FILTER,gl.LINEAR);
      P(gl.TEXTURE_WRAP_S,quelle?gl.CLAMP_TO_EDGE:gl.REPEAT);P(gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
      if(quelle) gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,quelle);
      return t;
    }
    function aufbau(){
      const g=gl.createProgram();
      for(const [art,text] of [[gl.VERTEX_SHADER,VS],[gl.FRAGMENT_SHADER,FS]]){const s=gl.createShader(art);gl.shaderSource(s,(bild.film?'#define FILM\n':licht.length?'#define LICHT\n':'')+text);gl.compileShader(s);gl.attachShader(g,s);}
      gl.linkProgram(g);
      if(!gl.getProgramParameter(g,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(g)||'WebGL');
      gl.useProgram(g);
      gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0);gl.vertexAttribPointer(gl.getAttribLocation(g,'p'),2,gl.FLOAT,false,0,0);
      ort={};for(const n of ['s','m','ga','gb','lf','fa','la','lb','ma','mb']) ort[n]=gl.getUniformLocation(g,n);
      ['ga','gb','lf','fa','la','lb'].forEach((n,i)=>gl.uniform1i(ort[n],i));
      tex={lauf:textur(lauf),farben:textur(null),licht:licht.map(textur)};
      for(const n in grund) tex[n]=textur(grund[n]);
    }
    // Wie object-fit:cover, aber nur der sichtbare Ausschnitt wird gerechnet.
    let schnitt=[0,0,1,1];
    function groesse(){
      const b=canvas.clientWidth||innerWidth,h=canvas.clientHeight||innerHeight,k=Math.max(b/bild.w,h/bild.h),sb=b/bild.w/k,sh=h/bild.h/k;
      const f=Math.min(window.devicePixelRatio||1,1/k)*guete,W=Math.max(1,Math.round(b*f)),H=Math.max(1,Math.round(h*f));
      schnitt=[bild.pos[0]*(1-sb),bild.pos[1]*(1-sh),sb,sh];
      if(canvas.width!==W||canvas.height!==H){canvas.width=W;canvas.height=H;}
    }
    const an=(i,t)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);};
    function zeichne(t){
      tabelle(t);
      zeigeFarben(opt,tab,256);
      if(!gl){   // ohne WebGL: stehendes Bild
        const c=canvas.getContext('2d'),[x,y,b,h]=schnitt;
        if(!c) return;
        const male=i=>c.drawImage(i,x*i.width,y*i.height,b*i.width,h*i.height,0,0,canvas.width,canvas.height);
        c.globalCompositeOperation='source-over';male(still||grund[jetzt]);c.globalCompositeOperation='screen';licht.forEach(male);
        return;
      }
      if(gl.isContextLost()) return;
      an(0,tex[vor]);an(1,tex[jetzt]);an(2,tex.lauf);tex.licht.forEach((t,i)=>an(4+i,t));an(3,tex.farben);
      gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,256,2,0,gl.RGBA,gl.UNSIGNED_BYTE,tab);
      gl.viewport(0,0,canvas.width,canvas.height);gl.uniform4fv(ort.s,schnitt);gl.uniform1f(ort.m,misch);gl.uniform3fv(ort.ma,mittel[0]);gl.uniform3fv(ort.mb,mittel[1]);
      gl.drawArrays(gl.TRIANGLES,0,3);
    }
    const weg=e=>e.preventDefault(),da=()=>{aufbau();zeichne(uhr.zeit());};
    canvas.addEventListener('webglcontextlost',weg);canvas.addEventListener('webglcontextrestored',da);
    gl=canvas.getContext('webgl',{alpha:false,antialias:false,depth:false,powerPreference:'low-power'});
    if(gl) aufbau();else if(bild.still) still=await ladeBild(bild.still[jetzt]);
    // Schafft das Geraet den Takt nicht, sinkt die Aufloesung in Stufen bis auf die Haelfte.
    let summe=0,anzahl=0;
    const uhr=taktgeber(Object.assign(opt,{fps:opt.fps||30}),(t,dt)=>{
      if(misch<1) misch=Math.min(1,misch+Math.min(dt,200)/1200);
      if(dt<500){summe+=dt;anzahl++;}
      if(anzahl===45){if(summe/45>55&&guete>.5){guete=Math.max(.5,guete*.75);groesse();}summe=anzahl=0;}
      zeichne(t);
    },!!gl);
    const neu=new ResizeObserver(()=>{groesse();zeichne(uhr.zeit());});
    groesse();zeichne(0);neu.observe(canvas);
    const stopp=uhr.stopp;
    return Object.assign(uhr,{
      zeichne,
      async stimmung(name){
        if(name===jetzt||!namen.includes(name)) return;
        const m=++ruf;
        if(!grund[name]) grund[name]=await ladeBild(bild[name]);
        const s=!gl&&bild.still?await ladeBild(bild.still[name]):null;
        if(m!==ruf) return;
        still=s;
        if(gl&&!tex[name]) tex[name]=textur(grund[name]);
        vor=jetzt;jetzt=name;misch=uhr.laeuft()?0:1;zeichne(uhr.zeit());
      },
      stopp(){
        stopp();neu.disconnect();canvas.removeEventListener('webglcontextlost',weg);canvas.removeEventListener('webglcontextrestored',da);
        const e=gl&&gl.getExtension('WEBGL_lose_context');if(e) e.loseContext();
      }
    });
  }
  /* Startet ein Bild auf einer Canvas. Rueckgabe: {pause(), weiter(), stopp(), stimmung(name), zeichne(t)} */
  window.ccStart=async function(canvas,bild,opt){
    opt=opt||{};
    if(bild.flug) return window.ccFlug.start(canvas,bild,opt,{taktgeber,zeigeFarben,ladeBild});
    if(bild.lauf) return glatt(canvas,bild,opt);
    opt.fps=opt.fps||20;
    const {w,h,n,rows}=bild,roh=await entpacken(bild.data),namen=bild.stimmungen||['tag'];
    const palette=name=>{const i=Math.max(0,namen.indexOf(name));return roh.subarray(i*n*3,(i+1)*n*3);};
    let d=palette(opt.stimmung),von=null,nach=null,misch=0;
    const ctx=canvas.getContext('2d',{alpha:false});
    canvas.width=w;canvas.height=h;
    const img=ctx.createImageData(w,h),out=new Uint32Array(img.data.buffer);
    const idx=new Uint16Array(w*h),lo=n*3*namen.length,hi=lo+w*h;
    for(let i=0;i<idx.length;i++) idx[i]=roh[lo+i]|roh[hi+i]<<8;
    const pal=new Uint32Array(n);
    const fest=()=>{for(let i=0;i<n;i++) pal[i]=0xff000000|d[i*3+2]<<16|d[i*3+1]<<8|d[i*3];};
    fest();
    const zyklen=[];let s=0;
    for(const [len,sek,weich] of rows){if(len>1) zyklen.push([s,len,sek,weich]);s+=len;}
    function zeichne(t){
      for(const [s,len,sek,weich] of zyklen){
        const o=(t/sek*len)%len,i0=Math.floor(o),f=weich?(o-i0)*256|0:0,g=256-f;
        for(let k=0;k<len;k++){
          const a=(s+(k-i0+len)%len)*3,b=(s+(k-i0-1+len)%len)*3;
          pal[s+k]=0xff000000|(d[a+2]*g+d[b+2]*f>>8)<<16|(d[a+1]*g+d[b+1]*f>>8)<<8|(d[a]*g+d[b]*f>>8);
        }
      }
      for(let i=0;i<idx.length;i++) out[i]=pal[idx[i]];
      ctx.putImageData(img,0,0);
      zeigeFarben(opt,new Uint8ClampedArray(pal.buffer),256);
    }
    zeichne(0);
    const st=taktgeber(opt,(t,dt)=>{
      if(nach){   // weicher Wechsel der Stimmung in 2,5 Sekunden
        misch=Math.min(1,misch+Math.min(dt,200)/2500);
        if(misch===1){d=nach;nach=null;}
        else{const g=misch*256|0;for(let i=0;i<d.length;i++) d[i]=von[i]*(256-g)+nach[i]*g>>8;}
        fest();
      }
      zeichne(t);
    },true);
    st.zeichne=zeichne;
    st.stimmung=name=>{
      const ziel=palette(name);
      if(st.laeuft()){von=d.slice();d=d.slice();nach=ziel;misch=0;}else{nach=null;d=ziel;fest();zeichne(st.zeit());}
    };
    return st;
  };
})();

/* Auswahl auf der Stellenseite: Menue "Hintergrund" in der Kopfleiste. */
(function(){
  'use strict';
  const menue=document.getElementById('bgMenu');
  if(!menue) return;
  const KEY='jf-hintergrund',BILDER=['seifenhaut-hell','seifenhaut-dunkel','rifftag','riffnacht','qualle-hell','qualle-dunkel','strand'],
    FRAKTALE=['goldspirale','nordlicht','glut','amethyst','kugeln','faecher','perlen','ketten','kristalle'],STANDARD='ketten',root=document.documentElement;
  let wahl='auto',lauf=null,laufDatei='',aktiv='',nr=0;
  try{wahl=localStorage.getItem(KEY)||'auto';}catch(e){}
  // Fraktale folgen dem Farbschema der Seite.
  const ziel=()=>{
    const folgt=wahl==='auto'?STANDARD:FRAKTALE.includes(wahl)?wahl:'';
    return folgt?folgt+(root.dataset.theme==='dark'?'-dunkel':'-hell'):BILDER.includes(wahl)?wahl:'';
  };
  // Als <script> laden: fetch geht bei file:// nicht.
  const lade=name=>window.CC_BILDER&&CC_BILDER[name]?Promise.resolve():new Promise((ok,fehler)=>{
    const s=document.createElement('script');s.src='hintergrund/'+name+'.js';s.onload=ok;s.onerror=fehler;document.head.append(s);
  });
  async function zeige(){
    const name=ziel();
    menue.querySelectorAll('[data-bg]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.bg===wahl)));
    if(name===aktiv) return;
    const [datei,stimmung]=name.split('-');
    if(lauf&&stimmung&&laufDatei===datei&&aktiv.split('-')[0]===datei){aktiv=name;lauf.stimmung(stimmung);return;}   // Ein Bild, das noch laedt, startet neu
    const meins=++nr;aktiv=name;
    if(!name){ende();return;}
    try{
      await lade(datei);
      const c=document.createElement('canvas');c.className='cc-bg';c.setAttribute('aria-hidden','true');
      const b=CC_BILDER[datei],st=await window.ccStart(c,b,{stimmung});
      if(meins!==nr){st.stopp();return;}
      ende();lauf=st;laufDatei=datei;c.style.objectPosition=b.pos.map(p=>p*100+'%').join(' ');
      document.body.prepend(c);root.classList.add('cc-an');
    }catch(e){   // alter Browser: Seite bleibt ohne Bild
      console.error('Hintergrundbild',name,e);
      if(meins===nr){aktiv='';ende();}
    }
  }
  function ende(){
    if(lauf) lauf.stopp();
    lauf=null;laufDatei='';document.querySelectorAll('.cc-bg').forEach(c=>c.remove());root.classList.remove('cc-an','cc-nur');
  }
  menue.addEventListener('click',e=>{
    const b=e.target.closest('button');if(!b) return;
    menue.open=false;
    if(b.id==='bgNur'){if(lauf) root.classList.add('cc-nur');return;}
    wahl=b.dataset.bg;try{localStorage.setItem(KEY,wahl);}catch(err){}
    zeige();
  });
  document.getElementById('bgZurueck').addEventListener('click',()=>root.classList.remove('cc-nur'));
  document.addEventListener('keydown',e=>{if(e.key==='Escape'){root.classList.remove('cc-nur');menue.open=false;}});
  document.addEventListener('click',e=>{if(!menue.contains(e.target)) menue.open=false;});
  new MutationObserver(zeige).observe(root,{attributes:true,attributeFilter:['data-theme']});
  zeige();
})();
