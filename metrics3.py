import json,csv,wave,re,sys
from pathlib import Path
exec(Path('compare4.py').read_text().split("R=Path(")[0])
R=Path(sys.argv[1])
with wave.open(str(R/'ja.wav')) as w:period=w.getnframes()/w.getframerate()
def clean(s):return re.sub(r'[。、\s]','',s)
with open('evidence/results.csv','w',newline='') as f:
 writer=csv.writer(f)
 writer.writerow(['device','seconds','count','errorPct','gapsOver6','overlap','exactDuplicates','lastEnd','maxGap'])
 for dev in ['cpu','gpu']:
  for n in (600,1800,3600,7200):
   path=P/(f'{n}.flac.json' if dev=='cpu' else f'gpu-{n}.json')
   if not path.exists():continue
   try:rows=json.loads(path.read_text('utf8'))
   except json.JSONDecodeError:continue
   if dev=='gpu':
    sys.path.insert(0,'runtime/python')
    from att_engine.speech_pipeline import TranscriptPostProcessor
    rows=TranscriptPostProcessor().process(rows,n,'ja')
   cycles=int(n/period)
   ref=clean((R/'ja.txt').read_text('utf8'))*cycles
   hyp=clean(''.join(x['text'] for x in rows if x['start']<cycles*period))
   gaps=[b['start']-a['end'] for a,b in zip(rows,rows[1:])]
   dups=len(rows)-len({(x['start'],x['end'],x['text']) for x in rows})
   writer.writerow([dev,n,len(rows),round(100*distance(ref,hyp)/len(ref),3),sum(x>6 for x in gaps),sum(x< -0.001 for x in gaps),dups,rows[-1]['end'],round(max(gaps),3)])

