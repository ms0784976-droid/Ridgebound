"""Check native review logs and pair exact poses. No image retouching."""
import json,re,shutil,sys,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
run=Path(sys.argv[1])
out=root/'Evidence/Habitat2/Review'
out.mkdir(parents=True,exist_ok=True)
records={}
def log(name):
    data=(run/(name+'.log')).read_text(errors='replace')
    assert 'LogExit: Exiting.' in data,name
    errors=re.findall(r'.*(?:Failed to compile material|: Error:|missing usage flag).*',data,re.I)
    assert not errors,errors[:2]
    return data
def shot(folder,key):
    p=run/'Saved/Habitat2'/folder/(key+'.png')
    (out/folder).mkdir(exist_ok=True)
    with Image.open(p) as image:
        assert image.size==(1600,900)
        image.load()
        meta=dict(size=image.size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        records.setdefault(key,{})[folder]=meta
        shutil.copyfile(p,out/folder/p.name)
        return image.convert('RGB').resize((720,405),Image.Resampling.LANCZOS)
def sheet(rows):
    return Image.new('RGB',(1464,rows*448+8),'#101820')
def tile(board,col,row,image,label):
    x,y=8+col*728,8+row*448
    board.paste(image,(x,y+35))
    ImageDraw.Draw(board).text((x+5,y+3),label,font=ImageFont.truetype('segoeuib.ttf',21))
board=sheet(9)
for col,side in enumerate(('Before','After')):
    row=0
    for i,name in enumerate(('Blackpine','Whitefall','Red Mesa','Tidewater')):
        data=log(side+str(i))
        poses=re.findall(r'Habitat (M\d-\d+) vehicle ([-.\d ]+)',data)
        assert len(poses)==(2 if i else 3),(side,i,poses)
        for key,pose in poses:
            assert key.startswith('M%d-'%i)
            pos=list(map(float,pose.split()))
            assert records.setdefault(key,{}).setdefault('positionM',pos)==pos
            tile(board,col,row,shot(side,key),f'{side}    /    {name}    /    {key}'+('    /    Control' if i else ''))
            row+=1
        if i==0 and col:
            counts=dict(re.findall(r'BlackpineKit (\d+) (\d+)',data))
            assert len(counts)==66,len(counts)
            (out/'Instances.json').write_text(json.dumps({k:int(v) for k,v in counts.items()},indent=2))
            print('Blackpine',sum(map(int,counts.values())))
for key,item in records.items():
    if key.startswith('M0'):assert item['Before']!=item['After']
board.save(out/'Nine.png')
board.crop((0,0,1464,1352)).save(out/'Compare.png')
board=sheet(4)
assert len(re.findall('Habitat M0-',log('Close')))==8
for i,key in enumerate(('Ground','Leaf','Rock','Cliff','Sky','Shore','Ford','Ruts')):
    tile(board,i%2,i//2,shot('Close',key),'Blackpine    /    '+key)
board.save(out/'Close.png')
(out/'Cameras.json').write_text(json.dumps(records,indent=2))
shutil.copyfile(run/'Saved/Kit.json',out/'Kit.json')
test=json.loads((run/'Saved/LandAcceptance/index.json').read_text(encoding='utf-8-sig'))['tests'][0]
assert test['state']=='Success' and test['fullTestPath']=='Ridgebound.Blackpine.Acceptance'
(out/'Acceptance.json').write_text(json.dumps({k:test[k] for k in ('fullTestPath','state','warnings','errors','duration')},indent=2))
