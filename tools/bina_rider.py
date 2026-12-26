"""Rider pemain: badan manusia bertulang daripada jejaring asas MakeHuman (CC0), pakaian, helmet dan kasut dibina di sini.
Guna: bina_rider.py <folder makehuman/data> [awalan pratonton]. +Y depan, Z atas, asalan di pinggul. Kiri rider = -X."""
import sys,os,json,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from blend import *; reset()
import numpy as np
from mathutils import noise
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=sys.argv[1]+'/'; SK=.1045
# ---------- baca jejaring, bentuk Asia muda, rangka dan pemberat
V=[];G={};g=None
for l in open(D+'3dobjs/base.obj'):
    p=l.split()
    if not p: continue
    if p[0]=='v': V.append([float(x) for x in p[1:4]])
    elif p[0]=='g': g=p[1]
    elif p[0]=='f': G.setdefault(g,[]).append([int(x.split('/')[0])-1 for x in p[1:]])
V=np.array(V)
for l in open(D+'targets/macrodetails/asian-male-young.target'):
    if l[0]=='#' or not l.strip(): continue
    a=l.split(); V[int(a[0])]+=[float(x) for x in a[1:4]]
RIG=json.load(open(D+'rigs/default.mhskel')); WT=json.load(open(D+'rigs/default_weights.mhw'))['weights']
V=np.stack([-V[:,0],V[:,2],V[:,1]],1)*SK
def jt(b,h='head'): return V[RIG['joints'][RIG['bones'][b][h]]].mean(0)
O=(jt('upperleg01.L')+jt('upperleg01.R'))/2; O[2]-=.012; V-=O
# ---------- genggam jari pada rangka penuh
def rot(ax,a): return np.array(Matrix.Rotation(a,3,Vector(ax)))
nb=len(V)
for s in 'LR':
    wr=jt('wrist.'+s); k3=jt('finger3-1.'+s); k2=jt('finger2-1.'+s); k5=jt('finger5-1.'+s); arah=k3-wr; arah/=np.linalg.norm(arah); lin=k5-k2; lin/=np.linalg.norm(lin); tapak=np.cross(arah,lin); tapak/=np.linalg.norm(tapak)
    ib=jt('finger1-3.'+s)-k3; tapak*=np.sign(np.dot(tapak,jt('finger3-3.'+s)-k3-arah*np.dot(arah,jt('finger3-3.'+s)-k3))) or 1
    M={}
    for f in range(1,6):
        R=np.eye(3);t=np.zeros(3)
        for k in range(1,4):
            b=f'finger{f}-{k}.{s}'; h=jt(b); u=jt(b,'tail')-h; u/=np.linalg.norm(u)
            if f>1: a=(.62,.95,.75)[k-1]; ax=np.cross(u,tapak)
            else: a=(.35,.40,.55)[k-1]; ax=np.cross(u,tapak*.75+lin*.65)
            ax/=np.linalg.norm(ax); Q=rot(ax,a); h2=R@h+t; R2=R@Q; t=h2-R2@h; R=R2; M[b]=(R,t)
    A=np.zeros((nb,3));W=np.zeros(nb)
    for b,(R,t) in M.items():
        q=np.array(WT.get(b,[])); 
        if len(q)==0: continue
        i=q[:,0].astype(int); i,wv=i[i<nb],q[i<nb,1]; A[i]+=wv[:,None]*(V[i]@R.T+t); W[i]+=wv
    tot=np.clip(W,0,1)[:,None]; V=np.where(W[:,None]>0,A+V*(1-tot),V)
    if s=='L': HAND=dict(arah=arah,tapak=tapak,lin=lin)
