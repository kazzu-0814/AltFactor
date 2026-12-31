from pathlib import Path as P
import zipfile,os,re,hashlib
d=P("dist")
files=[]
for root in ['src','one','plugin','python','runtime/python','tests','config','bridge','evidence/fixture5']:
 for f in P(root).rglob('*'):
  if f.is_file() and not set(f.parts)&{'target','bin','obj','__pycache__','.venv','.git'} and f.suffix not in ['.auf','.exe','.dll','.pdb','.pyc','.zip','.log']:files.append(f)
files+=list(map(P,'''AviUtl2FAT.sln Directory.Build.props LICENSE build-one.cmd tests.ps1 bench8.py bench8.ps1 ffpatch.py stage.py prepare.py media7.py build8.ps1 compile8.ps1 repack8.py trial8.ps1 uninstall8.ps1 pack8.py release/RC8.iss release/desktop.ps1 release/speech.ps1 release/desktop.json release/core.json release/locked.txt release/pins.json release/backup.iss'''.split()))
dest=d/'AltFactor-Source-2.0.6-RC8.zip'
with zipfile.ZipFile(dest,'w',8) as z:
 for f in sorted(files+list(d.glob('*.md'))+[d/'SBOM.json']):
  b=f.read_bytes()
  assert os.environ['USERNAME'].lower().encode() not in b.lower() and not re.search(rb'(?i)[a-z]:[\\/]users[\\/][a-z0-9]|gh[pousr]_[a-zA-Z0-9]{30}|-----BEGIN PRIVATE KEY-----\s+[a-zA-Z0-9+/]{10}',b),f
  z.writestr(f.name if f.parent==d else f.as_posix(),b)
with zipfile.ZipFile(dest) as z:
 assert z.testzip() is None
 print(len(z.namelist()))
