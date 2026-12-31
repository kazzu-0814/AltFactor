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

R=Path('../RC206-RC1/evidence')
with (P/'accuracy-final.csv').open('w',newline='') as f:
 out=csv.writer(f);out.writerow(['sec','version','lines','maxGap','gapsOver6','errorPct','lastEnd'])
 for n in [30,60,600,1800,3600,7200]:
  lang='en' if n==60 else 'ja'
  with wave.open(str(R/(lang+'.wav'))) as a:period=a.getnframes()/a.getframerate()
  cycles=int(n/period)
  def units(x):return re.findall('[a-z]+',x.lower()) if lang=='en' else re.sub(r'[。、\s]','',x)
  ref=units((R/(lang+'.txt')).read_text(encoding='utf8'))*cycles
  for v,file in [('RC1',R/f'{n}.flac.json'),('RC1-retry',R/f'{n}.retry.json'),('RC2',P/'v4'/f'{n}.json')]:
   if not file.exists():continue
   rows=json.loads(file.read_text(encoding='utf8'))
   gaps=[b['start']-a['end'] for a,b in zip(rows,rows[1:])]
   hyp=units(' '.join(r['text'] for r in rows if r['start']<cycles*period))
   out.writerow([n,v,len(rows),round(max(gaps,default=0),3),sum(x>6 for x in gaps),round(100*distance(ref,hyp)/len(ref),3),rows[-1]['end']])

