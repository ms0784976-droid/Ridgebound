"""Audit the three separate UE processes per journey, plus native results."""
from pathlib import Path
from PIL import Image
import sys, csv, json, re, hashlib, shutil
stage=Path(sys.argv[1])
run=int(sys.argv[2])
u=Path(__file__).resolve().parents[2]
out=u/'Evidence/P5'
def rows(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
for when in ('before','after'):
    tests=json.loads((out/when/'results.json').read_text())['tests']
    assert len(tests)==75 and all(r['exit']==0 for r in tests)
native=u/'Intermediate/P5'
for f in ('contract.csv','checks.csv'):
    data=rows(native/f)
    if f=='checks.csv':
        assert {(int(v['vehicle']),int(v['region'])) for v in data}=={(i,j) for i in range(14) for j in range(4)}
        assert all(sum(int(v[k]) for k in ('scene','rescue','high','ford'))==0 for v in data)
    else:
        assert len(data)==18 and all(v['passed']=='4' and v['impacts']=='0' and v['restored']=='1' and float(v['metres'])>3000 for v in data)
    shutil.copyfile(native/f,out/f)
assert all(p.read_bytes()==(stage/'Source/Ridgebound/Sim'/p.name).read_bytes() for p in (native/'Sim').iterdir())
table={r['id']:int(r['rewardCR']) for r in rows(u.parent/'Ridgebound_Master/Contracts.csv')}
events=[];records=[];images={}
shots=out/'Scenes'
shots.mkdir(exist_ok=True)
for vehicle,index,job in [(8,0,'pine-supply'),(0,1,'ice-supply'),(10,2,'ice-explore')]:
    pay=table[job]
    last=None
    for phase,step in [('Drive',0),('Resume',1),('Verify',2)]:
        path=stage/f'Run_{run}_{vehicle}_{index}_{phase}.log'
        raw=path.read_bytes()
        log=raw.decode('utf-16' if raw.startswith(b'\xff\xfe') else 'utf-8-sig',errors='replace')
        assert 'Error:' not in log and 'LogExit: Exiting' in log
        events.append(path.name)
        events.extend(line.rstrip() for line in log.splitlines() if 'P5 ' in line and 'LogTemp:' in line)
        start=re.search(r'P5 open (\S+) car=(\d+) stage=(\d+) serial=(\d+) x=([\d.]+) credits=(\d+)',log)
        assert start[1]==job and int(start[2])==vehicle and int(start[3])==step
        assert int(start[6])==6000+(pay if step==2 else 0)
        if last:assert start[5]==last[1] and int(start[4])>0
        if step!=2:
            last=re.search(r'P5 verified x=([\d.]+) stage=(\d+) credits=(\d+) time=([\d.]+) impacts=0',log)
            assert int(last[2])==step+1 and int(last[3])==6000+pay*step
            if step==0:
                checkpoint=float(last[1])
                assert 2600<=checkpoint<2603
            else:assert float(last[1])>3196
        else:
            assert f'Verified x=' in log and f'gates=4 credits={6000+pay}' in log
            records.append(dict(id=job,vehicle=vehicle,resumedAtM=checkpoint,simSeconds=float(last[4]),reward=pay,balance=int(start[6]),verifiedSerial=int(start[4])))
    for tag in ['Board','Guide','Start',*range(7),'Resumed','Paid','Verified']:
        name=f'{job}_{vehicle}_{tag}.png'
        f=stage/f'Saved/Proof{run}'/name
        with Image.open(f) as image:
            assert image.size==(1920,1080)
            image.verify()
        images[name]=dict(size=[1920,1080],sha256=hashlib.sha256(f.read_bytes()).hexdigest())
        shutil.copyfile(f,shots/name)
(out/'Sessions.txt').write_text('\n'.join(events)+'\n')
(out/'Sessions.json').write_text(json.dumps(records,indent=2)+'\n')
(out/'Assets.json').write_text(json.dumps(images,indent=2)+'\n')
print(records)
