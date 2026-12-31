from pathlib import Path
import json,hashlib,shutil,subprocess
w=Path('work')
p=w/'payload'
r=p/'FAT/runtime'
f=r/'ffmpeg'
f.mkdir(exist_ok=True,parents=True)
d=w/'ffmpeg-8.1.1'
for file in [d/'ffmpeg.exe',d/'ffprobe.exe',*d.glob('lib*/*-*.dll')]:
 shutil.copy(file,f)
shutil.copy('C:/mingw64/bin/libwinpthread-1.dll',f)
shutil.copytree('C:/mingw64/licenses/winpthreads',f/'winpthreads',dirs_exist_ok=True)
for exe in ['ffmpeg','ffprobe']:
 banner=subprocess.check_output([str((f/(exe+'.exe')).resolve()),'-version']).decode()
 assert '8.1.4' in banner and '--enable-gpl' not in banner and '--enable-nonfree' not in banner
 (f/(exe+'.txt')).write_text(banner)
shutil.copy(d/'COPYING.LGPLv2.1',f)
shutil.copy(w/'ff814.tar.xz',f/'ffmpeg.tar.xz')
shutil.copy('ffpatch.py',f)
(f/'manifest.json').write_text(json.dumps({a.name:hashlib.sha256(a.read_bytes()).hexdigest().upper() for a in f.iterdir() if a.suffix in ['.exe','.dll']}))
shutil.copytree('runtime/python',r/'python',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','tests','*.pyc'))
shutil.copy('release/speech.ps1',r)
shutil.copy('plugin/target/release/aviutl2_fat_plugin.dll',p/'AviUtl2FAT.aux2')
shutil.copy('plugin/package.txt',p)
shutil.copy('LICENSE',p/'FAT')
