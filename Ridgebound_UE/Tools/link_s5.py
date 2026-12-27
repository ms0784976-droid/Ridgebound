"""Derive UE rigid sections from the exact FBX roundtrip used in ORBIT.html."""
import struct,shutil,json,base64,hashlib
from pathlib import Path
from collections import defaultdict
project=Path(__file__).resolve().parents[1]
import sys
fleet=json.loads((project.parent/'Vehicles/profiles.json').read_text('utf8'))
profile=fleet[int(sys.argv[1]) if len(sys.argv)>1 else 0]
car=project.parent/'Vehicles'/profile['folder']
model=profile['model'].split('_')[0]
surface=project/'SurfaceSource'/('' if model=='Asterion' else model)
surface.mkdir(exist_ok=True)
src=car/'Review/mesh.js'
payload=json.loads(src.read_text('ascii').split('=',1)[1].strip().rstrip(';'))
raw=base64.b64decode(payload['mesh'])
meta=json.loads((car/'Game/Mesh.json').read_text())
assert len(raw)==48*meta['triangles']
heavy=profile['heavy']
assert list(meta['hubs_m'])[:8]==[k+'_'+loc for k in ('Wheel','Brake') for loc in ('FL','FR','RL','RR')]
target=project/'Content'/'S5Drive'
target.mkdir(exist_ok=True)
for file in (car/'Game/Textures').glob('*.png'):
    shutil.copyfile(file,surface/file.name)
groups=defaultdict(lambda:({},bytearray()))
for cursor in range(0,len(raw),48):
    v=raw[cursor:cursor+48]
    part=v[10];swatch=v[9]
    assert part<(16 if heavy else 9) and swatch<15
    assert all(v[i+10]==part and v[i+9]==swatch for i in (16,32))
    label=0 if part>=9 else {3:1,14:2,8:3,9:4}.get(swatch,0)
    table,indices=groups[part,label]
    for j in (0,16,32):
        key=v[j:j+16]
        indices.extend(struct.pack('<I',table.setdefault(key,len(table))))
assert len(groups)==(20 if heavy else 13)
with (target/(model+'.rbm')).open('wb') as f:
    f.write(struct.pack('<4sII',b'RBS2',len(groups),meta['triangles']))
    for (part,label),(table,indices) in sorted(groups.items()):
        f.write(struct.pack('<4I',part,label,len(table),len(indices)//4))
        f.write(b''.join(table));f.write(indices)
print(len(groups),'sections',sum(len(v[0]) for v in groups.values()),'GPU corners',meta['triangles'],'triangles')
print('FBX SHA256',hashlib.sha256((car/'Game'/('SK_'+profile['model']+'.fbx')).read_bytes()).hexdigest())
