"""Kapcai 110 gaya klasik. +Y depan, Z atas. Eksport: badan, stereng, roda_d, roda_b, lengan."""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from blend import *; reset()
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT=mat('cat',(.55,.02,.03),.28,.0,coat=1); PUTIH=mat('putih',(.86,.86,.84),.35,coat=.4); HITAM=mat('hitam',(.018,.018,.02),.55); GETAH=mat('getah',(.02,.02,.022),.85); KROM=mat('krom',(.82,.83,.85),.12,1); ALUM=mat('alum',(.52,.53,.54),.42,.9); BESI=mat('besi',(.09,.09,.10),.45,.6); KUSYEN=mat('kusyen',(.022,.022,.025),.62)
LAMPU=mat('lampu_depan',(1,.96,.86),.08,0,.6); MERAH=mat('lampu_belakang',(.6,.01,.01),.2,0,.5); AMBAR=mat('isyarat',(.9,.32,.02),.2,0,.25); PLAT=mat('plat',(.9,.9,.9),.4); METER=mat('meter',(.9,.9,.9),.3); CERMIN=mat('cermin',(.7,.75,.8),.03,1); KACA=mat('kacalampu',(.8,.85,.88),.05,.2)
RY,FY,WR=-.60,.605,.285
def roda(n,y,front):
    t=lathe('tayar',[(WR-.052,-.022),(WR-.030,-.034),(WR-.012,-.030),(WR-.002,-.014),(WR,0),(WR-.002,.014),(WR-.012,.030),(WR-.030,.034),(WR-.052,.022)],GETAH,(0,y,WR),seg=44)
    al=[t]
    for k in range(44):
        a=2*math.pi*k/44
        for s in(-1,1): al.append(box('bunga',(s*.013,y+math.cos(a+s*.03)*(WR+.0003),WR+math.sin(a+s*.03)*(WR+.0003)),(.012,.010,.0016),GETAH,0,rot=(a+math.pi/2,0,0)))
    al.append(lathe('rim',[(WR-.052,-.022),(WR-.046,-.026),(WR-.044,-.020),(WR-.062,-.012),(WR-.065,0),(WR-.062,.012),(WR-.044,.020),(WR-.046,.026),(WR-.052,.022)],KROM,(0,y,WR),seg=44))
    al.append(lathe('hab',[(.0,-.060),(.020,-.060),(.022,-.046),(.052,-.044),(.056,-.034),(.056,.030),(.040,.036),(.020,.05),(0,.05)],ALUM,(0,y,WR),seg=28))
    for k in range(36):
        a=2*math.pi*k/36; s=1 if k%2 else -1; b=a+(.42 if (k//2)%2 else -.42); al.append(tube('jejari',[(s*.030,y+math.cos(b)*.052,WR+math.sin(b)*.052),(s*.004,y+math.cos(a)*(WR-.062),WR+math.sin(a)*(WR-.062))],.0013,KROM,4,0,False))
    al.append(box('injap',(0,y+WR-.085,WR),(.007,.035,.007),HITAM,0))
    return join(al,n,(0,y,WR))
roda('roda_d',FY,1); roda('roda_b',RY,0)
# ---- stereng
A=(0,.372,.86); rake=math.radians(26); d=Vector((0,math.sin(rake),-math.cos(rake)))
def ax(t,x=0,f=0): return Vector(A)+d*t+Vector((x,f*math.cos(rake),f*math.sin(rake)))
F=[]
for s in(-1,1):
    F+=[tube('garpu',[ax(.10,s*.062),ax(.44,s*.062)],.0145,KROM,12,0),tube('garpub',[ax(.36,s*.062),ax(.46,s*.062),Vector((s*.062,FY+.004,WR+.01))],[.021,.021,.017],CAT,12,3),box('aksel',(s*.066,FY,WR),(.02,.05,.05),ALUM,.008)]
F+=[box('segitiga',ax(.11),(.175,.055,.03),HITAM,.008,rot=(rake,0,0)),tube('gandar',[(-.085,FY,WR),(.085,FY,WR)],.007,KROM,8,0)]
# mudguard depan
rg=[]
for k in range(17):
    a=math.radians(-28+k*10.4+8); R=WR+.030; w=.056*(1-.35*abs(k-7)/10); c=Vector((0,FY+math.cos(a)*0,WR))
    r=[]
    for j in range(9):
        u=(j-4)/4; q=R-.032*abs(u)**2.4; r.append((u*w,FY+math.cos(a)*q,WR+math.sin(a)*q))
    rg.append(r)
F.append(loft('mudguard',rg,CAT,closed=False,cap=False,solid=.004))
# kepala lampu
hd=[(.300,.055,.045,.985),(.335,.105,.070,.985),(.385,.135,.088,.982),(.44,.142,.094,.976),(.485,.128,.086,.970),(.505,.116,.078,.967)]
F.append(loft('kepala',[ell((0,y,z),w,h,n=24,p=3.4) for y,w,h,z in hd],CAT,cap=True))
F.append(loft('rim lampu',[ell((0,y,.966),w,h,n=24,p=3.6) for y,w,h in((.500,.112,.074),(.512,.110,.072),(.512,.098,.061),(.500,.092,.056))],KROM,cap=False))
F.append(loft('lampu',[ell((0,.500+.018*math.cos(t),.966),.099*math.sin(t)+.0005,.062*math.sin(t)+.0005,n=24,p=3.6) for t in(1.57,1.2,.8,.4,.02)],LAMPU,cap=True))
wing=lambda s:loft('sayap',[ell((s*x,y,z),ry,rz,'x',14,2.6) for x,y,z,ry,rz in((.10,.375,1.0,.070,.045),(.16,.352,1.012,.048,.036),(.215,.325,1.020,.030,.026),(.24,.315,1.022,.022,.021))],CAT)
F+=[wing(1),wing(-1)]
F.append(loft('meter badan',[ell((0,.335,1.045),.098,.050,'z',20,3.2),ell((0,.330,1.070),.092,.046,'z',20,3.2)],HITAM))
mv=[(-.082,.290,1.0745),(.082,.290,1.0745),(.082,.368,1.0745),(-.082,.368,1.0745)]; mo=obj('meter',mv,[(0,1,2,3)],METER,False); 
uv=mo.data.uv_layers.new(name='UVMap'); 
for i,l in enumerate(mo.data.loops): v=mo.data.vertices[l.vertex_index].co; uv.data[i].uv=((v.x+.082)/.164,(v.y-.290)/.078)
F.append(mo)
for s in(-1,1):
    F+=[tube('bar',[(s*.20,.325,1.018),(s*.27,.300,1.024),(s*.335,.262,1.026)],.011,KROM,10,3),tube('grip',[(s*.255,.306,1.024),(s*.275,.297,1.025),(s*.345,.256,1.026)],[.0175,.0165,.0165],GETAH,14,3),lathe('hujung',[(0,.012),(.018,.010),(.020,0),(.018,-.006),(0,-.006)],HITAM,(s*.35,.254,1.026),'x',14),box('suis',(s*.232,.317,1.024),(.045,.040,.042),HITAM,.01,rot=(0,0,-s*.42)),
        tube('tuil',[(s*.225,.345,1.022),(s*.27,.350,1.020),(s*.335,.312,1.016)],[.006,.0055,.0045],ALUM,8,4),
        tube('tiang cermin',[(s*.20,.330,1.035),(s*.225,.330,1.10),(s*.285,.318,1.165)],.0045,HITAM,8,4),
        loft('cermin',[ell((s*.300,.330+q,1.195),.054*k,.036*k,n=20,p=2.8) for q,k in((.022,.25),(.018,.7),(.006,1),(-.004,1))],HITAM),
        loft('kaca cermin',[ell((s*.300,.3255,1.195),.050,.032,n=20,p=2.8),ell((s*.300,.3250,1.195),.001,.001,n=20,p=2.8)],CERMIN,cap=False),
        loft('signal',[ell((s*(.165+.0),.440+q,.968),.026*k,.026*k,n=14,p=2.6) for q,k in((-.03,.7),(0,1),(.022,.92),(.030,.55))],AMBAR)]
F+=[tube('kabel1',[(.21,.36,1.02),(.15,.47,.90),(.07,.42,.72),(.05,.36,.62)],.0035,HITAM,6,6),tube('kabel2',[(-.21,.36,1.02),(-.13,.46,.92),(-.075,.50,.70),(-.07,.57,.40)],.0035,HITAM,6,6)]
# bakul depan kecil tidak dipasang: rider guna beg belakang
join(F,'stereng',A)
# ---- badan
B=[]
def shield(wm,off,m,z0,z1,th):
    rg=[]
    for k in range(13):
        t=k/12; z=z1+(z0-z1)*t; yc=.338+.052*math.sin(math.pi*min(1,t*1.2))*.55-.16*max(0,t-.62)**1.35*2.1; w=wm*(.40+.60*math.sin(min(1,.18+t*1.25)*math.pi/2))*(1-.34*max(0,t-.72)/.28)
        rg.append([(u*w,yc+off-.115*abs(u)**2.2+.030*(1-abs(u))**2,z+.02*abs(u)**2) for u in [j/7-1 for j in range(15)]])
    return loft('pelindung',rg,m,closed=False,cap=False,solid=th)
B+=[shield(.245,0,PUTIH,.300,.905,.006),shield(.128,.012,CAT,.545,.915,.010)]
B.append(tube('kepala rangka',[(0,.372,.88),(0,.40,.76)],.032,CAT,14,0))
B.append(loft('terowong',[ell((0,y,z),w,h,n=18,p=2.7,tilt=-.5) for y,z,w,h in((.335,.80,.060,.085),(.27,.70,.062,.080),(.19,.595,.060,.070),(.10,.525,.060,.066),(.01,.515,.066,.075),(-.08,.555,.080,.09))],CAT))
B.append(loft('badan',[ell((0,y,z),w,h,n=22,p=3) for y,z,w,h in((.055,.585,.070,.095),(.01,.590,.100,.115),(-.10,.600,.122,.122),(-.25,.612,.128,.112),(-.42,.640,.118,.088),(-.58,.672,.098,.062),(-.72,.700,.074,.044),(-.80,.715,.052,.030))],CAT))
for s in(-1,1): B+=[loft('jalur',[ell((s*x,y,z),.004,h,n=8) for y,x,z,h in((-.06,.118,.600,.004),(-.16,.1275,.606,.016),(-.32,.1265,.628,.015),(-.52,.108,.668,.003))],PUTIH),loft('sisi',[ell((s*x,y,z),.018,h,n=14,p=3) for y,x,z,h in((.0,.080,.50,.045),(-.08,.098,.505,.062),(-.22,.104,.520,.062),(-.31,.092,.54,.040))],HITAM)]
seat=[(.085,.690,.050,.020),(.055,.715,.082,.032),(-.02,.735,.108,.036),(-.14,.744,.124,.036),(-.27,.752,.128,.037),(-.33,.766,.126,.042),(-.45,.778,.120,.042),(-.60,.786,.105,.038),(-.67,.785,.085,.030),(-.70,.782,.050,.018)]
B.append(loft('kusyen',[ell((0,y,z),w,h,n=24,p=3.1) for y,z,w,h in seat],KUSYEN,sub=1))
B.append(loft('jalur kusyen',[ell((0,y,z-.022),w+.003,.0035,n=24,p=3.1) for y,z,w,h in seat[1:-1]],PUTIH,cap=False))
# enjin mendatar
for s in(-1,1): B.append(lathe('penutup',[(0,s*.030),(.050,s*.030),(.062,s*.024),(.070,s*.010),(.078,-s*.03)],ALUM,(s*.080,-.030,.300),seg=28))
B+=[loft('kes',[ell((0,y,z),w,h,n=16,p=4) for y,z,w,h in((-.17,.305,.050,.05),(-.14,.305,.075,.082),(-.02,.300,.085,.092),(.07,.300,.080,.080),(.095,.302,.06,.06))],ALUM)]
for k in range(10): B.append(box('sirip',(0,.108+k*.0125,.312),(.125-.0*k,.0045,.120),ALUM,0))
B+=[box('silinder',(0,.165,.312),(.085,.14,.085),BESI,.01),loft('kepala silinder',[ell((0,y,.314),w,h,n=16,p=4) for y,w,h in((.228,.056,.056),(.245,.062,.062),(.285,.060,.058),(.300,.040,.040))],ALUM),lathe('tutup injap',[(0,.012),(.018,.012),(.024,0),(.024,-.02)],KROM,(0,.265,.378),'z',16),box('karburetor',(0,.13,.425),(.05,.08,.06),ALUM,.012),tube('manifold',[(0,.265,.37),(0,.24,.43),(0,.17,.43)],.014,ALUM,10,4)]
B+=[tube('ekzos',[(.018,.262,.262),(.030,.285,.215),(.060,.22,.178),(.098,.05,.170),(.118,-.12,.185),(.125,-.24,.205)],.0135,KROM,12,6),loft('peredam',[ell((.128,y,z),r,r,n=18) for y,z,r in((-.22,.203,.015),(-.27,.212,.036),(-.32,.219,.043),(-.62,.258,.045),(-.72,.271,.042),(-.76,.276,.028),(-.79,.280,.015))],KROM),loft('haba',[ell((.166,y,z),.006,h,n=10,p=3) for y,z,h in((-.34,.225,.012),(-.40,.235,.026),(-.60,.262,.026),(-.66,.27,.012))],BESI)]
B+=[tube('pemijak',[(-.27,-.045,.255),(.27,-.045,.255)],.010,BESI,8,0)]
for s in(-1,1):
    B+=[tube('getah pijak',[(s*.155,-.045,.256),(s*.275,-.045,.256)],.0165,GETAH,10,0),tube('pijak belakang',[(s*.10,-.43,.33),(s*.215,-.43,.345)],.0125,GETAH,8,0),tube('penahan',[(s*.09,-.20,.36),(s*.10,-.36,.33),(s*.10,-.45,.34)],.009,BESI,8,3)]
    spr=[(s*.108,-.470-.0011*k+math.cos(k*.9)*.0*s,.44+k*.0) for k in range(1)]
    hel=[Vector((s*.108+math.cos(k*.8)*.0235,-.565+.115*(k/72)+math.sin(k*.8)*.0235*.97,.355+.255*(k/72)+math.sin(k*.8)*-.0105)) for k in range(73)]
    B+=[tube('spring',hel,.0042,KROM,6,0),tube('penyerap',[(s*.108,-.585,.31),(s*.108,-.44,.635)],.0125,BESI,10,0),tube('tiub penyerap',[(s*.108,-.60,.285),(s*.108,-.55,.39)],.020,KROM,10,0)]
B+=[tube('lengan',[(s*.075,-.17,.315),(s*.080,-.60,.285)] if 0 else [(.078,-.17,.315),(.080,-.62,.285)],.014,BESI,10,0),tube('lengan2',[(-.078,-.17,.315),(-.080,-.62,.285)],.014,BESI,10,0)]
B.append(loft('kotak rantai',[ell((-.098,y,z),.014,h,n=12,p=4) for y,z,h in((-.10,.300,.03),(-.13,.300,.052),(-.35,.293,.046),(-.58,.285,.056),(-.655,.285,.046),(-.68,.285,.02))],HITAM))
rg=[]
for k in range(13):
    a=math.radians(28+k*12.6); R=WR+.036
    rg.append([((j-4)/4*.060,RY+math.cos(a)*(R-.03*abs((j-4)/4)**2.4),WR+math.sin(a)*(R-.03*abs((j-4)/4)**2.4)+.018) for j in range(9)])
B.append(loft('mudguard b',rg,HITAM,closed=False,cap=False,solid=.004))
B+=[box('lampu belakang',(0,-.815,.700),(.112,.050,.062),MERAH,.016),box('dudukan',(0,-.79,.695),(.09,.06,.05),HITAM,.01)]
for s in(-1,1): B+=[tube('tangkai',[(s*.03,-.79,.68),(s*.105,-.80,.680)],.007,HITAM,8,0),loft('signal b',[ell((s*.120,-.80+q,.680),.027*k,.027*k,n=14,p=2.6) for q,k in((.025,.7),(0,1),(-.020,.92),(-.028,.5))],AMBAR)]
pv=[(-.085,-.842,.590),(.085,-.842,.590),(.085,-.852,.500),(-.085,-.852,.500)]; po=obj('plat',[Vector(v) for v in pv],[(0,1,2,3)],PLAT,False); uv=po.data.uv_layers.new(name='UVMap')
for i,l in enumerate(po.data.loops): v=po.data.vertices[l.vertex_index].co; uv.data[i].uv=((v.x+.085)/.17,(v.z-.5)/.09)
B+=[po,box('dudukan plat',(0,-.838,.545),(.175,.006,.095),HITAM,.002,rot=(-.11,0,0)),tube('tiang plat',[(0,-.80,.66),(0,-.832,.58)],.012,HITAM,6,0)]
# rak belakang
for s in(-1,1): B+=[tube('rak',[(s*.085,-.50,.745),(s*.12,-.60,.80),(s*.14,-.72,.815),(s*.14,-1.00,.815),(s*.10,-1.045,.815),(0,-1.05,.815)],.0075,BESI,8,4),tube('kaki rak',[(s*.12,-.82,.812),(s*.085,-.70,.69)],.006,BESI,6,0)]
for k in range(4): B.append(tube('lintang',[(-.14,-.74-k*.085,.815),(.14,-.74-k*.085,.815)],.005,BESI,6,0))
B+=[tube('tongkat',[(-.085,-.06,.235),(-.17,-.14,.16),(-.215,-.17,.105)],.008,BESI,8,3),tube('brek kaki',[(.09,-.04,.23),(.135,.05,.235),(.150,.085,.262)],.007,KROM,8,3),box('tapak brek',(.152,.09,.268),(.05,.035,.012),GETAH,.004),tube('gear',[(-.10,.0,.245),(-.135,.09,.262)],.006,KROM,8,2),box('tapak gear',(-.14,.095,.265),(.05,.03,.012),GETAH,.004),box('hon',(0,.375,.66),(.08,.02,.08),HITAM,.01)]
join(B,'badan')
export(ROOT+'/models/kapcai.glb')
if len(sys.argv)>1:
    preview(sys.argv[1]+'_a.png',(2.5,1.5,1.15),(0,-.1,.52),lens=62); preview(sys.argv[1]+'_b.png',(-1.9,-2.3,1.3),(0,-.1,.52),lens=62)
