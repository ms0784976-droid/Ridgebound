"""Keep each existing gate; extend endpoint, timeout, and mesh coverage for the longer stage."""
from pathlib import Path
import sys
def extend(folder):
    p=folder/'TrialTests.h'
    root=Path(__file__).resolve().parents[2]
    orig=root/'Source/Ridgebound/Sim/TrialTests.h'
    assert not p.samefile(orig)
    s=orig.read_text()
    for a,b in [('i<=12;','i<=32;'),('i<=4800;','i<=12800;'),('tick<12000','tick<32000'),
                ('1200-q.x','3200-q.x'),('q.x>1197','q.x>3197'),('q.x>1196','q.x>3196')]:
        assert s.count(a)==1,a
        s=s.replace(a,b)
    p.write_text(s)
if __name__=='__main__':
    root=Path(__file__).resolve().parents[2]
    extend(root/'Intermediate/P41/Sim')
    if len(sys.argv)>1:
        stage=Path(sys.argv[1])
        assert (stage/'Saved/P41/Mud.r8').exists()
        extend(stage/'Source/Ridgebound/Sim')
