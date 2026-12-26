"""Bahagian badan rider dan orang awam. Asalan setiap bahagian di sendi. +Y depan, Z atas."""
import sys,os,math,random; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from blend import *; reset()
from mathutils import noise
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAJU=mat('baju',(.05,.45,.16),.72); GELAP=mat('baju_gelap',(.03,.03,.035),.75); JALUR=mat('jalur',(.75,.77,.78),.3,.2); KULIT=mat('kulit',(.46,.27,.17),.55); SELUAR=mat('seluar',(.06,.07,.10),.85); KASUT=mat('kasut',(.03,.03,.03),.6); TAPAK=mat('tapak',(.7,.7,.68),.7); HELMET=mat('helmet',(.8,.8,.8),.16,coat=1); VISOR=mat('visor',(.05,.07,.09),.04); RAMBUT=mat('rambut',(.02,.016,.014),.7); TUDUNG=mat('tudung',(.42,.30,.45),.85); MATA=mat('mata',(.02,.02,.02),.2); SARUNG=mat('sarung',(.03,.03,.035),.7)
def kedut(o,a,f=9,sx=1):
    for v in o.data.vertices:
        n=noise.noise(Vector((v.co.x*f*sx,v.co.y*f,v.co.z*f*1.7))+Vector((3.1,1.7,.4))); v.co+=v.normal*n*a
    return o
# badan: asalan di pinggul
tr=[(-.04,.150,.105,0),(.03,.158,.118,0),(.12,.150,.115,.006),(.22,.158,.116,.014),(.33,.180,.120,.014),(.42,.192,.112,.004),(.47,.172,.092,-.008),(.505,.110,.070,-.012),(.525,.066,.062,-.008)]
t=loft('t',[ell((0,y,z),a,b,'z',28,2.5) for z,a,b,y in tr],BAJU,sub=1); kedut(t,.009)
def gelang(z0,z1,e=.0045,m=JALUR,k=28):
    def at(z):
        for (a,p,q,y),(b,r,s,w) in zip(tr,tr[1:]):
            if a<=z<=b: u=(z-a)/(b-a); return p+(r-p)*u,q+(s-q)*u,y+(w-y)*u
    r=[]
    for z in(z0,(z0+z1)/2,z1): a,b,y=at(z); r.append(ell((0,y,z),a+e,b+e,'z',40,2.5))
    return loft('g',r,m,closed=True,cap=False)
kol=loft('kol',[ell((0,-.008,z),a,b,'z',20) for z,a,b in((.505,.082,.074),(.535,.074,.070),(.548,.069,.066),(.540,.064,.060),(.51,.062,.058))],GELAP,cap=False)
parts=[t,kol,gelang(.215,.250),gelang(-.035,.012,.004,GELAP)]
parts.append(box('zip',(0,.133,.24),(.010,.006,.46),GELAP,.002))
join(parts,'badan')
# kepala: asalan di leher
h=loft('kep',[ell((0,y,z),a,b,'z',22,2.2) for z,a,b,y in((-.03,.056,.056,-.005),(.05,.052,.055,.0),(.075,.055,.065,.012),(.10,.064,.082,.022),(.14,.070,.092,.020),(.19,.076,.098,.012),(.235,.076,.099,.004),(.275,.064,.086,-.002),(.30,.038,.052,-.004),(.309,.008,.010,-.004))],KULIT,sub=1)
nose=loft('hid',[ell((0,y,z),a,b,'z',10) for z,a,b,y in((.150,.004,.004,.112),(.158,.014,.014,.112),(.175,.010,.014,.108),(.205,.006,.008,.106))],KULIT,sub=1)
L=[h,nose]
for s in(-1,1):
    L+=[loft('mt',[ell((s*.030,.1015+q,.198),.011*k,.0055*k,n=10) for q,k in((0,1),(.003,.6))],MATA),box('kening',(s*.031,.104,.214),(.028,.006,.005),RAMBUT,.002,rot=(0,s*.12,0)),loft('tel',[ell((s*(.077+q),.0,.185),.010*k,.026*k,'x',10) if 0 else ell((s*(.077+q),.0,.185),.012*k,.028*k,'x',10) for q,k in((0,1),(.010,.8))],KULIT)]
L.append(box('mulut',(0,.108,.128),(.034,.006,.006),mat('bibir',(.30,.12,.09),.5),.002)); join(L,'kepala')
def cap(n,rx,ry,rz,c,m,cut,th=.0,seg=28,rings=14,zlow=None):
    """tempurung: buang muka depan bawah cut(z,y)"""
    V=[];F=[]
    for i in range(rings+1):
        p=math.pi*(.0+.70*i/rings)
        for j in range(seg): a=2*math.pi*j/seg; V.append((c[0]+rx*math.sin(p)*math.cos(a),c[1]+ry*math.sin(p)*math.sin(a),c[2]+rz*math.cos(p)))
    for i in range(rings):
        for j in range(seg):
            q=(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j); m0=sum((Vector(V[k]) for k in q),Vector())/4
            if not cut(m0): F.append(q)
    return obj(n,V,F,m,solid=th,sub=1)
op=lambda v:v.y>.030 and v.z<.222
sh=cap('hel',.122,.142,.138,(0,.006,.190),HELMET,op,.022,36,20)
vs=[]
for i in range(5):
    r=[]
    for j in range(15): a=math.radians(18+144*j/14); z=.232-.105*i/4; r.append((.133*math.cos(a),.010+.160*math.sin(a)*(1-.02*i),z))
    vs.append(r)
