"""Baut ../seifenhaut.js: Seifenhaut in Grossaufnahme, hell und dunkel, komplett aus Code.
Aufruf in diesem Ordner: python3 seifenhaut.py  (braucht numpy, pillow und g++)
seifenhaut-szene.cpp rechnet die Dicke der Haut. Die Farbtabelle kommt aus der Interferenz des Lichts:
Jede Dicke hat ihre Farbe. Im Browser dreht sich nur diese Tabelle, die Dicke bleibt fest.
Zwischenbilder und Vorschau liegen danach in bau/."""
import base64,json,os,subprocess
import numpy as np
from PIL import Image
os.makedirs('bau',exist_ok=True)
subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','seifenhaut-szene.cpp','-o','bau/seifenhaut'],check=True)
W,H=1920,1080;subprocess.run(['bau/seifenhaut','bau/s.bin',str(W),str(H),'2'],check=True)
def interferenz(d,n=1.33):
    """Farbe einer Seifenhaut der Dicke d (nm) bei senkrechtem weissem Licht: Reflexion ueber das Spektrum, dann CIE 1931 -> lineares sRGB"""
    l=np.arange(380,781,4.);g=lambda m,a,b:np.exp(-.5*((l-m)/np.where(l<m,a,b))**2)
    X=1.056*g(599.8,37.9,31.)+.362*g(442.,16.,26.7)-.065*g(501.1,20.4,26.2);Y=.821*g(568.8,46.9,40.5)+.286*g(530.9,16.3,31.1);Z=1.217*g(437.,11.8,36.)+.681*g(459.,26.,13.8)
    R=np.sin(2*np.pi*n*np.asarray(d,float)[...,None]/l)**2
    weiss=np.array([X.sum(),Y.sum(),Z.sum()]);xyz=np.stack([(R*c).sum(-1) for c in(X,Y,Z)],-1)/weiss*np.array([.9505,1,1.089])
    return xyz@np.array([[3.2406,-1.5372,-.4986],[-.9689,1.8758,.0415],[.0557,-.2040,1.0570]]).T
def runde(n=96,a=175.,ord_=3,uebergang=.24):
    """Farblauf durch drei Ordnungen; am Ende weich in den Anfang ueberblendet, damit der Lauf keine Naht hat"""
    s=(500/2/1.33);D=s*ord_;t=np.arange(n)/n;c=interferenz(a+t*D);k=np.clip((t-(1-uebergang))/uebergang,0,1);k=(k*k*(3-2*k))[:,None]
    return c*(1-k)+interferenz(np.maximum(a+(t-1)*D,60))*k
g=lambda c:np.clip(c,0,1)**(1/2.2)
def satt(c,s): l=(c@np.array([.25,.6,.15]))[...,None];c=l+(c-l)*s;c=c-np.minimum(c.min(-1,keepdims=True),0);return c/np.maximum(c.max(-1,keepdims=True),1)
R=runde();FARBE={'dunkel':g(satt(R*.80,1.02)),'hell':1-(1-g(satt(R*.95,1.05)+.10))*.56}
WELLE={'dunkel':np.array([1,.95,.84,.70,.60,.60,.72,.90]),'hell':np.array([1,.985,.95,.905,.87,.87,.91,.97])}
q=np.fromfile('bau/s.bin',np.float32).reshape(H,W,6);Y,X=np.mgrid[0:H,0:W].astype(np.float32)
relief,deck=q[...,4],q[...,5];vig=1-.34*((X/W-.5)**2*2+(Y/H-.5)**2*1.3)
# Spiegelung eines grossen weichen Fensters, leicht ueber die Haut verzogen
u=X/H+.35*Y/H+relief*.10;glanz=np.exp(-((u-1.52)/.085)**4)*.5+np.exp(-((u-1.76)/.050)**4)*.28;glanz=glanz*np.clip(1.15-Y/H*1.1,0,1)
rausch=np.random.default_rng(3).random((H,W))-.5
def licht(t):          # Helligkeit der Farbe (Rotkanal) und weisser Glanz (Gruenkanal)
    if t=='dunkel': a=np.clip(.90+relief*.55,.4,1)*vig*(.045+.955*deck);b=glanz*(.10+.10*deck)
    else: a=np.clip(.95+relief*.30,.6,1)*(1-(1-vig)*.35);b=glanz*.45+np.clip(relief,0,1)*.10
    return a,b
def pal(P,ph): n=len(P);f=(ph%1)*n;i=f.astype(int);u=(f-i)[...,None];return P[i%n]*(1-u)+P[(i+1)%n]*u
p1,p2=(np.arctan2(q[...,k+1],q[...,k])/6.2832 for k in(0,2))
for t in FARBE:
    a,b=licht(t);rgb=np.stack([a,b,a*0],-1);Image.fromarray(np.clip(rgb*255+rausch[...,None]*1.2+.5,0,255).astype(np.uint8)).save(f'bau/s-{t}.jpg',quality=88,subsampling=0)
    c=np.clip(pal(FARBE[t],p1)*a[...,None]*pal(WELLE[t][:,None],p2)+b[...,None],0,1);im=Image.fromarray((c*255).astype(np.uint8));im.save(f'bau/vorschau-seifenhaut-{t}.png');im.resize((960,540),3).save(f'bau/s-still-{t}.jpg',quality=80)
at=np.block([[q[...,0],q[...,1]],[q[...,2],q[...,3]]])*.5+.5;Image.fromarray((at*255+.5).clip(0,255).astype(np.uint8)).save('bau/s-phase.jpg',quality=88)
B=lambda f:'data:image/jpeg;base64,'+base64.b64encode(open(f'bau/s-{f}.jpg','rb').read()).decode()
Z=lambda P:[[int(round(c*255)) for c in z] for z in P]
bild=dict(film=1,stimmungen=['dunkel','hell'],pos=[.62,.5],w=W,h=H,laeufe=[dict(sek=30,farben={t:Z(FARBE[t]) for t in FARBE}),dict(sek=13,farben={t:Z(np.repeat(WELLE[t][:,None],3,1)) for t in WELLE})],
  lauf=B('phase'),dunkel=B('dunkel'),hell=B('hell'),still={t:B('still-'+t) for t in FARBE})
open('../seifenhaut.js','w').write('(window.CC_BILDER=window.CC_BILDER||{}).seifenhaut='+json.dumps(bild,separators=(',',':'))+';\n')
