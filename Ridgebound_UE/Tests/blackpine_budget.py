"""Static source budgets, not GPU counters. Run after world_assets and habitat2."""
import json
from pathlib import Path
u=Path(__file__).resolve().parents[1]
out=u/'Evidence/Habitat2'
assets=json.loads((u/'Evidence/Worlds/Assets.json').read_text())
mobile=json.loads((out/'Portable.json').read_text())
counts=json.loads((out/'Review/Instances.json').read_text())
meshes=sorted(assets[0]['blackpineKit']['meshes'].items())
assert len(counts)==len(meshes)==66
tiers=json.loads((out/'FrameIntervalsS1Warm.json').read_text())
assert counts==tiers['M0-High-After-S1Warm']['instancesByGroup']
rows=[]
for i,a in enumerate(assets):
    def used(path):
        if path.startswith('Worlds/PBR/'):return True
        if path.startswith('SurfaceSource/'):return 'weathered_planks' in path or 'brown_mud_03' in path
        return path.startswith('Worlds/Habitat/') and any(s in path for s in
            ['Botany.png','Flow_N.png','rock_boulder_dry','bark_brown_02','gravelly_sand']+
            ([] if i else ['brown_mud_leaves_01']))
    selected={p:dim for p,dim in a['imageDimensions'].items() if used(p)}
    assert len(selected)==(23 if i==0 else 20),len(selected)
    for name,cap in zip(['Low','Medium','High','Epic'],[1024,2048,4096,8192]):
        # Approximate BC1/BC4 at 4 bpp, BC5/alpha at 8 bpp, including mip chain.
        memory=sum(min(w,cap)*min(h,cap)*(1 if 'nor_dx' in p or p.endswith('.png') else .5)*4/3
                   for p,(w,h) in selected.items())
        instances=tris=0
        if not i:
            for j,(_,mesh) in enumerate(meshes):
                n=tiers['M0-'+name+'-After-S1Warm']['instancesByGroup'][str(j)]
                instances+=n
                tris+=n*mesh['triangles']
        rows.append(dict(region=a['name'],quality=name,kitInstances=instances,
            kitSourceTrianglesBeforeCulling=tris,portableSceneTriangles=mobile[i]['triangles'],
            nativeNearAndFarTerrainPeakTriangles=397077 if not i else None,
            assumedMaxMipSize=cap,estimatedSurfaceMiB=round(memory/2**20,2),trackFieldMiB=2 if not i else 0))
(out/'Budgets.json').write_text(json.dumps(rows,indent=2))
for row in rows[:4]:print(row)
