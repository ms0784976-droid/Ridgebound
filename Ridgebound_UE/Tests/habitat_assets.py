"""Offline source, atlas, desktop payload, and browser packaging checks."""
from pathlib import Path
import sys,io,base64,json,hashlib,ast
u=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(u.parents[1]/'.toolkit/terrain'))
from PIL import Image
h=u/'Worlds/Habitat'
e=u/'Evidence/Habitat'
def check(path,dim,mode=None):
    with Image.open(path) as im:
        assert im.size==dim,(path,im.size)
        if mode:assert im.mode==mode
        im.load()
def unpack(name):
    return [base64.b64decode(row.split(',',1)[1],validate=True)
        for row in json.loads((h/name).read_text('ascii').split('=',1)[1].strip().rstrip(';'))]
for asset in ['bark_brown_02','rock_boulder_dry','rock_face_03','brown_mud_leaves_01','gravelly_sand']:
    for role in ['diff','rough','nor_dx']:
        check(h/(asset+'_'+role+'_4k.jpg'),(4096,4096))
check(h/'Botany.png',(4096,4096),'RGBA')
check(h/'Strata.png',(1500,850))
check(h/'Flow_N.png',(2048,2048),'RGB')
with Image.open(h/'Botany.png') as im:
    for j in range(4):
        for i in range(4):
            tile=im.crop((1024*i,1024*j,1024*i+1024,1024*j+1024))
            assert tile.getchannel('A').getextrema()==(0,255)
atlas,sky=unpack('Biomes.js')
assert atlas==(h/'Botany.png').read_bytes()
assert sky==(h/'kloofendal_48d_partly_cloudy_puresky.jpg').read_bytes()
check(io.BytesIO(sky),(4096,2048))
layers=unpack('Detail.js')
assert len(layers)==10
for image in layers:check(io.BytesIO(image),(2048,2048))
for name,n in [('Habitat',16),('Strata',9)]:
    report=json.loads((e/(name+'.json')).read_text())
    assert len(report['meshes'])==n and all((h/t).exists() for t in report['images'])
    assert (h/(name+'.blend')).stat().st_size>50000
shots=list(e.glob('M*-*.png'))
assert len(shots)==9
for path in shots:
    check(e/'UHD'/path.name,(3840,2160))
    before=e/'Before'/path.name
    for file in [path,before]:check(file,(1600,900))
    assert before.read_bytes()!=path.read_bytes()
for path in [u/'Tools/surfaces.py',u/'Tools/prepare_material.py']:ast.parse(path.read_text('utf-8-sig'))
for rel in ['Tools/surfaces.py','Source/Ridgebound/Trail.cpp','START_UE_5_8.cmd','Source/Ridgebound/TrailTests.cpp']:
    src=(u/rel).read_text('utf-8-sig')
    assert 'Look06' in src and 'Habitat06_' in src and 'Look04' not in src,rel
assert len((u/'Evidence/Worlds/Perimeter.txt').read_text().split('save: true'))==57
manifest={path.name:hashlib.sha256(path.read_bytes()).hexdigest() for path in sorted(h.iterdir()) if path.is_file() and path.suffix!='.blend1'}
(e/'Resources.json').write_text(json.dumps(manifest,indent=2))
print('Checked',len(manifest),'habitat files, 16 vegetation cells, 10 browser PBR layers, 9 matched views')
