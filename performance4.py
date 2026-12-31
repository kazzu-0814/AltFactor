from pathlib import Path
import json,wave,re,csv
exec(Path("score.py").read_text(encoding="utf8").split("with (P/")[0])
with wave.open(str(P/'ja.wav')) as w:
 period=w.getnframes()/w.getframerate()
def normalize(text):
 return re.sub(r'[。、\s]','',text)
with open(P/'performance.csv','w',encoding='utf-8-sig',newline='') as out:
 writer=csv.writer(out)
 writer.writerow(['version','minutes','seconds','RTF','peakWS_MiB','peakPrivate_MiB','childWS_MiB','CPU_seconds','CER_percent','overlap','gapsOver6','last_end','rows'])
 for version,log,pattern in [('RC3 CPU','base','{}.flac.json'),('RC4 CPU','cpu4','cpu4-{}.json'),('RC4 auto','run4','rc4-{}.json')]:
  for line in (P/(log+'.log')).read_text().splitlines():
   v=line.split()
   if len(v)<6:continue
   if log=='base':
    n,_,code,t,ws,private=v
    memory=[ws,private,'','']
   else:
    n,code,t,ws,private,child,cpu=v
    memory=[round(float(i)/1048576,2) for i in (ws,private,child)]+[round(float(cpu),2)]
   if code!='0':continue
   rows=json.loads((P/pattern.format(n)).read_text('utf8'))
   cycles=int(float(n)/period)
   ref=normalize((P/'ja.txt').read_text('utf8'))*cycles
   hyp=normalize(''.join(i['text'] for i in rows if i['start']<cycles*period))
   gaps=[b['start']-a['end'] for a,b in zip(rows,rows[1:])]
   writer.writerow([version,int(n)//60,round(float(t),2),round(float(t)/float(n),5),*memory,round(distance(ref,hyp)*100/len(ref),3),sum(g<0 for g in gaps),sum(g>6 for g in gaps),rows[-1]['end'],len(rows)])
