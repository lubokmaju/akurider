"""Muka bangunan KL: setiap jubin 4 petak x 4 tingkat dimodel dalam Blender dan dibakar kepada warna, normal dan topeng."""
import bpy, sys, math, random, os
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=ROOT+'/textures/muka/'; os.makedirs(T,exist_ok=True)
N=1024; which=[int(a) for a in sys.argv[1:]] or range(10)
mats={}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); mats.clear()
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=40; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=N; s.render.threads_mode='FIXED'; s.render.threads=1
    s.view_settings.view_transform='Standard'; s.cycles.max_bounces=3
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o; return s,o
# bahan: warna, kasar, jenis(0 dinding,1 cermin,2 lampu/papan), kotor
def mat(name,col,rough=.8,typ=0,grime=.0,metal=0):
    if name in mats: return mats[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0
    if grime:
        tc=nt.nodes.new('ShaderNodeNewGeometry'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1,.16); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=9
        r=nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.66; r.color_ramp.elements[0].color=(*[c*(1-grime) for c in col],1); r.color_ramp.elements[1].color=(*col,1)
        nt.links.new(tc.outputs['Position'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector']); nt.links.new(n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*col,1)
    m['typ']=typ; m['rough']=rough; m['metal']=metal; mats[name]=m; return m
objs=[]
def cube(x,y,z,w,d,h,m,wrap=True,bev=.0):
    """x lebar, z tinggi, y keluar (negatif ke kamera). Kedudukan ialah penjuru kiri bawah belakang."""
    for dx in((-1,0,1) if wrap else (0,)):
        for dz in((-1,0,1) if wrap else (0,)):
            X=x+dx*4*BW; Z=z+dz*4*FH
            if X>4*BW+1 or X+w<-1 or Z>4*FH+1 or Z+h<-1: continue
            V.extend([(X,y,Z),(X+w,y,Z),(X+w,y-d,Z),(X,y-d,Z),(X,y,Z+h),(X+w,y,Z+h),(X+w,y-d,Z+h),(X,y-d,Z+h)]); n=len(V)-8
            for f in((0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)): F.append(tuple(n+i for i in f)); M.append(m)
def build():
    ms=[];idx=[]
    for m in M:
        if m not in ms: ms.append(m)
        idx.append(ms.index(m))
    me=bpy.data.meshes.new('t'); me.from_pydata(V,[],F)
    for m in ms: me.materials.append(m)
    me.polygons.foreach_set('material_index',idx); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o)
R=random.Random(5)
BW=3.4; FH=3.6
conc=lambda k=0:mat('konkrit%d'%k,[(.60,.57,.52),(.52,.51,.49),(.68,.65,.58)][k],.88,0,.42)
def glass(x,z,w,h,y=.12,shade=None):
    s=R.random() if shade is None else shade
    cube(x,y+.01,z,w,.01,h,mat('cermin%d'%int(s*5),[(.10,.14,.17),(.14,.18,.20),(.19,.22,.23),(.08,.11,.13),(.16,.19,.19)][min(4,int(s*5))],.08,1))
def window(x,z,w,h,frame,cur=.35,panes=2,dep=.14):
    glass(x,z,w,h,dep)
    if R.random()<cur:
        c=R.choice([(.62,.58,.50),(.50,.54,.58),(.66,.62,.60),(.46,.38,.34)]); ww=w*R.choice([.35,.5,1]); cube(x if R.random()<.5 else x+w-ww,dep-.002,z,ww,.012,h*(1 if R.random()<.7 else .5),mat('langsir%.2f'%c[0],c,.35,1),bev=0)
    for i in range(panes+1): cube(x+i*w/panes-.025,dep,z,.05,.08,h,frame)
    cube(x,dep,z-.02,w,.09,.05,frame); cube(x,dep,z+h-.03,w,.09,.05,frame)
def ac(x,z):
    cube(x,0,z,.82,.32,.58,mat('ac',(.72,.72,.69),.6,0,.3)); cube(x+.08,-.32,z+.06,.46,.02,.46,mat('kipas',(.10,.10,.10),.7)); cube(x+.1,-.335,z+.27,.42,.012,.02,mat('ac',(.7,.7,.7)));
    cube(x-.04,0,z-.06,.9,.36,.05,mat('besi',(.25,.25,.25),.5)); cube(x+.3,0,z-1.3,.04,.05,1.3,mat('paip',(.75,.75,.72),.6))
def wall(holes,m,y0=0,th=.3):
    """dinding penuh dengan lubang tingkap setiap petak: holes(b,f)->senarai (x,z,w,h) dalam petak"""
    for f in range(4):
        for b in range(4):
            hs=sorted(holes(b,f)); X=b*BW; Z=f*FH; x=0
            for hx,hz,hw,hh in hs:
                cube(X+x,y0+th,Z,hx-x,th,FH,m,0); cube(X+hx,y0+th,Z,hw,th,hz,m,0); cube(X+hx,y0+th,Z+hz+hh,hw,th,FH-hz-hh,m,0); x=hx+hw
            cube(X+x,y0+th,Z,BW-x,th,FH,m,0)
def t0():   # rumah kedai: tingkap naco, papak, penghawa dingin
    m=mat('plaster',(.74,.70,.62),.9,0,.40); fr=mat('bingkai',(.80,.79,.74),.5)
    wall(lambda b,f:[(.35,1.0,2.7,1.65)],m)
    for f in range(4):
        cube(0,0,f*FH-.12,4*BW,.42,.16,conc(0)); 
        for b in range(4):
            x,z=b*BW,f*FH; window(x+.35,z+1.0,2.7,1.65,fr,.4,4)
            if R.random()<.5:
                for i in range(9): cube(x+.4,.02,z+1.08+i*.17,1.25,.05,.10,mat('naco',(.42,.52,.52),.25,0))
            if R.random()<.55: 
                for i in range(12): cube(x+.35+i*.24,-.03,z+1.0,.025,.03,1.65,mat('gril',(.86,.85,.80),.5))
            if R.random()<.55: ac(x+R.choice([.3,1.9]),z+.22)
        for b in range(0,4): cube(b*BW-.14,0,f*FH,.28,.18,FH,m)
def t1():   # hotel atau pejabat konkrit lama
    m=mat('batu',(.70,.62,.52),.9,0,.35); fr=mat('gelap',(.16,.15,.14),.4)
    wall(lambda b,f:[(.5,.85,2.4,1.9)],m)
    for f in range(4):
        cube(0,0,f*FH+.55,4*BW,.30,.18,conc(2)); cube(0,0,f*FH+2.85,4*BW,.16,.14,conc(2))
        for b in range(4): window(b*BW+.5,f*FH+.85,2.4,1.9,fr,.55,2); cube(b*BW-.16,0,f*FH,.32,.38,FH,conc(2))
def t2():   # kondo beranda
    m=mat('putih',(.82,.80,.76),.85,0,.26); fr=mat('alum',(.30,.31,.32),.4)
    for f in range(4):
        z=f*FH; cube(0,0,z-.1,4*BW,1.47,.2,m); 
        for b in range(4):
            x=b*BW; deep=b%2==0; y=.0 if deep else -1.0
            cube(x,.2+y*0,z,BW,.1,FH,mat('dalam',(.58,.55,.50),.9)); 
            if deep:
                window(x+.35,z+.12,2.7,2.55,fr,.5,3,.05); cube(x+.05,-1.42,z+.1,BW-.1,.03,1.0,mat('rel',(.35,.46,.50),.1,1)); cube(x+.05,-1.40,z+1.1,BW-.1,.06,.06,fr)
                if R.random()<.35: cube(x+.5,-1.1,z+1.2,1.4,.04,.75,mat('kain%d'%R.randint(0,3),R.choice([(.6,.2,.2),(.2,.35,.6),(.8,.75,.6),(.3,.5,.4)]),.9))
                if R.random()<.5: ac(x+2.3,z+.1)
            else:
                cube(x,-.95,z,BW,.55,1.0,m); cube(x,-.95,z+2.5,BW,.55,FH-2.5,m); cube(x,-.95,z,.4,.58,FH,m); cube(x+BW-.4,-.95,z,.4,.58,FH,m); window(x+.4,z+1.0,2.6,1.5,fr,.6,2,-1.2)
def t3():   # dinding kaca
    a=mat('mulion',(.42,.45,.48),.3,0,0,1); 
    for f in range(4):
        for b in range(8):
            x=b*BW/2; z=f*FH; glass(x,z+.85,BW/2,FH-.85,.02); cube(x,.03,z,BW/2,.02,.85,mat('spandrel%d'%(b*7%3),[(.12,.17,.21),(.14,.19,.23),(.11,.15,.19)][b*7%3],.15,0,0,1))
            cube(x-.03,0,z,.06,.16,FH,a)
        cube(0,0,f*FH+.82,4*BW,.07,.06,a); cube(0,0,f*FH-.03,4*BW,.07,.06,a)
def t4():   # jalur tingkap mendatar
    m=mat('panel',(.72,.72,.70),.45,0,.16); fr=mat('hitam',(.10,.10,.11),.4)
    for f in range(4):
        z=f*FH; cube(0,0,z,4*BW,.35,1.25,m); glass(0,z+1.25,4*BW,FH-1.25,.04,.2)
        for b in range(8):
            if R.random()<.5: cube(b*BW/2,.035,z+1.25+R.choice([.4,.9,1.4]),BW/2,.01,FH-1.25,mat('bidai',(.56,.56,.53),.4,1))
            cube(b*BW/2-.03,.02,z+1.25,.06,.10,FH-1.25,fr); cube(b*BW/2-.006,-.35,z,.012,.004,1.25,fr)
def t5():   # panel pusat beli-belah
    for f in range(4):
        for b in range(8):
            k=R.choice([0,0,1,2]); cube(b*BW/2+.015,0,f*FH/1+.015,BW/2-.03,.06+R.random()*.12,FH/2-.03,mat('klad%d'%k,[(.70,.69,.66),(.62,.61,.58),(.76,.74,.70)][k],.4,0,.1)); k=R.choice([0,1,2,2]); cube(b*BW/2+.015,0,(f+.5)*FH+.015,BW/2-.03,.06+R.random()*.12,FH/2-.03,mat('klad%d'%k,(.7,.7,.7),.4,0,.1))
    cube(0,.05,0,4*BW,.05,4*FH,mat('celah',(.06,.06,.07),.8))
def t6():   # sirip menegak hotel moden
    m=mat('sirip',(.80,.76,.68),.6,0,.12); fr=mat('gangsa',(.24,.18,.12),.4)
    for f in range(4):
        z=f*FH; cube(0,.0,z-.05,4*BW,.12,.55,mat('gelaprk',(.22,.20,.18),.5))
        for b in range(4): window(b*BW+.2,z+.5,BW-.4,FH-.6,fr,.5,2,.1)
    for i in range(12): cube(i*BW/3-.07,0,0,.14,.75,4*FH,m)
def t7():   # podium parkir
    m=conc(1)
    for f in range(4):
        z=f*FH; cube(0,0,z,4*BW,.3,1.15,m); cube(0,2.5,z,4*BW,.1,FH,mat('gelapdalam',(.05,.05,.055),.9)); cube(0,2.4,z+FH-.3,4*BW,2.4,.3,m)
        for b in range(4):
            cube(b*BW-.2,.4,z,.4,.5,FH,m); 
            if b%2: 
                for i in range(9): cube(b*BW+.2,.0,z+1.2+i*.26,BW-.4,.12,.06,mat('ram',(.55,.56,.56),.4))
        cube(.8+f*2.7,1.6,z+FH-.5,1.4,.12,.07,mat('kalimantang',(1,1,.95),.5,2))
def rak(x,y,z,w,h,rows,m0):
    cube(x,y,z,w,.02,h,m0,0)
    for j in range(rows):
        zz=z+.12+j*h/rows; cube(x,y-.02,zz-.04,w,.25,.03,mat('papanrak',(.50,.45,.38),.6,1),0); q=x+.03
        while q<x+w-.12:
            ww=R.uniform(.05,.15); k=R.randint(0,8); c=[(.55,.28,.22),(.62,.54,.36),(.30,.40,.44),(.66,.64,.58),(.34,.42,.32),(.44,.36,.30),(.56,.42,.30),(.24,.27,.34),(.70,.66,.52)][k]; cube(q,y-.04,zz,ww,.12,R.uniform(.5,.85)*(h/rows-.06),mat('stok%d'%k,c,.5,1),0); q+=ww+R.uniform(0,.05)
def shopwin(x,z,w,h,k):
    if k%4==0: rak(x,.62,z,w,h,6,mat('dinding0',(.60,.52,.40),.4,1))
    elif k%4==1:
        cube(x,.62,z,w,.02,h,mat('dinding1',(.42,.40,.37),.3,1),0)
        for i in range(3): cube(x+.3+i*w/3,.6,z+.1,.34,.05,1.0,mat('baju%d'%i,[(.30,.24,.22),(.55,.50,.42),(.25,.30,.36)][i],.5,1),0); cube(x+.38+i*w/3,.6,z+1.1,.18,.05,.5,mat('patung',(.62,.58,.52),.4,1),0)
    elif k%4==2: glass(x,z,w,h,.6,.1); cube(x+.1,.6,z+.3,w-.2,.02,.9,mat('kaunter',(.38,.27,.18),.4,1),0); cube(x+.2,.6,z+1.7,w-.4,.02,.5,mat('menu',(.75,.62,.42),.4,1),0)
    else: glass(x,z,w,h,.6,.35)
def t8():   # tingkat bawah moden: kaca kedai setinggi 4.5 m (satu tingkat jubin = 4.5 m)
    st=mat('batugelap',(.24,.23,.22),.35,0,.1); st2=mat('batucerah',(.66,.63,.58),.4,0,.1)
    for f in range(4):
        z=f*FH; s=st if f%2 else st2
        cube(0,.6,z+2.75,4*BW,.6,.85,s)
        for b in range(4):
            x=b*BW; cube(x-.22,.6,z,.44,.7,FH,s); shopwin(x+.22,z+.1,BW-.44,2.65,b*3+f*2)
            for i in range(3): cube(x+.22+i*(BW-.44)/2-.025,.58,z,.05,.06,2.75,mat('fr',(.08,.08,.08),.3))
            cube(x+.5,.2,z+2.68,BW-1,.05,.05,mat('ledj',(1,.93,.8),.5,2))
def t9():   # kaki lima rumah kedai: tiang, pintu gulung, pintu lipat, kedai terbuka
    m=mat('plaster2',(.72,.68,.60),.9,0,.5)
    for f in range(4):
        z=f*FH; cube(0,2.35,z,4*BW,.05,FH,mat('dalamgelap',(.16,.14,.12),.9)); cube(0,2.3,z-.05,4*BW,2.3,.12,mat('lantai',(.42,.24,.18),.7)); cube(0,.0,z+2.85,4*BW,.3,.75,m); cube(0,2.3,z+2.8,4*BW,2.3,.1,m)
        for b in range(4):
            x=b*BW; cube(x-.24,0,z,.48,.48,FH,m); k=R.random()
            if k<.38:
                for i in range(17): cube(x+.3,2.2,z+i*.165,BW-.6,.05+.02*(i%2),.15,mat('gulung%d'%(b%3),[(.45,.47,.48),(.28,.38,.46),(.50,.42,.30)][b%3],.45,0,.25,0))
            elif k<.75:
                rak(x+.3,2.25,z,BW-.6,2.7,6,mat('kedaiterang',(.66,.55,.40),.5,1))
            else: shopwin2(x+.3,z)
            cube(x+1.0,1.0,z+2.70,1.3,.1,.05,mat('kalimantang',(1,1,.95),.5,2))
def shopwin2(x,z):
    cube(x,2.2,z,BW-.6,.02,2.7,mat('cermin1',(.14,.18,.2),.08,1)); 
    for i in range(4): cube(x+i*(BW-.6)/3-.03,2.17,z,.06,.06,2.7,mat('bingkai',(.8,.79,.74),.5))
for t in which:
    s,cam=reset(); V,F,M=[],[],[]; R.seed(11+t); BW,FH=(3.4,3.6)
    globals()['t%d'%t](); 
    cube(-1,3,-1,4*BW+2,.1,4*FH+2,mat('belakang',(.05,.05,.05),.9),0); build()
    cam.location=(2*BW,-20,2*FH); cam.rotation_euler=(math.pi/2,0,0); cam.data.ortho_scale=4*BW; s.render.pixel_aspect_y=1
    # jubin 13.6 x 14.4 m: regang piksel supaya memenuhi segi empat sama
    s.render.resolution_y=int(round(N*4*FH/(4*BW)))
    if s.render.resolution_y>N: cam.data.sensor_fit='HORIZONTAL'
    p=T+'%d'%t
    def shoot(sfx,smp): 
        s.cycles.samples=smp; s.render.image_settings.file_format='PNG'; s.render.filepath=p+sfx+'.png'; bpy.ops.render.render(write_still=True)
    shoot('_w',28)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=0; s.cycles.use_denoising=False; s.view_settings.view_transform='Raw'
    for m in list(mats.values()):                              # normal
        nt=m.node_tree; nt.nodes.clear(); g=nt.nodes.new('ShaderNodeNewGeometry'); a=nt.nodes.new('ShaderNodeVectorMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=(.5,-.5,.5); a.inputs[2].default_value=(.5,.5,.5); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(g.outputs['Normal'],a.inputs[0]); nt.links.new(a.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0])
    shoot('_n',6)
    for m in list(mats.values()):                              # topeng: R cermin/lampu, G kasar, B logam
        nt=m.node_tree; nt.nodes.clear(); e=nt.nodes.new('ShaderNodeEmission'); o=nt.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value=({0:0,1:.5,2:1}[m['typ']],m['rough'],m['metal'],1); nt.links.new(e.outputs[0],o.inputs[0])
    shoot('_t',6); print('siap',t,flush=True)
