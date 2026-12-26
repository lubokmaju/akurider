"""Kereta trafik: badan loft + tekstur unjuran. Setiap jenis satu jejaring, satu set tekstur."""
import sys,os,math; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from blend import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TX=ROOT+'/textures/kereta/'; os.makedirs(TX,exist_ok=True)
# stesen: y, atas, belt, lebar badan, lebar atas  (rumah hijau bila atas>belt+.1)
K={
'hatch':dict(L=3.9,W=1.72,ax=(1.24,-1.23),r=.295,st=[(1.93,.60,.58,.58,.50),(1.88,.70,.66,.72,.62),(1.70,.80,.75,.82,.70),(1.30,.90,.84,.86,.74),(.98,.97,.90,.86,.74),(.42,1.38,.95,.86,.58),(.10,1.49,.97,.86,.57),(-.60,1.52,.99,.86,.57),(-1.20,1.49,1.01,.86,.55),(-1.62,1.38,1.03,.84,.53),(-1.86,.98,.92,.80,.66),(-1.94,.72,.70,.70,.62)],win=[(.80,1.02),(.33,1.36),(-.10,1.425),(-1.10,1.42),(-1.48,1.34),(-1.62,1.08)],pil=(-.02,-.92,-1.30),lampu='mata',warna=1),
'sedan':dict(L=4.33,W=1.69,ax=(1.35,-1.15),r=.295,st=[(2.14,.58,.56,.56,.48),(2.09,.68,.64,.70,.60),(1.90,.76,.72,.80,.70),(1.40,.86,.81,.845,.74),(.98,.92,.87,.845,.74),(.36,1.34,.91,.845,.56),(.02,1.45,.93,.845,.55),(-.60,1.47,.95,.845,.55),(-.98,1.40,.96,.845,.55),(-1.52,1.03,.97,.84,.68),(-2.00,1.00,.95,.80,.68),(-2.14,.88,.84,.72,.62),(-2.17,.62,.60,.66,.58)],win=[(.80,.96),(.30,1.32),(-.08,1.385),(-.70,1.39),(-1.02,1.30),(-1.36,1.03)],pil=(-.10,-.92,-1.5),lampu='tajam',warna=1),
'suv':dict(L=4.4,W=1.80,ax=(1.36,-1.30),r=.345,st=[(2.16,.68,.66,.62,.54),(2.12,.84,.78,.78,.68),(1.95,.98,.92,.87,.76),(1.40,1.06,1.00,.90,.80),(1.05,1.10,1.03,.90,.80),(.50,1.50,1.07,.90,.63),(.15,1.64,1.09,.90,.62),(-.80,1.67,1.11,.90,.62),(-1.50,1.62,1.13,.90,.60),(-1.95,1.42,1.14,.88,.60),(-2.14,1.05,1.00,.84,.70),(-2.20,.78,.76,.76,.68)],win=[(.88,1.14),(.42,1.48),(.0,1.565),(-1.30,1.565),(-1.72,1.47),(-1.86,1.20)],pil=(-.05,-1.02,-1.44),lampu='nipis',warna=1),
'mpv':dict(L=4.42,W=1.73,ax=(1.42,-1.36),r=.30,st=[(2.16,.62,.60,.58,.50),(2.11,.74,.70,.74,.64),(1.92,.86,.81,.84,.72),(1.52,.97,.92,.865,.74),(1.24,1.03,.95,.865,.74),(.52,1.50,.99,.865,.60),(.18,1.60,1.00,.865,.59),(-.90,1.63,1.03,.865,.59),(-1.60,1.59,1.05,.865,.58),(-1.98,1.48,1.06,.85,.57),(-2.15,1.02,.98,.82,.68),(-2.21,.74,.72,.72,.64)],win=[(1.02,1.06),(.42,1.46),(.05,1.53),(-1.45,1.53),(-1.82,1.44),(-1.95,1.12)],pil=(.12,-.85,-1.5),lampu='mata',warna=1),
'van':dict(L=4.84,W=1.72,ax=(1.42,-1.45),r=.32,st=[(2.38,.66,.64,.70,.62),(2.36,.98,.94,.80,.74),(2.26,1.16,1.12,.84,.78),(1.98,1.40,1.17,.86,.74),(1.50,1.86,1.19,.86,.68),(1.20,1.96,1.20,.86,.68),(-.50,1.99,1.20,.86,.69),(-2.0,1.98,1.20,.86,.69),(-2.32,1.92,1.20,.85,.68),(-2.40,1.30,1.16,.84,.76),(-2.42,.80,.78,.80,.74)],win=[(1.92,1.26),(1.42,1.80),(1.18,1.85),(-2.10,1.85),(-2.20,1.80),(-2.20,1.26)],pil=(1.02,-.35,-1.35),lampu='van',warna=1),
}
S=1024
K['bas']=dict(L=11.4,W=2.5,H=3.3,X=1.4,ax=(2.95,-2.75),r=.48,st=[(5.62,.70,.68,1.10,1.00),(5.60,1.05,1.0,1.20,1.12),(5.52,1.35,1.30,1.24,1.14),(5.42,2.95,1.32,1.25,1.08),(5.20,3.12,1.33,1.25,1.08),(-5.40,3.12,1.33,1.25,1.08),(-5.60,3.02,1.33,1.24,1.06),(-5.68,1.30,1.28,1.22,1.12),(-5.70,.80,.78,1.18,1.08)],win=[(5.15,1.45),(5.10,2.70),(4.9,2.76),(-5.2,2.76),(-5.3,2.70),(-5.3,1.45)],pil=(3.7,2.0,.3,-1.4,-3.1),lampu='van',warna=1)
K['lori']=dict(L=6.1,W=2.0,H=3.3,X=1.4,ax=(2.05,-1.55),r=.40,st=[(3.02,.72,.70,.80,.72),(3.00,1.05,1.0,.92,.84),(2.90,1.30,1.25,.96,.86),(2.55,2.10,1.28,.97,.80),(2.30,2.20,1.29,.97,.80),(1.50,2.20,1.29,.97,.80),(1.40,2.16,1.29,.96,.78),(1.36,.80,.78,.80,.70),(1.22,.80,.78,.80,.70),(1.18,2.95,2.90,1.03,1.0),(1.0,3.0,2.95,1.05,1.02),(-2.9,3.0,2.95,1.05,1.02),(-3.03,2.98,2.93,1.04,1.0),(-3.05,.80,.78,1.0,.9)],win=[(2.72,1.40),(2.45,1.98),(2.3,2.04),(1.62,2.04),(1.60,2.0),(1.60,1.40)],pil=(9,),lampu='van',warna=1)
HH,XX=2.1,1.
def lerp(st,y,k):
    for a,b in zip(st,st[1:]):
        if b[0]<=y<=a[0]: t=(a[0]-y)/(a[0]-b[0]); t=t*t*(3-2*t) if 0 else t; return a[k]+(b[k]-a[k])*t
    return st[0][k] if y>st[0][0] else st[-1][k]
