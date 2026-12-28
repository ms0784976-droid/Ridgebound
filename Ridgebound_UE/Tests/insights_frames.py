"""Summarize UE GameThread frame start intervals, retaining the full timing series."""
import csv,json,re
from pathlib import Path
import numpy as np
from PIL import Image
import sys
root=Path(__file__).resolve().parents[1]
out=root/'Evidence/Habitat2'
run=Path(sys.argv[1])
tag=sys.argv[2] if len(sys.argv)>2 else ''
if tag:assert tag.isalnum()
table={}
qualityRun=len(sys.argv)>3 and sys.argv[3]=='--tiers'
for side in (['After'] if qualityRun else ['Before','After']):
    for visit in (['-'+tag] if tag else ['','-Repeat']):
      for quality in (['High','Medium','Low','Epic'] if qualityRun else ['High']):
        base='M0-'+quality+'-'+side+visit
        with (root/'Intermediate'/(base+'.csv')).open() as f:
            rows=[float(r['StartTime']) for r in csv.DictReader(f)
                  if r['ThreadName']=='GameThread' and r['TimerName']=='Frame' and r['Depth']=='1']
        assert len(rows)==335,(base,len(rows))
        times=np.diff(rows)*1000
        assert min(times)>0
        table[base]={}
        if qualityRun:
            data=(run/'Saved/HabitatProfile'/(base+'.log')).read_text(errors='replace')
            groups=dict(re.findall(r'BlackpineKit (\d+) (\d+)',data))
            assert len(groups)==66 and 'LogExit: Exiting.' in data
            assert not re.search(r'Failed to compile material|missing usage flag|: Error:',data,re.I)
            table[base]['instancesByGroup']={k:int(v) for k,v in groups.items()}
        for index,station in enumerate((192,472,495)):
            with Image.open(run/'Saved/Habitat2'/side/f'M0-{station}.png') as im:
                assert im.size==(2560,1440),im.size
            pos=index*111
            sample=times[pos+35:pos+95]
            table[base][station]={'medianMs':round(float(np.median(sample)),3),
                'p95Ms':round(float(np.percentile(sample,95)),3),
                'overBudget':int((sample>1000/60).sum()),
                'intervalsMs':np.round(times[pos:pos+111],4).tolist()}
            print(base,station,list(table[base][station].values())[:3])
(out/('FrameIntervals'+tag+'.json')).write_text(json.dumps(table,indent=2))
