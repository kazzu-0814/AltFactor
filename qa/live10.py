import os,subprocess as sp, pathlib,json,uuid,shutil,threading,queue,time
P=pathlib.Path
root=P('qa/client'+uuid.uuid4().hex[:6]).resolve()
root.mkdir(exist_ok=True)
worker=P('work/offline10 日本語/Plugin/AviUtl2-AltFactor/FAT/AviUtl2FAT.Worker.exe').resolve()
server=P('bridge/bin/Release/net10.0-windows/bridge.exe').resolve()
for name in ['codex','claude']:
 key=uuid.uuid4().hex
 env=dict(os.environ,RC_KEY=key,DOTNET_ROOT=str(P('../SDK10').resolve()),CODEX_HOME=str(root/'codex'),CLAUDE_CONFIG_DIR=str(root/'claude'))
 for path in ['codex','claude']:(root/path).mkdir(exist_ok=True)
 proc=sp.Popen([server],env=env,stdout=open(root/(name+'.log'),'w'),cwd=root)
 p=None
 try:
  time.sleep(1)
  cli=shutil.which(name+'.cmd')
  if name=='claude':
   def invoke(*args):
    return sp.run([cli,'mcp',*args],env=env,cwd=root,timeout=40,stdout=sp.PIPE,stderr=sp.STDOUT).stdout.decode('utf8','replace')
   out=invoke('add','altfactor_rc','--',str(worker),'--mcp',key)
   print('added', 'altfactor_rc' in out)
   out=invoke('list')
   print('claude',[(s.split(':')[0],'Connected' in s) for s in out.splitlines() if 'altfactor_rc' in s])
  else:
   (root/'codex/config.toml').write_text('[mcp_servers.altfactor_rc]\ncommand = '+json.dumps(worker.as_posix(),ensure_ascii=False)+'\nargs = ["--mcp","'+key+'"]\n',encoding='utf8')
   p=sp.Popen([cli,'app-server'],cwd=root,env=env,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.DEVNULL,text=True,encoding='utf8')
   q=queue.Queue()
   threading.Thread(target=lambda:[q.put(line) for line in p.stdout],daemon=True).start()
   def send(method,params,i):
    p.stdin.write(json.dumps(dict(jsonrpc='2.0',method=method,params=params,**({'id':i} if i else {})))+'\n');p.stdin.flush()
    while i:
     r=json.loads(q.get(timeout=30))
     if 'mcp' in r.get('method','').lower():print(r['method'],'status')
     if r.get('id')==i:return r
   send('initialize',dict(clientInfo=dict(name="rc9",version="1",title="local QA")),1)
   send('initialized',{},0)
   res=send('thread/start',{'ephemeral':True,'cwd':str(root)},3)
   print('start',res.get('error',{}).get('code'),list(res.get('result',{})))
   time.sleep(5)
   tid=res['result']['thread']['id']
   reply=send('mcpServer/tool/call',dict(threadId=tid,server='altfactor_rc',tool='get_subtitles',arguments={}),4)
   print('codex both captions',all(t in str(reply) for t in ['青い空','海と山']),reply.get('error',{}).get('code'))
   r=send('mcpServerStatus/list',{'threadId':res.get('result',{}).get('thread',{}).get('id')},2)
   print([list(x.keys()) for x in r.get('result',{}).get('data',[])][:1]); print('codex',[(s['name'],sorted(s['tools'])) for s in r.get('result',{}).get('data',[]) if s['name']=='altfactor_rc'],r.get('error',{}).get('code'))
 finally:
  if p:
   p.stdin.close()
   try:p.wait(8)
   except sp.TimeoutExpired:p.terminate()
  proc.terminate();proc.wait(5)





