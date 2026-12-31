from pathlib import Path
import wave,re,json,csv
P=Path('evidence')
def distance(a,b):
 # Myers bit-vector Levenshtein distance
 masks={}
 for i,c in enumerate(a):masks[c]=masks.get(c,0)|(1<<i)
 v=-1;w=0;score=len(a);top=1<<(score-1)
 for c in b:
  x=masks.get(c,0)|w
  y=(((v&x)+v)^v)|x
  ph=w|~(y|v);mh=v&y
  score+=bool(ph&top)-bool(mh&top)
  ph=(ph<<1)|1
  v=(mh<<1)|~(y|ph)
  w=ph&y
 return score
assert distance("kitten","sitting")==3
with (P/'accuracy.csv').open('w',newline='') as f:
 out=csv.writer(f);out.writerow(['seconds','lang','cycles','refUnits','errors','errorPercent','rtf','peakWS','peakPrivate','lastEnd','rows'])
 for line in (P/'speech.log').read_text().splitlines():
  n,l,status,t,ws,pb=line.split()
  if status!='0':continue
  with wave.open(str(P/(l+'.wav'))) as a:period=a.getnframes()/a.getframerate()
  cycles=int(int(n)/period)
  rows=json.loads((P/(n+'.flac.json')).read_text())
  def units(x):return re.findall('[a-z]+',x.lower()) if l=='en' else re.sub(r'[。、\s]','',x)
  ref=units((P/(l+'.txt')).read_text(encoding='utf8'))*cycles
  hyp=units(' '.join(r['text'] for r in rows if r['start']<cycles*period))
  d=distance(ref,hyp)
  out.writerow([n,l,cycles,len(ref),d,round(d*100/len(ref),3),('' if n=='3600' else round(float(t)/int(n),4)),ws,pb,rows[-1]['end'],len(rows)])