# ---------- tulang ringkas
def kumpul(b):
    s=b[-2:] if b[-2:] in('.L','.R') else ''; n=b[:-2] if s else b; s=s.replace('.','_')
    if n in('root','pelvis'): return 'pinggul'
    if n in('spine05','spine04'): return 'perut'
    if n.startswith(('spine','breast','clavicle','shoulder')): return 'dada'
    if n.startswith('neck'): return 'leher'
    if n.startswith('upperarm'): return 'lengan'+s
    if n=='lowerarm01': return 'hasta'+s
    if n=='lowerarm02': return 'pusing'+s
    if n.startswith(('wrist','finger','metacarpal')): return 'tangan'+s
    if n.startswith('upperleg'): return 'paha'+s
    if n.startswith('lowerleg'): return 'betis'+s
    if n.startswith(('foot','toe')): return 'kaki'+s
    return 'kepala'
B={'pinggul':np.zeros(3),'perut':jt('spine04'),'dada':jt('spine02'),'leher':jt('neck01'),'kepala':jt('head')}
B['perut'][:]=[0,0,.055]
for s in 'LR': B|={'lengan_'+s:jt('upperarm01.'+s),'hasta_'+s:jt('lowerarm01.'+s),'pusing_'+s:jt('lowerarm01.'+s),'tangan_'+s:jt('wrist.'+s),'paha_'+s:np.array([jt('upperleg01.'+s)[0],0,0]),'betis_'+s:jt('lowerleg01.'+s),'kaki_'+s:jt('foot.'+s)}
BN=list(B); W=np.zeros((nb,len(BN)))
for b,q in WT.items():
    if not q: continue
    q=np.array(q); i=q[:,0].astype(int); k=i<nb; np.add.at(W,(i[k],BN.index(kumpul(b))),q[k,1])
W/=np.maximum(W.sum(1,keepdims=True),1e-6); print('tiada pemberat',int((W.sum(1)<.5).sum())); ix=BN.index
print({k:v.round(3).tolist() for k,v in B.items()}); print({k:v.round(2).tolist() for k,v in HAND.items()})
# ---------- alat jejaring
KULIT=mat('kulit',(.50,.30,.19),.52); BAJU=mat('baju',(.05,.45,.16),.7); GELAP=mat('baju_gelap',(.03,.03,.035),.75); JALUR=mat('jalur',(.75,.77,.78),.3,.2); SELUAR=mat('seluar',(.06,.07,.10),.85); SARUNG=mat('sarung',(.03,.03,.035),.7); KASUT=mat('kasut',(.035,.035,.04),.55); TAPAK=mat('tapak',(.72,.72,.70),.7); HELMET=mat('helmet',(.8,.8,.8),.16,coat=1); VISOR=mat('visor',(.03,.04,.05),.05); GETAH=mat('getah',(.015,.015,.017),.7); ZIP=mat('zip',(.45,.46,.48),.35,.8); MATA=mat('mata',(.02,.012,.01),.12); PUTIH=mat('mata_putih',(.78,.75,.72),.25); LOGO=mat('logo',(1,1,1),.6)
def buat(n,Vx,Fx,Wx,m,sub=0,warna=None):
    u=sorted({i for f in Fx for i in f}); mp={a:b for b,a in enumerate(u)}; me=bpy.data.meshes.new(n); me.from_pydata([tuple(Vx[i]) for i in u],[],[[mp[i] for i in f] for f in Fx]); me.validate()
    for x in(m if isinstance(m,list) else [m]): me.materials.append(x)
    o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); vg=[o.vertex_groups.new(name=b) for b in BN]
    for k,i in enumerate(u):
        for b in np.nonzero(Wx[i]>.004)[0]: vg[b].add([k],float(Wx[i,b]),'REPLACE')
    if sub: q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=sub; apply(o)
    o.data.shade_smooth(); return o
def berat(o):
    A=np.zeros((len(o.data.vertices),len(BN)))
    for v in o.data.vertices:
        for g in v.groups: A[v.index,g.group]=g.weight
    return A/np.maximum(A.sum(1,keepdims=True),1e-6)
def tulis(o,A):
    for g in o.vertex_groups: g.remove(range(len(o.data.vertices)))
    for i in range(len(A)):
        r=np.argsort(-A[i])[:4]; t=A[i,r].sum()
        for b in r:
            if A[i,b]>.004: o.vertex_groups[int(b)].add([i],float(A[i,b]/t),'REPLACE')
