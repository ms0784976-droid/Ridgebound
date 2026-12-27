"""Pack each R16 and road coverage at 2 m for standalone exploratory driving."""
from pathlib import Path
import sys,json,base64
U=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(U.parents[1]/'.toolkit/terrain'))
from PIL import Image
import numpy as np
for folder in sorted((U/'Worlds').glob('*/Terrain.json')):
    info=json.loads(folder.read_text())
    p=folder.parent
    height=np.fromfile(p/(p.name+'.r16'),'<u2').reshape(4033,4033)[::2,::2]
    road=np.asarray(Image.open(p/'Track.png'))[::2,::2]
    path=np.loadtxt(p/'Perimeter.csv',delimiter=',',skiprows=1)[:,:2]/100
    delta=np.roll(path,-1,axis=0)-np.roll(path,1,axis=0)
    route=np.column_stack([path,np.arctan2(delta[:,1],delta[:,0])]).astype('<f4')
    assert len(route)<4096 and height.shape==road.shape==(2017,2017)
    def enc(v):return base64.b64encode(v.tobytes()).decode()
    data=dict(id=info['id'],scale=info['scale'][2],metres=info['ring_m'],height=enc(height),road=enc(road),route=enc(route))
    (p/'Traverse.js').write_text('window.traverse='+json.dumps(data,separators=(',',':'))+';','ascii')
    import struct
    ue=U/'Content'/'Traverse'
    ue.mkdir(exist_ok=True,parents=True)
    (ue/('Area%d.bin'%info['id'])).write_bytes(struct.pack('<4I',0x52425431,info['id'],info['scale'][2],len(route))+height.tobytes()+road.tobytes()+route.tobytes())
    print(p.name,len(route),'stations')
