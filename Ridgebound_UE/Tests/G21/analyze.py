"""Gate applies to every evaluated sample, never just the percentiles."""
import sys,csv,hashlib,shutil,json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
stage=Path(sys.argv[1])/'Saved'
tag=sys.argv[2]
out=Path(sys.argv[3]);out.mkdir(exist_ok=False,parents=True)
src=stage/'G2'/tag
status=json.loads((stage/('Verify'+tag)/'index.json').read_text(encoding='utf-8-sig'))
assert status['succeeded']==1 and not status['failed']
for name in ['Summary.csv','Samples.csv','Times.csv']:
    shutil.copyfile(src/name,out/name)
def read(name):
    return list(csv.DictReader((out/name).open()))
samples=read('Samples.csv')
summary=read('Summary.csv')
times=read('Times.csv')
assert len(summary)==6 and len(samples)==48000
ref=np.load('Evidence/G2/Measured/DepthCm.npz')
depths={}
def stats(x):
    e=np.abs(x)
    assert np.isfinite(e).all()
    return dict(n=int(e.size),p95=round(float(np.percentile(e,95)),4),max=round(float(e.max()),4),over3=int((e>3).sum()))
results={}
panel=Image.new('RGB',(1648,1264),'#101b22')
draw=ImageDraw.Draw(panel)
def title(x,y,s,n=21,c='#eaf1f3'):
    draw.text((x,y),s,fill=c,font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',n))
title(28,9,'G2.1   /   Absolute terrain error in cm     •     Unreal depth vs 120 Hz surface',30)
for m,name in enumerate(['Blackpine','Whitefall']):
    r=results[name]={}
    path=Path('Worlds')/name/(name+'.r16')
    assert path.read_bytes()==(stage/'G2'/path.name).read_bytes()
    r['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    baseline=None
    for i,mode in enumerate(['Current','Grid','Stitched']):
        def rows(raw):
            return [q for q in raw if q['map']==str(m) and q['mode']==mode]
        data=rows(samples)
        coords=[(q['x'],q['y']) for q in data]
        if baseline is None:baseline=coords
        assert coords==baseline and len(data)==8000
        assert all(q['ok']=='1' and q['actual'] in ['0','1'] for q in data)
        error=np.array([float(q['simCm'])-float(q['hitCm']) for q in data])
        depth=np.fromfile(src/f'{m}-{mode}.raw','<f4').reshape(512,512,4)[:,:,0]
        depths[f'{name}_{mode}']=depth
        diff=np.abs(depth-ref[f'm{m}_ref'])
        t=np.array([float(q['captureMs']) for q in rows(times)])
        assert len(t)==24
        item=r[mode]=dict(**rows(summary)[0],road=stats(error[:1000]),area=stats(error[1000:2000]),edges=stats(error[2000:]),raster=stats(diff),captureMedianMs=float(np.median(t)))
        print(name,mode,item['edges'],item['raster'])
        colors=np.array([[24,61,76],[48,159,151],[251,182,61],[241,71,58]],dtype=np.uint8)
        x=28+544*i;y=99+578*m
        title(x,y-38,f"{name}   /   {mode}     {item['raster']['over3']:,} over limit")
        panel.paste(Image.fromarray(colors[np.digitize(diff,[1.,2.,3.000001])]),(x,y))
for i,s in enumerate(['0 – 1 cm','1 – 2 cm','2 – 3 cm','> 3 cm']):
    x=26+i*280
    draw.rectangle((x,1215,x+38,1240),fill=tuple(colors[i]));title(x+51,1210,s)
panel.save(out/'Compare.png')
np.savez_compressed(out/'Depth.npz',**depths)
(out/'Metrics.json').write_text(json.dumps(results,indent=2)+'\n')
assert all(r['Stitched'][key]['over3']==0 for r in results.values() for key in ['road','area','edges','raster'])
