"""Baut ../tiefsee.js: Tiefsee-Landschaft mit leuchtenden Tieren, komplett aus Code.
Aufruf in diesem Ordner: python3 tiefsee.py  (braucht numpy, pillow und g++)
tiefsee-szene.cpp und tiefsee-tiere.h rechnen Landschaft, Tiere und Licht. Dieses Skript trennt das
Ergebnis in Grundbild, zwei Lichtbilder und die feste Stelle jedes Bildpunkts im Farblauf.
Zwischenbilder und Vorschau liegen danach in bau/."""
import base64,json,os,subprocess
import numpy as np
from PIL import Image
os.makedirs('bau',exist_ok=True)
subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','tiefsee-szene.cpp','-o','bau/tiefsee'],check=True)
W,H=1920,1080;subprocess.run(['bau/tiefsee','bau/t.bin',str(W),str(H),'2'],check=True)
q=np.fromfile('bau/t.bin',np.float32).reshape(H,W,15).copy()
Y,X=np.mgrid[0:H,0:W].astype(np.float32);r=np.random.default_rng(5)
def blur(a,s,f=4):
    k=np.asarray(Image.fromarray(a.astype(np.float32)).resize((W//f,H//f),4));rad=s/f;n=int(3*rad)+1;w=np.exp(-(np.arange(-n,n+1)/rad)**2/2);w/=w.sum()
    for ax in(0,1): k=np.apply_along_axis(lambda v:np.convolve(np.pad(v,n,'edge'),w,'valid'),ax,k)
    return np.asarray(Image.fromarray(k.astype(np.float32)).resize((W,H),3))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# Schwebeteilchen: Meeresschnee im Grundbild, Leuchtplankton im Lauf B
for i in range(760):
    x,y=r.uniform(0,W),r.uniform(0,H);g=r.random();fern=g<.90;s=r.uniform(.6,1.5) if fern else r.uniform(2.5,8);a=r.uniform(.02,.14) if fern else r.uniform(.006,.018)
    n=int(s*3+2);sl=(slice(max(0,int(y)-n),min(H,int(y)+n)),slice(max(0,int(x)-n),min(W,int(x)+n)));d=np.hypot(X[sl]-x,Y[sl]-y);m=a*(np.exp(-(d/s)**2) if fern else ss(s*1.25,s*.7,d))
    if fern and r.random()<.30:
        c=np.array([.16,.80,1.])*r.uniform(1.5,7);p=r.random()*6.2832;m=m[...,None]*c;w=m@np.array([.25,.45,.30]);q[sl][...,9:12]+=m;q[sl][...,12]+=w*np.cos(p);q[sl][...,13]+=w*np.sin(p);q[sl][...,14]+=w
    else: q[sl][...,:3]+=m[...,None]*np.array([.45,.75,.9])*.8
# Ueberstrahlen heller Stellen
for k in range(3,15):
    q[...,k]+=.10*blur(q[...,k],7,2)+.07*blur(q[...,k],30)
vig=(1-.42*((X/W-.5)**2*2+(Y/H-.5)**2*1.3))[...,None]
ton=lambda c:np.clip(1-np.exp(-np.clip(c,0,None)*1.7),0,1)**(1/2.02)
g=ton(q[...,:3]*vig);tief=lambda c:ton(q[...,:3]*vig+c*vig)
Li=[1-(1-tief(q[...,a:a+3]*1.25))/np.maximum(1-g,1e-3) for a in(3,9)]     # Licht als "negativ multipliziert" ueber dem Grundbild
# Stelle im Farblauf in halber Aufloesung, nach Helligkeit gewichtet; dunkle Bereiche uebernehmen die Umgebung
def halb(a):
    w=q[...,a:a+3];z=w+.02*np.stack([blur(w[...,k],24,8)for k in range(3)],-1);z=z.reshape(H//2,2,W//2,2,3).sum((1,3));return z[...,:2]/np.maximum(z[...,2:],1e-7)
Pk=[halb(a) for a in(6,12)];Ph=[np.repeat(np.repeat(p,2,0),2,1) for p in Pk]
rng=r.random((H,W,1))-.5
S=lambda a,f,Q:Image.fromarray(np.clip(a*255+rng*1.2+.5,0,255).astype(np.uint8)).save(f,quality=Q,subsampling=0)
S(g,'bau/grund.jpg',86)
for i in(0,1): S(Li[i],f'bau/licht{i}.jpg',84)
at=np.block([[Pk[0][...,0],Pk[0][...,1]],[Pk[1][...,0],Pk[1][...,1]]])*.5+.5;Image.fromarray((at*255+.5).clip(0,255).astype(np.uint8)).save('bau/phase.jpg',quality=80)
R=lambda t:np.array([[int(c[i:i+2],16)/255 for i in(1,3,5)] for c in t.split()])
PA=R('#ffffff #d2ecff #82b4f4 #3a62a4 #182a50 #182a50 #3f70a8 #a4dcf0');PB=R('#ffffff #c4e8ff #76a4ea #32508c #16264a #16264a #325c94 #9cd8f0')
def pal(P,ph): f=(ph%1)*8;i=f.astype(int);u=(f-i)[...,None];return P[i%8]*(1-u)+P[(i+1)%8]*u
def misch(t):
    c=g
    for L,P,p,sek in((Li[0],PA,Ph[0],7),(Li[1],PB,Ph[1],5)):
        k=np.minimum(np.hypot(p[...,0],p[...,1]),1)[...,None];c=1-(1-c)*(1-L*(P.mean(0)*(1-k)+pal(P,np.arctan2(p[...,1],p[...,0])/6.2832-t/sek)*k))
    return c
for i,t in enumerate((0,2.5)): Image.fromarray((misch(t)*255).clip(0,255).astype(np.uint8)).save(f'bau/vorschau-tiefsee{i}.png')
U=lambda f:'data:image/jpeg;base64,'+base64.b64encode(open(f,'rb').read()).decode()
F=lambda P:[[int(round(c*255)) for c in z] for z in P]
bild=dict(stimmungen=['dunkel'],pos=[.70,.5],w=W,h=H,laeufe=[dict(sek=7,farben=F(PA)),dict(sek=5,farben=F(PB))],lauf=U('bau/phase.jpg'),licht=[U('bau/licht0.jpg'),U('bau/licht1.jpg')],dunkel=U('bau/grund.jpg'))
open('../tiefsee.js','w').write('(window.CC_BILDER=window.CC_BILDER||{}).tiefsee='+json.dumps(bild,separators=(',',':'))+';\n')
