{
const float X=30,Y=H-107;
 Panel(X,Y,386,80,Ink);
 const float U=358.f/3200;
 auto MapY=[&](float V){return Y+46+V*.32f;};
 for(int I=0;I<3200;I+=20){
  for(int J=0;J<2;J++){
   auto Lane=J?rb::bypass:rb::road;
   if(J && Lane(I)==rb::road(I))continue;
   DrawLine((X+14+I*U)*Scale,MapY(Lane(I))*Scale,(X+14+(I+20)*U)*Scale,MapY(Lane(I+20))*Scale,
    J?FLinearColor(.13f,.64f,.94f):Gold,1.75f*Scale);
  }
 }
 const auto* Gates=rb::Survey?rb::posts:rb::deliveryGates;
 for(int I=0;I<4;I++)Panel(X+11+Gates[I]*U,MapY(rb::road(Gates[I]))-3,6,6,I<S.passed?FLinearColor(.25f,.97f,.43f):White);
 Panel(X+11+S.checkpoint*U,Y+64,6,7,FLinearColor(.25f,.97f,.43f));
 Panel(X+10+S.x*U,MapY(S.y)-4,9,9,White);
 Text(X+14,Y+6,FString::Printf(TEXT("P    /    TAB        %04d m     %d CR      %s"),FMath::Max(0,3200-int(S.x)),S.credits,Rig->SaveFlag()),White,1.08f);
 const float Grip=FMath::Clamp(1.f-FMath::Abs(S.slip),0.f,1.f);
 Panel(GaugeX,GaugeY-6,177,4,Track);
 Panel(GaugeX,GaugeY-6,177*Grip,4,Grip<.5f?Gold:FLinearColor(.32f,.87f,.65f));
 if(S.stage==1 && S.passed<4 && FMath::Abs(S.x-Gates[S.passed])<130){
  const float Gate=Gates[S.passed];
  for(int I=0;I<2;I++){
   float Lane=I?rb::bypass(Gate):rb::road(Gate);
   if(I&&FMath::Abs(Lane-rb::road(Gate))<5)continue;
   const FVector World(Gate*100,Lane*100,rb::ground(Gate,Lane)*100+260);
   FVector2D Screen;
   if(PlayerOwner->ProjectWorldLocationToScreen(World,Screen,true)){
    const float Ux=Screen.X/Scale,Vy=Screen.Y/Scale;
    if(Vy<150||Vy>H-130)continue;
    Panel(Ux-22,Vy-14,44,26,Ink);
    Text(Ux-16,Vy-11,FString::Printf(TEXT("%dm"),int(FMath::Abs(Gate-S.x))),I?FLinearColor(.13f,.64f,.94f):Gold,1.f);
   }
  }
 }
}
