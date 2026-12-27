"""Offline texture for orbit.js (file:// cannot upload cross-origin JPG to WebGL)."""
from pathlib import Path
import base64,json
for f in (Path(__file__).resolve().parents[1]/'Worlds').glob('*/Orbit.js'):
    d=json.loads(f.read_text()[9:-2])
    d['rgb']='data:image/jpeg;base64,'+base64.b64encode((f.parent/'Survey.jpg').read_bytes()).decode()
    f.write_text('register('+json.dumps(d)+');','ascii')
