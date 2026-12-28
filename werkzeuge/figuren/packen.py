# Kürzt die CC0-Animationsbibliothek (Quaternius): Grundfigur, Skelett, benötigte Bewegungen mit 15 Bildern/s, 16-Bit-Drehungen
import json,sys,numpy as np,gzip
d,out=sys.argv[1:3];g=json.load(open(d+'/AnimationLibrary_Godot_Standard.gltf'));b=open(d+'/AnimationLibrary_Godot_Standard.bin','rb').read()
TT={5126:'f4',5123:'u2',5121:'u1',5125:'u4'};NN={'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}
def acc(i):
    a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];n=NN[a['type']];return np.frombuffer(b,TT[a['componentType']],a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
WILL='Idle_Loop Idle_Talking_Loop Walk_Loop Walk_Formal_Loop Jog_Fwd_Loop Sword_Attack Fixing_Kneeling Interact PickUp_Table Push_Loop Sitting_Idle_Loop Sitting_Talking_Loop Dance_Loop Idle_Torch_Loop'.split()
s=g['skins'][0];J=s['joints'];ix={j:i for i,j in enumerate(J)};par=[-1]*len(J)
for i,n in enumerate(g['nodes']):
    for c in n.get('children',[]):
        if c in ix and i in ix:par[ix[c]]=ix[i]
blob=[];meta={}
def put(n,a):
    a=np.ascontiguousarray(a);o=sum(map(len,blob));p=-o%4;blob.append(b'\0'*p);meta[n]=[o+p,a.size,a.dtype.str[1:]];blob.append(a.tobytes())
P=[];N=[];JI=[];W=[];F=[];M=[];o=0
for k,p in enumerate(g['meshes'][0]['primitives']):
    q=p['attributes'];v=acc(q['POSITION']);P.append(v);N.append(acc(q['NORMAL']));JI.append(acc(q['JOINTS_0']));w=acc(q['WEIGHTS_0']);W.append(w if w.dtype=='f4' else w/np.iinfo(w.dtype).max);F.append(acc(p['indices']).ravel().astype('u4')+o);M+=[k]*len(v);o+=len(v)
P,N,JI,W,F=map(np.concatenate,(P,N,JI,W,F));put('p',np.round(P*16000).astype('i2'));put('n',np.round(N*127).astype('i1'));put('j',JI.astype('u1'));put('w',np.round(W*255).astype('u1'));put('m',np.array(M,'u1'));put('f',F.astype('u2'));put('ib',acc(s['inverseBindMatrices']).astype('f4'))
ru=[]
for j in J:
    n=g['nodes'][j];ru.append(n.get('translation',[0,0,0])+n.get('rotation',[0,0,0,1])+n.get('scale',[1,1,1]))
put('ruhe',np.array(ru,'f4'));cl={}
FPS=15
for a in g['animations']:
    if a['name'] not in WILL:continue
    D=max(g['accessors'][q['input']]['max'][0] for q in a['samplers']);n=max(2,int(round(D*FPS))+1);t=np.linspace(0,D,n);R=np.tile(np.array(ru)[:,3:7],(n,1,1));H=np.tile(np.array(ru)[:,:3],(n,1,1))
    for c in a['channels']:
        j=ix.get(c['target']['node']);sm=a['samplers'][c['sampler']]
        if j is None:continue
        ti=acc(sm['input']).ravel();v=acc(sm['output']);
        if c['target']['path']=='rotation':
            v=v.copy();
            for i in range(1,len(v)):
                if (v[i]*v[i-1]).sum()<0:v[i]*=-1
            r=np.stack([np.interp(t,ti,v[:,k]) for k in range(4)],1);R[:,j]=r/np.linalg.norm(r,axis=1)[:,None]
        elif c['target']['path']=='translation':H[:,j]=np.stack([np.interp(t,ti,v[:,k]) for k in range(3)],1)
    put('r_'+a['name'],np.round(R*32767).astype('i2'));put('h_'+a['name'],H[:,ix[J[[g['nodes'][q]['name'] for q in J].index('DEF-hips')]]].astype('f4'));cl[a['name']]=[n,D]
meta.update(namen=[g['nodes'][j]['name'] for j in J],eltern=par,clips=cl)
data=b''.join(blob);z=gzip.compress(data,9);open(out+'.bin.gz','wb').write(z);json.dump(meta,open(out+'.json','w'));print(len(P),'Punkte',len(F)//3,'Dreiecke',len(data)/1e6,'MB, gepackt',len(z)/1e6)
