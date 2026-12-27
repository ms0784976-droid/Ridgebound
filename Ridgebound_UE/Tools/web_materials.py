"""Offline WebGL 4K option. Keep source resolution in PBR folder."""
from pathlib import Path
import sys,base64,io,json
w=Path(__file__).resolve().parents[1]/'Worlds'
sys.path.insert(0,str(w.parents[2]/'.toolkit/terrain'))
from PIL import Image
for name,asset in zip(['Blackpine','Whitefall','RedMesa','Tidewater'],['forest_ground_04','snow_02','red_sand','brown_mud_03']):
    root=w/'PBR'/asset
    (w/name).mkdir(exist_ok=True)
    layers=[]
    for suffix,dim in [('diff_8k',8192),('nor_dx_4k',4096),('rough_4k',4096)]:
        with Image.open(root/(asset+'_'+suffix+'.jpg')) as im:
            assert im.size==(dim,dim)
            im.load()
            if suffix.startswith('rough'):continue
            im=im.resize((4096,4096),Image.Resampling.LANCZOS) if dim>4096 else im
            data=io.BytesIO()
            im.save(data,'JPEG',quality=92,subsampling=0)
            layers.append('data:image/jpeg;base64,'+base64.b64encode(data.getvalue()).decode())
    (w/name/'Surface.js').write_text('window.localSurface='+json.dumps(layers)+';','ascii')
    print(name,flush=True)
