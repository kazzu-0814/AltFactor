from pathlib import Path
import configparser
def read(p):
 c=configparser.ConfigParser(interpolation=None)
 c.read_string(p.read_text('cp932'))
 assert [s for s in c.sections() if s.isdigit()]==['0','1']
 rows=[]
 for i in ['0','1']:
  d=c[i+'.0']
  row=[c[i][k] for k in ('start','end','layer')]+[d[k] for k in ('font','サイズ','color','color2','B','I','type')]+[bytes.fromhex(d['text']).decode('utf-16le').rstrip('\0')]
  rows.append(row)
 return rows
if __name__=='__main__':
 root=Path('work/host tests')
 x=read(root/'input.exo')
 print(x)
 assert x==read(root/'first.exo')==read(root/'second.exo')
 print('MATCH')
