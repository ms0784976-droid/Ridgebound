"""Build matching driving profiles and inspection links from verified model exports."""
from pathlib import Path
import json
from dataclasses import asdict
from models import cars
v=Path(__file__).resolve().parents[1]
u=v.parent/'Ridgebound_UE'
sim=u/'Source/Ridgebound/Sim'
fleet=[]
spec=[]
for i,c in enumerate(cars):
    p=v/c.folder
    a=asdict(c)
    a['name']=c.model.replace('_',' ')
    a['price']=[58400,44900,73900,82500,76100,106800,122000,114000,69200,47500,52800,163000,211000,248000][i]
    a['heavy']=i>=11
    m=p/'Game/Mesh.json'
    if m.exists():
        meta=json.loads(m.read_text('utf8'))
        a['tri']=meta['triangles']
        x,y,z=meta['hubs_m']['Wheel_FL']
        assert abs(c.wb-2*x)<.001 and abs(c.track-2*y)<.001
        if i:
            page=(v/cars[0].folder/'ORBIT.html').read_text('utf8')
            page=page.replace('Asterion S5',a['name']).replace('01 / ASTERION <i>S5',f'{i+1:02} / '+a['name'].split()[0].upper()+' <i>'+a['name'].split()[1]).replace('287,152',format(a['tri'],',')).replace('href="VIEW.html"',f'href="../../index.html?car={i}"').replace('صور الفحص','معرض المركبات')
            if i>=11:
                page=page.replace('hubs[9]','hubs[16]').replace('pos*.0001','pos*.0005').replace('if(k!=0)','if(k!=0 && k!=9)').replace('if(k<=4)','if(k<=4 || k>=10)').replace('dist=6.75;x=y=0;z=.94','dist=18;x=-3.21;y=0;z=1.7').replace('Math.min(15','Math.min(35')
            (p/'ORBIT.html').write_text(page,'utf8')
    fleet.append(a)
    spec.append(' {'+', '.join('%.5ff'%d for d in [c.mass,c.torque,c.wb/2,c.track/2,c.front+.075,c.hp])+'}')
(v/'profiles.json').write_text(json.dumps(fleet,indent=2),'utf8')
(u/'Play/fleet.js').write_text('const fleet='+json.dumps(fleet)+';','ascii')
(sim/'Fleet.h').write_text('''#pragma once
namespace rb {
struct VehicleProfile {float mass,peak,base,track,nose,hp;};
inline constexpr VehicleProfile FleetSpecs[]={
'''+',\n'.join(spec)+'''
};
inline constexpr int FleetCount=sizeof(FleetSpecs)/sizeof(VehicleProfile);
inline int Selected=0;
inline float S5Mass=FleetSpecs[0].mass, HalfBase=FleetSpecs[0].base, HalfTrack=FleetSpecs[0].track;
inline float Radius=.411f;
inline bool articulated(){return Selected>=11;}
inline void selectVehicle(int i){
 Selected=i>=0&&i<FleetCount?i:0;
 Radius=articulated()?.529f:.411f;
 const auto& f=FleetSpecs[Selected]; S5Mass=f.mass; HalfBase=f.base; HalfTrack=f.track;
}
}
''','ascii')
