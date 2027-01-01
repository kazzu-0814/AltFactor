exec(open("integrate5.py",encoding="utf8").read().split("key=r")[0])
p=sp.Popen([P/'aviutl.exe',P.parent/'動画 テスト.avi'],cwd=P)
print('pid',p.pid)
m=find(p.pid,'動画 テスト')
time.sleep(1)
h=find(p.pid,'拡張編集')
if not u.IsWindowVisible(h):u.PostMessageW(m,273,11032,0)
time.sleep(.5)
print(m,h,u.IsWindowVisible(h))
for msg in [516,517]:u.PostMessageW(h,msg,0,100*65536+150)
time.sleep(1)
@c.WINFUNCTYPE(c.c_int,c.c_void_p,c.c_void_p)
def popup(w,l):
 pid=c.c_ulong();u.GetWindowThreadProcessId(w,c.byref(pid))
 if pid.value!=p.pid:return 1
 b=c.create_unicode_buffer(512);u.GetClassNameW(w,b,512)
 if b.value=='#32768':
  menu=u.SendMessageW(w,0x1e1,0,0)
  def show(menu,pre):
   for i in range(u.GetMenuItemCount(menu)):
    u.GetMenuStringW(menu,i,b,512,1024)
    name=b.value
    if not pre or 'インポート' in name or 'エクスポート' in name:print(w,pre,i,name,u.GetMenuItemID(menu,i))
    sub=u.GetSubMenu(menu,i)
    if sub:show(sub,pre+name)
  show(menu,'')
 return 1
u.EnumWindows(popup,0)
u.PostMessageW(h,31,0,0);time.sleep(.3);u.PostMessageW(m,16,0,0)


