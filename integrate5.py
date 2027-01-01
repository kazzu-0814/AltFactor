import ctypes as c,subprocess as sp,time,pathlib,winreg as reg,psutil
u=c.windll.user32
P=pathlib.Path('evidence/aviutl110').resolve()
app=next(pathlib.Path('dist').glob('*RC6-x64/Plugin/AviUtl2FAT/FAT/AviUtl2FAT.App.exe')).resolve()
def windows(pid):
 d={}
 def read(h,l):
  owner=c.c_ulong()
  u.GetWindowThreadProcessId(h,c.byref(owner))
  if owner.value==pid:
   b=c.create_unicode_buffer(2048)
   u.GetWindowTextW(h,b,len(b))
   if b.value:d[h]=b.value
  return 1
 u.EnumWindows(c.WINFUNCTYPE(c.c_int,c.c_void_p,c.c_void_p)(read),0)
 return d
def find(pid,s):
 for i in range(60):
  for h,name in windows(pid).items():
   if s in name:return h
  time.sleep(.2)
 raise Exception(windows(pid))
def dismiss(pid):
 for w,title in windows(pid).items():
  b=c.create_unicode_buffer(2048)
  u.GetDlgItemTextW(w,65535,b,len(b))
  if '前回の作業の自動保存' in b.value:
   u.PostMessageW(w,273,7,0)
   time.sleep(.6)

key=r'Software\AltFactor\One'
try:reg.OpenKey(reg.HKEY_CURRENT_USER,key)
except FileNotFoundError:pass
else:raise Exception('Existing settings')
with reg.CreateKey(reg.HKEY_CURRENT_USER,key) as k:reg.SetValueEx(k,'App',0,reg.REG_SZ,str(app))
p=sp.Popen([P/'aviutl.exe',P.parent/'動画 テスト.avi'],cwd=P)
try:
 h=find(p.pid,'AltFactor for')
 time.sleep(2)
 main=find(p.pid,'動画 テスト')
 print(windows(p.pid)[main])
 u.PostMessageW(main,273,11031,0);time.sleep(.6)
 print('visible',u.IsWindowVisible(h))
 u.PostMessageW(u.GetDlgItem(h,100),245,0,0)
 time.sleep(8)
 def apps():return [x.pid for x in psutil.process_iter(['name']) if x.info['name']=='AviUtl2FAT.App.exe' and pathlib.Path(x.exe())==app]
 print('launch',apps())
 a,=apps()
 dismiss(a)
 win=find(a,'RC6 | AviUtl One')
 u.PostMessageW(u.GetDlgItem(h,101),245,0,0)
 time.sleep(4)
 print('after send',apps(),windows(a))
 for w,title in windows(a).items():
  if w==win or 'AviUtl One' not in title:continue
  b=c.create_unicode_buffer(2048)
  u.GetDlgItemTextW(w,65535,b,len(b));print('dialog',b.value)
  u.PostMessageW(w,273,7,0)
 time.sleep(1)
 sp.Popen([app,'--aviutl2']).wait(timeout=10)
 time.sleep(.5)
 print('switch',windows(a)[win])
 u.PostMessageW(win,16,0,0)
finally:
 reg.DeleteKey(reg.HKEY_CURRENT_USER,key)
 for w,title in windows(p.pid).items():
  if '動画 テスト' in title:u.PostMessageW(w,16,0,0)



