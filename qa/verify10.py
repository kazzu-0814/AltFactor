from pathlib import Path
from compare import read
import configparser,sys
def obj(p):
 c=configparser.ConfigParser(interpolation=None,strict=False)
 c.read_string(p.read_text('utf-8-sig'))
 return c
root=Path('work/host tests')
d=Path('qa/matrix10')
a=(d/'sdk.log').read_text().splitlines()
one=two=0
for n in range(1,101):
 f=root/f'ten{n}'
 if (f/'second.exo').exists():
  assert read(f/'first.exo')==read(f/'second.exo')==read(Path(f'qa/set10/{n}.exo')),n
  one+=1
 if f'reloaded {n}' not in a:continue
 fps=[24,25,30,50,60][(n-1)%5]
 assert (d/f'{n}.aup2').stat().st_size>0
 src=obj(Path(f'qa/set10/{n}.object'))
 for phase in range(2):
  for i in range(2):
   assert f'{n} {phase} {i} 1 {i*fps*2} {i*fps*2+fps-1}' in a
   out=obj(d/f'{n}-{phase}-{i}.object')
   assert src[str(i)]['frame']==out['Object']['frame']
   for k in 'テキスト フォント サイズ 文字色 影・縁色 文字装飾 B I'.split():
    x,y=src[f'{i}.0'][k],out['Object.0'][k]
    assert (float(x)==float(y) if k=='サイズ' else x==y),(n,i,k,x,y)
 two+=1
print("separate inputs: One",one,"ExEdit2",two)
if '--final' in sys.argv:assert one==two==100

