"""Package exact UE captures and a labelled evidence sheet, with no retouching."""
import hashlib,json,re,shutil,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
run=Path(sys.argv[1])
out=root/'Evidence/Habitat2'
stations=['M0-192','M0-472','M0-495']
sheet=Image.new('RGB',(1612,1430),'#101820')
draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype('segoeuib.ttf',24)
records={}
for col,label in enumerate(['Before','After']):
    log=(run/(label+'.log')).read_text(errors='replace')
    assert 'LogExit: Exiting.' in log
    assert not re.search('failed to compile material|: Error:',log,re.I)
    poses=dict(re.findall(r'Habitat (M\d-\d+) vehicle ([-.\d ]+)',log))
    (out/label).mkdir(exist_ok=True)
    draw.text((col*812+14,18),label+'    /    Unreal Engine 5.8    /    Blackpine',font=font)
    for row,key in enumerate(stations):
        pose=list(map(float,poses[key].split()))
        info=records.setdefault(key,dict(positionM=pose))
        assert info['positionM']==pose
        p=run/'Saved/Habitat2'/label/(key+'.png')
        with Image.open(p) as im:
            assert im.size==(1600,900)
            sheet.paste(im.convert('RGB').resize((800,450),Image.Resampling.LANCZOS),(812*col,60+row*458))
            info[label]=dict(size=list(im.size),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        shutil.copyfile(p,out/label/p.name)
for r in records.values():assert r['Before']!=r['After']
sheet.save(out/'Compare.png')
(out/'Cameras.json').write_text(json.dumps(records,indent=2))
