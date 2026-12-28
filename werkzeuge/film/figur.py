"""Mittelalterliche Figur aus dem CC0-Grundmodell von MakeHuman (MPFB). Kleidung aus eigenen Schnitten.
Aufruf: blender -b --python figur.py -- <mpfb-data> <Ausgabeordner> <name>"""
import bpy,sys,os,math,random,bmesh
from mathutils import Vector,noise,Matrix
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
D,Z,N=sys.argv[sys.argv.index('--')+1:][:3]
F={'schmied':dict(g=1,alter=.62,musk=.85,gew=.62,gr=.55,haut='middleage_caucasian_male',haar='short04',gugel=(.10,.12,.075),tunika=(.20,.13,.08),hose=(.10,.085,.07),schurz=(.13,.07,.035),saum=.60,weite=.22,haubschnitt=lambda h,y:[(Vector((0,y-.082,h*.955)),Vector((0,-1,-.62))),(Vector((0,0,h*.868)),Vector((0,0,-1)))],pose=[('spine_01',(0,-.16,1)),('spine_03',(0,-.26,1)),('neck_01',(0,-.45,1)),('head',(0,-.35,1)),('upperarm_r',(-.42,-.55,.12)),('lowerarm_r',(.10,-.62,.78)),('upperarm_l',(.28,-.35,-.9)),('lowerarm_l',(-.22,-.95,-.05)),('thigh_l',(.12,-.16,-1)),('thigh_r',(-.12,.10,-1))],schlag=[('spine_01',(0,-.22,1)),('spine_03',(.05,-.42,1)),('neck_01',(0,-.55,1)),('head',(0,-.50,1)),('upperarm_r',(-.12,-.62,-.62)),('lowerarm_r',(.26,-.95,-.12)),('upperarm_l',(.28,-.35,-.9)),('lowerarm_l',(-.22,-.95,-.05)),('thigh_l',(.12,-.16,-1)),('thigh_r',(-.12,.10,-1))]),
'magd':dict(g=0,alter=.5,musk=.5,gew=.55,gr=.45,haut='young_caucasian_female',haar=None,faust=48,gugel=(.58,.53,.43),tunika=(.09,.13,.19),hose=(.3,.27,.22),schurz=(.62,.57,.47),saum=.14,weite=.42,haubschnitt=lambda h,y:[(Vector((0,y-.088,h*.955)),Vector((0,-1,-.62))),(Vector((0,0,h*.835)),Vector((0,0,-1)))],pose=[('spine_03',(0,-.08,1)),('head',(.12,-.18,1)),('upperarm_r',(-.22,-.15,-1)),('lowerarm_r',(.45,-1,-.12)),('upperarm_l',(.22,-.15,-1)),('lowerarm_l',(-.45,-1,-.12)),('thigh_l',(.05,-.22,-1))])}[N]
bpy.ops.wm.read_factory_settings(use_empty=True) if False else None
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
mac=dict(gender=F['g'],age=F['alter'],muscle=F['musk'],weight=F['gew'],proportions=.6,height=F['gr'],cupsize=.15,firmness=.5,race=dict(asian=0,caucasian=1,african=0))
b=H.create_human(macro_detail_dict=mac,scale=.1);b.name=N
gr=[g.name for g in b.vertex_groups if 'elper' in g.name or g.name in('body','Skirt','skirt')];print('GRUPPEN',gr)
rig=H.add_builtin_rig(b,'game_engine')
H.set_character_skin(f"{D}/skins/{F['haut']}/{F['haut']}.mhmat",b,skin_type='GAMEENGINE')
for t,p in(('Eyes','eyes/high-poly/high-poly'),('Eyebrows','eyebrows/eyebrow001/eyebrow001'),('Eyelashes','eyelashes/eyelashes01/eyelashes01'),('Hair',f"hair/{F['haar']}/{F['haar']}")):
    if t=='Hair' and not F['haar']:continue
    try:H.add_mhclo_asset(f'{D}/{p}.mhclo',b,asset_type=t,subdiv_levels=0,material_type='GAMEENGINE' if t!='Eyes' else 'MAKESKIN')
    except Exception as e:print('ASSET',t,repr(e)[:200])
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
def koord():
    # Koordinaten mit allen Formschlüsseln
    b2=b.data.shape_keys
    if not b2:return [v.co.copy() for v in b.data.vertices]
    k0=b2.key_blocks[0];c=[p.co.copy() for p in k0.data]
    for k in b2.key_blocks[1:]:
        if k.value:
            for i,p in enumerate(k.data):c[i]+=(p.co-k0.data[i].co)*k.value
    return c
