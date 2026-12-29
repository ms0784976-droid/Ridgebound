"""Build an isolated Whitefall editor project from a verified P4.2 stage."""
from pathlib import Path
import sys, shutil
from sim import out
base,dst=map(lambda p:Path(p).resolve(),sys.argv[1:])
assert dst!=base and not (dst/'.git').exists() and (dst/'Saved/P43').is_dir()
src=base/'Source/Ridgebound'
target=dst/'Source/Ridgebound'
assert 'P42 contact' in (src/'Trail.cpp').read_text()
for f in ('Whitefall.r16','Mud.r8'):
    shutil.copyfile(out/f,dst/'Saved/P43'/f)
shutil.copytree(out/'Sim',target/'Sim',dirs_exist_ok=True)
s=(src/'Trail.cpp').read_text()
def change(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b)
change('rb::setRegion(0);','rb::setRegion(1);')
change('TEXT("P41")','TEXT("P43")')
change('Blackpine.r16','Whitefall.r16')
change('Review42','Final43')
change('P42 contact','P43 contact')
change('P41 terrain','P43 terrain')
change('FMath::Min(1.f,Side*.5f)*.45f+.55f*FMath::Clamp((FMath::Abs(P.y-rb::road(P.x))-Side)*.25f,0.f,1.f)','FMath::Min(1.f,Side*.5f)')
change('rb::Region==1?-37.f','rb::Region==1?-22.f')
change('FLinearColor(.97f,.96f,1.f)','FLinearColor(1.f,.947f,.855f)')
change('FLinearColor(.38f,.57f,.59f)','FLinearColor(.51f,.65f,.83f)')
change('if(TrailRuntime::BlackpineDetail()){\n   Haze','if(rb::Region==1){\n   Haze')
change('.056f+Level*.00084f','.061f+Level*.0011f')
change('bell(S.x-1750,48,175)','bell(S.x-2210,105,430)')
change('>.016f;};','>.013f;};')
change('TEXT("Marsh")','TEXT("Ascent")')
change('G31/M_Alpine.M_Alpine','P43/M_Pass.M_Pass')
change('I==4?FVector(-1220','I==5?FVector(-460,120,250):I==4?FVector(-1220')
(target/'Trail.cpp').write_text(s)
s=(src/'TrailHUD.cpp').read_text()
for a,b in [('Blue: dry   /   Gold: mud','Blue: shelf   /   Gold: pass'),('Bog   /   L + right edge','Steep climb   /   L low'),('Blue ridge   /   dry','Blue   /   snow shelf'),('Gold trail   /   wet','Gold   /   direct'),('TEXT("MUD")','TEXT("SINK")'),('Mud %.0f cm','Sink %.0f cm')]:
    s=s.replace(a,b)
(target/'TrailHUD.cpp').write_text(s)

for name,header in [('TrailHUD.cpp','Misc/CommandLine.h'),('TrailTests.cpp','UObject/Package.h')]:
    path=target/name
    text=(src/name if name=='TrailTests.cpp' else path).read_text()
    path.write_text(text.replace('#include "FleetAssets.h"', '#include "FleetAssets.h"\n#include "'+header+'"'))

m=(Path(__file__).resolve().parents[1]/'G31/materials.py').read_text()
for a,b in [
    ('Ridgebound/G31','Ridgebound/P43'),('M_Alpine','M_Pass'),
    ('for alpine in (False,True):','for alpine in (True,):'),
    ("node('TextureCoordinate',-1950,0)","node('WorldPosition',-1950,0)"),
    ('float2 p=U.xy/.26;', 'float2 p=U.xy*.01-float2(500,0);'),
    ('float2 uv=U.xy;', 'float2 uv=p*.26;'),
    ('float2 soilUV=uv*1.09;', 'float2 soilUV=uv*1.09+.068*sin(uv.yx*.69)+.12*sin(uv.xy*.23);'),
    ('bank*=TINT;', '''bank*=TINT;
float drift=saturate(.79+.24*grain+.12*sin(p.x*.18+p.y*.42)-.36*streak-.35*marks.r-.65*wet);
lane=lerp(lane,bank*float3(.72,.81,.94),drift);
lane*=lerp(float3(1,1,1),float3(.58,.79,1),saturate(marks.r*2+.43*streak)*(1-wet));''')]:
    assert a in m,a
    m=m.replace(a,b)
(dst/'Saved/P43/Graph.py').write_text(m)
