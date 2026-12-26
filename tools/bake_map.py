"""Bakar data Overture Maps (ODbL) menjadi peta permainan. BANDAR=kl (Bukit Bintang - KLCC) atau jb, ipoh, alor, kb, kt (pusat bandar masing-masing)."""
import json, math, collections, hashlib, sys, os
import numpy as np, shapely, mapbox_earcut as earcut
import pyarrow.parquet as pq
from shapely.geometry import box, LineString, Point, Polygon, MultiPolygon
from shapely.ops import unary_union, linemerge, substring
from shapely.strtree import STRtree
from PIL import Image
from scipy import ndimage as ndi
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/tools')
from bandar_cfg import KOD,C
JB=KOD=='jb'; BARU=KOD!='kl'; S=ROOT+'/'+C['src']; O=ROOT+'/'+C['data']; TG=C.get('tinggi',{})
LON,LAT=C['pusat']; KX=111320*math.cos(math.radians(LAT)); KZ=-110574
R=lambda n:pq.read_table(S+n+'.parquet').to_pylist() if os.path.exists(S+n+'.parquet') else []
P=lambda g:shapely.transform(g,lambda a:(a-[LON,LAT])*[KX,KZ])
geo=lambda r:P(shapely.from_wkb(r['geometry']))
name=lambda r:((r.get('names') or {}).get('primary') or '')
def rnd(*k): return int(hashlib.md5('|'.join(map(str,k)).encode()).hexdigest()[:8],16)/0xffffffff
polys=lambda g:[p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>.5] if not g.is_empty else []
AREA=box(-760,-1010,700,1010)

# ---------- bangunan
B=[]; braw=R('building'); parts=R('building_part'); byb=collections.defaultdict(list)
for q in parts: byb[q.get('building_id')].append(q)
braw=[r for r in braw if not any(geo(r).distance(Point(p))<3 for p in C.get('buangB',()))]
twins=None; canopy=[]
def height(r,g,cl):
    if TG.get(name(r)) and not r.get('has'): return TG[name(r)]
    for x,z,t in C.get('titik',[]):
        if g.contains(Point(x,z)): return t
    if r.get('height'): return float(r['height'])
    if r.get('num_floors'): return r['num_floors']*3.6+1.2
    a=g.area; h=rnd('h',r['id']); lim=5.2*math.sqrt(a)
    if C.get('rendah'): f=1+h if a<60 else 2+int(h*1.6) if a<420 else 3+int(h*h*3) if a<1100 else {'apartments':6+h*10,'hotel':8+h*7,'office':5+h*7,'retail':3+h*2,'commercial':3+h*4,'mosque':2.4,'school':3}.get(cl,2.5+h*h*4)
    elif a<60: f=1+h
    elif a<420: f=3+int(h*2.6)
    elif a<1100: f=4+int(h*h*9)
    else: f={'apartments':22+h*16,'hotel':16+h*14,'office':14+h*20,'commercial':7+h*13,'retail':6+h*3,'parking':6,'school':4,'mosque':3}.get(cl,5+h*h*16)
    return min(int(f)*3.6+1.2,lim)
def kind(cl,h,a,k):
    if cl=='parking': return 7
    if cl in('apartments','residential') and h>24: return 2
    if cl=='hotel' and h>24: return 6 if k<.5 else 1
    if cl=='retail' and a>1500: return 5
    if h<=22 and a<900 or C.get('rendah') and h<=18 and cl not in('retail','office','school','public','parking'): return 0
    if h>120: return 3 if k<.62 else (4 if k<.8 else 2)
    if h>45: return [3,4,2,6,1][int(k*4.99)]
    if a>2500 and h<45: return 5 if k<.6 else 4
    return [1,4,6,1][int(k*3.99)]
foot=[]
for r in braw:
    g=geo(r)
    if not g.intersects(AREA): continue
    n=name(r); cl=r.get('class') or r.get('subtype')
    if n=='Menara Berkembar Petronas': twins=g; continue
    if 'Menara Kuala Lumpur' in n or n in('KL Tower','Menara KL'): continue
    if g.contains(Point((101.7038-LON)*KX,(3.1528-LAT)*KZ)): continue
    ps=byb.get(r['id'],[])
    use=[(r,g)]
    if ps:
        pg=[(q,geo(q)) for q in ps]; cov=unary_union([x for _,x in pg]).area/max(g.area,1)
        use=[({**q,'class':cl,'names':r['names'],'has':1},x) for q,x in pg if q.get('height') or q.get('num_floors')]
        if cov<.85 or not use: use.append((r if not use else {**r,'height':min(r.get('height') or 18,18),'num_floors':None},g))
    for q,x in use:
        for p in polys(x):
            p=p.simplify(.35)
            if p.area<9: continue
            if cl=='roof':
                canopy.append(p); continue
            h=height(q,p,cl); m=float(q.get('min_height') or 0)
            if h-m<1.5: continue
            foot.append(p); k=rnd('k',q['id'])
            B.append({'h':round(h,1),'m':round(m,1),'k':kind(cl,h,p.area,k),'s':round(rnd('s',q['id']),3),'n':n,'p':p})
