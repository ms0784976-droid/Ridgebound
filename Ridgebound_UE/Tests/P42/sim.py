"""Compose the isolated P4.2 demo from the committed P4.1 generator."""
from pathlib import Path
import importlib.util
u=Path(__file__).resolve().parents[2]
def load(name):
    spec=importlib.util.spec_from_file_location('p41_'+name,u/'Tests/P41'/(name+'.py'))
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def build(out):
    load('sim').build(out)
    load('automation').extend(out)
    p=out/'Forest.h'
    s=p.read_text()
    a=s.index('inline float split(')
    b=s.index('} // namespace pine',a)
    s=s[:a]+'''inline float split(float x) {
    if(Region==0){
        float a=ramp(285,414,x)*bell(x-780,349,498);
        float b=ramp(1480,1620,x)*bell(x-1910,356,489);
        return maxr(a,b);
    }
    if(x<=310 || x>=670)return 0;
    float t=sinr((x-310.f)*.00872664626f);
    return t*t;
}
'''+s[b:]
    s=s.replace('return road(x)-46.f*pine::split(x);','''
    if(Region!=0)return road(x)-46.f*pine::split(x);
    float lane=road(x);
    float offset=41.f+22.f*sinr((x-477)*.0245f+pi*.5f)+3.f*sinr(.014f*x);
    return lane+pine::split(x)*(-offset-.84f*lane);
''')
    s=s.replace('high=lane-46.f*fork','high=bypass(x)')
    # Blend only the ridge separating the tracks. This removes the sharp fold
    # in the nearest-road distance without shifting either contact lane.
    s=s.replace('const float side=minr(absr(y-lane),absr(y-high)), pad=yard(x);','''const float left=absr(y-lane),right=absr(y-high);
    const float nearLane=minr(left,right);
    const float blend=maxr(0.f,1-absr(left-right)*.5f);
    const float side=nearLane-(Region==0 ? .5f*blend*blend*ramp(5,8,nearLane)*ramp(2,6,absr(high-lane)) : 0.f),pad=yard(x);''')
    s=s.replace('const float rise=7.2f*fork*ramp(5.f,35.f,lane-y);','const float rise=7.2f*fork*ramp(4.f,29.f,lane-y);')
    s=s.replace('bell(x-1750,13,47)*bell(delta,3,7)','bell(x-1750,8,30)*bell(delta,1.65f,3.35f)')
    s=s.replace('.61f*bell(x-1814,7,25)', '.83f*bell(x-1814,10,30)')
    where=s.index('{',s.index('inline void verge('))+1
    s=s[:where]+'\n'+(Path(__file__).parent/'detail.inl').read_text()+s[where:]
    s=s.replace('b?0xa6dfdf:0xfba341','b?0x56cdec:0xff8a23')
    p.write_text(s)
    p=out/'WheelForces.inl'
    s=p.read_text().replace('const float bearing=soil.kPa*','''// Saturated clay in the pass. No effect on gravel, snow or water.
   const float peat=Region==0 && t.bed==Bed::Clay ? pine::ramp(.58f,.96f,soft)*(x<1000?.58f:.88f):0.f;
   const float bearing=soil.kPa*(1-.40f*peat)*''')
    s=s.replace('1+speed*.64f','1+speed*(.64f-.39f*peat)')
    s=s.replace('+.32f*shear','+(.32f+.14f*peat)*shear')
    s=s.replace('+.025f*soft+soft*speed*speed*.00145f','+.025f*soft+peat*(.009f+.18f*t.depth)+soft*speed*speed*(.00145f+.00085f*peat)')
    p.write_text(s)
if __name__=='__main__':
    build(u/'Intermediate/P42/Sim')
