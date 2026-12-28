#pragma once
#include "MathRB.h"
#include "Surface.h"
#include "Relief.h"
#include "Traverse.h"
#include "Strata.h"

// Blackpine, west to east. Metres in world space. The simulation queries the
// same fields as both mesh builders. No random state or engine objects needed.
namespace rb {
inline int Region=0;
inline void setRegion(int i){Region=(i>=0&&i<4)?i:0;}
namespace pine {
inline float ramp(float a,float b,float v) {
    const float t=clampr((v-a)/(b-a),0.f,1.f);
    return t*t*(3.f-2.f*t);
}
inline float bell(float d,float inner,float outer) {
    return 1.f-ramp(inner,outer,absr(d));
}
inline float yard(float x) { return maxr(bell(x,25.f,84.f),bell(x-1200.f,27.f,84.f)); }
inline float bed(float x) {
    // Descend toward the water on both banks. The low pass follows the
    // streambed; the alternate route stays on a rock bench above it.
    const float ridge=2.f+0.007f*x+3.2f*sinr(x*.011f)+2.6f*sinr(x*.026f)+.34f*sinr(x*.114f);
    const float bank=4.85f+.022f*absr(x-477.f);
    const float variation=Region==1?(.012f*x+4.f*sinr(.016f*x)-1.5f*sinr(.034f*x)):
      (Region==2?(-.003f*x+1.78f*sinr(.023f*x)+1.14f*sinr(.038f*x)):0);
    if(Region==3)return 5.5f+.42f*sinr(x*.041f)+.25f*sinr(x*.086f);
    return variation*(1-bell(x-477,95,300))+ridge+bell(x-477.f,58.f,135.f)*(bank-ridge);
}
inline float riverX(float y) { return 477.f+1.9f*sinr(y*.13f); }
inline float split(float x) {
    if (x<=310.f || x>=670.f) return 0.f;
    const float t=sinr((x-310.f)*.00872664626f);
    return t*t;
}
} // namespace pine

inline float road(float x) {
    const float first=12.f*sinr(x*.0104719755f)+5.f*sinr(x*.0261799388f);
    const float north=13.f*sinr(x*.016f)+3.7f*sinr(.047f*x);
    const float south=-17.f*sinr(.0143f*x)+4.4f*sinr(.031f*x);
    float line=Region==1?north:Region==2?south:Region==3?18.f*sinr(x*.013f)+3.8f*sinr(x*.043f):first;
    return (1.f-pine::yard(x))*(line+(first-line)*pine::bell(x-477,96,247));
}
inline float bypass(float x) { return road(x)-46.f*pine::split(x); }

inline float mud(float x,float y) {
    if(tour::grid){
        const float moisture=Region==3?.33f:Region==1?.10f:.16f;
        return (1.f-tour::sample(x,y,true))*(tour::sample(x,y)<4.2f?.54f:moisture);
    }
    using namespace pine;
    const float delta=y-road(x);
    const float bog=bell(x-495.f,4.f,33.f)*bell(delta,2.7f,6.5f);
    const float entry=.52f*bell(x-453.f,4.f,23.f)*bell(delta+.6f,2.1f,6.f);
    const float pools=.33f*bell(x-174.f,2.f,17.f)*bell(delta-1.f,1.1f,3.5f)
                     +.43f*bell(x-905.f,4.f,26.f)*bell(delta+1.3f,1.3f,4.f);
    float extra=Region==1?.44f*bell(x-786,19,59)*bell(delta,1.9f,4.f):
      (Region==2?.48f*bell(x-244,13,42)*bell(delta,2.f,4.3f):0.f);
    if(Region==3)extra=.36f*bell(x-835,16,62)*bell(delta,1.7f,4.3f);
    return maxr(extra,maxr(bog,maxr(entry,pools)));
}
inline float ground(float x,float y) {
    if(tour::grid)return tour::sample(x,y);
    using namespace pine;
    const float lane=road(x), fork=split(x), high=lane-46.f*fork;
    const float side=minr(absr(y-lane),absr(y-high)), pad=yard(x);
    const float edge=ramp(3.f+14.f*pad,18.f+12.f*pad,side);
    const float pineFloor=2.8f+1.5f*sinr(.078f*x+.11f*y)+1.3f*sinr(.153f*y-.029f*x)
                          +.43f*sinr(.32f*x+.16f*y);
    const float hill=ramp(19.f,105.f,side)*(12.f+5.f*sinr(.045f*x+.043f*y)
                     +6.f*sinr(.105f*y-.024f*x));
    const float rise=7.2f*fork*ramp(5.f,35.f,lane-y);
    const float flat=x<600.f ? (Region==3?5.5f:2.f) : bed(1200.f);
    const float ripple=(.038f*sinr(.85f*x+.60f*y)+.044f*sinr(.97f*y-.41f*x))*(1.f-pad);
    const float base=bed(x)*(1.f-pad)+flat*pad;
    float z=base+hill+edge*pineFloor+ripple;
    if(Region==1)z+=ramp(9,72,side)*(31.f+12.f*sinr(.048f*x+.049f*y));
    if(Region==2)z+=ramp(11,36,side)*(7.3f+3.65f*sinr(x*.054f+y*.25f))+edge*1.9f*sinr(.14f*y+.036f*x);
    const float field=clampr(surveyed(Region,x,y),-9.f,9.f);
    if(Region==3){
        float bog=3.42f+.43f*sinr(y*.18f+x*.035f)+.46f*sinr(x*.103f-y*.12f)+.22f*field;
        z=base+ripple+(bog-base)*ramp(5.f+14*pad,16.f+12*pad,side);
    }else z+=ramp(8,52,side)*field;
    if (x>430.f && x<524.f) {
        const float dx=absr(x-riverX(y));
        const float channel=bell(dx,11.f,39.f)*ramp(-34.f,-11.f,y-lane);
        // Horizontal water surface at z=4. River widens & deepens downstream.
        const float lowerBank=ramp(4.f,18.f,y-lane);
        const float floorZ=3.69f+.073f*maxr(0.f,dx-5.5f)-.82f*lowerBank;
        z+=(floorZ+.4f*ripple-z)*channel;
    }
    const float rut=bell(side-.91f,.17f,.44f)*(.035f+.075f*mud(x,y))*(1.f-pad);
    return z-rut+rise+(Region==3?0.f:14.f)*maxr(ramp(1226.f,1300.f,x),ramp(36.f,100.f,-x));
}
inline float water(float x,float y) {
    if(tour::grid)return maxr(0.f,4.f-tour::sample(x,y));
    if(Region==3)return maxr(0.f,4.f-ground(x,y));
    return x>449.f && x<504.f && y>road(x)-28.f ? maxr(0.f,4.f-ground(x,y)) : 0.f;
}

namespace pine {
inline unsigned hash(unsigned k) {
    k^=k>>16; k*=0x7feb352du; k^=k>>15; k*=0x846ca68bu; return k^(k>>16);
}
inline float unit(unsigned seed) { return static_cast<float>(seed&65535u)/65535.f; }
inline int cell(float v) {
    const int n=static_cast<int>(v);
    return n-(v<static_cast<float>(n)?1:0);
}
inline bool insidePatch(float x,float y,float a,float b,float dx,float dy) {
    return absr(x-a)<=dx && absr(y-b)<=dy;
}
inline bool structure(float x,float y) {
    if (insidePatch(x,y,1.f,-12.f,9.8f,5.4f) || insidePatch(x,y,6.f,10.3f,7.2f,3.5f)) return true;
    if (insidePatch(x,y,1209.f,-12.f,5.3f,5.3f) || insidePatch(x,y,1201.f,12.f,8.f,5.f)) return true;
    if (insidePatch(x,y,477.f,8.f,20.f,3.5f)) return true;
    return (absr(x-16.f)<1.6f || absr(x-1185.f)<1.6f) && absr(absr(y)-6.6f)<1.25f;
}
struct Stand {
    float x,y,h;
    unsigned seed;
    bool rock;
};
inline bool windthrow(const Stand& s){return Region==0 && !tour::grid && !s.rock && s.seed%23u==0;}
// A cell owns one potential boulder or fir. Render and broad-phase queries
// address it by integer cell; reloading a chunk never moves an obstacle.
inline bool stand(int ix,int iy,Stand& s) {
    if (iy < -10 || iy>=10) return false;
    s.seed=hash(static_cast<unsigned>(313*ix+iy+7333));
    if ((s.seed&255u)>161u) return false;
    s.x=10.f*ix+1.25f+7.5f*unit(hash(s.seed+1u));
    s.y=10.f*iy+1.25f+7.5f*unit(hash(s.seed+2u));
    if (insidePatch(s.x,s.y,0.f,0.f,25.f,19.f) || insidePatch(s.x,s.y,1200.f,0.f,25.f,19.f)
        || insidePatch(s.x,s.y,477.f,0.f,21.f,19.f)) return false;
    if (minr(absr(s.y-road(s.x)),absr(s.y-bypass(s.x)))<8.5f || water(s.x,s.y)>.01f) return false;
    if(Region==3 && (s.seed%6)!=0)return false;
    if(Region==2 && (s.seed%4)!=0)return false;
    s.rock=Region==2 || (s.seed>>16)%8u==0u;
    s.h=.6f+unit(hash(s.seed+4u))*.7f;
    return true;
}
} // namespace pine

inline bool blocked(float x,float y) {
    if(tour::grid)return tour::blockedAt(x,y,Region);
    using namespace pine;
    if (x < -22.f || x > 1225.f || absr(y)>90.f || structure(x,y)) return true;
    const int ci=cell(x*.1f),cj=cell(y*.1f);
    for(int i=ci-1;i<=ci+1;++i) for(int j=cj-1;j<=cj+1;++j) {
        Stand s;
        if (!stand(i,j,s)) continue;
        const float r=s.rock ? 1.05f+1.65f*s.h : 1.32f;
        if ((s.x-x)*(s.x-x)+(s.y-y)*(s.y-y)<r*r) return true;
    }
    return false;
}
namespace pine {
// Moving transverse mesh knots follow the tracks and shoulders. Fixed
// background knots prevent cracks when sections of trail fork or rejoin.
struct Row {
    int n;
    Vec p[84];
    void add(float x,float y) {
        int i=0;
        while (i<n && p[i].y<y-.02f) ++i;
        if (i<n && absr(p[i].y-y)<.02f) return;
        for(int j=n;j>i;--j) p[j]=p[j-1];
        p[i]={x,y,ground(x,y)};
        ++n;
    }
    void make(float x) {
        n=0;
        const float middle=road(x),alt=bypass(x);
        const float offsets[10]={.54f,.73f,1.10f,1.29f,2.4f,3.35f,4.55f,6.4f,8.f,10.f};
        for (int r=0;r<(middle==alt?1:2);++r) {
            const float y=r?alt:middle;
            for (int i=0;i<10;++i) {
                add(x,y-offsets[i]); add(x,y+offsets[i]);
            }
        }
        // Tessellate the edge of the gravel pad. Otherwise the material boundary
        // alternates across ten-metre triangles when viewed toward the mill.
        if (yard(x)>.001f){
            const float radius=3.55f+12.f*yard(x);
            for(int side=-1;side<=1;side+=2){
                for(int k=-2;k<=2;k++){
                    add(x,middle+side*(radius+.42f*k));
                }
            }
        }
        for (int j=-12;j<=12;++j) {
            const float y=10.f*j;
            if (minr(absr(y-alt),absr(y-middle))>6.f) add(x,y);
        }
    }
};
inline unsigned tint(float x,float y,unsigned seed) {
    const float d=absr(y-road(x)),e=absr(y-bypass(x)),v=minr(d,e),wet=mud(x,y);
    const bool shade=seed%3u==0u;
    if (v<3.33f) {
        const bool rut=v>.54f && v<1.30f;
        if (wet>.28f) return rut ? (shade?0x69584b:0x433326) : (shade?0x6a4935:0x593e2d);
        if (e<d) return rut ? 0x746651 : (shade?0x978974:0x918675);
        if (rut) return shade?0x695444:0x725f4e;
        if (v>2.43f) return shade?0x796745:0x827151;
        return shade?0x917659:0x9b8164;
    }
    if (yard(x)>.83f && v<16.f) return shade?0x867158:0x907d61;
    if (x>447.f && x<508.f && y>road(x)-12.f && ground(x,y)<4.75f)
        return shade?0x493d32:0x564a3c;
    if (v<4.5f) return shade?0x837241:0x756635;
    if (v>73.f) return shade?0x465658:0x4c5e57;
    if (v>17.f) return shade?0x435237:0x394b31;
    return shade?0x66723c:0x5f7039;
}
template<class G> inline void land(G& g,int chunk,int first=0,int count=100) {
    Row rows[2];
    const float start=100.f*chunk;
    rows[first&1].make(start+float(first));
    unsigned seed=hash(static_cast<unsigned>(39+chunk));
    // A row pair emits nA+nB-2 triangles. Advance the tint seed
    // over skipped pairs without evaluating their materials.
    if(first){
        Row prev;
        for(int i=0;i<first;i++){
            prev.make(start+float(i));
            seed+=unsigned((i?2:1)*prev.n-2);
        }
        seed+=unsigned(rows[first&1].n);
    }
    for (int slice=first;slice<first+count;++slice) {
        const Row& a=rows[slice&1];
        Row& b=rows[1-(slice&1)];
        b.make(start+float(slice+1));
        int i=0,j=0;
        while (i+1<a.n || j+1<b.n) {
            const Vec p=a.p[i],q=b.p[j];
            const bool advance=(j+1>=b.n) || (i+1<a.n && absr(a.p[i+1].y-q.y)<absr(b.p[j+1].y-p.y));
            const Vec r=advance ? a.p[++i] : b.p[++j];
            const unsigned color=tint((p.x+q.x+r.x)/3.f,(p.y+q.y+r.y)/3.f,hash(seed++));
            const float x=(p.x+q.x+r.x)/3.f,y=(p.y+q.y+r.y)/3.f;
            const float shoulder=minr(absr(y-road(x)),absr(y-bypass(x)));
            const float edge=3.55f+.26f*sinr(x*.69f+y*1.3f)+.11f*sinr(2.5f*x);
            g.layer=shoulder>68?Granite:(shoulder>edge+yard(x)*12?Moss:
                (mud(x,y)>.25f?Sludge:((yard(x)>.66f||absr(y-bypass(x))<absr(y-road(x)))?Gravel:Dirt)));
            const bool trail=shoulder<edge+yard(x)*12.f;
            const unsigned alpine=trail?(mud(x,y)>.22f?0x786d66:0xabb5bb):0xe6f2f8;
            const unsigned mesa=trail?0xcf9253:0xc16c3b;
            g.tri(p.x,p.y,p.z,q.x,q.y,q.z,r.x,r.y,r.z,Region==1?alpine:Region==2?mesa:Region==3?(trail?0x776550:0x697043):color);
            g.layer=-1;
        }
    }
}
template<class G> inline void boulder(G& g,Vec origin,Vec dims,unsigned seed,int kind,unsigned tint) {
    if(g.place && g.place(g.instanceContext,48+int(seed%12),origin,dims,unit(seed)*6.28f))return;
    Vec shape[42];
    const float yaw=unit(seed)*6.28f,c=cosr(yaw),s=sinr(yaw);
    for(int i=0;i<42;i++){
        const auto& v=StoneVerts[kind][i];
        float x=v[0]*dims.x,y=v[1]*dims.y;
        shape[i]=origin+Vec{c*x-s*y,s*x+c*y,dims.z*(v[2]+.18f*v[0]*sinr(yaw))};
    }
    int previous=g.layer;g.layer=Granite;
    for(const auto& f:StoneFaces)g.face(shape[f[0]],shape[f[1]],shape[f[2]],tint);
    g.layer=previous;
}
template<class G> inline void plant(G& g,float x,float y,float z,float h,float aspect,unsigned seed,int type,int planes=2) {
    if(g.place && type>=6 && type<15){
        const unsigned r=hash(seed+52);
        const int species=type==8?6+int(r%2):type==6?8:type==13?14:type==11?11:
            r%17==1?13:r%9==0?12:r%7==1?15:9+int(r%2);
        const float size=species==12||species==13?.85f:species==15?h*.54f:h;
        const float soil=ground(x,y);
        const float slope=absr(ground(x+.45f,y)-soil)+absr(ground(x,y+.45f)-soil);
        if(slope>.65f || water(x,y)>.12f)return;
        if(g.place(g.instanceContext,species*3+int(hash(r)%3),{x,y,soil-.025f},{size,size,size},unit(seed)*6.28f))return;
    }
    const unsigned tone=unsigned(167.f+87.f*unit(hash(seed+91u)));
    const float phi=unit(seed)*3.14f,w=h*aspect*.5f;
    for(int k=0;k<planes;k++){
        float a=phi+3.141593f*k/planes;
        Vec v{w*cosr(a),w*sinr(a),0},base{x,y,z},tip=base+Vec{h*.037f*sinr(phi*5),h*.014f,h};
        g.canopy(base-v,base+v,tip+v,tip-v,tone*0x010101u,type);
    }
}
template<class G> inline void timber(G& g,const Stand& s) {
    float x=s.x,y=s.y,z=ground(x,y),w=s.h;
    if(s.rock){
        boulder(g,{x,y,z+.23f*w},{2.45f*w,1.94f*w,2.12f*w},s.seed,(s.seed>>11)%4+(Region==2?4:0),Region==2?0xd8ab87:0x928f83);
        return;
    }
    if(windthrow(s)){
        const float yaw=unit(s.seed)*6.28f;
        if(g.place && g.place(g.instanceContext,15+int(hash(s.seed)%3),{x,y,z},{1.9f,1.3f,1.3f},yaw))return;
        const Vec axis{1.29f*cosr(yaw),1.29f*sinr(yaw),0};
        const Vec p{x,y,z+.16f};
        g.tube(p-axis,p+axis,.20f,.14f,0x4b3929,8);
        return;
    }
    unsigned r=hash(s.seed+9u);
    float h=w*(14.f+unit(hash(s.seed+7u))*9.f);
    int type=Region==3?4:Region==1?3:int(r%3);
    if((r%17)==2)type=5;
    if(type>=4)h*=.65f;
    if(g.place){
        const int species=type==5?4:w<.74f?3:type;
        const float wide=w*1.29f;
        if(g.place(g.instanceContext,3*species+int(hash(r+29)%3),{x,y,z},{wide,wide,h*.10f},unit(s.seed)*6.28f))return;
    }
    float width=type==4?.87f:type==2?.37f:.54f;
    float scale=type==4?.73f:type==5?.96f:.59f;
    g.tube({x,y,z-1.25f},{x,y,z+scale*h},w*.225f,.062f,0x4b3929,7);
    plant(g,x,y,z-.25f,h,width,s.seed,type,3);
    if(type<=2){
        for(int m=0;m<4;m++){
            float a=unit(hash(s.seed+m))*6.28f;
            float k=z+h*(.17f+.078f*m);
            Vec root{x,y,k},side{cosr(a)*h*.222f,sinr(a)*h*.222f,-.035f*h};
            Vec up{0,0,.055f*h};
            g.canopy(root-up,root+side-up,root+side+up,root+up,0xc7cbb6,15);
        }
    }
}
template<class G> inline void herb(G& g,float x,float y,float z,unsigned r,bool dense) {
    const float v=unit(hash(r+3)),f=unit(hash(r+9));
    int n=int(r%100);
    int t=Region==0?(n<29?8:n<38?6:n<45?13:n<91?9:11):
          Region==1?(n<34?11:14):
          Region==2?(n<25?12:n<60?7:11):
          (z<4.3f?10:n<42?9:n<63?6:n<88?10:11);
    const float h=(t==10?1.6f:t==6?1.32f:t==14?.82f:t==7?.98f:t==12?.64f:t==11?.46f:t==9?.58f:.79f)*(.57f+.89f*v);
    const float w=t==10?.76f:t==13?.84f:t==8||t==12?2.1f:1.53f;
    plant(g,x,y,z-h*.17f,h,w,r,t,dense?3:2);
    if(dense&&f<.74f&&Region!=1){
        float xx=x+v-.51f,yy=y+.35f-f;
        plant(g,xx,yy,ground(xx,yy)-.09f,.29f+v*.43f,1.65f,hash(r+5),Region==2?11:9,2);
    }
}
// A scree fan uses small independent shards with a buried base, lit upper
// faces and exact support height. All placements are seeded in world space.
template<class G> inline void shale(G& g,float x,float y,float w,unsigned r){
    float z=ground(x,y),a=unit(r)*6.28f;
    Vec p{x,y,z-w*.21f},l{w*cosr(a),w*sinr(a),.12f*w},b{-l.y*.72f,l.x*.72f,-w*.07f};
    Vec v[5]={p-l,p+b-l*.46f,p+l*.79f+b*.52f,p+l-b*.45f,p-b-l*.24f};
    Vec q=p+Vec{0,0,(.45f+.65f*unit(hash(r+7)))*w};
    int prior=g.layer;g.layer=Granite;
    for(int i=0;i<5;i++)g.face(v[(i+1)%5],v[i],q,Region==2?0xb68766:0x938b78);
    g.layer=prior;
}
template<class G> inline void community(G& g,float x,float y,unsigned seed,bool margin){
    float t=unit(seed);
    const int n=margin?7:4;
    for(int j=0;j<n;j++){
        unsigned r=hash(seed+831u*j);
        float a=unit(r)*6.28f,d=.14f+unit(hash(r+92))*1.64f;
        float xx=x+d*cosr(a),yy=y+d*sinr(a),z=ground(xx,yy);
        if(z<3.77f)continue;
        if(tour::grid){
            if(tour::sample(xx,yy,true)>.14f)continue;
        }else if(minr(absr(yy-road(xx)),absr(yy-bypass(xx)))<3.34f+yard(xx)*13)continue;
        if(t<.23f || Region==1){
            shale(g,xx,yy,.032f+unit(hash(r+50))*(margin?.18f:.35f),r);
        }else{
            float h=.16f+unit(hash(r+37))*(Region==3?.89f:.37f);
            int k=Region==3?(z<4.24f?10:9):Region==2?(j==0?12:11):j%5==0?8:9;
            plant(g,xx,yy,z-h*.19f,h,k==10?.73f:1.66f,r,k,2);
        }
    }
}
template<class G> inline void verge(G& g,int chunk){
    for(int j=0;j<265;j++){
        unsigned r=hash(unsigned(chunk*1711+j+8532));
        float x=chunk*100.f+100*unit(r), t=unit(hash(r+92));
        float y=((r&131072u)?bypass(x):road(x))+((r&65536u)?1:-1)*(3.5f+14*t*t);
        if(j%6==0){
            float width=.037f+.068f*unit(hash(r+314));
            for(int k=0;k<5;k++)shale(g,x+.093f*k,road(x)+(y<road(x)?-1:1)*(2.55f+t)+.06f*k,width,r+5*k);
        }
        if(Region!=1||j%4==0)community(g,x,y,r,t<.55f);
    }
    for(int i=0;i<1350;i++){
        unsigned r=hash(unsigned(chunk*4253+i+8766));
        float x=chunk*100.f+unit(r)*100.f;
        float mid=(r&131072u)?road(x):bypass(x);
        float d=unit(hash(r+2)),y=mid+(r&65536u?-1.f:1.f)*(3.55f+29.f*d*d);
        float side=minr(absr(y-road(x)),absr(y-bypass(x)));
        if(side<3.5f+yard(x)*14||water(x,y)>.39f)continue;
        if(Region==1&&r%6u)continue;
        if(Region==2&&r%3u)continue;
        float z=ground(x,y);
        if(r%35==1 && side>5){
            // Loose gravel below axle clearance. Larger rocks only come from stand().
            float size=Region==0?.035f+.055f*unit(hash(r+24)):.1f+.56f*unit(hash(r+24));
            boulder(g,{x,y,z},{size,size*.75f,size*.68f},r,r%4,0xaa9d89);
        }else herb(g,x,y,z,r,side<10);
    }
}
template<class G> inline void belt(G& g,int chunk){
    // Successive tree lines on the rock slopes. They sit beyond the driveable limits.
    for(int k=0;k<48;++k){
        unsigned seed=hash(unsigned((chunk+4)*139+k));
        float x=100.f*chunk+100.f*unit(seed),y=(k%2?-1.f:1.f)*(92+22*unit(hash(seed+1)));
        float h=16.f+unit(hash(seed+3))*23.f,z=ground(x,y)-3;
        for(int j=0;j<2;j++){
            float a=unit(seed)*3.14f+j*1.5708f;
            Vec side{cosr(a)*h*.34f,sinr(a)*h*.34f,0},p{x,y,z},q{x,y,z+h};
            g.canopy(p-side,p+side,q+side,q-side,0xbad0c9);
        }
    }
}
template<class G> inline void gate(G& g,float x,unsigned paint) {
    const float z=ground(x,0.f);
    for (int side=-1;side<=1;side+=2) {
        const float y=6.6f*side;
        g.rod(x,y,z-.5f,x,y,z+5.9f,.29f,0x4e382a,7);
        g.rod(x,y,z+3.5f,x,y-2.f*side,z+5.5f,.15f,0x705139,6);
        g.box(x,y,z+.67f,.74f,.74f,1.34f,paint);
        g.box(x,y,z+.97f,.76f,.76f,.22f,0xffe6bd);
        g.box(x,y,z+6.17f,.35f,.35f,.42f,0xffb63d);
    }
    g.box(x,0,z+5.56f,.54f,14.8f,.54f,0x503528);
    g.box(x,0,z+5.59f,.65f,5.7f,1.52f,0x203731);
    g.box(x,0,z+4.84f,.69f,5.72f,.12f,paint);
    for (int i=-1;i<=1;++i) {
        const float y=i*1.16f, top=z+6.18f-.27f*absr(float(i));
        // The white three-ridge wayfinder marks both expedition outposts.
        const float plate=x-(i==0?.38f:.35f);
        g.tri(plate,y-.91f,z+5.12f,plate,y,top,plate,y+.91f,z+5.12f,i==0?0xffd29b:0xeab76f);
    }
}
template<class G> inline void cabin(G& g,float x,float y,float z,float length,bool mill) {
    const unsigned wood=mill?0x82462d:0x44645b;
    g.box(x,y,z+1.85f,length,7.2f,4.5f,wood);
    for(int j=0;j<23;++j){
        float h=z+.15f+j*.178f;
        g.box(x,y,h,length+.038f,7.25f,.023f,0x372c25);
    }
    for(int b=-1;b<=1;b+=2){
        g.box(x+b*(length*.5f-.024f),y,z+2.05f,.17f,7.4f,4.23f,0x493522);
        for(int k=-2;k<=2;k++){
            g.box(x+length*.225f*k,y+b*3.64f,z+2.08f,.14f,.19f,4.08f,0x705139);
        }
    }
    const float front=y+(mill?3.63f:-3.63f);
    for (int side=-1;side<=1;side+=2) {
        g.box(x,y+side*1.98f,z+4.74f,length+.68f,4.38f,.21f,0x344347,0.f,0.f,-18.f*side);
        g.box(x+side*(length*.5f+.02f),y,z+2.78f,.16f,4.4f,1.37f,0x243133);
        g.box(x+side*(length*.5f+.04f),y,z+2.78f,.19f,.13f,1.4f,0xd5b686);
        g.box(x+side*length*.31f,front,z+2.84f,length*.22f,.16f,1.42f,0x283338);
        g.box(x+side*length*.31f,front,z+2.84f,.16f,.2f,1.49f,0xd3ae7b);
        g.box(x+side*length*.31f,front,z+2.12f,length*.24f,.25f,.12f,0xd3ae7b);
        const float a=x+side*length*.5f;
        if (side<0) g.tri(a,y-3.65f,z+4.f,a,y,z+5.4f,a,y+3.65f,z+4.f,wood);
        else g.tri(a,y+3.65f,z+4.f,a,y,z+5.4f,a,y-3.65f,z+4.f,wood);
    }
    g.box(x,front,z+1.62f,3.42f,.22f,3.24f,0x372c25);
    for(int j=-1;j<=1;++j) g.box(x+1.62f*j,front,z+1.62f,.13f,.31f,3.26f,0xb28956);
    g.box(x,front,z+3.37f,3.8f,.53f,.21f,0xd79b58);
    g.box(x+length*.23f,y-.7f,z+5.88f,.7f,.7f,2.7f,0x493b31);
}
template<class G> inline void sawmill(G& g) {
    const float z=ground(0.f,0.f);
    cabin(g,1.f,-12.f,z,16.f,true);
    gate(g,16.f,0xdf762e);
    for(int layer=0;layer<3;++layer) for(int i=0;i<4-layer;++i) {
        const float y=9.f+i*.83f+layer*.415f,h=z+.44f+layer*.725f;
        g.rod(.4f,y,h,11.6f,y,h,.414f,0x613822,18);
        g.rod(.36f,y,h,.42f,y,h,.327f,0xd5a46a,7);
        g.rod(11.57f,y,h,11.65f,y,h,.327f,0xcd9558,7);
    }
    for(int i=0;i<2;++i) {
        g.box(2.f+i*7.75f,8.48f,z+.78f,.26f,.18f,1.75f,0x353c39);
        g.box(2.f+i*7.75f,12.04f,z+.78f,.26f,.18f,1.75f,0x353c39);
    }
}
template<class G> inline void camp(G& g) {
    const float x=1209.f,y=-12.f,z=ground(x,y);
    cabin(g,1201.f,12.f,z,13.5f,false);
    for(int side=-1;side<=1;side+=2) {
        for (int i=-1;i<=1;i+=2) {
            g.rod(x+3.f*i,y+3.f*side,z-.6f,x+2.38f*i,y+2.38f*side,z+11.f,.21f,0x644930,6);
            g.rod(x+3.f*i,y+3.f*side,z,x-2.38f*i,y+2.38f*side,z+10.6f,.12f,0x493522,4);
            g.rod(x+3.f*i,y+3.f*side,z,x+2.38f*i,y-2.38f*side,z+10.6f,.12f,0x493522,4);
        }
        g.box(x,y+2.f*side,z+14.9f,8.f,4.28f,.2f,0xb4532a,0.f,0.f,-18.f*side);
        g.box(x+side*3.16f,y,z+13.07f,.22f,.17f,1.83f,0xf8d9a0);
        g.box(x,y+side*3.16f,z+13.07f,.17f,.22f,1.83f,0xf8d9a0);
    }
    g.box(x,y,z+10.84f,8.f,8.f,.42f,0x4d4034);
    g.box(x,y,z+12.59f,6.3f,6.3f,3.25f,0xdfac66);
    g.box(x,y,z+13.07f,6.38f,6.38f,1.8f,0x23454b);
    g.rod(x,y,z+15.2f,x,y,z+20.f,.09f,0x303739,5);
    g.box(x-.04f,y+1.12f,z+19.11f,.1f,2.23f,1.34f,0xdf5a21);
    g.box(x-.04f,y+1.12f,z+19.11f,.12f,2.23f,.28f,0xffe1b2);
}
template<class G> inline void ford(G& g) {
    // Both banks emerge through this shared water plane at z = 4 m.
    for(int j=0;j<39;++j) {
        const float y=-36.f+4.f*j;
        for(int i=0;i<6;++i) {
            const float x=449.f+i*9.f;
            const unsigned tone=(i+j*3)%5==0 ? 0x4c7875 : 0x456f72;
            g.tri(x,y,4.f,x+9.f,y,4.f,x+9.f,y+4.f,4.f,tone);
            g.tri(x,y,4.f,x+9.f,y+4.f,4.f,x,y+4.f,4.f,0x477475);
        }
    }
    for (int side=-1;side<=1;side+=2) {
        // Collapsed timber trestle downstream. Gap intentionally impassable.
        const float x=477.f+12.5f*side;
        g.box(x,8.f,6.41f,12.4f,4.24f,.34f,0x74472e);
        for (int k=-1;k<=1;k+=2) {
            const float y=8.f+1.78f*k;
            g.box(x,y,7.51f,12.4f,.18f,.18f,0x886241);
            for(int post=-1;post<=1;post+=2) {
                g.box(x+5.78f*post,y,5.13f,.36f,.36f,4.98f,0x4c3825);
            }
            g.box(x-7.44f*side,y,5.15f,4.45f,.33f,.36f,0x5c3d27,0.f,side*33.f);
        }
        // Graduations in 20 cm bands provide a depth cue from the road.
        const float gx=477.f+side*4.f,gy=road(gx)+3.82f;
        g.box(gx,gy,4.32f,.21f,.19f,2.f,0xe3d7b3);
        for(int i=0;i<4;++i) g.box(gx,gy,3.85f+i*.4f,.24f,.2f,.2f,0xc93e28);
    }
}
template<class G> inline void roadside(G& g,int chunk) {
    // Alternate reflective poles. Gold is the wet crossing, pale blue the pass.
    for (int i=0;i<5;++i) {
        const float x=100.f*chunk+7.f+i*20.f;
        if (x<26.f || x>1175.f) continue;
        for (int b=0;b<(split(x)>.22f?2:1);++b) {
            if (!b && x>377.f && x<678.f) continue; // winch bollards already present
            const float side=((i+chunk)%2)?1.f:-1.f;
            const float y=(b?bypass(x):road(x))+side*4.72f,z=ground(x,y);
            g.box(x,y,z+.36f,.16f,.16f,1.37f,0x3e372a);
            g.box(x,y,z+.94f,.19f,.19f,.38f,b?0xa6dfdf:0xfba341);
            g.box(x,y,z+1.13f,.19f,.19f,.08f,0xffedce);
        }
    }
    if(chunk==3) {
        const float x=353.f,y=(road(x)+bypass(x))*.5f,z=ground(x,y);
        g.box(x,y,z+1.12f,.2f,.2f,2.45f,0x342e27);
        for(int i=-1;i<=1;i+=2) {
            const float h=z+1.91f-.39f*i;
            g.box(x,y,h,.22f,2.8f,.77f,0x142c2b);
            g.box(x-.12f,y,h,.08f,1.52f,.16f,i<0?0xa8e0dc:0xffae41);
            for (int s=-1;s<=1;s+=2) g.box(x-.13f,y+.68f*i,h+.14f*s,.08f,.5f,.14f,i<0?0xa8e0dc:0xffae41,0.f,0.f,-38.f*i*s);
        }
    }
}
template<class G> inline void ridges(G& g,int chunk) {
    for(int sign=-1;sign<=1;sign+=2) {
        const float y=sign*119.f;
        for (int i=0;i<4;++i) {
            const float a=chunk*100.f+i*25.f,b=a+25.f;
            const float za=46.f+21.f*sinr(a*.039f+3.f*sign)+11.f*sinr(a*.097f+sign);
            const float zb=46.f+21.f*sinr(b*.039f+3.f*sign)+11.f*sinr(b*.097f+sign);
            const float peak=sign*112.f;
            // The cliff wall is beyond the existing +-90 m drivable boundary.
            if(g.place)g.place(g.instanceContext,60+int(hash(unsigned(199+chunk*8+sign*4+i))%6),
                {(a+b)*.5f,y,(za+zb)*.19f},{16.f,10.f,(za+zb)*.305f},.08f*sign);
            const unsigned stone=sign<0?0x526168:0x576565;
            g.tri(a,y,-5.f,b,y,-5.f,b,peak,zb,stone);
            g.tri(a,y,-5.f,b,peak,zb,a,peak,za,stone+0x060607);
            if(Region==1 && za>57.f) {
                g.tri(a,peak,za,a-9.f,peak-3.f*sign,za-17.f,a+12.f,peak-3.f*sign,za-13.f,0xd3dfd9);
            }
        }
    }
}
// Random-access seeds keep ground cover stable across chunk changes. Small
// flexible plants and flush gravel never register as vehicle obstacles.
template<class G> inline void skyline(G& g,int chunk) {
    // Close the ends of the gorge in views down the approach road.
    const float x=chunk==12?1297.f:-97.f;
    for(int i=0;i<12;++i) {
        const float y=-120.f+20.f*i;
        const float a=54.f+29.f*sinr(i*1.33f),b=54.f+29.f*sinr((i+1)*1.33f);
        g.tri(x,y,0.f,x,y,a,x,y+20.f,b,0x6d8287);
        g.tri(x,y,0.f,x,y+20.f,b,x,y+20.f,0.f,0x62757c);
        if (Region==1 && a>70.f) {
            const float front=x+(chunk==12?-1.f:1.f);
            g.tri(front,y-7.f,a-17.f,front,y,a,front,y+7.f,a-19.f,0xd0dcd6);
        }
    }
}
} // namespace pine
template<class G> inline void MakeForest(G& g,int chunk,bool includeLand=true) {
    if(includeLand)pine::land(g,chunk);
    for (int ix=10*chunk;ix<10*chunk+10;++ix) for(int iy=-10;iy<10;++iy) {
        pine::Stand s;
        if (pine::stand(ix,iy,s)) pine::timber(g,s);
    }
    if(Region<2)pine::belt(g,chunk);
    if(Region==3)for(int m=0;m<50;m++){
        unsigned r=pine::hash(unsigned(16384+chunk*231+m));
        float x=chunk*100.f+100*pine::unit(r);
        float y=(m%2==0?-1:1)*(87+18*pine::unit(pine::hash(r)));
        float h=5+10*pine::unit(pine::hash(r+3));
        pine::plant(g,x,y,ground(x,y)-.48f,h,.88f,r,m%8==0?5:4,2);
    }
    if(Region==2){
     g.layer=Granite;
     for(int m=0;m<24;m++){
        unsigned r=pine::hash(unsigned(m+chunk*157+1946));
        float x=chunk*100.f+100*pine::unit(r);
        float y=road(x)+(m%2==0?-1:1)*(9.5f+14*pine::unit(pine::hash(r)));
        if(absr(y-bypass(x))<8)continue;
        float z=ground(x,y),f=.8f+2.76f*pine::unit(pine::hash(r+19));
        pine::boulder(g,{x,y,z-.17f},{f,1.42f*f,f*.79f},r,4+m%4,0xb27e5c);
     }
     for(int k=0;k<8;k++){
      float x=chunk*100.f+12.5f*k;
      float y=road(x)+(k%2==0?1.f:-1.f)*(34.f+6.f*float(k%4));
      if(absr(y-bypass(x))<22.f)continue;
      float z=ground(x,y)-4.5f,h=14.f+8.f*sinr(x*.042f);
      unsigned seed=pine::hash(unsigned(421+chunk*96+k));
      for(int j=0;j<4;j++){
       float w=14.f-j*2.13f;
       pine::boulder(g,{x+j*.66f,y+j*.36f,z+h*(.19f+.279f*j)},{w,w*.85f,h*(j==3?.268f:.48f)},seed,4+(j+chunk+4)%4,j==3?0xe9bf89:0xc68c6f);
      }
     }
     g.layer=-1;
    }
    if(Region==3){
        // Tidal flats, navigation beacons and paired timber piles.
        using namespace pine;
        for(int i=0;i<10;i++)for(int j=0;j<20;j++){
            float x=chunk*100.f+i*10.f,y=j*10.f-100.f;
            if(chunk==4&&x>=440&&x<510&&y>=-30)continue;
            g.tri(x,y,4,x+10,y,4,x,y+10,4,0x456f72);
            g.tri(x+10,y,4,x+10,y+10,4,x,y+10,4,0x477475);
        }
        if(chunk>0&&chunk<12&&chunk!=4&&chunk!=5&&chunk!=6){
            float x=chunk*100.f+27.f,y=road(x)+((chunk%2)?-22.f:22.f);
            for(int i=0;i<6;i++){
                float xx=x+i*2.f;
                g.cone(xx,y,2.4f,.24f,.19f,3.05f,0x483629,9);
                g.cone(xx,y,5.38f,.21f,.21f,.15f,0xe0bf83,9);
            }
            g.box(x+5,y,4.83f,11.f,1.35f,.3f,0x765440);
            g.cone(x,y,5,.13f,.09f,4.5f,0x3a4140,8);
            g.box(x,y,8.9f,.76f,.76f,.9f,0xa33522);
            g.box(x,y,8.9f,.78f,.78f,.21f,0xf9e5b9);
            g.cone(x,y,9.4f,.22f,.16f,.44f,0xffb63d,8);
        }
    }else if(Region<2){g.layer=Granite;pine::ridges(g,chunk);g.layer=-1;}
    pine::roadside(g,chunk);
    if(chunk==0) pine::sawmill(g);
    if(chunk==4) pine::ford(g);
    if(chunk==11) pine::gate(g,1185.f,0x449481);
    if(chunk==12) pine::camp(g);
    pine::verge(g,chunk);
    if(Region<2 && (chunk==-1 || chunk==12)){g.layer=Granite;pine::skyline(g,chunk);g.layer=-1;}
}
} // namespace rb
