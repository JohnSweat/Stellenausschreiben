"""Baut ../bergsee.js. Das Motiv ist komplett Code: bergsee-szene.cpp rechnet Formen, Licht und Spiegelung,
dieses Skript malt daraus das Pixelbild mit drei Paletten (Tag, Abend, Nacht) und den Zyklen.
Aufruf in diesem Ordner (braucht g++, numpy, pillow):
  g++ -O3 -march=native -ffast-math -fopenmp bergsee-szene.cpp -o szene && ./szene g.bin && python3 bergsee.py"""
import sys
import numpy as np
from PIL import Image,ImageDraw
W,H,N=640,360,32
Y,X=np.mgrid[0:H,0:W].astype(np.float32);T=np.arange(N)/N
from werkzeug import noise
B8=np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]])/64
BAY=np.tile(B8,(H//8+1,W//8+1))[:H,:W].astype(np.float32)*.86+.07
hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)
R=lambda s:np.array([hx(c) for c in s.split()])
ridge=lambda p,k:np.maximum(0,np.cos(2*np.pi*p))**k
RAMP={ # Tag, Abend, Nacht
'fels':['#1c1830 #37304c #5a4a5c #846a66 #b28c72 #d8b48c #f6deb4','#141230 #272250 #453868 #74486c #b0605e #e8925c #ffce88','#04050f #0a0f26 #131c3c #1f2d56 #324674 #547098 #8caccc'],
'block':['#161a28 #2e3444 #4e5564 #757c84 #a0a49e #c8c8b4 #f0eed4','#12122a #242446 #403c60 #6a5470 #a0746c #dca070 #ffd69a','#04060e #0a1022 #141e38 #223152 #384e72 #5c7a9a #98b8d0'],
'gras':['#0c2420 #163c26 #28582a #457a2c #72a032 #a6c840 #e6ee7c','#0c1228 #162638 #28403c #4e5a38 #8c803a #d0a844 #ffdc78','#03070f #07121f #0c1f30 #143146 #20495a #386a74 #6c9ca2'],
'baum':['#08161c #0e2a2a #174334 #26613a #458440 #7cac48 #c2d86a','#0a0e24 #121e34 #1e3440 #3a4a3c #6e6a38 #b49040 #f2c462','#02050c #050d1a #091828 #10283c #1a3e50 #30606c #5e9098'],
'blatt':['#07201c #0c3a26 #15602e #2a8a34 #58b43c #a0da50 #eefa98','#0a1026 #12243a #1e4440 #4a6438 #989038 #e2b844 #ffe88c','#02060e #06101e #0a1e30 #103248 #1c4c5e #38727c #74a8ac'],
'schnee':['#4e6aa4 #6e8cc0 #94b0d8 #bcd0ea #dfeaf6 #ffffff','#34366e #5a4c8c #96629a #dc7c8c #ffac84 #ffe0b0','#0c1430 #1a274e #2e4270 #4c6694 #7c98be #b8cee6'],
'holz':['#1e1018 #3c1f1e #643424 #8e4e2c #b87038 #e09c54 #fcd08c','#160c20 #2e1830 #502838 #84403a #c06640 #f09a50 #ffd08a','#05050d #0c0c1e #161a30 #242a44 #3a4460 #5c6a84 #90a4b8'],
'dach':['#1c1420 #38242e #5a3a3c #805448 #a8745a #d09c74 #f0c89c','#14102a #28203e #443250 #6e4654 #a4645a #dc9264 #ffc88c','#04060e #0a0f20 #131c34 #1f2c4c #324468 #52688c #86a0c0'],
'enzian':['#1c1c6a #3030a8 #4c50e0 #8088ff','#1e1450 #3c2888 #6a48b8 #b080d8','#060a24 #0c1440 #1a2860 #3a4c88'],
'rose':['#6a1440 #b02860 #ec5888 #ffa8c0','#4a1048 #8c2458 #d85468 #ffa088','#100a24 #201640 #3c2c60 #6c5890'],
'weiss':['#8a90a8 #c4c8d0 #f4f4ec #ffffff','#5c4a80 #a8788c #f0b490 #ffe8c0','#182446 #344a74 #6480a8 #a8c0dc'],
'gelb':['#a05c08 #e09810 #ffd030 #fff48c','#80381c #cc7020 #ffb038 #ffe48c','#141830 #2c3448 #505c6c #889498'],
}
RAMP={k:[R(x) for x in v] for k,v in RAMP.items()};MATS=list(RAMP);MI={k:i for i,k in enumerate(MATS)}
g=np.fromfile('g.bin',np.float32).reshape(2,H,W,13);a,b=g
def ramp(mat,mood,v,L=13):
    """Wert 0..1 -> Farbe, geordnet gerastert auf L Stufen"""
    q=np.clip(np.floor(np.clip(v,0,1)*(L-1)+BAY),0,L-1)/(L-1);o=np.zeros(v.shape+(3,),np.float32)
    for i,k in enumerate(MATS):
        m=mat==i
        if m.any():
            r=RAMP[k][mood];xs=np.linspace(0,1,len(r))
            for c in range(3): o[m,c]=np.interp(q[m],xs,r[:,c])
    return o
HAZE=[hx('#a4c6ea'),hx('#9c6c98'),hx('#1a2856')]
# Himmel je Stimmung
SKY=[R('#1b58b8 #2f7ad2 #5aa4e4 #92c8ee #c8e6f2'),R('#262662 #4a3a84 #8c5096 #d4708a #ff9e74 #ffcc88'),R('#02040f #050b22 #0a1638 #142650 #20386a')]
cf=noise(150,46,51,5)+.10*noise(38,14,52,4);cf2=np.roll(np.roll(cf,5,1),7,0)
def sky(mood):
    t=np.clip((Y+4)/168,0,1);L=20;q=np.clip(np.floor(t*(L-1)+BAY),0,L-1)/(L-1);r=SKY[mood];xs=np.linspace(0,1,len(r));o=np.stack([np.interp(q,xs,r[:,c]) for c in range(3)],-1)
    d=np.clip((cf-.535)*26,0,1);l=np.clip(.55+(cf-cf2)*7+(.25-.4*(Y/150)),0,1)
    cr=[R('#7c9cd0 #a4bce0 #d0dcee #f8f8f4 #ffffff'),R('#4c3c80 #84508c #d06a84 #ff9c78 #ffdc9c'),R('#0c1532 #142044 #22325c #38507c #6480a4')][mood]
    ql=np.clip(np.floor(l*7+BAY),0,7)/7;c=np.stack([np.interp(ql,np.linspace(0,1,5),cr[:,k]) for k in range(3)],-1)
    return np.where((d>BAY)[...,None],c,o)

# ---------- G-Buffer -> Material + Helligkeit je Stimmung
def werte(o):
    m0,ny,py=o[...,0].astype(int),o[...,6],o[...,3];s,ao=o[...,8:11].copy(),o[...,11];mas=m0==3;s[mas,1]=np.maximum(0,o[mas][:,5:8]@np.array([-.51,.275,-.815]))*1.05;ht=np.isin(m0,[9,10,12]);s[ht,1]*=.62;gh=(m0==1)&(o[...,4]>30)&(o[...,4]<46)&(py<3);s[gh,1]*=.72
    n1,n2=noise(9,6,61,3),noise(3,3,62,1);st=noise(60,3,63,3)
    mat=np.full(m0.shape,MI['fels']);fels=m0==1
    mat[fels&((ny>.66+.2*(n1-.5))|((o[...,4]<70)&(ny>.40+.9*np.clip(n1-.62,0,1))&(py<14)))]=MI['gras']
    mat[m0==5]=MI['block'];mat[(m0==5)&(ny>.78)&(n1>.55)]=MI['gras']
    mat[(m0==3)&(ny>.40+.3*(n1-.5)-(py-40)*.005)]=MI['schnee']
    mat[m0==4]=MI['baum'];mat[m0==9]=MI['holz'];mat[m0==10]=MI['dach'];mat[m0==12]=MI['block']
    amb=ao*(.55+.45*ny);tex=(n2-.5)*.10+(n1-.5)*.12+(st-.5)*.10*(mat==MI['fels'])
    tex=np.where(np.isin(mat,[MI['holz'],MI['dach']]),(n2-.5)*.06,tex)
    v=np.stack([.06+.27*amb+.74*s[...,0]**.85+tex,.05+.27*amb+.80*s[...,1]**.8+tex,.05+.25*amb+.62*s[...,2]**.9+tex],-1)
    t=m0==4;v[t]=v[t]*.66+.08+(n2[t]-.5)[:,None]*.22+.07*np.clip(-o[t][:,5],-1,1)[:,None]
    sn=mat==MI['schnee'];v[sn]=.12+.9*v[sn]
    hz=1-np.exp(-np.maximum(0,o[...,1]-26)/230);hz=np.stack([hz*.80,hz*.72,hz*.86],-1);hz[m0==0]=0
    return m0,mat,v,hz
def farbe(mat,v,hz):
    o=[]
    for k in range(3):
        c=ramp(mat,k,v[...,k]);q=np.floor(hz[...,k]*16+BAY)/16;o.append(c*(1-q[...,None])+HAZE[k]*q[...,None])
    return np.concatenate(o,-1)
m0,mat,v,hz=werte(a);HM=[sky(k) for k in range(3)]
r1=np.random.default_rng(3)
LI=np.clip(v,0,1)          # Szenenlicht, fuer gestempelte Pflanzen
tief=a[...,1].copy();tief[m0==0]=999
# ---------- Pflanzen stempeln
def setz(x,y,mn,val,d):
    if 0<=x<W and 0<=y<H and tief[y,x]>=d-1.5:
        mat[y,x]=MI[mn];v[y,x]=val;hz[y,x]=0 if d<27 else hz[y,x]
def licht(x,y,r=5):
    y0,y1,x0,x1=max(0,y-r),min(H,y+r+1),max(0,x-r),min(W,x+r+1);return LI[y0:y1,x0:x1].reshape(-1,3).mean(0)
wiese=(mat==MI['gras'])&(a[...,1]<75);ys,xs=np.nonzero(wiese)
o=np.argsort(a[ys,xs,1])[::-1];ys,xs=ys[o],xs[o]
clump=noise(26,9,71,3);blz=noise(34,12,72,2)
for y,x in zip(ys,xs):
    t=a[y,x,1];p=.42*min(1,(22/t))**.5
    if r1.random()>p or m0[y,x]==5 and r1.random()<.5: continue
    h=(62/t)*(.7+1.1*clump[y,x])*r1.uniform(.5,1.25);h=int(np.clip(h,1,9));le=r1.uniform(-.55,.55)
    base=LI[y,x]*(.62+.75*(clump[y,x]-.2))+r1.uniform(-.05,.05)
    for i in range(h): setz(int(x+le*i*i/max(3,h)),y-i,'gras',base*(.62+.62*i/h)+.03*i/h,t)
# Blumen
for _ in range(900):
    i=r1.integers(len(ys));y,x=ys[i],xs[i];t=a[y,x,1]
    if t>48 or blz[y,x]<.50: continue
    art=['enzian','rose','weiss','gelb','weiss'][int(noise_k:=(int(x//46)+int(y//30))*7%5)] if r1.random()<.75 else ['gelb','weiss','enzian'][r1.integers(3)]
    l=licht(x,y,2);h=int(np.clip(90/t,1,5))
    for j in range(h): setz(x,y-j,'gras',l*.7,t)
    big=t<24;y-=h
    for dx,dy,q in ([(0,0,.75),(1,0,.6),(0,1,.35),(-1,0,1.),(0,-1,1.)] if big else [(0,0,.85)]+([(1,0,.5)] if t<34 else [])): setz(x+dx,y+dy,art,np.clip(l*1.1,.12,.9)*.55+q*.5*np.clip(l+.25,0,1),t)
    if big: setz(x,y,'gelb',l+.2,t)
def blaetter(cx,cy,rx,ry,n,gr,d,li,mn='blatt',tief_=.0):
    """Busch: Blattbueschel von hinten nach vorn, oben links hell, unten rechts dunkel"""
    P=[]
    for i in range(n):
        an,r=r1.uniform(0,6.283),r1.random()**.5;P.append((cx+rx*r*np.cos(an),cy+ry*r*np.sin(an),r))
    P.sort(key=lambda p:p[1]+r1.uniform(-gr*2,gr*2))
    for px,py,r in P:
        nx,ny=(px-cx)/rx,(py-cy)/ry;hell=np.clip(.50-.34*nx-.52*ny,0,1);w=r1.uniform(-.7,.7)+.9*nx;s=gr*r1.uniform(.7,1.25)
        for dy in range(-int(s)-1,int(s)+2):
            for dx in range(-int(s*1.7)-1,int(s*1.7)+2):
                u=dx*np.cos(w)+dy*np.sin(w);q=-dx*np.sin(w)+dy*np.cos(w);e=(u/(s*1.6))**2+(q/(s*.8))**2
                if e<1:
                    f=.16+.72*hell+(-.20*q/s-.10*u/s)+(-.13 if abs(q)<.45 and s>2 else 0);f=f*.9 if e<.62 else f*.52
                    setz(int(px+dx),int(py+dy),mn,np.clip(f*li,0,1),d)
def farn(x,y,l,w,li,d):
    for sgn in range(1):
        px,py=x,y
        for i in range(int(l)):
            f=i/l;px+=np.cos(w);py+=np.sin(w);w+=.028*(1 if np.cos(w)>0 else -1)
            b=(1-f)**.7*min(1,f*6+.3)*l*.24
            for s in(-1,1):
                if i%2==0:
                    for j in range(int(b)):
                        k=w+s*1.15;setz(int(px+np.cos(k)*j),int(py+np.sin(k)*j+j*j*.02),'blatt',li*np.clip(.34+.42*(s*np.cos(w)<0)+.22*j/(b+1)+.1*f,0,1),d)
            setz(int(px),int(py),'blatt',li*.8,d)
SV=np.array([1.,.62,.50])   # Vordergrund je Stimmung
# Latschen und Buesche am Ufer
for x,y,rx,ry,n,gr,d in [(196,232,22,9,130,1.3,33),(236,246,11,6,60,1.2,30),(402,248,14,7,80,1.3,28),(446,262,20,9,110,1.5,24),(560,240,26,11,150,1.4,28),(610,226,24,10,120,1.3,33),(154,244,20,10,110,1.5,28)]:
    l=licht(x,y,8);blaetter(x,y,rx,ry,n,gr,d,.55+l*1.0)
for x,y,rx,ry,n,gr in [(8,322,58,52,330,2.7),(66,352,40,24,170,2.5),(634,322,54,46,300,2.7),(566,356,46,20,170,2.4)]: blaetter(x,y,rx,ry,n,gr,12,SV*1.12)
for x,y,l,w in [(92,356,44,-1.1),(96,358,46,-.6),(88,358,40,-1.75),(98,360,38,-.25),(536,358,42,-2.1),(530,360,44,-2.65),(540,358,42,-1.5),(548,360,36,-1.0)]: farn(x,y,l,w,SV*1.05,12)
# ---------- Haengende Fichtenaeste oben (Rahmen)
def nadel(x,y,l,w,li):
    """kleiner Zweig: Achse mit kurzen Nadeln, Oberseite hell"""
    for k in range(int(l)):
        x+=np.cos(w);y+=np.sin(w);w+=.012*np.cos(w);n=2.2+2.6*(1-abs(2*k/l-.8))
        for s in(-1,1):
            for q in range(1,int(n)+1):
                ww=w+s*.85;up=np.sin(ww)<np.sin(w);setz(int(x+q*np.cos(ww)),int(y+q*np.sin(ww)),'baum',SV*li*((.66 if up else .30)+.05*q-.12*(k%3==0)),11)
        setz(int(x),int(y),'holz',SV*li*.34,11)
def ast(x,y,l,w,dicke):
    for i in range(int(l)):
        f=i/l;x+=np.cos(w);y+=np.sin(w);w+=.004
        for j in range(max(1,int(dicke*(1-f)))): setz(int(x),int(y+j),'holz',SV*(.42-.10*j),11)
        if i%9==4:
            q=(1-f)**.55*30+7
            nadel(x,y,q*r1.uniform(.8,1.1),w+r1.uniform(.75,1.05),r1.uniform(.7,.95));nadel(x,y,q*.55*r1.uniform(.7,1.1),w-r1.uniform(.55,.9),r1.uniform(.95,1.2))
    nadel(x,y,12,w,1.1)
for q in [(-6,6,104,.13,5),(-6,44,66,.26,4),(-6,-6,132,.05,4),(646,2,74,3.0,4)]: ast(*q)
FAR=farbe(np.clip(mat,0,None),v,hz)
himmel=(m0==0)&(tief>900)&(hz.sum(-1)==0)&~np.isin(mat,[MI['blatt'],MI['baum'],MI['holz'],MI['gras']])
FAR[himmel]=np.concatenate(HM,-1)[himmel]

# ---------- Zyklen: Zeilen mit N Farben je Stimmung (9 Kanaele)
row=np.full((H,W),-1,np.int32);phi=np.zeros((H,W),np.int32);ROWS=[]
def kmeans(P,K,it=5):
    P=P.astype(np.float32);r=np.random.default_rng(1)
    if len(np.unique(P,axis=0))<=K: u,q=np.unique(P,axis=0,return_inverse=True);return u,q.ravel()
    C=P[r.choice(len(P),K,replace=False)]
    def zu(P):
        q=np.empty(len(P),int)
        for i in range(0,len(P),20000):
            Q=P[i:i+20000];q[i:i+20000]=np.argmin((C*C).sum(1)-2*Q@C.T,1)
        return q
    S=P[r.choice(len(P),min(len(P),30000),replace=False)]
    for _ in range(it):
        q=zu(S)
        n=np.bincount(q,minlength=K)
        for c in range(9): C[:,c]=np.where(n>0,np.bincount(q,S[:,c],K)/np.maximum(n,1),C[:,c])
    return C,zu(P)
def zyk(m,ph,amp,wave,sec,K,lv=4):
    """alle Pixel in m: Farbgruppe x Staerke -> eigener Palettenbereich"""
    C,q=kmeans(FAR[m],K);A=np.clip(np.round((amp[m] if isinstance(amp,np.ndarray) else np.full(m.sum(),amp))*lv),0,lv).astype(int)
    key=q*(lv+1)+A;u,inv=np.unique(key,return_inverse=True);b=len(ROWS)
    for k in u: ROWS.append((np.clip(wave(C[k//(lv+1)][None],(k%(lv+1))/lv),0,255),sec))
    row[m]=b+inv.ravel();phi[m]=np.floor((ph[m]%1)*N).astype(int)%N
M9=lambda a,b,c:np.concatenate([hx(a),hx(b),hx(c)])
def rampe(txt,v,L=14):
    q=np.clip(np.floor(np.clip(v,0,1)*(L-1)+BAY[...,None]),0,L-1)/(L-1);o=[]
    for k in range(3):
        rr=R(txt[k]);xs=np.linspace(0,1,len(rr));o+=[np.interp(q[...,k],xs,rr[:,c]) for c in range(3)]
    return np.stack(o,-1).astype(np.float32)
def tex(u,vv,seed):
    t=np.random.default_rng(seed).random((256,256)).astype(np.float32);i,j=np.floor(u).astype(int),np.floor(vv).astype(int);f,h=u-i,vv-j;f,h=f*f*(3-2*f),h*h*(3-2*h);G=lambda a,b:t[b%256,a%256]
    return (G(i,j)*(1-f)+G(i+1,j)*f)*(1-h)+(G(i,j+1)*(1-f)+G(i+1,j+1)*f)*h
frei=lambda k:(m0==k)&(tief==a[...,1])&~np.isin(mat,[MI['blatt'],MI['gras'],MI['baum'],MI['holz'],MI['enzian'],MI['rose'],MI['weiss'],MI['gelb']])
# Huette: Fenster
fen=(a[...,12]==1)&np.isin(m0,[9,12])&(tief==a[...,1]);FAR[fen]=M9('#38506e','#ffe08c','#ffd27a')
FAR[(a[...,12]==2)&(m0==9)]=M9('#f0e4cc','#8a4a38','#6a5040');FAR[(a[...,12]==3)&(m0==9)]=M9('#5a2c20','#4c2438','#1c1626')
# warmer Schein am Abend und in der Nacht
wx,wy,wz=a[...,2],a[...,3],a[...,4];ds=np.sqrt((wx-13.6)**2+((wy-2.6)*1.1)**2+(wz-33.4)**2)
k=np.clip(1.15-ds/7.5,0,1)**1.6*(m0>0)*(m0!=6)*(a[...,12]!=1)*np.where(np.isin(m0,[9,10,12]),.42,1);kq=np.floor(k*9+BAY)/9
FAR[...,3:6]+=kq[...,None]*np.array([34,14,0]);FAR[...,6:]+=kq[...,None]*np.array([176,98,30])
# ---------- See
see=frei(6);rm,rmat,rv,rhz=werte(b);RC=farbe(rmat,rv,rhz);S9=np.concatenate(HM,-1)
yy=np.clip(2*172-Y,0,150).astype(int);sk=S9[yy,X.astype(int)];RC=np.where((rm==0)[...,None],sk,RC);
fm=rm==8;ob=np.roll(RC,-0,0).copy()
for y in range(196,270):
    x_=np.nonzero(fm[y])[0]
    if len(x_): g_=np.clip((x_-x_[0])/max(1,x_[-1]-x_[0])+(tex(x_/5.,np.full(len(x_),y*.7),34)-.5)*.9,0,1)[:,None];RC[y,x_]=RC[y,max(0,x_[0]-4)]*(1-g_)+RC[y,min(W-1,x_[-1]+4)]*g_
FW=(M9('#d4eef0','#f0b8a0','#7e9cc4'))
sb=np.random.default_rng(77);mitte=373+3*np.sin(Y/5);breit=19*(1-.35*np.clip((Y-198)/66,0,1))+7*(tex(X*0+3.3,Y*.9,31)-.5)*2
sg=np.clip(1.1-np.abs(X-mitte)/breit,0,1)**.7*np.clip(1.08-(Y-198)/74,0,1)*(.45+.75*tex(X/7,Y*.8,32));sg=np.clip(sg,0,.92)[...,None]
RC=RC*(1-sg)+FW*sg;RC[(b[...,12]==1)&(rm==9)]=M9('#5a7088','#ffb858','#ffd890')
# weiche senkrechte Verwischung wie auf leicht bewegtem Wasser
RC=(RC+np.roll(RC,2,0)+np.roll(RC,-2,0)+np.roll(RC,4,0))/4
dep=a[...,12];lit=a[...,8:11]
tief9=M9('#0c7288','#2c2c68','#061430');flach=M9('#62dcbc','#7a5a88','#17385c');dq=np.clip(dep*1.3,0,1)[...,None]
WC=flach*(1-dq)+tief9*dq;WC=WC*np.repeat(.62+.5*lit,3,-1);fr=np.clip(np.array([.72,.84,.86]).repeat(3)-((Y-198)/67)[...,None]*np.array([.50,.42,.42]).repeat(3),.2,.88)
SEE=RC*fr+WC*(1-fr);SEE=SEE+(BAY[...,None]-.5)*10
FAR[see]=np.clip(SEE,0,255)[see]
per=np.clip((Y-196)/70,.05,1);wn=tex(X/(10+34*per),(Y-196)**.8*1.25,5);wn2=tex(X/(4+12*per),(Y-196)**.85*1.9,6)
HL=M9('#dff6f4','#ffc49c','#8aa8d4')
def seew(c,A):
    h=ridge(T,4)[:,None];d=ridge(T-.42,2)[:,None];return c*(1-.17*d*A-.34*h*A)+(c*.35+HL*.65)*.34*h*A
nahfall=np.exp(-((X-375)/70)**2-((Y-200)/16)**2)
zyk(see,wn*1.7+wn2*.7+Y/23+nahfall*1.5,np.clip(.42+.5*per+.6*nahfall,0,1),seew,5.4,150)
gl=see&(wn2>.86)&(Y>204);SEEROW=ROWS
zyk(gl,wn*3+X/31,1.,lambda c,A:c*(1-ridge(T,7)[:,None])+M9('#ffffff','#ffe0b0','#d8e8ff')*ridge(T,7)[:,None],4.1,40,1)
# ---------- Wasserfall
FALL=['#2c5c80 #5c94b0 #98c4d2 #d2ecec #ffffff #ffffff','#332c64 #5e4a88 #9c6c98 #e09a98 #ffd0b0 #fff0d8','#0c1838 #1b2f5c #345282 #5c80ae #98b8da #d4e6f6']
fall0=m0==8
SP=np.random.default_rng(40).random((8,2048)).astype(np.float32)
lin=lambda y0,y1,a_,b_:a_+(b_-a_)*np.clip((Y-y0)/(y1-y0),0,1)
mit=np.where(Y<121,lin(42,121,369,370.5),lin(121,200,373,374.5));hb=np.where(Y<121,10.5+5.5*np.clip((Y-42)/79,0,1)**.7+3*np.exp(-((Y-119)/5)**2),20+8.5*np.clip((Y-121)/79,0,1)**.8)
rn=(tex(X*0+1.5,Y/9,33)-.5)*4+(SP[0][(X+200).astype(int)]-.5)*7*np.clip((Y-46)/25,0,1)
kern=(hb+rn-np.abs(X-mit))        # >0 im Strahl
lippe=42+2.2*((X-369)/9)**2+(SP[1][X.astype(int)]-.5)*2;stufe=119.5+3*np.abs(np.sin(X/5.5))+(X>386)*3
fall=fall0&(kern>0)&(Y>lippe)&(tief==a[...,1])
nass=fall0&~fall                   # daneben: nasser Fels oder Himmel
kr=43+np.abs(X-369)*.0+9*np.clip(1-np.abs(X-mit)/16,0,1)+(SP[0][(X/2).astype(int)+400]-.5)*5;q_=nass&(Y>kr);nf=np.clip(.22+.20*noise(3,16,92,2)+.10*noise(9,40,93,1),0,1);FAR[q_]=farbe(np.full((H,W),MI['fels']),np.stack([nf*.95,nf*.95,nf*.9],-1),np.full((H,W,3),.16,np.float32))[q_]
FAR[nass&(Y<=kr)]=np.concatenate(HM,-1)[nass&(Y<=kr)]
sp=(X+1.3*np.sin(Y/17+X/6)).astype(int);H1=SP[2][sp];H2=SP[3][(sp//2)];H3=SP[4][(sp//5)]
oben=Y<stufe;ys_=np.where(oben,Y-42,Y-stufe).clip(0)
strang=.45*H1+.30*H2+.25*H3+.22*(tex(X/1.4,Y/13,9)-.5)
fv=.20+.58*strang+.24*np.exp(-(ys_/7)**2)+.12*np.exp(-((Y-120)/4)**2)-.20*np.clip(1-kern/4,0,1)
fl=np.stack([fv*.62+.34*np.clip(lit[...,0],.35,1)*(.35+fv),fv*.62+.30*np.clip(lit[...,1],.2,1)*(.35+fv),fv*.55+.24*np.clip(lit[...,2],.4,1)*(.5+fv)],-1)
FAR[fall]=rampe(FALL,fl)[fall]
def fallw(c,A):
    h=ridge(T,3)[:,None];d=ridge(T-.5,1)[:,None];return (c*(1-.26*d*A))*(1-.62*h*A)+M9('#fbffff','#ffecd8','#cfe2f6')*.62*h*A
zyk(fall,ys_**1.10/44+H1*.55+H2*.75+H3*1.0,np.clip(.35+.75*H1,0,1),fallw,2.1,84)
# ---------- Bach
bach=frei(7);D=24.4-a[...,4];z_=a[...,4];wl=-a[...,3];st_=np.zeros((H,W),np.float32)
gy=np.abs(np.gradient(np.where(bach,a[...,3],np.nan),axis=0))/np.maximum(np.abs(np.gradient(np.where(bach,z_,np.nan),axis=0)),.01)
steil=np.clip(np.nan_to_num(gy)*1.1,0,1);steil=np.asarray(Image.fromarray((steil*255).astype(np.uint8)).resize((160,90),2).resize((W,H),2)).astype(np.float32)/255
land=~bach&~(m0==6);di=np.full((H,W),9.)
for dx in range(-5,6):
    for dy in range(-4,3):
        s_=np.roll(np.roll(land,dy,0),dx,1);di=np.where(s_,np.minimum(di,np.hypot(dx,dy*1.4)),di)
wxx=a[...,2];wrp=tex(wxx*1.3,D*.7,21)*1.3
s1=tex((wxx+wrp*.35)*6.5,D*.85+wl*.4,22);s2=tex((wxx+wrp*.5)*13,D*1.9+wl*.8,23);sch=np.clip(steil*1.05+np.clip(1-di/3.6,0,1)*.55,0,1)
BACH=['#083448 #0e5a70 #1f8a98 #5cc2bc #b4ebe0 #ffffff','#16184a #30326e #5e4c90 #b0749a #f6b49a #fff0d4','#040b20 #0a1a3c #183462 #38608e #7a9ec4 #d2e4f4']
uk=((wxx+wrp*.55)*15);U1=SP[5][np.floor(uk).astype(int)%2048];U2=SP[6][np.floor(uk/3).astype(int)%2048]
bv=.12+.26*s1+.12*s2+sch*(.10+.34*U1+.22*s2);bl=np.stack([bv*(.62+.45*np.clip(lit[...,0],0,1))+.06,bv*(.72+.35*np.clip(lit[...,1],0,1)),bv*(.70+.25*np.clip(lit[...,2],0,1))],-1)
FAR[bach]=rampe(BACH,bl)[bach]
def bachw(c,A):
    h=ridge(T,3)[:,None];d=ridge(T-.45,2)[:,None];q=.06+.60*A;return c*(1-(.10+.22*A)*d)*(1-q*h)+M9('#f4fffc','#ffe6c8','#bcd4ee')*q*h
zyk(bach,D*.42+wl*.62+U1*.45*(sch>.25)+U2*.8+.6*s1,np.clip(sch*(.35+.75*U1)+.35*s1*(1-sch),0,1),bachw,2.7,120)
# ---------- Gischt am Fuss des Falls
def schleier(m,dichte,ph,farb,sec,K,st=.85):
    """halbdurchsichtig: Rasterpunkte, Farbe schwankt je Phase"""
    d=dichte>BAY;zyk(m&d,ph,np.clip(dichte*1.2,0,1),lambda c,A:c*(1-(st*(.45+.55*ridge(T,1)))[:,None])+farb*(st*(.45+.55*ridge(T,1)))[:,None],sec,K,3)
gn=noise(22,12,81,3);alt=row.copy()
gi=np.clip(1.0*np.exp(-((X-374)/40)**2-((Y-198)/13)**2)*(gn*2.0)-.16,0,.95)
sicht=(tief>60);w_=Y-8*np.sin(X/14);schleier(sicht&(Y<206)&(m0!=0),gi,-w_/26+gn*1.6+np.abs(X-374)/50,M9('#eef8fa','#ffd2b4','#7f9cc6'),4.6,40)
g2=np.clip(.8*np.exp(-((X-371)/22)**2-((Y-122)/6)**2)*(gn*1.9)-.2,0,.8);schleier(fall|nass&(Y>100),g2,-Y/20+gn,M9('#ffffff','#ffdcbc','#a4bede'),3.4,16)
# ---------- Rauch aus dem Kamin
sx=518;t_=np.clip((152-Y)/110,0,1);mx_=sx+16*np.sin(Y/21+.4)*t_+34*t_**1.5;br2=2.2+12*t_
rd=np.clip((1-((X-mx_)/br2)**2)*(1-t_)**.8*.85+(gn-.5)*.9*t_**.5,0,1)*(Y<152)*(Y>44)
schleier((tief>40)&(rd>0),rd,-Y/38+gn*1.3,M9('#eceff2','#e8a8a0','#54689a')*1.,8.5,60,.62)
# ---------- Wolken atmen, Sterne nur in der Nacht
wolke=himmel&(row<0)&(cf>.535);zyk(wolke,cf*5+X/420,.6,lambda c,A:c*(1+.13*A*(np.cos(2*np.pi*T)[:,None])),23,60,2)
r4=np.random.default_rng(8);frei_=himmel&(row<0)
for i in range(230):
    y,x=int(r4.integers(0,100)),int(r4.integers(120,480))
    if not frei_[y,x]: continue
    big=i%11==0
    for dx,dy,q in [(0,0,1.)]+([(1,0,.4),(-1,0,.4),(0,1,.4),(0,-1,.4)] if big else []):
        if not frei_[y+dy if y+dy>=0 else 0,x+dx]: continue
        c=np.round(FAR[max(0,y+dy),x+dx]/3)*3;w=np.zeros((N,9),np.float32);w[:,6:]=((.35 if not big else .55)+.6*ridge(T,2))[:,None]*q*(1 if big else r4.choice([.45,.7,1]))
        k_=np.broadcast_to(c,(N,9))*(1-w)+M9('#000000','#000000','#eef4ff')*w;row[max(0,y+dy),x+dx]=len(ROWS);ROWS.append((k_,float(r4.choice([2.9,4.3,6.7]))));phi[max(0,y+dy),x+dx]=r4.integers(0,N)
# ---------- Wind im Laub, Fensterlicht, Gluehwuermchen
pfl=(row<0)&np.isin(mat,[MI['blatt'],MI['gras'],MI['baum']])&(tief<48)
zyk(pfl,(X-.5*Y)/170+.6*noise(30,22,91,2),np.where(mat==MI['blatt'],1.,.66),lambda c,A:c*(1+A*(.30*ridge(T,3)[:,None]-.05)),7.5,230,3)
zyk(fen&(row<0),X/60,1.,lambda c,A:c*np.concatenate([np.ones((N,3)),np.repeat(.90+.10*np.cos(2*np.pi*T)[:,None],6,1)],1),3.7,4,1)
for i in range(46):
    x,y=(int(r4.integers(30,215)),int(r4.integers(225,335))) if i%2 else (int(r4.integers(425,630)),int(r4.integers(222,335)))
    if tief[y,x]>60: continue
    c=np.round(FAR[y,x]/4)*4;w=np.zeros((N,9),np.float32);w[:,6:]=ridge(T,6)[:,None];w[:,3:6]=.6*ridge(T,6)[:,None]
    row[y,x]=len(ROWS);ROWS.append((c*(1-w)+M9('#000000','#ffe070','#e8ff80')*w,float(r4.choice([4.7,6.1,8.3]))));phi[y,x]=r4.integers(0,N)
# ---------- Rest: statische Farben
rest=row<0;C,q=kmeans(np.round(np.clip(FAR[rest],0,255)/3)*3,5200,2);u,inv=np.unique(q,return_inverse=True);b0=len(ROWS)
for k in u: ROWS.append((C[k][None],0))
row[rest]=b0+inv.ravel();phi[rest]=0
used=np.unique(row);mp=np.zeros(len(ROWS),int);mp[used]=np.arange(len(used));row=mp[row];ROWS=[ROWS[i] for i in used]
start=np.cumsum([0]+[len(c) for c,_ in ROWS]);IDX=start[row]+phi
PAL=np.clip(np.concatenate([np.asarray(c,np.float32) for c,_ in ROWS]).round(),0,255).astype(np.uint8)
def bild(t,mood):
    p=PAL[:,3*mood:3*mood+3].astype(np.float32).copy()
    for i,(c,sec) in enumerate(ROWS):
        if sec:
            o=t/sec*N%N;j=int(o);f=o-j;s=start[i];x=PAL[s:s+N,3*mood:3*mood+3].astype(np.float32);p[s:s+N]=np.roll(x,j,0)*(1-f)+np.roll(x,j+1,0)*f
    return p.round().astype(np.uint8)[IDX]

if __name__=='__main__':
    import zlib,base64,json
    P=PAL.reshape(-1,3,3);roh=b''.join(P[:,k].tobytes() for k in range(3))
    co=zlib.compressobj(9,8,-15);d=co.compress(roh+(IDX&255).astype(np.uint8).tobytes()+(IDX>>8).astype(np.uint8).tobytes())+co.flush()
    o=dict(w=W,h=H,n=len(PAL),stimmungen=['tag','abend','nacht'],rows=[[len(c),s_,1] for c,s_ in ROWS],titel='Bergsee',pos=[.62,.5],data=base64.b64encode(d).decode())
    open(sys.argv[1] if len(sys.argv)>1 else '../bergsee.js','w').write('(window.CC_BILDER=window.CC_BILDER||{})["bergsee"]=%s;\n'%json.dumps(o,separators=(',',':')))
    print('Farben',len(PAL),'Bereiche',sum(s_>0 for _,s_ in ROWS),'KB',len(o['data'])//1024)