def make(n,c):
    global HH,XX; HH,XX=c.get('H',2.1),c.get('X',1.)
    reset(); st=c['st']; PA=mat('kereta',(.8,.8,.8),.3); D=mat('gelap',(.02,.02,.02),.9); ys=[]
    for a,b in zip(st,st[1:]):
        m=max(1,round((a[0]-b[0])/.27)); ys+=[a[0]+(b[0]-a[0])*k/m for k in range(m)]
    ys.append(st[-1][0]); rg=[]
    for y in ys:
        top,be,w,wt=[lerp(st,y,k) for k in(1,2,3,4)]; e=min(1,max(0,(abs(y)-c['L']/2+.55)/.55)); zb=.20+.10*e; gh=top-be>.1
        h=[(0,zb),(w*.80,zb),(w*.965,zb+.05),(w*1.0,zb+(be-zb)*.42),(w*1.0,zb+(be-zb)*.66),(w*.985,be-.05),(w*.955,be+.004)]
        if gh: h+=[(w*.955+(wt+.055-w*.955)*.5,be+(top-.09-be)*.52),(wt+.045,top-.085),(wt*.93,top-.022),(wt*.55,top-.002),(0,top+.004)]
        else: h+=[(w*.955+(wt-w*.955)*.35,be+(top-be)*.45),(wt*1.0,be+(top-be)*.8),(wt*.8,top),(wt*.45,top+.012),(0,top+.017)]
        rg.append([Vector((x,y,z)) for x,z in h]+[Vector((-x,y,z)) for x,z in h[-2:0:-1]])
    b=loft('b',rg,[PA,D],sub=1)
    for y in c['ax']:
        bpy.ops.mesh.primitive_cylinder_add(vertices=28,radius=c['r']+.052,depth=3,location=(0,y,c['r']+.012),rotation=(0,math.pi/2,0)); cy=bpy.context.object; cy.data.materials.append(D); m=b.modifiers.new('x','BOOLEAN'); m.object=cy; m.operation='DIFFERENCE'; m.solver='EXACT'; apply(b); bpy.data.objects.remove(cy)
        # panel dalam gelap supaya tidak tembus
        for s in(-1,1): pass
    inner=box('dalam',(0,0,.50),(c['W']*.62,c['L']*.88,.5),D,0)
    P=[b,inner]
    for s in(-1,1): P.append(loft('cermin',[ell((s*(c['W']/2+q),c['win'][0][0]-.10,c['win'][0][1]+.06),.075*k,.055*k,'x',12,3) for q,k in((-.03,.55),(.05,1),(.13,.95),(.155,.5))],PA))
    W=[]; r=c['r']
    for y in c['ax']:
        for s in(-1,1):
            x=s*(c['W']/2-.115); g=lambda q:[(a,s*b) for a,b in q]
            W+=[lathe('ty',g([(r*.62,.085),(r*.70,.105),(r*.93,.100),(r,.075),(r,-.075),(r*.93,-.10),(r*.6,-.10)]),mat('tayar',(.03,.03,.03),.9),(x,y,r),seg=16),lathe('rm',g([(0,.070),(r*.16,.072),(r*.2,.055),(r*.55,.075),(r*.62,.092),(r*.64,.085)]),mat('rim',(.7,.7,.7),.3,1),(x,y,r),seg=12)]
    o=join(P,'k'); me=o.data; uv=me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]; L=c['L']+.1
    for f in me.polygons:
        q=f.normal; dark=f.material_index==1 or me.materials[f.material_index].name=='gelap'; ax=max(range(3),key=lambda k:abs(q[k])*(1.0,1.25,1.0)[k])
        for li in f.loop_indices:
            v=me.vertices[me.loops[li].vertex_index].co
            if dark: u=(.995,.005)
            elif ax==0: u=((v.y+L/2)/L*.98+.01,1-(HH-v.z)/HH*.42-.005)
            elif ax==2: u=((v.y+L/2)/L*.98+.01,.56-(v.x+XX)/(2*XX)*.40+.0)
            else: u=(((XX-v.x) if q.y>0 else (v.x+XX))/(2*XX)*.30+(.01 if q.y>0 else .34),(v.z/HH)*.15*1.0+.0 if 0 else v.z/HH*.155+.0)
            uv.data[li].uv=u
    w=join(W,'r'); uw=w.data.uv_layers.new(name='UVMap')
    for f in w.data.polygons:
        t=w.data.materials[f.material_index].name=='tayar'
        for li in f.loop_indices:
            v=w.data.vertices[w.data.loops[li].vertex_index].co; y=c['ax'][0] if v.y>0 else c['ax'][1]; dy,dz=(v.y-y)/r,(v.z-r)/r; uw.data[li].uv=(.83+dy*.14,.080+dz*.075)
    o=join([o,w],n); me=o.data; me.materials.clear(); me.materials.append(PA)
    for f in me.polygons: f.material_index=0
    paint(n,c,L); return o
