"""Keep the G3 edge/height checks and also verify vertex welding in both zones."""
import hashlib
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[2]
stage=Path(sys.argv[1])
def sha(p):
    return hashlib.sha256(p.read_bytes()).digest()
for m in ['Blackpine','Whitefall']:
    assert sha(root/'Worlds'/m/(m+'.r16'))==sha(stage/'Saved/G3'/(m+'.r16'))
for h in (root/'Source/Ridgebound/Sim').glob('*.h'):
    assert sha(h)==sha(stage/'Source/Ridgebound/Sim'/h.name),h
subprocess.run([sys.executable,root/'Tests/G3/check_patch.py',stage],check=True)
p=root/'Intermediate/G3Probe/check.cpp'
s=p.read_text().replace('int tris=0;', 'int tris=0; std::map<unsigned,Vec> unique;')
s=s.replace('int u=key(t[k])','''Vec pt=t[k];
   float x=(pt.x-400)*32, y=(pt.y+120)*32;
   assert(x==unsigned(x) && y==unsigned(y) && x<65536 && y<65536);
   auto row=unique.emplace((unsigned(x)<<16)|unsigned(y),pt);
   Vec v0=row.first->second;
   assert(v0.x==pt.x && v0.y==pt.y && v0.z==pt.z);
   int u=key(t[k])''')
s=s.replace('outerOver3"', 'outerOver3,vertices"').replace('%.5f,%d\\n"', '%.5f,%d,%d\\n"').replace('peak[1],over[1]);','peak[1],over[1],int(p.unique.size()));')
assert 'bad+over[0];' in s
p.write_text(s.replace('bad+over[0];','bad+over[0]+over[1];'))
