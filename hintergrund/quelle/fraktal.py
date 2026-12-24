"""Baut die Fraktal-Bilder ../spirale.js, ../auge.js, ../elefant.js und ../julia.js, je hell und dunkel, komplett aus Code.
Aufruf in diesem Ordner: python3 fraktal.py [name ...]  (braucht numpy, pillow und g++; mit KLEIN=1 nur kleine Probebilder)
fraktal-szene.cpp zaehlt je Bildpunkt die Schritte bis zur Flucht. Diese Zahl ist die feste Stelle im Farblauf.
Im Browser dreht sich nur die Farbtabelle. Zwischenbilder und Vorschau liegen danach in bau/."""
import base64,json,os,subprocess,sys
import numpy as np
from PIL import Image
KLEIN='KLEIN' in os.environ
W,H,S=(960,540,3) if KLEIN else (1920,1080,4)
WELLE={'dunkel':np.array([1,.96,.87,.78,.72,.75,.85,.96]),'hell':np.array([1,.985,.95,.91,.885,.90,.945,.985])}
# ort: Mitte, Breite, Drehung, hoechste Schrittzahl, Farbringe je Verdopplung der Schritte, Streifen, Lichtwellen [, Julia-Punkt]
BILDER=dict(
 spirale=dict(ort=(-.743643887037151,.131825904205330,1.9e-4,-12,6000,9,2,3),sek=26,pos=[.5,.5],
  farben='#06203f #0b5a86 #12a5ad #9fe6cc #fff3cc #ffc044 #dd6420 #6a1c40'),
 auge=dict(ort=(-1.25066,.02012,1.7e-4,0,6000,7,2,3),sek=25,pos=[.42,.5],
  farben='#0a1440 #1f4bb0 #0fa3b0 #22d69a #dcfcc0 #8fe0f0 #9070f0 #52209a'),
 elefant=dict(ort=(.2925755,-.0149977,2.5e-3,0,5000,5,2,3),sek=26,pos=[.5,.5],
  farben='#1d0716 #5e0f2e #b3263a #ef6a3a #ffc27a #fff0d8 #e58fa0 #7a2c6b'),
 julia=dict(ort=(0,0,1.6,0,3000,2.6,2,2,.285,.01),sek=24,pos=[.28,.5],
  farben='#0b0b1e #2c2560 #6a45b8 #c77be0 #ffd9ec #f0a48c #b0563f #40203c'),
)
hexf=lambda s:np.array([[int(h[i:i+2],16)/255 for i in(1,3,5)] for h in s.split()])
M1=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]])
M2=np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.7827717662,-.8086757660]])
oklab=lambda c:np.cbrt((c**2.2)@M1.T)@M2.T
zurueck=lambda l:np.clip((l@np.linalg.inv(M2).T)**3@np.linalg.inv(M1).T,0,1)**(1/2.2)
def runde(f,n=96):
    """Geschlossener Farblauf, gleichmaessig fuers Auge (Oklab), weich gerundet"""
    l=oklab(hexf(f));m=len(l);t=np.arange(n)/n*m;i=t.astype(int);u=(t-i)[:,None];u=u*u*(3-2*u)*.5+u*.5
    return l[i%m]*(1-u)+l[(i+1)%m]*u
def farbtabellen(f):
    l=runde(f);h=l.copy();h[:,0]=.74+.23*(l[:,0]-l[:,0].min())/np.ptp(l[:,0]);h[:,1:]*=.92
    return {'dunkel':zurueck(l),'hell':zurueck(h)}
def pal(P,ph): n=len(P);f=(ph%1)*n;i=f.astype(int);u=(f-i)[...,None];return P[i%n]*(1-u)+P[(i+1)%n]*u
os.makedirs('bau',exist_ok=True)
subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','fraktal-szene.cpp','-o','bau/fraktal'],check=True)
Y,X=np.mgrid[0:H,0:W].astype(np.float32);vig=1-.30*((X/W-.5)**2*2+(Y/H-.5)**2*1.3)
rausch=np.random.default_rng(3).random((H,W))-.5
B=lambda f:'data:image/jpeg;base64,'+base64.b64encode(open(f'bau/{f}.jpg','rb').read()).decode()
Z=lambda P:[[int(round(c*255)) for c in z] for z in P]
for name in sys.argv[1:] or BILDER:
    b=BILDER[name];subprocess.run(['bau/fraktal','bau/f.bin',str(W),str(H),str(S)]+[str(v) for v in b['ort']],check=True)
    q=np.fromfile('bau/f.bin',np.float32).reshape(H,W,6);r,k=q[...,4],q[...,5];F=farbtabellen(b['farben'])
    def licht(t):          # Helligkeit der Farbe (Rotkanal) und weisser Glanz (Gruenkanal)
        kante=np.clip(r,0,1)**6
        if t=='dunkel': return (k*.96+r*.24).clip(0,1)*vig,kante*.10
        return (k*.97+r*.09).clip(0,1),(1-k)*.93
    p1,p2=(np.arctan2(q[...,i+1],q[...,i])/6.2832 for i in(0,2));l1,l2=(np.minimum(np.hypot(q[...,i],q[...,i+1]),1)[...,None] for i in(0,2))
    for t in F:
        a,g=licht(t);w=WELLE[t][:,None]
        c=np.clip((F[t].mean(0)*(1-l1)+pal(F[t],p1)*l1)*pal(w,p2)*a[...,None]+g[...,None],0,1)
        im=Image.fromarray((c*255).astype(np.uint8));im.save(f'bau/vorschau-{name}-{t}.png')
        Image.fromarray(np.clip(np.stack([a,g,a*0],-1)*255+rausch[...,None]*1.2+.5,0,255).astype(np.uint8)).save(f'bau/{name}-{t}.jpg',quality=66,subsampling=0)
        im.resize((960,540),3).save(f'bau/{name}-still-{t}.jpg',quality=60)
    if KLEIN: continue
    at=np.block([[q[...,0],q[...,1]],[q[...,2],q[...,3]]])*.5+.5;Image.fromarray((at*255+.5).clip(0,255).astype(np.uint8)).save(f'bau/{name}-phase.jpg',quality=82)
    bild=dict(film=1,stimmungen=['dunkel','hell'],pos=b['pos'],w=W,h=H,laeufe=[dict(sek=b['sek'],farben={t:Z(F[t]) for t in F}),dict(sek=15,farben={t:Z(np.repeat(WELLE[t][:,None],3,1)) for t in F})],
      lauf=B(name+'-phase'),dunkel=B(name+'-dunkel'),hell=B(name+'-hell'),still={t:B(f'{name}-still-{t}') for t in F})
    s=f'(window.CC_BILDER=window.CC_BILDER||{{}}).{name}='+json.dumps(bild,separators=(',',':'))+';\n';open(f'../{name}.js','w').write(s);print(name,len(s)//1000,'KB')
