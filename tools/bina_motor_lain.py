"""Lima motor lain: suku (150 sport), rs (150 sport), lejen (115), ombak (125), elektrik (skuter).
Guna: bina_motor_lain.py <nama> [awalan pratonton]. +Y depan, Z atas. Nod sama dengan kapcai: badan, stereng, roda_d, roda_b."""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from blend import *; reset()
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=sys.argv[1]; SPORT=J in('suku','rs'); EV=J=='elektrik'; KOM=J in('lejen','ombak')
C1=dict(suku=(.01,.07,.42),rs=(.60,.012,.018),lejen=(.02,.16,.30),ombak=(.50,.015,.02),elektrik=(.62,.72,.66))[J]; C2=dict(suku=(.03,.03,.035),rs=(.86,.86,.85),lejen=(.62,.64,.66),ombak=(.05,.05,.055),elektrik=(.86,.86,.84))[J]
CAT=mat('cat',C1,.26,.0,coat=1); PUTIH=mat('cat2',C2,.32,coat=.5); HITAM=mat('hitam',(.018,.018,.02),.5); GETAH=mat('getah',(.02,.02,.022),.85); KROM=mat('krom',(.82,.83,.85),.12,1); ALUM=mat('alum',(.40,.41,.42),.42,.9); BESI=mat('besi',(.09,.09,.10),.45,.6); KUSYEN=mat('kusyen',(.022,.022,.025),.62)
RIM=mat('rim',(.55,.40,.12) if J=='rs' else((.03,.03,.033) if J!='lejen' else(.45,.46,.48)),.35,.7); JALUR=mat('jalur',dict(suku=(.75,.78,.8),rs=(.02,.10,.45),lejen=(.85,.86,.87),ombak=(.82,.83,.84),elektrik=(.05,.30,.28))[J],.35,coat=.4)
LAMPU=mat('lampu_depan',(1,.96,.86),.08,0,.6); MERAH=mat('lampu_belakang',(.6,.01,.01),.2,0,.5); AMBAR=mat('isyarat',(.9,.32,.02),.2,0,.25); PLAT=mat('plat',(.9,.9,.9),.4); METER=mat('meter',(.9,.9,.9),.3); CERMIN=mat('cermin',(.7,.75,.8),.03,1)
RD=.215 if EV else .285; RB=.215 if EV else(.298 if SPORT else .285); FY=.585 if EV else .605; RY=-.62 if EV else(-.645 if SPORT else -.61); LD=.050 if EV else(.040 if SPORT else .034); LB=.052 if EV else(.056 if SPORT else .038)
# ---------- alat
def garis(P,n,lurus=False):
    """sampel garis P (x,y,z) kepada n titik ikut panjang"""
    P=[Vector(p) for p in P]
    if not lurus and len(P)>2:
        Q=[]
        for i in range(len(P)-1):
            a=P[max(i-1,0)];b=P[i];c=P[i+1];d=P[min(i+2,len(P)-1)]
            for k in range(8): t=k/8; Q.append(b.lerp(c,t).lerp(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3),.75))
        P=Q+[P[-1]]
    s=[0]
    for i in range(1,len(P)): s.append(s[-1]+(P[i]-P[i-1]).length)
    o=[];k=0
    for i in range(n):
        q=s[-1]*i/(n-1)
        while k<len(P)-2 and s[k+1]<q: k+=1
        o.append(P[k].lerp(P[k+1],0 if s[k+1]==s[k] else (q-s[k])/(s[k+1]-s[k])))
    return o
def helai(n,A,B,m,bengkak=.012,nu=22,nv=7,tebal=.004,lurus=False,sisi=True,keluar=0):
    """panel badan antara garis atas A dan garis bawah B; bengkak = lengkung ke luar pada x"""
    a=garis(A,nu,lurus);b=garis(B,nu,lurus);R=[]
    if n.startswith('grafik'): # hujung runcing
        for i in range(nu): t=i/(nu-1); g=min(1,t*3.2+.04)*min(1,(1-t)*2.2+.04); c=(a[i]+b[i])/2; a[i]=c.lerp(a[i],g); b[i]=c.lerp(b[i],g)
    for i in range(nu): R.append([a[i].lerp(b[i],j/(nv-1))+Vector((bengkak*math.sin(math.pi*j/(nv-1))+keluar,0,0)) for j in range(nv)])
    o=loft(n,R,m,closed=False,cap=False,solid=tebal)
    if not sisi: return [o]
    return [o,mirror(o)]
