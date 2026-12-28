"""Probe the exact terrain function compiled in the disposable G3 build."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[2]
stage=Path(sys.argv[1])
source=(stage/'Source/Ridgebound/Trail.cpp').read_text()
out=root/'Intermediate/G3Probe'
out.mkdir(exist_ok=True)
(out/'Stitch.h').write_text(source[source.index('namespace stitch {'):source.index('namespace G3 {')])
probe=(root/'Tests/G21/check.cpp').read_text().split('int main()')[0]
probe=probe.replace('126*126','50*120').replace('*126+','*120+').replace('+63','-baseY').replace('int start;','int start,baseY;')
(out/'check.cpp').write_text(probe+r'''
int main(){
 puts("map,x,y,triangles,badEdges,bandSamples,bandMaxCm,bandOver3,outerSamples,outerMaxCm,outerOver3");
 int fail=0;
 for(int m=0;m<2;m++){
  rb::setRegion(m);std::vector<unsigned short> raw(4033*4033);
  FILE* f=nullptr;assert(!fopen_s(&f,m?"Worlds/Whitefall/Whitefall.r16":"Worlds/Blackpine/Blackpine.r16","rb"));
  assert(fread(raw.data(),2,raw.size(),f)==raw.size());fclose(f);
  for(int x=400;x<600;x+=50)for(int y=-120;y<120;y+=120){
   Probe p;p.start=x;p.baseY=y;
   stitch::build(p,raw.data()+(2016+y)*4033+1416+x,4033,m?300.f:225.f,x,y,50,120);
   int bad=0;
   for(auto& e:p.edges){
    int a=e.first.first,b=e.first.second;
    bool border=(a/8192==b/8192 && (a/8192==0 || a/8192==1600))||
                (a%8192==b%8192 && (a%8192==0 || a%8192==3840));
    bad+=e.second!=(border?1:2);
    if(border && b-a!=2 && b-a!=2*8192)++bad;
   }
   std::mt19937 rng(5817+x+y);
   int n[2]={},over[2]={};float peak[2]={};
   for(int k=0;k<60000;k++){
    float u=x+(rng()%49998+1)*.001f,v=y+(rng()%119998+1)*.001f;
    int i=rb::absr(v)>63;
    float error=p.error(u,v);
    ++n[i];over[i]+=error>3;peak[i]=std::max(peak[i],error);
   }
   printf("%d,%d,%d,%d,%d,%d,%.5f,%d,%d,%.5f,%d\n",m,x,y,p.tris,bad,n[0],peak[0],over[0],n[1],peak[1],over[1]);
   fail+=bad+over[0];
  }
 }
 return fail?1:0;
}
''')
