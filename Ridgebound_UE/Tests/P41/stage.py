"""Apply after the existing G32 renderer generator, on a fresh P41 stage only."""
from pathlib import Path
import sys,shutil
import sim,automation
root=Path(__file__).resolve().parent
u=root.parents[1]
stage=Path(sys.argv[1]).resolve()
dst=stage/'Source/Ridgebound'
assert (stage/'Saved/P41').is_dir() and not (stage/'.git').exists()
assert not (u/'Source/Ridgebound').samefile(dst)
sim.build(dst/'Sim')
automation.extend(dst/'Sim')
for name in ('Blackpine.r16','Mud.r8'):
    shutil.copyfile(u/'Intermediate/P41'/name,stage/'Saved/P41'/name)
p=dst/'Trail.cpp'
s=p.read_text()
def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
def cut(a,b,t):
    change(s[s.index(a):s.index(b,s.index(a))],t)
change('#include "DynamicRHI.h"','#include "Async/Async.h"\n#include "DynamicRHI.h"')
change('<<16)|uint32(FMath::RoundToInt((P.y+120)', '<<13)|uint32(FMath::RoundToInt((P.y+120)')
change('x<=1300 && y>=-100 && y<=100','x<=3300 && y>=-120 && y<=120')
change('void ATrailRig::Scene()', (root/'stream.inl').read_text()+'\nvoid ATrailRig::Scene()')
change(' rb::setRegion(MapIndex);',' rb::setRegion(0);\n passTiles::mount();')
change('K=-1;K<=12;','K=-1;K<=32;')
change('G.landscape(K,!TrailRuntime::BlackpineDetail() && !(G3::Hybrid()));','G.landscape(K,false);')
change('Chunk.Apply(C,Palette);','Chunk.Apply(C,Palette);C->SetCullDistance(29000.f);')
cut(' if(G3::Hybrid()){',' if(UseKit){\n  for(int32 Id=0;Id<66;', '')
cut(' constexpr int32 Width=rb::detail::Width;', '\n}\n\n// A camera-local', (root/'update.inl').read_text())
change('else if(!G3::Hybrid() && TrailRuntime::BlackpineDetail())UpdateLand(S.x);','else UpdateLand(S.x);')
change(' Super::EndPlay(Reason);',' passTiles::stop();\n Super::EndPlay(Reason);')
change('A.z==4 && B.z==4 && C.z==4','A.z==B.z && B.z==C.z')
change('ContactWater() && P.z==4','ContactWater() && P.z>3')
change('rb::clampr(4.5f-rb::ground','rb::clampr(P.z+.5f-rb::ground')
change('if(S.x>1196 && S.speed==0)','if(S.x>3196 && S.speed==0)')
change('Target=S.x>1197','Target=S.x>3197')
change('5*(1200-S.x)','5*(3200-S.x)')
change('(S.x>305 && S.x<680)?9.f:13.f','((S.x>305 && S.x<680)||(S.x>1490 && S.x<2000))?9.f:13.f')
change('const float Aim=2.7f*(FMath::Atan2(rb::road(S.x+Look)-S.y,Look)-S.yaw);','''const float Line=(Lap%2)?rb::bypass(S.x+Look):rb::road(S.x+Look);
   const float Aim=2.7f*(FMath::Atan2(Line-S.y,Look)-S.yaw);''')
change(' if(FParse::Param(FCommandLine::Get(),TEXT("G3Drive"))){',(root/'photos.inl').read_text()+'\n if(FParse::Param(FCommandLine::Get(),TEXT("G3Drive"))){')
change('G31/M_Pine.M_Pine','P41/M_Trail.M_Trail')
p.write_text(s)
# World-space texture coordinates keep full precision over the entire route.
m=(u/'Tests/G31/materials.py').read_text().replace('Ridgebound/G31','Ridgebound/P41')
m=m.replace('M_Pine','M_Trail').replace('for alpine in (False,True):','for alpine in (False,):')
m=m.replace("node('TextureCoordinate',-1950,0)", "node('WorldPosition',-1950,0)")
m=m.replace('float2 p=U.xy/.26;', 'float2 p=U.xy*.01-float2(500,0);')
m=m.replace('float2 uv=U.xy;', 'float2 uv=p*.26;')
m=m.replace('float2 soilUV=uv*1.09;', 'float2 soilUV=uv*1.09+.068*sin(uv.yx*.69)+.12*sin(uv.xy*.23);')
m=m.replace('float3(.66,.55,.43)','float3(.58,.49,.39)')
(stage/'Saved/P41/Graph.py').write_text(m)
p=dst/'TrailHUD.cpp'
s=(u/'Source/Ridgebound/TrailHUD.cpp').read_text().replace('S.x>1190','S.x>3190').replace('1200-S.x','3200-S.x')
s=s.replace('TEXT("E    Unload at camp"):','''TEXT("E    Unload at camp"):
  ((S.x>224 && S.x<348)||(S.x>1420 && S.x<1555))?TEXT("Left: dry   /   Right: mud"):
  ((S.x>1300 && S.x<1387)||(S.x>2450 && S.x<2537))?TEXT("Timber bridge   /   Slow"):
  (S.x>1640 && S.x<1825 && S.y>rb::road(S.x)-8)?TEXT("Deep mud   /   L low gear"):''')
p.write_text(s)
