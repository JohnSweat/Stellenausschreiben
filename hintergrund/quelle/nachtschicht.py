"""Zeichnet ../nachtschicht.js komplett aus Code. Aufruf in diesem Ordner: python3 nachtschicht.py  (braucht numpy und pillow)"""
from werkzeug import *
P=Pic();T=np.arange(N)/N
def ridge(p,k): return np.maximum(0,np.cos(2*np.pi*p))**k
def hx(s): return np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)
def mask(fn):
    im=Image.new('L',(W,H));fn(ImageDraw.Draw(im));return np.asarray(im)>0
def st(m,c): P.put(m,P.add(hx(c) if isinstance(c,str) else c))
def cur(): return P.frame(0).astype(np.float32)
def grad(m,stops,steps,t):
    """statischer Verlauf, geordnet gerastert"""
    xs=np.linspace(0,1,len(stops));S=np.array([hx(s) for s in stops])
    c=np.array([[np.interp(i/(steps-1),xs,S[:,k]) for k in range(3)] for i in range(steps)])
    q=np.clip(np.floor(t*(steps-1)+BAY),0,steps-1).astype(int)
    for i in range(steps): P.put(m&(q==i),P.add(c[i]))
ALL=np.ones((H,W),bool)
# ---------- Himmel
grad(Y<240,['#080b26','#0e1640','#1a2860','#33397a','#6a4a82','#b8697a','#e39a6c'],22,np.clip((Y+10*np.sin(X/90))/222,0,1)**1.15)
SKY=cur()
VX=[(408,66,58,1.25,1),(292,44,34,1.0,-1),(196,72,26,.9,1),(512,34,26,.9,-1)]
def vel(x,y):
    u=-.75+.15*np.sin(y/19);v=.34*np.sin(x/47+y/60)
    for cx,cy,R_,g,s in VX:
        dx,dy=x-cx,(y-cy);r=np.hypot(dx,dy)+1e-3;f=g*3.2*np.exp(-(r/R_)**2)
        u+=s*f*(-dy/r)*min(1,r/5)-f*.10*dx/r;v+=s*f*(dx/r)*min(1,r/5)-f*.10*dy/r
    # Dampf aus der Tasse steigt auf und geht in den Himmel ueber
    n=np.hypot(u,v)+1e-6;return u/n,v/n
occ=np.zeros((H,W),bool);FC=['#3a57b0','#4b93b5','#e8b64a','#ffe08a','#c9708c']
def strokew(bg,c,pk): 
    w=(.16+.84*ridge(T,3))[:,None];return bg*(1-w*pk)+hx(c)*w*pk
