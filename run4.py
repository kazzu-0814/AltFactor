import psutil,subprocess,time,sys,pathlib,json,os
for n in (600,1800,3600,7200):
 f=pathlib.Path(f'evidence/{n}.flac')
 if not f.exists():
  subprocess.run(['runtime/ffmpeg/ffmpeg.exe','-v','error','-stream_loop','-1','-i','evidence/ja.wav','-t',str(n),f],check=True)
 t=time.monotonic()
 with open(f'evidence/rc4-{n}.log','w') as log:
  p=psutil.Popen([sys.executable,'runtime/python/one_worker.py',str(f),f'evidence/rc4-{n}.json','ja'],stdout=log,stderr=log)
  peak=priv=child=cpu=0
  while p.poll() is None:
   try:
    m=p.memory_info()
    peak=max(peak,m.rss);priv=max(priv,m.private)
    child=max(child,sum(x.memory_info().rss for x in p.children()))
    c=p.cpu_times();cpu=c.user+c.system
   except psutil.Error:pass
   time.sleep(.2)
  print(n,p.returncode,time.monotonic()-t,peak,priv,child,cpu,flush=True)
  if p.returncode:break
