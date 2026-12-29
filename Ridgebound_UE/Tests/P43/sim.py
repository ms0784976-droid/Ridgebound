"""Generate a dedicated Whitefall pass without modifying the other regions."""
from pathlib import Path
import importlib.util
root=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location("blackpine",root/"Tests/P42/sim.py")
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
out=root/"Intermediate/P43"

def build():
    base.build(out/"Sim")
    p=out/"Sim/Forest.h"
    s=p.read_text()
    def change(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    change("if(Region==0){\n        float a=ramp", "if(Region<2){\n        float a=ramp")
    change("if(Region!=0)return road(x)-46", "if(Region>1)return road(x)-46")
    change("nearLane-(Region==0", "nearLane-(Region<2")
    change("const float variation=Region==1?", """if(Region==1){
        // Leave both ford banks at the original datum. The second ascent
        // has a steeper central pitch and eases before the timber deck.
        return ridge+bell(x-477.f,58.f,135.f)*(bank-ridge)
            +32.f*ramp(570,1170,x)+44.f*ramp(1510,2190,x)
            +12.f*ramp(1670,1850,x)-23.f*ramp(2620,3030,x);
    }
    const float variation=Region==1?""")
    change("return span(x)<2000?", "return Region==1?pine::bed(span(x)):span(x)<2000?")
    change("float offset=41.f", """if(Region==1){
        const float shelf=49.f+24.f*sinr(.023f*(x-477)+pi*.5f);
        return lane-pine::split(x)*(shelf+.79f*lane);
    }
    float offset=41.f""")
    change("if(Region==0)extra=", """if(Region==1)extra=maxr(extra,.51f*bell(x-1750,22,81)*bell(delta,2,5));
    if(Region==0)extra=""")
    change("const float rise=7.2f*fork", """const float shelfGrade=Region==1?7.2f-7.f*ramp(1660,1840,x)+7.f*ramp(1900,2190,x):7.2f;
    const float rise=shelfGrade*fork""")
    change("line+=bend*","line+=bend*(Region==1?.34f:1.f)*")
    change("return (1.f-pine::yard(x))","if(Region==1)line*=1-pine::ramp(3000,3150,x);\n    return (1.f-pine::yard(x))")
    change("18,125);","Region==1?66:18,Region==1?195:125);")
    p.write_text(s)
    c=(root/"Tests/P41/course.cpp").read_text().replace("using namespace rb::pass;", "setRegion(1); using namespace rb::pass;")
    c=c.replace("assert(std::isfinite(moved)",'if(!(moved<.3f))fprintf(stderr,"car%d safe%d x%.1f y%.1f aim%.1f v%.1f -> %.1f %.1f ",car,safe,x,y,safe?bypass(x):road(x),v,s.x,s.y);assert(std::isfinite(moved)')
    (out/"course.cpp").write_text(c.replace("Blackpine.r16","Whitefall.r16"))

if __name__=="__main__":
    build()
