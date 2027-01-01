from pathlib import Path
from compare import read
exec(Path('qa/one.py').read_text().split('exec(a+')[0])
exec(a)
import sys
expected=read(root/'input.exo')
b=b.replace('time.sleep(1)','time.sleep(.35)').replace('time.sleep(.5)','time.sleep(.2)')
d=d.replace('time.sleep(1.5)','time.sleep(.4)').replace('time.sleep(5)','time.sleep(.85)').replace('time.sleep(1)','time.sleep(.35)').replace('except sp.TimeoutExpired:p.terminate()','except sp.TimeoutExpired:p.terminate();raise')
b=b.replace('.35)', '.15)').replace('.2)', '.12)')
d=d.replace('.85)', '.32)').replace('.35)', '.18)').replace('.4)', '.18)').replace('.2)', '.10)')
for n in range(int(sys.argv[1]),101):
 path=root/f'ten{n}'
 path.mkdir(exist_ok=True)
 srcfile=root/f"source{n}.exo"
 srcfile.write_bytes(Path(f"qa/set10/{n}.exo").read_bytes())
 expected=read(srcfile)
 for src,dst in [(srcfile.name,f'ten{n}/first.exo'),(f'ten{n}/first.exo',f'ten{n}/second.exo')]:
  if not (root/dst).exists():
   try:exec(b+d.replace('first.exo',dst).replace('input.exo',src))
   finally:
    if p.poll() is None:p.terminate();p.wait(5)
  assert expected==read(root/dst)
 print('MATCH',n,time.time(),flush=True)
