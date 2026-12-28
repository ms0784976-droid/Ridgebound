#pragma once
#include "Forest.h"
#include <vector>

namespace rb::detail {
// Choose the same split for a shared edge from either incident triangle.
// Strip borders get identical samples at both detail levels.
constexpr int Width=10;
constexpr int Radius=4;
inline bool border(Vec a,Vec b){
    return a.x==b.x && a.x==float(int(a.x/Width)*Width);
}
// A cache lives for one strip, so the region and physical field never change.
struct Midpoints {
    std::vector<Vec> slots=std::vector<Vec>(16384,Vec{-10000,0,0});
    float at(float x,float y){
        unsigned key=unsigned(int(x*1024))*73856093u ^ unsigned(int(y*1024))*19349663u;
        Vec& v=slots[(key^(key>>14))&16383u];
        if(v.x!=x || v.y!=y)v={x,y,ground(x,y)};
        return v.z;
    }
};
inline int splitEdge(Vec a,Vec b,Vec c,Vec& mid,float tolerance,bool nearField,Midpoints* cache=nullptr){
    if(maxr(a.x,maxr(b.x,c.x))-minr(a.x,minr(b.x,c.x))<.0005f)return -1;
    Vec corners[]={a,b,c};
    int split=-1;
    float longest=0;
    for(int i=0;i<3;i++){
        Vec p=corners[i],q=corners[(i+1)%3];
        const bool seam=border(p,q);
        if(!nearField && !seam)continue;

        float length=(p.x-q.x)*(p.x-q.x)+(p.y-q.y)*(p.y-q.y);
        if((!seam && length<=longest) || length<=.0001f)continue;
        Vec m=(p+q)*.5f;
        float z=cache?cache->at(m.x,m.y):ground(m.x,m.y);
        const bool bog=length>.0324f && m.x>469 && m.x<521 && absr(m.y-road(m.x))<3.6f;
        if(bog || length>16 || absr(z-m.z)>tolerance){
            split=i;longest=length;mid={m.x,m.y,z};
            if(seam)return split;
        }
    }
    return split;
}
template<class G> struct Surface {
    G& sink;
    bool nearField;
    int strip;
    int layer=-1;
    Midpoints cache{};
    void emitLand(Vec a,Vec b,Vec c,unsigned color,int depth){
        Vec mid{};
        int i=depth<22?splitEdge(a,b,c,mid,.015f,nearField,&cache):-1;
        if(i<0){sink.face(a,b,c,color);return;}
        Vec v[]={a,b,c};
        emitLand(v[i],mid,v[(i+2)%3],color,depth+1);
        emitLand(mid,v[(i+1)%3],v[(i+2)%3],color,depth+1);
    }
    void tri(float x,float y,float z,float u,float v,float w,float f,float g,float h,unsigned color){
        if(x<strip*Width || x>=(strip+1)*Width)return;
        sink.layer=layer;
        emitLand({x,y,z},{u,v,w},{f,g,h},color,0);
    }
};
}
