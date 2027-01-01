from pathlib import Path
import os,sys,json,uuid,subprocess as sp,shutil,time
for tag in ['9','10']:
 root=Path('qa/relay'+tag)
 source=Path('../RC9-preserved' if tag=='9' else '.')
 root.mkdir(exist_ok=True)
 for part,src in [('bridge','bridge/bin/Release/net10.0-windows'),('worker','work/payload/FAT')]:
  for f in (source/src).iterdir():
   if f.is_file() and f.suffix in ('.exe','.dll','.json'):
    (root/part).mkdir(exist_ok=True)
    shutil.copyfile(f,root/part/f.name)
 key=uuid.uuid4().hex
 env=dict(os.environ,RC_KEY=key,DOTNET_ROOT=str(Path('../SDK10').resolve()))
 server=sp.Popen([root/'bridge/bridge.exe'],env=env,stdout=(root/'server.log').open('w'))
 try:
  time.sleep(.6)
  plan=dict(version='alt.edit.v1',revision=0,commands=[dict(op='set',ids=['a'],value='更新済')])
  def req(i,tool=None,args={}):
   a=dict(jsonrpc='2.0',id=i,method='initialize' if not tool else 'tools/call')
   if tool:a['params']=dict(name=tool,arguments=args)
   return json.dumps(a,ensure_ascii=False,separators=(',',':'))
  for phase,commands in enumerate([[req(1),req(2,'get_subtitles'),req(3,'preview_edit_plan',plan),req(4,'apply_edit_plan',plan),req(4,'apply_edit_plan',plan),req(5,'get_subtitles'),'{'],[req(1),req(2,'get_subtitles'),req(3,'undo_edit'),req(3,'undo_edit'),req(4,'get_subtitles')]]):
   data=('\n'.join(commands)+'\n').encode()
   res=sp.run([root/'worker/AviUtl2FAT.Worker.exe','--mcp',key],input=data,stdout=sp.PIPE,stderr=sp.PIPE,env=env,timeout=18,check=True)
   lines=[json.loads(x) for x in res.stdout.splitlines()]
   print(tag,phase,len(commands),len(lines),len(data),len(res.stdout),len(res.stderr),flush=True)
   assert len(lines)==len(commands)
   def value(i):return lines[i]['result']['content'][0]['text']
   if not phase:
    assert '更新済' in value(5) and lines[4]['result']['isError'] and lines[-1]['error']['code']==-32700,lines
   else:
    assert '更新済' in value(1) and 'DUPLICATE_REQUEST' in value(3) and '青い空' in value(4)
   time.sleep(.3)
 finally:server.terminate();server.wait(5)
