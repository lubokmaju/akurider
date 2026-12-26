"""Isi kawasan lapang: petak letak kereta, barisan motor, laman rumput dan pokok. Hasil: data/laman.json
parkir [x,z,sudut,bilangan petak sebaris,baris 1|2], motor [x,z,sudut,bilangan], rumput [x,z,sudut,panjang,lebar], pokok [x,z,jenis,skala]"""
import json,math,os,random,sys
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bandar_cfg import KOD,C
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'+C['data']; q=2; W,H=1460*q,2020*q; rd=random.Random(12)
baca=lambda n:json.load(open(R+n+'.json')); t,pr,bg,jl=baca('tanah'),baca('perabot'),baca('bangunan'),baca('jalan')
px=lambda x,z:((x+760)*q,(z+1010)*q)
def isi(d):
    im=Image.new('L',(W,H)); D=ImageDraw.Draw(im); v=np.array(d['v']).reshape(-1,2)/100*q+[760*q,1010*q]
    for a,b,c in np.array(d['i']).reshape(-1,3): D.polygon([tuple(v[a]),tuple(v[b]),tuple(v[c])],fill=1,outline=1)
    return np.array(im)>0
f=isi(t['turap'])&~isi(t['kaki'])&~isi(t['rumput'])&~isi(t['air']); jalan=isi(t['jalan'])
im=Image.new('L',(W,H)); D=ImageDraw.Draw(im)
for b in bg['b']: D.polygon([px(x/100,z/100) for x,z in b[5]],fill=1,outline=1)
bina=np.array(im)>0; f&=~jalan&~bina; f&=ndi.distance_transform_edt(~bina)>2.2*q; f&=ndi.distance_transform_edt(~jalan)>7.5*q
im=Image.fromarray(np.uint8(f)); D=ImageDraw.Draw(im); buang=lambda x,z,r:D.ellipse([*px(x-r,z-r),*px(x+r,z+r)],fill=0)
seg=[]
for e in jl['ruas']:
    p=e['p']
    for a,b in zip(p,p[1:]):
        D.line([px(a[0],a[1]),px(b[0],b[1])],fill=0,width=int((e['w']+(6 if e.get('u') else 3))*q)); l=math.hypot(b[0]-a[0],b[1]-a[1])
        for k in range(int(l//6)+1): u=min(1,k*6/(l or 1)); seg.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u,math.atan2(b[1]-a[1],b[0]-a[0])))
for r in pr['rel']: D.line([px(a[0],a[1]) for a in r],fill=0,width=12*q)
for x,z,*_ in pr['pokok']: buang(x,z,1.7)
for x,z,*_ in pr['lampu']: buang(x,z,1.2)
for n,x,z in pr['stesen']: buang(x,z,16)
for x,z,r in pr['menara']: buang(x,z,40)
for x,z in ((587,-618),(-434,-835),(-419,-486)) if KOD=='kl' else ((-152,-348),(230,-85)): buang(x,z,34) # masjid dan surau: laluan pejalan kaki kekal lapang
f=np.array(im)>0; f[:8]=f[-8:]=0; f[:,:8]=f[:,-8:]=0
from scipy.spatial import cKDTree
seg=np.array(seg); T=cKDTree(seg[:,:2]); d=ndi.distance_transform_edt(f)/q
def muat(x,z,a,L,B,g=0):
    c,s=math.cos(a),math.sin(a); i=np.linspace(-L/2-g,L/2+g,max(3,int(L)+2)); j=np.linspace(-B/2-g,B/2+g,max(3,int(B)+2)); I,J=np.meshgrid(i,j); X=((x+I*c-J*s+760)*q).astype(int); Z=((z+I*s+J*c+1010)*q).astype(int)
    if X.min()<0 or Z.min()<0 or X.max()>=W or Z.max()>=H: return None
    return X,Z
def cuba(x,z,a,L,B):
    m=muat(x,z,a,L,B); return m is not None and f[m[1],m[0]].all()
def ambil(x,z,a,L,B,g):
    c,s=math.cos(a),math.sin(a); v=[px(x+i*(L/2+g)*c-j*(B/2+g)*s,z+i*(L/2+g)*s+j*(B/2+g)*c) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; x0=max(0,int(min(p[0] for p in v))-1); z0=max(0,int(min(p[1] for p in v))-1); x1=min(W,int(max(p[0] for p in v))+2); z1=min(H,int(max(p[1] for p in v))+2)
    im=Image.new('L',(x1-x0,z1-z0)); ImageDraw.Draw(im).polygon([(p[0]-x0,p[1]-z0) for p in v],fill=1,outline=1); f[z0:z1,x0:x1]&=np.array(im)==0
P,Mt,G,K=[],[],[],[]; zz,xx=np.nonzero(d[::6,::6]>1.5); titik=[(x*6/q-760,z*6/q-1010) for x,z in zip(xx,zz)]; dj,ix=T.query(np.array(titik)); susun=sorted(range(len(titik)),key=lambda k:dj[k]+rd.uniform(0,30))
def pusing(dmin):
    for k in susun:
        x,z=titik[k]; ci,ri=int((x+760)*q),int((z+1010)*q)
        if f[ri,ci] and d[ri,ci]>=dmin: yield x,z,float(seg[ix[k]][2])+(math.pi/2 if rd.random()<.25 else 0),d[ri,ci],KOD=='kl' and math.hypot(x-60,z+650)<290
def laman(x,z,a,L,B):
    G.append([round(x,1),round(z,1),round(a,3),L,B]); ambil(x,z,a,L,B,2.8); n=max(1,round(L/8)); c,s=math.cos(a),math.sin(a); j=2 if rd.random()<.3 else 0 if B>=8 and rd.random()<.6 else 1
    for i in range(n): u=(i-(n-1)/2)*L/n+rd.uniform(-.5,.5); v=rd.uniform(-B*.18,B*.18); K.append([round(x+u*c-v*s,1),round(z+u*s+v*c,1),j,round(rd.uniform(.85,1.2),2)])
for br,B,dm in((2,16.4,7.5),(1,11,5)): # peringkat 1: tempat letak kereta
    for x,z,a,dd,klcc in pusing(dm):
        if klcc or rd.random()<.30: continue
        for n in(12,10,8,6,5):
            if cuba(x,z,a,n*2.6+1,B): P.append([round(x,1),round(z,1),round(a,3),n,br]); ambil(x,z,a,n*2.6+1,B,3); break
for L,B in((26,12),(20,10),(15,8),(11,6)): # peringkat 2: laman rumput
    for x,z,a,dd,klcc in pusing(B*.45):
        if cuba(x,z,a,L,B): laman(x,z,a,L,B)
for x,z,a,dd,klcc in pusing(1.6): # peringkat 3: sedikit barisan motor
    if len(Mt)>=170: break
    if klcc or rd.random()<.8: continue
    for n in(16,12,8):
        if cuba(x,z,a,n*.78+1,2.4): Mt.append([round(x,1),round(z,1),round(a,3),n]); ambil(x,z,a,n*.78+1,2.4,2.2); break
for L,B in((8,4.4),(5.5,3.2)): # peringkat 4: batas kecil, separuh saja supaya masih ada ruang jalan kaki
    for x,z,a,dd,klcc in pusing(B*.45):
        if rd.random()<.6 and cuba(x,z,a,L,B): laman(x,z,a,L,B)
# depan Lot 10 dan Pavilion ialah laluan pejalan kaki: tiada letak kereta atau laman di situ
im=Image.new('L',(W,H)); D=ImageDraw.Draw(im)
for b in bg['b']:
    if b[4] in(('Lot 10','Pavilion Kuala Lumpur') if KOD=='kl' else ('Johor Bahru City Square','Johor Bahru Sentral','Komtar JBCC')): D.polygon([px(x/100,z/100) for x,z in b[5]],fill=1)
dm=ndi.distance_transform_edt(np.array(im)==0)/q
def luar(p,L=0): return dm[int((p[1]+1010)*q),int((p[0]+760)*q)]>(18+L/2 if L else 14)
P=[p for p in P if luar(p,p[3]*2.6)]; Mt=[p for p in Mt if luar(p,p[3]*.78)]; Kb=[g for g in G if not luar(g,g[3])]; G=[g for g in G if luar(g,g[3])]
K=[k for k in K if luar(k) and not any(math.hypot(k[0]-g[0],k[1]-g[1])<=g[3]/2+1 for g in Kb)]
json.dump({'parkir':P,'motor':Mt,'rumput':G,'pokok':K},open(R+'laman.json','w'),separators=(',',':'))
print('parkir',len(P),'petak',sum(p[3]*p[4] for p in P),'baris motor',len(Mt),sum(m[3] for m in Mt),'rumput',len(G),'pokok',len(K),os.path.getsize(R+'laman.json'))
