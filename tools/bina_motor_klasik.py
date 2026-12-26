"""Dua motor jejari: renjer (130 lasak, dua tempat duduk berasingan) dan cub (70 klasik lampu bulat).
Guna: bina_motor_klasik.py <nama> [awalan pratonton]. +Y depan, Z atas. Nod sama dengan kapcai: badan, stereng, roda_d, roda_b."""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from blend import *; reset()
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=sys.argv[1]; RJ=J=='renjer'
CAT=mat('cat',(.090,.205,.165) if RJ else(.075,.085,.095),.42 if RJ else .24,coat=.35 if RJ else 1); PUTIH=mat('cat2',(.45,.02,.02) if RJ else(.80,.80,.76),.35,coat=.4); HITAM=mat('hitam',(.018,.018,.02),.5); GETAH=mat('getah',(.02,.02,.022),.88); KROM=mat('krom',(.82,.83,.85),.12,1); ALUM=mat('alum',(.46,.47,.48),.42,.9); BESI=mat('besi',(.09,.09,.10),.45,.6); KUSYEN=mat('kusyen',(.022,.022,.025),.62)
KUNING=mat('spring',(.72,.52,.03),.35); LAMPU=mat('lampu_depan',(1,.96,.86),.08,0,.6); MERAH=mat('lampu_belakang',(.6,.01,.01),.2,0,.5); AMBAR=mat('isyarat',(.9,.32,.02),.2,0,.25); PLAT=mat('plat',(.9,.9,.9),.4); METER=mat('meter',(.9,.9,.9),.3); CERMIN=mat('cermin',(.7,.75,.8),.03,1)
R=.305 if RJ else .278; L=.043 if RJ else .030; FY=.615 if RJ else .600; RY=-.61 if RJ else -.590
def lengkung(n,y,z,a0,a1,rr,w,m,jatuh=.030,k=17,kuasa=2.4,runcing=0,tebal=.004):
    """peluk tayar: lengkok sekeliling (y,z); jatuh = kedalaman tepi"""
    G=[]
    for i in range(k):
        t=i/(k-1); a=math.radians(a0+(a1-a0)*t); ww=w*(1-runcing*abs(t-.45)/.55); G.append([(u*ww,y+math.cos(a)*(rr-jatuh*abs(u)**kuasa),z+math.sin(a)*(rr-jatuh*abs(u)**kuasa)) for u in [j/5-1 for j in range(11)]])
    return loft(n,G,m,closed=False,cap=False,solid=tebal)
