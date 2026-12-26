"""Tekstur lukisan tangan: turap, papan tanda jalan, papan kedai, daun, plat, meter, jalan. Juga tukar semua kepada webp."""
import os,math,random,json,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage as ndi
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,R+'/tools')
from bandar_cfg import KOD,C
T=R+'/textures/'; rng=np.random.default_rng(3); rd=random.Random(3)
F='/usr/share/fonts/truetype/dejavu/'; f=lambda n,s:ImageFont.truetype(F+n+'.ttf',s)
def fbm(n,o,b=4,s=1):
    a=np.zeros((n,n)); amp=1
    for k in range(o):
        m=b*2**k
        if m>n: break
        g=rng.random((m,m)); a+=amp*ndi.zoom(g,n/m,order=3,mode='grid-wrap',grid_mode=True); amp*=.55
    a-=a.min(); return a/a.max()
sv=lambda a,n,q=88:Image.fromarray(np.uint8(np.clip(a,0,1)*255)).save(T+n+'.webp',quality=q,method=4)
def nrm(h,k): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; l=np.sqrt(gx*gx+gy*gy+1); return np.dstack([-gx/l*.5+.5,gy/l*.5+.5,1/l*.5+.5])
def aspal():
    n=1024; big=fbm(n,5,4); g=rng.random((n,n)); g=ndi.gaussian_filter(g,.8,mode='wrap'); g=(g-g.min())/(g.max()-g.min()); h=g*.8+big*.25
    crack=np.abs(fbm(n,6,6)-.5); crack=np.clip(1-crack*70,0,1)*(fbm(n,3,3)>.60); h-=crack*.6; c=.30+.16*(g-.5)+.10*(big-.5)-crack*.12
    im=np.dstack([c*1.02,c,c*.985]); sv(im,'aspal_w'); sv(nrm(h,1.7),'aspal_n',90)
    a=fbm(n,6,3); b=fbm(n,7,10); sv(np.dstack([a,b,fbm(n,5,24)]),'bising',90)
