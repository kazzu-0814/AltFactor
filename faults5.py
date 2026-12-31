from pathlib import Path
import os,sys,types,runpy,subprocess,tempfile,errno,json
from unittest.mock import patch
worker=Path("runtime/python/one_worker.py").resolve()
with tempfile.TemporaryDirectory(dir="evidence") as t:
 root=Path(t).resolve()
 tempfile.tempdir=str(root)
 source=root/"clip.wav";source.touch()
 (root/"model.bin").touch()
 out=root/"result.json"
 os.environ.update(ALTFACTOR_MODEL=str(root),ALTFACTOR_BACKEND="cuda")
 sys.argv=[str(worker),str(source),str(out),"ja"]
 calls=[]
 def select(model,backend,*a):
  calls.append(backend)
  if backend=="cuda":raise RuntimeError("injected CUDA failure")
  return "cpu","int8",0
 class Stub:
  def __init__(self,*a,**k):pass
  def transcribe(self,*a,**k):
   word=types.SimpleNamespace(start=0,end=.9,word="test")
   return [types.SimpleNamespace(words=[word])],None
 sys.modules["att_engine.compute"]=types.SimpleNamespace(select=select)
 sys.modules["faster_whisper"]=types.SimpleNamespace(WhisperModel=Stub)
 with patch.object(subprocess,"check_output",side_effect=lambda args:b"1" if "ffprobe" in str(args[0]) else bytes(32000)):
  try:runpy.run_path(str(worker),run_name="__main__")
  except SystemExit as e:assert e.code==0
  assert calls==["cuda","cpu"] and json.loads(out.read_text())[0]["text"]=="test"
  old=out.read_bytes()
  with patch.object(Path,"write_text",side_effect=OSError(errno.ENOSPC,"disk full")):
   try:runpy.run_path(str(worker),run_name="__main__")
   except SystemExit as e:assert e.code!=0
   else:raise AssertionError()
  assert out.read_bytes()==old
  print("PASS injected GPU backend failure, ENOSPC")
