"""Extend the G31 render path over the existing delivery only, in a disposable UE project."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parent
v=Path(sys.argv[1]).resolve()
p=v/'Source/Ridgebound/Trail.cpp'
assert not p.samefile(root.parents[1]/'Source/Ridgebound/Trail.cpp')
assert (v/'Content/Ridgebound/G31/M_IceFord.uasset').exists()
s=p.read_text()
def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
change('G3::Hybrid() && K>=4 && K<=5','G3::Hybrid()')
change('  if(G3::Hybrid() && Id>=40 && Id<60)continue;\n','')
change('else if(TrailRuntime::BlackpineDetail())UpdateLand','else if(!G3::Hybrid() && TrailRuntime::BlackpineDetail())UpdateLand')
change('for(int X=400;X<600;', 'for(int X=-100;X<1300;')
change('(P.x-400)*32','(P.x+100)*32')
change('x==i && y==j && y>=-100','x==i && y==j && x>=-100 && x<=1300 && y>=-100')
change('return Value;}','return Value && !rb::tour::grid && rb::Region<2;}')
change(' if(auto* PC=Cast<APlayerController>(GetController()))ReadControls(PC,Seconds);',
       (root/'route.inl').read_text()+' if(auto* PC=Cast<APlayerController>(GetController()))ReadControls(PC,Seconds);')
change('if(ReviewIndex<0)Save(true);','if(ReviewIndex<0 && !FParse::Param(FCommandLine::Get(),TEXT("G32Benchmark")))Save(true);')
change(' Load(FMath::Clamp(Recent,1,5),true);Refresh();',' if(!FParse::Param(FCommandLine::Get(),TEXT("G32Benchmark")))Load(FMath::Clamp(Recent,1,5),true);\n Refresh();')
p.write_text(s)