print('bangunan',len(B),'bumbung',len(canopy))
ftree=STRtree(foot)

# ---------- jalan
LANE=3.25; BIG={'motorway','trunk','primary','secondary'}
raw=[]
for r in R('segment'):
    if r.get('subtype')!='road': continue
    c=r['class']; sub=r.get('subclass')
    if c not in {'motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street','service'}: continue
    if c=='service' and sub in('parking_aisle','driveway','drive_through'): continue
    fl=[f for x in (r.get('road_flags') or []) for f in (x['values'] or [])]
    if 'is_tunnel' in fl and not r.get('level_rules') and c in('motorway','trunk'): continue
    if BARU and (name(r) in C.get('buang',()) or any(x['value']<0 for x in r.get('level_rules') or [])): continue # terowong bawah CIQ tidak dibuat
    L=geo(r)
    if not L.intersects(AREA) or L.length<4: continue
    ow=0
    for a in r.get('access_restrictions') or []:
        w=a.get('when') or {}
        if a.get('access_type')=='denied' and w.get('heading') and not w.get('mode'): ow=1 if w['heading']=='backward' else -1
    cn=sorted({(round(x['at'],6),x['connector_id']) for x in r['connectors']})
    if ow==-1: L=shapely.reverse(L); cn=sorted((round(1-a,6),i) for a,i in cn)
    lv=[(x['value'],[0,1] if x['between'] is None else ([1-x['between'][1],1-x['between'][0]] if ow==-1 else x['between'])) for x in r.get('level_rules') or []]
    for (a,i),(b,j) in zip(cn,cn[1:]):
        s=substring(L,a,b,normalized=True)
        if s.geom_type!='LineString' or s.length<.6: continue
        l=0
        for v,(u,w) in lv:
            if u-1e-6<=(a+b)/2<=w+1e-6: l=v
        cuts=[]
        for v,(u,w) in lv:                                   # aras yang mula di tengah ruas
            if v>0: cuts.append((max(a,u),min(b,w),v))
        raw.append(dict(a=i,b=j,g=s,c=c,n=C.get('nama',lambda n:n)(name(r)),ow=1 if ow else 0,lv=l,link=sub=='link',cuts=[((u-a)/(b-a),(w-a)/(b-a),v) for u,w,v in cuts if w-u>1e-5]))
raw=[e for e in raw if e['g'].intersects(AREA)]
if C.get('rendah'): # jambatan sungai kekal rata; hanya jejambat yang merentas jalan lain dinaikkan
    rt=STRtree([e['g'] for e in raw]); rata=0
    def merentas(e,g): return any(raw[j] is not e and not {raw[j]['a'],raw[j]['b']}&{e['a'],e['b']} and raw[j]['lv']<=0 and not raw[j]['cuts'] and raw[j]['g'].crosses(g) for j in rt.query(g))
    ubah=[]
    for e in raw:
        if e['lv']>0 and not merentas(e,e['g']): ubah.append((e,0,[]))
        elif e['cuts']: ubah.append((e,e['lv'],[q for q in e['cuts'] if merentas(e,substring(e['g'],q[0],q[1],normalized=True))]))
    for e,l,c in ubah: rata+=e['lv']!=l or e['cuts']!=c; e['lv']=l; e['cuts']=c
    print('jambatan rata',rata,'jejambat',sum(e['lv']>0 or bool(e['cuts']) for e in raw))
if C.get('sambung'):
    Y=C['sambung']; SP={}
    for k,(x,z,n) in Y['simpul'].items():
        p=Point(x,z); e=min((e for e in raw if e['n']==n and e['ow'] and e['g'].length>40),key=lambda e:e['g'].distance(p)); assert e['g'].distance(p)<12,(k,e['g'].distance(p)); d=e['g'].project(p); raw.remove(e)
        raw+= [dict(e,b=k,g=substring(e['g'],0,d),lv=0,cuts=[]),dict(e,a=k,g=substring(e['g'],d,e['g'].length),lv=0,cuts=[])]; SP[k]=e['g'].interpolate(d)
    for x,z,k in Y['buang']: raw.remove(min((e for e in raw if k in(e['a'],e['b'])),key=lambda e:e['g'].interpolate(.5,normalized=True).distance(Point(x,z))))
    hj={}
    for e in raw: hj[e['a']]=e['g'].coords[0]; hj[e['b']]=e['g'].coords[-1]
    cr=lambda q:q if isinstance(q,str) else min(hj,key=lambda k:math.dist(hj[k],q))
    for a,P0,b in Y['tambah']: a,b=cr(a),cr(b); raw.append(dict(a=a,b=b,g=LineString([hj[a],*P0,hj[b]]),c='unclassified',n='',ow=1,lv=0,link=False,cuts=[]))
