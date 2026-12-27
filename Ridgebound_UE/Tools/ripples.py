"""Generate tileable water normals from a choppy, directional wave spectrum."""
from pathlib import Path
import sys
u=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(u.parents[1]/'.toolkit/terrain'))
from PIL import Image
import numpy as np
n=2048
rng=np.random.default_rng(7401)
x=np.fft.rfftfreq(n)*n
y=np.fft.fftfreq(n)[:,None]*n
r=np.sqrt(x*x+y*y)+1.e-6
amplitude=(1-np.exp(-(r/11)**2))*np.exp(-(r/190)**2)/(r**2)
wind=.26+.74*((.9*x-.42*y)/r)**2
spec=np.fft.rfft2(rng.normal(size=(n,n)))*amplitude*wind
h=np.fft.irfft2(spec)
nrm=np.empty((n,n,3),'f')
for k in range(2):nrm[:,:,k]=(np.roll(h,1,k)-np.roll(h,-1,k))*.095/h.std()*7.5
nrm[:,:,2]=1
nrm/=np.linalg.norm(nrm,axis=2,keepdims=True)
Image.fromarray(np.round((nrm+1)*127.5).astype('uint8')).save(u/'Worlds/Habitat/Flow_N.png')
