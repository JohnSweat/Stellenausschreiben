"""Baut ../strand.js aus strand-raster.png (Bild von Nano Banana auf sein echtes Raster 640x360 gebracht).
Aufruf in diesem Ordner: python3 strand.py  (braucht numpy und pillow)"""
from werkzeug import *
A=np.asarray(Image.open('strand-raster.png').convert('RGB')).astype(np.float32)
R,G,B=A[...,0],A[...,1],A[...,2];LU=lum(A);P=Pic()
WL=[(120,339),(150,334),(180,328),(195,321),(230,320),(255,312),(270,303),(285,296),(300,290),(320,286),(345,286),(365,282),(380,276),(390,268),(402,263),(425,262),(440,260),(455,252),(470,245),(485,243),(505,243),(520,238),(535,232),(550,226),(560,225),(580,229),(600,233),(610,233),(625,229),(640,226)]
SH=[(425,143),(440,155),(425,157),(400,157),(365,158),(340,161),(305,165),(275,172),(254,175),(272,179),(275,185),(250,189),(215,197),(227,203),(205,209),(194,216),(205,224),(228,232),(248,241),(244,250),(222,260),(218,267),(200,270),(165,277),(150,283),(140,291),(122,298),(112,302),(138,314),(150,335)]
water=poly(SH+WL[1:]+[(640,143)])
under=poly(WL+[(640,360),(180,360),(150,340)])&~water
dol=poly([(516,183),(528,168),(548,166),(553,161),(556,172),(568,182),(576,190),(573,193),(563,191),(560,196),(556,186),(545,185),(535,186),(530,182)])|poly([(562,168),(568,158),(590,157),(597,155),(600,160),(608,175),(614,188),(611,191),(599,189),(596,176),(586,174),(575,175),(572,168)])
rock=water&(X<468)&(Y<160)&(R>B+8); rock|=water&poly([(255,290),(270,289),(282,295),(270,301),(255,302)])
water&=~(dol|rock)
def quant(m,k):
    px=A[m].astype(np.uint8);im=Image.fromarray(px.reshape(1,-1,3));q=im.quantize(k,method=0,kmeans=3)
    pal=np.array(q.getpalette()[:k*3],np.float32).reshape(-1,3);return pal,np.asarray(q)[0]
def region(m,k,amp,phase,wave,sec,levels=3):
    """wave(farbe,amp)->64 Farben. amp 0..1 wird in Stufen geteilt."""
    pal,q=quant(m,k);a=np.clip(np.round(amp[m]*levels),0,levels).astype(int)
    r=np.zeros(len(q),np.int32);ph=(np.floor(phase[m]*N)%N).astype(np.int32)
    for c in np.unique(q):
        for l in np.unique(a[q==c]):
            s=(q==c)&(a==l)
            if l==0: r[s]=P.add(pal[c])
            else: r[s]=P.add(wave(pal[c],l/levels),sec)
    ph[a==0]=0;P.row[m]=r;P.ph[m]=ph
T=np.arange(N)/N
def ridge(p,k): return np.maximum(0,np.cos(2*np.pi*p))**k
# 1. alles statisch
region(np.ones((H,W),bool),256,np.zeros((H,W)),X*0,None,0)
# 2. Himmel: Licht laeuft langsam von der Sonne nach aussen
sky=(Y<143)&(X>225)&(LU>118)&~((G>B+14)&(G>R+6)&((LU<135)|(X<330)));gul=np.zeros((H,W),bool)
for x0,y0,x1,y1 in [(374,72,398,90),(562,57,592,86),(586,76,602,86),(536,82,552,91),(434,97,450,106),(320,126,342,146),(338,113,356,128),(358,126,374,142),(230,14,262,38),(246,48,278,68),(352,84,376,106)]:
    if y1<112:
        t=np.linspace(0,1,x1-x0)[None,:,None];bg=np.median(A[y0:y1,x0-3:x0],1)[:,None]*(1-t)+np.median(A[y0:y1,x1:x1+3],1)[:,None]*t
        gul[y0:y1,x0:x1]|=np.abs(A[y0:y1,x0:x1]-bg).max(2)>34
    else: gul[y0:y1,x0:x1]=True

