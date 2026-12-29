from pathlib import Path
import sys, re, csv, json, shutil
import numpy as np

stage,out=map(Path,sys.argv[1:3])
label=sys.argv[3] if len(sys.argv)>3 else 'High6'
log=(stage/'Logs'/(label+'.log')).read_text(errors='replace')
src=stage/('Data'+re.search(r'\d+$',label)[0])/'Saved'/(label+'.csv')
a=np.genfromtxt(src,delimiter=',',names=True)
assert len(a)==int(re.search('G32 complete laps=2 frames=([0-9]+)',log)[1])
assert 'LogExit: Exiting' in log and 'Error:' not in log
for k in a.dtype.names: assert np.isfinite(a[k]).all()
assert min(a['ms'])>0 and np.all(np.diff(a['sec'])>0) and a['sec'][-1]>=620
medium=label.startswith('Medium')
res=['1920','1080'] if medium else ['2560','1440']
assert [re.findall('systemresolution.res'+axis+'="([0-9]+)"',log)[-1] for axis in 'xy']==res
profile={k:int(v) for k,v in re.findall(r'P6 setting (\S+)=(\d+)',log)}
assert profile['r.ScreenPercentage']==100 and profile['sg.ShadowQuality']==(1 if medium else 2)
assert profile['r.ShadowQuality']==(2 if medium else 3)
assert profile['r.AmbientOcclusionLevels']==0 and profile['r.SSR.Quality']==int(not medium)
assert 'loaded=1 paint=1 motor=1' in log
for lap in (0,1):
    q=a[a['lap']==lap]
    assert max(q['x'])>3196 and max(q['gates'])==4
    assert max(abs(np.diff(q['x'])))<3
    assert (max(q['ford'])>.2 if lap==0 else max(q['ford'])==0)
def stats(q):
    t=q['ms']
    return {'frames':len(q),'seconds':t.sum()/1000,'fps':1000/t.mean(),
            'p50':np.median(t),'p95':np.percentile(t,95),'p99':np.percentile(t,99),'maxMs':max(t),
            'over100':int(sum(t>100)),'gpu95':np.percentile(q['gpu'],95),'peakLocalMiB':max(q['localMiB']),
            'meanCalls':q['calls'].mean(),'meanPrimitives':q['primitives'].mean(),
            'maxWater':max(q['ford']),'maxSink':max(q['sink'])}
r=dict(stats(a),resolution=res,settings=profile)
assert r['peakLocalMiB']>0
r.update(activeHz=(a['steps'][-1]-a['steps'][0])/(a['sec'][-1]-a['sec'][0]),
         passTarget=bool(r['fps']>=60 and r['p95']<=18 and r['p99']<=25 and not r['over100'] and r['peakLocalMiB']<.8*4096))
stream=re.findall(r'P41 ready center=(\d+) x=([\d.-]+) pool=(\d+)',log)
assert set(range(3,66)).issubset({int(c) for c,_,_ in stream})
r['poolPeak']=max(int(n) for _,_,n in stream)
r['primeMs']=[float(n) for n in re.findall(r'P41 prime .*?ms=([\d.]+)',log)]
r['maxAdvanceIntoTileM']=max(float(x)-(int(c)*50-100) for c,x,_ in stream)
r['zones']={name:stats(a[mask]) for name,mask in [('ford',a['ford']>0),('wet',a['lap']==0),('dry',a['lap']==1),
             ('bridge1',abs(a['x']-1375)<15),('ascent',(abs(a['x']-1750)<50)&(a['lap']==0)),('bridge2',abs(a['x']-2525)<15)]}
out.mkdir(parents=True,exist_ok=True)
assert not (out/'Metrics.json').exists()
shutil.copyfile(src,out/'Frames.csv')
(out/'Metrics.json').write_text(json.dumps(r,indent=2)+'\n')
terms=['P6 ','G32 t=','P41 ready','P41 prime','gpu="','gpudriver=','cpu="','os="','shaderplatform=','LogMemory: Physical Memory:',
       'systemresolution.res','FAudioMixerWasapi initialized','G32 complete','LogExit: Exiting','LogInit: Build:']
(out/'Runtime.txt').write_text(''.join(s.rstrip()+'\n' for s in log.splitlines() if any(t in s for t in terms) or re.search(r'(sg|r)\.[\w.]+ = "',s)))
with (out/'Sections.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,['x',*stats(a)],lineterminator='\n')
    writer.writeheader()
    for x in range(0,3200,50):
        writer.writerow(dict(x=x,**stats(a[(a['x']>=x)&(a['x']<x+50)])))
print({k:round(v,3) for k,v in r.items() if isinstance(v,(float,int))})
