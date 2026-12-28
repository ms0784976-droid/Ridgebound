"""Aggregate the drive, including restart frames. Keep all raw data."""
from pathlib import Path
import re, sys, json, shutil, csv
import numpy as np

stage,dest=map(Path,sys.argv[1:3])
dest.mkdir(parents=True,exist_ok=True)
def stats(a):
    t=a['ms']
    return dict(frames=len(t),seconds=round(t.sum()/1000,4),fps=round(1000/t.mean(),3),
                p50=round(np.median(t),3),p95=round(np.percentile(t,95),3),
                p99=round(np.percentile(t,99),3),maxMs=round(max(t),3),
                over100=int(sum(t>100)),gpu95=round(np.percentile(a['gpu'],95),3),
                peakLocalMiB=max(a['localMiB']),callsMean=round(a['calls'].mean(),1),
                primitivesMean=round(a['primitives'].mean(),1))

for label in sys.argv[3:]:
    path=stage/'Saved'/(label+'.csv')
    a=np.genfromtxt(path,delimiter=',',names=True)
    log=(stage/(label+'.log')).read_text(errors='replace')
    assert 'Error:' not in log and 'LogExit: Exiting' in log
    assert all(np.isfinite(a[k]).all() for k in a.dtype.names)
    assert a['sec'][-1]>=600 and np.all(np.diff(a['sec'])>0)
    assert min(a['ms'])>0 and min(a['steps'])>0
    assert 'r.ScreenPercentage = "100"' in log and 'sg.ShadowQuality = "2"' in log
    res=[re.findall('systemresolution.res'+axis+'="([0-9]+)"',log)[-1] for axis in 'xy']
    assert res==['2560','1440']
    count,ms=re.search(r'G3 build triangles=(\d+) ms=([\d.]+)',log).groups()
    laps,frames=map(int,re.search(r'G32 complete laps=(\d+) frames=(\d+)',log).groups())
    assert frames==len(a) and laps==int(a['lap'][-1])
    assert laps>=1
    for n in range(laps):
        lap=a[a['lap']==n]
        assert max(lap['x'])>1196 and max(lap['gates'])==4 and max(lap['ford'])>.2
        assert max(np.abs(np.diff(lap['x'])))<3
    record=stats(a)
    record.update(laps=laps,buildMs=float(ms),terrainTriangles=int(count),
                  vertices=int(re.search(r'G31 indexed vertices=(\d+)',log)[1]),
                  maxWater=max(a['ford']),maxSink=max(a['sink']),
                  winchFrames=int(sum(a['hook']>=0)),
                  activeHz=round((a['steps'][-1]-a['steps'][0])/(a['sec'][-1]-a['sec'][0]),3))
    record['pass']=bool(record['fps']>=60 and record['p95']<=18 and record['p99']<=25 and not record['over100'] and record['peakLocalMiB']<4096*.8)
    record['segments']={}
    for x in [400,600]:
        record['segments'][str(x)]=stats(a[np.abs(a['x']-x)<10])
    record['segments']['ford']=stats(a[a['ford']>0])
    print(label,record)
    for file in [path.name,label+'.json',label+'.txt',label+'Sectors.csv']:
        if (dest/file).exists(): raise FileExistsError(file)
    shutil.copyfile(path,dest/path.name)
    (dest/(label+'.json')).write_text(json.dumps(record,indent=2)+'\n')
    terms=('gpudriver=','gpu="','shaderplatform=','os="','cpu="','LogMemory: Physical Memory:','LogInit: Build:',
           'systemresolution.res','FAudioMixerWasapi initialized','G32 t=','G32 complete','G31 indexed','G3 build','LogExit: Exiting')
    (dest/(label+'.txt')).write_text(''.join(s.rstrip()+'\n' for s in log.splitlines() if
        any(t in s for t in terms) or re.search(r'(sg|r)\.[\w.]+ = "',s)))
    with (dest/(label+'Sectors.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,['startX',*stats(a)],lineterminator='\n')
        w.writeheader()
        for x in range(0,1200,50):
            w.writerow(dict(startX=x,**stats(a[(a['x']>=x)&(a['x']<x+50)])))
