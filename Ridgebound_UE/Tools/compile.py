"""Build the browser verification client from the exact UE simulation headers."""
import json
import base64, os, sys, shutil, subprocess, pathlib
root=pathlib.Path(__file__).resolve().parents[1]
zig=shutil.which('zig') or root.parent.parent/'.toolkit/ziglang/zig.exe'
tmp=root/'Intermediate'/'Portable'
tmp.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,ZIG_LOCAL_CACHE_DIR=str(tmp/'cache'),ZIG_GLOBAL_CACHE_DIR=str(tmp/'global'))
wasm=tmp/'drive.wasm'
flags=['-DSIM_ONLY'] if '--sim' in sys.argv else []
subprocess.run([str(zig),'cc','-target','wasm32-freestanding','-O3','-ffreestanding','-fno-exceptions','-fno-rtti','-std=c++17',
                '-Wl,--no-entry','-Wl,--export-memory','-Wl,-z,stack-size=262144','-nostdlib','-ISource/Ridgebound/Sim',
                *flags,'Tools/bridge.cpp','-o',str(wasm)],cwd=root,env=env,check=True)
print('Compiled',wasm.stat().st_size,'bytes')
if not flags:
    target=root/'Play'/'engine.js'
    target.parent.mkdir(exist_ok=True)
    sources=root/'SurfaceSource'
    files=json.loads((sources/'sets.json').read_text())['sets']
    payload=[]
    for name in files:
        for suffix in ['diff','nor_dx']:
            data=(sources/(name+'_'+suffix+'.jpg')).read_bytes()
            payload.append("data:image/jpeg;base64,"+base64.b64encode(data).decode())
    payload.append('data:image/png;base64,'+base64.b64encode((sources/'spruce.png').read_bytes()).decode())
    (target.parent/'surfaces.js').write_text('const trailSources='+json.dumps(payload)+';',encoding='ascii')
    target.write_text('// Compiled from Source/Ridgebound/Sim via Tools/compile.py\nconst binary="'+base64.b64encode(wasm.read_bytes()).decode()+'";\n',encoding='ascii')
