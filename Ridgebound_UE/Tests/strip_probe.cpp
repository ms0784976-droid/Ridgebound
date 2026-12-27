#include "LandDetail.h"
#include <algorithm>
#include <set>
#include <chrono>
#include <random>
#include <vector>
#include <cstdio>
#include <cmath>
#include <cstdlib>

struct Sink {
    struct Triangle {rb::Vec a,b,c;};
    std::vector<Triangle> triangles;
    int layer=-1,id=0,count=0;
    std::set<std::pair<float,float>> left,right;
    void face(rb::Vec a,rb::Vec b,rb::Vec c,unsigned){
        for(auto v:{a,b,c}){
            if(v.x==id*10)left.emplace(v.y,v.z);
            if(v.x==(id+1)*10)right.emplace(v.y,v.z);
        }
        triangles.push_back({a,b,c});
        count++;
    }
};
int main(){
    std::mt19937 rng(234987);
    float peakCm=0;
    int samples=0,failures=0;
    std::vector<double> times;
    int low[140],high[140];
    std::set<std::pair<float,float>> previous;
    for(int i=0;i<140;i++){
        int id=i-10;
        Sink a,b;
        a.id=b.id=id;
        rb::detail::Surface<Sink> nearSurface{a,true,id},farSurface{b,false,id};
        auto start=std::chrono::steady_clock::now();
        rb::pine::land(nearSurface,i/10-1,(i%10)*10,10);
        rb::pine::land(farSurface,i/10-1,(i%10)*10,10);
        times.push_back(std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count());
        if(!a.count || !b.count || a.left!=b.left || a.right!=b.right || (i&&a.left!=previous)){
            printf("seam %d %zu %zu %zu %zu %zu\n",id,a.left.size(),b.left.size(),a.right.size(),b.right.size(),previous.size());
            for(auto p:a.left)if(!b.left.count(p))printf("extra %.6f %.6f\n",p.first,p.second);
            for(auto p:b.left)if(!a.left.count(p))printf("missing %.6f %.6f\n",p.first,p.second);
            return 1;
        }
        if(id>=0 && id<120)for(int j=0;j<(id%3==0?9:8);j++){
            auto t=a.triangles[rng()%a.triangles.size()];
            float u=(rng()%100000)*.00001f,v=(rng()%100000)*.00001f;
            if(u+v>1){u=1-u;v=1-v;}
            auto p=t.a*(1-u-v)+t.b*u+t.c*v;
            float cm=100*std::abs(p.z-rb::ground(p.x,p.y));
            peakCm=std::max(peakCm,cm);
            if(!std::isfinite(cm)||cm>3)failures++;
            samples++;
        }
        previous=a.right;
        low[i]=b.count;high[i]=a.count;
    }
    int peak=0;
    for(int center=0;center<=120;center++){
        int total=0;
        for(int i=0;i<140;i++) total+=std::abs(i-10-center)<=rb::detail::Radius?high[i]:low[i];
        peak=std::max(total,peak);
        if(center==19 || center==47 || center==49)printf("center=%d triangles=%d\n",center,total);
    }
    printf("seams=139 peak=%d\n",peak);
    printf("samples=%d peakCm=%.5f over3cm=%d\n",samples,peakCm,failures);
    std::sort(times.begin(),times.end());
    printf("probeMedianMs=%.3f probeP95Ms=%.3f\n",times[70],times[132]);
    return samples!=1000 || failures!=0;
}
