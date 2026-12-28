"""Schmiede im Burghof als Vergleichsszene. Aufruf: blender -b --python szene.py -- <Figuren> <PolyHaven> <Bildordner>"""
import bpy,sys,math,random,os,glob
from mathutils import Vector,Matrix
FI,PH,OUT=sys.argv[sys.argv.index('--')+1:][:3];random.seed(4)
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
sc=bpy.context.scene;col=sc.collection
def fig(n,ort,dreh):
    with bpy.data.libraries.load(f'{FI}/{n}.blend') as(a,z):z.objects=[x for x in a.objects if x not in('Plane','c','s')]
    e=bpy.data.objects.new(n,None);col.objects.link(e)
    L=[]
    for o in z.objects:
        if o:col.objects.link(o);L.append(o)
    return e,L
def gelt(L):
    """Endform festhalten"""
    dg=bpy.context.evaluated_depsgraph_get();R=[];H={}
    for o in L:
        if o.type=='EMPTY':H[o.name.split('.')[0]]=o.matrix_world.translation.copy()
        if o.type!='MESH':continue
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);q=bpy.data.objects.new('f_'+o.name,me);q.matrix_world=o.matrix_world.copy();R.append(q)
    for o in L:bpy.data.objects.remove(o)
    for q in R:col.objects.link(q)
    return R,H
def setz(R,ort,dreh):
    T=Matrix.Translation(ort)@Matrix.Rotation(dreh,4,'Z')
    for q in R:q.matrix_world=T@q.matrix_world
    return T
def ph(k,ort,dreh=(0,0,0),gr=1):
    v=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{PH}/{k}/{k}.gltf');n=[o for o in bpy.data.objects if o not in v]
    T=Matrix.Translation(ort)@Matrix.Rotation(dreh[2],4,'Z')@Matrix.Rotation(dreh[1],4,'Y')@Matrix.Rotation(dreh[0],4,'X')@Matrix.Scale(gr,4)
    for o in n:
        if o.parent is None:o.matrix_world=T@o.matrix_world
    return n
def mat(k,sk,relief=0,ton=(1,1,1)):
    v=set(bpy.data.objects);ma=set(bpy.data.materials);bpy.ops.import_scene.gltf(filepath=f'{PH}/{k}/{k}.gltf')
    for o in[o for o in bpy.data.objects if o not in v]:bpy.data.objects.remove(o)
    m=[x for x in bpy.data.materials if x not in ma][0];m.use_fake_user=True;t=m.node_tree;c=t.nodes.new('ShaderNodeTexCoord');q=t.nodes.new('ShaderNodeMapping');q.inputs['Scale'].default_value=(sk,sk,sk);t.links.new(c.outputs['Object'],q.inputs['Vector'])
    for n in t.nodes:
        if n.type=='TEX_IMAGE':n.projection='BOX';n.projection_blend=.2;t.links.new(q.outputs['Vector'],n.inputs['Vector'])
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');l=p.inputs['Base Color'].links
    if l and ton!=(1,1,1):
        so=l[0].from_socket;x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[6].default_value=(1,1,1,1);x.inputs[7].default_value=(*ton,1);t.links.new(so,x.inputs[6]);t.links.new(x.outputs[2],p.inputs['Base Color'])
    return m
def kasten(m,ort,g,dreh=(0,0,0),fase=.008):
    bpy.ops.mesh.primitive_cube_add(size=1,location=ort,rotation=dreh);o=bpy.context.object;o.scale=g;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);b=o.modifiers.new('b','BEVEL');b.width=fase;b.segments=2;return o
def glut(st,f):
    m=bpy.data.materials.new('glut');m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Emission Color'].default_value=(*f,1);p.inputs['Emission Strength'].default_value=st;p.inputs['Base Color'].default_value=(.02,.01,.01,1);return m
eis=bpy.data.materials.new('eisen');eis.use_nodes=True;p=eis.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.10,.095,.09,1);p.inputs['Metallic'].default_value=.9;p.inputs['Roughness'].default_value=.42
stein=mat('medieval_blocks_02',.36,0,(1,.93,.80));holz=mat('medieval_wood',.7);boden=mat('brown_mud_leaves_01',.42);
# Figuren
e,L=fig('schmied',0,0);rig=next(o for o in L if o.type=='ARMATURE');rig.hide_render=True
def hand(x):
    h=rig.pose.bones['hand_'+x];f=rig.pose.bones['middle_01_'+x];return rig.matrix_world@h.head.lerp(f.head,.9)