# buang jalan yang terputus daripada rangkaian utama
par={}
def find(x):
    par.setdefault(x,x)
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
for e in raw: par[find(e['a'])]=find(e['b'])
main=collections.Counter(find(e['a']) for e in raw).most_common(1)[0][0]
raw=[e for e in raw if find(e['a'])==main]
# cantum simpul darjah dua
deg=collections.defaultdict(list)
for k,e in enumerate(raw): deg[e['a']].append(k); deg[e['b']].append(k)
alive=[True]*len(raw)
for v in list(deg):
    ks=[k for k in deg[v] if alive[k]]
    if len(ks)!=2 or ks[0]==ks[1]: continue
    e,f=raw[ks[0]],raw[ks[1]]
    if (e['c'],e['n'],e['ow'],e['lv'],e['link'])!=(f['c'],f['n'],f['ow'],f['lv'],f['link']) or e['cuts'] or f['cuts']: continue
    if e['ow']:
        if e['b']!=v: e,f=f,e
        if e['b']!=v or f['a']!=v: continue
        fg,fb=f['g'],f['b']; eg,ea=e['g'],e['a']
    else:
        eg,ea=(e['g'],e['a']) if e['b']==v else (shapely.reverse(e['g']),e['b'])
        fg,fb=(f['g'],f['b']) if f['a']==v else (shapely.reverse(f['g']),f['a'])
    if ea==fb: continue
    g=LineString(list(eg.coords)+list(fg.coords)[1:]); n=dict(e,a=ea,b=fb,g=g); alive[ks[0]]=alive[ks[1]]=False
    raw.append(n); alive.append(True); deg[ea].append(len(raw)-1); deg[fb].append(len(raw)-1)
E=[e for k,e in enumerate(raw) if alive[k]]
def lanes(e):
    c=e['c']
    if c=='service': return 1 if e['ow'] else 2
    if e['link']: return 2 if c in BIG else 1
    if e['ow']: return 3 if c in BIG else 2
    return 4 if c in BIG else 2
lt=STRtree([e['g'] for e in E])
# bangunan yang merentang di atas jalan (stesen monorel, jejantas) diangkat supaya jalan terbuka
atas=0
for k,f in enumerate(foot):
    if sum(E[i]['g'].intersection(f).length for i in lt.query(f) if E[i]['c']!='service' and E[i]['lv']<=0)>9:
        b=B[k]; b['m']=max(b['m'],7.2); b['h']=max(b['h'],b['m']+5); foot[k]=Polygon(); atas+=1
ftree=STRtree(foot); print('merentang jalan',atas)
for k,e in enumerate(E):
    n=lanes(e); lw=2.5 if e['c']=='service' else LANE; w=n*lw+(1.0 if e['c']!='service' else .4); g=e['g']
    ts=np.linspace(.08,.92,max(3,int(g.length/12))); ds=[];cl=[]
    for t in ts:
        p=g.interpolate(t,normalized=True); q=g.interpolate(min(1,t+.02),normalized=True); dx,dy=q.x-p.x,q.y-p.y; m=math.hypot(dx,dy) or 1; dx/=m;dy/=m
        near=[foot[i] for i in ftree.query(p.buffer(12)) if not foot[i].is_empty]
        if near and e['lv']<=0: ds.append(min(f.distance(p) for f in near))
        for j in lt.query(p.buffer(14)):
            f=E[j]
            if j==k or f['lv']!=e['lv'] or f['c']=='service': continue
            h=LineString([(p.x-dy*14,p.y+dx*14),(p.x+dy*14,p.y-dx*14)]).intersection(f['g'])
            if h.is_empty: continue
            h=h if h.geom_type=='Point' else h.geoms[0]; s=f['g'].project(h); u=f['g'].interpolate(min(s+1,f['g'].length)); v=f['g'].interpolate(max(s-1,0))
            ax,ay=u.x-v.x,u.y-v.y; mm=math.hypot(ax,ay) or 1
            if abs((ax*dx+ay*dy)/mm)>.92 and p.distance(h)>1: cl.append(p.distance(h))
    if ds: w=min(w,2*max(1.9,np.percentile(ds,25)-1.1))
    if cl and e['c']!='service': w=min(w,max(3.4,np.percentile(cl,30)-.5))
    e['nl']=max(1,min(n,int((w+.35)/2.75))) if e['c']!='service' else n
    if not e['ow'] and e['nl']%2 and e['nl']>1: e['nl']-=1
    e['w']=round(w,2)
ids={}
for e in E:
    for v in(e['a'],e['b']): ids.setdefault(v,len(ids))
npos={}
for e in E: npos[ids[e['a']]]=e['g'].coords[0]; npos[ids[e['b']]]=e['g'].coords[-1]
# ketinggian jejambat: aras 1 = 6.6 m, tanjakan 7.5%
STEP=4; H1=6.6; GR=.075; pts=[];link=collections.defaultdict(list);src=[]
NN=10**6
for k,e in enumerate(E):
    L=e['g'].length; m=max(1,round(L/STEP)); e['s']=np.linspace(0,1,m+1); keys=[(-1,ids[e['a']])]+[(k,i) for i in range(1,m)]+[(-1,ids[e['b']])]; e['keys']=keys
    for u,v in zip(keys,keys[1:]): link[u].append((v,L/m)); link[v].append((u,L/m))
    for t,key in zip(e['s'],keys):
        l=max([v for a,b,v in e['cuts'] if a+.02<=t<=b-.02] or [0]) if e['cuts'] else 0
        if l>0: src.append((-H1*min(l,2)*(1 if l<2 else .95),key))
