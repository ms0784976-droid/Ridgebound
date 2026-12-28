"""Run from any directory with Python, numpy, Pillow and Node. Never overwrite evidence."""
import concurrent.futures as cf
import sys, json, subprocess, hashlib
from pathlib import Path
from datetime import datetime
u=Path(__file__).resolve().parents[1]
out=Path(sys.argv[1]) if len(sys.argv)>1 else u/'Saved/Regression'/datetime.now().strftime('%Y%m%d-%H%M%S')
out=out.resolve()
out.mkdir(parents=True,exist_ok=False)
def run(task):
    name,cmd=task
    proc=subprocess.run(cmd,cwd=u,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (out/(name+'.log')).write_bytes(proc.stdout)
    return dict(test=name,command=['python' if x==sys.executable else 'Assets.json' if x==str(out/'Assets.json') else x for x in cmd],exit=proc.returncode)
tests=[(f'route-{i}-{j}',['node','Tests/route.cjs',str(i),str(j)]) for i in range(14) for j in range(4)]
tests+=[(f'perimeter-{i}',['node','Tests/perimeter.cjs',str(i)]) for i in range(14)]
tests+=[('coupling',['node','Tests/coupling.cjs']),('saves',['node','../Ridgebound_Final/tests/saves.test.cjs']),
        ('catalog',[sys.executable,'../Ridgebound_Master/Verify_Catalog.py']),
        ('world_assets',[sys.executable,'Tests/world_assets.py',str(out/'Assets.json')]),
        ('r16',['node','Tests/habitat2.cjs'])]
with cf.ThreadPoolExecutor(3) as pool:
    rows=list(pool.map(run,tests))
errors=[r['test'] for r in rows if r['exit']]
if 'world_assets' not in errors:
    if json.loads((out/'Assets.json').read_bytes())!=json.loads((u/'Evidence/Worlds/Assets.json').read_bytes()):errors.append('asset registry drift')
if 'r16' not in errors:
    for item in json.loads((out/'r16.log').read_bytes()):
        if item['stripMaxCm']>1.176835:errors.append(item['name']+' R16')
for i in range(14):
    if (out/f'perimeter-{i}.log').read_bytes().count(b'save: true')!=4:errors.append('perimeter saves '+str(i))
report=dict(tests=rows,errors=errors,engineSha256=hashlib.sha256((u/'Play/engine.js').read_bytes()).hexdigest())
(out/'results.json').write_text(json.dumps(report,indent=2))
print(len(rows),'processes',errors or 'PASS',out)
sys.exit(int(bool(errors)))
