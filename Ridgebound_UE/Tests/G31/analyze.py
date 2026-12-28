"""Extract UE logs, validate each replay against its G3 trajectory, retain raw evidence."""
from pathlib import Path
from PIL import Image
import numpy as np
import csv, json, re, sys, shutil

stage,out=map(Path,sys.argv[1:3])
runs=stage/'Saved/G3'
with (out/'Patch.csv').open() as patch:
    tiles=list(csv.DictReader(patch))
assert len(tiles)==16
assert all(int(t[k])==0 for t in tiles for k in ('badEdges','bandOver3','outerOver3'))
results={}
for name in sys.argv[3:]:
    src=runs/name
    dst=out/name
    log=(stage/(name+'.log')).read_text(errors='replace')
    assert 'G3 measured' in log and 'Failed to compile Material' not in log and 'Error:' not in log,name
    def read(folder):
        return np.genfromtxt(folder/'Frames.csv',delimiter=',',names=True)
    a=read(src)
    ref=read(runs/(name[0]+'Reference'))
    n=len(a)
    assert (n+150)%810==0 and len(ref)==660 and np.all(a['frame']==np.arange(n))
    assert all(np.all(np.isfinite(a[k])) for k in a.dtype.names)
    cols=['x','y','speed','water','mud']
    for start in range(0,n,810):
        assert np.array_equal(a[cols][start:start+660],ref[cols]),(name,start)
    ms=a['ms']
    assert min(ms)>0
    pct=int(re.findall('r.ScreenPercentage = "(\\d+)',log)[-1])
    assert 'sg.ShadowQuality = "2"' in log
    assert pct==(95 if name=='BScale' else 100)
    assert 'LogExit: Exiting' in log
    if name=='BNative':
        terms=['gpudriver=','gpu="','shaderplatform=','os="','cpu="','LogMemory: Physical Memory:', 'LogInit: Build:']
        (out/'Hardware.txt').write_text(''.join(line.rstrip()+'\n' for line in log.splitlines() if any(t in line for t in terms)))
    v=re.findall('G31 indexed vertices=(\\d+)',log)
    triangles,build=re.search(r'G3 build triangles=(\d+) ms=([\d.]+)',log).groups()
    subset=[t for t in tiles if t['map']==('0' if name[0]=='B' else '1')]
    assert sum(int(t['triangles']) for t in subset)==int(triangles)
    if name[1:] not in ('Reference','AA','Profile'):
        assert int(v[0])==sum(int(t['vertices']) for t in subset)
        assert 'r.AntiAliasingMethod = "2"' in log
    if name=='BFast':
        assert 'r.ShadowQuality = "3"' in log
        assert 'r.AmbientOcclusionLevels = "0"' in log
        assert 'r.SSR.Quality = "0"' in log
    if 'High60' in name:
        assert 'r.ShadowQuality = "4"' in log
        assert 'r.VolumetricFog.GridPixelSize = "20"' in log
    record=dict(frames=n,matchedFrames=660*((n+150)//810),percent=pct,seconds=ms.sum()/1000,
        fps=1000/ms.mean(),medianMs=np.median(ms),p95Ms=np.percentile(ms,95),p99Ms=np.percentile(ms,99),
        maxMs=ms.max(),over100=int(sum(ms>100)),gpuP95Ms=np.percentile(a['gpuMs'],95),gpuMeanMs=a['gpuMs'].mean(),
        terrainTriangles=int(triangles),indexedVertices=int(v[0]) if v else None,buildMs=float(build),
        callsMean=a['calls'].mean(),primitivesMean=a['primitives'].mean(),
        peakLocalMiB=a['localMiB'].max(),peakProcessMiB=a['processMiB'].max(),minBudgetMiB=a['budgetMiB'].min())
    results[name]={k:round(x,3) if isinstance(x,float) else x for k,x in record.items()}
    dst.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(src/'Frames.csv',dst/'Frames.csv')
    evidence=[s for s in log.splitlines() if re.search(r'G31 indexed|G3 build|G3 measured|(?:sg\.|r\.)\w[\w.]+ = "|LogExit: Exiting',s)]
    (dst/'Settings.txt').write_text('\n'.join(s.rstrip() for s in evidence)+'\n')
    for shot in ['Road.png','Ford.png']:
        with Image.open(src/shot) as img:
            assert img.size==(2560,1440)
            img.verify()
        if name not in ('BAA','BProfile'):
            shutil.copyfile(src/shot,dst/shot)
(out/'Metrics.json').write_text(json.dumps(results,indent=2)+'\n')
