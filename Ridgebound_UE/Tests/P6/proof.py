from pathlib import Path
import sys, wave, json, shutil, re
import numpy as np
from PIL import Image
stage,out=map(Path,sys.argv[1:3])
out.mkdir(exist_ok=False,parents=True)
summary={}
for n,(job,car,pay) in zip(map(int,sys.argv[3:6]),[('pine-supply',8,1800),('ice-supply',0,4400),('ice-explore',10,2700)],strict=True):
    saved=stage/f'Data{n}/Saved'
    lines=[]
    for i,test in enumerate(('Drive','Resume','Verify')):
        log=(stage/f'Logs/{test}{n}.log').read_text(errors='replace')
        assert 'LogExit: Exiting' in log and 'Error:' not in log and 'loaded=1 paint=1 motor=1' in log
        assert f'P5 open {job} car={car} stage={i} ' in log
        if i==2:assert f'credits={6000+pay}' in log
        else:assert 'P5 verified' in log
        lines.extend(l for l in log.splitlines() if any(t in l for t in ('P5 ','P6 ','LogExit: Exiting','systemresolution.res','LogLoad: Took')))
    (out/f'{job}.txt').write_text('\n'.join(lines)+'\n')
    photos=list((saved/f'Proof{n}').glob('*.png'))
    assert len(photos)>=10
    for p in photos:
        im=Image.open(p).convert('RGB')
        assert im.size==(1920,1080) and np.asarray(im).std()>10
        if p.stem.split('_')[-1] in ('2','5','Paid','Board','Start','Verified'):shutil.copy(p,out)
    summary[job]=dict(photos=len(photos),credits=6000+pay)
    if not car==8:continue
    assert any('P6 distance LOD=1' in l for l in lines)
    wav=saved/'BouncedWavFiles/RidgeboundMix.wav'
    with wave.open(str(wav)) as w:
        assert w.getsampwidth()==2
        pcm=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
        summary['audio']=dict(channels=w.getnchannels(),Hz=w.getframerate(),seconds=w.getnframes()/w.getframerate(),rms=np.mean(pcm**2)**.5,peak=max(abs(pcm)))
        assert .0001<summary['audio']['rms'] and summary['audio']['peak']<.9999
    shutil.copy(wav,out)
(out/'Proof.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)
