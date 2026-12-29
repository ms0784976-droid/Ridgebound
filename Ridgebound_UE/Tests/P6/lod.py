"""Cluster each RBM section spatially, preserving material and UV splits."""
from pathlib import Path
import numpy as np, struct, sys, json
src,dst=map(Path,sys.argv[1:])
assert src.resolve()!=dst.resolve()
dst.mkdir(exist_ok=True,parents=True)
def build(file,step):
    data=file.read_bytes()
    magic,n,orig=struct.unpack_from('<III',data)
    assert magic==0x32534252 and n==13
    pos=12
    payload=bytearray()
    total=0
    maxmm=0.
    for _ in range(n):
        part,layer,nv,ni=struct.unpack_from('<4I',data,pos);pos+=16
        v=np.frombuffer(data,dtype='u1',offset=pos,count=16*nv).reshape(-1,16);pos+=16*nv
        tri=np.frombuffer(data,dtype='<u4',offset=pos,count=ni).reshape(-1,3);pos+=4*ni
        xyz=v[:,:6].copy().view('<i2').astype(np.int32)
        grid=np.floor_divide(xyz+step//2,step)
        _,group=np.unique(grid,axis=0,return_inverse=True)
        group=group.ravel()
        sizes=np.bincount(group)
        centers=np.rint(np.array([np.bincount(group,weights=c)/sizes for c in xyz.T]).T).astype('<i2')
        q=centers[group]
        remap=np.column_stack([group,v[:,9],(v[:,6:9].view('i1').astype(int)+128)//64])
        _,idx,rev=np.unique(remap,axis=0,return_index=True,return_inverse=True)
        reduced=v[idx].copy()
        reduced[:,:6]=q[idx].copy().view('u1')
        faces=rev.ravel()[tri]
        a,b,c=q[tri].astype('i8').transpose(1,0,2)
        faces=faces[np.any(np.cross(b-a,c-a),axis=1)]
        if not len(faces) or layer>0:
            reduced=v;faces=tri
        else:
            maxmm=max(maxmm,float(np.linalg.norm(xyz-q,axis=1).max())*.1)
        a,b,c=reduced[:,:6].copy().view('<i2').astype('i8')[faces].transpose(1,0,2)
        faces=faces[np.any(np.cross(b-a,c-a),axis=1)]
        assert len(faces)
        used,inv=np.unique(faces,return_inverse=True)
        payload.extend(struct.pack('<4I',part,layer,len(used),faces.size))
        payload.extend(reduced[used].tobytes())
        payload.extend(inv.astype('<u4').tobytes())
        total+=len(faces)
    assert pos==len(data) and total<orig
    (dst/file.name).write_bytes(struct.pack('<III',magic,n,total)+payload)
    return dict(near=orig,far=total,maxClusterShiftMm=round(maxmm,3),bytes=12+len(payload))
report={}
for stem in ['Asterion','Vale','Roam','Brink','Drift','Cirque','Summit','Larch']:
    report[stem]=build(src/(stem+'.rbm'),160)
    print(stem,report[stem])
(dst.parent/'LOD.json').write_text(json.dumps(report,indent=2)+'\n')
