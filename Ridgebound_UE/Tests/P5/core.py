"""Compose the two verified passes and contract rows for the standalone demo."""
from pathlib import Path
import csv,sys
u=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(u/'Tests/P43'))
import sim
out=u/'Intermediate/P5'
def create():
    out.mkdir(exist_ok=True,parents=True)
    # Reuse the Whitefall generator in the lab, without touching P43.
    sim.out=out
    sim.build()
    rows={r['id']:r for r in csv.DictReader((u.parent/'Ridgebound_Master/Contracts.csv').open(encoding='utf-8-sig'))}
    jobs=[rows[k] for k in ('pine-supply','ice-supply','ice-explore')]
    assert all(not r['prerequisiteIds'] for r in jobs)
    (out/'Jobs.h').write_text('''#pragma once
namespace jobs {
struct Entry { const TCHAR* Id; const TCHAR* EN; const TCHAR* AR; int Map,Pay; };
constexpr Entry Board[]={
'''+''.join(' {TEXT("%s"),TEXT("%s"),TEXT("%s"),%d,%s},\n'%(r['id'],r['titleEN'],r['titleAR'],r['mapId']=='whitefall',r['rewardCR']) for r in jobs)+'''};
}
''',encoding='utf-8-sig')
    p=out/'Sim/Drive.h'
    s=p.read_text().replace('constexpr int SlicePay=180;', '''inline int SlicePay=180;
inline bool Survey=false;
constexpr float posts[]={275,442,1560,2910};
constexpr float deliveryGates[]={275,442,1745,2910};''')
    s=s.replace('s.stage==1?CargoMass:0','s.stage==1 && !Survey?CargoMass:0').replace('s.stage==1?.006f','s.stage==1 && !Survey?.006f').replace('s.stage==1?.018f','s.stage==1 && !Survey?.018f').replace('s.stage==1?.07f','s.stage==1 && !Survey?.07f')
    s=s.replace('const float gates[4]={275,442,1745,2910};','const auto* gates=Survey?posts:deliveryGates;')
    s=s.replace('if(s.passed==1)s.branch','''// The first three posts need a slow pass for a stable reading.
   if(Survey && s.passed<3 && absr(s.speed)>5.f)return;
   if(s.passed==1)s.branch''')
    s=s.replace('place(s.stage==0?0:s.checkpoint,s.route);','if(s.stage==1)s.elapsed+=15.f;\n   place(s.stage==0?0:s.checkpoint,s.route);')
    p.write_text(s)
    for r in jobs:print(r['id'],r['rewardCR'])
if __name__=='__main__':create()
