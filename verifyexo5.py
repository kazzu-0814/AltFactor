exec(open('exocheck5.py',encoding='utf8').read().split('for msg')[0])
try:
 for cmd,file in [(1037,'字幕 テスト.exo'),(1038,'再出力.exo')]:
  u.PostMessageW(h,273,cmd,0)
  for _ in range(50):
   time.sleep(.2)
   win=next((w for w,title in windows(p.pid).items() if title == ('開く' if cmd==1037 else '名前を付けて保存') and u.IsWindowVisible(w)),None)
   if win and u.GetDlgItem(win,1):break
  print('dialog',win,flush=True)
  if not win:break
  time.sleep(1.5)
  items=[]
  @c.WINFUNCTYPE(c.c_int,c.c_void_p,c.c_void_p)
  def getedit(w,l):
   b=c.create_unicode_buffer(100)
   u.GetClassNameW(w,b,100)
   if b.value=="Edit" and u.IsWindowVisible(w):items.append(w)
   return 1
  u.EnumChildWindows(win,getedit,0)
  print('edits',items)
  if items:
   u.SendMessageW(items[-1],12,0,c.c_wchar_p(str(P.parent/file)))
   time.sleep(.4)
   u.PostMessageW(u.GetDlgItem(win,1),245,0,0)
  for item in ([] if items else [1148,1152]):
   if u.GetDlgItem(win,item):
    print(item,u.SetDlgItemTextW(win,item,str(P.parent/file)))
    u.PostMessageW(u.GetDlgItem(win,1),245,0,0)
    break
  time.sleep(5)
  print(list(windows(p.pid).values())[:4])
 print('roundtrip', (P.parent/'再出力.exo').exists())
finally:
 u.PostMessageW(m,16,0,0)
 time.sleep(1)
 for w,title in windows(p.pid).items():
  if u.GetDlgItem(w,7):u.PostMessageW(w,273,7,0)
 try:p.wait(timeout=3)
 except sp.TimeoutExpired:p.terminate()