def satu(n,b,objs):
    """gabung objek tegar pada satu tulang"""
    o=join(objs,n); o.vertex_groups.clear(); vg=[o.vertex_groups.new(name=x) for x in BN]; vg[ix(b)].add(range(len(o.data.vertices)),1,'REPLACE'); return o
def jiran(F,n):
    N=[set() for _ in range(n)]
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]): N[a].add(b); N[b].add(a)
    return [list(x) for x in N]
def licin(P,N,idx,k,w=.5):
    P=P.copy()
    for _ in range(k):
        Q=P.copy()
        for i in idx: Q[i]=P[i]*(1-w)+P[N[i]].mean(0)*w
        P=Q
    return P
def normal(P,F):
    n=np.zeros_like(P)
    for f in F:
        a,b,c=P[f[0]],P[f[1]],P[f[2]]; m=np.cross(b-a,c-a)
        if len(f)>3: m+=np.cross(c-a,P[f[3]]-a)
        for i in f: n[i]+=m
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---------- pakaian daripada kulit ketat
TF=[list(f) for f in G['helper-tights']]; ti=np.unique(np.concatenate(TF)); NB=jiran(TF,nb); P=V.copy(); P=licin(P,NB,[i for i in ti if W[i,[ix('dada'),ix('perut'),ix('pinggul')]].sum()>.5],7); P=licin(P,NB,ti,2); nr=normal(P,TF)
z=P[:,2]; arm=W[:,[ix(k+s) for k in('lengan','hasta','pusing','tangan') for s in('_L','_R')]].sum(1); leg=W[:,[ix(k+s) for k in('paha','betis','kaki') for s in('_L','_R')]].sum(1); hs=W[:,[ix(k+s) for k in('hasta','pusing') for s in('_L','_R')]].sum(1); bt=W[:,[ix(k+s) for k in('betis','kaki') for s in('_L','_R')]].sum(1)
jk=.013+(.017*sm(.36,.10,z)+.009*sm(.06,-.05,z))*(1-arm)+arm*.004+hs*.005; sl=.009+.008*leg+.012*bt*sm(-.45,-.68,z); sl=sl*(1-.85*sm(-.16,-.05,z))
WS=W.copy()
for _ in range(4):
    Q=WS.copy()
    for i in ti: Q[i]=WS[i]*.5+WS[NB[i]].mean(0)*.5
    WS=Q
tg=W[:,[ix('tangan_L'),ix('tangan_R')]].sum(1); kk=W[:,[ix('kaki_L'),ix('kaki_R')]].sum(1); zk=B['leher'][2]
FJ=[f for f in TF if P[f,2].mean()>-.062 and tg[f].max()<.55 and P[f,2].max()<zk+.075 and leg[f].min()<.85 or(arm[f].mean()>.5 and tg[f].max()<.55)]
FS=[f for f in TF if P[f,2].mean()<.045 and arm[f].max()<.5 and P[f,2].mean()>B['kaki_L'][2]+.004]
PJ=P+nr*jk[:,None]; PS=P+nr*sl[:,None]; baju=buat('baju',PJ,FJ,WS,[BAJU,GELAP,JALUR,ZIP],1); sel=buat('seluar',PS,FS,WS,[SELUAR],1)
def kedut(o,am,cel):
    A=berat(o); n=[Vector(v.normal) for v in o.data.vertices]; co=[Vector(v.co) for v in o.data.vertices]
    ar=[ix(k+s) for k in('lengan','hasta','pusing') for s in('_L','_R')]
    for i,v in enumerate(o.data.vertices):
        c=co[i]; q=Vector((c.x*5,c.y*5,c.z*15)); 
        if A[i,ar].sum()>.5: s=-1 if c.x<0 else 1; u=(abs(c.x)*.68-c.z*.72); q=Vector((u*19,c.y*6,(abs(c.x)*.7+c.z*.7)*6+s*5))
        a=noise.noise(q+Vector((1.7,4.1,.3))); b=noise.noise(q*2.1+Vector((7,2,5))); r=(1-abs(a)*2.4)*.65+b*.5
        sk=max(A[i,ix(k+'_'+s)] for k in('hasta','betis') for s in 'LR'); sk=4*sk*(1-sk); lp=math.exp(-((c.z-.03)/.07)**2)*.8; v.co=c+n[i]*r*am*(1+cel*(sk+lp))