def kaki():
    n=1024; k=16; s=n//k; im=np.zeros((n,n,3)); h=np.zeros((n,n)); y,x=np.mgrid[0:n,0:n]; off=(y//(s//2))%2*(s//2); cx=((x+off)//s)%k; cy=y//(s//2)
    c=rng.random((k*2,k)); v=c[cy%(k*2),cx]; base=np.where((v>.72)[...,None],np.array([.50,.30,.24]),np.array([.56,.52,.47])); im=base*(.82+.30*v[...,None]); e=np.minimum(np.minimum((x+off)%s,s-1-(x+off)%s),np.minimum(y%(s//2),s//2-1-y%(s//2))); g=np.clip(e/2.2,0,1); d=fbm(n,7,5); im*=(.55+.45*g[...,None])*(.78+.4*d[...,None]); h=g*.6+rng.random((n,n))*.12+d*.3
    sv(im,'kaki_w'); sv(nrm(ndi.gaussian_filter(h,.7,mode='wrap'),1.6),'kaki_n',90)
def turap():
    n=1024; y,x=np.mgrid[0:n,0:n]; s=n//8; e=np.minimum(np.minimum(x%s,s-1-x%s),np.minimum(y%s,s-1-y%s)); g=np.clip(e/2,0,1); v=rng.random((8,8))[y//s,x//s]; d=fbm(n,7,4); c=(.55+.08*v)*(.6+.4*g)*(.80+.35*d); sv(np.dstack([c*1.03,c,c*.95]),'turap_w')
def rumput():
    n=1024; a=fbm(n,7,6); b=ndi.gaussian_filter(rng.random((n,n)),(1.6,.7),mode='wrap'); b=(b-b.min())/(b.max()-b.min()); c=.35+.45*b+.3*(a-.5); sv(np.dstack([c*(.44+.16*a),c*.62,c*.20]),'rumput_w')
def daun():
    # tiga gugusan daun: pokok hujan, pokok jalan, pelepah palma
    im=Image.new('RGBA',(1536,512),(0,0,0,0))
    for t in(0,1):
        L=Image.new('RGBA',(1024,1024),(60,84,30,0)); d=ImageDraw.Draw(L)
        for k in range(5): a=rd.uniform(0,6.28); d.line([(512,560),(512+380*math.cos(a),540+360*math.sin(a))],fill=(70,56,40,255),width=9)
        for k in range(1150 if t==0 else 620):
            r=math.sqrt(rd.random())*440*(1+.12*math.sin(k)); a=rd.uniform(0,6.283); x,y=512+r*math.cos(a),512+r*.92*math.sin(a); s=rd.uniform(20,34) if t==0 else rd.uniform(34,58); q=rd.uniform(0,6.283); sh=.55+.55*(1-(y/1024))+rd.uniform(-.16,.16); c=tuple(int(max(0,min(255,v*sh))) for v in((104,138,52) if t==0 else(82,122,48)))
            p=[]
            for j in range(9): u=j/8; w=math.sin(math.pi*u)**.8*s*.24; p.append((u*s,w))
            p+= [(u,-w) for u,w in p[::-1]]; d.polygon([(x+u*math.cos(q)-w*math.sin(q),y+u*math.sin(q)+w*math.cos(q)) for u,w in p],fill=c+(255,)); d.line([(x,y),(x+s*math.cos(q),y+s*math.sin(q))],fill=tuple(int(v*1.18) if v<200 else 230 for v in c)+(255,),width=2)
        im.paste(L.resize((512,512),Image.BOX),(t*512,0))
    L=Image.new('RGBA',(1024,1024),(70,100,40,0)); d=ImageDraw.Draw(L)
    for k in range(64):
        u=k/63; x=40+u*940; l=360*math.sin(math.pi*min(1,u*.86+.12))**.7
        for s in(-1,1): x2,y2=x+l*.55,512+s*l; c=tuple(int(v*rd.uniform(.75,1.2)) for v in(86,128,46)); d.polygon([(x-8,512),(x+10,512),(x2,y2)],fill=c+(255,))
    d.line([(10,512),(1000,512)],fill=(130,128,70,255),width=14); im.paste(L.resize((512,512),Image.BOX),(1024,0))
    a=np.array(im).astype(float); m=a[...,3]>8
    idx=ndi.distance_transform_edt(~m,return_distances=False,return_indices=True); a[...,:3]=a[...,:3][idx[0],idx[1]]; Image.fromarray(np.uint8(a)).save(T+'daun.webp',quality=86,alpha_quality=90,exact=True)
def fit(d,t,w,h,n='DejaVuSans-Bold'):
    s=h
    while s>8 and d.textlength(t,font=f(n,s))>w: s-=2
    return f(n,s)
def kedai():
    N='''Restoran Seri Bukit|Kopitiam Ah Weng|Nasi Kandar Kampung|Mamak Corner 24 Jam|Satay Station|Char Kuey Teow Uncle Lim|Dim Sum Garden|Warung Mak Teh|Nasi Lemak Wangi|Roti Canai Kencang|Teh Tarik Bang Man|Ayam Goreng Rangup|Burger Bakar Tepi Jalan|Laksa Nyonya|Claypot House|Ikan Bakar Pak Din|Kari Kepala Ikan|Tomyam Seri Thai|Durian Corner|Cendol Pulut|Kedai Runcit Maju Jaya|Farmasi Sihat|Klinik Dr. Aminah|Kedai Emas Seri|Kedai Telefon KL|Gajet Hub|Butik Melur|Kain & Batik|Salon Rambut Ayu|Kedai Gunting Rambut|Urut Kaki|Hotel Bajet Bintang|Hotel Seri Alor|Backpackers KL|Kedai Buku Ilmu|Percetakan Pantas|Dobi Layan Diri|Pajak Gadai|Pengurup Wang|Travel & Tours|Tukang Jahit Ali|Optik Terang|Kedai Kasut Murah|Alat Ganti Motor|Bengkel Motor Ah Seng|Tayar & Bateri|Hardware Kim Huat|Kedai Bunga|Restoran Tandoor|Seafood Village|Mee Tarik|Kafe Hujan|Kopi Pekat|Bakeri Mentega|Boba Time|Ais Krim Potong|Pasar Mini 24|Kedai Cenderamata|Karaoke Merdu|Spa Melati|Tattoo Studio|Bar & Grill|Sushi Kecil|BBQ Korea'''.split('|')
    P=[((190,24,28),(255,236,120)),((12,92,54),(255,255,255)),((250,200,20),(170,20,20)),((20,50,130),(255,255,255)),((245,240,228),(180,30,30)),((235,110,20),(255,255,255)),((24,24,28),(255,205,90)),((120,20,70),(255,220,235)),((245,245,245),(20,80,150)),((16,120,130),(255,250,220))]
    if KOD=='jb': tukar={'Kedai Telefon KL':'Kedai Telefon JB','Hotel Bajet Bintang':'Hotel Bajet Meldrum','Hotel Seri Alor':'Hotel Seri Tebrau','Backpackers KL':'Backpackers JB','Restoran Seri Bukit':'Laksa Johor Mak Jah','Kedai Buku Ilmu':'Mee Bandung Muar','Bakeri Mentega':'Bakeri Dapur Kayu','Kopi Pekat':'Kopitiam Hiap Seng'}; N=[tukar.get(n,n) for n in N]
    if KOD=='ipoh': tukar={'Kedai Telefon KL':'Kedai Telefon Kinta','Hotel Bajet Bintang':'Hotel Bajet Kinta','Hotel Seri Alor':'Hotel Seri Perak','Backpackers KL':'Backpackers Ipoh','Restoran Seri Bukit':'Kopi Putih Pekan Lama','Kedai Buku Ilmu':'Tauge Ayam Uncle Loke','Bakeri Mentega':'Biskut Kacang Sin Wah','Kopi Pekat':'Kopitiam Lok Yuen','Durian Corner':'Limau Bali Tambun'}; N=[tukar.get(n,n) for n in N]
    if KOD=='kb': tukar={'Kedai Telefon KL':'Kedai Telefon Wau','Hotel Bajet Bintang':'Hotel Bajet Cik Siti','Hotel Seri Alor':'Hotel Seri Kelantan','Backpackers KL':'Backpackers KB','Restoran Seri Bukit':'Nasi Kerabu Kak Yah','Kedai Buku Ilmu':'Batik & Songket Che Mah','Bakeri Mentega':'Akok & Kuih Tradisi','Kopi Pekat':'Kopitiam Kubang Pasu','Durian Corner':'Nasi Tumpang Mek Na'}; N=[tukar.get(n,n) for n in N]
    if KOD=='kt': tukar={'Kedai Telefon KL':'Kedai Telefon Penyu','Hotel Bajet Bintang':'Hotel Bajet Payang','Hotel Seri Alor':'Hotel Seri Terengganu','Backpackers KL':'Backpackers KT','Restoran Seri Bukit':'Nasi Dagang Mok Teh','Kedai Buku Ilmu':'Keropok Lekor Pok Mat','Bakeri Mentega':'Batik & Tembaga Payang','Kopi Pekat':'Kopitiam Kampung Cina','Durian Corner':'Satar Bakar Pantai'}; N=[tukar.get(n,n) for n in N]
    if KOD=='alor': tukar={'Kedai Telefon KL':'Kedai Telefon Setar','Hotel Bajet Bintang':'Hotel Bajet Setar','Hotel Seri Alor':'Hotel Seri Kedah','Backpackers KL':'Backpackers Kedah','Restoran Seri Bukit':'Nasi Lemak Mak Nah Setar','Kedai Buku Ilmu':'Laksa Utara Pak Su','Bakeri Mentega':'Dodol & Kuih Karas','Kopi Pekat':'Kopi Tepi Sungai','Durian Corner':'Beras Jelapang Padi'}; N=[tukar.get(n,n) for n in N]
    im=Image.new('RGB',(2048,2048)); d=ImageDraw.Draw(im)
    for i,n in enumerate(N):
        x,y=(i%4)*512,(i//4)*128; b,c=P[rd.randrange(len(P))]; d.rectangle([x,y,x+511,y+127],fill=b); d.rectangle([x+5,y+5,x+506,y+122],outline=tuple(int(v*.8) for v in c),width=3)
        fo=fit(d,n,440,62,'DejaVuSans-Bold' if i%3 else 'DejaVuSerif-Bold'); d.text((x+256,y+54),n,font=fo,fill=c,anchor='mm'); d.text((x+256,y+102),rd.choice(['Buka 10 pagi – 10 malam','Sejak %d'%rd.randrange(1957,2019),'Buka setiap hari','Halal · Bersih · Sedap' if i<20 else 'Tingkat Bawah']),font=f('DejaVuSans',22),fill=tuple(int((a+q)/2) if 0 else q for a,q in zip(b,c)),anchor='mm')
    im.save(T+('kedai' if KOD=='kl' else 'kedai_'+KOD)+'.webp',quality=86)
    if KOD!='kl': return
    V='HOTEL SPA KOPI BAR MAKAN 24JAM KARAOKE SATAY DIMSUM SEAFOOD KLINIK FARMASI BUTIK DOBI KAFE EMAS'.split(); im=Image.new('RGB',(1024,1024)); d=ImageDraw.Draw(im)
    for i,t in enumerate(V):
        x,y=(i%8)*128,(i//8)*512; b,c=P[(i*7+2)%len(P)]; d.rectangle([x,y,x+127,y+511],fill=b); d.rectangle([x+6,y+6,x+121,y+505],outline=c,width=4); k=min(84,470//len(t))
        for j,ch in enumerate(t): d.text((x+64,y+256+(j-(len(t)-1)/2)*k),ch,font=f('DejaVuSans-Bold',int(k*.9)),fill=c,anchor='mm')
    im.save(T+'neon.webp',quality=86)
def jalan():
    J=json.load(open(R+'/'+C['data']+'jalan.json')); N=sorted({e['n'] for e in J['ruas'] if e['n'].split(' ')[0] in('Jalan','Lorong','Changkat','Persiaran','Tengkat','Medan','Tambak','Laluan',*(('Lebuhraya','Lebuh') if KOD in('ipoh','alor','kb','kt') else ()))})[:80]; im=Image.new('RGB',(2048,1024)); d=ImageDraw.Draw(im)
    for i,n in enumerate(N):
        x,y=(i%5)*409,(i//5)*64; d.rectangle([x,y,x+408,y+63],fill=(8,84,52)); d.rounded_rectangle([x+4,y+4,x+404,y+59],8,outline=(245,245,245),width=3); d.text((x+204,y+32),n.upper(),font=fit(d,n.upper(),370,34),fill=(250,250,250),anchor='mm')
    im.save(R+'/'+C['papan']+'.webp',quality=90); json.dump(N,open(R+'/'+C['data']+'papan.json','w'),ensure_ascii=False)
def kecil():
    im=Image.new('RGB',(512,256),(14,15,18)); d=ImageDraw.Draw(im)   # meter
    d.ellipse([140,8,372,240],fill=(24,25,28),outline=(120,120,125),width=4); 
    for k in range(13):
        a=math.radians(140+k*21.6); d.line([(256+96*math.cos(a),124+96*math.sin(a)),(256+108*math.cos(a),124+108*math.sin(a))],fill=(240,240,240),width=4)
        if k%2==0: d.text((256+78*math.cos(a),124+78*math.sin(a)),str(k*10),font=f('DejaVuSans-Bold',18),fill=(240,240,240),anchor='mm')
    d.text((256,170),'km/j',font=f('DejaVuSans',16),fill=(200,200,200),anchor='mm')
    for x,t,c in((66,'N',(40,190,90)),(446,'F',(230,150,40))): d.ellipse([x-36,88,x+36,160],outline=(90,90,95),width=3); d.text((x,124),t,font=f('DejaVuSans-Bold',34),fill=c,anchor='mm')
    im.save(T+'meter.webp',quality=90)
    im=Image.new('RGB',(256,136),(14,14,15)); d=ImageDraw.Draw(im); d.text((128,38),'WKL',font=f('DejaVuSans-Bold',58),fill=(240,240,240),anchor='mm'); d.text((128,98),'2027',font=f('DejaVuSans-Bold',62),fill=(240,240,240),anchor='mm'); im.save(T+'plat.webp',quality=92)
    n=256; y,x=np.mgrid[0:n,0:n]; r=np.hypot((x-128)/128,(y-128)/128)*(1+.10*(fbm(n,4,4)-.5)*3); c=.22*fbm(n,5,8)+.05; a=np.clip((1-r)*7,0,1); rim=np.exp(-((r-.86)/.08)**2); Image.fromarray(np.uint8(np.dstack([*(np.clip(c+rim*.16,0,1)*k for k in(1.02,1,.95)),a])*255)).save(T+'lubang.webp',quality=90)
def tukar():
    for d in('muka','kereta'):
        for n in sorted(os.listdir(T+d)):
            if not n.endswith('.png') or (d=='muka' and n[0]=='2' and '--semua' not in sys.argv): continue
            im=Image.open(T+d+'/'+n); im=im.convert('RGBA' if d=='kereta' and '_w' in n else 'RGB')
            if d=='muka': im=im.resize((1024,1024),Image.LANCZOS)
            im.save(T+d+'/'+n[:-4]+'.webp',quality=92 if '_n' in n or '_p' in n or '_t' in n else 86,exact=True)
    Image.open(R+'/data/cahaya.png').save(R+'/data/cahaya.webp',quality=88,exact=True)
for k in (sys.argv[1].split(',') if len(sys.argv)>1 else ['aspal','kaki','turap','rumput','daun','kedai','jalan','kecil','tukar']): globals()[k]()
