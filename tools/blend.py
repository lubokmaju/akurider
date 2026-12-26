"""Alat bantu Blender: permukaan loft, tiub, putaran, eksport GLB."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
MATS={}
def mat(n,c=(.5,.5,.5),r=.5,m=0,e=0,coat=0):
    if n in MATS: return MATS[n]
    k=bpy.data.materials.new(n); k.use_nodes=True; b=k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.05
    MATS[n]=k; return k
def obj(n,V,F,m,smooth=True,sub=0,solid=0,mirror=False,bevel=0,crease=None):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V],[],F); me.validate()
    for x in(m if isinstance(m,list) else [m]): me.materials.append(x)
    o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth()
    def md(t,**k):
        q=o.modifiers.new(t,t)
        for a,b in k.items(): setattr(q,a,b)
    if mirror: md('MIRROR',use_axis=(True,False,False),use_clip=True)
    if solid: md('SOLIDIFY',thickness=solid,offset=-1)
    if bevel: md('BEVEL',width=bevel,segments=2,limit_method='ANGLE')
    if sub: md('SUBSURF',levels=sub,render_levels=sub)
    apply(o); return o
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
def loft(n,rings,m,closed=True,cap=True,**k):
    """rings: senarai gelang titik (bilangan sama)."""
    V=[];F=[];c=len(rings[0])
    for r in rings: V+=r
    for i in range(len(rings)-1):
        for j in range(c if closed else c-1): a=i*c+j;b=i*c+(j+1)%c; F.append((a,b,b+c,a+c))
    if cap and closed: F.append(tuple(range(c))); F.append(tuple(len(V)-c+j for j in range(c)))
    return obj(n,V,F,m,**k)
def ell(c,rx,rz,ax='y',n=12,p=2.0,tilt=0,ph=0):
    """gelang superelips pada satah berserenjang dengan ax"""
    o=[]
    for i in range(n):
        t=2*math.pi*(i+ph)/n; a=math.copysign(abs(math.cos(t))**(2/p),math.cos(t))*rx; b=math.copysign(abs(math.sin(t))**(2/p),math.sin(t))*rz
        v=Vector((a,0,b)) if ax=='y' else(Vector((a,b,0)) if ax=='z' else Vector((0,a,b)))
        if tilt: v=Matrix.Rotation(tilt,3,'X')@v
        o.append(Vector(c)+v)
    return o
def tube(n,pts,r,m,seg=8,smoothpath=4,cap=True):
    P=[Vector(p) for p in pts]; R=r if isinstance(r,(list,tuple)) else [r]*len(P)
    if smoothpath and len(P)>2:
        Q=[];S=[]
        for i in range(len(P)-1):
            a=P[max(i-1,0)];b=P[i];c=P[i+1];d=P[min(i+2,len(P)-1)]
            for k in range(smoothpath):
                t=k/smoothpath; Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)); S.append(R[i]+(R[i+1]-R[i])*t)
        Q.append(P[-1]); S.append(R[-1]); P,R=Q,S
    rings=[]; up=None
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
        if up is None: up=t.orthogonal().normalized()
        up=(up-t*up.dot(t)).normalized(); s=t.cross(up)
        rings.append([p+(up*math.cos(2*math.pi*j/seg)+s*math.sin(2*math.pi*j/seg))*R[i] for j in range(seg)])
    return loft(n,rings,m,cap=cap)
def lathe(n,prof,m,c=(0,0,0),axis='x',seg=32,**k):
    """prof: (jarak dari pusat, kedudukan sepanjang paksi)"""
    rings=[]
    for i in range(seg):
        t=2*math.pi*i/seg; q=[]
        for r,a in prof:
            v=(a,r*math.cos(t),r*math.sin(t)) if axis=='x' else((r*math.cos(t),a,r*math.sin(t)) if axis=='y' else(r*math.cos(t),r*math.sin(t),a)); q.append(Vector(c)+Vector(v))
        rings.append(q)
    rings.append(rings[0]); return loft(n,rings,m,closed=False,cap=False,**k)
def box(n,c,s,m,bevel=.01,rot=None,sub=0):
    x,y,z=[v/2 for v in s]; V=[Vector((a*x,b*y,d*z)) for a in(-1,1) for b in(-1,1) for d in(-1,1)]
    if rot: V=[Matrix.Rotation(rot[0],3,'X')@(Matrix.Rotation(rot[2],3,'Z')@(Matrix.Rotation(rot[1],3,'Y')@v)) for v in V]
    V=[v+Vector(c) for v in V]; return obj(n,V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,smooth=False,bevel=bevel,sub=sub)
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
def prisma(n,pts,x0,x1,m,bevel=.004):
    """kepingan rata bentuk bebas (y,z) antara x0..x1"""
    k=len(pts); V=[(x0,y,z) for y,z in pts]+[(x1,y,z) for y,z in pts]; return obj(n,V,[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m,smooth=False,bevel=bevel)
def spring(p0,p1,r,k0,m):
    a,b=Vector(p0),Vector(p1); t=(b-a).normalized(); u=t.orthogonal().normalized(); w=t.cross(u)
    return tube('spring',[a.lerp(b,k/72)+(u*math.cos(k*k0)+w*math.sin(k*k0))*r for k in range(73)],.0045,m,6,0)
def join(objs,n,origin=None):
    objs=[o for o in objs if o]
    with bpy.context.temp_override(active_object=objs[0],object=objs[0],selected_objects=objs,selected_editable_objects=objs): bpy.ops.object.join()
    o=objs[0]; o.name=n; o.data.name=n
    if origin is not None: o.data.transform(Matrix.Translation(-Vector(origin))); o.location=origin
    return o
def mirror(o):
    me=o.data.copy(); me.transform(Matrix.Scale(-1,4,(1,0,0))); me.flip_normals(); q=bpy.data.objects.new(o.name+'k',me); bpy.context.scene.collection.objects.link(q); return q
def tris(): return sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.type=='MESH')
def export(p): bpy.ops.export_scene.gltf(filepath=p,export_format='GLB',export_apply=True,export_yup=True,export_materials='EXPORT',export_animations=False); print('eksport',p,tris(),'segi tiga')
def preview(p,loc,look,res=(900,640),lens=50,world=(.75,.82,.9)):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=20; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=res
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(*world,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); c.data.lens=lens; c.location=loc; c.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.camera=c
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN')); l.data.energy=3.2; l.data.angle=.05; l.rotation_euler=(.7,.35,.5); s.collection.objects.link(l)
    f=bpy.data.meshes.new('f'); f.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]); f.materials.append(mat('lantai',(.3,.3,.3),.8)); fo=bpy.data.objects.new('f',f); s.collection.objects.link(fo)
    s.render.filepath=p; bpy.ops.render.render(write_still=True)
    for x in(c,l,fo): bpy.data.objects.remove(x)
