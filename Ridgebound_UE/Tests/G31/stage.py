"""Run after Tests/G3/instrument.py against its disposable build only."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parent
stage=Path(sys.argv[1]).resolve()
assert (stage/'Saved/G3/Blackpine.r16').is_file() and not (stage/'.git').exists()
p=stage/'Source/Ridgebound/Trail.cpp'
assert not p.samefile(root.parents[1]/'Source/Ridgebound/Trail.cpp')
s=p.read_text()
def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
change(s[s.index('struct Feed {'):s.index('\n}\nvoid ATrailRig::Scene()')],(root/'indexed.inl').read_text().rstrip())
change(' if(Soil.Num()==4){',''' const TCHAR* BlendPath=rb::Region?TEXT("/Game/Ridgebound/G31/M_Alpine.M_Alpine"):TEXT("/Game/Ridgebound/G31/M_Pine.M_Pine");
 auto* BlendParent=LoadObject<UMaterialInterface>(nullptr,BlendPath);
 check(BlendParent);
 auto* BlendMat=UMaterialInstanceDynamic::Create(BlendParent,this);
 Soil.Add(BlendMat);
 if(Soil.Num()){''')
change('  int32 Count=0;\n  for(int X=400;', '  int32 Count=0,Unique=0;\n  for(int X=400;')
change('''   TrailRuntime::Batch Tile;
   rb::Builder<TrailRuntime::Batch> Builder{Tile};
   G3::Feed Feed{Builder};''','   G3::Feed Feed;')
change('''   for(auto& Item:Tile.Set)Count+=Item.Indices.Num()/3;
   Tile.Apply(NewMesh(),Palette);''','''   Count+=Feed.Mesh.Indices.Num()/3;
   Unique+=Feed.Mesh.Points.Num();
   Feed.upload(NewMesh(),BlendMat);''')
change('  UE_LOG(LogTemp,Display,TEXT("G3 build', '  UE_LOG(LogTemp,Display,TEXT("G31 indexed vertices=%d"),Unique);\n  UE_LOG(LogTemp,Display,TEXT("G3 build')
change('bool BlackpineDetail(){','bool ContactWater(){return !rb::tour::grid && rb::Region<2;}\n bool BlackpineDetail(){')
change('if(Surface==rb::Stream && BlackpineDetail() && A.z','if(Surface==rb::Stream && ContactWater() && A.z')
change('if(Surface==rb::Stream && BlackpineDetail() && P.z','if(Surface==rb::Stream && ContactWater() && P.z')
change('if(BlackpineDetail()){\n     if(Surface==rb::Stream)Offset=215;', 'if(ContactWater() && Surface==rb::Stream)Offset=215;\n    if(BlackpineDetail()){')
change('if(I==rb::Stream && TrailRuntime::BlackpineDetail())','if(I==rb::Stream && TrailRuntime::ContactWater())')
change('const TCHAR* FordPath=TEXT(', 'const TCHAR* FordPath=rb::Region==1?TEXT("/Game/Ridgebound/G31/M_IceFord.M_IceFord"):TEXT(')
change('G.dynamic(*Drive,TrailRuntime::BlackpineDetail()', 'G.dynamic(*Drive,TrailRuntime::ContactWater()')
change('Cable.Apply(Lines,Palette,TrailRuntime::BlackpineDetail()', 'Cable.Apply(Lines,Palette,TrailRuntime::ContactWater()')
# Respect the shipping path's stamp cadence instead of uploading 2 MiB every review frame.
change('S.elapsed-LastStamp<.075f && ReviewIndex<0','S.elapsed-LastStamp<.075f')
change('Forward && ReviewIndex<0 && StampNext','Forward && StampNext')
change('2600,3500,4600,6100','2600,3500,3900,6100')
change('13000,17000,23500,31000','13000,17000,18500,31000')
change('   if(Herb){','   if(Herb){\n    Instances->SetCastShadow(false);')
change('constexpr int Warm=150,Frames=660,End=Warm+Frames;', '''constexpr int Warm=150,Frames=660,End=Warm+Frames;
  static int Cycles=1;
  if(N==0){
   FParse::Value(FCommandLine::Get(),TEXT("G31Cycles="),Cycles);
   Cycles=FMath::Clamp(Cycles,1,12);
  }
  const int Total=End*Cycles;
  const int Frame=N%End;''')
change('   Data.Reserve(120000);','   Data.Reserve(120000*Cycles);')
change('  if(N<End){','''  if(N<Total){
   if(!Frame && N){
    Drive->begin();Drive->act(rb::Interact);Drive->place(424,1);
    LastStamp=-1;LastSpray=-1;Rebuild=1;
   }''')
change('Phase=(N-End)/65,Local=(N-End)%65','Phase=(N-Total)/65,Local=(N-Total)%65')
change('if(N==End){','if(N==Total){')
change('endX=%.3f"),Frames,','endX=%.3f"),Total-Warm,')
p.write_text(s)
# Reuse the existing wake, foam and submerged hub inputs, with colder scattering.
ford=(root.parents[1]/'Tools/ue_blackpine_ford.py').read_text()
for key,value in [("'/Game/Ridgebound/Habitat2/Blackpine'","'/Game/Ridgebound/G31'"),
    ("'M_FordContact'","'M_IceFord'"),('.0008,.0024,.002','.0007,.0020,.0031'),
    ('.025,.012,.015','.021,.010,.008'),('.009,.023,.018','.009,.026,.038'),
    ('.49,.61,.54','.63,.76,.81')]:
    assert key in ford
    ford=ford.replace(key,value)
(stage/'Saved/G3/Graphs.py').write_text((root/'materials.py').read_text()+'\n'+ford)