import heapq
Y={};heapq.heapify(src)
while src:
    h,k=heapq.heappop(src); h=-h
    if Y.get(k,0)>=h: continue
    Y[k]=h
    for v,d in link[k]:
        if h-d*GR>max(.02,Y.get(v,0)): heapq.heappush(src,(-(h-d*GR),v))
edges=[]
for k,e in enumerate(E):
    g=e['g']; ys=[Y.get(q,0) for q in e['keys']]; up=max(ys)>.05
    if up: c=[(*g.interpolate(t,normalized=True).coords[0],y) for t,y in zip(e['s'],ys)]
    else: c=[(x,z,0) for x,z in g.simplify(.12).coords]
    e['up']=up; e['ys']=ys
    edges.append(dict(a=ids[e['a']],b=ids[e['b']],c={'motorway':5,'trunk':4,'primary':4,'secondary':3,'tertiary':2,'residential':1,'unclassified':1,'living_street':1,'service':0}[e['c']],n=e['n'],o=e['ow'],l=e['nl'],w=e['w'],u=int(up),p=[[round(x,2),round(z,2)]+([round(y,2)] if up else []) for x,z,y in c]))
print('simpul',len(npos),'ruas',len(edges),'km',round(sum(e['g'].length for e in E)/1000,1),'bertingkat',sum(x['u'] for x in edges))

# ---------- tanah
ground=[]
for e in E:
    g=e['g']
    if e['up']:                                              # bahagian rata sahaja
        k=[i for i,y in enumerate(e['ys']) if y<.6]
        for a in range(len(e['s'])-1):
            if e['ys'][a]<.6 and e['ys'][a+1]<.6: ground.append(substring(g,e['s'][a],e['s'][a+1],normalized=True).buffer(e['w']/2,cap_style='round',quad_segs=4))
    else: ground.append(g.buffer(e['w']/2,cap_style='round',quad_segs=6))
road=unary_union(ground).buffer(3.2,quad_segs=5).buffer(-3.2,quad_segs=5).simplify(.08)
allb=unary_union([b['p'] for b in B if b['m']<3]).buffer(0)
road=road.difference(allb.buffer(.4)).intersection(AREA.buffer(60))
road=unary_union([p for p in polys(road) if p.area>40])
land=AREA.buffer(60,join_style='mitre').difference(road)
laut=Polygon(); luarL=luarT=None
SUNGAI=bool(C.get('rendah'))
if JB or SUNGAI: # Selat Johor atau sungai: lubang pada tanah, dengan tembok tepi air
    oc=unary_union([shapely.make_valid(P(shapely.from_wkb(r['geometry']).intersection(box(LON-.05,LAT-.05,LON+.05,LAT+.05)))) for r in R('water') if (r['subtype']=='ocean' if JB else (r['subtype']=='river' or C.get('laut') and r['subtype']=='ocean') and 'Polygon' in shapely.from_wkb(r['geometry']).geom_type)])
    frm=AREA.buffer(58,join_style='mitre'); laut=oc.intersection(AREA.buffer(60,join_style='mitre')).difference(road.buffer(3.4)).difference(allb.buffer(2.5)).buffer(-3).buffer(3).simplify(.4)
    laut=unary_union([p for p in polys(laut) if p.area>900]); land=land.difference(laut)
    bx=box(-4500,-4500,4500,4500).difference(frm); luarL=oc.intersection(bx).simplify(2.5); luarT=bx.difference(luarL)
    print('laut',int(laut.area),'luar',int(luarL.area))
tiny=[p for p in polys(land) if p.area<14]; road=unary_union([road]+tiny); land=unary_union([p for p in polys(land) if p.area>=14])
walk=land.intersection(road.buffer(3.4)).buffer(-.05).buffer(.05)
water=unary_union([geo(r) for r in R('water') if r['subtype'] in('water','lake','pond','reservoir',*(()if SUNGAI else('river',))) or r.get('class') in('reflecting_pool','swimming_pool') if geo(r).geom_type.endswith('Polygon')]).intersection(land).difference(allb)
G=[geo(r) for r in R('land_use') if r.get('class') in('grass','park','garden','recreation_ground','cemetery','greenfield','species_management_area','pitch','playground')]+[geo(r) for r in R('land') if r['subtype'] in('forest','shrub')]
G=unary_union([g.buffer(0) for g in G if g.geom_type.endswith('Polygon')])
paths=unary_union([geo(r).buffer(1.3) for r in R('segment') if r.get('class') in('footway','path','pedestrian') and not r.get('level_rules')])
med=unary_union([p for p in polys(land) if p.area<1500 and p.intersection(allb).area<5 and (p.buffer(-7).is_empty)])
grass=unary_union([G,med.buffer(-.35)]).intersection(land).difference(unary_union([walk.difference(med),water,paths,allb])).buffer(-.1)
pave=land.difference(unary_union([walk,water,grass]))
def tri(g,dens=None):
    V=[];I=[];n=0
    for p in polys(g):
        p=p.simplify(.06); rs=[np.array(r.coords)[:-1] for r in [p.exterior]+list(p.interiors) if len(r.coords)>3]
        v=np.vstack(rs); i=earcut.triangulate_float64(v,np.cumsum([len(r) for r in rs]).astype(np.uint32)); V.append(v); I.append(i.astype(int)+n); n+=len(v)
    if not V: return dict(v=[],i=[])
    v=np.vstack(V); return dict(v=np.round(v*100).astype(int).ravel().tolist(),i=np.concatenate(I).tolist())