kedut(baju,.0062,1.0); kedut(sel,.0066,1.0)
# potong jalur, panel dan zip dengan satah supaya tepinya tajam
def belah(o,p,n,syarat=None):
    bm=bmesh.new(); bm.from_mesh(o.data); fs=[f for f in bm.faces if syarat is None or syarat(f.calc_center_median())]; e={x for f in fs for x in f.edges}; v={x for f in fs for x in f.verts}
    bmesh.ops.bisect_plane(bm,geom=list(v)+list(e)+fs,plane_co=Vector(p),plane_no=Vector(n),dist=1e-5); bm.to_mesh(o.data); bm.free()
def warna(o,f):
    for p in o.data.polygons:
        k=f(p.center)
        if k is not None: p.material_index=k
def sisi(c): return 'L' if c.x<0 else 'R'
def dilengan(c):
    s=sisi(c); h=Vector(B['lengan_'+s]); d=(Vector(B['hasta_'+s])-h).normalized(); return (c-h).dot((d*.6+Vector((-1 if s=='L' else 1,0,0))*.4).normalized())>.022 and abs(c.x)>.15 and (c-h).dot(d)>-.02 and ((c-h)-d*(c-h).dot(d)).length<(.105 if (c-h).dot(d)<.20 else .4)
bad=lambda c:not dilengan(c)
for s in 'LR': h=Vector(B['lengan_'+s]); d=(Vector(B['hasta_'+s])-h).normalized(); n=(d*.6+Vector((-1 if s=='L' else 1,0,0))*.4).normalized(); belah(baju,h+n*.022,n,lambda c,s=s:sisi(c)==s and abs(c.x)>.13 and c.z>.2)
for zz in(.205,.250,.262,.268,-.030,.402): belah(baju,(0,0,zz),(0,0,1),bad)
belah(baju,(-.0065,0,0),(1,0,0),lambda c:bad(c) and c.y>0); belah(baju,(.0065,0,0),(1,0,0),lambda c:bad(c) and c.y>0)
yoke=lambda c:c.z>.402 or False
warna(baju,lambda c:None if dilengan(c) else(3 if abs(c.x)<.0065 and c.y>0 else(2 if .205<c.z<.250 else(1 if .262<c.z<.268 or c.z<-.030 or c.z>.402 else 0))))
for s in 'LR':
    h=Vector(B['lengan_'+s]); e=Vector(B['hasta_'+s]); w=Vector(B['tangan_'+s]); d=(e-h).normalized(); f=(w-e).normalized(); LA=(e-h).length; LB=(w-e).length; dl=lambda c,s=s:dilengan(c) and sisi(c)==s
    for t in(.100,.135,.165): belah(baju,h+d*t,d,dl)
    belah(baju,e+f*(LB-.045),f,lambda c,s=s:dl(c) and (c-e).dot(f)>.05)
    def wr(c,s=s,h=h,e=e,d=d,f=f):
        if not dilengan(c) or sisi(c)!=s: return None
        if (c-e).dot(f)>LB-.045 and (c-e).dot(d)>0: return 1
        t=(c-h).dot(d); return 2 if .100<t<.135 and (c-e).dot(f)<0 else 0
    warna(baju,wr)
# asingkan: badan, lengan penuh, lengan pendek
def ambil(o,n,f):
    q=o.copy(); q.data=o.data.copy(); q.name=n; bpy.context.scene.collection.objects.link(q); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm,geom=[x for x in bm.faces if not f(x.calc_center_median())],context='FACES'); bm.to_mesh(q.data); bm.free(); return q
