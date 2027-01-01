from pathlib import Path
import hashlib,json,re
root=Path('work/payload')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
pats=[rb'sk-(?:proj-|ant-)?[a-zA-Z0-9_-]{32,}',rb'gh[pousr]_[A-Za-z0-9]{30,}',rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----',rb'AKIA[A-Z0-9]{16}']
payload={str(f.relative_to(root)):sha(f) for f in root.rglob('*') if f.is_file()}
for name in payload:
 data=(root/name).read_bytes()
 for pat in pats:
  if re.search(pat,data) or re.search(pat,data.replace(b'\x00',b'')):print('REVIEW',name)
print(len(payload),'files')
for mode in ['standard10','offline10','update10']:
 base=Path('work')/(mode+' 日本語')/'Plugin/AviUtl2-AltFactor'
 if base.exists():print(mode,'differences',[n for n,h in payload.items() if not (base/n).exists() or sha(base/n)!=h])
print('licenses',len(list((root/'FAT/licenses').rglob('*'))))
print('notice',sha(root/'FAT/THIRD_PARTY_NOTICES.md'))
Path('qa/payload.json').write_text(json.dumps(payload,indent=1))

