import os,sys,time
from pathlib import Path
sys.path.insert(0,'runtime/python')
from att_engine.recognition_service import RecognitionService
s=RecognitionService()
for i in range(2):
 t=time.monotonic()
 print(s.recognize(dict(input='evidence/ja.wav',output=f'evidence/service{i}.json',ffmpeg='runtime/ffmpeg/ffmpeg.exe',ffprobe='runtime/ffmpeg/ffprobe.exe',model_dir=str(Path(os.environ['LOCALAPPDATA'])/'AviUtl2ATT/runtime/models'),model='small',language='ja',device='auto')),time.monotonic()-t)