for f in range(1,61):sc.frame_set(f)
hr=hand('r');hl=hand('l');Mr=(rig.matrix_world@rig.pose.bones['hand_r'].matrix).copy()
e,L=fig('magd',0,0);bpy.context.view_layer.update();R,H=gelt(L);Tm=setz(R,(1.72,.95,0),-.55);mh=(Tm@H['hand_l']+Tm@H['hand_r'])/2
# Mauer aus Buckelquadern, Boden
from mathutils import noise
def sandstein(n,c):
    m=bpy.data.materials.new('sandstein%d'%n);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.92;k=t.nodes.new('ShaderNodeTexCoord')
    def no(sk,d):
        x=t.nodes.new('ShaderNodeTexNoise');x.inputs['Scale'].default_value=sk;x.inputs['Detail'].default_value=d;t.links.new(k.outputs['Object'],x.inputs['Vector']);return x
    a=no(3.2,10);r=t.nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=.30;e[1].position=.70;e[0].color=(*[q*.50 for q in c],1);e[1].color=(*[min(1,q*1.22) for q in c],1);z=e.new(.5);z.color=(*c,1);t.links.new(a.outputs['Fac'],r.inputs['Fac']);t.links.new(r.outputs['Color'],p.inputs['Base Color'])
    v=None
    for sk,st,ds in((14,.7,.03),(95,.5,.006)):
        x=no(sk,8);u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=st;u.inputs['Distance'].default_value=ds;t.links.new(x.outputs['Fac'],u.inputs['Height'])
        if v:t.links.new(v.outputs['Normal'],u.inputs['Normal'])
        v=u
    t.links.new(v.outputs['Normal'],p.inputs['Normal']);return m
