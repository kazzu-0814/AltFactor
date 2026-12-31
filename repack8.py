from pathlib import Path as P
import re,zipfile,shutil,hashlib,subprocess,sys
d=P('work/av-repack')
src=next(P('work/bundle/wheels').glob('av-18.1.1-*.whl'))
assert hashlib.sha256(src.read_bytes()).hexdigest()=='2f93f859e0705abe2958889ef08699db44a3ff11964e1bbe2a6beb95a680e248'
with zipfile.ZipFile(src) as z:
 for f in z.namelist():
  if not f.startswith('av.libs/'):z.extract(f,d)
libs=d/'av.libs'
libs.mkdir(exist_ok=True)
for f in [*P('work/payload/FAT/runtime/ffmpeg').glob('*.dll'),P('work/avdevice-62.dll')]:shutil.copy(f,libs)
for p in d.rglob('*.pyd'):
 b=p.read_bytes()
 for lib in libs.glob('*.dll'):
  b=re.sub(lib.stem.encode()+rb'-[0-9a-f]{32}\.dll\0',lib.name.encode()+bytes(34),b)
 assert not re.search(rb'-[0-9a-f]{32}\.dll',b)
 p.write_bytes(b)
meta=d/'av-18.1.1.dist-info/METADATA'
meta.write_bytes(meta.read_bytes().replace(b'Version: 18.1.1',b'Version: 18.1.1+altfactor8'))
meta.parent.rename(d/'av-18.1.1+altfactor8.dist-info')
subprocess.run([sys.executable,'-m','wheel','pack',str(d),'-d','release'],check=True)
