from pathlib import Path
import os,subprocess as sp,psutil,ctypes as c,time,json,sys,shutil
n=c.WinDLL('nvml.dll')
d=c.c_void_p()
assert n.nvmlInit_v2()==n.nvmlDeviceGetHandleByIndex_v2(0,c.byref(d))==0
def health():
 t=c.c_uint();u=(c.c_uint*2)();mem=(c.c_ulonglong*3)()
 assert not n.nvmlDeviceGetTemperature(d,0,c.byref(t))
 assert not n.nvmlDeviceGetUtilizationRates(d,c.byref(u))
 assert not n.nvmlDeviceGetMemoryInfo(d,c.byref(mem))
 ram=psutil.virtual_memory().available
 free=shutil.disk_usage('.').free
 assert t.value<83 and ram>3*2**30 and free>8*2**30,(t.value,ram,free)
 return [t.value,u[0],mem[2],ram,free]
def responsive(pid):
 u=c.windll.user32
 active=[]
 @c.WINFUNCTYPE(c.c_int,c.c_void_p,c.c_void_p)
 def visit(hwnd,arg):
  owner=c.c_ulong()
  u.GetWindowThreadProcessId(c.c_void_p(hwnd),c.byref(owner))
  if owner.value==pid and u.IsWindowVisible(c.c_void_p(hwnd)):
   active.append(not u.IsHungAppWindow(c.c_void_p(hwnd)))
  return 1
 u.EnumWindows(visit,0)
 return all(active),len(active)
if __name__=='__main__':
 print('preflight',health(),flush=True)
 assert psutil.cpu_percent(2)<75
 base=Path('qa/endurance10');base.mkdir()
 env=dict(os.environ,DOTNET_ROOT=str(Path('../SDK10').resolve()),BENCH_MS='3640000',PYTHONUTF8='1')
 app=Path('evidence/RC10/src/AviUtl2FAT.App/bin/Release/net10.0-windows/AviUtl2FAT.App.exe').resolve()
 start=time.monotonic()
 a=psutil.Popen([app],env=env)
 w=None
 try:
  w=psutil.Popen([sys.executable,'qa/speech10.py'],env=env,stdout=(base/'speech.log').open('w'),stderr=sp.STDOUT)
  old=psutil.disk_io_counters()
  psutil.cpu_percent()
  while (sec:=time.monotonic()-start)<3620:
   assert a.poll()==None and (w.poll()==None or w.returncode==0 and sec>=3600)
   procs=[a]+a.children(True)
   if w.poll()==None: procs.extend(w.children(True))
   rss=0
   for p in procs:
    try:rss+=p.memory_info().rss
    except psutil.NoSuchProcess:pass
   io=psutil.disk_io_counters()
   latency=((io.read_time+io.write_time)-(old.read_time+old.write_time))/max(1,io.read_count+io.write_count-old.read_count-old.write_count)
   assert latency<500,latency
   old=io
   ok,windows=responsive(a.pid)
   assert ok,'window hung'
   with (base/'samples.csv').open('a') as f:
    print(round(sec,2),a.memory_info().rss,rss,sum(a.cpu_times()[:2]),psutil.cpu_percent(),*health(),io.read_bytes,io.write_bytes,round(latency,3),len(list(base.rglob('*.tmp'))),windows,file=f,sep=',')
   time.sleep(2)
  assert w.wait(90)==0 and a.wait(45)==0
  print('completed',time.monotonic()-start)
 finally:
  for p in [w,a]:
   if p and p.poll()==None:
    for child in p.children(True):
     try:child.terminate()
     except psutil.NoSuchProcess:pass
    p.terminate()