SS=[sandstein(i,c) for i,c in enumerate(((.42,.34,.22),(.47,.38,.25),(.36,.30,.21),(.45,.33,.20)))]
import bmesh
def quader(x0,y,z0,b,h,seed,dreh=0):
    me=bpy.data.meshes.new('q');bm=bmesh.new();nx,nz=22,14;G=[]
    for iz in range(nz+1):
        for ix in range(nx+1):
            u,w=ix/nx,iz/nz;rx=min(u,1-u)*b;rz=min(w,1-w)*h;k=min(rx,rz);d=0 if k<.028 else min(1,(k-.028)/.05);X,Z=x0+u*b,z0+w*h
            q=d*(.055+.045*noise.noise(Vector((X*3.5,Z*3.5,seed)))+.022*noise.noise(Vector((X*11,Z*11,seed))))-.006*noise.noise(Vector((X*20,Z*20,seed)))
            if k<=0:q=-.03
            G.append(bm.verts.new((X,y-q,Z) if not dreh else (y+q,X,Z)))
    for iz in range(nz):
        for ix in range(nx):
            a=iz*(nx+1)+ix;bm.faces.new((G[a],G[a+1],G[a+nx+2],G[a+nx+1]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    for f in me.polygons:f.use_smooth=True
    o=bpy.data.objects.new('q',me);o.data.materials.append(random.choice(SS));col.objects.link(o)
fu=sandstein(9,(.30,.26,.19));kasten(fu,(0,2.6,2.4),(14,.88,5.8),fase=.01);kasten(fu,(-5.2,-1,2.4),(.88,8,5.8),fase=.01)
z=-.12
while z<5.1:
    h=random.uniform(.34,.52);x=-5+random.uniform(-.5,0)
    while x<6.6:b=random.uniform(.55,1.15);quader(x+.006,2.15,z+.006,b-.012,h-.012,random.random()*99);x+=b
    x=-5+random.uniform(0,.4)
    while x<2.1:b=random.uniform(.55,1.1);quader(x+.006,-4.75,z+.006,b-.012,h-.012,random.random()*99,1);x+=b
    z+=h
bpy.ops.mesh.primitive_grid_add(x_subdivisions=180,y_subdivisions=180,size=18);g=bpy.context.object;g.data.materials.append(boden)
for v in g.data.vertices:v.co.z=.035*noise.noise(v.co*1.3)+.018*noise.noise(v.co*4.5)
for q in g.data.polygons:q.use_smooth=True
# Schutzdach
for x,y in((-1.9,-.75),(2.55,-.75),(-1.9,1.9),(2.55,1.9)):kasten(holz,(x,y,1.35 if y<0 else 1.55),(.17,.17,2.7 if y<0 else 3.1),(0,0,random.uniform(-.1,.1)),.02)
kasten(holz,(.33,-.75,2.68),(4.9,.16,.18),fase=.02);kasten(holz,(.33,1.9,3.1),(4.9,.16,.18),fase=.02)
for i in range(21):kasten(holz,(-2.25+i*.247,.45,2.98+random.uniform(-.012,.012)),(.262,3.5,.035),(math.atan2(.42,2.8),random.uniform(-.02,.02),random.uniform(-.012,.012)))
# Esse mit Glut
kasten(SS[2],(-1.0,1.65,.42),(1.35,.95,.84),fase=.03);
for i in range(170):
    r=.30*math.sqrt(random.random());a=random.random()*6.28;h=random.random()**2
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=random.uniform(.022,.048),location=(-1+r*1.35*math.cos(a),1.55+r*math.sin(a),.87+.11*(1-r/.3)+random.uniform(-.015,.02)),rotation=(a,r*9,a));o=bpy.context.object
    o.data.materials.append(glut(16*h*(1-r/.36)+.15,(1,.20+.12*h,.025)) if random.random()<.72 else glut(0,(0,0,0)))
li=bpy.data.lights.new('esse','AREA');li.energy=70;li.color=(1,.42,.13);li.size=.55;lo=bpy.data.objects.new('esse',li);lo.location=(-1,1.5,1.12);lo.rotation_euler=(math.pi*.86,0,0);col.objects.link(lo)
# Amboss auf Stock, glühendes Eisen, Hammer, Zange
stiel=Vector((.22,-.50,.62)).normalized();s1=kasten(holz,hr+stiel*.10,(.030,.024,.46),fase=.012);s1.rotation_euler=stiel.to_track_quat('Z','Y').to_euler();k1=kasten(eis,hr+stiel*.33,(.062,.155,.062),fase=.012);k1.rotation_euler=stiel.to_track_quat('Z','Y').to_euler();bpy.context.view_layer.update()
rel=[(o,Mr.inverted()@o.matrix_world) for o in(s1,k1)]
def hammer():
    m=rig.matrix_world@rig.pose.bones['hand_r'].matrix
    for o,q in rel:o.matrix_world=m@q
for f in range(61,73):sc.frame_set(f)
hammer();bpy.context.view_layer.update();T=k1.matrix_world.translation.copy();ax,ay,top=T.x,T.y,T.z-.085;print('TREFFER',T,'HAND L',hand('l'))
st=ph('tree_stump_01',(ax,ay+.02,0));bpy.context.view_layer.update()
bb=[o.matrix_world@Vector(c) for o in st if o.type=='MESH' for c in o.bound_box];h0=max(v.z for v in bb);w0=max(v.x for v in bb)-min(v.x for v in bb);sh=top-.21;k=sh/h0;kw=.50/w0
for o in st:
    if o.parent is None:o.matrix_world=Matrix.Translation((ax,ay,0))@Matrix.Diagonal((kw,kw,k,1))@Matrix.Translation((-ax,-ay,0))@o.matrix_world
kasten(eis,(ax,ay,sh+.03),(.15,.15,.10),fase=.02);kasten(eis,(ax,ay,top-.055),(.24,.115,.11),fase=.014)
bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=.046,radius2=.012,depth=.17,location=(ax-.20,ay,top-.042),rotation=(0,-math.pi/2,0));bpy.context.object.data.materials.append(eis);bpy.ops.object.shade_smooth()
gl=kasten(glut(9,(1,.27,.04)),(ax+.02,ay,top+.011),(.20,.032,.022),(0,0,.35),.004)
hl=hand('l');q0=Vector((ax+.10,ay+.03,top+.014));d=q0-hl;zg=kasten(eis,hl+d*.40,(.016,.022,d.length*1.45),fase=.004);zg.rotation_euler=d.to_track_quat('Z','Y').to_euler()
fk=[]
gm=glut(60,(1,.5,.12))
for i in range(80):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=6,ring_count=4,radius=1,location=(0,0,-9));o=bpy.context.object;o.data.materials.append(gm);a=random.random()*6.28;v=random.uniform(.8,3.4);fk.append((o,Vector((math.cos(a)*v,math.sin(a)*v,random.uniform(.2,2.4))),random.uniform(.18,.62),random.uniform(.0014,.0030)))
def funken(f):
    t=((f-60-11)%23)/24
    for i,(o,v,le,ra) in enumerate(fk):
        if f<71 or t>le:o.location=(0,0,-9);continue
        p=Vector((ax,ay,top+.03))+v*t+Vector((0,0,-4.9*t*t));vv=v+Vector((0,0,-9.8*t));o.location=p;o.scale=(ra,ra,ra*(1+vv.length*1.5)*(1-t/le*.7));o.rotation_euler=vv.to_track_quat('Z','Y').to_euler()
