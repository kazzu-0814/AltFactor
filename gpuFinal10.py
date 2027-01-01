from pathlib import Path
import sys,os,subprocess as sp,time,json
from monitor10 import health
r=Path('work/offline10 日本語/Plugin/AviUtl2-AltFactor/FAT/runtime').resolve()
env=dict(os.environ,HF_HUB_OFFLINE='1')
env['PATH']=';'.join(str(p.resolve()) for p in Path("qa/cuda/nvidia").glob("*/bin"))+';'+env['PATH']
base=Path('qa/gpuFinal10')
base.mkdir()
for tag in ['cpu','cuda','cancel','exit','retry','oom']:
 dev='cpu' if tag=='cpu' else 'cuda'
 audio='qa/long.wav' if tag in ['cancel','exit'] else 'evidence/ja.wav'
 out=base/(tag+'.json')
 cancel=base/'cancel.request'
 cmd=[r/'python-runtime/python.exe','-I','-B','-X','utf8',r/'python/recognize.py','--model','tiny','--language','ja','--model-dir','qa/models','--input',audio,'--output',out,'--ffmpeg',r/'ffmpeg/ffmpeg.exe','--ffprobe',r/'ffmpeg/ffprobe.exe','--session-dir',base/'session','--device',dev,'--compute-type','int8' if dev=='cpu' else 'float16','--vad','--cancel-file',cancel]
 if tag=='oom':
  cmd[5:6]=['-c',"""import runpy,sys,faster_whisper
orig=faster_whisper.WhisperModel.transcribe
def transcribe(self,*a,**k):
 if self.model.device=='cuda':raise RuntimeError('CUDA out of memory QA-marker')
 return orig(self,*a,**k)
faster_whisper.WhisperModel.transcribe=transcribe
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')""",cmd[5]]
 if tag in ['cancel','exit']:out.write_bytes(b'prior')
 start=time.monotonic()
 samples=[health()[2]]
 log=base/(tag+'.log')
 with log.open('wb') as f:
  p=sp.Popen(cmd,env=env,stdout=f,stderr=sp.STDOUT)
  try:
   while p.poll()==None:
    samples.append(health()[2])
    if tag in ['cancel','exit'] and b'"type": "segment"' in log.read_bytes():
     if tag=='exit':p.terminate();p.wait();break
     cancel.touch()
    if time.monotonic()-start>100:raise TimeoutError()
    time.sleep(.15)
  finally:
   if p.poll()==None:p.terminate();p.wait()
 print(tag,p.returncode,round(time.monotonic()-start,3),samples[0],max(samples),health()[2],flush=True)
 if tag in ['cancel','exit']:
  assert p.returncode and out.read_bytes()==b'prior'
  if tag=='cancel':
   assert p.returncode==2 and json.loads(out.with_suffix('.partial.json').read_text())['segments']
   cancel.unlink()
 else:
  if tag=='oom':
   dev='cpu'
   assert b'QA-marker' not in log.read_bytes() and b'ATT_MODEL_LOAD_FAILED' in log.read_bytes()
  data=json.loads(out.read_text())
  assert not p.returncode and data['device']==dev and data['segments']==json.loads(Path(f'qa/rc9-{dev}.json').read_text())['segments']