r=np.hypot(X-513,(Y-109)*1.25)
def skyw(c,a): 
    w=np.cos(2*np.pi*T)[:,None]*.5+.5
    return mix(c,np.minimum(255,c*1.0+[26,17,4]),a*w)
grey=gul   # Moewen bleiben ruhig
sky&=~grey
region(sky,96,np.clip(1.15-r/330,.25,1),r/75+.35*noise(60,18,1),skyw,11)
# 3. Wind im Laub
leaf=(G>R+6)&(G>B+14)&(Y<350)&(X<445)&~water&~under&~sky&~gul
region(leaf,48,np.full((H,W),1.),(X-.45*Y)/150+.55*noise(26,20,2),lambda c,a:c*(1+.34*ridge(T-.5,3)[:,None]-.07)+ridge(T-.5,3)[:,None]*[14,12,0],7.5,1)
# 4. Offenes Wasser: Wellen laufen zum Ufer
px=[];S=SH[3:]
for (a,b),(c,d) in zip(S,S[1:]):
    n=max(2,int(np.hypot(c-a,d-b)/3))
    px+=[(a+(c-a)*i/n,b+(d-b)*i/n) for i in range(n)]
px=np.array(px,np.float32);hz=112
def persp(x,y): z=4300/(y-hz);return (x-330)*z/34,z*2.6
gx,gy=persp(X,np.maximum(Y,143));sx,sy=persp(px[:,0],px[:,1])
D=np.full((H,W),1e9,np.float32)
for i in range(len(px)): D=np.minimum(D,np.hypot(gx-sx[i],gy-sy[i]))
scr=np.full((H,W),1e9,np.float32);near=np.zeros((H,W),np.int32)
for i in range(len(px)):
    dd=np.hypot(X-px[i,0],(Y-px[i,1])*1.5);k=dd<scr;scr[k]=dd[k];near[k]=i
n1=noise(34,5,3,3);n2=noise(9,2.5,4,2)
warm=water&(R>B+4)&(X>440)
base=np.where(Y<200,D/26,scr/46+D/60)
far=np.clip((Y-150)/26,0,1);base=base*far+(1-far)*(Y/8+np.median(base[165:175]))
ph=-base+.75*n1+.35*n2+.22*LU/255
DK,LI,FO=np.array([22,96,112.]),np.array([142,214,204.]),np.array([244,250,246.])
def wat(c,a):
    l=lum(c)/255;cr=ridge(T,5)[:,None];tr=ridge(T-.45,2)[:,None]
    hi=mix(LI,FO,min(1,l*1.35)) if l>.42 else mix(c,LI,.75)
    o=mix(c,hi,0)*(1-a*cr*.62)+hi*a*cr*.62
    return o*(1-a*tr*(.34 if l<.62 else .26))+mix(DK,c,.45)*a*tr*(.34 if l<.62 else .26)