# Hausrat
ph('wine_barrel_01',(2.15,1.72,0));ph('wine_barrel_01',(-2.9,1.55,0),(0,0,1));ph('wicker_basket_01',(mh.x+.0,mh.y,mh.z-.16),(0,0,.4),.8);ph('wooden_axe_02',(1.15,1.95,.9),(0,.2,1.3));ph('wooden_bowl_01',(2.15,1.70,.93));ph('cross_pein_hammer',(-.45,1.33,.86),(0,0,.5))
# Gras in Büscheln am Mauerfuß und im Vordergrund
gr=[o for o in ph('grass_medium_01',(0,0,-50)) if o.type=='MESH']
for i in range(210):
    q=random.choice(gr);o=bpy.data.objects.new('gras',q.data);col.objects.link(o)
    x,y=(random.uniform(-5,6),2.12-abs(random.gauss(0,.16))) if i<70 else (random.uniform(-5,6),random.uniform(-3.6,-1.5)) if i<175 else (random.uniform(2.4,6),random.uniform(-1.5,2))
    o.matrix_world=Matrix.Translation((x,y,-.01))@Matrix.Rotation(random.random()*6.28,4,'Z')@Matrix.Scale(random.uniform(.55,1.15),4)
# Licht: tiefe Nachmittagssonne über die Mauer
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;t=w.node_tree;bg=t.nodes['Background'];bg.inputs[0].default_value=(.42,.55,.78,1);bg.inputs[1].default_value=.55
so=bpy.data.lights.new('sonne','SUN');so.energy=4.2;so.angle=.012;so.color=(1,.80,.56);o=bpy.data.objects.new('sonne',so);o.rotation_euler=(math.radians(55),0,math.radians(38));col.objects.link(o)
ca=bpy.data.cameras.new('k');co=bpy.data.objects.new('k',ca);col.objects.link(co);sc.camera=co;ca.lens=38;ca.dof.use_dof=True;ca.dof.aperture_fstop=2.2
def kamera(u):
    u=u*u*(3-2*u);p=Vector((2.55,-3.35,1.30)).lerp(Vector((1.25,-2.75,1.52)),u);zi=Vector((.05,-.45,1.10)).lerp(Vector((.12,-.05,1.36)),u);co.location=p;co.rotation_euler=(zi-p).to_track_quat('-Z','Y').to_euler();ca.dof.focus_distance=(Vector((ax,ay+.25,1.2))-p).length
sc.render.engine='CYCLES';pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices()
for d in pr.devices:d.use=True
sc.cycles.device='GPU';sc.cycles.samples=int(os.environ.get('SPP','96'));sc.cycles.use_denoising=True;sc.cycles.sample_clamp_indirect=6;sc.render.resolution_x=int(os.environ.get('BR','1280'));sc.render.resolution_y=sc.render.resolution_x*9//16
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.35
sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=94
A,E=int(os.environ.get('VON','60')),int(os.environ.get('BIS','203'));NUR=[int(x) for x in os.environ.get('NUR','').split(',') if x];sc.render.use_persistent_data=True
bpy.context.scene.cycles.use_animated_seed=True;os.makedirs(OUT,exist_ok=True)
for f in range(73,A) if A>73 else []:sc.frame_set(f)
if A<73:
    for f in range(1,A):sc.frame_set(f)
for f in range(A,E+1):
    sc.frame_set(f)
    if NUR and f not in NUR:continue
    hammer();funken(f);kamera((f-60)/143);li.energy=70*(1+.22*noise.noise(Vector((f*.31,0,0)))+.12*noise.noise(Vector((f*.9,5,0))))
    sc.render.filepath=f'{OUT}/{f:04d}.jpg';bpy.ops.render.render(write_still=True)
