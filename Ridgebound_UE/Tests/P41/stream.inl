namespace passTiles {
constexpr int Across=6,Total=68*Across;
static TArray<uint8> Heights;
static TFuture<TSharedPtr<G3::Feed>> Job;
static int PassTileId=-1;
static void stop(){
 if(Job.IsValid()){Job.Wait();Job=decltype(Job)();}
 PassTileId=-1;
}
static void mount(){
 stop();
 TArray<uint8> Mask;
 const FString Dir=FPaths::ProjectSavedDir()/TEXT("P41");
 if(!FFileHelper::LoadFileToArray(Heights,*(Dir/TEXT("Blackpine.r16"))) ||
    !FFileHelper::LoadFileToArray(Mask,*(Dir/TEXT("Mud.r8"))) ||
    Heights.Num()!=2*rb::pass::N || Mask.Num()!=rb::pass::N ||
    !rb::mountPass(reinterpret_cast<const uint16*>(Heights.GetData()),Mask.GetData())){
  UE_LOG(LogTemp,Fatal,TEXT("P41 terrain pair invalid"));
 }
}
static TSharedPtr<G3::Feed> make(int Id){
 int X=(Id/Across)*50-100,Y=(Id%Across)*40-120;
 auto F=MakeShared<G3::Feed>();
 stitch::build(*F,reinterpret_cast<const uint16*>(Heights.GetData())+(120+Y)*rb::pass::W+100+X,rb::pass::W,225.f,X,Y,50,40);
 return F;
}
}