# ---------- roda jejari
def roda(n,y,cakera=False):
    r0=R-(.060 if RJ else .050)
    al=[lathe('tayar',[(r0,-L*.64),(R-.034,-L*.98),(R-.016,-L*.92),(R-.004,-L*.52),(R,0),(R-.004,L*.52),(R-.016,L*.92),(R-.034,L*.98),(r0,L*.64)],GETAH,(0,y,R),seg=48)]
    if RJ: # bunga berketul
        for k in range(40):
            a=2*math.pi*k/40; h=0 if k%2 else 1
            for x in((-.62,0,.62) if h else(-.90,-.32,.32,.90)):
                q=R-.012*abs(x)**2+.0015; al.append(box('bunga',(x*L,y+math.cos(a)*q,R+math.sin(a)*q),(.018,.022,.011),GETAH,0,rot=(a+math.pi/2,0,0)))
    else:
        for k in range(40):
            a=2*math.pi*k/40
            for s in(-1,1): al.append(box('bunga',(s*.011,y+math.cos(a+s*.03)*(R-.0008),R+math.sin(a+s*.03)*(R-.0008)),(.011,.011,.0016),HITAM,0,rot=(a+math.pi/2,0,0)))
    al.append(lathe('rim',[(r0,-L*.64),(r0+.006,-L*.72),(r0+.007,-L*.58),(r0-.010,-L*.34),(r0-.013,0),(r0-.010,L*.34),(r0+.007,L*.58),(r0+.006,L*.72),(r0,L*.64)],KROM if not RJ else ALUM,(0,y,R),seg=48))
    al.append(lathe('hab',[(0,-.058),(.018,-.058),(.022,-.044),(.054,-.042),(.060,-.032),(.060,.028),(.044,.036),(.020,.048),(0,.05)] if not cakera else [(0,-.056),(.018,-.056),(.024,-.044),(.038,-.038),(.030,-.020),(.030,.020),(.038,.038),(.024,.046),(0,.056)],ALUM,(0,y,R),seg=28))
    rh=.054 if not cakera else .036
    for k in range(36):
        a=2*math.pi*k/36; s=1 if k%2 else -1; b=a+(.42 if (k//2)%2 else -.42); al.append(tube('jejari',[(s*.031,y+math.cos(b)*rh,R+math.sin(b)*rh),(s*.004,y+math.cos(a)*(r0-.010),R+math.sin(a)*(r0-.010))],.0014,KROM,4,0,False))
    if cakera:
        al.append(lathe('cakera',[(.066,.050),(.108,.050),(.108,.054),(.066,.054),(.066,.050)],KROM,(0,y,R),seg=40))
        for k in range(5): a=2*math.pi*k/5; al.append(tube('pegang',[(.048,y+math.cos(a)*.034,R+math.sin(a)*.034),(.052,y+math.cos(a+.3)*.072,R+math.sin(a+.3)*.072)],.006,HITAM,6,0))
        for k in range(20): a=2*math.pi*k/20; al.append(lathe('lubang',[(0,.0543),(.0045,.0543)],HITAM,(0,y+math.cos(a)*(.086 if k%2 else .097),R+math.sin(a)*(.086 if k%2 else .097)),seg=8))
    al.append(box('injap',(0,y+r0-.022,R),(.007,.030,.007),HITAM,0))
    return join(al,n,(0,y,R))
roda('roda_d',FY,RJ); roda('roda_b',RY)
# ---------- stereng
A=(0,.372,.86); rake=math.radians(26); hj=Vector((0,FY+.004,R+.012)); F=[]
def tg(t,x=0): return Vector(A).lerp(hj,t)+Vector((x,0,0))
def lampu(y,z,r,m,dalam=.10):
    """lampu bulat: mangkuk, gelang dan kaca"""
    F.extend([lathe('mangkuk',[(0,-dalam),(r*.45,-dalam*.96),(r*.80,-dalam*.70),(r*.98,-dalam*.25),(r,0)],m,(0,y,z),'y',36),lathe('rim lampu',[(r*.99,-.012),(r*1.06,-.004),(r*1.06,.010),(r*.97,.018),(r*.90,.010)],KROM if not RJ else HITAM,(0,y,z),'y',40),lathe('lampu',[(r*.93,.010),(r*.80,.022),(r*.50,.034),(r*.2,.039),(0,.040)],LAMPU,(0,y,z),'y',36)])
if RJ:
    for s in(-1,1): F+=[tube('garpu',[tg(.06,s*.070),tg(.55,s*.070)],.0150,KROM,12,0),tube('garpub',[tg(.60,s*.070),tg(.82,s*.070),tg(1,s*.070)],[.0225,.0220,.0185],HITAM,12,3),box('aksel',(s*.074,FY,R),(.022,.05,.05),ALUM,.008)]
    for s in(-1,1): # but getah berlipat
        F.append(tube('but',[tg(.30+.026*k,s*.070) for k in range(14)],[.0265 if k%2 else .0215 for k in range(14)],HITAM,14,0))
    F+=[box('segitiga',tg(.10),(.195,.055,.03),HITAM,.008,rot=(rake,0,0)),box('segitiga2',tg(.27),(.195,.055,.028),HITAM,.008,rot=(rake,0,0)),tube('gandar',[(-.09,FY,R),(.09,FY,R)],.008,KROM,8,0),box('kaliper',(.066,FY-.085,R+.050),(.032,.05,.075),ALUM,.008,rot=(-.5,0,0)),tube('hos brek',[(.21,.36,1.02),(.17,.45,.90),(.10,.46,.70),(.082,FY-.06,R+.12)],.0036,HITAM,6,6)]
    # sepatbor tinggi berwarna dan pelindung lumpur hitam di belakang tayar
    G=[]
    for i in range(20):
        t=i/19; y=.745-.445*t; z=.722+.072*math.sin(.30+t*1.75)**1.1; w=.088*(.38+.62*min(1,t*2.6)**.7)*(1-.18*max(0,t-.6)/.4); G.append([(u*w,y,z-.030*abs(u)**2.2+.008*(1-abs(u))) for u in [j/6-1 for j in range(13)]])
    F.append(loft('sepatbor',G,CAT,closed=False,cap=False,solid=.005)); F.append(lengkung('mudguard',FY,R,96,176,R+.024,.062,HITAM,.032,runcing=.1))
    for s in(-1,1): F.append(tube('siku',[(s*.078,FY-.02,R+.06),(s*.082,FY-.10,R+.20),(s*.058,FY-.12,R+.29)],.006,HITAM,8,4))
    lampu(.470,.930,.072,HITAM,.11)
    for s in(-1,1): F+=[tube('pagar',[(s*.030,.530,1.018),(s*.098,.515,.985),(s*.108,.505,.930),(s*.098,.515,.872),(s*.030,.530,.842),(0,.533,.840)],.0065,HITAM,8,4),tube('pagar b',[(s*.106,.508,.955),(s*.104,.42,.955),(s*.075,.355,.945)],.0065,HITAM,8,3),tube('pagar c',[(s*.104,.512,.900),(s*.090,.40,.850)],.0065,HITAM,8,2),
        tube('tangkai',[(s*.09,.430,.905),(s*.150,.430,.905)],.007,HITAM,8,0),lathe('signal d',[(0,-.020),(.020,-.014),(.026,0),(.024,.010),(.012,.018),(0,.020)],AMBAR,(s*.168,.432,.905),'y',18)]
    F+=[tube('pagar atas',[(-.030,.530,1.018),(.030,.530,1.018)],.0065,HITAM,8,0),box('dahi',(0,.470,1.030),(.150,.120,.006),HITAM,.002,rot=(-.18,0,0)),tube('palang',[(-.225,.330,1.090),(.225,.330,1.090)],.008,HITAM,10,0)]
    F+=[box('tapak lampu',(0,.395,.925),(.12,.05,.12),HITAM,.012)]
    for s in(-1,1): F.append(tube('palang kaki',[(s*.225,.330,1.090),(s*.262,.303,1.026)],.008,HITAM,10,0))
else:
    # garpu keluli tekan dengan pautan depan, ciri C70
    P=Vector((0,FY-.075,R+.030))
    for s in(-1,1):
        a=Vector((s*.060,.400,.775)); b=P+Vector((s*.062,0,0)); F.append(loft('garpu',[ell(a.lerp(b,t),wx,wy,'z',14,3.2) for t,wx,wy in((0,.022,.046),(.35,.021,.042),(.75,.019,.032),(.96,.018,.026),(1,.014,.018))],CAT))
        F+=[loft('pautan',[ell(b.lerp(Vector((s*.062,FY,R)),t)+Vector((s*.016,0,0)),.009,h,n=12,p=2.4) for t,h in((-.18,.010),(0,.019),(1,.017),(1.18,.008))],ALUM),lathe('bolt',[(0,.012),(.011,.012),(.013,0)],KROM,(s*.080,P.y,P.z),'x',12),lathe('bolt2',[(0,.012),(.012,.012),(.014,0)],KROM,(s*.080,FY,R),'x',12)]
    F+=[loft('mahkota',[ell((0,y,z),w,h,'z',24,3) for y,z,w,h in((.372,.930,.066,.060),(.380,.860,.080,.062),(.395,.790,.086,.058),(.420,.720,.084,.050),(.438,.670,.078,.040))],CAT),tube('gandar',[(-.082,FY,R),(.082,FY,R)],.007,KROM,8,0)]
    F.append(lengkung('mudguard',FY,R,-14,168,R+.024,.058,CAT,.060,21,3.2,.10)); F.append(lengkung('kelepak',FY,R,166,196,R+.020,.050,HITAM,.020,6))
    # kepala: mangkuk lampu bulat bersambung dengan penutup stereng
    F+=[loft('kepala',[ell((0,y,z),w,h,n=30,p=q) for y,w,h,z,q in((.285,.060,.046,1.010,3),(.325,.098,.072,.998,2.6),(.375,.106,.088,.978,2.2),(.430,.098,.092,.966,2.0),(.462,.094,.094,.962,2.0))],CAT)]
    lampu(.468,.962,.088,CAT,.02)
    F+=[loft('sayap',[ell((s*x,y,z),ry,rz,'x',14,2.4) for x,y,z,ry,rz in((.06,.362,1.004,.060,.044),(.12,.350,1.014,.046,.034),(.19,.330,1.021,.030,.026),(.232,.317,1.024,.021,.021))],CAT) for s in(-1,1)]
    for s in(-1,1): F+=[tube('tangkai',[(s*.10,.405,.935),(s*.150,.405,.930)],.008,KROM,8,0),lathe('signal kelopak',[(0,-.030),(.022,-.024),(.033,-.004),(.033,.004)],KROM,(s*.176,.405,.930),'y',22),lathe('signal d',[(.032,.003),(.028,.016),(.016,.026),(0,.029)],AMBAR,(s*.176,.405,.930),'y',22)]
    F+=[tube('kabel1',[(.21,.36,1.02),(.16,.45,.90),(.085,.46,.72),(.080,FY-.08,R+.14)],.0035,HITAM,6,6)]
# meter, bar, tuil, cermin: kedudukan tetap supaya tangan rider kena
F.append(loft('meter badan',[ell((0,.335,1.045),.098,.050,'z',20,3.2),ell((0,.330,1.070),.092,.046,'z',20,3.2)],HITAM if RJ else CAT)); mo=obj('meter',[(-.082,.290,1.0745),(.082,.290,1.0745),(.082,.368,1.0745),(-.082,.368,1.0745)],[(0,1,2,3)],METER,False); uv=mo.data.uv_layers.new(name='UVMap')
for i,l in enumerate(mo.data.loops): v=mo.data.vertices[l.vertex_index].co; uv.data[i].uv=((v.x+.082)/.164,(v.y-.290)/.078)
F.append(mo)
for s in(-1,1):
    F+=[tube('bar',[(s*.06,.350,1.000),(s*.20,.325,1.018),(s*.27,.300,1.024),(s*.335,.262,1.026)],.011,HITAM if RJ else KROM,10,3),tube('grip',[(s*.255,.306,1.024),(s*.275,.297,1.025),(s*.345,.256,1.026)],[.0175,.0165,.0165],GETAH,14,3),lathe('hujung',[(0,.012),(.018,.010),(.020,0),(.018,-.006),(0,-.006)],HITAM,(s*.35,.254,1.026),'x',14),box('suis',(s*.232,.317,1.024),(.045,.040,.042),HITAM,.01,rot=(0,0,-s*.42)),tube('tuil',[(s*.225,.345,1.022),(s*.27,.350,1.020),(s*.335,.312,1.016)],[.006,.0055,.0045],HITAM if RJ else ALUM,8,4)]
    if RJ: c=(s*.285,1.275); tk=[(s*.215,.330,1.035),(s*.222,.335,1.13),(s*.270,.325,1.235)]; cw=ch=.050
    else: c=(s*.300,1.205); tk=[(s*.20,.330,1.035),(s*.225,.330,1.10),(s*.290,.318,1.170)]; cw=ch=.047
    F+=[tube('tiang cermin',tk,.0045,HITAM if RJ else KROM,8,4),loft('cermin',[ell((c[0],.330+q,c[1]),cw*k,ch*k,n=24,p=2) for q,k in((.022,.25),(.018,.7),(.006,1),(-.004,1))],HITAM if RJ else KROM),loft('kaca cermin',[ell((c[0],.3255,c[1]),cw*.93,ch*.93,n=24,p=2),ell((c[0],.3250,c[1]),.001,.001,n=24,p=2)],CERMIN,cap=False)]
join(F,'stereng',A)
# ---------- badan
B=[]
def kusyen(S,jalur=None):
    B.append(loft('kusyen',[ell((0,y,z),w,h,n=26,p=3.1) for y,z,w,h in S],KUSYEN,sub=1))
    if jalur: B.append(loft('jalur kusyen',[ell((0,y,z-h*.62),w+.003,.0045,n=26,p=3.1) for y,z,w,h in S[1:-1]],jalur,cap=False))
def plat(y,z):
    po=obj('plat',[Vector(v) for v in((-.085,y,z+.045),(.085,y,z+.045),(.085,y-.010,z-.045),(-.085,y-.010,z-.045))],[(0,1,2,3)],PLAT,False); uv=po.data.uv_layers.new(name='UVMap')
    for i,l in enumerate(po.data.loops): v=po.data.vertices[l.vertex_index].co; uv.data[i].uv=((v.x+.085)/.17,(v.z-z+.045)/.09)
    B.extend([po,box('dudukan plat',(0,y+.005,z),(.178,.006,.098),HITAM,.002,rot=(-.11,0,0))])
def rak(z,y0,y1,m,kaki):
    for s in(-1,1): B.extend([tube('rak',[(s*.105,y0,z-.03),(s*.135,y0-.09,z),(s*.14,y0-.2,z),(s*.14,y1+.05,z),(s*.10,y1,z),(0,y1-.005,z)],.0085,m,8,4)]+[tube('kaki rak',[(s*.135,a,z-.003),(s*b[0],b[1],b[2])],.007,m,6,0) for a,b in kaki])
    n=6
    for k in range(n): y=y0-.12-(y0-.12-y1-.04)*k/(n-1); B.append(tube('lintang',[(-.138,y,z),(.138,y,z)],.0055,m,6,0))
# enjin mendatar bersama
B.append(loft('kes',[ell((0,y,z),w,h,n=16,p=4) for y,z,w,h in((-.17,.312,.050,.05),(-.14,.312,.076,.082),(-.02,.308,.086,.092),(.07,.308,.080,.080),(.095,.310,.06,.06))],ALUM))
for s in(-1,1): B+=[lathe('penutup',[(0,s*.030),(.050,s*.030),(.062,s*.024),(.071,s*.010),(.079,-s*.03)],ALUM,(s*.082,-.030,.308),seg=28),lathe('lekuk',[(.030,s*.0315),(.035,s*.0325),(.040,s*.0315)],BESI if RJ else ALUM,(s*.082,-.030,.308),seg=28),lathe('penutup2',[(0,s*.016),(.026,s*.016),(.034,s*.006),(.037,-s*.02)],ALUM,(s*.078,.055,.330),seg=20)]
for k in range(10): B.append(box('sirip',(0,.108+k*.0125,.320),(.124,.0045,.120),ALUM,0))
B+=[box('silinder',(0,.165,.320),(.085,.14,.085),BESI,.01),loft('kepala silinder',[ell((0,y,.322),w,h,n=16,p=4) for y,w,h in((.228,.056,.056),(.245,.063,.063),(.285,.061,.059),(.300,.042,.042))],ALUM),box('karburetor',(0,.13,.432),(.05,.08,.06),ALUM,.012),tube('manifold',[(0,.265,.378),(0,.24,.438),(0,.17,.438)],.014,ALUM if not RJ else HITAM,10,4)]
B+=[lathe('tutup kepala',[(0,s*.018),(.030,s*.018),(.042,s*.010),(.046,-s*.012)],PUTIH if RJ else ALUM,(s*.062,.262,.322),seg=26) for s in(-1,1)]
z=.262; B+=[tube('pemijak',[(-.27,-.045,z),(.27,-.045,z)],.010,BESI,8,0)]
for s in(-1,1): B+=[tube('getah pijak',[(s*.155,-.045,z+.001),(s*.275,-.045,z+.001)],.0165,GETAH,10,0),tube('pijak belakang',[(s*.10,-.43,z+.075),(s*.215,-.43,z+.09)],.0125,GETAH,8,0),tube('penahan',[(s*.09,-.20,z+.105),(s*.10,-.36,z+.075),(s*.10,-.45,z+.085)],.009,BESI,8,3)]
B+=[tube('tongkat',[(-.085,-.06,z-.02),(-.17,-.14,z-.095),(-.215,-.17,z-.15)],.008,BESI,8,3),tube('brek kaki',[(.09,-.04,z-.025),(.135,.05,z-.02),(.150,.085,z+.007)],.007,KROM,8,3),box('tapak brek',(.152,.09,z+.013),(.05,.035,.012),GETAH,.004),tube('gear',[(-.10,.0,z-.01),(-.135,.09,z+.007)],.006,KROM,8,2),box('tapak gear',(-.14,.095,z+.01),(.05,.03,.012),GETAH,.004)]
for s in(-1,1): B+=[tube('tongkat tengah',[(s*.075,-.235,.255),(s*.105,-.290,.150)],.009,BESI,8,0)]
B.append(tube('tongkat tengah2',[(-.105,-.290,.150),(.105,-.290,.150)],.009,BESI,8,0))
for s in(-1,1): B.append(tube('lengan',[(s*.078,-.17,.325),(s*.082,RY-.03,R)],.0155 if RJ else .0135,BESI if RJ else CAT,10,0))
def penyerap(a,b,m,r,atas=None):
    for s in(-1,1):
        p,q=Vector((s*a[0],a[1],a[2])),Vector((s*b[0],b[1],b[2])); B.extend([spring(p.lerp(q,.22),p.lerp(q,.92 if not atas else .60),r,.85,m),tube('penyerap',[p,q],.0120,BESI if RJ else KROM,10,0),tube('tiub penyerap',[p.lerp(q,-.04),p.lerp(q,.26)],r-.004,BESI if RJ else CAT,12,0)])
        if atas: B.append(tube('sarung penyerap',[p.lerp(q,.50),p.lerp(q,.97)],r+.004,atas,16,0))
if RJ:
    B+=[tube('kepala rangka',[(0,.372,.90),(0,.405,.75)],.034,HITAM,14,0),tube('tulang',[(0,.375,.83),(0,.27,.70),(0,.14,.605),(0,-.02,.585),(0,-.20,.640)],.036,HITAM,14,4),tube('tulang bawah',[(0,.29,.72),(0,.17,.56),(0,.05,.46),(0,-.10,.40)],.022,HITAM,12,4)]
    # tong tengah hijau: dua sisi dan bumbung
    T=[(.040,.330,.800),(.085,.240,.722),(.112,.130,.676),(.124,-.010,.672),(.124,-.160,.690),(.108,-.310,.702)]; W=[(.040,.325,.665),(.090,.268,.505),(.114,.180,.440),(.122,.030,.432),(.122,-.150,.448),(.106,-.300,.528)]
    B+=helai('tong',T,W,CAT,.022,34,11,.005,lurus=True)+helai('bumbung',[(0,.335,.822),(0,.240,.748),(0,.130,.700),(0,-.010,.694),(0,-.16,.706),(0,-.31,.715)],T,CAT,.0,26,6,.005)
    B+=helai('lurah',[(.124,-.135,.540),(.120,-.240,.560)],[(.124,-.135,.522),(.120,-.240,.542)],mat('tulisan',(.8,.8,.78),.4),.0,8,3,.002,keluar=.022)+helai('lurah2',[(.110,.200,.560),(.124,.060,.525),(.124,-.090,.520)],[(.110,.200,.555),(.124,.060,.520),(.124,-.090,.515)],HITAM,.0,16,3,.002,keluar=.022)
    B+=helai('sayap leher',[(.050,.400,.860),(.082,.352,.842),(.096,.292,.780)],[(.050,.402,.700),(.086,.350,.640),(.100,.285,.600)],CAT,.012,12,7,.005)
    B+=[tube('palang langkah',[(s*.055,.385,.900),(s*.104,.300,.800),(s*.122,.190,.728),(s*.128,.060,.708),(s*.112,-.030,.722)],.0125,HITAM,12,5) for s in(-1,1)]
    B+=helai('tepi bawah',[(.100,.245,.485),(.122,.170,.440),(.128,.010,.430),(.124,-.150,.448)],[(.088,.220,.455),(.108,.150,.408),(.112,.010,.396),(.108,-.130,.410)],HITAM,.008,18,5)
    # kotak penapis udara dan ekor hitam
    B+=helai('sisi',[(.108,-.270,.712),(.120,-.400,.724),(.112,-.560,.742),(.080,-.720,.765)],[(.104,-.250,.500),(.118,-.360,.520),(.108,-.500,.640),(.076,-.700,.722)],HITAM,.012,20,8)
    B.append(loft('ekor',[ell((0,y,z),w,h,n=18,p=3.2) for y,z,w,h in((-.05,.665,.100,.045),(-.25,.690,.106,.040),(-.45,.725,.098,.036),(-.62,.750,.082,.030),(-.80,.765,.060,.022),(-.84,.767,.040,.014))],HITAM))
    kusyen([(.045,.722,.050,.018),(.020,.738,.082,.028),(-.05,.748,.114,.034),(-.16,.750,.134,.036),(-.28,.758,.138,.040),(-.36,.772,.132,.044),(-.41,.780,.110,.036),(-.43,.780,.070,.020)])
    kusyen([(-.452,.812,.070,.016),(-.470,.818,.104,.026),(-.54,.822,.116,.030),(-.62,.824,.112,.030),(-.665,.822,.092,.024),(-.685,.820,.056,.014)])
    rak(.862,-.63,-1.06,HITAM,[(-.76,(.088,-.60,.745)),(-.94,(.058,-.80,.768))])
    for s in(-1,1): B+=[tube('pemegang',[(s*.112,-.430,.745),(s*.142,-.520,.790),(s*.142,-.640,.830),(s*.135,-.72,.860)],.009,HITAM,10,4),tube('tangkai',[(s*.03,-.835,.745),(s*.105,-.845,.745)],.006,HITAM,8,0),loft('signal b',[ell((s*.128,-.845+q,.745),.032*k,.018*k,n=14,p=2) for q,k in((.022,.6),(0,1),(-.020,.92),(-.028,.5))],AMBAR)]
    B.append(loft('lampu belakang',[ell((0,y,z),w,h,n=18,p=3) for y,z,w,h in((-.835,.765,.058,.024),(-.868,.765,.056,.022),(-.880,.765,.040,.014))],MERAH))
    B+=[lengkung('mudguard b',RY,R,52,166,R+.040,.066,HITAM,.034),prisma('ekor plat',[(-.79,.760),(-.86,.755),(-.905,.580),(-.885,.565),(-.80,.68)],-.028,.028,HITAM)]; plat(-.908,.600)
    penyerap((.112,RY+.015,.335),(.112,-.500,.700),KUNING,.027)
    B+=[tube('ekzos',[(.018,.262,.270),(.034,.290,.215),(.066,.22,.170),(.100,.05,.165),(.118,-.12,.200),(.126,-.23,.255)],.0145,BESI,12,6),loft('peredam',[ell((.140,y,z),r*.92,r*1.06,n=20,p=2.5,tilt=.34) for y,z,r in((-.20,.243,.018),(-.25,.262,.038),(-.30,.280,.048),(-.60,.388,.050),(-.68,.417,.044),(-.71,.428,.028))],HITAM),loft('haba',[ell((.187,y,z),.005,h,n=10,p=3,tilt=.34) for y,z,h in((-.29,.276,.012),(-.35,.298,.031),(-.56,.374,.031),(-.62,.395,.012))],ALUM),
        tube('rantai',[(-.090,-.10,.372),(-.090,-.36,.362),(-.090,RY,R+.040)],.006,BESI,6,0),tube('rantai2',[(-.090,-.10,.268),(-.090,-.36,.262),(-.090,RY,R-.040)],.006,BESI,6,0),lathe('sproket',[(.020,-.004),(.042,-.004),(.044,0),(.042,.004),(.020,.004)],ALUM,(-.090,RY,R),seg=30)]
    B+=helai('tutup rantai',[(-.099,-.14,.412),(-.099,-.36,.404),(-.099,-.60,.375)],[(-.099,-.14,.366),(-.099,-.36,.366),(-.099,-.58,.348)],HITAM,0,12,3,.004,sisi=False)
    B.append(loft('plat skid',[ell((0,y,z),w,.006,n=14,p=5) for y,z,w in((.27,.250,.050),(.18,.222,.075),(.02,.205,.080),(-.12,.208,.075))],ALUM))
else:
    def tk(t,u,off=0):
        z=.905+(.285-.905)*t; yc=.340+.030*math.sin(math.pi*min(1,t*1.2))-.30*max(0,t-.60)**1.45; w=.238*(.40+.60*math.sin(min(1,.18+t*1.30)*math.pi/2))*(1-.30*max(0,t-.72)/.28)
        return (u*w,yc+off-.118*abs(u)**2.2+.032*(1-abs(u))**2,z+.02*abs(u)**2)
    B.append(loft('pelindung',[[tk(k/16,j/9-1) for j in range(19)] for k in range(17)],PUTIH,closed=False,cap=False,solid=.007,sub=0))
    B.append(tube('bibir',[tk(k/16,1) for k in range(17)],.0055,HITAM,8,0)); B.append(tube('bibir2',[tk(k/16,-1) for k in range(17)],.0055,HITAM,8,0))
    for s in(-1,1): # lubang angin
        for k in range(5): B.append(loft('lubang angin',[[tk(.33+.030*k+d,s*u,.008) for u in(.42,.52,.62,.72,.80)] for d in(0,.010)],HITAM,closed=False,cap=False,solid=.002))
    B+=[tube('kepala rangka',[(0,.372,.90),(0,.40,.76)],.034,CAT,14,0),loft('terowong',[ell((0,y,z),w,h,n=20,p=2.6,tilt=-.5) for y,z,w,h in((.335,.800,.050,.075),(.27,.695,.052,.070),(.19,.598,.052,.062),(.09,.540,.054,.058),(-.01,.530,.060,.068),(-.08,.555,.072,.085))],CAT)]
    # badan keluli tekan bersambung dengan sepatbor belakang
    B.append(loft('badan',[ell((0,y,z),w,h,n=26,p=2.8) for y,z,w,h in((.015,.600,.052,.070),(-.02,.600,.078,.105),(-.10,.602,.094,.126),(-.22,.606,.100,.126),(-.34,.622,.098,.110),(-.46,.648,.090,.084),(-.58,.672,.080,.058),(-.70,.688,.070,.038),(-.79,.692,.056,.024))],CAT))
    B.append(lengkung('mudguard b',RY,R,62,176,R+.060,.074,CAT,.085,19,3.6)); B.append(lengkung('kelepak',RY,R,174,194,R+.052,.055,HITAM,.020,6))
    for s in(-1,1): B+=[loft('tutup sisi',[ell((s*x,-.150,.575),.118*k,.076*k,'x',40,2.6) for x,k in((.080,1),(.104,1),(.111,.95),(.115,.84),(.117,.5),(.1175,.02))],PUTIH),loft('lencana',[ell((s*.1175,y,.585),.003,h,n=8) for y,h in((-.09,.004),(-.105,.012),(-.195,.012),(-.21,.004))],KROM)]
    kusyen([(.090,.690,.050,.018),(.060,.714,.084,.030),(-.02,.734,.112,.036),(-.14,.742,.128,.038),(-.30,.750,.130,.040),(-.45,.762,.126,.042),(-.60,.772,.114,.040),(-.68,.772,.092,.030),(-.71,.770,.054,.016)],KROM)
    for s in(-1,1): B+=[tube('pemegang',[(s*.128,-.40,.735),(s*.150,-.50,.745),(s*.146,-.66,.775),(s*.09,-.755,.795),(0,-.775,.798)],.0085,KROM,10,5),tube('tangkai',[(s*.03,-.805,.665),(s*.110,-.815,.665)],.008,KROM,8,0),lathe('signal kelopak b',[(0,.030),(.022,.024),(.032,.004),(.032,-.004)],KROM,(s*.135,-.815,.665),'y',22),lathe('signal b',[(.031,-.003),(.027,-.016),(.015,-.026),(0,-.029)],AMBAR,(s*.135,-.815,.665),'y',22)]
    B+=[loft('tapak lampu',[ell((0,y,z),w,h,n=20,p=3) for y,z,w,h in((-.76,.668,.044,.038),(-.815,.662,.052,.044),(-.822,.662,.050,.042))],KROM),loft('lampu belakang',[ell((0,y,z),w,h,n=20,p=3) for y,z,w,h in((-.820,.662,.048,.040),(-.862,.660,.044,.036),(-.876,.660,.030,.024))],MERAH),tube('tiang plat',[(0,-.83,.63),(0,-.868,.59),(0,-.876,.55)],.012,BESI,6,3)]; plat(-.884,.545)
    rak(.830,-.60,-1.05,KROM,[(-.74,(.100,-.64,.690)),(-.92,(.052,-.80,.690))])
    penyerap((.104,RY+.010,.300),(.104,-.470,.640),KROM,.022,KROM)
    B+=[tube('ekzos',[(.018,.262,.270),(.030,.285,.222),(.060,.22,.182),(.098,.05,.172),(.118,-.12,.186),(.125,-.24,.206)],.0130,KROM,12,6),loft('peredam',[ell((.128,y,z),r,r,n=20) for y,z,r in((-.22,.203,.014),(-.28,.213,.030),(-.36,.224,.041),(-.70,.268,.043),(-.80,.281,.036),(-.86,.289,.020),(-.90,.294,.013),(-.93,.298,.012))],KROM),loft('haba',[ell((.168,y,z),.005,h,n=10,p=3) for y,z,h in((-.36,.226,.010),(-.42,.236,.022),(-.62,.262,.022),(-.67,.268,.010))],ALUM)]
    B.append(loft('kotak rantai',[ell((-.096,y,z),.014,h,n=14,p=3.4) for y,z,h in((-.09,.310,.028),(-.12,.310,.054),(-.33,.300,.045),(-.54,.288,.054),(-.63,.282,.050),(-.665,.281,.022))],CAT))
B.append(box('hon',(0,.375,.66),(.08,.02,.08),HITAM,.01))
join(B,'badan')
for o in list(bpy.data.objects): o.name=o.name.split('.')[0]
export(ROOT+'/models/'+J+'.glb')
if len(sys.argv)>2:
    preview(sys.argv[2]+J+'_a.png',(2.5,1.6,1.15),(0,-.12,.55),lens=62,res=(800,600)); preview(sys.argv[2]+J+'_b.png',(-2.9,.35,.85),(0,-.06,.60),lens=60,res=(800,600))
