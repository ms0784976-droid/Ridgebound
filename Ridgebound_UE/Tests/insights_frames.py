"""Summarize UE GameThread frame start intervals, retaining the full timing series."""
import csv,json
from pathlib import Path
import numpy as np
from PIL import Image
import sys
root=Path(__file__).resolve().parents[1]
out=root/'Evidence/Habitat2'
run=Path(sys.argv[1])
table={}
for side in ('Before','After'):
    for visit in ('','-Repeat'):
        base='M0-High-'+side+visit
        with (root/'Intermediate'/(base+'.csv')).open() as f:
            rows=[float(r['StartTime']) for r in csv.DictReader(f)
                  if r['ThreadName']=='GameThread' and r['TimerName']=='Frame' and r['Depth']=='1']
        assert len(rows)==335,(base,len(rows))
        times=np.diff(rows)*1000
        assert min(times)>0
        table[base]={}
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
(out/'FrameIntervals.json').write_text(json.dumps(table,indent=2))