def stroke(pts,c,off,lam,pk,sec,width=1):
    L=0
    for i,(x,y) in enumerate(pts):
        if i: L+=np.hypot(x-pts[i-1][0],y-pts[i-1][1])
        xi,yi=int(x),int(y)
        for d in range(width):
            yy=yi+d
            if 0<=xi<W and 0<=yy<186:
                b=SKY[min(yy//14*14+7,200),320]
                P.row[yy,xi]=P.add(strokew(b,c,pk),sec);P.ph[yy,xi]=int(((L/lam+off)%1)*N);occ[yy,xi]=1
r0=np.random.default_rng(21);seeds=[(cx+R_*a*np.cos(b),cy+R_*a*np.sin(b)) for cx,cy,R_,_,_ in VX for a in np.linspace(.2,1.3,9) for b in np.arange(0,6.2,.8)]
seeds+=[(r0.uniform(0,W),r0.uniform(2,172)) for _ in range(5200)]
yy0,xx0=np.mgrid[-3:4,-3:4]
def free(x,y,rad):
    xi,yi=int(x),int(y)
    if not(0<=xi<W and 0<=yi<180): return False
    return not occ[max(0,yi-rad):yi+rad+1,max(0,xi-rad):xi+rad+1].any()
for sx,sy in seeds:
    dv=min(np.hypot(sx-c[0],sy-c[1])/c[2] for c in VX);rad=2 if dv<1.2 else 3
    if not free(sx,sy,rad): continue
    x,y=sx,sy;pts=[]
    for k in range(int(r0.uniform(24,90))):
        if not free(x,y,rad): break
        pts.append((x,y));u,v=vel(x,y);x+=u;y+=v
    if len(pts)<9: continue
    c=FC[3] if dv<.45 else FC[2] if dv<.95 else FC[int(r0.choice([0,0,1,1,1,4 if sy>95 else 0,2]))]
    fade=np.clip(1.25-sy/210,.3,1)
    stroke(pts,c,r0.random(),46 if dv<1.2 else 64,round((.95 if dv<1.2 else .62)*fade,1),6.5 if dv<1.2 else 9)
# Mond als Mitte der grossen Spirale, Ringe laufen nach aussen
mr=np.hypot(X-408,Y-66)
ring=(mr<21)&(mr>=12)
P.put(ring,P.add(mix(hx('#2a3570'),hx('#ffd978'),0)*(1-ridge(T,2)[:,None]*.8)+hx('#ffd978')*ridge(T,2)[:,None]*.8,5),mr/5.0*N%N)
st(mr<12,'#ffe9a8');st((mr<12)&(np.hypot(X-404,Y-63)>=11),'#f3c566');st((np.hypot(X-404,Y-62)<2.2)|(np.hypot(X-411,Y-70)<2),'#f6d68a')
# Sterne
for i in range(95):
    x,y=int(r0.integers(3,W-3)),int(r0.integers(3,150))
    if occ[y-1:y+2,x-1:x+2].any() or mr[y,x]<24: continue
    big=i%7==0;w=P.add(mix(SKY[y,320],hx('#fff4d0'),0)*(1-(.25+.75*ridge(T,2)[:,None]))+hx('#fff4d0')*(.25+.75*ridge(T,2)[:,None]),float(r0.choice([3.1,4.7,7.3])))
    p=int(r0.integers(0,N))
    for dx,dy in [(0,0)]+([(1,0),(-1,0),(0,1),(0,-1)] if big else []): P.row[y+dy,x+dx]=w;P.ph[y+dy,x+dx]=(p+(8 if dx or dy else 0))%N
# Sternschnuppe: ein einziger Lichtpunkt in einem langen Palettenbereich
M=256;cur0=cur()
for i in range(78):
    x,y=int(330-i*1.7),int(12+i*.62)
    e=np.zeros(M);e[:14]=np.linspace(0,1,14)**2;e=np.roll(e,0)
    P.row[y,x]=P.add(cur0[y,x]*(1-e[:,None])+hx('#ffffff')*e[:,None],19);P.ph[y,x]=(i+20)%M
# ---------- Huegel und ferne Stadt
hill=Y>186-13*np.exp(-((X-95)/70)**2)-20*np.exp(-((X-20)/60)**2)-8*np.sin(X/140+1.2)**2-9*np.exp(-((X-560)/90)**2)
st(hill&(Y<240),'#3b2f63')
r1=np.random.default_rng(5);GL=['#ffcf70','#ffb052','#ffe3a0','#f59a5a']
def windows(x0,x1,y0,y1,sx,sy,wd,ht,dens,wall):
    for y in range(y0,y1-ht,sy):
        for x in range(x0,x1-wd,sx):
            if r1.random()<dens:
                c=hx(GL[r1.integers(0,4)])
                if r1.random()<.45:
                    on=np.ones(N);a=int(r1.integers(6,22));on[:a]=0
                    if r1.random()<.5: on=1-on
                    rr=P.add(hx(wall)*1.18*(1-on[:,None])+c*on[:,None],47,0);P.row[y:y+ht,x:x+wd]=rr;P.ph[y:y+ht,x:x+wd]=int(r1.integers(0,N))
                else: st((X>=x)&(X<x+wd)&(Y>=y)&(Y<y+ht),c*.93)
def house(x0,x1,top,wall,roof,rh,dens,style=0):
    st((X>=x0)&(X<x1)&(Y>=top)&(Y<232),wall)
    st(poly([(x0-1,top),(x0+rh*.7,top-rh),(x1-1-rh*.7,top-rh),(x1,top)]),roof)
    for c in range(x0+4,x1-4,11): st((X>=c)&(X<c+2)&(Y>=top-rh-3)&(Y<top-rh+1),roof)
    windows(x0+2,x1-1,top+3,214,5,6,2,3,dens,wall)
x=0
while x<W:
    w=int(r1.integers(20,40));house(x,x+w,int(r1.integers(186,197)),'#2a2552','#1f1c45',6,.33);x+=w
# ---------- Riesenrad: Speichen und Gondeln drehen sich, nur durch die Palette
cx,cy=236,158;rr_=np.hypot(X-cx,Y-cy);an=(np.arctan2(Y-cy,X-cx)/(2*np.pi))%1
bgw=cur();qb=(np.clip((Y-104)//3,0,36)).astype(int)
def ringrow(m,k,w,col,sec,dim=.0):
    for q in np.unique(qb[m]):
        s=m&(qb==q);b=np.median(bgw[s],0);ww=w[:,None];P.put(s,P.add(b*(1-dim)*(1-ww)+hx(col)*ww,sec),(an*k*N)%N)
SEC=6.0
ringrow((rr_<44)&(rr_>4),15,np.clip(1.25-np.abs((T-.5))*13,0,1)*.62,'#c9a6b8',SEC)
ringrow((rr_>=43.2)&(rr_<44.6),30,.55+.45*ridge(T,2),'#ffd27a',2.2)
ringrow((rr_>=34.6)&(rr_<35.6),30,.35+.3*ridge(T,2),'#e88f8f',2.2)
cab=(rr_>=45)&(rr_<51.5);gw=(np.abs(T-.5)<.2).astype(float)
ringrow(cab,15,gw,'#d8453e',SEC);ringrow((rr_>=47)&(rr_<49.5),15,(np.abs(T-.5)<.12).astype(float),'#ffe6a0',SEC)
st(mask(lambda d:[d.line([(cx,cy),(cx+s*22,214)],fill=1,width=2) for s in(-1,1)]),'#6d4a68');st(rr_<4,'#ffd27a')
# ---------- Donauturm
st((np.abs(X-474)<1.6+(Y-130)/70)&(Y>124)&(Y<214),'#57457a');st(poly([(465,126),(483,126),(479,131),(469,131)]),'#7a5f8f');st((np.abs(X-474)<8)&(Y==128),'#ffd27a');st((np.abs(X-474)<5)&(Y>=121)&(Y<126),'#57457a');st((X==474)&(Y>100)&(Y<122),'#8d7aa5')
bl=(np.abs(T-.5)<.22).astype(float)[:,None];P.put((np.abs(X-474)<=1)&(np.abs(Y-101)<=1),P.add(hx('#5a2445')*(1-bl)+hx('#ff4a3d')*bl,2.6))
# ---------- Karlskirche
k0=160
st((X>k0-22)&(X<k0+23)&(Y>=196)&(Y<232),'#7a6480')
for s in(-18,18):
    st((np.abs(X-k0-s)<3.5)&(Y>=170)&(Y<230),'#b89a90');st((np.abs(X-k0-s)<3.5)&(((Y+X*.8)%7)<1.6)&(Y>=172),'#8a6f7c');st((np.abs(X-k0-s)<4.5)&(Y>=167)&(Y<170),'#e0c49a');st((np.abs(X-k0-s)<2)&(Y>=162)&(Y<167),'#5fa595')
st((np.abs(X-k0)<11)&(Y>=182)&(Y<198),'#a88a8c');st((np.abs(X-k0)<11)&(Y>=185)&(Y<194)&((X-k0+30)%6<2),'#ffd27a')
dm=((X-k0)/12.5)**2+((Y-182)/17)**2<1;st(dm&(Y<=182),'#3f8f84');st(dm&(Y<=182)&(X<k0-4),'#63b5a0');st(dm&(Y<=182)&((X-k0+40)%5<1),'#2f6f70');st((np.abs(X-k0)<2.5)&(Y>=157)&(Y<166),'#d9b877');st((X==k0)&(Y>=150)&(Y<158),'#ffd27a')
# ---------- Secession: goldene Lorbeerkuppel schimmert
s0=304;st((np.abs(X-s0)<19)&(Y>=198)&(Y<232),'#a99aa8');st((np.abs(X-s0)<19)&(Y==198),'#e8cf95');st((np.abs(X-s0)<5)&(Y>=211),'#2b2140')
for s in(-12,12): st((np.abs(X-s0-s)<4)&(Y>=193)&(Y<198),'#a99aa8')
gd=np.hypot(X-s0,Y-188)<10.5;w=ridge(T,2)[:,None]
P.put(gd,P.add(hx('#8a5a1e')*(1-w)+hx('#ffe27a')*w,4.2),((noise(3,3,3,1)*2+(X+Y)/30)*N)%N)
st(gd&((X+Y*2)%5==0),'#5e3c18')
# ---------- Stephansdom
c0=372
def stone(m,t): grad(m,['#4a3557','#8a6468','#d09a6c','#f3c98a'],10,np.clip(t,0,1))
hw=np.interp(Y,[84,112,150,152,176,178,232],[.4,3.2,7.5,9,10,12,13]);tw=(np.abs(X-c0)<hw)&(Y>=84)&(Y<232)
stone(tw,.30+.5*(Y-84)/110-(X-c0)/30+.12*((X*3+Y)%5<2))
st(tw&(Y>112)&(np.abs(X-c0)<hw-2)&((Y%9)<4)&((X-c0+60)%5<1.5),'#3a2a4c')
for yb in(150,176):
    for d in range(-12,13,4): st((np.abs(X-c0-d)<1)&(Y>=yb-7+abs(d)//3)&(Y<yb+2),'#c08d68')
st((np.abs(X-c0)<3)&(Y>=183)&(Y<196),'#ffcf70');st((X==c0)&(Y>=78)&(Y<85),'#ffe08a')
rf=poly([(383,196),(390,163),(436,163),(444,196)]);zz=(np.abs((X-384)%12-6)+Y)
P.put(rf,P.add([hx('#e9c46a')]*5+[hx('#1d1a2e')]*5+[hx('#e8dcc0')]*3+[hx('#2f7d6b')]*5+[hx('#1d1a2e')]*3+[hx('#c98a3a')]*3,38),(zz*1.0)%24)
st(rf&(Y==163),'#f3c98a');stone((X>=383)&(X<445)&(Y>=196)&(Y<232),.32-.2*((X-383)%9<2)+.1*(Y<199))
for a in range(388,442,9): st((X>=a+1)&(X<a+4)&(Y>=202)&(Y<216),'#ffb95e')
stone((X>=436)&(X<450)&(Y>=166)&(Y<232),.42-(X-436)/40);st((((X-443)/5.5)**2+((Y-166)/6)**2<1)&(Y<=166),'#3f8f84')
# ---------- Viadukt mit U-Bahn (ein Lauf = ein Palettenbereich mit 320 Farben)
st((Y>=205)&(Y<213),'#1b1838');v=(Y>=213)&(Y<236);st(v,'#4b3a5e');st(v&(Y<215),'#8a6a7c');st((Y==205)&((X%16)<1),'#1b1838')
ar=((X+7)%28-14);ho=(np.abs(ar)<9)&(((ar/9)**2+((Y-227)/9)**2<1)|(Y>=227))&(Y<236);st(ho,'#17142f')
st(ho&(((X+7)//28)%3==1)&(Y>=224),'#c9783f');st(ho&(((X+7)//28)%3==1)&(Y>=229),'#ffb95e')
Q=320
def trainrow(y,fn):
    c=np.repeat(hx('#1b1838')[None],Q,0)
    for i in range(75):
        k=i%15;v=fn(k,i)
        if v is not None: c[i]=hx(v)
    m=(Y==y);P.put(m,P.add(c,30,0),(X//2)%Q)
gap=lambda k:k==14
trainrow(205,lambda k,i:None if gap(k) else '#8d8fa8')
for y in(206,207,208): trainrow(y,lambda k,i:'#2a2a40' if gap(k) else ('#d8d8e4' if k in(4,9) else '#fff0b8'))
trainrow(209,lambda k,i:'#2a2a40' if gap(k) else '#e2dfe8');trainrow(210,lambda k,i:'#2a2a40' if gap(k) else '#d0342c');trainrow(211,lambda k,i:None if gap(k) else '#77788f')
# ---------- Donaukanal: spiegelt das Bild darueber
WT=236;WB=322
avg=np.mean([P.frame(t).astype(np.float32) for t in np.linspace(0,30,9)],0)
src=np.clip(WT-1-(Y-WT)*1.75,0,H-1).astype(int);ref=avg[src,X.astype(int)]
kern=np.ones(5)/5;ref=np.stack([np.apply_along_axis(lambda a:np.convolve(np.pad(a,2,'edge'),kern,'valid'),1,ref[...,k]) for k in range(3)],-1)
wm=(Y>=WT)&(Y<WB);dp=(Y-WT)/(WB-WT);deep=np.stack([np.interp(dp,[0,1],[hx('#1a1c48')[k],hx('#0a1230')[k]]) for k in range(3)],-1)
tgt=np.clip(ref*1.12,0,255);px=tgt[wm].astype(np.uint8);q=Image.fromarray(px.reshape(1,-1,3)).quantize(64,method=0,kmeans=3);pal=np.array(q.getpalette()[:192],np.float32).reshape(-1,3);qi=np.asarray(q)[0]
n=noise(26,2.6,31,3);n2=noise(70,8,32,2);ph=((n*2.1+n2*1.3+(Y-WT)/19+X/260)*N%N).astype(int)[wm];dq=np.clip((dp[wm]*4),0,3).astype(int);rw=np.zeros(len(qi),int)
for c in np.unique(qi):
    for d in np.unique(dq[qi==c]):
        de=mix(hx('#1a1c48'),hx('#0a1230'),d/3);w=(.26+.62*ridge(T,1.4)+.12*ridge(T-.4,3))[:,None]*(1-.12*d)
        rw[(qi==c)&(dq==d)]=P.add(de*(1-w)+pal[c]*w,5.6)
P.row[wm]=rw;P.ph[wm]=ph
hl=wm&(n>.62)&(((Y%5)<1));P.put(hl,P.add(hx('#1d2a5c')*(1-ridge(T,4)[:,None])+hx('#8fb6d8')*ridge(T,4)[:,None],5.6),(X/60*N+n*40)%N)
st((Y>=WT)&(Y<WT+2),'#100f28')
# ---------- Kai
grad(Y>=WB,['#2c2447','#1a1633','#0f0d22'],8,np.clip((Y-WB)/36,0,1));st((Y>=WB)&(Y<WB+2),'#5d4a68');st((Y>WB+8)&(((X+((Y//8)%2)*13)%26)<1),'#120f26');st((Y>WB+8)&(Y%8==0),'#120f26')
st((Y==308)|((X%9==0)&(Y>308)&(Y<WB)),'#120f28')
def lamp(x):
    r=np.hypot(X-x,(Y-262)*1.0);c=cur()
    for q in range(4):
        m=(r<30)&(BAY<.62*np.clip(1-r/30,0,1)**1.3)&(r>=(3-q)*7)&(r>4);P.put(m&(Y<WB),P.add(mix(hx('#4a3a5c'),hx('#ffc766'),.12+.2*q)*(.88+.12*ridge(T,1)[:,None]),7.7),int(x)%N)
    st((np.abs(X-x)<1.5)&(Y>=268)&(Y<WB+2),'#0d0b1e');st((np.abs(X-x)<3)&(Y>=WB-6)&(Y<WB+2),'#0d0b1e');st((np.abs(X-x)<5)&(Y==268),'#0d0b1e')
    st((np.abs(X-x)<4)&(Y>=257)&(Y<268),'#ffe7a6');st((np.abs(X-x)<2)&(Y>=259)&(Y<266),'#fffbe6');st(poly([(x-6,257),(x+6,257),(x,251)]),'#0d0b1e')
for x in(214,342,462): lamp(x)
def sprite(txt,x,y,cm):
    for j,l in enumerate(txt):
        for i,ch in enumerate(l):
            if ch in cm: P.row[y+j,x+i]=P.add(hx(cm[ch]));P.ph[y+j,x+i]=0
FOX=["..................o.o...",".................oooo...",".................ookoo..",".ww..............ooowwk.","wwoo............ooow....","woooo..ooooooooooow.....",".ooooooooooooooooow.....","..oooooooooooooooo......","...oo.oooooooooooo......","......ooo.....ooo.......","......oo.o....oo.o......","......o...o...o...o.....","......k...k...k...k....."]
sprite(FOX,268,WB-12,dict(o='#e0702f',w='#ffe9d0',k='#1a1020'))
# ---------- Lebensbaum: Goldsaft laeuft durch die Spiralen (Gruss an Klimt)
tree=[];leafs=[]
def curl(x,y,a,L,turn,w,dist,depth):
    """Ast, der sich zu einer Spirale einrollt"""
    n=int(L);k0_=turn*.006
    for i in range(n):
        f=i/n;a+=k0_+turn*(.012+.34*f**4.2);x+=np.cos(a);y+=np.sin(a)
        tree.append((x,y,max(.8,w*(1-f*.8)),dist+i))
        if depth and i in(int(n*.18),int(n*.36),int(n*.52)): curl(x,y,a-turn*(.75+.2*r2.random()),L*r2.uniform(.55,.72),-turn if r2.random()<.5 else turn,w*.55,dist+i,depth-1)
        if depth<2 and i%13==6 and f<.75: leafs.append((x+4*np.cos(a+1.6*turn),y+4*np.sin(a+1.6*turn),dist+i))
r2=np.random.default_rng(14)
for i in range(150):
    f=i/150;tree.append((44+9*np.sin(f*4.2),362-i,11-7*f+6*max(0,.12-f)*10,i))
for y,a,L,t,w in[(214,-1.15,150,1,4.5),(216,-2.1,120,-1,4),(238,-.55,125,-1,4),(232,-2.7,95,1,3.5),(262,-.25,95,-1,3),(214,-1.65,125,-1,4)]:
    f=(362-y)/150;curl(44+9*np.sin(f*4.2),y,a,L,t,w,362-y,2)
tm=np.zeros((H,W),bool);tp=np.zeros((H,W),np.float32);ed=np.zeros((H,W),bool)
for x,y,w,d in tree:
    x0,x1,y0,y1=int(x-w-2),int(x+w+3),int(y-w-2),int(y+w+3)
    if x1<=0 or y1<=0 or x0>=W or y0>=H: continue
    sl=(slice(max(0,y0),y1),slice(max(0,x0),x1));r=np.hypot(X[sl]+.5-x,Y[sl]+.5-y)
    ed[sl]|=r<w/2+1.2;m=r<max(.75,w/2);tm[sl]|=m;tp[sl][m]=d
st(ed&~tm,'#140d1e')
g=(.1+.9*ridge(T,5))[:,None];gr=[P.add(hx(a)*(1-g)+hx(b)*g,7) for a,b in(('#7a4e1c','#ffe58a'),('#94632a','#fff0b0'),('#5d3a18','#f2bd4e'))]
orn=((X*.9+tp*.7)%7<2).astype(int)+2*((np.hypot((X%9)-4,(tp%11)-5)<2.2)&(Y>205))
for i in range(3): P.put(tm&(np.minimum(orn,2)==i),gr[i],(tp/92*N)%N)
for x,y,d in leafs:
    if r2.random()<.75:
        c=['#4fa79a','#e8b64a','#d8664a','#c9d8c0'][r2.integers(0,4)];rd=r2.choice([1.6,2.2,2.6]);m=np.hypot(X-x,Y-y)<rd
        w=ridge(T,3)[:,None]*.6;P.put(m,P.add(hx(c)*.75*(1-w)+hx('#fff2c0')*w,7),int((d/92*N+3)%N))
        if rd>2.4: st(np.hypot(X-x,Y-y)<1,'#1a1230')
# ---------- Dachkammer rechts: hier brennt noch Licht
rfm=poly([(492,360),(520,238),(532,214),(640,206),(640,360)]);st(rfm,'#1d1836')
tl=rfm&(Y>214);st(tl&(Y%6==0),'#120e26');st(tl&(((X+(Y//6)%2*5)%10)<1),'#120e26');st(tl&(((X*7+(Y//6)*13)//10%9)==0)&(Y%6!=0),'#2a2148')
st(mask(lambda d:d.line([(492,360),(520,238),(532,214),(640,206)],fill=1,width=2)),'#4b3a62')
st((X>=612)&(X<628)&(Y>=182)&(Y<212),'#2a1f3e');st((X>=610)&(X<630)&(Y>=179)&(Y<183),'#4b3a62')
x0,x1,y0,y1=544,598,232,290
st(poly([(536,232),(571,206),(606,232)]),'#2f2549');st(mask(lambda d:d.line([(535,233),(571,206),(607,233)],fill=1,width=2)),'#7a5a70')
st((X>=x0-5)&(X<x1+5)&(Y>=y0)&(Y<y1+6),'#3a2c4f');win=(X>=x0)&(X<x1)&(Y>=y0)&(Y<y1)
gl=np.clip(1.05-np.hypot(X-584,(Y-252)*1.1)/62,0,1);fl=(.965+.035*ridge(T,1))[:,None]
stp=[hx('#8a3428'),hx('#c4522f'),hx('#ea7a3c'),hx('#ffa851'),hx('#ffd27c'),hx('#ffeeb0')]
q=np.clip(np.floor(gl*5+BAY),0,5).astype(int)
for i in range(6): P.put(win&(q==i),P.add(stp[i]*fl,5.3))
# Regal, Pflanze, Lampe, Tisch, Bildschirm, Papierstapel
st(win&(Y==247)&(X<568),'#6a2a26')
for i,(c,h) in enumerate(zip(['#3f7f7a','#d9a441','#7a2f3f','#40558f','#e0c9a0','#a8442f','#2f6f5f','#c98a3a'],[9,7,10,8,9,6,10,8])): st((X>=546+i*2.6)&(X<548+i*2.6)&(Y<247)&(Y>=247-h)&win,c)
st(win&(Y>=279),'#4a2024');st(win&(Y==278),'#8a4030')
st((np.abs(X-589)<1)&(Y>=256)&(Y<278),'#3a1a20');st(poly([(581,257),(597,257),(592,249),(586,249)]),'#fff3c4')
st((X>=562)&(X<581)&(Y>=262)&(Y<275),'#241830');st((X>=570)&(X<573)&(Y>=275)&(Y<278),'#241830')
scr=(X>=563)&(X<580)&(Y>=263)&(Y<274);st(scr,'#123a40')
lines=np.zeros((N,1));lines[[0,1,2,6,7,8,11,12,13,17,18,19,22,23,24,28,29]]=1
P.put(scr&(X<563+12)&(X>563),P.add(hx('#123a40')*(1-lines)+hx('#7dffc8')*lines,10,1),(-(Y-263)*3)%N)
for k in range(5): st((X>=547+(k%2))&(X<558+(k%2))&(Y==277-k),['#fff0d0','#e0c0a0'][k%2])
st((X>=570)&(X<572)&(Y>=y0)&(Y<y1)&(Y<262),'#3a2c4f');st((X>=x0-7)&(X<x1+7)&(Y>=y1)&(Y<y1+3),'#8a6a7c')
# Tasse auf dem Fensterbrett
st((X>=549)&(X<558)&(Y>=282)&(Y<290),'#f4ead8');st((X>=555)&(X<558)&(Y>=282)&(Y<290),'#c9b0a0');st(((X==546)&(Y>=284)&(Y<288))|((X>=546)&(X<549)&((Y==283)|(Y==287))),'#f4ead8')
glow=(Y>=y1+3)&(Y<y1+34)&(np.abs(X-571)<30+(Y-y1)*.5)&rfm&(BAY<.42-(Y-y1)*.011);st(glow,'#8a4638')
CAT=["..k.....k...","..kk...kk...","..kkkkkkk...","..kkykkyk...","..kkkkkkk...","...kkkkk....","..kkkkkkk...",".kkkkkkkkk..",".kkkkkkkkk..",".kkkkkkkkkk.",".kkkkkkkkkk.","..kkkkkkkkk."]
sprite(CAT,560,196,dict(k='#0b0918',y='#ffd34a'))
sw_=[(571+i*.35,207+i*.9+2*np.sin(i/3)) for i in range(12)]
for x,y in sw_: P.row[int(y),int(x)+1]=P.add(hx('#0b0918'));P.ph[int(y),int(x)+1]=0
# Teedampf: steigt auf und wird zum Himmel
base=cur()
for j,(o,wv) in enumerate([(-3,0),(0,.9),(3,1.9),(6,2.8)]):
    pts=[];ctrl=np.array([[553,281],[538,262],[527,236],[545,196],[602,170],[560,140],[622,104],[560,74],[540,48],[470,28],[440,30]],np.float32)
    n=len(ctrl)
    for i in range(n-1):
        p0,p1,p2,p3=ctrl[max(0,i-1)],ctrl[i],ctrl[i+1],ctrl[min(n-1,i+2)]
        for t in np.linspace(0,1,60,endpoint=False): pts.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    L=0;last=None;pp=None
    for i,p in enumerate(pts):
        f=i/len(pts);x=p[0]+o*(.3+1.7*f)+2.5*np.sin(i/38+wv)*f*2;y=p[1]+o*f*1.2
        if pp: L+=np.hypot(x-pp[0],y-pp[1])
        pp=(x,y);xi,yi=int(x),int(y)
        if (xi,yi)==last or not(0<=xi<W and 0<=yi<H): continue
        last=(xi,yi);b=np.round(base[yi,xi]/24)*24;w=(.12+.88*ridge(T,2))[:,None]*(.62 if f<.35 else .72)
        P.row[yi,xi]=P.add(b*(1-w)+mix(hx('#ffe2c4'),hx('#ffd06a'),round(min(1,f*1.4)*4)/4)*w,6.5);P.ph[yi,xi]=int(((L/58+wv/3)%1)*N)
if __name__=='__main__':
    P.save('nachtschicht','../nachtschicht.js',dict(titel='Nachtschicht in Wien',pos=[.74,.5]))