def dua(f): return [f(-1),f(1)]
def prisma(n,pts,x0,x1,m,bevel=.004):
    """kepingan rata bentuk bebas (y,z) antara x0..x1"""
    k=len(pts); V=[(x0,y,z) for y,z in pts]+[(x1,y,z) for y,z in pts]; return obj(n,V,[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,smooth=False,bevel=bevel)
# ---------- roda rim aloi
def roda(n,y,R,L,disk,belakang=False):
    r0=R-(.075 if EV else .058)
    al=[lathe('tayar',[(r0,-L*.62),(R-.040,-L*.97),(R-.022,-L),(R-.007,-L*.62),(R,-L*.18),(R,L*.18),(R-.007,L*.62),(R-.022,L),(R-.040,L*.97),(r0,L*.62)],GETAH,(0,y,R),seg=48)]
    for k in range(30):
        a=2*math.pi*k/30
        for s in(-1,1): al.append(box('bunga',(s*L*.30,y+math.cos(a+s*.05)*(R-.0045),R+math.sin(a+s*.05)*(R-.0045)),(L*.42,.006,.002),HITAM,0,rot=(a+math.pi/2,0,s*.5)))
    al.append(lathe('rim',[(r0,-L*.66),(r0+.006,-L*.72),(r0+.004,-L*.58),(r0-.016,-L*.42),(r0-.020,0),(r0-.016,L*.42),(r0+.004,L*.58),(r0+.006,L*.72),(r0,L*.66)],RIM,(0,y,R),seg=48))
    al.append(lathe('hab',[(0,-.058),(.018,-.058),(.022,-.045),(.040,-.036),(.044,-.02),(.044,.02),(.040,.036),(.022,.045),(.018,.058),(0,.058)],RIM,(0,y,R),seg=24))
    if EV and belakang: al.append(lathe('motor hab',[(0,-.062),(.095,-.060),(.108,-.046),(.110,.046),(.095,.060),(0,.062)],ALUM,(0,y,R),seg=40))
    def jari(a0,a1,w0,w1,t0=.013,t1=.010,ra=.036,rb=None):
        rb=rb or r0-.012; g=[]
        for k in range(6):
            t=k/5; a=a0+(a1-a0)*t; r=ra+(rb-ra)*t; w=w0+(w1-w0)*t; tt=t0+(t1-t0)*t; c=Vector((0,y+math.cos(a)*r,R+math.sin(a)*r)); u=Vector((0,-math.sin(a),math.cos(a))); g.append([c+u*w+Vector((tt*.6,0,0)),c+Vector((tt,0,0)),c-u*w+Vector((tt*.6,0,0)),c-u*w-Vector((tt*.6,0,0)),c-Vector((tt,0,0)),c+u*w-Vector((tt*.6,0,0))])
        return loft('jari',g,RIM)
    N=dict(suku=5,rs=6,lejen=5,ombak=6,elektrik=5)[J]
    for k in range(N):
        a=2*math.pi*k/N+.3
        if J=='suku': al+=[jari(a-.10,a-.24,.009,.007),jari(a+.10,a+.24,.009,.007)]
        elif J=='rs': al+=[jari(a,a+.02,.013,.009,rb=r0*.60),jari(a+.01,a-.21,.008,.006,ra=r0*.52),jari(a+.01,a+.23,.008,.006,ra=r0*.52)]
        elif J=='lejen': al.append(jari(a-.25,a+.12,.017,.011))
        elif J=='ombak': al+=[jari(a,a+.30,.011,.008)]
        else: al+=[jari(a,a,.020,.012)]
    if disk:
        q=-1 if belakang else 1; rr=.092 if EV else(.118 if not belakang else .098)
        al.append(lathe('cakera',[(rr*.62,q*.052),(rr,q*.052),(rr,q*.056),(rr*.62,q*.056),(rr*.62,q*.052)],KROM,(0,y,R),seg=40))
        for k in range(5): a=2*math.pi*k/5; al.append(tube('pegang',[(q*.052,y+math.cos(a)*.035,R+math.sin(a)*.035),(q*.054,y+math.cos(a+.3)*rr*.68,R+math.sin(a+.3)*rr*.68)],.006,HITAM,6,0))
        for k in range(20): a=2*math.pi*k/20; al.append(lathe('lubang',[(0,q*.0563),(.0045,q*.0563)],HITAM,(0,y+math.cos(a)*rr*(.80 if k%2 else .90),R+math.sin(a)*rr*(.80 if k%2 else .90)),seg=8))
    else: al.append(lathe('dram',[(0,-.062),(.050,-.060),(.066,-.050),(.068,-.020),(.044,-.01)],ALUM,(0,y,R),seg=28))
    return join(al,n,(0,y,R))
roda('roda_d',FY,RD,LD,True); roda('roda_b',RY,RB,LB,SPORT or EV,True)
# ---------- stereng
A=(0,.372,.86); rake=math.radians(26); d=Vector((0,math.sin(rake),-math.cos(rake)))
def ax(t,x=0,f=0): return Vector(A)+d*t+Vector((x,f*math.cos(rake),f*math.sin(rake)))
F=[]; gx=.066 if not SPORT else .072
hj=Vector((0,FY+(.004),RD+.012)); arah=(hj-Vector(A)).normalized()
def tg(t,x): return Vector(A).lerp(hj,t)+Vector((x,0,0))
for s in(-1,1): F+=[tube('garpu',[tg(.10,s*gx),tg(.70,s*gx)],.0150 if not SPORT else .0165,KROM,12,0),tube('garpub',[tg(.62,s*gx),tg(.82,s*gx),tg(1.0,s*gx)],[.0235,.0225,.0185],HITAM if J!='rs' else RIM,12,3),box('aksel',(s*(gx+.004),FY,RD),(.022,.05,.05),ALUM,.008)]
F+=[box('segitiga',tg(.13,0),(.19,.055,.03),HITAM,.008,rot=(rake,0,0)),tube('gandar',[(-.09,FY,RD),(.09,FY,RD)],.008,KROM,8,0)]
F+=[box('kaliper',(.066,FY-.085,RD+.052) if not EV else(.066,FY-.07,RD+.04),(.032,.05,.075),RIM if J=='rs' else BESI,.008,rot=(-.5,0,0)),tube('hos brek',[(.21,.36,1.02),(.14,.46,.92),(.085,.47,.70),(.08,FY-.06,RD+.12)],.0036,HITAM,6,6)]
# mudguard depan: tajam untuk sport, bulat untuk harian
rg=[]; n0=17; mula,akhir=(-8,150) if SPORT else((2,150) if EV else(-14,148))
for k in range(n0):
    t=k/(n0-1); a=math.radians(mula+(akhir-mula)*t); R=RD+(.030 if not EV else .034); w=(LD+.030)*(.42+.58*math.sin(min(1,.10+t*1.5)*math.pi/2))*(1-(.45 if SPORT else .25)*max(0,t-.6)/.4)
    r=[]
    for j in range(11):
        u=(j-5)/5; q=R+(.010*(1-abs(u)) if SPORT else 0)-.040*abs(u)**(1.7 if SPORT else 2.6); r.append((u*w,FY+math.cos(a)*q,RD+math.sin(a)*q))
    rg.append(r)
F.append(loft('mudguard',rg,CAT if J!='rs' else PUTIH,closed=False,cap=False,solid=.004))
for s in(-1,1): F.append(tube('siku',[(s*(gx+.006),FY-.005,RD+.05),(s*(gx+.012),FY-.01,RD+.15),(s*(LD+.026),FY-.005,RD+RD*.86)],[.007,.006,.005],HITAM,8,4))
# kepala: setiap satu lain
if J=='suku':
    F.append(loft('kepala',[ell((0,y,z),w,h,n=24,p=pp,tilt=-.22) for y,w,h,z,pp in((.285,.060,.040,1.010,3),(.330,.120,.060,1.000,2.6),(.395,.142,.066,.985,2.0),(.455,.126,.058,.965,1.7),(.510,.090,.040,.943,1.5),(.553,.036,.018,.925,1.4))],CAT))
    F.append(loft('dagu',[ell((0,y,z),w,h,n=24,p=2.2) for y,w,h,z in((.37,.100,.050,.915),(.44,.094,.046,.905),(.490,.062,.036,.900),(.515,.030,.020,.900))],HITAM))
    F+=helai('mata',[(.018,.545,.922),(.060,.522,.930),(.108,.462,.945),(.130,.405,.957)],[(.018,.532,.898),(.052,.510,.893),(.092,.462,.905),(.128,.402,.945)],LAMPU,.012,20,8,.030,keluar=.007)
    F+=helai('drl',[(.030,.560,.944),(.085,.512,.956),(.138,.420,.974)],[(.030,.558,.938),(.087,.510,.949),(.140,.418,.968)],LAMPU,.002,14,3,.003)
elif J=='rs':
    F.append(loft('kepala',[ell((0,y,z),w,h,n=24,p=pp) for y,w,h,z,pp in((.285,.065,.044,1.008,3),(.330,.128,.064,1.000,3),(.395,.150,.072,.985,2.4),(.450,.146,.066,.972,2.0),(.500,.120,.048,.965,1.7),(.532,.078,.026,.965,1.5))],CAT))
    F.append(loft('dagu',[ell((0,y,z),w,h,n=24,p=2.6) for y,w,h,z in((.36,.118,.060,.905),(.44,.110,.058,.895),(.490,.078,.044,.890),(.518,.036,.026,.885))],HITAM))
    F+=helai('mata',[(.012,.548,.915),(.070,.524,.930),(.125,.462,.946),(.146,.420,.950)],[(.012,.545,.880),(.066,.518,.868),(.112,.462,.876),(.144,.418,.915)],LAMPU,.012,20,8,.030,keluar=.006)
    F.append(prisma('sekat',[(.50,.86),(.558,.875),(.560,.93),(.50,.95)],-.010,.010,HITAM))
    F+=helai('visor',[(0,.385,1.120),(.050,.372,1.112),(.085,.350,1.085)],[(0,.462,1.035),(.075,.430,1.040),(.115,.370,1.040)],HITAM,0,12,6,.003)
elif KOM:
    p=2.4 if J=='ombak' else 3.0
    F.append(loft('kepala',[ell((0,y,z),w,h,n=24,p=p) for y,w,h,z in((.290,.058,.044,.995),(.335,.112,.074,.988),(.390,.140,.088,.978),(.440,.138,.086,.965),(.480,.118,.072,.955),(.500,.104,.062,.950))],CAT))
    if J=='ombak':
        F+=helai('mata',[(0,.560,.990),(.050,.545,.992),(.098,.500,.992),(.122,.455,.990)],[(0,.538,.892),(.030,.530,.892),(.070,.498,.905),(.112,.452,.935)],LAMPU,.010,16,8,.030)
        F.append(loft('dahi',[ell((0,y,z),w,h,n=20,p=2) for y,w,h,z in((.40,.120,.030,1.030),(.48,.100,.022,1.016),(.545,.050,.012,1.000),(.565,.012,.005,.995))],CAT))
    else:
        F.append(loft('rim lampu',[ell((0,y,.950),w,h,n=24,p=2.5) for y,w,h in((.495,.108,.066),(.510,.106,.064),(.510,.094,.053),(.500,.088,.05))],KROM,cap=False))
        F.append(loft('lampu',[ell((0,.500+.030*math.cos(t),.950),.095*math.sin(t)+.0005,.054*math.sin(t)+.0005,n=24,p=2.5) for t in(1.57,1.2,.8,.4,.02)],LAMPU))
        for s in(-1,1): F.append(loft('signal d',[ell((s*(.126+.012*k),.462-.026*k,.952),.012,.034-.006*k,n=12,p=2.4) for k in range(4)],AMBAR))
else:
    F.append(loft('kepala',[ell((0,y,z),w,h,n=24,p=2.6) for y,w,h,z in((.285,.050,.032,1.018),(.320,.100,.044,1.015),(.375,.112,.044,1.010),(.425,.085,.034,1.004),(.450,.040,.016,1.0))],CAT))
def sayap(s): return loft('sayap',[ell((s*x,y,z),ry,rz,'x',14,2.4) for x,y,z,ry,rz in((.08,.368,1.0,.066,.042),(.15,.348,1.014,.044,.032),(.21,.325,1.022,.027,.024),(.235,.315,1.024,.021,.021))],CAT if not SPORT else HITAM)
F+=[sayap(1),sayap(-1),loft('meter badan',[ell((0,.335,1.045),.098,.050,'z',20,3.2),ell((0,.330,1.070),.092,.046,'z',20,3.2)],HITAM)]
mo=obj('meter',[(-.082,.290,1.0745),(.082,.290,1.0745),(.082,.368,1.0745),(-.082,.368,1.0745)],[(0,1,2,3)],METER,False); uv=mo.data.uv_layers.new(name='UVMap')
for i,l in enumerate(mo.data.loops): v=mo.data.vertices[l.vertex_index].co; uv.data[i].uv=((v.x+.082)/.164,(v.y-.290)/.078)
F.append(mo)
for s in(-1,1):
    F+=[tube('bar',[(s*.20,.325,1.018),(s*.27,.300,1.024),(s*.335,.262,1.026)],.011,KROM if not SPORT else HITAM,10,3),tube('grip',[(s*.255,.306,1.024),(s*.275,.297,1.025),(s*.345,.256,1.026)],[.0175,.0165,.0165],GETAH,14,3),lathe('hujung',[(0,.014),(.017,.012),(.020,0),(.018,-.006),(0,-.006)],RIM if SPORT else HITAM,(s*.35,.254,1.026),'x',14),box('suis',(s*.232,.317,1.024),(.045,.040,.042),HITAM,.01,rot=(0,0,-s*.42)),
        tube('tuil',[(s*.225,.345,1.022),(s*.27,.350,1.020),(s*.335,.312,1.016)],[.006,.0055,.0045],HITAM if SPORT else ALUM,8,4),tube('tiang cermin',[(s*.20,.330,1.035),(s*.225,.330,1.10),(s*.285,.318,1.165)],.0045,HITAM,8,4)]
    cw,ch,cp=(.056,.030,2.0) if SPORT else((.044,.044,2) if EV else(.054,.036,2.8))
    F+=[loft('cermin',[ell((s*.300,.330+q,1.195),cw*k,ch*k,n=20,p=cp) for q,k in((.022,.25),(.018,.7),(.006,1),(-.004,1))],HITAM),loft('kaca cermin',[ell((s*.300,.3255,1.195),cw*.93,ch*.90,n=20,p=cp),ell((s*.300,.3250,1.195),.001,.001,n=20,p=cp)],CERMIN,cap=False)]
if not EV: F.append(box('takung brek',(.17,.345,1.050),(.045,.040,.030),HITAM,.008))
join(F,'stereng',A)
# ---------- badan
B=[]
def tempat_duduk(R,p=3.0,jalur=None):
    B.append(loft('kusyen',[ell((0,y,z),w,h,n=24,p=p) for y,z,w,h in R],KUSYEN,sub=1))
    if jalur: B.append(loft('jalur kusyen',[ell((0,y,z-h*.55),w*1.0+.002,.0032,n=24,p=p) for y,z,w,h in R[1:-1]],jalur,cap=False))
def plat(y,z,c=-.12):
    q=[(-.085,y,z+.045),(.085,y,z+.045),(.085,y-.010,z-.045),(-.085,y-.010,z-.045)]; po=obj('plat',[Vector(v) for v in q],[(0,1,2,3)],PLAT,False); uv=po.data.uv_layers.new(name='UVMap')
    for i,l in enumerate(po.data.loops): v=po.data.vertices[l.vertex_index].co; uv.data[i].uv=((v.x+.085)/.17,(v.z-z+.045)/.09)
    B.extend([po,box('dudukan plat',(0,y+.005,z),(.178,.006,.098),HITAM,.002,rot=(-.11,0,0))])
def rak(z,y0=-.60,y1=-1.05,kaki=()):
    for s in(-1,1):
        B.append(tube('rak',[(s*.10,y0,z-.03),(s*.135,y0-.10,z),(s*.14,y0-.2,z),(s*.14,y1+.05,z),(s*.10,y1,z),(0,y1-.005,z)],.0075,BESI,8,4))
        for a,b in kaki: B.append(tube('kaki rak',[(s*.13,a[0],z-.003),(s*b[0],b[1],b[2])],.0065,BESI,6,0))
    for k in range(4): B.append(tube('lintang',[(-.14,-.74-k*.085,z),(.14,-.74-k*.085,z)],.005,BESI,6,0))
def isyarat_b(y,z,x0=.03):
    for s in(-1,1): B.extend([tube('tangkai',[(s*x0,y,z),(s*.105,y-.01,z)],.006,HITAM,8,0),loft('signal b',[ell((s*.125,y+q,z),.030*k,.018*k,n=12,p=2) for q,k in((.022,.6),(0,1),(-.020,.92),(-.028,.5))],AMBAR)])
def pijak(z=.255):
    B.append(tube('pemijak',[(-.27,-.045,z),(.27,-.045,z)],.010,BESI,8,0))
    for s in(-1,1): B.extend([tube('getah pijak',[(s*.155,-.045,z+.001),(s*.275,-.045,z+.001)],.0165,GETAH,10,0),tube('pijak belakang',[(s*.10,-.43,z+.08),(s*.215,-.43,z+.095)],.0125,GETAH,8,0),tube('penahan',[(s*.09,-.20,z+.105),(s*.10,-.36,z+.08),(s*.10,-.45,z+.085)],.009,BESI,8,3)])
    B.extend([tube('tongkat',[(-.085,-.06,z-.02),(-.17,-.14,z-.095),(-.215,-.17,z-.15)],.008,BESI,8,3),tube('brek kaki',[(.09,-.04,z-.025),(.135,.05,z-.02),(.150,.085,z+.007)],.007,KROM,8,3),box('tapak brek',(.152,.09,z+.013),(.05,.035,.012),GETAH,.004),tube('gear',[(-.10,.0,z-.01),(-.135,.09,z+.007)],.006,KROM,8,2),box('tapak gear',(-.14,.095,z+.01),(.05,.03,.012),GETAH,.004)])
def spring(p0,p1,r,k0,m):
    a,b=Vector(p0),Vector(p1); t=(b-a).normalized(); u=t.orthogonal().normalized(); w=t.cross(u)
    return tube('spring',[a.lerp(b,k/72)+(u*math.cos(k*k0)+w*math.sin(k*k0))*r for k in range(73)],.0045,m,6,0)
if SPORT:
    # terowong dan kerangka
    B.append(tube('kepala rangka',[(0,.372,.88),(0,.40,.76)],.034,HITAM,14,0))
    B.append(loft('terowong',[ell((0,y,z),w,h,n=20,p=2.5,tilt=-.45) for y,z,w,h in((.350,.815,.058,.075),(.28,.760,.070,.085),(.19,.695,.078,.085),(.10,.655,.082,.080),(.01,.650,.086,.078),(-.08,.675,.088,.075))],HITAM))
    B+=helai('penutup tangki',[(0,.345,.888),(0,.25,.835),(0,.14,.768),(0,.02,.735)],[(.085,.330,.830),(.100,.24,.760),(.105,.13,.690),(.105,.0,.668)],CAT if J=='suku' else PUTIH,.016,16,8,.004)
    # kaul sisi
    if J=='suku':
        B+=helai('kaul',[(0,.452,.880),(.070,.436,.880),(.135,.380,.868),(.168,.285,.775),(.166,.170,.655),(.150,.040,.565)],[(0,.500,.700),(.055,.486,.680),(.120,.440,.610),(.178,.350,.480),(.186,.240,.395),(.160,.110,.430)],CAT,.016,30,9)
        B+=helai('kaul bawah',[(.120,.425,.600),(.174,.345,.480),(.184,.235,.400),(.166,.080,.400)],[(.120,.385,.490),(.160,.320,.400),(.165,.200,.300),(.150,.030,.290)],HITAM,.010,18,6)
        B+=helai('grafik',[(.130,.405,.800),(.176,.300,.660),(.183,.190,.545)],[(.140,.395,.735),(.186,.290,.560),(.183,.180,.520)],JALUR,.009,16,4,.002,keluar=.011)
        B+=helai('grafik2',[(.166,.352,.655),(.196,.300,.560),(.186,.16,.485)],[(.166,.350,.638),(.197,.296,.545),(.186,.15,.478)],HITAM,.005,14,3,.002,keluar=.010)
    else:
        B+=helai('kaul',[(0,.460,.876),(.085,.440,.878),(.155,.372,.862),(.180,.265,.760),(.172,.150,.670),(.150,.040,.600)],[(0,.500,.720),(.070,.482,.690),(.150,.420,.590),(.196,.320,.480),(.194,.210,.440),(.160,.090,.480)],CAT,.018,30,9)
        B+=helai('kaul bawah',[(.148,.415,.585),(.190,.318,.475),(.188,.205,.435),(.160,.050,.460)],[(.110,.370,.420),(.150,.290,.300),(.150,.160,.225),(.130,-.020,.245)],PUTIH,.014,20,7)
        B+=helai('grafik',[(.176,.330,.760),(.194,.240,.660),(.182,.130,.600)],[(.186,.318,.680),(.203,.232,.590),(.184,.110,.560)],PUTIH,.008,16,4,.002,keluar=.010)
        B+=helai('grafik2',[(.180,.322,.668),(.204,.236,.578),(.186,.115,.548)],[(.182,.318,.645),(.205,.232,.560),(.186,.110,.535)],JALUR,.006,14,3,.002,keluar=.011)
        B+=helai('sirip angin',[(.140,.440,.745),(.215,.395,.735),(.232,.350,.735)],[(.140,.380,.725),(.205,.355,.722),(.232,.335,.732)],HITAM,0,10,4,.005)
    B.append(box('radiator',(0,.335,.520),(.20,.035,.20),BESI,.006,rot=(.38,0,0)))
    for k in range(9): B.append(box('sirip rad',(0,.358-.0085*k,.594-k*.0205),(.185,.004,.006),HITAM,0,rot=(.38,0,0)))
    # enjin sejukan air
    B+=[loft('kes',[ell((0,y,z),w,h,n=18,p=4) for y,z,w,h in((-.200,.330,.050,.06),(-.165,.325,.088,.095),(-.02,.310,.100,.105),(.085,.315,.095,.095),(.125,.330,.070,.07))],ALUM),loft('silinder',[ell((0,.100+.55*t,.375+.42*t),.066-.0*t,.068,n=16,p=4,tilt=.9) for t in(0,.08,.16,.24)],BESI),loft('kepala silinder',[ell((0,.100+.55*t,.375+.42*t),.075,.073,n=16,p=4,tilt=.9) for t in(.24,.28,.36,.40)],ALUM)]
    for s in(-1,1): B+=[lathe('penutup',[(0,s*.034),(.055,s*.034),(.070,s*.026),(.080,s*.008),(.088,-s*.03)],HITAM if s>0 else ALUM,(s*.100,-.045,.318),seg=30),lathe('cincin',[(.056,s*.036),(.061,s*.036)],RIM,(s*.100,-.045,.318),seg=30),lathe('penutup2',[(0,s*.018),(.030,s*.018),(.040,s*.006),(.044,-s*.02)],ALUM,(s*.090,.075,.330),seg=22)]
    B+=[tube('hos rad',[(.06,.33,.44),(.10,.26,.42),(.07,.20,.46)],.012,GETAH,10,5),tube('hos rad2',[(-.06,.34,.60),(-.095,.27,.58),(-.05,.22,.52)],.012,GETAH,10,5)]
    # ekor
    if J=='suku':
        B+=helai('ekor',[(.085,.030,.705),(.125,-.10,.715),(.130,-.26,.735),(.118,-.46,.795),(.075,-.72,.880),(.026,-.875,.915)],[(.110,.030,.560),(.142,-.10,.575),(.140,-.24,.612),(.118,-.42,.700),(.070,-.66,.810),(.026,-.860,.882)],CAT,.012,30,8)
        B+=helai('sisi',[(.112,.035,.585),(.140,-.10,.590),(.132,-.26,.640),(.105,-.42,.700)],[(.095,.020,.430),(.110,-.10,.440),(.105,-.22,.520),(.095,-.38,.650)],HITAM,.008,18,6)
        B+=helai('grafik ekor',[(.150,-.10,.672),(.147,-.28,.702),(.118,-.52,.792)],[(.153,-.12,.630),(.148,-.30,.672),(.117,-.52,.776)],JALUR,.004,16,3,.002,keluar=.003)
        S=[(.055,.720,.045,.020),(.020,.745,.082,.032),(-.06,.762,.110,.034),(-.18,.768,.130,.035),(-.30,.778,.130,.036),(-.36,.800,.122,.045),(-.42,.838,.108,.046),(-.55,.866,.100,.038),(-.68,.890,.080,.030),(-.74,.898,.050,.018)]
        B.append(loft('ekor bawah',[ell((0,y,z),w,h,n=16,p=3) for y,z,w,h in((-.20,.66,.100,.05),(-.45,.735,.085,.04),(-.70,.825,.050,.03),(-.865,.893,.022,.014))],HITAM)); B.append(loft('lampu belakang',[ell((0,y,z),w,h,n=16,p=2) for y,z,w,h in((-.80,.878,.040,.018),(-.865,.898,.038,.017),(-.892,.903,.022,.010))],MERAH)); tz=.90
    else:
        B+=helai('ekor',[(.090,.030,.700),(.132,-.10,.715),(.138,-.28,.740),(.130,-.48,.800),(.100,-.70,.868),(.060,-.850,.900)],[(.112,.030,.575),(.146,-.10,.590),(.148,-.28,.625),(.134,-.46,.700),(.100,-.66,.790),(.060,-.835,.848)],CAT,.012,30,8)
        B+=helai('sisi',[(.114,.035,.600),(.144,-.10,.605),(.140,-.28,.650),(.120,-.44,.705)],[(.098,.020,.450),(.115,-.10,.455),(.112,-.24,.520),(.100,-.40,.645)],HITAM,.008,18,6)
        B+=helai('grafik ekor',[(.156,-.06,.690),(.160,-.28,.722),(.140,-.50,.795)],[(.158,-.06,.640),(.160,-.30,.676),(.139,-.52,.764)],PUTIH,.003,16,3,.002,keluar=.003)
        B+=helai('grafik ekor2',[(.158,-.06,.632),(.160,-.30,.668),(.139,-.52,.757)],[(.157,-.06,.615),(.158,-.31,.655),(.138,-.52,.748)],JALUR,.002,16,3,.002,keluar=.003)
        S=[(.055,.720,.045,.020),(.020,.745,.086,.032),(-.06,.762,.115,.034),(-.18,.770,.134,.035),(-.32,.780,.134,.036),(-.39,.800,.128,.044),(-.46,.832,.116,.044),(-.58,.856,.108,.038),(-.70,.874,.090,.030),(-.76,.880,.056,.018)]
        B.append(loft('ekor bawah',[ell((0,y,z),w,h,n=16,p=3) for y,z,w,h in((-.20,.66,.105,.05),(-.45,.735,.100,.04),(-.70,.815,.075,.035),(-.835,.868,.050,.022))],HITAM)); B+=helai('lampu belakang',[(0,-.885,.905),(.035,-.880,.903),(.062,-.845,.895)],[(0,-.872,.868),(.030,-.866,.866),(.060,-.835,.858)],MERAH,.002,10,4,.02); tz=.895
    tempat_duduk(S,2.8,JALUR if J=='rs' else None)
    # lengan ayun, monoshock, rantai
    for s in(-1,1): B.append(loft('lengan',[ell((s*x,y,z),.016,h,n=12,p=4) for y,x,z,h in((-.16,.070,.360,.030),(-.30,.082,.352,.034),(-.50,.088,.325,.028),(-.66,.088,.300,.024),(-.69,.088,.298,.012))],HITAM if J=='suku' else ALUM))
    B+=[spring((0,-.245,.42),(0,-.150,.60),.030,.62,mat('spring',(.60,.05,.03) if J=='rs' else(.75,.65,.05),.35)),tube('penyerap',[(0,-.26,.38),(0,-.14,.63)],.016,BESI,10,0),box('jambatan',(0,-.27,.375),(.15,.07,.05),HITAM,.01)]
    B+=[tube('rantai',[(-.092,-.12,.385),(-.092,-.40,.375),(-.092,RY,RB+.042)],.006,BESI,6,0),tube('rantai2',[(-.092,-.12,.305),(-.092,-.40,.280),(-.092,RY,RB-.042)],.006,BESI,6,0),lathe('sproket',[(.020,-.004),(.044,-.004),(.046,0),(.044,.004),(.020,.004)],RIM,(-.092,RY,RB),seg=30),helai('tutup rantai',[(-.100,-.20,.420),(-.100,-.42,.412),(-.100,-.62,.372)],[(-.100,-.20,.388),(-.100,-.42,.385),(-.100,-.60,.352)],HITAM,0,10,3,.004,sisi=False)[0]]
    B.append(box('kaliper b',(-.066,RY+.082,RB+.045),(.03,.045,.06),RIM,.008)) 
    if J=='suku': EX=[(.02,.28,.40),(.045,.315,.30),(.075,.25,.205),(.10,.08,.180),(.118,-.10,.215),(.130,-.22,.262)]; PR=[(-.20,.258,.018),(-.24,.272,.036),(-.28,.285,.046),(-.50,.360,.052),(-.57,.384,.044),(-.60,.394,.026)]
    else: EX=[(.02,.28,.40),(.045,.315,.30),(.072,.25,.190),(.10,.08,.165),(.120,-.12,.200),(.132,-.26,.242)]; PR=[(-.24,.238,.018),(-.29,.252,.038),(-.34,.268,.047),(-.68,.372,.051),(-.75,.394,.042),(-.77,.400,.026)]
    B+=[tube('ekzos',EX,.0165,ALUM,12,6),loft('peredam',[ell((.140,y,z),r*.88,r*1.05,n=20,p=2.6,tilt=.30) for y,z,r in PR],HITAM),loft('hujung ekzos',[ell((.140,PR[-1][0]+.012-q,PR[-1][1]-.004+q*.31),r,r,n=16,tilt=.3) for q,r in((0,.024),(.03,.024),(.03,.019),(0,.017))],KROM,cap=False)]
    y0,y1=PR[2][0]-.03,PR[-3][0]+.03; f=lambda y:PR[2][1]+(PR[-3][1]-PR[2][1])*(y-PR[2][0])/(PR[-3][0]-PR[2][0]); B.append(loft('haba',[ell((.186,y,f(y)),.005,h,n=10,p=3,tilt=.3) for y,h in((y0,.014),(y0-.05,.030),(y1+.04,.030),(y1,.012))],ALUM))
    pijak(.275)
    # peluk tayar belakang dan ekor plat
    B+=[prisma('ekor plat',[(-.70,.800),(-.80,.845),(-.925,.590),(-.905,.565),(-.79,.70)],-.030,.030,HITAM,.006)]; plat(-.930,.600); isyarat_b(-.86,.735)
    rg=[]
    for k in range(9):
        a=math.radians(60+k*13); R=RB+.026; rg.append([((j-4)/4*.062,RY+math.cos(a)*(R-.030*abs((j-4)/4)**2.4),RB+math.sin(a)*(R-.030*abs((j-4)/4)**2.4)) for j in range(9)])
    B.append(loft('peluk',rg,HITAM,closed=False,cap=False,solid=.004)); rak(tz+.018,-.56,-1.06,[((-.72,),(.080,-.62,.800)),((-.92,),(.050,-.80,.850))])
elif KOM:
    O=J=='ombak'
    def shield(wm,off,m,z0,z1,th,vee=0):
        rg=[]
        for k in range(15):
            t=k/14; z=z1+(z0-z1)*t; yc=.338+.052*math.sin(math.pi*min(1,t*1.2))*.55-.16*max(0,t-.62)**1.35*2.1; w=wm*(.44+.56*math.sin(min(1,.16+t*1.35)*math.pi/2))*(1-.42*max(0,t-.66)/.34)
            rg.append([(u*w,yc+off-(.125+vee)*abs(u)**(1.7 if O else 2.1)+.040*(1-abs(u))**2,z+.03*abs(u)**2) for u in [j/8-1 for j in range(17)]])
        return loft('pelindung',rg,m,closed=False,cap=False,solid=th)
    B+=[shield(.232,0,PUTIH if not O else HITAM,.300,.905,.006),tube('kepala rangka',[(0,.372,.88),(0,.40,.76)],.032,HITAM,14,0)]
    # hidung dan sayap depan
    if O:
        B+=helai('hidung',[(0,.445,.885),(.060,.425,.885),(.120,.365,.878),(.185,.285,.860)],[(0,.485,.600),(.030,.478,.590),(.105,.405,.600),(.225,.285,.590)],CAT,.012,22,10)
        B+=helai('sayap bawah',[(.030,.462,.585),(.105,.395,.588),(.225,.283,.580)],[(.050,.425,.440),(.110,.350,.400),(.185,.250,.360)],CAT,.012,16,8)
        B+=helai('signal d',[(.075,.430,.790),(.130,.378,.800),(.196,.290,.808)],[(.070,.442,.752),(.140,.376,.735),(.206,.290,.745)],AMBAR,.012,14,5,.012,keluar=.006)
        B+=helai('grafik',[(.118,.392,.655),(.190,.324,.690),(.222,.280,.710)],[(.110,.396,.625),(.196,.320,.635),(.230,.280,.640)],JALUR,.010,14,4,.002,keluar=.010)
    else:
        B+=helai('hidung',[(0,.440,.890),(.065,.420,.888),(.125,.362,.878),(.180,.290,.850)],[(0,.478,.560),(.045,.462,.540),(.120,.385,.520),(.215,.280,.560)],CAT,.018,22,10)
        B+=helai('kaki pelindung',[(.050,.445,.530),(.120,.375,.512),(.212,.275,.548)],[(.060,.385,.400),(.120,.325,.350),(.170,.240,.340)],HITAM,.010,14,6)
        B+=helai('lampu posisi',[(.085,.425,.720),(.135,.372,.745),(.185,.306,.760)],[(.080,.432,.690),(.140,.372,.688),(.196,.300,.700)],AMBAR,.012,14,5,.012,keluar=.012)
        B+=helai('grafik',[(.100,.410,.640),(.165,.342,.655),(.210,.284,.665)],[(.095,.412,.615),(.168,.340,.615),(.215,.282,.610)],JALUR,.012,14,4,.002,keluar=.014)
    B.append(loft('terowong',[ell((0,y,z),w,h,n=18,p=2.7,tilt=-.5) for y,z,w,h in((.335,.80,.062,.085),(.27,.70,.066,.082),(.19,.600,.066,.074),(.10,.535,.066,.070),(.01,.525,.074,.080),(-.08,.560,.088,.094))],HITAM if O else CAT))
    B.append(loft('badan',[ell((0,y,z),w,h,n=22,p=2.8) for y,z,w,h in((.055,.590,.070,.090),(.01,.600,.100,.110),(-.10,.615,.118,.112),(-.25,.630,.120,.100),(-.42,.665,.108,.076),(-.58,.710,.088,.054),(-.72,.752,.062,.038),(-.80,.775,.040,.026))],HITAM))
    if O:
        B+=helai('ekor',[(.092,.030,.690),(.128,-.10,.705),(.134,-.28,.715),(.122,-.50,.745),(.080,-.72,.800),(.030,-.850,.835)],[(.090,.060,.560),(.134,-.09,.575),(.138,-.24,.600),(.118,-.44,.660),(.072,-.66,.740),(.030,-.840,.800)],CAT,.012,28,8)
        B+=helai('grafik',[(.146,-.06,.660),(.150,-.26,.672),(.128,-.52,.722)],[(.147,-.04,.612),(.151,-.27,.640),(.127,-.52,.708)],JALUR,.004,16,3,.002,keluar=.003)
        B+=helai('sisi',[(.095,.060,.575),(.135,-.09,.585),(.132,-.24,.612),(.108,-.40,.655)],[(.080,.040,.430),(.108,-.10,.435),(.108,-.24,.470),(.095,-.36,.560)],HITAM,.010,16,6)
    else:
        B+=helai('ekor',[(.090,.035,.692),(.126,-.10,.705),(.132,-.28,.712),(.124,-.50,.735),(.088,-.72,.778),(.040,-.840,.800)],[(.088,.065,.530),(.134,-.08,.510),(.140,-.25,.545),(.124,-.46,.635),(.080,-.68,.715),(.040,-.830,.760)],CAT,.016,28,9)
        B+=helai('grafik',[(.150,-.04,.640),(.158,-.22,.622),(.140,-.46,.680)],[(.150,-.02,.600),(.159,-.23,.590),(.139,-.46,.664)],JALUR,.005,16,3,.002,keluar=.004)
        B+=helai('sisi',[(.088,.060,.540),(.128,-.08,.520),(.125,-.22,.545)],[(.080,.040,.430),(.108,-.09,.430),(.105,-.22,.455)],HITAM,.008,14,5)
    S=[(.085,.700,.050,.020),(.055,.722,.082,.032),(-.02,.742,.108,.036),(-.14,.750,.126,.036),(-.27,.758,.130,.037),(-.34,.774,.126,.042),(-.45,.794,.118,.042),(-.60,.812,.103,.038),(-.70,.820,.080,.028),(-.74,.822,.050,.016)]
    tempat_duduk(S,3.0,JALUR if not O else CAT)
    # enjin mendatar
    B.append(loft('kes',[ell((0,y,z),w,h,n=16,p=4) for y,z,w,h in((-.17,.305,.050,.05),(-.14,.305,.078,.086),(-.02,.300,.090,.096),(.07,.300,.082,.082),(.095,.302,.06,.06))],ALUM if not O else BESI))
    for s in(-1,1): B+=[lathe('penutup',[(0,s*.030),(.050,s*.030),(.062,s*.024),(.072,s*.010),(.080,-s*.03)],ALUM,(s*.084,-.030,.300),seg=28),lathe('hiasan',[(.030,s*.032),(.036,s*.032)],BESI,(s*.084,-.030,.300),seg=28)]
    for k in range(10): B.append(box('sirip',(0,.108+k*.0125,.312),(.128,.0045,.124),ALUM,0))
    B+=[box('silinder',(0,.165,.312),(.085,.14,.085),BESI,.01),loft('kepala silinder',[ell((0,y,.314),w,h,n=16,p=4) for y,w,h in((.228,.058,.058),(.245,.064,.064),(.285,.062,.060),(.300,.042,.042))],ALUM),box('pendikit',(0,.13,.425),(.05,.08,.06),BESI,.012),tube('manifold',[(0,.265,.37),(0,.24,.43),(0,.17,.43)],.014,HITAM,10,4)]
    B+=[tube('ekzos',[(.018,.262,.262),(.030,.285,.215),(.060,.22,.178),(.098,.05,.170),(.118,-.12,.185),(.125,-.24,.205)],.0140,KROM if O else BESI,12,6),loft('peredam',[ell((.130,y,z),r,r*1.06,n=18,p=2.3,tilt=.12) for y,z,r in((-.22,.203,.015),(-.27,.212,.038),(-.32,.219,.047),(-.62,.262,.050),(-.72,.276,.046),(-.76,.282,.028),(-.775,.284,.016))],KROM if O else HITAM),loft('haba',[ell((.174,y,z),.006,h,n=10,p=3,tilt=.12) for y,z,h in((-.32,.225,.012),(-.40,.236,.032),(-.62,.268,.032),(-.69,.278,.012))],HITAM if O else KROM)]
    pijak()
    for s in(-1,1):
        a,b=(s*.108,-.585,.315),(s*.108,-.44,.650); B+=[spring(Vector(a).lerp(Vector(b),.22),Vector(a).lerp(Vector(b),.92),.0245,.85,CAT if O else KROM),tube('penyerap',[a,b],.0125,BESI,10,0),tube('tiub penyerap',[(s*.108,-.605,.285),(s*.108,-.555,.385)],.021,KROM if not O else BESI,10,0),tube('lengan',[(s*.078,-.17,.315),(s*.082,-.63,.285)],.0155,BESI,10,0)]
    B.append(loft('kotak rantai',[ell((-.100,y,z),.014,h,n=12,p=4) for y,z,h in((-.10,.300,.03),(-.13,.300,.052),(-.35,.293,.046),(-.58,.285,.056),(-.665,.285,.046),(-.69,.285,.02))],HITAM if O else ALUM))
    rg=[]
    for k in range(13):
        a=math.radians(28+k*12.6); R=RB+.036; rg.append([((j-4)/4*.062,RY+math.cos(a)*(R-.03*abs((j-4)/4)**2.4),RB+math.sin(a)*(R-.03*abs((j-4)/4)**2.4)+.018) for j in range(9)])
    B.append(loft('mudguard b',rg,HITAM,closed=False,cap=False,solid=.004))
    B.append(loft('lampu belakang',[ell((0,y,z),w,h,n=18,p=2.4) for y,z,w,h in((-.79,.782,.072,.030),(-.835,.785,.070,.030),(-.862,.785,.048,.018))],MERAH)); isyarat_b(-.825,.720); B.append(tube('tiang plat',[(0,-.80,.75),(0,-.845,.66),(0,-.850,.60)],.013,HITAM,6,3)); plat(-.858,.600)
    for s in(-1,1): B.append(tube('pemegang',[(s*.115,-.46,.755),(s*.150,-.60,.800),(s*.125,-.76,.835),(s*.05,-.80,.845),(0,-.802,.846)],.010,ALUM if O else HITAM,10,5))
    rak(.862,-.62,-1.05,[((-.74,),(.135,-.70,.825)),((-.90,),(.055,-.78,.780))])
    B.append(box('hon',(0,.375,.66),(.08,.02,.08),HITAM,.01))
else:
    # skuter elektrik: apron, lantai rata, badan bulat
    rg=[]
    for k in range(17):
        t=k/16; z=.925-.655*t; w=.095+.120*math.sin(min(1,t*1.55)*math.pi/2)-.035*max(0,t-.7)/.3; yc=.392+.055*math.sin(t*math.pi*.9)-.03*t; rg.append([(u*w,yc-.115*abs(u)**2.3+.012,z) for u in [j/8-1 for j in range(17)]])
    B.append(loft('apron',rg,CAT,closed=False,cap=False,solid=.010))
    rg=[]
    for k in range(17):
        t=k/16; z=.900-.620*t; w=.080+.118*math.sin(min(1,t*1.55)*math.pi/2)-.03*max(0,t-.7)/.3; rg.append([(u*w,.318+.018*math.sin(t*math.pi)-.040*abs(u)**2.5,z) for u in [j/8-1 for j in range(17)]])
    B.append(loft('dalam',rg,HITAM,closed=False,cap=False,solid=.006))
    B+=[box('laci',(0,.312,.640),(.235,.018,.150),BESI,.012),tube('kepala rangka',[(0,.372,.90),(0,.41,.74)],.036,HITAM,14,0)]
    B.append(lathe('rim lampu',[(.082,.030),(.090,.018),(.090,-.02),(.076,-.03)],KROM,(0,.452,.790),'y',36)); B.append(lathe('lampu',[(.080,.012),(.066,.028),(.040,.040),(.0,.045)],LAMPU,(0,.450,.790),'y',36)); B.append(lathe('cincin',[(.046,.041),(.051,.038)],HITAM,(0,.452,.790),'y',36))
    B+=helai('signal d',[(.105,.428,.700),(.150,.400,.700),(.178,.370,.696)],[(.105,.432,.680),(.152,.403,.678),(.182,.370,.676)],AMBAR,.006,12,4,.014,keluar=.004)
    B.append(loft('lantai',[ell((0,y,z),w,h,n=22,p=5) for y,z,w,h in((.350,.285,.165,.030),(.30,.262,.182,.040),(.10,.255,.185,.042),(-.08,.258,.182,.042),(-.14,.275,.170,.040))],CAT))
    for k in range(7): B.append(box('getah lantai',(0,.265-k*.052,.298),(.300,.026,.006),GETAH,.002))
    B.append(loft('jalur lantai',[ell((0,y,.250),.1875,.007,n=22,p=5) for y in(.28,.10,-.08)],JALUR,cap=False))
    B.append(loft('badan',[ell((0,y,z),w,h,n=26,p=2.7) for y,z,w,h in((-.055,.500,.115,.205),(-.085,.510,.142,.225),(-.18,.535,.160,.215),(-.32,.575,.166,.175),(-.48,.615,.158,.135),(-.64,.650,.135,.100),(-.76,.675,.100,.070),(-.83,.688,.060,.042))],CAT))
    B+=helai('jalur sisi',[(.156,-.14,.560),(.170,-.34,.585),(.150,-.58,.655)],[(.158,-.14,.535),(.171,-.34,.565),(.150,-.58,.642)],JALUR,.002,18,3,.003,keluar=.002)
    B+=helai('sisi bawah',[(.150,-.06,.400),(.164,-.20,.420),(.150,-.38,.470)],[(.140,-.08,.290),(.140,-.22,.310),(.130,-.36,.390)],PUTIH,.008,14,6)
    tempat_duduk([(-.005,.735,.060,.020),(-.035,.752,.105,.034),(-.12,.765,.135,.038),(-.28,.772,.146,.040),(-.42,.785,.140,.044),(-.58,.800,.124,.042),(-.70,.806,.095,.032),(-.75,.806,.055,.018)],3.0,JALUR)
    B.append(loft('lampu belakang',[ell((0,y,z),w,h,n=20,p=2.6) for y,z,w,h in((-.79,.690,.085,.022),(-.838,.692,.078,.022),(-.858,.692,.055,.014))],MERAH)); isyarat_b(-.835,.640,.05)
    B+=[loft('lengan',[ell((-.090,y,z),.020,h,n=14,p=4) for y,z,h in((-.20,.300,.035),(-.35,.270,.045),(-.55,.225,.042),(-.66,.215,.034),(-.69,.215,.015))],BESI),spring((.100,-.60,.275),(.100,-.50,.520),.026,.8,KROM),tube('penyerap',[(.100,-.62,.225),(.100,-.48,.560)],.013,BESI,10,0),tube('lengan2',[(.098,-.20,.30),(.098,-.62,.215)],.015,BESI,10,0),box('bateri',(0,-.18,.300),(.22,.20,.10),BESI,.015),tube('tongkat',[(-.10,-.06,.225),(-.18,-.13,.15),(-.22,-.16,.09)],.008,BESI,8,3)]
    rg=[]
    for k in range(11):
        a=math.radians(48+k*12.5); R=RB+.036; rg.append([((j-4)/4*.076,RY+math.cos(a)*(R-.03*abs((j-4)/4)**2.4),RB+math.sin(a)*(R-.03*abs((j-4)/4)**2.4)+.016) for j in range(9)])
    B.append(loft('mudguard b',rg,HITAM,closed=False,cap=False,solid=.005)); B.append(prisma('tiang plat',[(-.76,.640),(-.84,.645),(-.880,.520),(-.865,.500)],-.020,.020,HITAM)); plat(-.888,.520)
    for s in(-1,1): B.append(tube('pemegang',[(s*.135,-.46,.735),(s*.165,-.60,.775),(s*.140,-.76,.812),(s*.05,-.805,.825),(0,-.808,.826)],.011,ALUM,10,5))
    rak(.850,-.62,-1.05,[((-.74,),(.145,-.70,.800)),((-.92,),(.060,-.800,.700))])
join(B,'badan')
for o in list(bpy.data.objects): o.name=o.name.split('.')[0]
export(ROOT+'/models/'+J+'.glb')
if len(sys.argv)>2:
    preview(sys.argv[2]+J+'_a.png',(2.5,1.6,1.15),(0,-.12,.55),lens=62,res=(800,600)); preview(sys.argv[2]+J+'_b.png',(-2.0,-2.3,1.3),(0,-.12,.55),lens=62,res=(800,600))