C=koord();hoch=max(c.z for i,c in enumerate(C) if i<13380);print('GROESSE',round(hoch,2),'Punkte',len(C))
def grp(n):
    i=b.vertex_groups[n].index;return {v.index for v in b.data.vertices if any(g.group==i and g.weight>.5 for g in v.groups)}
def stoff(name,farbe,rau=.9,koper=700,bump=.25):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=rau
    n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=5;n.inputs['Detail'].default_value=9;r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.72
    r.color_ramp.elements[0].color=(*[c*.45 for c in farbe],1);r.color_ramp.elements[1].color=(*[min(1,c*1.35) for c in farbe],1);t.links.new(n.outputs['Fac'],r.inputs['Fac']);t.links.new(r.outputs['Color'],p.inputs['Base Color'])
    w=t.nodes.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=koper;w.inputs['Detail'].default_value=2;u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.002;t.links.new(w.outputs['Fac'],u.inputs['Height']);t.links.new(u.outputs['Normal'],p.inputs['Normal']);return m
def teil(name,idx,schnitte,mat,off,falten,dicke=.005,weite=0,cuts=2):
    """Schnittteil: Hilfsfläche, sauber mit Ebenen (Punkt, Normale: Seite, die wegfällt) beschnitten, geweitet, gefaltet"""
    me=bpy.data.meshes.new(name);bm=bmesh.new();ma={i:bm.verts.new(C[i]) for i in idx}
    for p in b.data.polygons:
        if all(i in ma for i in p.vertices):
            try:bm.faces.new([ma[i] for i in p.vertices])
            except ValueError:pass
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True,smooth=.6)
    for pu,no in schnitte:bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=pu,plane_no=no,clear_outer=True)
    bm.normal_update()
    for v in bm.verts:
        a=math.atan2(v.co.y,v.co.x);t=max(0,min(1,(oben-v.co.z)/(oben-.15)))
        f=falten*(1.0*noise.noise(v.co*7)+.7*noise.noise(Vector((v.co.x*8,v.co.y*8,v.co.z*24))))
        v.co+=v.normal*(off+f)
        if weite:
            r=1+weite*t+.05*t*math.sin(a*11+1.7*noise.noise(Vector((a,v.co.z*2,1))));v.co.x*=r;v.co.y=(v.co.y-my)*r+my
    bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(mat)
    for p in me.polygons:p.use_smooth=True
    # Gewichte vom Körper übernehmen
    for g in b.vertex_groups:
        if g.name in rig.data.bones:o.vertex_groups.new(name=g.name)
    dt=o.modifiers.new('w','DATA_TRANSFER');dt.object=b;dt.use_vert_data=True;dt.data_types_verts={'VGROUP_WEIGHTS'};dt.vert_mapping='POLYINTERP_NEAREST'
    bpy.context.view_layer.objects.active=o;sicht(False)
    with bpy.context.temp_override(object=o,active_object=o):bpy.ops.object.modifier_apply(modifier='w')
    sicht(True);a=o.modifiers.new('a','ARMATURE');a.object=rig;o['dicke']=dicke;return o
def sicht(an):
    for m in b.modifiers:
        if m.type=='MASK':m.show_viewport=an
def hand(x):
    h=rig.pose.bones['hand_'+x];f=rig.pose.bones['middle_01_'+x];return h.head.lerp(f.head,.9)
def fertig(o,glatt=2):
    m=o.modifiers.new('g','SMOOTH');m.iterations=glatt;s=o.modifiers.new('d','SOLIDIFY');s.thickness=o['dicke'];s.offset=1;s=o.modifiers.new('s','SUBSURF');s.levels=1;s.render_levels=1