kerb=[]
frame=AREA.buffer(59).exterior
for p in polys(land):
    for r in [p.exterior]+list(p.interiors):
        c=np.array(r.simplify(.06).coords)
        if abs(c).max()>1065 and r.length>4000 : 
            pass
        kerb.append(np.round(c*100).astype(int).ravel().tolist())
print('segi tiga jalan',len(tri(road)['i'])//3,'rumput m2',int(grass.area),'air',int(water.area))

# ---------- tanda jalan, lampu, pokok, perabot
nodeE=collections.defaultdict(list)
for k,e in enumerate(edges): nodeE[e['a']].append(k); nodeE[e['b']].append(k)
clear={}
for v,ks in nodeE.items():
    big=[k for k in ks if edges[k]['c']>0]
    clear[v]=0 if len(big)<3 else max(edges[k]['w'] for k in big)/2+3.5
infra=R('infrastructure'); pt=lambda c:[geo(r) for r in infra if r.get('class')==c and geo(r).geom_type=='Point']
et=STRtree([e['g'] for e in E])
def near_edge(p,maxd=12,minc=0):
    best=None
    for i in et.query(p.buffer(maxd)):
        if edges[i]['c']<minc or edges[i]['u']: continue
        d=E[i]['g'].distance(p)
        if best is None or d<best[0]: best=(d,i)
    return best
def dirat(i,p):
    g=E[i]['g']; s=g.project(p); a=g.interpolate(max(0,s-1)); b=g.interpolate(min(g.length,s+1)); m=math.hypot(b.x-a.x,b.y-a.y) or 1; return (b.x-a.x)/m,(b.y-a.y)/m,g.interpolate(s)
zebra=[];seen=[]
for p in pt('crossing'):
    n=near_edge(p,8,1)
    if not n: continue
    dx,dz,q=dirat(n[1],p)
    if any(math.hypot(q.x-a,q.y-b)<7 for a,b in seen): continue
    seen.append((q.x,q.y)); zebra.append([round(q.x,2),round(q.y,2),round(math.atan2(dz,dx),3),edges[n[1]]['w']])
sig=[]
for p in pt('traffic_signals'):
    n=near_edge(p,14,1)
    if n: 
        dx,dz,q=dirat(n[1],p); sig.append([round(q.x,2),round(q.y,2),round(math.atan2(dz,dx),3),edges[n[1]]['w'],n[1]])
bus=[]
for p in pt('bus_stop'):
    n=near_edge(p,16,1)
    if n:
        dx,dz,q=dirat(n[1],p); s=1 if (p.x-q.x)*-dz+(p.y-q.y)*dx>0 else -1; o=edges[n[1]]['w']/2+2.1; c=Point(q.x-dz*s*o,q.y+dx*s*o)
        if c.distance(allb)>1 and not road.contains(c): bus.append([round(c.x,2),round(c.y,2),round(math.atan2(dz,dx),3),s])
lamps=[]
for k,e in enumerate(edges):
    if e['c']==0 or E[k]['g'].length<18: continue
    g=E[k]['g']; st=30 if e['c']>=2 else 36; m=int(g.length/st)
    for i in range(m):
        s=(i+.5)*g.length/m; p=g.interpolate(s); a=g.interpolate(max(0,s-1)); b=g.interpolate(min(g.length,s+1)); mm=math.hypot(b.x-a.x,b.y-a.y) or 1; dx,dz=(b.x-a.x)/mm,(b.y-a.y)/mm
        side=-1 if e['o'] or i%2 else 1
        for sd in (side,-side):
            o=e['w']/2+.55; x,z=p.x-dz*sd*o,p.y+dx*sd*o; y=float(np.interp(s/g.length,E[k]['s'],E[k]['ys']))
            q=Point(x,z)
            if e['u'] and y>.6: break
            if land.contains(q) and q.distance(allb)>.7 and all(math.hypot(x-l[0],z-l[1])>17 for l in lamps[-200:]):
                lamps.append([round(x,2),round(z,2),round(math.atan2(-dx*sd,dz*sd),3)]); break
trees=[]; tg=collections.defaultdict(list)
def addtree(x,z,sp,sc,mind):
    k=(int(x//12),int(z//12))
    for i in(-1,0,1):
        for j in(-1,0,1):
            for a,b in tg[(k[0]+i,k[1]+j)]:
                if math.hypot(a-x,b-z)<mind: return
    tg[k].append((x,z)); trees.append([round(x,1),round(z,1),sp,round(sc,2)])
q0=lambda x,z:land.contains(Point(x,z)) and allb.distance(Point(x,z))>2.4
for r in R('land'):
    if r['class']=='tree':
        p=geo(r)
        if AREA.contains(p) and q0(p.x,p.y): addtree(p.x,p.y,int(rnd(p.x)*2.2),.75+rnd(p.y)*.5,3)
rng=np.random.default_rng(7); big=G.intersection(AREA)
for x,z in rng.uniform([-760,-1010],[700,1010],(26000,2)):
    p=Point(x,z)
    if big.contains(p) and q0(x,z) and not walk.contains(p) and not paths.contains(p) and not water.contains(p): addtree(x,z,0 if rng.random()<.62 else (1 if rng.random()<.6 else 2),.8+rng.random()*.6,8.5)
for x,z in rng.uniform([-760,-1010],[700,1010],(5200,2)):
    if pave.contains(Point(x,z)) and allb.distance(Point(x,z))>5 and rng.random()<.6: addtree(x,z,int(rng.integers(0,3)),.6+rng.random()*.5,11)
for k,e in enumerate(edges):
    if e['c']<1 or e['u']: continue
    g=E[k]['g']; pal=rnd('pal',e['n'])<.35
    for sd in(-1,1):
        s=8+rnd(k,sd)*8
        while s<g.length-10:
            p=g.interpolate(s); a=g.interpolate(max(0,s-1)); b=g.interpolate(s+1); mm=math.hypot(b.x-a.x,b.y-a.y) or 1; dx,dz=(b.x-a.x)/mm,(b.y-a.y)/mm; o=e['w']/2+1.5; x,z=p.x-dz*sd*o,p.y+dx*sd*o
            if q0(x,z) and rnd('t',k,s,sd)<.72 and road.distance(Point(x,z))>.8: addtree(x,z,2 if pal else 1,.62+rnd(x,z)*.4,7.5)
            s+=13 if not pal else 10
print('pokok',len(trees),'lampu',len(lamps),'lintasan',len(zebra),'isyarat',len(sig),'bas',len(bus))
rail=[]
if JB: # dua landasan RTS bertingkat dari Bukit Chagar merentas selat
    for r in R('segment'):
        if r['subtype']=='rail' and 'Rapid Transit' in name(r) and geo(r).length>3000:
            l=geo(r).intersection(box(-400,-700,2100,1500)); l=max(getattr(l,'geoms',[l]),key=lambda q:q.length); c=list(l.simplify(.15).coords); c=c if c[0][1]<c[-1][1] else c[::-1]; rail.append([[round(x,2),round(z,2)] for x,z in c])
    rail=[[]]+rail
for r in R('segment'):
    if r.get('class')=='monorail':
        g=geo(r).intersection(AREA.buffer(300))
        for l in getattr(g,'geoms',[g]): rail.append([[round(x,2),round(z,2)] for x,z in l.coords])
stations=[]
for r in infra:
    if r.get('class') in('railway_station','subway_station') : 
        c=geo(r).centroid; stations.append([name(r),round(c.x,1),round(c.y,1)])
FOOD={'restaurant':'makan','casual_eatery':'makan','cafe':'kafe','coffee_shop':'kafe','fast_food_restaurant':'makan','dessert_shop':'kafe','bakery':'kafe','food_and_beverage_store':'runcit','convenience_store':'runcit','grocery_store':'runcit','pharmacy':'farmasi','hotel':'hotel','corporate_or_business_office':'pejabat','apartment_building':'rumah','place_of_worship':'ibadat','mosque':'surau','muslim_place_of_worship':'surau','gas_station':'minyak','flowers_and_gifts_shop':'bunga','electronics_store':'barang','clothing_store':'barang'}
if BARU: FOOD.update({**dict.fromkeys(['food_and_drink','food_truck_stand','food_court','asian_restaurant','eatery','ice_cream_shop','juice_bar','tea_house'],'makan'),**dict.fromkeys(['bank','bank_or_credit_union','school','place_of_learning','college_university','hospital','clinic','doctors_office','dental_clinic','government_office','professional_service','real_estate_service','legal_service','insurance_agency','travel_service','travel_agent','financial_service','specialized_medical_facility','healthcare_location','internal_medicine','dentist','b2b_service','media_service','accountant_or_bookkeeper','courier_service','shipping_delivery_service','employment_agency'],'pejabat'),**dict.fromkeys(['attorney_or_law_firm','education','specialty_school','diagnostics_imaging_or_lab_service','community_and_government','event_or_party_service','building_or_construction_service'],'pejabat'),**dict.fromkeys(['lodging','private_lodging'],'hotel'),**dict.fromkeys(['non_alcoholic_beverage_venue'],'kafe'),**dict.fromkeys(['personal_or_beauty_service','wellness_service','shopping','hardware_home_and_garden_store','automotive_service','personal_care_and_beauty_store','flowers_and_gifts_store','pharmacy_and_drug_store','rental_service','vision_or_eye_care_clinic'],'barang'),**dict.fromkeys(['beauty_salon','hair_salon','personal_service','spa','jewelry_store','shopping_mall','specialty_store','fashion_and_apparel_store','department_store','hardware_store','mobile_phone_store','books_music_and_video_store','eyewear_store','shoe_store','home_goods_store','sporting_goods_store','furniture_store','computer_store','printing_service','tailor','gym','auto_body_shop','automotive_repair','vehicle_service','second_hand_store','pet_store'],'barang')})
JR=15 if BARU else 26
poi=[]; cnt=collections.Counter(); used=collections.defaultdict(list)
for r in sorted(R('place'),key=lambda r:r['id']):
    c=r.get('basic_category'); 
    t=(r.get('names') or {}).get('primary') or ''
    k='surau' if any(w in t.lower() for w in('masjid','surau')) else FOOD.get(c)
    if not k: continue
    p=geo(r)
    if not AREA.buffer(-60).contains(p): continue
    n=near_edge(p,45,1)
    if not n: continue
    dx,dz,q=dirat(n[1],p); s=1 if (p.x-q.x)*-dz+(p.y-q.y)*dx>0 else -1; o=edges[n[1]]['w']/2-.9; x,z=q.x-dz*s*o,q.y+dx*s*o
    if any(math.hypot(x-a,z-b)<JR for a,b in used[k]): continue
    used[k].append((x,z)); cnt[k]+=1; poi.append([k,round(x,1),round(z,1),n[1],s,edges[n[1]]['n']])
print('poi',cnt)
tw=[]
if twins is not None:
    for er in(12,15,18,20):
        g=twins.buffer(-er); ps=sorted(polys(g),key=lambda p:-p.area)
        if len(ps)>=2: tw=[[round(p.centroid.x,1),round(p.centroid.y,1),round(p.area)] for p in ps[:4]]; print('menara',er,tw)
    print([ (round(x),round(z)) for x,z in twins.exterior.coords][::8])
# ---------- peta cahaya malam (RGB) dan oklusi (A), 1 m sepiksel
x0,z0,x1,z1=[int(v) for v in AREA.bounds]; W,Hh=x1-x0,z1-z0
from PIL import ImageDraw
im=Image.new('L',(W,Hh),0); hm=Image.new('F',(W,Hh),0.); d=ImageDraw.Draw(im); dh=ImageDraw.Draw(hm); shop=Image.new('L',(W,Hh),0); ds=ImageDraw.Draw(shop)
for b in B:
    if b['m']>4: continue
    q=[(x-x0,z-z0) for x,z in b['p'].exterior.coords]; d.polygon(q,fill=255); dh.polygon(q,fill=float(b['h'])); 
    ds.polygon(q,fill=255 if b['k'] in(0,5,1) else 90)
solid=np.array(im)>0; hh=np.array(hm); dist=ndi.distance_transform_edt(~solid)
ao=(1-.5*np.exp(-dist/3.2))*(1-.42*np.clip(ndi.gaussian_filter(np.minimum(hh,90.),14)/60,0,1)); ao[solid]=.35
light=np.zeros((Hh,W,3),np.float32)
yy,xx=np.mgrid[-26:27,-26:27]; pool=1/(1+((xx**2+yy**2)/52.))**2.0
for x,z,a in lamps:
    cx,cz=int(round(x+math.cos(a)*1.9))-x0,int(round(z+math.sin(a)*1.9))-z0; col=np.array([1,.74,.42] if rnd('c',x,z)<.55 else [.95,.92,.82])
    a0,a1,b0,b1=max(0,cz-26),min(Hh,cz+27),max(0,cx-26),min(W,cx+27)
    if a0>=a1 or b0>=b1: continue
    light[a0:a1,b0:b1]+=pool[a0-cz+26:a1-cz+26,b0-cx+26:b1-cx+26,None]*col*.8
sp=ndi.gaussian_filter((np.array(shop)/255.).astype(np.float32),5)*np.exp(-dist/9)
hue=np.stack([ndi.gaussian_filter(rng.random((Hh,W)).astype(np.float32),11) for _ in range(3)],-1); hue=(hue-hue.mean((0,1)))/hue.std((0,1))
light+=np.clip(sp[...,None]*(np.array([1.,.80,.62])+hue*.13)*1.15,0,None)
light[ndi.binary_erosion(solid,iterations=2)]=0
light=np.clip(light,0,2)/2
Image.fromarray(np.dstack([(np.sqrt(light)*255),(ao*255)]).astype(np.uint8),'RGBA').save(O+'cahaya.png')
if BARU: Image.open(O+'cahaya.png').save(O+'cahaya.webp',quality=88,exact=True)
def dump(n,o): json.dump(o,open(O+n+'.json','w'),separators=(',',':'),ensure_ascii=False,default=lambda v:v.item()); print(n,os.path.getsize(O+n+'.json')//1024,'KB')
dump('jalan',dict(nod=[[round(a,2),round(b,2)] for a,b in (npos[i] for i in range(len(npos)))],bersih=[round(clear[i],1) for i in range(len(npos))],ruas=edges))
pantai=[]
if JB or SUNGAI:
    fr=AREA.buffer(57,join_style='mitre')
    for p in polys(laut):
        for r in [p.exterior]+list(p.interiors):
            l=LineString(r.coords).intersection(fr); l=shapely.line_merge(l) if l.geom_type.startswith('Multi') else l
            for q in getattr(l,'geoms',[l]):
                if q.geom_type=='LineString' and q.length>3:
                    c=q.coords; mx,mz=(c[0][0]+c[1][0])/2,(c[0][1]+c[1][1])/2; dl=math.hypot(c[1][0]-c[0][0],c[1][1]-c[0][1]) or 1; kiri=Point(mx-(c[1][1]-c[0][1])/dl*.3,mz+(c[1][0]-c[0][0])/dl*.3); q=q if laut.contains(kiri) else q.reverse() # laut di kiri arah garis
                    pantai.append(np.round(np.array(q.coords)*100).astype(int).ravel().tolist())
dump('tanah',dict(**(dict(laut=tri(laut),luarLaut=tri(luarL),luarTanah=tri(luarT),pantai=pantai) if JB or SUNGAI else {}),jalan=tri(road),kaki=tri(walk),turap=tri(pave),rumput=tri(grass),air=tri(water),bebendul=kerb))
if C.get('warisan'):
    WR=[(had,nm,g) for jn,had,nm in C['warisan'] for g in [unary_union([LineString([c[:2] for c in e['p']]) for e in edges if e['n']==jn])] if not g.is_empty]
    if BARU and not JB: # data kadang menyatukan sebaris rumah kedai: pecahkan semula kepada lot selebar kira-kira 6 m
        pecah=[]
        for b in B:
            p=b['p']; gr=next((g for had,_,g in WR if p.distance(g)<had),None)
            if gr is None or b['n'] or b['m']>=1 or not 520<=p.area<4200 or p.area<.86*p.minimum_rotated_rectangle.area: pecah.append(b); continue
            c=list(p.minimum_rotated_rectangle.exterior.coords); i=min(range(4),key=lambda i:(round(gr.distance(LineString([c[i],c[i+1]]).interpolate(.5,normalized=True))),i)); a0,a1,d=np.array(c[i]),np.array(c[i+1]),np.array(c[(i+2)%4])-np.array(c[(i+1)%4]); n=max(1,round(float(np.hypot(*(a1-a0)))/6))
            for k in range(n):
                u,v=a0+(a1-a0)*k/n,a0+(a1-a0)*(k+1)/n; pt=Polygon([u,v,v+d,u+d]); q=p.intersection(pt); q=pt if q.area>.9*pt.area else q
                if q.geom_type!='Polygon' or q.area<25: continue
                nb=dict(b); nb['p']=q.simplify(.08); nb['s']=(b['s']*7.31+k*.377)%1; pecah.append(nb)
        print('lot dipecah',len(pecah)-len(B)); B=pecah
    for b in B:
        for had,nm,gr in WR:
            if (b['k']==0 or BARU and not JB) and not b['n'] and b['m']<1 and b['p'].area<(300 if JB else 520) and len(b['p'].exterior.coords)==5 and b['p'].distance(gr)<had: b['n']=nm; b['k']=0; b['h']=round(7.6+b['s']*1.5,1); break
        if BARU and not JB: continue
        for x,z,n2,t in C['bucu']:
            if b['p'].contains(Point(x,z)): b['n']=n2; b['h']=t
    if BARU and not JB:
        for b in B:
            if b['n'].startswith('Warisan') and b['p'].area>270 and not b['p'].buffer(-4.2).is_empty: b['n']='Warisan Bergerbang'; b['h']=13.2
        for x,z,n2,t in C['bucu']: # data tempat kadang jatuh di tepi bangunan: ambil yang terdekat
            b=min(B,key=lambda b:b['p'].distance(Point(x,z))+(0 if b['p'].area>12 else 99)); assert b['p'].distance(Point(x,z))<14,n2; b['n']=n2; b['h']=t; b['m']=0
    print('warisan',collections.Counter(b['n'] for b in B if b['n'] in {q[1] for q in WR}),[b['n'] for b in B if b['n'] in [q[2] for q in C['bucu']]])
dump('bangunan',dict(b=[[b['h'],b['m'],b['k'],b['s'],b['n'],[[round(x*100) for x in c] for c in (list(b['p'].exterior.coords)[:-1] if b['p'].exterior.is_ccw else list(b['p'].exterior.coords)[::-1][:-1])]] for b in B],bumbung=[[[round(v*100) for v in c] for c in p.simplify(.4).exterior.coords][:-1] for p in canopy if p.area>14]))
dump('perabot',dict(zebra=zebra,isyarat=sig,bas=bus,lampu=lamps,pokok=trees,rel=rail,stesen=stations,poi=poi,menara=tw,kawasan=[x0,z0,x1,z1]))
sky=[]
for r in R('skyline'):
    g=geo(r)
    if AREA.buffer(20).intersects(g): continue
    h=r.get('height') or (r.get('num_floors') or 0)*3.6
    for p in polys(g):
        if not h and p.area<700: continue
        hh=h or (10+rnd(r['id'])**2*22 if C.get('rendah') else 12+rnd(r['id'])*40)
        if hh<14: continue
        m=p.minimum_rotated_rectangle; c=list(m.exterior.coords); a=math.dist(c[0],c[1]); b=math.dist(c[1],c[2]); f=math.sqrt(p.area/max(m.area,1)); sky.append([round(m.centroid.x),round(m.centroid.y),round(a*f,1),round(b*f,1),round(math.atan2(c[1][1]-c[0][1],c[1][0]-c[0][0]),2),round(hh),name(r) if hh>200 else ''])
dump('langit',sky); print('kaki langit',len(sky),[s for s in sky if s[6]][:12])
