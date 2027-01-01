from pathlib import Path as P
import re,zipfile,os
d=P('out10')
files=[]
for root in ['src','tests','one','plugin','bridge','python','runtime/python','config']:
 for f in P(root).rglob('*'):
  if f.is_file() and not set(f.parts)&{'target','bin','obj','__pycache__','.venv','.git'} and f.suffix not in ['.auf','.exe','.dll','.pdb','.pyc','.zip','.log']:files.append(f)
files+=list(map(P,'''AviUtl2FAT.sln Directory.Build.props LICENSE build-one.cmd build10.ps1 stage10.ps1 compile10.ps1 trial10.ps1 release/RC10.iss release/desktop.ps1 release/speech.ps1 release/desktop.json release/core.json release/locked.txt release/pins.json release/backup.iss repack8.py ffpatch.py prepare.py stage.py media7.py pack10.py source10.py bench10.py bench10.ps1 monitor10.py gpuFinal10.py qa/verify10.py qa/one10.py qa/one.py qa/compare.py qa/closefixture.py qa/matrix10.ps1 qa/matrix.cpp qa/matrix.cmd qa/speech10.py qa/check10.py qa/relay10.py qa/live10.py qa/checkinstall.py qa/rollbackFinal10.ps1 integrate5.py exocheck5.py verifyexo5.py'''.split()))
dest=d/'AltFactor-Source-2.0.6-RC10.zip'
with zipfile.ZipFile(dest,'w',8) as z:
 for f in sorted(files+[d/'README.md',d/'CHANGELOG.md',d/'THIRD-PARTY-NOTICES']):
  b=f.read_bytes()
  assert os.environ['USERNAME'].lower().encode() not in b.lower() and not re.search(rb'(?i)[a-z]:[\\/]users[\\/][a-z0-9]|gh[pousr]_[a-zA-Z0-9]{30}|-----BEGIN PRIVATE KEY-----\s+[a-zA-Z0-9+/]{10}',b),f
  z.writestr(f.name if f.parent==d else f.as_posix(),b)
with zipfile.ZipFile(dest) as z:
 assert z.testzip()==None
 print(len(z.namelist()))
