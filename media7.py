from pathlib import Path
import os,sys,subprocess,wave,math,struct,json,hashlib
root=Path('work/payload/FAT/runtime').resolve()
sys.path.insert(0,str(root/'python'))
from att_engine.audio_converter import AudioConverter
from att_engine.media_probe import probe
from att_engine.errors import AttError
d=Path('work/音声 日本語').resolve()
d.mkdir(exist_ok=True)
f=root/'ffmpeg'
os.environ['PATH']=os.environ['SystemRoot']+'\\System32'
for n,h in json.loads((f/'manifest.json').read_text()).items():
 assert hashlib.sha256((f/n).read_bytes()).hexdigest().upper()==h
a=d/'試験 入力.wav'
b=d/'音声 出力.wav'
with wave.open(str(a),'wb') as w:
 w.setparams((1,2,48000,0,'NONE','NONE'))
 w.writeframes(b''.join(struct.pack('<h',int(1000*math.sin(i/18))) for i in range(96000)))
assert probe(f/'ffprobe.exe',a)['duration_seconds']==2
c=AudioConverter(f/'ffmpeg.exe')
c.convert(a,b,2,enhancement='standard')
with wave.open(str(b)) as w: assert w.getframerate()==16000 and w.getnchannels()==1
old=b.read_bytes()
try:c.convert(d/'missing',b)
except AttError:pass
else:raise ValueError('no error')
assert b.read_bytes()==old and len(list(d.glob('*.wav')))==2
data=subprocess.check_output([str(f/'ffmpeg.exe'),'-loglevel','error','-i',str(Path('../RC6/evidence/動画 テスト.avi').resolve()),'-frames:v','1','-vf',"scale='min(960,iw)':-2",'-f','image2pipe','-vcodec','bmp','pipe:1'],timeout=30)
assert data[:2]==b'BM'
print('PASS hash, probe, audio, error, cleanup, preview',len(data))