def paint(n,c,L):
    A=2; Z=S*A; col=Image.new('RGBA',(Z,Z),(205,205,205,255)); sf=Image.new('RGB',(Z,Z),(0,70,30)); d=ImageDraw.Draw(col); e=ImageDraw.Draw(sf)
    sx=lambda y,z:(((y+L/2)/L*.98+.01)*Z,((HH-z)/HH*.42+.005)*Z); tp=lambda y,x:(((y+L/2)/L*.98+.01)*Z,(1-.56+(x+XX)/(2*XX)*.40)*Z)
    fr=lambda o:(lambda x,z:(((x+XX)/(2*XX)*.30+o)*Z,(1-z/HH*.155)*Z)); F,Rr=fr(.01),fr(.34)
    G=(20,25,30,0);GS=(0,12,0);BK=(16,16,17,0);BS=(0,150,0)
    def pg(p,cc,ss): d.polygon(p,fill=cc); e.polygon(p,fill=ss)
    def ln(p,w=.010,cc=(40,40,42,120)): d.line(p,fill=cc,width=max(2,int(w*Z/L)),joint='curve')
    st=c['st']; w=c['win']; bel=lambda y:lerp(st,y,2)
    # sisi
    pg([sx(-L/2-1,0),sx(L/2+1,0),sx(L/2+1,.27),sx(-L/2-1,.27)],BK,BS)
    big=[(w[0][0]+.10,w[0][1]-.035)]+[(a,b+.030) for a,b in w[1:-1]]+[(w[-1][0]-.06,w[-1][1]-.03)]+[(w[-1][0]-.02,bel(w[-1][0])+.02)]; low=[(y,bel(y)+.022) for y in [w[-1][0]+(w[0][0]-w[-1][0])*k/8 for k in range(9)]]
    pg([sx(*p) for p in big+low],BK,(0,110,0)); pg([sx(*p) for p in w+[(y,z+.02) for y,z in low[:]]],G,GS)
    for q in c['pil']:
        if q>8: continue
        z1=max(b for a,b in w)+.05; pg([sx(q-.045,bel(q)),sx(q+.045,bel(q)),sx(q+.035,z1),sx(q-.055,z1)],BK,(0,70,0))
    f0=w[0][0]+.02; r0=c['ax'][1]+c['r']+.13
    for q in(() if n in('bas','lori') else (f0,c['pil'][0],max(c['pil'][1],r0-.05))): ln([sx(q,bel(q)-.01),sx(q-.01,.62),sx(q+.02,.34)])
    ln([sx(f0+.02,.34),sx(r0,.34)]); ln([sx(c['L']/2-.35,.60),sx(-c['L']/2+.35,.66)],.008,(150,150,150,235))
    for q in(() if n in('bas','lori') else (c['pil'][0]+.16,max(c['pil'][1],r0-.05)+.16)): d.rounded_rectangle([*sx(q-.02,bel(q)-.105),*sx(q+.17,bel(q)-.14)][:2]+[*sx(q+.17,bel(q)-.145)],radius=6,fill=(150,150,150,235))
    # atas: cermin depan dan belakang
    def scr(y0,y1,x0,x1,m=.0): return [tp(y0,-x0),tp(y0,x0),tp(y1,x1),tp(y1,-x1)]
    rf=[s for s in st if s[1]-s[2]>.3]; ty,ry=rf[0][0],rf[-1][0]; i0=max(1,st.index(rf[0])); cow=st[i0-1]; pg(scr(cow[0]-.02,ty-.03,cow[4]+.02,rf[0][4]+.055),BK,BS); pg(scr(cow[0]-.09,ty+.01,cow[4]-.05,rf[0][4]+.0),G,GS)
    j=st.index(rf[-1]); bk=st[min(j+1,len(st)-1)]
    if n not in('van','bas','lori'): pg(scr(bk[0]+.02,ry+.0,min(bk[4],.62)+.02,rf[-1][4]+.05),BK,BS); pg(scr(bk[0]+.08,ry-.04,min(bk[4],.62)-.05,rf[-1][4]-.01),G,GS)
    for s in(-1,1): ln([tp(cow[0]+.0,s*(cow[4]-.02)),tp(st[2][0]-.02,s*(st[2][4]-.06))])
    ln([tp(st[2][0]+.06,-st[2][4]+.05),tp(st[2][0]+.06,st[2][4]-.05)])
    # depan
    be=st[1][2]; hz=st[2][2]
    pg([F(-1,0),F(1,0),F(1,.30),F(-1,.30)],BK,BS); wd=c['W']/2
    pg([F(-.44,.32),F(.44,.32),F(.36,.46),F(-.36,.46)],BK,BS)
    gz=be-.10; pg([F(-.40,gz-.05),F(.40,gz-.05),F(.44,gz+.03),F(-.44,gz+.03)],BK,BS); d.line([F(-.42,gz),F(.42,gz)],fill=(190,190,190,0),width=6); d.ellipse([F(-.05,gz+.04)[0],F(0,gz+.045)[1],F(.05,0)[0],F(0,gz-.055)[1]],fill=(200,200,205,0))
    for s in(-1,1):
        q={'mata':[(.44,gz-.03),(.74,gz-.02),(.80,gz+.10),(.72,gz+.12),(.46,gz+.05)],'tajam':[(.44,gz-.05),(.70,gz-.03),(.78,gz+.07),(.60,gz+.07),(.46,gz+.03)],'nipis':[(.42,gz),(.76,gz+.02),(.84,gz+.09),(.60,gz+.09),(.44,gz+.06)],'van':[(.46,gz-.18),(.78,gz-.18),(.80,gz+.02),(.72,gz+.10),(.50,gz+.02)]}[c['lampu']]
        pg([F(s*a,b) for a,b in q],(225,230,235,0),(255,20,0)); m=[sum(v[i] for v in q)/5 for i in(0,1)]; x,y=F(s*m[0],m[1]); d.ellipse([x-13,y-13,x+13,y+13],fill=(120,125,130,0)); pg([F(s*.58,.36),F(s*.72,.36),F(s*.72,.43),F(s*.58,.44)],BK,BS)
        yy=c['L']/2-.06; pg([sx(yy,q[1][1]),sx(yy,q[2][1]),sx(yy-.24,q[2][1]+.03),sx(yy-.16,q[1][1]+.03)],(225,230,235,0),(255,20,0))
    if n=='bas': pg([F(-1.1,1.30),F(1.1,1.30),F(1.0,2.68),F(-1.0,2.68)],G,GS); pg([F(-.8,2.74),F(.8,2.74),F(.8,2.98),F(-.8,2.98)],(255,150,30,0),(255,60,0))
    if n=='lori': pg([F(-.84,1.36),F(.84,1.36),F(.74,2.06),F(-.74,2.06)],G,GS); pg([sx(1.0,.85),sx(-2.95,.85),sx(-2.95,2.85),sx(1.0,2.85)],(222,222,218,0),(0,110,0)); pg([Rr(-1,.9),Rr(1,.9),Rr(1,2.9),Rr(-1,2.9)],(205,206,204,0),(0,110,0)); d.line([Rr(0,.9),Rr(0,2.9)],fill=(90,90,90,0),width=6)
    if n=='van': pg([F(-.70,1.22),F(.70,1.22),F(.64,1.80),F(-.64,1.80)],G,GS)
    d.rectangle([F(-.26,0)[0],F(0,.60)[1],F(.26,0)[0],F(0,.48)[1]],fill=(14,14,15,0)); e.rectangle([F(-.26,0)[0],F(0,.60)[1],F(.26,0)[0],F(0,.48)[1]],fill=(0,120,0))
    # belakang
    pg([Rr(-1,0),Rr(1,0),Rr(1,.33),Rr(-1,.33)],BK,BS); bz=st[-2][2]; hi=n in('hatch','suv','mpv','van','bas')
    if hi: zt=rf[-1][1]; pg([Rr(-.68,bz+.10),Rr(.68,bz+.10),Rr(.58,zt-.10),Rr(-.58,zt-.10)],BK,BS); pg([Rr(-.62,bz+.14),Rr(.62,bz+.14),Rr(.53,zt-.14),Rr(-.53,zt-.14)],G,GS)
    for s in(-1,1):
        q=[(.60,bz-.12),(.84,bz-.10),(.84,bz+.10),(.66,bz+.06)] if not hi else [(.62,bz-.14),(.85,bz-.12),(.85,bz+.16),(.70,bz+.14)]
        if n=='van': q=[(.70,.72),(.85,.72),(.85,1.12),(.72,1.12)]
        pg([Rr(s*a,b) for a,b in q],(150,8,10,0),(128,30,0)); d.polygon([Rr(s*(a*.92+.06),b*.5+q[0][1]*.5) for a,b in q],fill=(210,205,200,0)); yy=-c['L']/2+.04; pg([sx(yy,q[0][1]),sx(yy,q[2][1]),sx(yy+.17,q[2][1]),sx(yy+.10,q[0][1])],(150,8,10,0),(128,30,0))
    pz=.62 if n!='sedan' else .70; d.rectangle([Rr(-.26,0)[0],Rr(0,pz+.06)[1],Rr(.26,0)[0],Rr(0,pz-.06)[1]],fill=(14,14,15,0)); fo=ImageFont.truetype('DejaVuSans-Bold.ttf',int(.085/HH*.155*Z*1.15)) if 1 else None
    for T,z,t in((F,.54,'VJR 2027'),(Rr,pz,'VJR 2027')): x,y=T(0,z); im=Image.new('L',(200,40),0); ImageDraw.Draw(im).text((100,20),t,font=ImageFont.truetype('DejaVuSans-Bold.ttf',30),fill=255,anchor='mm'); h=int(.095/HH*.155*Z); ww=int(.46/(2*XX)*.30*Z); im=im.resize((ww,h)); col.paste((235,235,235,0),(int(x-ww/2),int(y-h/2)),im)
    # roda dan gelap
    cx,cy=.83*Z,(1-.080)*Z; R=.14*Z; Ry=.075*Z; box_=lambda k:[cx-R*k,cy-Ry*k,cx+R*k,cy+Ry*k]
    d.rectangle([.66*Z,(1-.165)*Z,Z,Z],fill=(20,20,21,0)); e.rectangle([.66*Z,(1-.165)*Z,Z,Z],fill=(0,225,0)); d.ellipse(box_(.64),fill=(58,60,62,0)); 
    for k in range(5):
        a=2*math.pi*k/5+.3; q=[(cx+R*r*math.cos(a+t),cy+Ry*r*math.sin(a+t)) for r,t in((.10,-.6),(.62,-.17),(.62,.17),(.10,.6))]; d.polygon(q,fill=(178,180,184,0)); e.polygon(q,fill=(0,80,200))
    for q in(.63,): d.ellipse(box_(q),outline=(180,182,185,0),width=10)
    d.ellipse(box_(.12),fill=(150,152,155,0)); d.rectangle([.985*Z,.985*Z,Z,Z],fill=(8,8,8,0)); e.rectangle([.985*Z,.985*Z,Z,Z],fill=(0,240,0))
    w3=col.convert('RGB').resize((S,S),Image.BOX); w3.putalpha(col.getchannel('A').resize((S,S),Image.BOX)); w3.save(TX+n+'_w.png'); sf.resize((S,S),Image.BOX).save(TX+n+'_p.png')
if __name__=='__main__':
    for n in (sys.argv[2:] or K):
        o=make(n,K[n]); export(ROOT+'/models/%s.glb'%n)
        m=MATS['kereta']; nt=m.node_tree; b=nt.nodes['Principled BSDF']; i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(TX+n+'_w.png'); i.image.alpha_mode='CHANNEL_PACKED'; mx=nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[2].default_value=(.75,.08,.06,1); nt.links.new(i.outputs[0],mx.inputs[1]); nt.links.new(i.outputs[1],mx.inputs[0]); nt.links.new(mx.outputs[0],b.inputs['Base Color'])
        q0=max(1,K[n]['L']/4.8); preview(sys.argv[1]+n+'.png',(4.2*q0,4.9*q0,1.9*q0),(0,.1,.65*q0),(640,420),52); 
        q=bpy.data.objects
        for w in list(bpy.data.worlds): bpy.data.worlds.remove(w)
        preview(sys.argv[1]+n+'_b.png',(-4.2*q0,-4.9*q0,1.9*q0),(0,-.1,.65*q0),(640,420),52)