def par(c): s=sisi(c); h=Vector(B['lengan_'+s]); return (c-h).dot((Vector(B['hasta_'+s])-h).normalized())
leng=ambil(baju,'lengan',dilengan); lt=ambil(baju,'lengan_t',lambda c:dilengan(c) and par(c)<.165); badan=ambil(baju,'badan',bad); bpy.data.objects.remove(baju)
def bibir(o,t=.005): # kelim tebal
    q=o.modifiers.new('s','SOLIDIFY'); q.thickness=t; q.offset=-1; q.use_rim_only=True; apply(o); o.data.shade_smooth()
for o in(leng,lt,badan,sel): bibir(o)
# kolar berdiri
def dekatberat(o,src):
    from mathutils.kdtree import KDTree
    A=berat(src); k=KDTree(len(src.data.vertices)); [k.insert(v.co,v.index) for v in src.data.vertices]; k.balance(); vg=[o.vertex_groups.new(name=b) for b in BN] if not o.vertex_groups else o.vertex_groups
    X=np.array([A[k.find(o.matrix_world@v.co)[1]] for v in o.data.vertices]); tulis(o,X); return o
nk=B['leher']; kol=loft('kolar',[ell((0,nk[1]+y,nk[2]+zz),a,b,'z',28,2.2,tilt=.28) for zz,a,b,y in((-.012,.090,.082,.004),(.012,.079,.073,.010),(.036,.074,.069,.015),(.046,.071,.066,.016),(.040,.067,.062,.016),(.0,.068,.062,.008))],GELAP,cap=False); kol.vertex_groups.clear(); A=np.zeros((len(kol.data.vertices),len(BN))); A[:,ix('dada')]=.75; A[:,ix('leher')]=.25; [kol.vertex_groups.new(name=b) for b in BN]; tulis(kol,A)
# logo dada kiri dan belakang, melekap pada kain
from mathutils.bvhtree import BVHTree
bv=BVHTree.FromObject(badan,bpy.context.evaluated_depsgraph_get())
def tampung(n,cx,cz,w,h,dy):
    V2=[];U=[];nx,nz=8,5
    for j in range(nz):
        for i in range(nx):
            u=i/(nx-1);v=j/(nz-1); x=cx+(u-.5)*w; y=bv.ray_cast(Vector((x,dy*.5,cz+(v-.5)*h)),Vector((0,-dy,0)))[0]; V2.append(y+Vector((0,dy*.0028,0))); U.append((1-u if dy>0 else u,v))
    F2=[(a,a+1,a+nx+1,a+nx) for j in range(nz-1) for i in range(nx-1) for a in(j*nx+i,)]; o=obj(n,V2,F2 if dy<0 else [f[::-1] for f in F2],LOGO); uv=o.data.uv_layers.new(name='UVMap')
    pos={tuple(round(q,5) for q in V2[i]):U[i] for i in range(len(V2))}
    for i,l in enumerate(o.data.loops): uv.data[i].uv=pos[tuple(round(q,5) for q in o.data.vertices[l.vertex_index].co)]
    if (o.data.polygons[0].normal.y>0)!=(dy>0): o.data.flip_normals()
    return dekatberat(o,badan)
