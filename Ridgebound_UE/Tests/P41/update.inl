using namespace passTiles;
 const int Center=FMath::Clamp(FMath::FloorToInt((X+100)/50),0,67);
 const bool Jump=TileIDs.IsEmpty()||FMath::Abs(Center-LandCenter)>2;
 const double Start=FPlatformTime::Seconds();
 if(Jump)stop();
 auto install=[&](int Id,const TSharedPtr<G3::Feed>& Mesh){
  int Index=TileIDs.IndexOfByKey(-1);
  if(Index==INDEX_NONE){Index=TileIDs.Add(-1);Tiles.Add(NewMesh());}
  Mesh->upload(Tiles[Index],Soil.Last());
  TileIDs[Index]=Id;
 };
 if(Job.IsValid()){
  if(!Job.IsReady())return;
  auto Done=Job.Get();Job=decltype(Job)();
  install(PassTileId,Done);
  PassTileId=-1;
 }
 if(Center==LandCenter && !Jump)return;
 for(int I=0;I<TileIDs.Num();++I){
  if(TileIDs[I]>=8*Across && FMath::Abs(TileIDs[I]/Across-Center)>6){
   Tiles[I]->ClearAllMeshSections();TileIDs[I]=-1;
  }
 }
 for(int Radius=0;Radius<=5;++Radius){
  for(int Side:{1,-1}){
   int Col=Center+Radius*Side;
   if(Col<0 || Col>=68 || (!Radius && Side<0))continue;
   for(int Row:{2,3,1,4,0,5}){
    int Id=Col*Across+Row;
    if(TileIDs.Contains(Id))continue;
    if(Jump){install(Id,make(Id));continue;}
    PassTileId=Id;
    Job=Async(EAsyncExecution::ThreadPool,[Id]{return passTiles::make(Id);});
    return;
   }
  }
 }
 LandCenter=Center;
 if(Jump){UE_LOG(LogTemp,Display,TEXT("P41 prime center=%d pool=%d ms=%.2f"),Center,Tiles.Num(),1000*(FPlatformTime::Seconds()-Start));
 }else UE_LOG(LogTemp,Display,TEXT("P41 ready center=%d x=%.2f pool=%d"),Center,X,Tiles.Num());
