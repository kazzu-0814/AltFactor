using AviUtl2FAT.Core;
var session=new EditSession([new("a",0,1,"","青い空"),new("b",3,5,"","海と山")],AviUtl2TextStyle.Default);
var server=new LocalMcp(session,["a"]);
using var stop=new CancellationTokenSource(TimeSpan.FromMinutes(4));
try { await server.Serve(Environment.GetEnvironmentVariable("RC_KEY")!,Console.WriteLine,stop.Token); }
catch(OperationCanceledException){}