logo=join([tampung('logo',-.078,.335,.085,.042,1),tampung('logo2',0,.330,.230,.100,-1)],'logo')
# ---------- kulit: kepala, lengan, tangan
BF=[list(f) for f in G['body']]; NBb=jiran(BF,nb)
kep=W[:,ix('kepala')]; leh=W[:,ix('leher')]
muka=[f for f in BF if (kep[f]+leh[f]).min()>.35 and P[f,2].min()>nk[2]-.02]
# buang rongga mulut dan dalam telinga yang tak nampak
kpl=buat('kepala',V,muka,W,KULIT)
Hc=V[np.nonzero(kep>.9)[0]]; hx0,hx1=Hc.min(0),Hc.max(0); print('kepala',hx0.round(3),hx1.round(3))
ey=[V[np.unique(np.concatenate(G[f'helper-{s}-eye']))] for s in 'lr']; ec=[(e.min(0)+e.max(0))/2 for e in ey]; er=float((ey[0].max(0)-ey[0].min(0))[0]/2); mls=V[np.unique(np.concatenate(G['helper-upper-teeth']))]; mz=float(mls[:,2].min()); my=float(mls[:,1].max()); print('mata',ec[0].round(3),er,'mulut',mz,my)
ca=kpl.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); kpl.data.color_attributes.active_color=ca
for v in kpl.data.vertices:
    c=v.co; k=np.array([1.,1.,1.]); br=0
    for e in ec:
        dx=(c.x-e[0]); t=dx*(1 if e[0]>0 else -1); zb=e[2]+er*1.55-.10*max(0,t)*1.2+.02*min(0,t); br=max(br,math.exp(-((c.z-zb)/.0042)**4)*sm(-.022,-.014,t)*sm(.031,.018,t)*(c.y>e[1]))
        q=((dx/(er*1.7))**2+((c.z-e[2])/(er*1.05))**2); k*=1-.22*math.exp(-q*1.4)*(c.y>e[1]-.01)
    k*=1-.86*br
    lb=math.exp(-((c.x/.026)**2+((c.z-mz)/.0085)**2)**1.6)*(c.y>my-.004); k*=np.array([1-.10*lb,1-.38*lb,1-.36*lb])
    jg=sm(mz+.02,mz-.012,c.z)*sm(.0,.05,c.y-hx0[1]-.06)*(1-lb); jg=max(jg,.8*math.exp(-((c.z-mz-.017)/.006)**2-(c.x/.026)**2)*(c.y>my-.01)); k*=1-.20*jg*(.8+.4*noise.noise(c*260))
    rb=sm(ec[0][2]+.045,ec[0][2]+.075,c.z+max(0,-(c.y-.03))*1.1); k*=1-.93*rb*(abs(c.x)>-1)
    ca.data[v.index].color=(*np.clip(k,0,1),1)
mt=[]
for e in ec:
    s=[]; 
    for i in range(9): a=math.pi*i/8; s.append(ell((e[0],e[1]+math.cos(a)*er,e[2]),max(math.sin(a)*er,.0002),max(math.sin(a)*er,.0002),n=16))
    mt.append(loft('bola',s,PUTIH,cap=False)); mt.append(loft('iris',[ell((e[0],e[1]+er*(1.0+q),e[2]-.0004),r,r,n=16) for q,r in((-.09,er*.46),(.012,er*.36),(.03,er*.12),(.032,.0002))],MATA,cap=False))
mata=satu('mata','kepala',mt)
fa=W[:,[ix(k+s) for k in('hasta','pusing','lengan') for s in('_L','_R')]].sum(1)
tk=buat('tangan_k',V,[f for f in BF if fa[f].min()>.25 and tg[f].min()<.8 and par(Vector(V[f].mean(0)))>.10],W,KULIT); tgn=buat('tangan',V+normal(V,BF)*.0012,[f for f in BF if tg[f].min()>.35],W,SARUNG)
# ---------- kasut
ks=[]
for s in 'LR':
    a=B['kaki_'+s]; tj=jt('toe1-1.'+s)-a; an=math.atan2(tj[0],tj[1])*.45; q=[]
    q.append(loft('ks',[ell((0,y,zz),x,b,n=18,p=2.7) for y,zz,x,b in((-.076,-.018,.020,.030),(-.066,-.008,.034,.048),(-.030,.000,.038,.058),(.010,-.004,.039,.054),(.045,-.018,.041,.040),(.095,-.032,.045,.029),(.140,-.040,.042,.023),(.170,-.045,.030,.017),(.184,-.050,.012,.009))],KASUT,sub=1))
    q.append(loft('tpk',[ell((0,y,zz),x,.0125,n=16,p=4.5) for y,x,zz in((-.084,.018,-.056),(-.074,.035,-.059),(-.02,.040,-.062),(.05,.044,-.062),(.110,.049,-.062),(.158,.041,-.060),(.186,.022,-.055),(.194,.008,-.052))],TAPAK,sub=1))
    q.append(loft('leher kasut',[ell((0,-.018,zz),x,b,'z',20) for zz,x,b in((.030,.040,.050),(.050,.043,.052),(.058,.041,.050),(.052,.036,.045),(.02,.034,.042))],GETAH,cap=False))
    for k in range(5): q.append(tube('tali',[(-.021,.030+k*.017,.022-k*.0085),(0,.032+k*.017,.031-k*.0095),(.021,.030+k*.017,.022-k*.0085)],.0026,TAPAK,5,3))
    for t in(-1,1): q.append(loft('jalur kasut',[ell((t*x,y,zz),.0035,.0048,n=6) for y,x,zz in((-.02,.0385,-.030),(.02,.0405,-.012),(.055,.0400,-.004))],TAPAK))
    q=join(q,'kk'); q.data.transform(Matrix.Translation(Vector(a))@Matrix.Rotation(-an,4,'Z')); q.vertex_groups.clear(); vg=[q.vertex_groups.new(name=x) for x in BN]; vg[ix('kaki_'+s)].add(range(len(q.data.vertices)),1,'REPLACE'); ks.append(q)
