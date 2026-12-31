from pathlib import Path
import json,zipfile,sys
sys.path.insert(0,'runtime/python')
from att_engine.compute import PINS
with zipfile.ZipFile('dist/AltFactor-CUDA12-Adapter-2.0.6-RC4.zip','w',8) as z:
 z.writestr('SHA256.json',json.dumps(PINS,indent=2))
 z.writestr('README.txt',"""AltFactor RC4 CUDA 12 接続補助パッケージ（DLLなし）
本体には検査コードが含まれます。このパッケージは検証機と同一のDLLを照合する補助ツールです。
利用権があるランタイムに対し python verify.py フォルダ を実行してください。
全件一致した場合だけ利用許諾に従い、3ファイルをFAT/runtime/accelerators/cuda12 に配置してください。
一致しない場合は上書きやリネームを行わず、CPUを使用してください。
システムの環境変数変更は不要です。推論の成否は本体が認識時に試験します。
""")
 z.writestr('verify.py',"""import hashlib,json,sys
from pathlib import Path
for name,digest in json.loads(Path(__file__).with_name('SHA256.json').read_text()).items():
 with (Path(sys.argv[1])/name).open('rb') as f:
  if hashlib.file_digest(f,'sha256').hexdigest().upper()!=digest:sys.exit('FAIL '+name)
 print('PASS',name)
""")
