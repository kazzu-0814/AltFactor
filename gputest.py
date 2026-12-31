import os,sys,ctypes,json,time
from pathlib import Path
from att_engine.recognizer import FasterWhisperRecognizer, RecognitionOptions
root=Path(os.environ['LOCALAPPDATA'])
ctx=os.add_dll_directory(str(root/'Programs/Ollama/lib/ollama/cuda_v12'))
lib=ctypes.WinDLL('cublas64_12.dll')
o=RecognitionOptions('small','ja','cuda','float16',False,root/'AviUtl2ATT/runtime/models',True,False,condition_on_previous_text=False)
for n in [600,1800,3600,7200]:
 t=time.monotonic()
 rows,lang=FasterWhisperRecognizer(o).recognize(Path(sys.argv[1])/f'{n}.flac',n)
 result=list(rows)
 Path(f'evidence/gpu-{n}.json').write_text(json.dumps(result),encoding='utf8')
 print('DONE',n,len(result),time.monotonic()-t,flush=True)