kasut=join(ks,'kasut')
# ---------- helmet muka terbuka
c=Vector((0,(hx0[1]+hx1[1])/2-.004,hx1[2]-.100)); rx,ry,rz=.123,.146,.126; zb=c.z-.088
def tepi(a): # a: sudut dari depan 0..pi -> tinggi tepi bawah
    f=float(sm(.98,1.28,a)); return (ec[0][2]+.036)*(1-f)+(zb-.022*float(sm(1.3,2.0,a))+.012*float(sm(2.3,3.1,a)))*f
def titik(a,zz,k=1.0):
    q=(zz-c.z)/(rz*k); r=math.sqrt(max(0,1-q*q)) if q>0 else 1-.22*q*q; s=1.0+.02*math.cos(2*a); return Vector((math.sin(a)*rx*k*r*s,c.y+math.cos(a)*ry*k*r,zz))
NA=72;NR=18
def cengkerang(k):
    R=[]
    for i in range(NA):
        a=-math.pi+2*math.pi*i/NA; t=tepi(abs(a)); top=c.z+rz*k; R.append([titik(a,t+(top-t)*(math.sin(math.pi/2*j/NR)) if j<NR else top-1e-5,k) for j in range(NR+1)])
    return R
Rl=cengkerang(1); Rd=cengkerang(.86)
hl=[loft('luar',Rl+[Rl[0]],HELMET,closed=False,cap=False),loft('dalam',Rd+[Rd[0]],GETAH,closed=False,cap=False)]
rl=[r[0].lerp(q[0],.45) for r,q in zip(Rl,Rd)]; hl.append(tube('getah tepi',rl+[rl[0]],.0098,GETAH,8,0,False))
def jalurh(a0,a1,w,m,e=.0012): # jalur hiasan dari dahi ke belakang
    R=[]
    for i in range(33):
        t=a0+(a1-a0)*i/32; R.append([Vector((u*w,c.y+math.cos(t)*(ry+e)*math.sqrt(1-(u*w/rx)**2),c.z+math.sin(t)*(rz+e)*math.sqrt(1-(u*w/rx)**2))) for u in(-1,-.5,0,.5,1)])
    return loft('jalur h',R,m,closed=False,cap=False)
