from pathlib import Path
import os,sys,time,json,subprocess as sp,psutil
r=Path("work/offline10 日本語/Plugin/AviUtl2-AltFactor/FAT/runtime").resolve()
env=dict(os.environ,HF_HUB_OFFLINE='1')
env['PATH']=';'.join(str(p.resolve()) for p in Path("qa/cuda/nvidia").glob("*/bin"))+';'+env['PATH']
base=Path('qa/endurance10/worker')
base.mkdir()
start=time.monotonic()
for i in range(31):
 time.sleep(max(0,start+i*120-time.monotonic()))
 dev='cpu' if i%2==0 else 'cuda'
 audio='qa/long.wav' if i%10==0 else 'evidence/ja.wav'
 out=base/f'{i}.json'
 cmd=[r/'python-runtime/python.exe','-I','-B','-X','utf8',r/'python/recognize.py','--model','tiny','--language','ja','--model-dir','qa/models','--input',audio,'--output',out,'--ffmpeg',r/'ffmpeg/ffmpeg.exe','--ffprobe',r/'ffmpeg/ffprobe.exe','--session-dir',base/'session','--device',dev,'--compute-type','int8' if dev=='cpu' else 'float16','--vad']
 if i==3:
  with (base/'cancel.log').open('w') as log:
   cancel=base/'stop'
   args=cmd.copy()
   args[args.index(audio)]='qa/long.wav'
   args+=['--cancel-file',str(cancel)]
   t=time.monotonic()
   p=sp.Popen(args,stdout=log,stderr=sp.STDOUT,env=env)
   try:
    while p.poll() is None:
     if b'"type": "segment"' in (base/'cancel.log').read_bytes():cancel.touch()
     if time.monotonic()-t>100:raise TimeoutError()
     time.sleep(.2)
    assert p.returncode==2 and json.loads(out.with_suffix('.partial.json').read_text())['segments']
   finally:
    if p.poll()==None:p.terminate()
 if i%5==2:
  with (base/'edit.log').open('a') as log:
   sp.run([sys.executable,'qa/relay10.py'],stdout=log,stderr=sp.STDOUT,check=True,timeout=50)
 tick=time.monotonic()
 with (base/f'{i}.log').open('w') as log, (base/'metrics.csv').open('a') as metrics:
  p=sp.Popen(cmd,stdout=log,stderr=sp.STDOUT,env=env)
  proc=psutil.Process(p.pid)
  while p.poll() is None:
   if time.monotonic()-tick>150:
    for child in proc.children(recursive=True):child.terminate()
    p.terminate();raise TimeoutError()
   try:
    for pr in [proc,*proc.children(recursive=True)]:
     print(i,dev,pr.name(),pr.memory_info().rss,round(time.monotonic()-tick,2),file=metrics,sep=',')
   except psutil.NoSuchProcess as exc:print('process ended',exc.pid)
   time.sleep(.08)
  assert p.returncode==0
 data=json.loads(out.read_text())
 s=data['segments']
 assert data['device']==dev and s and all(a['end']<=b['start'] for a,b in zip(s,s[1:]))
 if i%10==0:
  assert all(any(abs(x['start']-60*j)<1 for x in s) for j in range(60))
  assert max(x['end']-x['start'] for x in s)<8
 else:assert s==json.loads(Path(f'qa/rc9-{dev}.json').read_text())['segments']
 print(i,dev,len(s),round(time.monotonic()-tick,2),round(time.monotonic()-start,2),flush=True)

