"""Run from Ridgebound_UE after the native corridor and isolated UE measurements."""
from pathlib import Path
import csv,sys,hashlib,shutil,json,gzip
import numpy as np
stage=Path(sys.argv[1])/'Saved'
tag=sys.argv[2]
source=stage/'G2'/tag
out=Path(sys.argv[3])
out.mkdir(parents=True,exist_ok=False)
def read(name):
    with (source/name).open() as f:return list(csv.DictReader(f))
def stats(x):
    a=np.abs(x)
    assert np.isfinite(a).all()
    return dict(n=len(a),p50=round(float(np.median(a)),5),p95=round(float(np.percentile(a,95)),5),
                maximum=round(float(max(a)),5),over3=int((a>3).sum()))
test=json.loads((stage/('Verify'+tag)/'index.json').read_text(encoding='utf-8-sig'))['tests'][0]
assert test['state']=='Success' and test['fullTestPath']=='Ridgebound.G2.Terrain'
result={key:test[key] for key in ('fullTestPath','state','warnings','errors','duration')}
result.update(tag=tag,terrain=[],road={},inputs={})
a=np.loadtxt('Intermediate/corridor.csv',delimiter=',',skiprows=1)
assert a.shape==(24000,10)
for i,name in enumerate(['Blackpine','Whitefall']):
    path=Path('Worlds')/name/(name+'.r16')
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    assert sha==hashlib.sha256((stage/'G2'/path.name).read_bytes()).hexdigest()
    result['inputs'][name]=sha
    result['road'][name]={key:stats(a[a[:,0]==i,k+6]) for k,key in enumerate(('current','grid','adaptive','quarter'))}
for name in ('Summary.csv','Times.csv','Samples.csv'):
    shutil.copyfile(source/name,out/name)
shutil.copyfile('Intermediate/vertices.txt',out/'vertices.txt')
(out/'corridor.csv.gz').write_bytes(gzip.compress(Path('Intermediate/corridor.csv').read_bytes(),mtime=0))
samples=read('Samples.csv')
times=read('Times.csv')
summary=read('Summary.csv')
assert len(summary)==9
depths={}
for row in summary:
    m,kind=int(row['map']),row['mode']
    def select(rows):return [r for r in rows if int(r['map'])==m and r['mode']==kind]
    data=select(samples)
    assert len(data)==2000 and all(r['ok']=='1' for r in data)
    assert set(r['actual'] for r in data)=={'0','1'}
    assert [(r['x'],r['y']) for r in data]==[(r['x'],r['y']) for r in samples if int(r['map'])==m and r['mode']=='Current']
    errors=np.array([float(r['hitCm'])-float(r['simCm']) for r in data])
    timings=np.array([float(r['captureMs']) for r in select(times)])
    assert len(timings)==24
    ref,dist=np.fromfile(f'Intermediate/ref{m}.bin','<f4').reshape(512,512,2).transpose(2,0,1)
    depth=np.fromfile(source/f'{m}-{kind}.raw','<f4').reshape(512,512,4)[:,:,0]
    depths[f'm{m}_{kind}']=depth
    depths[f'm{m}_ref']=ref
    depths[f'm{m}_offset']=dist
    road=dist<=3.4
    item=dict(**row,roadCm=stats(errors[:1000]),areaCm=stats(errors[1000:]),
              rasterRoadCm=stats((depth-ref)[road]),
              medianMs=round(float(np.median(timings)),4),p95Ms=round(float(np.percentile(timings,95)),4))
    result['terrain'].append(item)
    print(m,kind,row['matched'],item['roadCm']['p95'],item['roadCm']['maximum'],item['roadCm']['over3'],item['rasterRoadCm']['p95'],item['rasterRoadCm']['maximum'],item['medianMs'],item['p95Ms'])
np.savez_compressed(out/'DepthCm.npz',**depths)
(out/'Metrics.json').write_text(json.dumps(result,indent=2)+'\n')
