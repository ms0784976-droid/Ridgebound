// One metre strip. Retain analytic sub-cell relief relative to the R16 lattice.
namespace pass {
constexpr int W=3401,H=241,N=W*H;
inline float offset[N];
inline unsigned char wet[N];
inline bool live=false;
template<class T> inline float sample(const T* a,float x,float y){
 float u=clampr(x+100,0,W-1.f),v=clampr(y+120,0,H-1.f);
 int i=int(u),j=int(v);
 if(i==W-1)--i;
 if(j==H-1)--j;
 u-=i;v-=j;
 a+=i+j*W;
 return (a[0]*(1-u)+a[1]*u)*(1-v)+(a[W]*(1-u)+a[W+1]*u)*v;
}
inline float span(float x){return x<1980?1375.f:2525.f;}
inline float level(float x){return span(x)<2000?10.f:19.f;}
}
inline float mud(float x,float y){
 return pass::live?pass::sample(pass::wet,x,y)/255.f:designMud(x,y);
}
inline float surfaceZ(float x,float y){
 using namespace pine;
 float d=absr(x-pass::span(x)), h=pass::level(x);
 float z=designZ(x,y);
 if(d>=100)return z;
 float w=bell(d,16,100);
 float bank=h+.55f*maxr(0,absr(y)-6)*bell(y,0,24);
 float trench=bell(d,9,15)*ramp(2.8f,5.f,absr(y));
 float base=bank-trench*(bank-h+2.25f);
 w*=bell(y,76,112);
 return z+(base-z)*w;
}
inline float ground(float x,float y){
 return surfaceZ(x,y)+(pass::live?pass::sample(pass::offset,x,y):0.f);
}
inline bool mountPass(const unsigned short* raw,const unsigned char* mask){
 using namespace pass;
 live=false;
 for(int k=0;k<N;k++)wet[k]=mask[k];
 for(int k=0;k<N;k++){
  offset[k]=(int(raw[k])-32768)*225.f/12800.f-surfaceZ(float(k%W-100),float(k/W-120));
  if(absr(offset[k])>.012f)return false;
 }
 live=true;
 return true;
}
