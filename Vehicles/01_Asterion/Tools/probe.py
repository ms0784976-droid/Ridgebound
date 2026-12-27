from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from studio import *
setup()
ring("Test section",(0,0,.413),[(-.12,.25),(-.13,.37),(-.10,.41),(.1,.41),(.13,.37),(.12,.25)],'Tire')
save('Review/Probe.blend')
shot('Review/Probe.png',(1,1,1),(0,0,.4),40,0,256,192,2)
