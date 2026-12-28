"""Extract comparable numeric rows only. Exclude engine startup and the first 30 frames."""
import csv
import math
import sys
from pathlib import Path
from statistics import median

csv.field_size_limit(16*1024*1024)

def frames(path):
    with open(path,encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            if row["FrameTime"]=="FrameTime":
                break
            yield [float(row[k]) for k in ("FrameTime","GameThreadTime","GPUTime")]

with Path(sys.argv[3]).open("x",newline="",encoding="utf-8") as f:
    out=csv.writer(f,lineterminator="\n")
    out.writerow(["run","index","frameMs","gameMs","gpuMs"])
    for label,src in zip(("before","after"),sys.argv[1:3]):
        data=list(frames(src))
        assert len(data)==300,len(data)
        for i,row in enumerate(data):
            out.writerow([label,i,*row])
        t=sorted(r[0] for r in data[30:])
        print(label,"median,p95,p99,max",median(t),*(t[math.ceil(p*len(t))-1] for p in (.95,.99,1)))
