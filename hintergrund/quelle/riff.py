"""Baut ../rifftag.js und ../riffnacht.js: belebtes seichtes Riff, komplett aus Code.
Aufruf in diesem Ordner: python3 riff.py  (braucht numpy, pillow und g++)
riff-szene.cpp und riff-tiere.h rechnen Riff, Tiere und Licht. Fuer jeden Bildpunkt wird das Lichtnetz der
Sonne ueber einen ganzen Umlauf gerechnet: Der Zeitpunkt der groessten Helligkeit wird seine feste Stelle im Farblauf.
Zwischenbilder und Vorschau liegen danach in bau/."""
import base64,json,os,subprocess,sys
import numpy as np
from PIL import Image
if len(sys.argv)<2:      # ohne Angabe: erst uebersetzen, dann beide Fassungen bauen
    os.makedirs('bau',exist_ok=True)
    subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','riff-szene.cpp','-o','bau/riff'],check=True)
    for t in('tag','nacht'): subprocess.run([sys.executable,'riff.py',t],check=True)
    sys.exit()
T=sys.argv[1];subprocess.run(['bau/riff',f'bau/{T}.bin','1920','1080','2',T],check=True)
N=T=='nacht';W,H=1920,1080;q=np.fromfile(f'bau/{T}.bin',np.float32).reshape(H,W,15).copy()
Y,X=np.mgrid[0:H,0:W].astype(np.float32);r=np.random.default_rng(5)
def blur(a,s,f=4):
    k=np.asarray(Image.fromarray(a.astype(np.float32)).resize((W//f,H//f),4));rad=s/f;n=int(3*rad)+1;w=np.exp(-(np.arange(-n,n+1)/rad)**2/2);w/=w.sum()
    for ax in(0,1): k=np.apply_along_axis(lambda v:np.convolve(np.pad(v,n,'edge'),w,'valid'),ax,k)
    return np.asarray(Image.fromarray(k.astype(np.float32)).resize((W,H),3))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# Schwebeteilchen, bei Nacht mit Leuchtplankton im Lauf B
for i in range(420):
    x,y=r.uniform(0,W),r.uniform(0,H);fern=r.random()<.93;s=r.uniform(.6,1.3) if fern else r.uniform(2.5,7);a=(r.uniform(.03,.16) if fern else r.uniform(.008,.022))*(.12 if N else 1)
    n=int(s*3+2);sl=(slice(max(0,int(y)-n),min(H,int(y)+n)),slice(max(0,int(x)-n),min(W,int(x)+n)));d=np.hypot(X[sl]-x,Y[sl]-y);m=a*(np.exp(-(d/s)**2) if fern else ss(s*1.25,s*.7,d));q[sl][...,:3]+=m[...,None]*np.array([.8,1.,1.])
    if N and fern and r.random()<.5:
        m=(m*r.uniform(8,40))[...,None]*np.array([.16,.80,1.]);w=m@np.array([.25,.45,.30]);p=r.random()*6.2832;q[sl][...,9:12]+=m;q[sl][...,12]+=w*np.cos(p);q[sl][...,13]+=w*np.sin(p);q[sl][...,14]+=w
for k in range(3,15): q[...,k]+=(.10 if N else .04)*blur(q[...,k],7,2)+(.06 if N else .025)*blur(q[...,k],30)
vig=(1-(.42 if N else .20)*((X/W-.5)**2*2+(Y/H-.5)**2*1.3))[...,None]
def ton(c):
    c=np.clip(c,0,None);l=(c@np.array([.25,.6,.15]))[...,None];c=np.clip(l+(c-l)*(1.12 if N else 1.28),0,None)
    return np.clip(1-np.exp(-c*(2.6 if N else 1.25)),0,1)**(1/(2.05 if N else 1.95))
g=ton(q[...,:3]*vig);tief=lambda c:ton(q[...,:3]*vig+c*vig)
Li=[1-(1-tief(q[...,a:a+3]*1.25))/np.maximum(1-g,1e-3) for a in(3,9)]     # Licht als "negativ multipliziert" ueber dem Grundbild
# Stelle im Farblauf in halber Aufloesung, nach Helligkeit gewichtet; dunkle Bereiche uebernehmen die Umgebung
def halb(a):
    w=q[...,a:a+3];z=w+.02*np.stack([blur(w[...,k],24,8)for k in range(3)],-1);z=z.reshape(H//2,2,W//2,2,3).sum((1,3));return z[...,:2]/np.maximum(z[...,2:],1e-7)
Pk=[halb(a) for a in(6,12)];Ph=[np.repeat(np.repeat(p,2,0),2,1) for p in Pk]
rng=r.random((H,W,1))-.5
S=lambda a,f,Q:Image.fromarray(np.clip(a*255+rng*1.2+.5,0,255).astype(np.uint8)).save(f,quality=Q,subsampling=0)
S(g,f'bau/{T}-grund.jpg',84);[S(Li[i],f'bau/{T}-licht{i}.jpg',76) for i in(0,1)]
at=np.block([[Pk[0][...,0],Pk[0][...,1]],[Pk[1][...,0],Pk[1][...,1]]])*.5+.5;Image.fromarray((at*255+.5).clip(0,255).astype(np.uint8)).save(f'bau/{T}-phase.jpg',quality=72)
R=lambda t:np.array([[int(c[i:i+2],16)/255 for i in(1,3,5)] for c in t.split()])
PA=R('#ffffff #6c6c6c #1c1c1c #000000 #000000 #000000 #1c1c1c #6c6c6c');PB=R('#ffffff #d8f0f4 #8cc4d0 #4a8698 #30687c #4a8698 #8cc4d0 #d8f0f4')
if N: PB=R('#ffffff #d0f0ff #86b8ec #3c62a0 #1c2c54 #1c2c54 #4074a8 #a8e0f0')
def pal(P,ph): f=(ph%1)*8;i=f.astype(int);u=(f-i)[...,None];return P[i%8]*(1-u)+P[(i+1)%8]*u
def misch(t):
    c=g
    for L,P,p,sek in((Li[0],PA,Ph[0],6),(Li[1],PB,Ph[1],8)):
        k=np.minimum(np.hypot(p[...,0],p[...,1]),1)[...,None];c=1-(1-c)*(1-L*(P.mean(0)*(1-k)+pal(P,np.arctan2(p[...,1],p[...,0])/6.2832-t/sek)*k))
    return c
for i,t in enumerate((0,2.5)): Image.fromarray((misch(t)*255).clip(0,255).astype(np.uint8)).save(f'bau/vorschau-{T}{i}.png')
U=lambda f:'data:image/jpeg;base64,'+base64.b64encode(open(f'bau/{T}-{f}.jpg','rb').read()).decode()
F=lambda P:[[int(round(c*255)) for c in z] for z in P]
bild=dict(stimmungen=[T],pos=[.70,.5],w=W,h=H,laeufe=[dict(sek=6,farben=F(PA)),dict(sek=8,farben=F(PB))],lauf=U('phase'),licht=[U('licht0'),U('licht1')])
bild[T]=U('grund')
open(f'../riff{T}.js','w').write(f'(window.CC_BILDER=window.CC_BILDER||{{}}).riff{T}='+json.dumps(bild,separators=(',',':'))+';\n')
