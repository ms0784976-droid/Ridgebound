from pathlib import Path
import sys,shutil
u=Path(__file__).resolve().parents[2]
v=Path(sys.argv[1])
for p in (u/'Intermediate/P43/Sim').iterdir():
    assert p.read_bytes()==(v/'Source/Ridgebound/Sim'/p.name).read_bytes()
for f in ['Whitefall.r16','Mud.r8']:
    assert (v/'Saved/P43'/f).read_bytes()==(u/'Intermediate/P43'/f).read_bytes()
out=u/'Intermediate/P43'
t=(v/'Source/Ridgebound/Trail.cpp').read_text()
assert '<<13)|uint32(FMath::RoundToInt((P.y+120)' in t
(out/'Stitch.h').write_text(t[t.index('namespace stitch {'):t.index('namespace G3 {')])
shutil.copyfile(u/'Tests/P43/check.cpp',out/'check.cpp')
