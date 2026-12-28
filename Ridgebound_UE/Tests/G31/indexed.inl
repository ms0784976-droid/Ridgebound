// Exact 1/32 m lattice keys cover the dyadic centres of the smallest cells.
struct Feed {
 TrailRuntime::Section Mesh;
 TMap<uint32,int32> Table;
 int vertex(rb::Vec P){
  const uint32 Key=(uint32(FMath::RoundToInt((P.x-400)*32))<<16)|uint32(FMath::RoundToInt((P.y+120)*32));
  if(auto* Existing=Table.Find(Key))return *Existing;
  const int Index=Mesh.Points.Add(TrailRuntime::WorldPos(P));
  Table.Add(Key,Index);
  Mesh.Normals.Add(FVector::ZeroVector);
  Mesh.UV.Emplace((P.x-500)*.26f,P.y*.26f);
  const float Side=rb::minr(rb::absr(P.y-rb::road(P.x)),rb::absr(P.y-rb::bypass(P.x)));
  const float Edge=3.55f+.26f*rb::sinr(P.x*.69f+P.y*1.3f)+.11f*rb::sinr(2.5f*P.x);
  Mesh.Colors.Add(FLinearColor(FMath::Clamp(.5f+(Side-Edge)*.39f,0.f,1.f),
    rb::mud(P.x,P.y),FMath::Min(1.f,Side*.5f),1).ToFColor(false));
  return Index;
 }
 void face(rb::Vec A,rb::Vec B,rb::Vec C,unsigned){
  const int I=vertex(A),J=vertex(B),K=vertex(C);
  Mesh.Indices.Append({I,K,J});
  const FVector N=FVector::CrossProduct(Mesh.Points[J]-Mesh.Points[I],Mesh.Points[K]-Mesh.Points[I]);
  for(int Index:{I,J,K})Mesh.Normals[Index]+=N;
 }
 void upload(UProceduralMeshComponent* Part,UMaterialInterface* Layer){
  for(FVector& N:Mesh.Normals){
   N.Normalize();
   Mesh.Tangents.Emplace((FVector::ForwardVector-N*N.X).GetSafeNormal(),false);
  }
  Part->CreateMeshSection(0,Mesh.Points,Mesh.Indices,Mesh.Normals,Mesh.UV,Mesh.Colors,Mesh.Tangents,false);
  Part->SetMaterial(0,Layer);
 }
};
