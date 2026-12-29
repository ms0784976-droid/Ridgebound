"""Inspect only isolated automated slots. Optionally seed a disposable fallback fixture."""
import argparse,struct
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument("stage",type=Path)
parser.add_argument("run",type=int)
parser.add_argument("--clone",type=int)
args=parser.parse_args()
slots=args.stage/"Saved/SaveGames"
def read(slot):
    data=slot.read_bytes()
    start=data.index(b'RBS2\x04\x00\x00\x00')
    serial,guard=struct.unpack_from('<II',data,start+8)
    payload=data[start+16:start+15688]
    assert len(payload)==15672
    value=2166136261^serial
    for c in payload:value=((value^c)*16777619)&0xffffffff
    assert value==guard and serial>0
    return serial,data,start
for key in ['pine-supply_8','ice-supply_0','ice-explore_10']:
    pair=sorted((read(slots/f'P5_Test{args.run}_{key}_1_{c}.sav'),c) for c in 'AB')
    assert pair[1][0][0]==pair[0][0][0]+1
    print(key,"two valid records",pair[0][0][0],pair[1][0][0])
    if args.clone and key=='pine-supply_8':
        assert args.clone!=args.run and args.clone>0
        for (serial,data,offset),c in pair:
            if serial==pair[-1][0][0]:
                copy=bytearray(data)
                copy[offset+16]^=1
                data=bytes(copy)
                print("corrupting disposable clone only",serial)
            with (slots/f'P5_Test{args.clone}_{key}_1_{c}.sav').open('xb') as f:f.write(data)
