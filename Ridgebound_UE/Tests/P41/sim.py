"""Transform only the Blackpine demo copy. Never edit shared simulation or maps."""
import re,shutil,sys
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[1]
source=root/'Source/Ridgebound/Sim'
def build(out):
    assert out.resolve()!=source.resolve()
    out.mkdir(parents=True,exist_ok=True)
    for p in source.iterdir():
        if p.is_file():shutil.copyfile(p,out/p.name)
    for name in ('Forest.h','Drive.h','Geometry.h','ImpactWorld.inl'):
        p=out/name
        s=p.read_text()
        def change(a,b):
            nonlocal s
            assert s.count(a)==1,a
            s=s.replace(a,b)
        # Endpoint coordinates only, no vehicle tuning or state layout changes.
        keys={'Forest.h':[1175,1185,1200,1201,1209,1225,1226,1297,1300],
              'Drive.h':[1180,1200,1214,1218,1225,1300],
              'Geometry.h':[1202],'ImpactWorld.inl':[1175,1185,1201,1209,1214]}[name]
        for k in keys:
            s=re.sub(r'(?<![\w.])'+str(k)+r'(?!\d)',str(k+2000),s)
        if name=='Forest.h':
            s=s.replace('chunk==12','chunk==32').replace('chunk==11','chunk==31')
            change('const float x=chunk==32?3297.f:-97.f;',"""const float x=chunk==32?3297.f:-97.f;
    if(g.place){
        for(int i=-7;i<=7;++i){
            unsigned seed=hash(620+i);
            float y=16.f*i,xx=x+(chunk==32?-8:8);
            float height=13.f+unit(seed)*11.f;
            g.place(g.instanceContext,60+int(seed%6),{xx,y,ground(xx,y)-4},{15.f,14.f,height},1.57f);
            for(int j=0;j<5;j++){
                float tx=xx+(chunk==32?-1:1)*(6.f+2*j),ty=y+4.f*j-8.f;
                float h=.8f+.6f*unit(hash(seed+j));
                g.place(g.instanceContext,int(hash(seed+j)%9),{tx,ty,ground(tx,ty)-.25f},{h,h,h},float(i+j));
            }
        }
        return;
    }""")
            change('if (x<=310.f', '''if(x>1510 && x<1990){
        float v=sinr((x-1510)*pi/480);
        return v*v;
    }
    if (x<=310.f''')
            change('return (1.f-pine::yard(x))','''if(x>960){
        float bend=pine::ramp(960,1080,x);
        line+=bend*(11.f*sinr(x*.020f)+3.f*sinr(x*.047f));
        line*=1-pine::bell(minr(absr(x-1375),absr(x-2525)),18,125);
    }
    return (1.f-pine::yard(x))''')
            change('inline float mud(', 'inline float designMud(')
            change('return maxr(extra,maxr(bog', '''if(Region==0)extra=maxr(extra, maxr(.97f*bell(x-1750,13,47)*bell(delta,3,7),
        .61f*bell(x-1814,7,25)*bell(delta-.6f,2,5)));
    return maxr(extra,maxr(bog''')
            change('inline float ground(', 'inline float designZ(')
            change('075f*mud(x,y)','075f*designMud(x,y)')
            change('surveyed(Region,x,y)','surveyed(Region,x<=1300?x:1300-absr(1200-absr(x-2500)),y)')
            change('inline float water(float x,float y) {',(here/'field.inl').read_text()+'''
inline float water(float x,float y) {
    if(absr(x-pass::span(x))<14 && absr(y)>=4 && absr(y)<76)
        return maxr(0,pass::level(x)-1.25f-ground(x,y));''')
            change('inline bool structure(float x,float y) {','''inline bool structure(float x,float y) {
    if(absr(x-pass::span(x))<=12.2f && absr(absr(y)-2.65f)<.17f)return true;''')
            change('if(chunk==3) {','if(chunk==3 || chunk==15) {')
            change('x=353.f,y=', 'x=chunk==3?353.f:1565.f,y=')
            change('template<class G> inline void ford', (here/'bridge.inl').read_text()+'\ntemplate<class G> inline void ford')
            change('if(chunk==4) pine::ford(g);','''if(chunk==4) pine::ford(g);
    if(chunk==13 || chunk==25) pine::trestle(g,chunk==13?1375.f:2525.f);''')
        if name=='Drive.h':
            change('{275,442,693,1030}', '{275,442,1745,2910}')
            change('AnchorCount=16','AnchorCount=28')
            change('x=382.f+19.f*float(i)','x=i<16?382.f+19.f*float(i):1670.f+18.f*(i-16)')
        if name=='ImpactWorld.inl':
            change('   if(s.x<31 ||', '''   const float spanX=pass::span(s.x);
   if(absr(s.x-spanX)<17){
    for(int j=-1;j<=1;j+=2)test(Tree,spanX,2.65f*j,pass::level(s.x)+.5f,{12.15f,.14f,.62f});
   }
   if(s.x<31 ||''')
        p.write_text(s)
if __name__=='__main__':
    build(root/'Intermediate/P41/Sim')
