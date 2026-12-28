#pragma once
#include "Drive.h"
#include <stddef.h>
namespace rb {
// Win64 and wasm32 share little-endian IEEE 754. No pointers or platform-sized fields.
struct Record {
 unsigned magic=0x32534252u,version=4,serial=0,guard=0;
 State data{};
 static constexpr unsigned V2Size=12536,V3Size=15652;
 unsigned digest(unsigned count=sizeof(State))const{
  unsigned value=2166136261u^serial;
  const auto* p=reinterpret_cast<const unsigned char*>(&data);
  for(unsigned i=0;i<count;i++)value=(value^p[i])*16777619u;
  return value;
 }
 void capture(const Drive& d,unsigned seq){data=d.s;version=4;serial=seq;guard=digest();}
 bool ok()const{return magic==0x32534252u && version==4 && serial>0 && guard==digest() && validState(data);}
 bool decode(const unsigned char* src,unsigned n){
  if(!src || (n!=V2Size && n!=V3Size && n!=sizeof(Record)))return false;
  Record r;
  auto* dst=reinterpret_cast<unsigned char*>(&r);
  for(unsigned i=0;i<n;i++)dst[i]=src[i];
  if(n==V3Size){
   if(r.magic!=0x32534252u || r.version!=3 || !r.serial || r.guard!=r.digest(V3Size-16) || !validState(r.data))return false;
   r.version=4;r.guard=r.digest();
  }
  if(n==V2Size){
   if(r.magic!=0x32534252u || r.version!=2 || r.serial==0 || r.guard!=r.digest(V2Size-16) || !validState(r.data))return false;
   for(auto& depth:r.data.cut)depth=minr(.34f,r.data.sink);
   for(int i=0;i<r.data.rutCount;i++)for(auto& depth:r.data.groove[i])
    depth=static_cast<unsigned char>(minr(255.f,r.data.ruts[i].depth*750.f+.5f));
   r.version=4;r.guard=r.digest();
  }
  if(!r.ok())return false;
  *this=r;return true;
 }
};
static_assert(sizeof(int)==4 && sizeof(float)==4 && sizeof(Track)==16,"Unsupported target");
static_assert(offsetof(State,cut)==12520,"v2 payload layout changed");
static_assert(offsetof(State,frameLoss)==15636,"v3 layout changed");
static_assert(sizeof(Record)==15688,"Version and migrate changed snapshots");
}
