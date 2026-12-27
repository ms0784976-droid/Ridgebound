"""Pack the actual round-tripped FBX corner data into a local browser preview."""
from pathlib import Path
import runpy,struct,base64,json
d=runpy.run_path(str(Path(__file__).with_name('check_fbx.py')))
me=d['me'];keys=d['keys'];points=d['points'];root=d['root']
hubs={'root':(0,0,0),**d['stat']['hubs_m']}
bone=[list(hubs).index(k) for k in keys]
uv=me.uv_layers[0].data;uv2=me.uv_layers[1].data
normals=me.corner_normals
chunks=[bytearray(),bytearray()]
s=struct.Struct('<3h3bBBx2H')
scale=2000 if d['heavy'] else 10000
for f in me.polygons:
    chunk=chunks[int(f.material_index>=2)]
    for j in f.loop_indices:
        i=me.loops[j].vertex_index
        x,y,z=points[i];a,b=uv[j].uv;u,v=uv2[j].uv;nx,ny,nz=normals[j].vector
        assert nx*nx+ny*ny+nz*nz>.97,(i,x,y,z)
        chunk.extend(s.pack(round(scale*x),round(scale*y),round(scale*z),round(127*nx),round(127*ny),round(127*nz),int(a*4)+4*int(b*4),bone[i],round(65535*u),round(65535*v)))
def b64(b):return base64.b64encode(b).decode('ascii')
blob={'mesh':b64(chunks[0]+chunks[1]),'count':len(chunks[0])//16,'hubs':sum([list(v) for v in hubs.values()],[])}
for tex in ['BaseColor','ORM','DustMudWet']:
    blob[tex]='data:image/png;base64,'+b64((root/'Textures'/('T_S5_'+tex+'.png')).read_bytes())
(root.parent/'Review'/'mesh.js').write_text('const S5='+json.dumps(blob)+';')

