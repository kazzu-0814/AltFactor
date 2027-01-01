from pathlib import Path as P
import json,hashlib,zipfile,shutil,sys
d=P('out10')
d.mkdir(exist_ok=True)
def sha(f):
 with f.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
if 'sum' in sys.argv:
 f=d/'SHA256SUMS.txt'
 files=sorted(i for i in d.iterdir() if i!=f)
 f.write_text(''.join(sha(i)+'  '+i.name+'\n' for i in files))
 for line in f.read_text().splitlines():
  h,name=line.split('  ')
  assert sha(d/name)==h
 print(len(files),'verified')
 sys.exit()
for f in [*P('dist').glob('*RC10*.exe'),P('dist/THIRD_PARTY_LICENSES.zip')]:
 shutil.copyfile(f,d/f.name)
 assert sha(f)==sha(d/f.name)
root=P('work/payload')
for name,files in [('AltFactor-2.0.6-RC10-x64.zip',[(f,f.relative_to(root).as_posix()) for f in root.rglob('*') if f.is_file()]),('AltFactor-AviUtlOne-Plugin-2.0.6-RC10-x86.zip',[(f,f.name) for f in map(P,['one/AltFactor.auf','one/README.md','LICENSE'])])]:
 with zipfile.ZipFile(d/name,'w',8) as z:
  for f,arc in files:z.write(f,arc)
  if name.endswith('x64.zip'):
   for part in ['core','desktop']:
    with zipfile.ZipFile('work/'+part+'.zip') as runtime:
     for entry in runtime.infolist():
      path=entry.filename
      assert not path.startswith(('/',chr(92))) and '..' not in P(path).parts and ':' not in path
      if not entry.is_dir():z.writestr('FAT/dotnet/'+path,runtime.read(entry))
   z.write(d/'README.md','INSTALL_GUIDE.md')
 with zipfile.ZipFile(d/name) as z:
  assert z.testzip()==None and len(z.namelist())==len(set(z.namelist()))
  if name.endswith('x64.zip'):
   assert 'FAT/dotnet/dotnet.exe' in z.namelist()
   print(len(z.namelist()))
a=json.loads(P('dist/SBOM.json').read_text().replace('2.0.6-RC8','2.0.6-RC10').replace('2.0.6-rc.8','2.0.6-rc.10'))
c=a['components']=[i for i in a['components'] if i['type']!='file']
for x in ['work/payload','work/bundle','one/AltFactor.auf','work/core.zip','work/desktop.zip','release/RC10.iss','release/desktop.ps1','release/backup.iss']:
 for f in ([P(x)] if P(x).is_file() else sorted(P(x).rglob('*'))):
  if f.is_file():c.append(dict(type='file',name=f.as_posix(),hashes=[dict(alg='SHA-256',content=sha(f))]))
c.append(dict(type='application',name='AviUtl2FAT.Worker',version='2.0.6-rc.10'))
for f in P('qa/cuda').glob('*.dist-info'):
 name,ver=f.name.removesuffix('.dist-info').rsplit('-',1)
 c.append(dict(type='library',scope='optional',name=name,version=ver,description='QA only, not bundled'))
(d/'SBOM.json').write_text(json.dumps(a,indent=2))
(d/'THIRD-PARTY-NOTICES').write_text(P('dist/THIRD_PARTY_NOTICES.md').read_text().replace('RC8','RC10'))
