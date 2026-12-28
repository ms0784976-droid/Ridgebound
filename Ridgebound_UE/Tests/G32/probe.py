"""Generate the G31 surface verifier across the complete delivery footprint."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[2]
subprocess.run([sys.executable,root/'Tests/G31/probe.py',sys.argv[1]],check=True)
p=root/'Intermediate/G3Probe/check.cpp'
s=p.read_text().replace('pt.x-400','pt.x+100').replace('int x=400;x<600','int x=-100;x<1300')
assert 'int x=-100;x<1300' in s
# Match each of the 1/16 m boundary vertices against the neighbouring tile.
s=s.replace('  for(int x=-100;', '''  std::map<unsigned,float> seams;
  for(int x=-100;''')
s=s.replace('   int bad=0;', '''   int bad=0;
   for(auto& pair:p.unique){
    Vec v=pair.second;
    bool ix=(v.x==x || v.x==x+50) && v.x>-100 && v.x<1300;
    bool iy=v.y==0;
    if(ix || iy){
     auto row=seams.emplace(pair.first,v.z);
     if(!row.second && row.first->second!=v.z)++bad;
    }
   }''')
assert 'seams.emplace' in s
# One edge every 50 m and a shared row at y=0. Count corners only once.
s=s.replace('  }\n }\n return fail?', '''  }
  assert(seams.size()==27*(240*16+1)+(1400*16+1)-27);
 }
 return fail?''')
assert 'seams.size()' in s
p.write_text(s)
