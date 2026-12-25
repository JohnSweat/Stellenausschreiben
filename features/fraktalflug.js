/* Endloser Flug in ein Fraktal (WebGL 2). Laeuft auch per file://.
   Hier stehen der Flug und die Mandelbrot-Menge, weitere Formen in fraktalformen.js.
   Mandelbrot-Menge: Das Ziel liegt in einer winzigen Kopie der ganzen Menge. Nach bild.stufen Verdopplungen steht dort
   dasselbe Bild wie am Anfang. Darum laeuft der Flug ohne Ende weiter.
   Eine "Stufe" ist ein fertig gerechnetes Bild bei einer festen Vergroesserung. Gezeigt werden immer zwei
   Stufen, passend skaliert. Die Farbe kommt erst beim Zeigen aus der laufenden Farbtabelle.
   Die Bilddaten bauen hintergrund/quelle/flug.py und formen.py. Aufruf ueber ccStart (features/hintergrund.js). */
(function(){
  'use strict';
  const TEMPO=.42;               // Stufen je Sekunde
  const RAND=1.12;               // Jede Stufe ist groesser als die Sicht: Platz fuer die Drehung bis zur naechsten Stufe
  const UEBERGANG=3;             // Stufen fuer den weichen Wechsel von der kleinen Kopie zurueck zur ganzen Menge
  const MAX_PIXEL=2.1e6;         // etwa 1920 x 1080
  const KLEINSTE_GUETE=.5;
  const KACHEL_MS=12;            // Ziel je Rechenschritt, damit die Seite fluessig bleibt
  const STIMMUNG_SEK=1.2;
  const FARBTEXTUR=256;
  const BAHNBREITE=256;          // Der Shader nutzt diese Breite als Bitmaske

  const VS=`#version 300 es
    in vec2 p;out vec2 u;void main(){u=p;gl_Position=vec4(p,0.,1.);}`;
  /* Rechnet nur die Abweichung vom Umlauf des Kerns der kleinen Kopie (Stoerungsrechnung).
     Dafuer reicht einfache Genauigkeit, auch bei sehr grosser Vergroesserung.
     Ergebnis je Bildpunkt: cos/sin der Stelle im Farblauf, Naehe zum Rand, Relief. */
  const FS_RECHNE=`#version 300 es
    precision highp float;precision highp int;
    in vec2 u;out vec4 o;
    uniform highp sampler2D umlauf;uniform int periode,schritte;
    uniform vec2 abstand,drehung,halb,mengenDrehung;uniform vec4 mengenLage;uniform float pixel,dichte;
    const vec4 INNEN=vec4(.5,.5,0.,.5);
    vec2 mal(vec2 a,vec2 b){return vec2(a.x*b.x-a.y*b.y,a.x*b.y+a.y*b.x);}
    vec2 bahn(int m){return texelFetch(umlauf,ivec2(m&255,m>>8),0).rg;}
    // Herzform und Kreis links davon. Etwas kleiner geprueft, damit der Rand immer echt gerechnet wird.
    bool grosseFlaeche(vec2 c){
      vec2 h=c-vec2(.25,0.),k=c+vec2(1.,0.);float q=dot(h,h);
      return q*(q+h.x)<.2495*c.y*c.y||dot(k,k)<.0623;
    }
    void main(){
      vec2 ort=u*vec2(1.,-1.);
      if(mengenLage.z>0.&&grosseFlaeche(mengenLage.xy+mal(ort*mengenLage.zw,mengenDrehung))){o=INNEN;return;}
      vec2 c=abstand+mal(ort*halb,drehung),d=vec2(0.),z=d,ableitung=d,kern=d;
      int m=0,n=0;float r=0.;
      for(;n<schritte;n++){
        ableitung=2.*mal(z,ableitung);ableitung.x+=pixel;
        d=mal(2.*kern+d,d)+c;
        m=m+1==periode?0:m+1;kern=bahn(m);
        z=kern+d;r=dot(z,z);
        if(r>1e4) break;
        // Kommt z dem Ursprung naeher als dem Kern, beginnt der Umlauf neu. Sonst geht Genauigkeit verloren.
        if(m==0||r<dot(d,d)){d=z;m=0;kern=vec2(0.);}
      }
      if(!(r>1e4)){o=INNEN;return;}
      float l=.5*log(r),fluchtzahl=float(n)+2.-log2(l/log(100.));
      float rand=2.*sqrt(r)*l/max(length(ableitung),1e-20),nah=rand/(rand+.55);
      float phase=6.2831853*dichte*sqrt(max(fluchtzahl,0.));
      vec2 neigung=mal(z,vec2(ableitung.x,-ableitung.y));
      neigung=mal(neigung/max(length(neigung),1e-30),vec2(drehung.x,-drehung.y));
      o=vec4(vec2(cos(phase),sin(phase))*nah*.5+.5,nah,dot(neigung,vec2(-.6,.8))*nah*.5+.5);
    }`;
  const FS_ZEIGE=`#version 300 es
    precision highp float;
    in vec2 u;out vec4 o;
    uniform sampler2D aussen,innen,farben;uniform vec4 lageAussen,lageInnen;uniform vec2 sicht;uniform float deckung,hell;uniform vec3 mittel;
    vec2 stelle(vec4 lage){vec2 q=u*sicht;return vec2(q.x*lage.x-q.y*lage.y,q.x*lage.y+q.y*lage.x)*lage.zw;}
    void main(){
      vec2 a=stelle(lageAussen),b=stelle(lageInnen);
      float weich=deckung*(1.-smoothstep(.6,.97,max(abs(b.x),abs(b.y))));
      vec4 w=mix(texture(aussen,a*.5+.5),texture(innen,b*.5+.5),weich);
      vec2 f=w.rg*2.-1.;float nah=w.b,relief=w.a*2.-1.;
      vec3 c=mix(mittel,texture(farben,vec2(atan(f.y,f.x+1e-5)/6.2831853,.5)).rgb,min(length(f),1.));
      vec3 cDunkel=c*clamp(nah*.96+relief*.24,0.,1.)*(1.-.16*dot(u,u));
      vec3 cHell=c*clamp(nah*.97+relief*.09,0.,1.)+(1.-nah)*.93;
      o=vec4(mix(cDunkel,cHell,hell),1.);
    }`;

  /* ---- Reine Rechnungen, geprueft in hintergrund/quelle/test_fraktalflug.mjs ---- */
  /* Welche Bilder ergeben zusammen diese Stufe? Nach einer Runde: erst die kleine Kopie, dann weich die ganze Menge.
     tiefe zaehlt ab der ganzen Menge; anteil ist die Deckung ueber dem Bild davor. */
  function schichten(stufe,stufen){
    const rest=stufe%stufen;
    if(stufe<stufen||rest>=UEBERGANG) return [{tiefe:rest,anteil:1}];
    const kopie={tiefe:stufen+rest,anteil:1};
    return rest===0?[kopie]:[kopie,{tiefe:rest,anteil:rest/UEBERGANG}];
  }
  /* Tiefe, von der ganzen Menge oder von der kleinen Kopie aus gezaehlt. null: Beide sind zu weit weg vom Bild. */
  function tiefeZurMenge(tiefe,stufen){
    if(tiefe<20) return tiefe;     // darueber reicht die einfache Genauigkeit fuer die Pruefung nicht
    return tiefe>stufen-8?tiefe-stufen:null;
  }
  /* Farbtabelle zur Zeit t, zwischen dunkler und heller Fassung gemischt. */
  function farbreihe(farben,umlaeufe,hell){
    const n=farben.hell.length,rgba=new Uint8Array(FARBTEXTUR*4).fill(255),mittel=[0,0,0];
    for(let i=0;i<FARBTEXTUR;i++){
      const x=(((i+.5)/FARBTEXTUR-umlaeufe)%1+1)%1*n,k=Math.floor(x)%n,k1=(k+1)%n,g=x-Math.floor(x);
      for(let c=0;c<3;c++){
        const lauf=f=>f[k][c]*(1-g)+f[k1][c]*g,wert=lauf(farben.dunkel)*(1-hell)+lauf(farben.hell)*hell;
        rgba[i*4+c]=wert+.5;mittel[c]+=wert/255/FARBTEXTUR;
      }
    }
    return {rgba,mittel};
  }
  /* Halbe Breite und Hoehe der Sicht am Anfang. Die kurze Seite zeigt immer "weite". */
  function sichtfeld(breite,hoehe,weite){
    const kurz=Math.min(breite,hoehe);
    return [breite/kurz*weite/2,hoehe/kurz*weite/2];
  }
  /* Fehlt die uebernaechste Stufe noch, bremst der Flug weich ab und wartet. */
  function solltempo(ort,rechendauer,bereit){
    const schaffbar=rechendauer>0?Math.min(TEMPO,.85/rechendauer):TEMPO;
    if(bereit) return schaffbar;
    const strecke=Math.floor(ort)+.97-ort;
    return schaffbar*Math.min(1,Math.max(0,strecke*2.5));
  }
  const drehvektor=w=>[Math.cos(w),Math.sin(w)];

  /* ---- WebGL ---- */
  function programm(gl,fragment,namen){
    const p=gl.createProgram();
    for(const [art,text] of [[gl.VERTEX_SHADER,VS],[gl.FRAGMENT_SHADER,fragment]]){
      const s=gl.createShader(art);gl.shaderSource(s,text);gl.compileShader(s);gl.attachShader(p,s);
      if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)&&!gl.isContextLost()) throw new Error('Shader: '+gl.getShaderInfoLog(s));
    }
    gl.bindAttribLocation(p,0,'p');gl.linkProgram(p);
    const orte={};for(const n of namen) orte[n]=gl.getUniformLocation(p,n);
    return {p,orte};
  }
  function textur(gl,filter,randX){
    const t=gl.createTexture();
    gl.activeTexture(gl.TEXTURE7);gl.bindTexture(gl.TEXTURE_2D,t);   // Einheit 7 dient nur zum Anlegen
    const setze=(k,w)=>gl.texParameteri(gl.TEXTURE_2D,k,w);
    setze(gl.TEXTURE_MIN_FILTER,filter);setze(gl.TEXTURE_MAG_FILTER,filter===gl.NEAREST?gl.NEAREST:gl.LINEAR);
    setze(gl.TEXTURE_WRAP_S,randX);setze(gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    return t;
  }
  function binde(gl,einheit,t){gl.activeTexture(gl.TEXTURE0+einheit);gl.bindTexture(gl.TEXTURE_2D,t);}

  /* Eine "Art" beschreibt, wie eine Stufe entsteht: Shader, feste Werte und Werte je Schicht. */
  function mandelbrot(bild){
    const umlauf=new Float32Array(Uint8Array.from(atob(bild.umlauf),c=>c.charCodeAt(0)).buffer),periode=umlauf.length/2;
    const winkel=tiefe=>drehvektor(bild.drehung*(tiefe+.5)/bild.stufen);
    let bahn;
    return {
      fragment:FS_RECHNE,
      namen:['umlauf','periode','schritte','abstand','drehung','halb','mengenDrehung','mengenLage','pixel','dichte'],
      schichten:stufe=>schichten(stufe,bild.stufen),
      richteEin(gl,orte){
        const zeilen=Math.ceil(periode/BAHNBREITE),daten=new Float32Array(BAHNBREITE*2*zeilen);
        daten.set(umlauf);bahn=textur(gl,gl.NEAREST,gl.CLAMP_TO_EDGE);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RG32F,BAHNBREITE,zeilen,0,gl.RG,gl.FLOAT,daten);
        gl.uniform1i(orte.umlauf,3);gl.uniform1i(orte.periode,periode);gl.uniform2fv(orte.abstand,bild.abstand);gl.uniform1f(orte.dichte,bild.dichte);
      },
      setzeSchicht(gl,orte,a,{tiefe}){
        const m=bild.faktor**tiefe,zurMenge=tiefeZurMenge(tiefe,bild.stufen),f=zurMenge===null?0:bild.faktor**zurMenge;
        binde(gl,3,bahn);
        gl.uniform1i(orte.schritte,bild.schritte[tiefe]);gl.uniform1f(orte.pixel,2*a.halb[0]*m/a.breite);
        gl.uniform2fv(orte.drehung,winkel(tiefe));gl.uniform2f(orte.halb,a.halb[0]*m,a.halb[1]*m);
        gl.uniform2fv(orte.mengenDrehung,winkel(zurMenge||0));gl.uniform4f(orte.mengenLage,umlauf[2],umlauf[3],a.halb[0]*f,a.halb[1]*f);   // Punkt 1 des Umlaufs ist c selbst
      }
    };
  }

  /* Rechnet Stufen in schmalen Streifen auf der Grafikkarte. */
  function rechner(gl,art){
    const {p,orte}=programm(gl,art.fragment,art.namen),puffer=gl.createFramebuffer();
    let streifen=8;                // Zeilen je Rechenschritt, passt sich dem Geraet an
    gl.useProgram(p);art.richteEin(gl,orte);

    function zeichneStreifen(a,schicht,zeile,hoehe){
      gl.useProgram(p);art.setzeSchicht(gl,orte,a,schicht);
      gl.bindFramebuffer(gl.FRAMEBUFFER,puffer);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,a.t,0);
      gl.viewport(0,0,a.breite,a.hoehe);gl.enable(gl.SCISSOR_TEST);gl.scissor(0,zeile,a.breite,hoehe);
      if(schicht.anteil<1){gl.enable(gl.BLEND);gl.blendColor(0,0,0,schicht.anteil);gl.blendFunc(gl.CONSTANT_ALPHA,gl.ONE_MINUS_CONSTANT_ALPHA);}
      gl.drawArrays(gl.TRIANGLES,0,3);
      gl.disable(gl.BLEND);gl.disable(gl.SCISSOR_TEST);gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    }
    async function warteAufKarte(){
      const start=performance.now(),marke=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
      gl.flush();
      do await new Promise(r=>setTimeout(r,0)); while(!gl.isContextLost()&&gl.clientWaitSync(marke,0,0)===gl.TIMEOUT_EXPIRED);
      gl.deleteSync(marke);
      return performance.now()-start;
    }
    /* Gibt null zurueck, wenn abbruch() waehrend der Rechnung wahr wird. */
    return async function rechneStufe(stufe,halb,breite,hoehe,abbruch){
      const a={halb,breite,hoehe,t:textur(gl,gl.LINEAR_MIPMAP_LINEAR,gl.CLAMP_TO_EDGE)};
      gl.texStorage2D(gl.TEXTURE_2D,Math.floor(Math.log2(Math.max(breite,hoehe)))+1,gl.RGBA8,breite,hoehe);
      for(const schicht of art.schichten(stufe)) for(let zeile=0;zeile<hoehe;){
        const h=Math.min(Math.floor(streifen),hoehe-zeile);
        zeichneStreifen(a,schicht,zeile,h);zeile+=h;
        const ms=await warteAufKarte();
        if(abbruch()){gl.deleteTexture(a.t);return null;}
        streifen=Math.min(256,Math.max(1,streifen*Math.min(1.6,Math.max(.4,KACHEL_MS/Math.max(1,ms)))));
      }
      binde(gl,7,a.t);gl.generateMipmap(gl.TEXTURE_2D);
      return a;
    };
  }

  /* Zeigt zwei Stufen uebereinander und faerbt sie. */
  function zeiger(gl,bild){
    const {p,orte}=programm(gl,FS_ZEIGE,['aussen','innen','farben','lageAussen','lageInnen','sicht','deckung','hell','mittel']);
    const farbtextur=textur(gl,gl.LINEAR,gl.REPEAT);
    gl.useProgram(p);gl.uniform1i(orte.aussen,0);gl.uniform1i(orte.innen,1);gl.uniform1i(orte.farben,2);
    function lage(ort,stufe,a){
      const m=bild.faktor**(ort-stufe),[c,s]=drehvektor(bild.drehung*(ort-stufe-.5)/bild.stufen);
      return [c,-s,m/a.halb[0],m/a.halb[1]];
    }
    return function zeige(ort,aussen,innen,sicht,{rgba,mittel},hell){
      const k=Math.floor(ort),u=Math.min(1,(ort-k)/.3);
      binde(gl,2,farbtextur);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,FARBTEXTUR,1,0,gl.RGBA,gl.UNSIGNED_BYTE,rgba);
      binde(gl,0,aussen.t);binde(gl,1,innen.t);
      gl.useProgram(p);gl.viewport(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight);
      gl.uniform4fv(orte.lageAussen,lage(ort,k,aussen));gl.uniform4fv(orte.lageInnen,lage(ort,k+1,innen));
      gl.uniform2fv(orte.sicht,sicht);gl.uniform3fv(orte.mittel,mittel);gl.uniform1f(orte.hell,hell);gl.uniform1f(orte.deckung,u*u*(3-2*u));
      gl.drawArrays(gl.TRIANGLES,0,3);
    };
  }

  function passeCanvasAn(canvas){
    const b=canvas.clientWidth||innerWidth,h=canvas.clientHeight||innerHeight,f=Math.min(window.devicePixelRatio||1,Math.sqrt(MAX_PIXEL/(b*h)));
    const breite=Math.max(1,Math.round(b*f)),hoehe=Math.max(1,Math.round(h*f));
    if(canvas.width!==breite||canvas.height!==hoehe){canvas.width=breite;canvas.height=hoehe;}
  }
  function zeichneStehend(canvas,b){
    const k=Math.max(canvas.width/b.width,canvas.height/b.height);
    canvas.getContext('2d').drawImage(b,(canvas.width-b.width*k)/2,(canvas.height-b.height*k)/2,b.width*k,b.height*k);
  }

  /* Startet den Flug. opt.start: Stufe am Anfang (fuer Tests). Rueckgabe wie ccStart. */
  async function start(canvas,bild,opt,{taktgeber,zeigeFarben,ladeBild}){
    const ruhig=matchMedia('(prefers-reduced-motion:reduce)').matches,stufen=new Map();
    let stimmung=bild.stimmungen.includes(opt.stimmung)?opt.stimmung:bild.stimmungen[0],hell=stimmung==='hell'?1:0;
    let ort=opt.start??(ruhig?bild.szene:0),tempo=TEMPO,rechendauer=0,guete=1,beendet=false,rechnetGerade=false,still=null,rechneStufe,zeige;
    canvas.style.imageRendering='auto';passeCanvasAn(canvas);
    const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:false});
    const sicht=()=>sichtfeld(canvas.width,canvas.height,bild.weite);
    const passt=a=>{const [x,y]=sicht();return Boolean(a)&&a.halb[0]>=x&&a.halb[1]>=y;};
    const uhr=taktgeber(Object.assign(opt,{fps:opt.fps||30}),schritt,Boolean(gl));

    function baueAuf(){
      stufen.clear();
      gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
      gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
      rechneStufe=rechner(gl,bild.form?window.ccFormen.art(bild):mandelbrot(bild));zeige=zeiger(gl,bild);
    }
    function naechsteStufe(){
      const k=Math.floor(ort),gebraucht=uhr.laeuft()?[k,k+1,k+2]:[k,k+1];
      return gebraucht.find(s=>!passt(stufen.get(s)));
    }
    function legeAb(stufe,a){
      const alt=stufen.get(stufe);if(alt) gl.deleteTexture(alt.t);
      stufen.set(stufe,a);
      for(const [s,x] of stufen) if(s<Math.floor(ort)){gl.deleteTexture(x.t);stufen.delete(s);}
    }
    /* Rechnet, bis alle noetigen Stufen fertig sind. Laeuft immer nur einmal. */
    async function fuelleStufen(){
      if(!gl||rechnetGerade) return;
      rechnetGerade=true;
      const abbruch=()=>beendet||gl.isContextLost();
      try{
        for(let stufe;!abbruch()&&!document.hidden&&(stufe=naechsteStufe())!==undefined;){
          const beginn=performance.now(),mass=n=>Math.max(1,Math.round(n*RAND*guete));
          const a=await rechneStufe(stufe,sicht().map(x=>x*RAND),mass(canvas.width),mass(canvas.height),abbruch);
          if(!a) break;
          legeAb(stufe,a);
          rechendauer=(performance.now()-beginn)/1000;
          // Schafft das Geraet den Takt nicht, sinkt erst die Aufloesung. Danach sinkt das Tempo (solltempo).
          if(rechendauer>.8/TEMPO) guete=Math.max(KLEINSTE_GUETE,guete*.8);
          if(!uhr.laeuft()) zeichne(uhr.zeit());
        }
      }finally{rechnetGerade=false;}
    }
    function fliege(sekunden){
      const k=Math.floor(ort),bereit=stufen.has(k+2);
      if(!stufen.has(k+1)) return;
      tempo+=(solltempo(ort,rechendauer,bereit)-tempo)*Math.min(1,sekunden*3);
      ort+=tempo*sekunden*(opt.tempo||1);
      if(!bereit) ort=Math.min(ort,k+.98);
    }
    function schritt(zeit,ms){
      const sekunden=Math.min(ms,200)/1000,weg=sekunden/STIMMUNG_SEK;
      hell=stimmung==='hell'?Math.min(1,hell+weg):Math.max(0,hell-weg);
      fliege(sekunden);fuelleStufen();zeichne(zeit);
    }
    function zeichne(zeit){
      const farben=farbreihe(bild.farben,zeit/bild.sek,hell);
      zeigeFarben(opt,farben.rgba,FARBTEXTUR);
      if(!gl){zeichneStehend(canvas,still);return;}
      const k=Math.floor(ort),aussen=stufen.get(k),innen=stufen.get(k+1);
      if(aussen&&innen&&!gl.isContextLost()) zeige(ort,aussen,innen,sicht(),farben,hell);
    }
    const verloren=e=>e.preventDefault(),wieder=()=>{baueAuf();fuelleStufen();};
    const groesse=new ResizeObserver(()=>{passeCanvasAn(canvas);fuelleStufen();zeichne(uhr.zeit());});
    const stoppeUhr=uhr.stopp;
    function stopp(){
      beendet=true;stoppeUhr();groesse.disconnect();
      canvas.removeEventListener('webglcontextlost',verloren);canvas.removeEventListener('webglcontextrestored',wieder);
      gl?.getExtension('WEBGL_lose_context')?.loseContext();
    }
    async function wechsleStimmung(name){
      if(!bild.stimmungen.includes(name)) return;
      stimmung=name;
      if(!gl) still=await ladeBild(bild.still[name]);
      if(uhr.laeuft()) return;
      hell=stimmung==='hell'?1:0;zeichne(uhr.zeit());
    }

    if(gl){
      canvas.addEventListener('webglcontextlost',verloren);canvas.addEventListener('webglcontextrestored',wieder);
      baueAuf();
      while(!stufen.has(Math.floor(ort)+1)){
        await fuelleStufen();
        if(gl.isContextLost()) throw new Error('WebGL-Kontext verloren');
        await new Promise(r=>setTimeout(r,20));   // verdeckter Tab oder laufende Rechnung: spaeter weiter
      }
    }else still=await ladeBild(bild.still[stimmung]);
    zeichne(uhr.zeit());groesse.observe(canvas);
    return Object.assign(uhr,{zeichne,ort:()=>ort,stimmung:wechsleStimmung,stopp});
  }
  window.ccFlug={start,schichten,tiefeZurMenge,farbreihe,sichtfeld,solltempo};
})();
