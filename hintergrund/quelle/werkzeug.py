"""Gemeinsame Werkzeuge: indiziertes Bild (Zeile, Phase) + zyklische Palette."""
import numpy as np, json, zlib, base64
from PIL import Image, ImageDraw
W,H,N=640,360,32
Y,X=np.mgrid[0:H,0:W].astype(np.float32)
rng=np.random.default_rng(7)
def noise(sx,sy,seed,oct=2):
    r=np.random.default_rng(seed);o=np.zeros((H,W),np.float32);a=1;t=0
    for k in range(oct):
        g=r.random((max(3,int(H/sy*2**k)+3),max(3,int(W/sx*2**k)+3))).astype(np.float32)
        o+=a*np.asarray(Image.fromarray(g).resize((W,H),3));t+=a;a*=.5
    return o/t
def poly(p):
    m=Image.new('L',(W,H));ImageDraw.Draw(m).polygon(p,fill=1);return np.asarray(m)>0
def lum(c): return np.asarray(c,np.float32)@np.array([.299,.587,.114],np.float32)
def mix(a,b,t): return np.asarray(a,np.float32)*(1-t)+np.asarray(b,np.float32)*t
B8=np.array([[0,32,8,40,2,34,10,42],[48,16,56,24,50,18,58,26],[12,44,4,36,14,46,6,38],[60,28,52,20,62,30,54,22],[3,35,11,43,1,33,9,41],[51,19,59,27,49,17,57,25],[15,47,7,39,13,45,5,37],[63,31,55,23,61,29,53,21]])/64
BAY=np.tile(B8,(H//8+1,W//8+1))[:H,:W].astype(np.float32)
class Pic:
    def __init__(s):
        s.row=np.zeros((H,W),np.int32);s.ph=np.zeros((H,W),np.int32);s.rows=[];s.key={}
    def add(s,cols,sec=0,smooth=1):
        """cols: (n,3); n=1 statisch, sonst zyklisch mit Umlaufzeit sec"""
        c=np.clip(np.round(np.asarray(cols,np.float32).reshape(-1,3)),0,255).astype(np.uint8)
        k=(c.tobytes(),round(sec,2),smooth)
        if k not in s.key: s.key[k]=len(s.rows);s.rows.append((c,round(sec,2),smooth))
        return s.key[k]
    def put(s,m,r,ph=0):
        n=len(s.rows[r][0]);s.row[m]=r
        s.ph[m]=(np.floor(ph[m] if isinstance(ph,np.ndarray) else ph)%n).astype(np.int32)
    def frame(s,t):
        L=[]
        for c,sec,sm in s.rows:
            n=len(c)
            if n==1: L.append(c.astype(np.float32));continue
            o=(t/sec*n)%n;i=int(o);f=(o-i) if sm else 0;c=c.astype(np.float32)
            L.append(np.roll(c,i,0)*(1-f)+np.roll(c,i+1,0)*f)
        p=np.concatenate(L).round().astype(np.uint8);return p[s.index()]
    def index(s):
        st=np.cumsum([0]+[len(r[0]) for r in s.rows])[:-1];return st[s.row]+s.ph
    def prune(s):
        u=np.unique(s.row);mp=np.zeros(len(s.rows),np.int32);mp[u]=np.arange(len(u));s.row=mp[s.row];s.rows=[s.rows[i] for i in u]
    def save(s,name,fn,meta):
        s.prune();ix=s.index();assert ix.max()<65536
        # Low-/High-Byte getrennt: packt besser
        pal=np.concatenate([r[0] for r in s.rows]);lo=(ix&255).astype(np.uint8);hi=(ix>>8).astype(np.uint8)
        co=zlib.compressobj(9,8,-15);d=co.compress(pal.tobytes()+lo.tobytes()+hi.tobytes())+co.flush()
        o=dict(w=W,h=H,n=len(pal),rows=[[len(r[0]),r[1],r[2]] for r in s.rows],**meta,data=base64.b64encode(d).decode())
        open(fn,'w').write('(window.CC_BILDER=window.CC_BILDER||{})[%s]=%s;\n'%(json.dumps(name),json.dumps(o,ensure_ascii=False,separators=(',',':'))))
        print(name,'Farben',len(pal),'Bereiche',sum(len(r[0])>1 for r in s.rows),'KB',len(o['data'])//1024)
