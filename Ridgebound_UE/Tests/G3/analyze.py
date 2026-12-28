"""G3 fixed input A/B. Screenshots and startup are excluded by drive.inl."""
import json,sys,shutil,re
from pathlib import Path
import numpy as np
from PIL import Image
stage=Path(sys.argv[1])
labels=sys.argv[2:]
root=Path('Evidence/G3')
if '--out' in labels:
    assert labels[-2]=='--out'
    root=Path(labels[-1])
    labels=labels[:-2]
assert set(labels)==set(['BHS3','BHC3','WHC3','WHS3','BMS3','WMS3'])
runs={}
state={}
for label in labels:
    src=stage/'Saved/G3'/label
    out=root/label
    log=(stage/(label+'.log')).read_text(errors='replace')
    expected=2 if label[1]=='H' else 1
    assert f'sg.ShadowQuality = "{expected}"' in log
    assert 'r.ScreenPercentage = "100"' in log
    assert 'r.Nanite = "0"' in log and 'r.Lumen.DiffuseIndirect.Allow = "0"' in log
    assert 'G3 measured 660' in log and 'LogExit: Exiting' in log
    assert not re.search(r': Error:|Failed to compile Material',log)
    data=np.genfromtxt(src/'Frames.csv',delimiter=',',names=True)
    assert len(data)==660 and data['x'][-1]>495 and (data['ms']>0).all()
    xy=np.column_stack([data[c] for c in ['x','y','speed','water','mud']])
    assert np.array_equal(state.setdefault(label[0],xy),xy)
    dims=(2560,1440) if label[1]=='H' else (1920,1080)
    for image in ['Road.png','Ford.png']:
        assert Image.open(src/image).size==dims
    trace=stage/(label+'.utrace')
    assert trace.stat().st_size>0
    vals=dict(resolution=dims,frames=len(data),traceBytes=trace.stat().st_size,
              startX=float(data['x'][0]),endX=float(data['x'][-1]),over100=int((data['ms']>100).sum()),
              fps=round(1000/data['ms'].mean(),2))
    for key in ['ms','gpuMs','calls','primitives','localMiB','budgetMiB','processMiB']:
        vals[key]=dict(zip(['median','p95','p99','max'],np.round(np.percentile(data[key],[50,95,99,100]),3).tolist()))
    assert data['localMiB'].min()>0 and data['calls'].min()>0 and data['primitives'].min()>0
    assert data['gpuMs'].max()>0
    vals['travelM']=round(float(np.hypot(np.diff(data['x']),np.diff(data['y'])).sum()),2)
    vals['wallSeconds']=round(float(data['ms'].sum())/1000,3)
    vals['vramPercent']=round(vals['localMiB']['max']*100/4096,2)
    if label[2]=='S':
        build=re.search(r'G3 build triangles=(\d+) ms=([.\d]+)',log)
        vals['patchTriangles']=int(build[1])
        vals['buildMs']=float(build[2])
        patch=np.genfromtxt(root/'FullProbe.csv',delimiter=',',names=True)
        rows=patch[patch['map']==int(label[0]=='W')]
        assert rows['triangles'].sum()==vals['patchTriangles']
        assert not sum(rows[k].sum() for k in ['badEdges','bandOver3','outerOver3'])
    vals['gpuTarget']=bool(vals['fps']>=60 and vals['ms']['p95']<=18 and vals['ms']['p99']<=25 and vals['over100']==0 and 0<vals['localMiB']['max']<=4096*.8)
    runs[label]=vals
    print(label,vals['fps'],vals['ms'],int(vals['calls']['p95']),int(vals['primitives']['p95']),vals['localMiB']['max'],vals['gpuTarget'])
    if not out.exists():
        shutil.copytree(src,out)
        keep=['r.ScreenPercentage =','G3 measured','G3 build','gpudriver=','gpu="','shaderplatform=','streamingpoolsizemb=','LogExit: Exiting','Tracing Screenshot','sg.','r.Lumen.DiffuseIndirect.Allow','r.Nanite =']
        (out/'Run.txt').write_text('\n'.join(s for s in log.splitlines() if any(k in s for k in keep) and len(s)<360)+'\n')
with (root/'Metrics.json').open('x') as f:json.dump(runs,f,indent=2);f.write("\n")
