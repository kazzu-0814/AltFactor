from pathlib import Path as P
import hashlib,json
def h(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
def hashes(root):return {f.relative_to(root).as_posix():h(f) for f in P(root).rglob('*') if f.is_file()}
prev=hashes('qa/preliminary10/set10')
now=hashes('qa/set10')
assert all(now[k]==v for k,v in prev.items() if k.endswith(('.exo','.object')))
print('unchanged host inputs',sum(k.endswith(('.exo','.object')) for k in prev))
before=hashes('work/final10 日本語/Plugin/AviUtl2-AltFactor')
payload=hashes('work/payload')
print('changed after rebuild',[k for k in payload if before[k]!=payload[k]])
assert all(before[k]==payload[k] for k in payload if 'AviUtl2FAT.App' not in k)
for f in P('work/payload/FAT').glob('*.deps.json'):
 assert '2.0.6-rc.10' in f.read_text() and '2.0.6-rc.8' not in f.read_text()
for p in P('tests').glob('*/*.cs'):
 if p.name!='Rc10Tests.cs':assert h(p)==h(P('../RC9-preserved')/p)
for r in ['runtime/python/tests','python/tests']:
 for p in P(r).glob('*.py'):
  if p.name!='test_rc10.py':assert h(p)==h(P('../RC9-preserved')/p)
print('existing test sources matched')
for a,b in [('one/AltFactor.auf','work/host tests/aviutl110/AltFactor.auf'),('work/payload/AviUtl2FAT.aux2','work/matrixhost/data/Plugin/AltFactor/AviUtl2FAT.aux2')]:
 assert h(P(a))==h(P(b))
print('host binary plugins matched')
