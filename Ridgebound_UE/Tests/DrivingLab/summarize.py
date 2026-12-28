"""Check all repeats and export a review snapshot. Use a new output per calibration."""
import csv,sys,json,shutil,statistics,re,hashlib,gzip
from pathlib import Path
stage,out=map(Path,sys.argv[1:3])
lab=stage/'Saved/G1'
runs=list(csv.DictReader((lab/'Runs.csv').open()))
assert len(runs)==3*43*2*2,len(runs)
def key(r):return tuple(r[k] for k in ['model','id','scenario','grade','low','ticks'])
a,b=[{key(r):r for r in runs if r['stepsPerFrame']==g} for g in ('2','8')]
assert len(a)==258 and a.keys()==b.keys()
bad=[k for k,r in a.items() if r['crc']!=b[k]['crc']]
assert not bad,bad[:3]
assert all(int(r['saveValid']) for r in runs)
for r in runs:
    n=r['scenario']
    if n in ('steel','rock'):assert int(r['hit']) and float(r['endMps'])==0,r
    if n=='overhead':assert not int(r['hit']) and float(r['endX'])>150,r
    if n=='ford':assert float(r['depthM'])>.3 and float(r['endX'])>90,r
    if n=='split':assert float(r['capacityGapN'])>0
control=lab/'U2AWD.csv'
if control.exists():
    rows=list(csv.DictReader(control.open()))
    assert len(rows)==24
    pairs=[{key(r):r for r in rows if r['stepsPerFrame']==g} for g in ('2','8')]
    assert len(pairs[0])==12 and pairs[0].keys()==pairs[1].keys()
    for k,r in pairs[0].items():
        assert k in a and r['id']=='10' and r['scenario']=='mud' and r['model']=='A'
        assert r['crc']==pairs[1][k]['crc'] and r['saveValid']==pairs[1][k]['saveValid']=='1'
    assert any(r['low']=='1' and float(r['t30'])>0 for r in rows)
summary=[]
for m in ['A','B']:
    for car in ['8','0','10']:
        for name in ['dry','gravel','mud','snow']:
            match=[r for r in a.values() if r['id']==car and r['model']==m and r['scenario']==name]
            flat=next(r for r in match if r['ticks']=='2400')
            stop=next(r for r in match if r['ticks']=='960')
            row=dict(model=m,id=car,surface=name,t60=flat['t60'],peak=flat['peakKmh'],stopSeconds=stop['stopSec'],stopM=stop['stopM'],sink=flat['sinkM'])
            for low in ('0','1'):
                success=[r for r in match if r['low']==low and int(r['grade']) and float(r['t30'])>0]
                best=max(success,key=lambda r:int(r['grade'])) if success else None
                row['grade'+low]=best['grade'] if best else ('NA' if name=='dry' else '0')
                row['kph'+low]=best['kph30'] if best else 'NA'
            summary.append(row)
log=sorted(stage.glob('Lab*.log'))[-1].read_text(errors='replace')
metric=re.search(r'Lab height misses (\d+) maxErrorCm ([\d.]+)',log)
assert metric and int(metric[1])==0 and float(metric[2])<=3
test=json.loads(sorted((stage/'Saved').glob('Verify*/index.json'))[-1].read_text(encoding='utf-8-sig'))['tests'][0]
assert test['state']=='Success' and test['fullTestPath']=='Ridgebound.G1.DrivingLab'
evidence={k:test[k] for k in ('fullTestPath','state','warnings','errors','duration')}
evidence.update(repeatsMatched=len(a),misses=int(metric[1]),maxErrorCm=float(metric[2]),stepUs={})
for m in ('A','B'):
    chosen=[r for r in runs if r['model']==m]
    evidence['stepUs'][m]=dict(weightedMean=sum(float(r['meanUs'])*int(r['ticks']) for r in chosen)/sum(int(r['ticks']) for r in chosen),
        medianOfRunMedians=statistics.median(float(r['medianUs']) for r in chosen),
        medianOfRunP95=statistics.median(float(r['p95Us']) for r in chosen))
out.mkdir(parents=True,exist_ok=False)
for name in ('Runs.csv','Lab.json','Lab.r16','Surface.raw','WaterMM.raw'):
    shutil.copyfile(lab/name,out/name)
if control.exists():
    shutil.copyfile(control,out/control.name)
    evidence['u2AwdPairs']=len(pairs[0])
wheel=(lab/'Wheels.csv').read_bytes()
(out/'Wheels.csv.gz').write_bytes(gzip.compress(wheel,mtime=0))
evidence['wheelsSHA256']=hashlib.sha256(wheel).hexdigest()
with (out/'Calibration.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(summary[0]))
    writer.writeheader()
    writer.writerows(summary)
(out/'Acceptance.json').write_text(json.dumps(evidence,indent=2))
print(evidence)
if len(sys.argv)>3:
    older=list(csv.DictReader((Path(sys.argv[3])/'Runs.csv').open()))
    prev={key(r):r for r in older if r['stepsPerFrame']=='2'}
    assert prev.keys()==a.keys()
    with (out/'Delta.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['model','id','scenario','grade','low','ticks','metric','before','after'])
        for k,r in a.items():
            for field in ['crc','t60','stopM','peakKmh','sinkM','depthM','t30','kph30','endX','hit']:
                if prev[k][field]!=r[field]:w.writerow([*k,field,prev[k][field],r[field]])
