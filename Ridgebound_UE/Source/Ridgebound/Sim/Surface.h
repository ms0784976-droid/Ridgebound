#pragma once
#include "MathRB.h"
namespace rb {
// Stable material indices shared by the renderer, asset preparation and game.
enum Finish { Plain=0, Dirt, Moss, Wood, Granite, Deck, Gravel, Sludge, 
 Needles, Stream, Lacquer, Windshield, AlloyMetal, Rubber, HeadLamp, TailLamp, Rut, FinishCount };
inline int finish(unsigned col,int mode){
 if(mode>=0)return mode;
 if(mode==-2){
  switch(col){
   case 0xD78923:case 0xF0A83F:case 0xAB601C:case 0xA43920:return Lacquer;
   case 0x20363E:case 0x3B545D:case 0x76929B:return Windshield;
   case 0x333C3D:case 0x58605D:case 0xA8A9A0:case 0x77766A:case 0x73736A:return AlloyMetal;
   case 0x242526:case 0x30302D:case 0x393631:case 0x4C4235:case 0x343432:return Rubber;
   case 0xFBC871:case 0xFFF8D4:return HeadLamp;
   case 0xFE4431:case 0xC92D1C:return TailLamp;
  }
 }else{
  switch(col){
   case 0x4b3929:case 0x613822:case 0x4e382a:case 0x705139:case 0x503528:case 0x493522:case 0x644930:return Wood;
   case 0x82462d:case 0x44645b:case 0x372c25:case 0x203731:case 0x74472e:case 0x886241:case 0x5c3d27:case 0x4c3825:return Deck;
   case 0x65645b:case 0x74776a:case 0x74685a:case 0x8a8776:return Granite;
   case 0x23454b:case 0x283338:case 0x243133:return Windshield;
   case 0x456f72:case 0x477475:case 0x4c7875:return Stream;
   case 0x2e201a:case 0x4c3527:return Rut;
   case 0xffb63d:case 0xf8d9a0:return HeadLamp;
  }
 }
 return Plain;
}
// Projection in metres. Card indices encode a matched pair of UV triangles.
inline Vec coords(Vec p,Vec n,int surface,int corner){
 if(surface==Needles){
  constexpr float uv[6][2]={{0,1},{1,1},{1,0},{0,1},{1,0},{0,0}};
  int tile=corner/6;corner%=6;
  return {(float(tile%4)+.006f+.988f*uv[corner][0])*.25f,(float(tile/4)+.006f+.988f*uv[corner][1])*.25f,0};
 }
 float scale=surface==Granite?.24f:surface==Wood?.52f:surface==Sludge?.34f:surface==Deck?.32f:.26f;
 if(surface==Stream)scale=.43f;
 if(surface>=Lacquer && surface<=TailLamp)scale=.68f;
 if(absr(n.z)>.57f || surface==Rut || surface==Dirt || surface==Sludge || surface==Moss || surface==Gravel)
  return {p.x*scale,p.y*scale,0};
 return { (absr(n.x)>absr(n.y)?p.y:p.x)*scale,-p.z*scale,0 };
}
}
