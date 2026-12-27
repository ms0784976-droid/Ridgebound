"""Encode offline texture resources so that WebGL 2 can use local file:// URLs."""
import sys,json,base64,io
from pathlib import Path
U=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(U.parents[1]/'.toolkit/terrain'))
from PIL import Image
H=U/'Worlds/Habitat'
def uri(img):
 return 'data:image/'+('png' if img.suffix=='.png' else 'jpeg')+';base64,'+base64.b64encode(img.read_bytes()).decode()
def mip(asset,channel):
 name=H/(asset+'_'+channel+'_4k.jpg')
 with Image.open(name) as im:
  im.load()
  assert im.size==(4096,4096)
  f=io.BytesIO()
  im.resize((2048,2048),Image.Resampling.LANCZOS).save(f,format='JPEG',quality=90)
  return 'data:image/jpeg;base64,'+base64.b64encode(f.getvalue()).decode()
if '--pbr' in sys.argv:
 layers=[mip(n,s) for n in ('rock_boulder_dry','bark_brown_02','brown_mud_leaves_01','gravelly_sand','rock_face_03') for s in ('diff','nor_dx')]
 (H/'Detail.js').write_text('window.detailLayers='+json.dumps(layers)+';','ascii')
else:
 for n in ('Botany.png','Strata.png','kloofendal_48d_partly_cloudy_puresky.jpg'):
  with Image.open(H/n) as im:im.load();print(n,im.size)
 assets=[uri(H/'Botany.png'),uri(H/'kloofendal_48d_partly_cloudy_puresky.jpg')]
 (H/'Biomes.js').write_text('window.habitat='+json.dumps(assets)+';','ascii')
