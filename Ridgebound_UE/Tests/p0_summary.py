"""Export an auditable slice of editor logs, no host IDs or private config."""
import sys,json,hashlib,re,csv,shutil
import numpy as np
from pathlib import Path
stage,out=map(Path,sys.argv[1:3])
def save(name,value):
    with (out/name).open('x',encoding='utf8') as f:json.dump(value,f,indent=2)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert not (out/'Driving.csv').exists()
report=sorted((stage/'Saved/Acceptance').glob('*/index.json'))[-1]
test=json.loads(report.read_text(encoding='utf-8-sig'))
assert test['succeeded']==1 and not test['failed']
selection={k:test['tests'][0][k] for k in ('fullTestPath','state','errors','warnings','duration')}
assert selection['fullTestPath']=='Ridgebound.Blackpine.Acceptance' and selection['state']=='Success'
selection['sha256']=digest(report)
trace=stage/'Saved/P0/Driving.utrace'
assert trace.stat().st_size>0
data=stage/'Saved/Driving.csv'
with data.open() as f:rows=list(csv.DictReader(f))
t=np.array([float(r['wallSec']) for r in rows])
ms=np.diff(t)*1000
assert t[-1]>=300 and t[0]<1 and min(ms)>0
assert np.max(np.abs(ms-np.array([float(r['tickMs']) for r in rows[1:]])))<.001
assert all(int(b['frame'])==int(a['frame'])+1 for a,b in zip(rows,rows[1:]))
x=np.array([float(r['x']) for r in rows])
assert max(x)>1196 and max(float(r['depth']) for r in rows)>.2
stats=dict(host=json.loads((out/'host.json').read_text()),preset='High',render='D3D12 offscreen Editor Development -game -nosound',output=[2560,1440],fleet=8,region=0,warmupSec=15,
    clock='FPlatformTime::Seconds at game Tick, excluding first partial interval',durationSec=t[-1]-t[0],intervals=len(ms),
    medianMs=float(np.median(ms)),p95Ms=float(np.percentile(ms,95)),p99Ms=float(np.percentile(ms,99)),maxMs=float(max(ms)),
    over100ms=int((ms>100).sum()),overBudget=int((ms>1000/60).sum()),longestEndRow=rows[int(ms.argmax())+1],
    passes=int(rows[-1]['pass']),distanceApproxM=float(sum(abs(float(b['speed']))*v/1000 for b,v in zip(rows[1:],ms))),
    maxWaterM=max(float(r['depth']) for r in rows),maxSinkM=max(float(r['sink']) for r in rows),
    winchFrames=sum(int(r['anchor'])>=0 for r in rows),traceBytes=trace.stat().st_size,csvSha256=digest(data))
stats['windows']={}
for name,mask in {
    'forest':(x[1:]>=120)&(x[1:]<=240),
    'ford':(x[1:]>=449)&(x[1:]<=485),
    'mud':(x[1:]>485)&(x[1:]<=525),
    'passTransition':np.diff([int(r['pass']) for r in rows])>0
}.items():
    win=ms[mask]
    if len(win):
        stats['windows'][name]=dict(intervals=len(win),median=float(np.median(win)),p95=float(np.percentile(win,95)),p99=float(np.percentile(win,99)),maximum=float(max(win)))
for label in ['Diagnose','Build','Test','P0Profile','Saved/P0/Driving']:
    p=stage/(label+'.log')
    log=p.read_text(errors='replace')
    keys=r'LogRHI: RHI D3D|Chosen D3D12|sg\.[a-zA-Z]+Quality = |r.ScreenPercentage = |r.DynamicRes.OperationMode = |r.VSync = |Result: Succeeded|Total execution time:|Success -|Test Completed\. Result=|Engine automation passed|P0Drive complete|LogExit: Exiting|LogD3D12RHI:.*(?:NVIDIA|Driver Version)|streamingpoolsizemb|LogViewport:.*2560|: Error:|Failed to compile material'
    lines=[l for l in log.splitlines() if label=='Diagnose' or re.search(keys,l)]
    if label=='Test':assert 'Engine automation passed' in log
    if label=='Saved/P0/Driving':assert 'P0Drive complete' in log and 'LogExit: Exiting' in log
    print(label,len(lines))
    save(Path(label).name+'Log.json',dict(sha256=digest(p),selectedLines=lines))
save('Acceptance.json',selection)
save('Driving.json',stats)
shutil.copyfile(data,out/'Driving.csv')
print(stats['medianMs'],stats['p95Ms'],stats['p99Ms'],stats['maxMs'],stats['over100ms'],stats['passes'])
