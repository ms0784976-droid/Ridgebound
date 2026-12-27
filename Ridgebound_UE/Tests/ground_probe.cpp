// Standalone probe of the same delivery triangles used by Trail.cpp.
// Compare identical XY positions before and after a candidate edge refinement.
#include "Forest.h"
#include <algorithm>
#include <cstdio>
#include <random>
#include <vector>
using rb::Vec;
struct Probe {
    int layer=-1;
    struct Face { Vec a,b,c; };
    std::vector<Face> faces;
    void tri(float x,float y,float z,float u,float v,float w,float f,float g,float h,unsigned){
        faces.push_back({{x,y,z},{u,v,w},{f,g,h}});
    }
};
struct Sample { float x,y; int index; };
using Points=std::vector<Sample>;
struct Trial {
    float tolerance;
    int triangles=0;
    float error[1000]={};
    void visit(Vec a,Vec b,Vec c,const Points& pts,int depth=0){
        Vec corners[]={a,b,c};
        int split=-1;
        float longest=0;
        Vec mid{};
        if(tolerance>0 && depth<22)for(int i=0;i<3;i++){
            Vec p=corners[i],q=corners[(i+1)%3],m=(p+q)*.5f;
            float z=rb::ground(m.x,m.y);
            float length=(p.x-q.x)*(p.x-q.x)+(p.y-q.y)*(p.y-q.y);
            if(length>longest && length>.0001f && (length>16 || rb::absr(z-m.z)>tolerance)){
                split=i; longest=length; mid={m.x,m.y,z};
            }
        }
        if(split>=0){
            Vec p=corners[split],q=corners[(split+1)%3],r=corners[(split+2)%3];
            Points l,h;
            for(auto s:pts){
                auto side=[&](float x,float y){return (x-r.x)*(mid.y-r.y)-(y-r.y)*(mid.x-r.x);};
                (side(s.x,s.y)*side(p.x,p.y)>=0?l:h).push_back(s);
            }
            visit(p,mid,r,l,depth+1); visit(mid,q,r,h,depth+1);return;
        }
        ++triangles;
        for(auto s:pts){
            Vec n=(b-a).cross(c-a);
            float z=a.z-((s.x-a.x)*n.x+(s.y-a.y)*n.y)/n.z;
            error[s.index]=100*rb::absr(rb::ground(s.x,s.y)-z);
        }
    }
};
int main(){
    for(int region=0;region<4;region++){
        rb::setRegion(region);
        Probe g;
        for(int k=0;k<12;k++)rb::pine::land(g,k);
        std::mt19937 rng(5817);
        std::vector<Points> points(g.faces.size());
        for(int i=0;i<1000;i++){
            auto k=rng()%g.faces.size();
            auto f=g.faces[k];
            float u=float(rng()%100000)/100000,v=float(rng()%100000)/100000;
            if(u+v>1){u=1-u;v=1-v;}
            Vec p=f.a*(1-u-v)+f.b*u+f.c*v;
            points[k].push_back({p.x,p.y,i});
        }
        for(float tol:{0.f,.015f,.008f}){
            if(region && tol)continue;
            Trial t{tol};
            for(size_t i=0;i<g.faces.size();i++){
                auto f=g.faces[i];t.visit(f.a,f.b,f.c,points[i]);
            }
            std::sort(t.error,t.error+1000);
            printf("%d,%.3f,%d,%.4f,%.4f,%d\n",region,tol,t.triangles,t.error[949],t.error[999],
                int(t.error+1000-std::upper_bound(t.error,t.error+1000,3.f)));
        }
    }
}