tg=grp('helper-tights');sk=grp('helper-skirt');zs=[C[i].z for i in sk];oben=max(zs);my=sum(C[i].y for i in sk)/len(sk)
W=stoff('Wolle',F['tunika']);LE=stoff('Leder',F['schurz'],.62,120,.35);LN=stoff('Leinen',(.62,.57,.46),.95,500,.3);SC=stoff('Schuh',(.07,.04,.022),.6,90,.3)
UP=Vector((0,0,1));DN=-UP;ha=hoch/1.77
hals=hoch*.838
halb=[teil('Oberteil',tg,[(Vector((0,0,oben-.07)),DN),(Vector((.60*ha,0,0)),Vector((1,0,0))),(Vector((-.60*ha,0,0)),Vector((-1,0,0)))],W,.024,.006)]
schulter={v.index for v in b.data.vertices if v.index<13380 and hoch*.70<C[v.index].z<hoch*.90 and abs(C[v.index].x)<.30*ha}
gugel=teil('Gugel',schulter,[(Vector((0,my,hoch*.752)),Vector((0,.12,-1))),(Vector((0,my,hoch*.862)),Vector((0,-.55,1))),(Vector((.235*ha,0,0)),Vector((1,0,.0))),(Vector((-.235*ha,0,0)),Vector((-1,0,0)))],stoff('Gugel',F['gugel']),.034,.007,.005)
def entspannen(o,n):
    bm=bmesh.new();bm.from_mesh(o.data)
    for _ in range(n):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(o.data);bm.free()
entspannen(halb[0],30);entspannen(gugel,22)
rock=teil('Rock',sk,[(Vector((0,0,F['saum'])),DN)],W,.012,.004,.004,F['weite'],3)
hose=teil('Hose',tg,[(Vector((0,0,oben-.05)),UP),(Vector((0,0,.05)),DN)],stoff('Hose',F['hose']),.005,.005,.002)
schuh=teil('Schuhe',tg,[(Vector((0,0,.125)),UP)],SC,.012,.002,.003)
kopf={v.index for v in b.data.vertices if v.index<13380 and C[v.index].z>hoch*.80}
haube=teil('Haube',kopf,F['haubschnitt'](hoch,my),LN,.012,.003,.002,0,1)
if F['g']:
    vorn=teil('Schurz',sk,[(Vector((0,0,F['saum']+.02)),DN),(Vector((0,my-.02,0)),Vector((0,1,0)))],LE,.03,.002,.004,F['weite'],3)
else:vorn=teil('Schurz',sk,[(Vector((0,0,F['saum']+.12)),DN),(Vector((0,my-.05,0)),Vector((0,1,0)))],LN,.028,.004,.003,F['weite'],3)
guertel=teil('Guertel',sk,[(Vector((0,0,oben-.075)),DN),(Vector((0,0,oben-.030)),UP)],SC,.036,.001,.004)
# Pose: Knochen in Weltrichtung drehen
def zeig(n,d,rolle=0):
    bpy.context.view_layer.update();p=rig.pose.bones[n];v=(p.tail-p.head).normalized();q=v.rotation_difference(Vector(d).normalized());m=q.to_matrix().to_4x4()
    T=Matrix.Translation(p.head);p.matrix=T@Matrix.Rotation(rolle,4,Vector(d).normalized())@m@T.inverted()@p.matrix
print('KNOCHEN',[q.name for q in rig.data.bones][:60])
def faust(seite,grad=62):
    for f in('index','middle','ring','pinky'):
        for k in(1,2,3):
            q=rig.pose.bones[f'{f}_0{k}_{seite}'];best=None
            for ax in((1,0,0),(-1,0,0),(0,0,1),(0,0,-1)):
                q.matrix_basis=Matrix.Rotation(math.radians(grad),4,Vector(ax));bpy.context.view_layer.update();h=rig.pose.bones['hand_'+seite];e=rig.pose.bones[f'{f}_03_{seite}'].tail
                dau=rig.pose.bones['thumb_03_'+seite].tail;w=(e-(h.head*.35+h.tail*.65)).length+.6*(e-dau).length
                if best is None or w<best[0]:best=(w,ax)
            q.matrix_basis=Matrix.Rotation(math.radians(grad),4,Vector(best[1]));bpy.context.view_layer.update()
