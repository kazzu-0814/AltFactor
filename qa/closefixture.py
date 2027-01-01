import ctypes as c,sys
u=c.windll.user32
pid=int(sys.argv[1])
@c.WINFUNCTYPE(c.c_int,c.c_void_p,c.c_void_p)
def scan(w,l):
 v=c.c_ulong();u.GetWindowThreadProcessId(w,c.byref(v))
 if v.value==pid:
  b=c.create_unicode_buffer(256);u.GetClassNameW(w,b,256)
  t=c.create_unicode_buffer(256);u.GetWindowTextW(w,t,256)
  if b.value=="aviutl2Manager" and t.value.endswith(".aup2"):print("closing",t.value);u.PostMessageW(w,16,0,0)
 return 1
u.EnumWindows(scan,0)