hl+=[jalurh(.52,2.75,.015,GETAH),jalurh(.52,2.75,.0045,JALUR,.0022)]
for s in(-1,1): hl+=[lathe('engsel',[(0,.010),(.014,.009),(.018,.004),(.019,-.006)],GETAH,(s*(rx*1.0+.004),c.y+.052,ec[0][2]+.018),'x',20) if s>0 else lathe('engsel',[(0,-.010),(.014,-.009),(.018,-.004),(.019,.006)],GETAH,(s*(rx*1.0+.004),c.y+.052,ec[0][2]+.018),'x',20),box('lubang udara',(s*.046,c.y+.093,c.z+.081),(.026,.032,.007),GETAH,.002,rot=(-.66,s*.36,0)),tube('tali dagu',[(s*.104,c.y+.018,zb+.012),(s*.075,c.y+.034,mz-.052),(s*.035,c.y+.050,mz-.074),(0,c.y+.054,mz-.080)],.0062,GETAH,6,4)]
topi=satu('topi','kepala',hl)
zt,zv=ec[0][2]+.050,mz+.006; vs=[]
for i in range(9):
    zz=zt+(zv-zt)*i/8; r=[]
    for j in range(33): a=(-1+2*j/32)*(1.30-.10*(i/8)); p=titik(a,max(zz,c.z-.04),1.0); lk=.040*(abs(a)/1.3)**2.2*(i/8); k=1.055+.045*math.cos(a)*(1-.35*i/8); r.append(Vector((p.x*k,c.y+(p.y-c.y)*k+.006*math.cos(a)-.010*(i/8)**2*math.cos(a),zz+lk)))
    vs.append(r)
vis=loft('visor',vs,VISOR,closed=False,cap=False,solid=.002); vb=[r for r in(vs[0],vs[-1])]; visor=satu('visor','kepala',[vis,tube('bingkai',vs[0],.0032,GETAH,6,0),tube('bingkai2',vs[-1],.0022,GETAH,6,0)])
# ---------- lekuk kain digelapkan sedikit
for o in(badan,leng,lt,sel):
    ca=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color=ca; N=[[] for _ in o.data.vertices]
    for e in o.data.edges: a,b=e.vertices; N[a].append(b); N[b].append(a)
    q=np.array([sum(((o.data.vertices[j].co-v.co) for j in N[v.index]),Vector()).dot(v.normal)/max(1,len(N[v.index])) for v in o.data.vertices])
    for v in o.data.vertices: t=1-max(-.10,min(.42,q[v.index]*150)); ca.data[v.index].color=(t,t,t,1)
# ---------- rangka untuk eksport
ar=bpy.data.armatures.new('rangka'); ao=bpy.data.objects.new('rangka',ar); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active=ao; bpy.ops.object.mode_set(mode='EDIT')
for b in BN: e=ar.edit_bones.new(b); e.head=Vector(B[b]); e.tail=Vector(B[b])+Vector((0,0,.05))
bpy.ops.object.mode_set(mode='OBJECT')
q=kol.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); [setattr(x,'color',(1,1,1,1)) for x in q.data]; baj=join([badan,kol],'badan'); parts=[baj,leng,lt,sel,logo,kpl,mata,tk,tgn,kasut,topi,visor]
for o in parts:
    print(o.name,len(o.data.vertices),sum(len(p.vertices)-2 for p in o.data.polygons)); tulis(o,berat(o)); o.parent=ao; m=o.modifiers.new('a','ARMATURE'); m.object=ao
json.dump({k:[round(float(x),4) for x in(v[0],v[2],-v[1])] for k,v in HAND.items()},open(ROOT+'/models/rider_tangan.json','w'))
bpy.ops.export_scene.gltf(filepath=ROOT+'/models/rider.glb',export_format='GLB',export_apply=False,export_yup=True,export_animations=False,export_skins=True,export_vertex_color='ACTIVE',export_all_influences=False); print('eksport',tris())
if len(sys.argv)>2:
    lt.hide_render=tk.hide_render=True; ao.location.z=.885; bpy.context.view_layer.update()
    preview(sys.argv[2]+'a.png',(-1.3,3.4,1.25),(0,0,.86),res=(620,1000),lens=58); preview(sys.argv[2]+'c.png',(1.6,-3.1,1.3),(0,0,.86),res=(620,1000),lens=58); visor.hide_render=True; preview(sys.argv[2]+'b.png',(.34,.95,1.62),(0,.02,1.56),res=(620,1000),lens=70)
