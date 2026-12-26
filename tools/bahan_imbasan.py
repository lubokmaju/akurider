"""Bahan imbasan CC0 (Poly Haven, ambientCG) -> tekstur permainan. Guna: python bahan_imbasan.py <folder sumber> [langit aspal kaki turap lembap daun]
Sumber: h4/*.hdr (4K), t/<nama>_{diff,nor_gl,rough}.jpg (1K), x/LeafSet*/ (zip ambientCG 1K-JPG dibuka)."""
import os,sys,math,random
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=R+'/textures/'; S=sys.argv[1].rstrip('/')+'/'; rd=random.Random(8)
simpan=lambda a,n,q=84,**k:Image.fromarray(np.uint8(np.clip(a,0,1)*255+.5)).save(T+n+'.webp',quality=q,method=5,**k)
buka=lambda n:np.array(Image.open(S+n).convert('RGB')).astype(np.float32)/255
licin=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def hdr(f):
    b=open(f,'rb').read(); i=b.index(b'\n\n')+2; j=b.index(b'\n',i); s=b[i:j].split(); h,w=int(s[1]),int(s[3]); p=j+1; o=np.zeros((h//2,w,4),np.uint8); d=np.frombuffer(b,np.uint8)
    for y in range(h//2):
        p+=4
        for c in range(4):
            x=0; r=o[y,:,c]
            while x<w:
                n=int(d[p])
                if n>128: r[x:x+n-128]=d[p+1]; x+=n-128; p+=2
                else: r[x:x+n]=d[p+1:p+1+n]; x+=n; p+=1+n
    return (o[...,:3]*np.ldexp(1.0,o[...,3].astype(int)-136)[...,None]).astype(np.float32)
def langit():
    # R = tebal awan, G = terang awan, B = mendung penuh
    a=hdr(S+'h4/kloofendal_48d_partly_cloudy_puresky.hdr'); r,g,b=a[...,0],a[...,1],a[...,2]; tp=1-r/np.maximum(b,1e-6)
    k=8; kecil=tp[::k,::k]; biru=ndi.zoom(ndi.gaussian_filter(ndi.maximum_filter(kecil,(41,61),mode='wrap'),(10,16),mode='wrap'),k,order=1)[:tp.shape[0],:tp.shape[1]]
    m=1-licin(.18,.80,tp/np.maximum(biru,.12)); L=np.log(np.maximum(a.mean(2),1e-4)); w=m+1e-3
    G=lambda q:ndi.zoom(ndi.gaussian_filter(q[::k,::k],(22,34),mode=('nearest','wrap')),k,order=1)[:tp.shape[0],:tp.shape[1]]
    t=L-G(L*w)/G(w); c=np.clip(.62+t*.42,0,1); c=np.where(m>.02,c,.62)
    u=hdr(S+'h4/mud_road_puresky.hdr').mean(2); u=np.log(np.maximum(u,1e-4)); u=u-np.median(u,1,keepdims=True)*.6-np.median(u)*.4; u=np.clip(.5+u*.55,0,1)
    im=np.dstack([m,c,u]); print('langit',im.shape,im.reshape(-1,3).mean(0)); simpan(im,'langit',82)
def padan(a,m): # tukar purata warna supaya cahaya permainan yang sedia ada kekal seimbang
    return a*(np.array(m)/255/a.reshape(-1,3).mean(0))
def lantai(src,out,mean,pudar=.35,q=84):
    a=buka(f't/{src}_diff.jpg'); L=a.mean(2,keepdims=True); a=a*(1-pudar)+L*pudar; besar=ndi.gaussian_filter(a,(160,160,0),mode='wrap'); a=a/besar*besar.mean((0,1)); a=padan(a,mean)
    k=np.array(Image.open(S+f't/{src}_rough.jpg').convert('L')).astype(np.float32)/255; k=np.clip(k/k.mean()*.75,.1,1)
    simpan(np.dstack([a,k]),out+'_w',q,exact=True,alpha_quality=70); simpan(buka(f't/{src}_nor_gl.jpg'),out+'_n',q-8)
def lembap():
    a=buka('t/worn_mossy_plasterwall_diff.jpg').mean(2); a=a/ndi.gaussian_filter(a,120,mode='wrap'); a=np.array(Image.fromarray(np.uint8(np.clip(a*.62,0,1)*255)).resize((512,512),Image.LANCZOS)); Image.fromarray(a).save(T+'lembap.webp',quality=78)
def helai(n,had=9): # potong setiap helai daun imbasan, pangkal di bawah
    c=np.array(Image.open(S+f'x/{n}/{n}_1K-JPG_Color.jpg').convert('RGB')); o=np.array(Image.open(S+f'x/{n}/{n}_1K-JPG_Opacity.jpg').convert('L')); l,k=ndi.label(o>110); r=[]
    for i,s in enumerate(ndi.find_objects(l)):
        if (l[s]==i+1).sum()<4000: continue
        m=np.where(l[s]==i+1,o[s],0).astype(np.uint8); r.append(Image.fromarray(np.dstack([c[s],m])))
    return r[:had]
def tampal(L,h,x,y,p,sudut,warna,lebar=1): # tampal helai: pangkal di (x,y), panjang p, tumbuh ke arah sudut
    w=max(2,int(p*h.width/h.height*lebar)); q=h.resize((w,max(2,int(p))),Image.LANCZOS); a=np.array(q).astype(np.float32); g=a[...,:3].mean(2,keepdims=True); mk=a[...,3]>120; C=a[...,:3]/max(1,g[mk].mean()); C=(C*.35/np.maximum(C[mk].mean(0),.05)+.65*g/max(1,g[mk].mean())); a[...,:3]=np.clip(C*np.array(warna),0,255); q=Image.fromarray(np.uint8(a)); K=Image.new('RGBA',(2*q.height+4,)*2); K.paste(q,(K.width//2-w//2,K.height//2-q.height)); K=K.rotate(-math.degrees(sudut)-90,Image.BICUBIC); L.alpha_composite(K,(int(x)-K.width//2,int(y)-K.height//2)) if 0<=int(x)-K.width//2<L.width-K.width and 0<=int(y)-K.height//2<L.height-K.height else None
def daun():
    from PIL import ImageDraw
    Z=1536; H=768; G=420; im=Image.new('RGBA',(H*3,H),(0,0,0,0)) # G = ruang tepi supaya helai di pinggir tidak terpotong
    for t,(src,n,pj,hj) in enumerate([('LeafSet024',62,(58,88),(80,100,48)),('LeafSet022',44,(92,138),(66,90,42))]):
        D=helai(src); L=Image.new('RGBA',(Z+2*G,)*2,(0,0,0,0)); d=ImageDraw.Draw(L)
        for k in range(n): # ranting berselerak, belakang gelap dan depan terang
            f0=k/n; a=rd.uniform(0,6.283); r0=math.sqrt(rd.random())*400; x=G+Z/2+math.cos(a)*r0; y=G+Z/2+math.sin(a)*r0; a+=rd.uniform(-1.1,1.1); bg=rd.uniform(-.9,.9); P=rd.uniform(200,330); sh=.42+.62*f0; m=9 if t==0 else 7
            for j in range(m):
                f=j/m; a2=a+bg*f; nx=x+math.cos(a2)*P/m; ny=y+math.sin(a2)*P/m
                if math.hypot(nx-G-Z/2,ny-G-Z/2)>640: break
                d.line([(x,y),(nx,ny)],fill=(70,60,42,255),width=max(3,int(8*(1-f))))
                for s in(-1,1): v=sh*rd.uniform(.78,1.2); kn=1.3 if rd.random()<.05 else 1; tampal(L,rd.choice(D),nx,ny,rd.uniform(*pj)*(1-.2*f),a2+s*rd.uniform(.45,1.3),(hj[0]*v*kn,hj[1]*v,hj[2]*v),rd.uniform(.6,1))
                x,y=nx,ny
        L=L.crop((G,G,G+Z,G+Z)); im.paste(L.resize((H,H),Image.LANCZOS),(t*H,0)); print(src,len(D),'liput',(np.array(L)[...,3]>120).mean().round(2))
    D=helai('LeafSet013'); L=Image.new('RGBA',(Z+1400,Z+1400),(0,0,0,0)); d=ImageDraw.Draw(L); O=700 # pelepah palma: pangkal di kiri
    for k in range(74):
        f=k/73; x=O+90+f*(Z-330); l=560*math.sin(math.pi*min(1,f*.80+.16))**.7
        for s in(-1,1): v=rd.uniform(.62,1.15); tampal(L,rd.choice(D),x,O+Z/2,l*rd.uniform(.86,1.05),s*(1.10-.55*f+rd.uniform(-.10,.10)),(82*v,102*v,48*v),.55)
    d.line([(O+16,O+Z/2),(O+Z-230,O+Z/2)],fill=(118,116,70,255),width=14); im.paste(L.crop((O,O,O+Z,O+Z)).resize((H,H),Image.LANCZOS),(2*H,0))
    a=np.array(im).astype(np.float32); idx=ndi.distance_transform_edt(~(a[...,3]>60),return_distances=False,return_indices=True); a[...,:3]=a[...,:3][idx[0],idx[1]]; Image.fromarray(np.uint8(a)).save(T+'daun.webp',quality=80,alpha_quality=85,exact=True,method=5)
kerja={'langit':langit,'aspal':lambda:lantai('asphalt_04','aspal',(76,75,74),.8,78),'kaki':lambda:lantai('brick_pavement_03','kaki',(124,108,98),.1,76),'turap':lambda:lantai('concrete_pavement_02','turap',(140,134,125),.35,68),'lembap':lembap,'daun':daun}
for n in sys.argv[2:] or kerja: kerja[n]()
