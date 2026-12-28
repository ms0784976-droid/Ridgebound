"""Create only new lab inputs. Use a clean staged editor target, never a live checkout."""
import hashlib, json, sys
from pathlib import Path
import numpy as np
src=Path(__file__).resolve().parent
stage=Path(sys.argv[1]).resolve()
assert not (stage/'.git').exists() and not (stage.parent/'.git').exists()
dest=stage/'Source/Ridgebound'
out=stage/'Saved/G1'
out.mkdir(parents=True,exist_ok=False)
x,y=np.meshgrid(np.arange(-100,1301),np.arange(-100,101))
# Bias + scale as in the delivery strip. Samples every metre. Five triangular ramp profiles.
z=np.zeros_like(x,dtype=float)
for i in range(5):
    grade=(i+1)/10
    z+=np.maximum(0,60-np.abs(x-160-160*i))*grade*np.clip((y-34)/4,0,1)
surf=np.zeros_like(x,dtype=np.uint8)
for lane,code in [(-75,1),(-58,2),(-41,3),(-24,4),(-7,5),(10,6),(27,2),(44,2),(61,3),(78,5)]:
    surf[abs(y-lane)<=7]=code
surf[(surf==6)&(y<10)]=2
surf[(surf==6)&(y>=10)]=3
depth=np.where(surf==4,np.clip(np.minimum(x-50,90-x)*.04,0,.4),0)
z-=depth
scale=64
q=np.rint(32768+z*12800/scale)
assert q.min()>=0 and q.max()<=65535
q.astype('<u2').tofile(out/'Lab.r16')
surf.tofile(out/'Surface.raw')
np.rint(depth*1000).astype('<u2').tofile(out/'WaterMM.raw')
err=abs((np.fromfile(out/'Lab.r16','<u2').reshape(z.shape).astype(float)-32768)*scale/12800-z)
assert err.max()*100<=1.176835
desc=dict(samples=z.size,width=z.shape[1],height=z.shape[0],scaleZ=scale,stepM=1,originM=[-100,-100],
    gradePct=[10,20,30,40,50],maxCm=err.max()*100,sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()})
(out/'Lab.json').write_text(json.dumps(desc,indent=2))
# Compile the actual Drive methods in their own class. Only the measurement copy binds
# test surfaces, scene queries and optional Chaos wheel forces. Do not modify State.
text=(dest/'Sim/Drive.h').read_text()
assert text==(src.parents[1]/'Source/Ridgebound/Sim/Drive.h').read_text()
text=text[text.index('struct Drive {'):].rsplit('}',1)[0]
def swap(before,after):
    global text
    assert text.count(before)==1,before
    text=text.replace(before,after)
swap('struct Drive {','struct LabDrive : G1::Adapter {')
swap('#include "WheelForces.inl"',(dest/'Sim/WheelForces.inl').read_text())
swap('#include "ImpactWorld.inl"',(dest/'Sim/ImpactWorld.inl').read_text())
swap('bool solids()const{return wheelModel();}','bool solids()const{return false;}')
swap('return Region<2 && calibrated();','return !plugin && Region<2 && calibrated();')
swap(text[text.index('  if(depth>.025f)'):text.index(' // The saved path')],'''  int code=G1::Site->surface(x,y);
  if(code==4 && depth<=0)code=2;
  return code>=1 && code<=5?static_cast<Bed>(code):Bed::Dry;
 }
''')
swap('grip*=sqrtr(1-side*side);','grip*=sqrtr(1-side*side)*surfaceFactor(s.x,s.y);')
swap('const float motor=(pedal<0?-1.f:1.f)*minr(force,grip);','''const float motor=traction(s,force,grip,ratio,pedal,brake,drag);
  if(plugin)brake=0;''')
swap('const float gap=clearance(nx,ny,s.yaw);','''sweep(s,nx,ny);
  const float gap=1.f;''')
swap('if(!tour::grid)progress();','')
(dest/'G1Drive.inl').write_text(text)
(dest/'LabSpike.cpp').write_bytes((src/'LabSpike.cpp').read_bytes())
p=dest/'Ridgebound.Build.cs'
p.write_text(p.read_text().replace('"ProceduralMeshComponent"','"ProceduralMeshComponent", "ChaosVehicles", "ChaosVehiclesCore", "PhysicsCore", "UnrealEd"'))
p=stage/'Ridgebound.uproject'
project=json.loads(p.read_text())
project['Plugins'].append(dict(Name='ChaosVehiclesPlugin',Enabled=True))
p.write_text(json.dumps(project,indent=2))
