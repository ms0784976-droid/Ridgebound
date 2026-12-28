"""Reuse the exact G2 scene, physics setup, original trials and sampling sequence."""
from pathlib import Path
import sys
base=Path(__file__).resolve().parent
out=Path(sys.argv[1]).resolve()
assert (out/'Saved/G2/Whitefall.r16').is_file() and not (out/'.git').exists()
source=(base.parent/'G2/TerrainLab.cpp').read_text()
def replace(old,new):
    global source
    assert source.count(old)==1,old
    source=source.replace(old,new)
replace('namespace G2 {',(base/'Stitch.h').read_text().replace('#pragma once','')+'\nnamespace G2 {')
replace('TEXT("Adaptive");','Mode==5?TEXT("Stitched"):TEXT("Adaptive");')
replace('if(Mode==0 || Mode==4){','if(Mode==5){stitch::build(M,Heights.GetData(),N,Scale,X0,Y0,N-1,N-1);}else if(Mode==0 || Mode==4){')
replace(' Start=FPlatformTime::Seconds();\n for(int K=0;K<5;', ''' // Probe each side of the one-metre cell boundaries, including the drive strip.
 for(int I=0;I<1000;++I){
  float X=416+I%122,Y=Rng.FRandRange(-61,61);
  if(I%2)Y=rb::road(X)+Rng.FRandRange(-4,4);
  for(float Offset:{-.001f,0.f,.001f})Locations.Add({X+Offset,Y});
  Y=FMath::RoundToFloat(Y); X+=.375f;
  for(float Offset:{-.001f,0.f,.001f})Locations.Add({X,Y+Offset});
 }
 Start=FPlatformTime::Seconds();
 for(int K=0;K<5;''')
replace('(FPlatformTime::Seconds()-Start)/10000','(FPlatformTime::Seconds()-Start)/(5*Locations.Num())')
replace('View->TextureTarget=RT;', 'View->HideComponent(Plants);View->TextureTarget=RT;')
replace('Trial<(Map?5:4)','Trial<3')
replace('const int M=Reverse?(Map?4:3)-Trial:Trial;', 'const int Modes[]={0,1,5};const int M=Modes[Reverse?2-Trial:Trial];')
folder=out/'Source/Ridgebound'
unit=folder/'TrailTests.cpp'
marker='#include "TerrainLab.cpp"'
if marker not in unit.read_text():
    with unit.open('a') as f:
        f.write('\n#define G21_TEST_UNIT\n'+marker+'\n')
(folder/'TerrainLab.cpp').write_text('#ifdef G21_TEST_UNIT\n'+source+'\n#endif\n')
unit.touch()