region(water&~warm,96,np.clip(.45+(Y-143)/110,.45,1),ph,wat,5.2)
# 5. Brecher: Schaum faellt
br=(poly([(262,186),(280,176),(300,183),(318,176),(345,205),(378,212),(392,196),(425,212),(455,226),(440,228),(415,216),(398,216),(376,240),(345,243),(298,224),(262,202)])|poly([(436,176),(446,174),(462,186),(488,178),(500,186),(484,190),(478,197),(448,197)]))&water&(LU>150)
region(br,40,np.ones((H,W)),Y/17+.9*noise(7,7,5,2),lambda c,a:mix(c,[255,255,252],0)*(1-.38*ridge(T,2)[:,None])+np.array([112,176,196.])*.38*ridge(T,2)[:,None]+18*ridge(T-.5,3)[:,None],2.3,1)
# 6. Sonnenglitzern
hsh=np.random.default_rng(9).random((H,W//4+2)).astype(np.float32);sp=hsh[Y.astype(int),((X+Y*7%4)//4).astype(int)]
def gl(c,a):
    f=ridge(T,7)[:,None];d=ridge(T-.5,1)[:,None]
    o=mix(c,[255,250,206],0)*(1-.85*f)+np.array([255,250,206.])*.85*f;return o*(1-.24*d)+np.array([70,130,140.])*.24*d
region(warm,48,np.ones((H,W)),sp*.85+Y/60,gl,3.4,1)
# 7. Delfin-Spritzer
sl=(poly([(545,180),(556,184),(562,196),(570,186),(590,205),(575,210),(548,210)])|poly([(590,176),(598,178),(603,190),(622,178),(622,200),(588,201)]))&water&(LU>150)
region(sl,16,np.ones((H,W)),Y/16+.8*sp,lambda c,a:mix(c,[70,140,150],0)*(1-.6*ridge(T,2)[:,None])+np.array([70,140,150.])*.6*ridge(T,2)[:,None],1.6,1)
# 8. Auslaufende Wellen auf dem Sand (echte Palettenbereiche je Abstand)
K=12;wet=~water&~under&~rock&(R>B+12)&(R>125)&(R>=G)&(X>105)&(X<300)&(Y>172)&(Y<300)
dist=scr/np.where(Y>235,1.0,np.where(Y>205,.8,.45))
sw=wet&(dist<K)
pal,q=quant(sw,14);lev=np.clip(dist[sw]+1.3*(noise(12,8,6)[sw]-.5)*2,0,K-1).astype(int)
al=near/len(px);rr=np.zeros(len(q),np.int32)
tt=np.arange(N)/N; reach=(K+1.5)*np.sin(np.pi*tt)**1.6
def swash(c,k):
    o=[]
    for i in range(N):
        j=(-i)%N;d=reach[j]-k;up=j<N/2      # Index laeuft rueckwaerts zur Zeit
        if d<=0:
            since=(j/N-.5) if j>N/2 else 1; wetf=max(0,1-since*2.6) if j>N/2 and reach.max()>k else 0
            o.append(np.asarray(c)*(1-.15*wetf))
        elif d<(2.4 if up else 1.2): o.append(mix(c,FO,.92 if up else .55))
        else: o.append(mix(c,[170,205,196],.55*(1 if up else .75)))
    return o
for c in np.unique(q):
    for k in range(K):
        s=(q==c)&(lev==k)
        if s.any(): rr[s]=P.add(swash(pal[c],k),7.8)
P.row[sw]=rr;P.ph[sw]=(np.floor(-(.42*np.sin(al*9)+.1)[sw]*N)%N).astype(int)
# 9. Unter Wasser: Strahlen + Lichtnetz
wl=np.interp(X,[p[0] for p in WL],[p[1] for p in WL]);dep=Y-wl
wt=(B>R+34)&(G>R+22)
ang=np.degrees(np.arctan2(X-528,Y-165))
rays=under&(Y<305)
ra=np.clip(1-dep/85,0,1)*np.clip(1.25-np.abs(X-525)/130,0,1)*np.where(wt|(LU>105)&(G>R+14),1,.6)
def ray(c,a): w=ridge(T,2)[:,None];return c+a*(w*[34,62,46]-[3,9,8])
region(rays,64,np.maximum(ra,.12*0),ang/27+.5*np.sin(ang/7.)+.12*noise(20,20,8),ray,9)
c1=noise(46,13,11,2);c2=noise(30,9,12,2)
cau=under&(Y>=286)&(ra<.13)
ca=np.clip((dep-6)/40,0,1)*np.where(wt|(LU>120)&(G>R),1,.42)
def cw(c,a): w=(ridge(T,10)+.55*ridge(T-.38,14))[:,None];return c*(1-.05*a)+a*w*[62,84,66]
region(cau,96,ca,c1*3.2+c2*.9+X/400,cw,8)
bub=under&(LU>150)&(np.abs(G-B)<40)&(R<G-8)&(Y>245)&(Y<345)
region(bub,12,np.ones((H,W)),-Y/22+.3*sp,lambda c,a:mix(c,[40,130,150],0)*(1-.75*ridge(T,1)[:,None])+np.array([40,130,150.])*.75*ridge(T,1)[:,None],2.6,1)
# 10. Schaumkante der Wasserlinie glitzert entlang
ed=(np.abs(dep)<5)&(LU>165)&(X>150)
region(ed,16,np.ones((H,W)),-X/70+.4*sp,lambda c,a:c*(1-.24*ridge(T,2)[:,None])+np.array([60,150,170.])*.24*ridge(T,2)[:,None],3.2,1)
if __name__=='__main__':
    P.save('strand','../strand.js',dict(titel='Strand',pos=[.62,.5]))
