import pathlib as pl,psutil,subprocess as sp,time,json,sys,difflib,re
for n in [600,1800,3600,7200]:
 lang='en' if n==60 else 'ja'
 f=f'evidence/{n}.flac'
 sp.run(['runtime/ffmpeg/ffmpeg.exe','-v','error','-y','-stream_loop','-1','-i','evidence/'+lang+'.wav','-t',str(n),f],check=True)
 t=time.monotonic()
 p=psutil.Popen([sys.executable,'runtime/python/baseline.py',f,f+'.json',lang],stdout=open(f+'.log','w'))
 peak=private=0
 while p.poll() is None:
  try:
   mem=p.memory_info()
   peak=max(peak,mem.rss);private=max(private,mem.private)
  except psutil.Error:pass
  time.sleep(.2)
 print(n,lang,p.returncode,round(time.monotonic()-t,2),round(peak/1048576,1),round(private/1048576,1),flush=True)

