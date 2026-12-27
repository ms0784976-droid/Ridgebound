"""Verify and bundle this isolated revision. Never include local progress or build caches."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from hashlib import sha256
import ast,json,re,base64,struct
root=Path(__file__).resolve().parents[2]
ue=root/'Ridgebound_UE'
car=root/'Vehicles/01_Asterion'
skip={'Intermediate','Saved','Binaries','DerivedDataCache','.git','.vs','node_modules','__pycache__'}
dest=root.parent/'Ridgebound_Habitat_UE5.8.zip'
def selected(p):
    return (p.is_file() and not set(p.relative_to(root).parts)&skip and p.resolve().is_relative_to(root)
        and p.suffix.lower() not in ['.exe','.pyc','.pdb','.blend1','.sav','.log','.sln','.obj','.user']
        and not p.name.endswith('Draft.png'))
def inventory():
    files=[root/n for n in ['Habitat.html','HABITAT_AR.md','Worlds.html','WORLDS_AR.md','S5_AR.md','index.html','Atlas.html','START_AR.md','FLEET_AR.md','TESTS.md']]
    for d in ['Vehicles','Ridgebound_Final','Ridgebound_Master','Ridgebound_UE']:
        files.extend(p for p in sorted((root/d).rglob('*')) if selected(p))
    return {p.relative_to(root).as_posix():p for p in files}
if __name__=='__main__':
    entries=inventory()
    for k,p in entries.items():
        if k.endswith('.py'):ast.parse(p.read_text('utf-8-sig'))
    fleet=json.loads((root/'Vehicles/profiles.json').read_text('utf8'))
    assert len(fleet)==14
    assert 'const fleet='+json.dumps(fleet)+';'==(ue/'Play/fleet.js').read_text('ascii')
    for i,c in enumerate(fleet):
        v=root/'Vehicles'/c['folder']
        model=c['model']
        key=model.split('_')[0]
        tex=ue/'SurfaceSource'/(key if i else '')
        report=json.loads((v/'Game/Inspection.json').read_text('utf8'))
        assert len(report['bones_m'])==(16 if c['heavy'] else 9) and report['triangles']==c['tri']
        cases=report['overlapping_triangles_pairs']
        assert len(cases)==(54 if c["heavy"] else 36) and not any(cases.values())
        assert (v/(model+'.blend')).stat().st_size>1000000 and (v/'Game'/('SK_'+model+'.fbx')).stat().st_size>1000000
        assert (v/'ORBIT.html').exists()
        assert (ue/'Evidence/Fleet'/(model+'.png')).stat().st_size>25000
        if c['heavy']:assert (v/'Studio/Cab.png').stat().st_size>60000
        if i:
            for k in ['Front','Rear','Mud']:
                img=(v/'Studio'/(k+'.png')).read_bytes()
                assert len(img)>100000 and struct.unpack('>II',img[16:24])==(1200,720)
        mesh=json.loads((v/'Review/mesh.js').read_text().split('=',1)[1].strip().rstrip(';'))
        data=(ue/'Content/S5Drive'/(key+'.rbm')).read_bytes()
        assert struct.unpack('<4sII',data[:12])==(b'RBS2',20 if c['heavy'] else 13,c['tri'])
        assert len(base64.b64decode(mesh['mesh']))==48*c['tri']
        for k in ['BaseColor','ORM','DustMudWet']:
            n='T_S5_'+k+'.png'
            assert base64.b64decode(mesh[k].split(',')[1])==(v/'Game/Textures'/n).read_bytes()==(tex/n).read_bytes()
        print(model,c['tri'],'PASS')
    for name in ('VIEW.html','ORBIT.html'):
        for path in re.findall('(?:src|href)="([^"]+)"',(car/name).read_text('utf8')):
            assert (car/path).resolve().relative_to(root).as_posix() in entries,path
    assert (ue/'Content/S5Drive/Asterion.rbm').read_bytes()[:4]==b'RBS2'
    report=json.loads((car/'Game/Inspection.json').read_text())
    assert report['triangles']==287152 and not any(report['overlapping_triangles_pairs'].values())
    assert len(report['bones_m'])==9
    asset=json.loads((car/'Review/mesh.js').read_text().split('=',1)[1].strip().rstrip(';'))
    assert len(base64.b64decode(asset['mesh']))==48*report['triangles']
    for k in ['BaseColor','ORM','DustMudWet']:
        n='T_S5_'+k+'.png'
        assert base64.b64decode(asset[k].split(',')[1])==(car/'Game/Textures'/n).read_bytes()==(ue/'SurfaceSource'/n).read_bytes()
    for n in ['01-Sawmill.png','06-Rut.png','Blackpine.webm','front.png']:
        assert (ue/'Evidence'/n).is_file()
    for p in (ue/'Survey').glob('*.csv'):assert len(p.read_text().splitlines())==1202
    assert len(list((ue/'Survey').glob('*.csv')))==8
    for i in range(3):assert (ue/'Evidence/Fleet'/('Atlas'+str(i)+'.png')).stat().st_size>100000
    assert len(entries)==len(set(k.lower() for k in entries))
    for name in ('Blackpine','Whitefall','RedMesa','Tidewater'):
        d=ue/'Worlds'/name
        assert (d/(name+'.r16')).stat().st_size==4033*4033*2
        for key in [name+'.blend','Surface.js','Orbit.js','Traverse.js','Overview.png']:
            assert (d/key).stat().st_size>50000
    assert len(list((ue/'Content/Traverse').glob('Area*.bin')))==4
    assert len(list((ue/'Evidence/Habitat/Before').glob('M*-*.png')))==9
    assert len(list((ue/'Evidence/Habitat').glob('M*-*.png')))==9
    assert (ue/'Evidence/Habitat/Compare.png').exists()
    assert len(list((ue/'Evidence/Habitat/UHD').glob('M*-*.png')))==9
    for name,digest in json.loads((ue/'Evidence/Habitat/Resources.json').read_text()).items():
        rel='Ridgebound_UE/Worlds/Habitat/'+name
        assert rel in entries and sha256(entries[rel].read_bytes()).hexdigest()==digest,rel
    with ZipFile(dest,'x' ,ZIP_DEFLATED,compresslevel=3) as z:
        for n,p in entries.items():z.write(p,n)
    with ZipFile(dest) as z:
        assert z.testzip() is None and set(z.namelist())==set(entries)
        for n,p in entries.items():assert z.read(n)==p.read_bytes()
    digest=sha256()
    with dest.open('rb') as f:
        for block in iter(lambda:f.read(2**20),b''):digest.update(block)
    print('Verified',len(entries),dest.stat().st_size,'bytes',digest.hexdigest())