v=loft('vis',vs,VISOR,closed=False,cap=False,solid=.002)
pk=loft('peak',[[( .124*math.cos(math.radians(25+130*j/12)),.010+(.142+e)*math.sin(math.radians(25+130*j/12)),.236+f) for j in range(13)] for e,f in((0,0),(.030,.002),(.058,-.006))],HELMET,closed=False,cap=False,solid=.006)
st=[tube('tali',[(s*.108,.03,.13),(s*.08,.05,.085),(0,.075,.072)],.006,GELAP,6,4) for s in(-1,1)]
join([sh,v,pk]+st+[cap('jalurhel',.1235,.1435,.1395,(0,.006,.190),GELAP,lambda v:abs(v.x)>.018 or op(v),0,48,20)],'topi')
join([cap('ram',.086,.108,.082,(0,-.004,.232),RAMBUT,lambda v:v.y>.055 and v.z<.255,.012,28,14)],'rambut')
tz=[ell((0,y,z),a,b,'z',26,2.2) for z,a,b,y in((-.12,.190,.135,.01),(-.05,.170,.125,.0),(.01,.105,.092,.002),(.07,.082,.080,.006))]
join([kedut(loft('tdb',tz,TUDUNG,cap=False,solid=.006,sub=1),.007),cap('td',.092,.112,.122,(0,.0,.205),TUDUNG,lambda v:v.y>.062 and .118<v.z<.262 and abs(v.x)<.066,.010,32,18)],'tudung')
# anggota: menghala ke bawah (-Z)
def limb(n,prof,m,a=.006): return kedut(loft(n,[ell((0,y,-z),r,q,'z',16) for z,r,q,y in prof],m,sub=1),a,13)
la=limb('la',((-.05,.040,.045,0),(-.02,.062,.066,0),(.05,.064,.068,0),(.15,.056,.058,0),(.26,.052,.054,0),(.30,.046,.048,0)),BAJU)
join([la,loft('jl',[ell((0,0,-z),.0600,.0625,'z',20) for z in(.10,.125)],JALUR,cap=False)],'lengan_atas')
def hand(m,pre):
    o=[loft('tp',[ell((0,y,-z),a,b,'z',14,2.6) for z,a,b,y in((.215,.028,.026,0),(.245,.030,.034,.004),(.285,.024,.042,.010),(.315,.022,.042,.022))],m,sub=1)]
    for k in range(4): o.append(tube('jr',[(0,.050-.021*k,-.305),(-.004,.056-.021*k,-.335),(-.030,.058-.021*k,-.350),(-.048,.055-.021*k,-.330)],[.0105,.0105,.010,.008],m,8,3))
    o.append(tube('ibu',[(-.008,.035,-.262),(-.030,.056,-.285),(-.044,.062,-.312)],[.013,.011,.009],m,8,3)); return o
for n,m in(('lengan_bawah',SARUNG),('lengan_bawah_k',KULIT)):
    join([limb('lb',((-.04,.040,.042,0),(0,.050,.052,0),(.08,.050,.052,0),(.17,.042,.043,0),(.215,.037,.037,0),(.225,.030,.030,0)),BAJU)]+hand(m,n),n)
join([limb('ph',((-.10,.060,.070,0),(-.04,.088,.092,0),(.06,.092,.096,0),(.20,.078,.082,0),(.36,.064,.068,0),(.44,.058,.062,0)),SELUAR,.009)],'paha')
shoe=loft('ks',[ell((0,y,z),a,b,n=16,p=2.8) for y,z,a,b in((-.075,-.450,.022,.030),(-.065,-.440,.036,.048),(-.02,-.432,.040,.056),(.04,-.448,.042,.042),(.10,-.462,.046,.030),(.155,-.468,.040,.022),(.180,-.472,.020,.012))],KASUT,sub=1)
sole=loft('tpk',[ell((0,y,-.488),a,.011,n=12,p=4) for y,a in((-.082,.02),(-.07,.036),(0,.040),(.10,.048),(.16,.040),(.186,.018))],TAPAK)
join([limb('bt',((-.05,.050,.054,0),(0,.060,.066,-.002),(.10,.060,.070,-.010),(.24,.050,.056,-.004),(.38,.050,.054,0),(.43,.052,.056,0)),SELUAR,.009),shoe,sole],'betis')
# kain sarung/jubah untuk orang awam
join([kedut(loft('kn',[ell((0,0,-z),a,b,'z',26,2.2) for z,a,b in((-.05,.150,.115),(.05,.165,.130),(.3,.172,.142),(.6,.180,.155),(.80,.190,.165))],SELUAR,cap=False,sub=1),.016,6)],'kain')
export(ROOT+'/models/orang.glb')
if len(sys.argv)>1:
    for o in list(bpy.data.objects):
        o.location={'badan':(0,0,1),'kepala':(0,-.008,1.525),'topi':(0,-.008,1.525),'rambut':(.9,-.008,1.525),'tudung':(-.9,-.008,1.525),'lengan_atas':(.21,0,1.44),'lengan_bawah':(.21,0,1.16),'lengan_bawah_k':(-1.3,0,1.2),'paha':(.09,0,.93),'betis':(.09,0,.50),'kain':(-.9,0,1)}[o.name]
        for n,x in(('badan',(-.9,.9)),('kepala',(-.9,.9)),('paha',(-.0,)),('betis',(0,)),('lengan_atas',(0,)),('lengan_bawah',(0,))):
            if o.name==n:
                for q in x: c=bpy.data.objects.new('c',o.data); c.location=o.location; c.location.x=q if q else -o.location.x; bpy.context.scene.collection.objects.link(c)
    preview(sys.argv[1]+'.png',(1.4,4.2,1.5),(0,0,.95),lens=58)
