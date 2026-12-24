"""Baut ../qualle.js: Rippenqualle im Meer, komplett aus Code, hell und dunkel.
Aufruf in diesem Ordner: python3 qualle.py  (braucht numpy, pillow und g++)
qualle-szene.cpp rechnet Tiere und Licht, dieses Skript malt Wasser, Lichtbahnen und Teilchen dazu.
Zwischenbilder und Vorschau (dunkel und hell, erster Moment) liegen danach in bau/."""
import base64,json,os,subprocess
import numpy as np
from PIL import Image,ImageFilter
os.makedirs('bau',exist_ok=True)
subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','qualle-szene.cpp','-o','bau/szene'],check=True)
W,H=1920,1080;subprocess.run(['bau/szene','bau/q.bin',str(W),str(H),'9'],check=True)
q=np.fromfile('bau/q.bin',np.float32).reshape(H,W,13)
Y,X=np.mgrid[0:H,0:W].astype(np.float32);r=np.random.default_rng(5)
def rau(sx,sy,seed,o=3):
    g=np.random.default_rng(seed);z=np.zeros((H,W),np.float32);a=1;t=0
    for k in range(o):
        z+=a*np.asarray(Image.fromarray(g.random((int(H/sy*2**k)+3,int(W/sx*2**k)+3)).astype(np.float32)).resize((W,H),3));t+=a;a*=.5
    return z/t
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def blur(a,s,f=4):
    k=np.asarray(Image.fromarray(a.astype(np.float32)).resize((W//f,H//f),4));rad=s/f;n=int(3*rad)+1;w=np.exp(-(np.arange(-n,n+1)/rad)**2/2);w/=w.sum()
    for ax in(0,1): k=np.apply_along_axis(lambda v:np.convolve(np.pad(v,n,'edge'),w,'valid'),ax,k)
    return np.asarray(Image.fromarray(k.astype(np.float32)).resize((W,H),3))
# Lichtbahnen aus einer Quelle oben links ausserhalb
ang=np.degrees(np.arctan2(X-420,Y+420));tief=np.sqrt((X-420)**2+(Y+420)**2)
w1=np.interp(ang,np.linspace(-60,80,200),np.convolve(np.random.default_rng(3).random(240),[.1,.25,.3,.25,.1],'valid')[:200])
bahn=np.clip((w1-.42)*3.2,0,1)**1.3*np.exp(-np.clip(tief-430,0,None)/520)*(.65+.7*rau(500,300,9))*np.exp(-((ang-10)/38)**2)
wolk=rau(700,420,4,4)
# Schwebeteilchen
tl=np.zeros((H,W),np.float32);tp=[]
for i in range(520):
    x,y=r.uniform(0,W),r.uniform(0,H);g=r.random();s=.7+1.0*g if g<.86 else r.uniform(2.5,9);a=r.uniform(.15,.8) if s<2 else r.uniform(.03,.10)
    n=int(s*3+2);x0,y0=max(0,int(x)-n),max(0,int(y)-n);sl=(slice(y0,min(H,int(y)+n)),slice(x0,min(W,int(x)+n)));d=np.hypot(X[sl]-x,Y[sl]-y);tl[sl]+=a*(np.exp(-(d/s)**2) if s<2 else ss(s*1.25,s*.75,d))
frei=1-np.clip(q[...,3],0,1)
# Laeufe zusammensetzen
A1=q[...,4:6]*1.0;halo=np.stack([blur(A1[...,k],16)*1.0+blur(A1[...,k],5,2)*.35 for k in(0,1)],-1);A1=A1*.95+halo*.55
A2=q[...,7:9]*1.0
pb=ang/13+.4*np.sin(ang/5);sb=bahn*frei*.30;pt_=X/W*3+Y/H*2+rau(90,90,12)*4;st=np.clip(tl,0,1)*frei*.5
for k,f in((0,np.cos),(1,np.sin)): A2[...,k]+=sb*f(6.2832*pb)+st*f(6.2832*pt_)
glanz=q[...,10:11];L=q[...,:3];gl=np.stack([blur(L[...,k],22)for k in range(3)],-1)
def ton(c): return np.clip(1-np.exp(-np.clip(c,0,None)*1.35),0,1)**(1/2.2)
h=np.clip(Y/H,0,1)[...,None];links=np.exp(-((X-560)/900)**2)[...,None]
d=np.array([.0012,.0045,.014])+np.array([.004,.060,.105])*(1-h)**2.1*(.35+.65*links)*(.6+.8*wolk[...,None])+np.array([.02,.16,.21])*bahn[...,None]*.55
vig=(1-.45*((X/W-.5)**2*2+(Y/H-.5)**2*1.4))[...,None]
dunkel=ton(d*vig*(1-.35*q[...,3:4])+L*1.05+gl*.22+glanz*np.array([.05,.09,.12])+np.array([.55,.85,1.])*tl[...,None]*.28*frei[...,None])
# hellere Fassung: gleiches Tier, tagblaues Wasser
hb=np.array([.006,.085,.21])+np.array([.05,.40,.46])*(1-h)**1.7*(.5+.6*links)*(.7+.6*wolk[...,None])+np.array([.10,.34,.36])*bahn[...,None]*.6
hell=ton(hb*vig*(1-.42*q[...,3:4])+L*1.10+gl*.25+glanz*np.array([.05,.09,.12])+np.array([.6,.9,1.])*tl[...,None]*.30*frei[...,None])
rng=np.random.default_rng(1).random((H,W,1))-.5    # feines Rauschen gegen Farbstufen
S=lambda a:Image.fromarray(np.clip(a*255+rng*1.4+.5,0,255).astype(np.uint8))
S(dunkel).save('bau/dunkel.jpg',quality=88,subsampling=0);S(hell).save('bau/hell.jpg',quality=88,subsampling=0)
def enc(v):
    m=np.hypot(v[...,0],v[...,1]);z=np.minimum(m,1)**.6/np.maximum(m,1e-6);return .5+.5*v*z[...,None]
e1,e2=enc(A1),enc(A2);atlas=np.block([[e1[...,0],e1[...,1]],[e2[...,0],e2[...,1]]]);Image.fromarray((atlas*255+.5).clip(0,255).astype(np.uint8)).save('bau/lauf.jpg',quality=88)
# Vorschau wie im Browser
R=lambda t:np.array([[int(c[i:i+2],16)/255 for i in(1,3,5)] for c in t.split()])
P1=R('#ff2f6d #ff7a2a #ffe04a #5dff7a #1fe8e0 #2a8cff #6a4bff #d040ff');P2=R('#062a48 #0f5c86 #35b4d8 #e6fdff #35b4d8 #0f5c86 #062a48 #041a30')
def pal(P,ph): f=(ph%1)*8;i=f.astype(int);u=(f-i)[...,None];return P[i%8]*(1-u)+P[(i+1)%8]*u
def misch(b,t,k):
    p1,p2=np.arctan2(A1[...,1],A1[...,0])/6.2832,np.arctan2(A2[...,1],A2[...,0])/6.2832;a1,a2=np.minimum(np.hypot(A1[...,0],A1[...,1]),1)[...,None],np.minimum(np.hypot(A2[...,0],A2[...,1]),1)[...,None]
    c=b*(1-k*a1)+pal(P1,p1-t/6)*a1;return np.clip(c*(1-k*a2*.8)+pal(P2,p2-t/9)*a2*(.9),0,1)
Image.fromarray((misch(dunkel,0,.3)*255).astype(np.uint8)).save('bau/vorschau-dunkel.png');Image.fromarray((misch(hell,0,.3)*255).astype(np.uint8)).save('bau/vorschau-hell.png')
# Datei fuer die Seite: zwei Grundbilder, der Atlas mit den festen Phasen und die zwei Farblaeufe
U=lambda f:'data:image/jpeg;base64,'+base64.b64encode(open(f,'rb').read()).decode()
F=lambda P:[[int(round(c*255)) for c in z] for z in P]
bild=dict(stimmungen=['dunkel','hell'],pos=[.69,.35],w=W,h=H,laeufe=[dict(sek=6,farben=F(P1)),dict(sek=9,farben=F(P2))],lauf=U('bau/lauf.jpg'),dunkel=U('bau/dunkel.jpg'),hell=U('bau/hell.jpg'))
open('../qualle.js','w').write('(window.CC_BILDER=window.CC_BILDER||{}).qualle='+json.dumps(bild,separators=(',',':'))+';\n')
