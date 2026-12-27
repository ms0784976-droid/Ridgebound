"""Static transfer preflight, standard library only. Unreal still has to compile the materials."""
import ast
import base64
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

base=Path(__file__).resolve().parents[1]
art=base/'SurfaceSource'
sim=base/'Source/Ridgebound'
def read(p):
    return p.read_text(encoding='utf-8-sig')
spec=json.loads(read(art/'sets.json'))
names=spec['materials']
assert len(names)==17==len(set(names))
assert len(spec['sets'])==7
enum=read(sim/'Sim/Surface.h').split('enum Finish {')[1].split('FinishCount')[0].replace('=0','')
assert [s.strip() for s in enum.split(',') if s.strip()]==names
cpp=read(sim/'Trail.cpp').split('const TCHAR* Labels[]=')[1].split(';')[0]
assert re.findall(r'TEXT\("([A-Za-z]+)"\)',cpp)==names
cmd=read(base/'START_UE_5_8.cmd')
assert ' '.join(names) in cmd
assert 'M_RB_' in cmd and 'T_RB_' in cmd
assert (base/'Ridgebound.uproject').is_file()
assert json.loads(read(base/'Ridgebound.uproject'))['EngineAssociation']=='5.8'
for f in (base/'Tools').glob('*.py'):
    ast.parse(read(f),filename=str(f),feature_version=(3,11))
images=json.loads(read(base/'Play/surfaces.js').split('=',1)[-1].strip().strip(';'))
files=json.loads(read(art/'sources.json'))
assert len(files)==21
for item in files:
    data=(art/item['file']).read_bytes()
    assert data[:2]==b'\xff\xd8' and data[-2:]==b'\xff\xd9'
    assert item['sha256']==hashlib.sha256(data).hexdigest()
embedded=[art/(t+'_'+suffix+'.jpg') for t in spec['sets'] for suffix in ('diff','nor_dx')]+[art/'spruce.png']
assert len(embedded)==len(images)
for im,path in zip(images,embedded):
    assert base64.b64decode(im.split(',')[1])==path.read_bytes(),path
class Check(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for key,url in attrs:
            if key in ('href','src') and not url.startswith('https://'):
                assert (base/url).is_file(),url
Check().feed(read(base/'START_HERE_AR.html'))
print('PASS 17 surface slots, 21 source JPEG hashes, spruce alpha source, 15 embedded images, Python syntax and local guide links.')
