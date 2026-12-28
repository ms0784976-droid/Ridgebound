"""Validate landscape sources against the playable grid and the Windows staging payload."""
import json,hashlib,base64,struct,sys
from pathlib import Path
u=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(u.parents[1]/'.toolkit/terrain'))
import numpy as np
from PIL import Image
items=[]
for i,name in enumerate(['Blackpine','Whitefall','RedMesa','Tidewater']):
    d=u/'Worlds'/name
    meta=json.loads((d/'Terrain.json').read_text())
    assert meta['id']==i and meta['size']==4033
    h=np.fromfile(d/(name+'.r16'),'<u2').reshape(4033,4033)
    z=(h.astype('f')-32768)*meta['scale'][2]/12800
    raw=u/'Intermediate/Terrain'/(name+'.bin')
    if raw.exists():
        err=abs(z[1916:2117,1316:2717]-np.fromfile(raw,'<f4').reshape(201,1401)).max()
        assert err<=meta['scale'][2]/25600+.0001
    for layer in ['Track','Rock','Water','Cover','Relief']:
        with Image.open(d/(layer+'.png')) as im:
            assert im.size==(4033,4033)
            assert im.mode==('RGB' if layer=='Relief' else 'L')
            im.load()
            if layer=='Track':road=np.array(im)
    assert (d/(name+'.blend')).stat().st_size>10**6
    with Image.open(d/'Overview.png') as im:
        assert im.size==(1920,1080)
        im.verify()
    packed=(u/'Content/Traverse'/('Area%d.bin'%i)).read_bytes()
    magic,index,scale,n=struct.unpack('<4I',packed[:16])
    assert (magic,index,scale)==(0x52425431,i,meta['scale'][2])
    js=json.loads((d/'Traverse.js').read_text().split('=',1)[1].strip().rstrip(';'))
    assert packed[16:]==b''.join(base64.b64decode(js[k]) for k in ['height','road','route'])
    assert base64.b64decode(js['height'])==h[::2,::2].tobytes()
    assert base64.b64decode(js['road'])==road[::2,::2].tobytes()
    xy=np.frombuffer(packed[-12*n:],'<f4').reshape(-1,3)[:,:2]
    assert np.isfinite(xy).all() and np.all(abs(xy-[600,0])<2005)
    assert np.linalg.norm(np.diff(np.vstack([xy,xy[:1]]),axis=0),axis=1).max()<3.1
    for suffix,dim in [('diff_8k',8192),('nor_dx_4k',4096),('rough_4k',4096)]:
        with Image.open(u/'Worlds/PBR'/meta['pbr']/(meta['pbr']+'_'+suffix+'.jpg')) as im:
            assert im.size==(dim,dim)
            im.verify()
    meta['ue_payload_sha256']=hashlib.sha256(packed).hexdigest()
    paths=list(d.glob('*.png'))+list((u/'Worlds/PBR'/meta['pbr']).glob('*.jpg'))
    paths+=list((u/'Worlds/Habitat').glob('*.jpg'))+list((u/'SurfaceSource').glob('*.jpg'))
    paths+=[u/'Worlds/Habitat'/n for n in ['Botany.png','Flow_N.png']]
    paths+=list((u/'Evidence/Habitat/UHD').glob(f'M{i}-*.png'))
    paths+=list((u/'Evidence/Habitat2').glob(f'*/M{i}-*.png'))
    if i==0:
        paths+=list((u/'Evidence/Habitat2').glob('Compare.png'))
    review=u/'Evidence/Habitat2/Review'
    paths+=list(review.glob(f'*/M{i}-*.png'))
    if i==0:
        kit=d/'Kit'
        paths+=list(kit.glob('*.png'))+list(review.glob('*.png'))+list(review.glob('Close/*.png'))
        meshes=json.loads((kit/'Meshes.json').read_text())
        imported=json.loads((review/'Kit.json').read_text())
        atlas=json.loads((kit/'Impostors.json').read_text())
        assert len(meshes)==66 and len(atlas)==48
        assert set(meshes)==set(imported)=={p.stem for p in kit.glob('BP_*.fbx')}
        assert set(atlas)<=set(meshes)
        for key,mesh in meshes.items():
            lod=imported[key]['lodVertices']
            assert len(lod)==4 and min(lod)>0 and mesh['triangles']>0
            mesh['lodVertices']=lod
            mesh['sha256']=hashlib.sha256((kit/(key+'.fbx')).read_bytes()).hexdigest()
        meta['blackpineKit']=dict(source='Tools/blackpine_meshes.py + Tools/blackpine_bake.py',
            rights='Project-generated geometry and renders using the Habitat palette. No new third-party assets.',
            meshes=meshes,atlasCells=len(atlas))
    meta['imageDimensions']={}
    for path in sorted(paths):
        with Image.open(path) as image:
            meta['imageDimensions'][path.relative_to(u).as_posix()]=list(image.size)
    items.append(meta)
    print('PASS',name,n,'stations',meta['strip_error_cm'],'cm',flush=True)
(Path(sys.argv[1]) if len(sys.argv)>1 else u/'Evidence/Worlds/Assets.json').write_text(json.dumps(items,indent=2))
