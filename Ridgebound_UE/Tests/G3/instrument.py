"""Only modify a clean disposable stage, never production source or saves."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2]
stage=Path(sys.argv[1]).resolve()
assert (stage/'Saved/G3/Blackpine.r16').is_file() and not (stage/'.git').exists()
src=root/'Source/Ridgebound'
dst=stage/'Source/Ridgebound'
assert not src.samefile(dst)
def original(name):
    assert (dst/name).is_file()
    return (src/name).read_text()
build='Ridgebound.Build.cs'
(dst/build).write_text(original(build).replace('"ProceduralMeshComponent"','"ProceduralMeshComponent","RHI","RenderCore"'))
code=original('Trail.cpp')
def edit(key,value):
    global code
    assert code.count(key)==1,key
    code=code.replace(key,value)
marker='void ATrailRig::Scene()'
shading=(src/'Sim/Forest.h').read_text()
shading=shading[shading.index('const unsigned color=tint'):shading.index('g.layer=-1;',shading.index('const unsigned color=tint'))]
# The R16 delivery strip ends at |y|=100. Beyond that boundary the
# expedition DEM is not the delivery physics field. Use the latter for
# both corners and interior samples there, retaining adaptive refinement.
stitch=(root/'Tests/G21/Stitch.h').read_text().replace('#pragma once','')
stitch=stitch.replace('x==i && y==j','x==i && y==j && y>=-100 && y<=100')
edit(marker,'#include "DynamicRHI.h"\n#include "RHIStats.h"\n'+stitch+'''
namespace G3 {
static bool Hybrid(){static bool Value=FParse::Param(FCommandLine::Get(),TEXT("Stitched"));return Value;}
struct Feed {
 rb::Builder<TrailRuntime::Batch>& g;
 unsigned seed=0;
 void face(rb::Vec p,rb::Vec q,rb::Vec r,unsigned){
  using namespace rb;
  using namespace rb::pine;
  if((q-p).cross(r-p).z<0)Swap(q,r);
  '''+shading+'''
  g.layer=-1;
 }
};
}
'''+marker)
edit('G.landscape(K,!TrailRuntime::BlackpineDetail());','G.landscape(K,!TrailRuntime::BlackpineDetail() && !(G3::Hybrid() && K>=4 && K<=5));')
edit('  else if(Close==','  if(G3::Hybrid() && Id>=40 && Id<60)continue;\n  if(Close==')
# Avoid changing the original first-build condition for the rest of the scene.
edit('  if(!LandStrips.IsValidIndex(Index))LandStrips.Add(NewMesh());','  const bool Exists=LandStrips.IsValidIndex(Index);if(!Exists)LandStrips.Add(NewMesh());')
edit('  if(Close==','  if(Exists && Close==')
edit(' if(UseKit){\n  for(int32 Id=0;Id<66;Id++){\n   auto& Group=', ''' if(G3::Hybrid()){
  TArray<uint8> Raw;
  const auto Path=FPaths::ProjectSavedDir()/TEXT("G3")/(rb::Region?TEXT("Whitefall.r16"):TEXT("Blackpine.r16"));
  check(FFileHelper::LoadFileToArray(Raw,*Path) && Raw.Num()==4033*4033*2);
  const double Begin=FPlatformTime::Seconds();
  int32 Count=0;
  for(int X=400;X<600;X+=50)for(int Y=-120;Y<120;Y+=120){
   TrailRuntime::Batch Tile;
   rb::Builder<TrailRuntime::Batch> Builder{Tile};
   G3::Feed Feed{Builder};
   stitch::build(Feed,reinterpret_cast<const uint16*>(Raw.GetData())+(2016+Y)*4033+1416+X,4033,rb::Region?300.f:225.f,X,Y,50,120);
   for(auto& Item:Tile.Set)Count+=Item.Indices.Num()/3;
   Tile.Apply(NewMesh(),Palette);
  }
  UE_LOG(LogTemp,Display,TEXT("G3 build triangles=%d ms=%.2f"),Count,1000*(FPlatformTime::Seconds()-Begin));
 }
 if(UseKit){
  for(int32 Id=0;Id<66;Id++){
   auto& Group=''')
marker='void ATrailRig::ReviewFrameTick()\n{'
edit(marker,marker+'\n'+(root/'Tests/G3/drive.inl').read_text())
(dst/'Trail.cpp').write_text(code)
