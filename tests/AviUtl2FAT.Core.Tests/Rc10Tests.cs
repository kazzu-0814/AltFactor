using Xunit;
using AviUtl2FAT.Core;
using System.IO.Pipes;
using System.Text;
public class Rc10Tests
{
    private static LocalMcp Create() => new(new EditSession([new("a",0,1,"","確認")],AviUtl2TextStyle.Default),[]);
    [Fact]
    public void DuplicatePropertyCannotInitialize()
    {
        var m=Create();
        Assert.Contains("-32602",m.Handle("""{"jsonrpc":"2.0","id":1,"id":2,"method":"initialize"}"""));
    }

    [Fact]
    public async Task RejectMalformedUtf8AndReconnect()
    {
        var key=Guid.NewGuid().ToString("N");
        using var stop=new CancellationTokenSource(TimeSpan.FromSeconds(12));
        var rejected=new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        var server=Create().Serve(key,s=>{if(s=="受信文字コード不正")rejected.TrySetResult();},stop.Token);
        try
        {
            using(var client=new NamedPipeClientStream(".","AltFactor-"+key,PipeDirection.InOut,PipeOptions.Asynchronous)){
                await client.ConnectAsync(stop.Token);
                await client.WriteAsync(new byte[]{255,10},stop.Token);
                await rejected.Task.WaitAsync(stop.Token);
            }
            using var next=new NamedPipeClientStream(".","AltFactor-"+key,PipeDirection.InOut,PipeOptions.Asynchronous);
            await next.ConnectAsync(stop.Token);
            await next.WriteAsync(Encoding.UTF8.GetBytes("""{"jsonrpc":"2.0","id":1,"method":"initialize"}"""+"\n"),stop.Token);
            using var reader=new StreamReader(next);
            Assert.Contains("protocolVersion",await reader.ReadLineAsync(stop.Token));
        }
        finally { stop.Cancel();try {await server;}catch(OperationCanceledException){} }
    }

    [Fact]
    public async Task InterruptedObjectSaveKeepsPriorFile()
    {
        var dir=Directory.CreateTempSubdirectory();
        try
        {
            var path=Path.Combine(dir.FullName,"字幕 試験.object");
            await File.WriteAllTextAsync(path,"元");
            var exporter=new AviUtl2MultiObjectExporter(AviUtl2ObjectTemplate.CreateStandard());
            await Assert.ThrowsAnyAsync<OperationCanceledException>(()=>exporter.ExportAsync(path,[new("a",0,1,"","字")],30,new AviUtl2MultiObjectExportOptions(),new CancellationToken(true)));
            Assert.Equal("元",await File.ReadAllTextAsync(path));
            Assert.Single(dir.GetFiles());
        }
        finally {dir.Delete(true);}
    }
}
