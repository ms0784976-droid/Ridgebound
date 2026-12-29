"""Apply only to an isolated P4.1 stage after its source generator."""
from pathlib import Path
import shutil,sys
import sim
root=Path(__file__).resolve().parent
u=root.parents[1]
stage=Path(sys.argv[1]).resolve()
dst=stage/'Source/Ridgebound'
assert (stage/'Saved/P42').is_dir() and not (stage/'.git').exists()
assert not dst.samefile(u/'Source/Ridgebound')
sim.build(dst/'Sim')
for name in ('Blackpine.r16','Mud.r8'):
    shutil.copyfile(u/'Intermediate/P42'/name,stage/'Saved/P41'/name)
p=dst/'Trail.cpp'
s=p.read_text()
def change(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
change('P41/M_Trail.M_Trail','P42/M_Loam.M_Loam')
change('Habitat2/Blackpine/M_FordContact.M_FordContact','P42/M_Current.M_Current')
change('FRotator(-18.f,161.f,0.f)','FRotator(-21.f,156.f,0.f)')
change('Light->SetIntensity(7.6f);','Light->SetIntensity(8.4f);\n   Light->SetLightColor(FLinearColor(1.f,.919f,.8f));')
change('Light->SetVolumetricScatteringIntensity(1.65f);','Light->SetVolumetricScatteringIntensity(1.36f);')
change('SetFogDensity(.063f);','SetFogDensity(.056f);\n   ValleyHaze=Haze;')
change('FLinearColor(.45f,.58f,.66f)','FLinearColor(.38f,.57f,.59f)')
change(' if(LastImpact!=Drive->impactSerial){',''' if(ValleyHaze.IsValid()){
  const float Hollow=FMath::Max(rb::pine::bell(S.x-477,28,145),rb::pine::bell(S.x-1750,48,175));
  const int Level=FMath::RoundToInt(32*Hollow);
  if(HazeStep!=Level){
   HazeStep=Level;
   ValleyHaze->GetComponent()->SetFogDensity(.056f+Level*.00084f);
  }
 }
 if(LastImpact!=Drive->impactSerial){''')
change('36+95*FMath::Min(.34f,S.cut[I])','44+182*FMath::Min(.34f,S.cut[I])')
change('SprayRandom.FRandRange(.004f,.020f)','SprayRandom.FRandRange(.005f,.025f)')
change('const float Up=SprayRandom.FRandRange(1.4f,4.8f)*FMath::Sqrt(Power);',
       'const float Up=SprayRandom.FRandRange(1.2f,4.6f)*FMath::Sqrt(Power)*(1.f+FMath::Min(.35f,S.cut[I]*2.f));')
change('if(I>=8){if(!FScreenshotRequest','if(I>=10){if(!FScreenshotRequest')
change('1760,2525,3192};','1760,2525,3192,1733,456};')
change('TEXT("Trestle"),TEXT("Camp")};','TEXT("Trestle"),TEXT("Camp"),TEXT("Wheel"),TEXT("Wake")};')
change('  if(Local==76)FScreenshotRequest', '''  if(I>=8){
   const auto& Car=Drive->s;
   for(int K=0;K<6;K++){
    float AimYaw=FMath::Atan2(rb::road(Car.x+6)-Car.y,6.f);
    Drive->step(1,FMath::Clamp((AimYaw-Car.yaw)*2.7f,-1.f,1.f),0,0);
   }
   Rebuild+=.05f;Refresh();
   FVector Loc=GetActorLocation();
   FVector Camera=Loc+(I==8?FVector(-365,310,96):FVector(-690,730,330));
   FVector Target=Loc+(I==8?FVector(-65,35,15):FVector(60,0,10));
   Follow->SetWorldLocationAndRotation(Camera,(Target-Camera).Rotation());
   if(Local==76){UE_LOG(LogTemp,Display,TEXT("P42 contact x=%.3f water=%.4f sink=%.4f spray=%d"),Car.x,Car.ford,Car.sink,Drops.Num());}
  }
  if(Local==76)FScreenshotRequest''')
change('ProjectSavedDir()/TEXT("FinalPhotos")','ProjectSavedDir()/TEXT("Review42")')
change('FMath::Min(1.f,Side*.5f),1).ToFColor','FMath::Min(1.f,Side*.5f)*.45f+.55f*FMath::Clamp((FMath::Abs(P.y-rb::road(P.x))-Side)*.25f,0.f,1.f),1).ToFColor')
p.write_text(s)
header=dst/'Trail.h'
s=(u/'Source/Ridgebound/Trail.h').read_text()
assert s.count('int32 LandCenter=')==1
header.write_text(s.replace('int32 LandCenter=', 'TWeakObjectPtr<class AExponentialHeightFog> ValleyHaze;\n int32 HazeStep=-1;\n int32 LandCenter='))
hud=dst/'TrailHUD.cpp'
s=hud.read_text().replace('Left: dry   /   Right: mud','Blue: dry   /   Gold: mud').replace('Deep mud   /   L low gear','Bog   /   L + right edge')
s=s.replace('  FString::Printf(TEXT("Lookout', '''  ((S.x>348 && S.x<1240)||(S.x>1555 && S.x<2330))?
   (FMath::Abs(S.y-rb::bypass(S.x))<FMath::Abs(S.y-rb::road(S.x))?TEXT("Blue ridge   /   dry"):TEXT("Gold trail   /   wet")):
  FString::Printf(TEXT("Lookout''')
hud.write_text(s)
m=(stage/'Saved/P41/Graph.py').read_text().replace('Ridgebound/P41','Ridgebound/P42').replace('M_Trail','M_Loam')
m=m.replace('float wet=saturate(BlendData.g+marks.b*.65);','''float noiseField=Texture2DSample(NoiseTex,NoiseTexSampler,uv*.23+grain*.035).r-.5;
float wet=saturate(BlendData.g*(1+noiseField*.68+grain*.35)+marks.b*.65);
float pool=smoothstep(.53,.95,wet+.09*grain+.15*noiseField);
float sheen=saturate(pool+marks.r*1.7);''')
m=m.replace('float streak=', '''float ridgeMask=smoothstep(.48,.54,BlendData.b);
float wheelUV=saturate((BlendData.b-.55*ridgeMask)/.45);
float streak=''').replace('BlendData.b*2-.91','wheelUV*2-.91')
m=m.replace('float3 clay=', '''lane=lerp(lane,lerp(lane,lane.bgr,.35)*float3(1.34,1.42,1.44),ridgeMask);
lane*=.92+.22*noiseField+.12*grain;
float3 clay=''')
m=m.replace('bank*=TINT;', '''lane=lerp(lane,clay*float3(.34,.29,.21),.63*sheen);
bank*=TINT*(.92+.41*noiseField+.13*grain);''')
m=m.replace('.78-.53*wet,.89,edge)+.14*grain-.24*marks.r', '.81-.37*wet-.27*sheen,.89,edge)+.17*grain-.19*marks.r')
m=m.replace('n*.86+d*3*fade.x*fade.y','n*(.91-.59*sheen)+d*4.2*fade.x*fade.y')
m=m.replace('float2 soilUV=uv*1.09','float2 soilUV=uv*1.26')
water=(u/'Tools/ue_blackpine_ford.py').read_text().replace('Habitat2/Blackpine','P42').replace('M_FordContact','M_Current')
water=water.replace('Clock*.35','Clock*.62').replace('foam+.61*shore','foam+.78*shore')
water=water.replace('fan*.92','fan*1.15').replace('trail*.31','trail*.39')
water=water.replace('.025,.012,.015','.021,.011,.012').replace('(.009,.023,.018)','(.007,.020,.016)')
(stage/'Saved/P42/Graph.py').write_text(m+'\n'+water)