rig.animation_data_clear();sc=bpy.context.scene
def pose(P):
    for q in rig.pose.bones:q.matrix_basis.identity()
    for n,d in P:zeig(n,*d) if isinstance(d[0],tuple) else zeig(n,d)
    for x in('l','r'):faust(x,F.get('faust',62))
    for q in rig.pose.bones:
        a=q.matrix_basis.to_quaternion();q.rotation_mode='QUATERNION';q.rotation_quaternion=a;q.keyframe_insert('rotation_quaternion');q.keyframe_insert('location')
sc.frame_set(1);[q.matrix_basis.identity() for q in rig.pose.bones]
for q in rig.pose.bones:q.rotation_mode='QUATERNION';q.keyframe_insert('rotation_quaternion');q.keyframe_insert('location')
sc.frame_set(25);pose(F['pose'])
if F.get('schlag'):
    f=60
    while f<60+230:
        sc.frame_set(f);pose(F['pose']);sc.frame_set(f+6);pose(F['pose']);sc.frame_set(f+11);pose(F['schlag']);sc.frame_set(f+13);pose(F['schlag']);f+=23
# Stoff fallen lassen: Bund fest, Körper als Hindernis
koll=b.copy();koll.data=b.data.copy();koll.name='Hindernis';sc.collection.objects.link(koll);koll.hide_render=True
hose.modifiers.new('k','COLLISION');hose.collision.thickness_outer=.004;hose.collision.cloth_friction=8
sc.collection.objects.unlink(koll);bpy.data.objects.remove(koll)
b.modifiers.new('k','COLLISION');b.collision.thickness_outer=.006
for o in(halb[0],rock,vorn):
    g=o.vertex_groups.new(name='pin');[g.add([v.index],(max(0,min(1,(v.co.z-(oben-.16))/.08)) if o is not halb[0] else min(1,max(max(0,1-(v.co.z-(oben-.07))/.05),(1 if v.co.z>hoch*.79 else 0),max(0,(abs(v.co.x)-.54*ha)/.04)))),'REPLACE') for v in o.data.vertices]
    c=o.modifiers.new('c','CLOTH');q=c.settings;q.quality=7;q.mass=.35;q.vertex_group_mass='pin';q.tension_stiffness=15;q.compression_stiffness=15;q.bending_stiffness=.4 if o is rock else 3;c.collision_settings.collision_quality=3;c.collision_settings.distance_min=.004;c.point_cache.frame_end=300
    if o is rock:rock.modifiers.new('k','COLLISION');rock.collision.thickness_outer=.004
for f in range(1,61):sc.frame_set(f)
# Haut nur zeigen, wo sie sichtbar ist
hg=b.vertex_groups.new(name='sichtbar');hg.add([i for i in range(13380) if C[i].z>hoch*.868 or abs(C[i].x)>.54*ha],1,'REPLACE');mm=b.modifiers.new('sichtbar','MASK');mm.vertex_group='sichtbar'
for o in halb+[gugel,rock,hose,schuh,haube,vorn,guertel]:fertig(o,3 if o is haube else 1)
bpy.context.view_layer.update()
for x in'lr':
    e=bpy.data.objects.new('hand_'+x,None);e.location=hand(x);sc.collection.objects.link(e);print('HAND',x,[round(k,3) for k in e.location])
# Prüfbild
sc.render.engine='CYCLES';pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='METAL';pr.get_devices()
for d in pr.devices:d.use=True
sc.cycles.device='GPU';sc.cycles.samples=48;sc.cycles.use_denoising=True;sc.render.resolution_x=900;sc.render.resolution_y=900
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.55,.7,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5
l=bpy.data.lights.new('s','SUN');l.energy=3.5;l.angle=.03;l.color=(1,.9,.75);lo=bpy.data.objects.new('s',l);lo.rotation_euler=(.9,.15,.6);sc.collection.objects.link(lo)
bpy.ops.mesh.primitive_plane_add(size=20)
ca=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',ca);sc.collection.objects.link(co);sc.camera=co;ca.lens=50
for i,(p,q) in enumerate([((1.6,-3.9,1.35),(0,0,hoch*.5)),((.35,-1.15,hoch*.95),(0,0,hoch*.89))]):
    co.location=p;co.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'{Z}/{N}_{i}.png';bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{Z}/{N}.blend')
