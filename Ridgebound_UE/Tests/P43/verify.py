"""Verify saved P4.3 measurements and index the local assets once."""
import csv, hashlib, json
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[2] / 'Evidence/P43'
def rows(name, skip=0):
    return list(csv.DictReader((root/name).read_text().splitlines()[skip:]))

for version in ('before','after'):
    tests=json.loads((root/version/'results.json').read_text())['tests']
    assert len(tests)==75 and all(t['exit']==0 for t in tests)
checks=rows('checks.csv')
assert {(int(r['vehicle']),int(r['region'])) for r in checks}=={(i,j) for i in range(14) for j in range(4)}
assert all(int(r[k])==0 for r in checks for k in ('scene','rescue','high','ford'))
tiles=rows('Patch.csv')
assert len(tiles)==408 and all(int(t[k])==0 for t in tiles for k in ('badEdges','bandOver3','outerOver3'))
for lane in ('dry','wet'):
    assert sum(int(t[lane+'Samples']) for t in tiles)>=281601
    assert max(float(t[lane+'PeakCm']) for t in tiles)<=3
assert float((root/'course.txt').read_text().splitlines()[0].split('peakCm=')[1])<=1.18
courses=rows('course.txt',1)
for car in ('0','8','10'):
    wet,dry=sorted([r for r in courses if r['id']==car],key=lambda r:r['safe'])
    assert wet['safe']=='0' and dry['safe']=='1'
    assert float(dry['metres'])>float(wet['metres'])+100>3100
    assert float(wet['ford'])>.2 and float(dry['ford'])==0
    assert all(r['gates']=='4' and r['stage']=='2' and r['impacts']=='0' for r in (wet,dry))
profile=rows('profile.csv')
for route in ('0','1'):
    lane=[r for r in profile if r['route']==route]
    assert [int(r['x']) for r in lane]==list(range(3201))
    assert sum(int(r['surface'])==5 for r in lane)>3100
    assert max(float(r['z']) for r in lane)>100
    assert max(float(r['grade20Pct']) for r in lane)>20
    if route=='1':
        assert all(r['surface']=='5' for r in lane)
assets={}
for file in sorted((root/'Scenes').glob('*.png'))+sorted((root/'Inputs').glob('*')):
    if file.suffix=='.png':
        with Image.open(file) as im:
            size=im.size
            im.verify()
        assert size==(2560,1440)
    else:
        size=(3401,241)
        assert file.stat().st_size==3401*241*{'.r16':2,'.r8':1}[file.suffix]
    assets[file.relative_to(root).as_posix()]=dict(dimensions=size,sha256=hashlib.sha256(file.read_bytes()).hexdigest())
assert len(assets)==12
out=root/'Assets.json'
data=json.dumps(assets,indent=2)+'\n'
if out.exists():
    assert out.read_text()==data
else:
    out.write_text(data)
for directory in [root]+[p for p in (root/'HighFast',root/'High') if p.is_dir()]:
    metrics=json.loads((directory/'Metrics.json').read_text())
    assert metrics['seconds']>=620 and abs(metrics['activeHz']-120)<.01
    with (directory/'Frames.csv').open() as frames:
        data=list(csv.DictReader(frames))
    assert len(data)==metrics['frames']
    slow=sum(float(row['ms'])>1000/60 for row in data)
    print(directory.name, round(100*slow/len(data),2), '% above 16.67 ms')
print('P43 evidence OK')
