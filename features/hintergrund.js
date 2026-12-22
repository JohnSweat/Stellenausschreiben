/* Pixelart-Hintergrund mit reinem Colour Cycling.
   Jeder Pixel hat eine feste Nummer in der Palette. Pro Bild aendern sich nur
   die Farben: Jeder Palettenbereich dreht sich im Kreis. Kein Pixel wandert.
   Bilddaten: window.CC_BILDER (strand.js, bergsee.js). Laeuft auch per file://.
   Ein Bild kann mehrere Paletten haben (Tag, Abend, Nacht): gleiche Pixel, andere Farben. */
(function(){
  'use strict';
  async function entpacken(b64){
    const roh=Uint8Array.from(atob(b64),c=>c.charCodeAt(0));
    const strom=new Blob([roh]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
    return new Uint8Array(await new Response(strom).arrayBuffer());
  }
  /* Startet ein Bild auf einer Canvas. Rueckgabe: {pause(), weiter(), stopp(), stimmung(name)} */
  window.ccStart=async function(canvas,bild,opt){
    opt=Object.assign({fps:20,tempo:1},opt);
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
    }
    let zeit=0,letzte=0,rf=0,an=false,tot=false;
    function lauf(jetzt){
      if(!an) return;
      rf=requestAnimationFrame(lauf);
      const dt=jetzt-letzte;
      if(dt<1000/opt.fps-4) return;
      if(nach){   // weicher Wechsel der Tageszeit in 2,5 Sekunden
        misch=Math.min(1,misch+Math.min(dt,200)/2500);
        if(misch===1){d=nach;nach=null;}
        else{const g=misch*256|0;for(let i=0;i<d.length;i++) d[i]=von[i]*(256-g)+nach[i]*g>>8;}
        fest();
      }
      letzte=jetzt;zeit+=Math.min(dt,200)/1000*opt.tempo;zeichne(zeit);
    }
    const st={
      zeichne,
      pause(){an=false;cancelAnimationFrame(rf);},
      weiter(){if(an||tot||document.hidden) return;an=true;letzte=performance.now();rf=requestAnimationFrame(lauf);},
      stimmung(name){
        const ziel=palette(name);
        if(an){von=d.slice();d=d.slice();nach=ziel;misch=0;}else{nach=null;d=ziel;fest();zeichne(zeit);}
      },
      stopp(){st.pause();tot=true;document.removeEventListener('visibilitychange',sicht);}
    };
    let lief=false;
    function sicht(){if(document.hidden){lief=an;st.pause();}else if(lief) st.weiter();}
    document.addEventListener('visibilitychange',sicht);
    zeichne(0);
    if(!matchMedia('(prefers-reduced-motion:reduce)').matches) st.weiter();
    return st;
  };
})();

/* Auswahl auf der Stellenseite: Menue "Hintergrund" in der Kopfleiste. */
(function(){
  'use strict';
  const menue=document.getElementById('bgMenu');
  if(!menue) return;
  const KEY='jf-hintergrund',BILDER=['strand','bergsee-tag','bergsee-abend','bergsee-nacht'],root=document.documentElement;
  let wahl='auto',lauf=null,aktiv='',nr=0;
  try{wahl=localStorage.getItem(KEY)||'auto';}catch(e){}
  const ziel=()=>wahl==='auto'?(root.dataset.theme==='dark'?'bergsee-nacht':'strand'):BILDER.includes(wahl)?wahl:'';
  // Als <script> laden: fetch geht bei file:// nicht.
  const lade=name=>window.CC_BILDER&&CC_BILDER[name]?Promise.resolve():new Promise((ok,fehler)=>{
    const s=document.createElement('script');s.src='hintergrund/'+name+'.js';s.onload=ok;s.onerror=fehler;document.head.append(s);
  });
  async function zeige(){
    const name=ziel();
    menue.querySelectorAll('[data-bg]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.bg===wahl)));
    if(name===aktiv) return;
    const [datei,stimmung]=name.split('-');
    if(lauf&&stimmung&&aktiv.split('-')[0]===datei){aktiv=name;lauf.stimmung(stimmung);return;}
    const meins=++nr;aktiv=name;
    if(!name){ende();return;}
    try{
      await lade(datei);
      const c=document.createElement('canvas');c.className='cc-bg';c.setAttribute('aria-hidden','true');
      const b=CC_BILDER[datei],st=await window.ccStart(c,b,{stimmung});
      if(meins!==nr){st.stopp();return;}
      ende();lauf=st;c.style.objectPosition=b.pos.map(p=>p*100+'%').join(' ');
      document.body.prepend(c);root.classList.add('cc-an');
    }catch(e){if(meins===nr){aktiv='';ende();}}   // alter Browser: Seite bleibt ohne Bild
  }
  function ende(){
    if(lauf) lauf.stopp();
    lauf=null;document.querySelectorAll('.cc-bg').forEach(c=>c.remove());root.classList.remove('cc-an','cc-nur');
  }
  menue.addEventListener('click',e=>{
    const b=e.target.closest('button');if(!b) return;
    menue.open=false;
    if(b.id==='bgNur'){if(lauf) root.classList.add('cc-nur');return;}
    wahl=b.dataset.bg;try{localStorage.setItem(KEY,wahl);}catch(err){}
    zeige();
  });
  document.getElementById('bgZurueck').addEventListener('click',()=>root.classList.remove('cc-nur'));
  document.addEventListener('keydown',e=>{if(e.key==='Escape') root.classList.remove('cc-nur');});
  document.addEventListener('click',e=>{if(!menue.contains(e.target)) menue.open=false;});
  new MutationObserver(zeige).observe(root,{attributes:true,attributeFilter:['data-theme']});
  zeige();
})();
