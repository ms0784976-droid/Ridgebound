#pragma once
#include "Drive.h"
namespace rb {
// S5 test-only binary v2. Fixed little-endian IEEE 754 payload for Win64 and wasm32 only.
// Never put a pointer, a platform-sized type, or an owning object in State.
// Change the version and add a migration before changing v1.
struct Record {
 unsigned magic=0x32534252u,version=2,serial=0,guard=0;
 State data{};
 unsigned digest()const{
  unsigned value=2166136261u^serial;
  const auto* p=reinterpret_cast<const unsigned char*>(&data);
  for(unsigned i=0;i<sizeof(State);i++)value=(value^p[i])*16777619u;
  return value;
 }
 void capture(const Drive& d,unsigned seq){data=d.s;serial=seq;guard=digest();}
 bool ok()const{return magic==0x32534252u && version==2 && serial>0 && guard==digest() && validState(data);}
};
static_assert(sizeof(int)==4 && sizeof(float)==4 && sizeof(Track)==16,"Unsupported target");
static_assert(sizeof(Record)==12536,"Blackpine snapshot layout changed; migrate and version the record");
}
