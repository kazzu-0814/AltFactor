using Xunit;
using AviUtl2FAT.Core;
using System.Diagnostics;
using System.Text.Json;

public class McpTests
{
    const string Init="""{"jsonrpc":"2.0","method":"initialize","id":1}""";
    const string Args="""{"version":"alt.edit.v1","revision":0,"commands":[{"op":"set","ids":["a"],"value":"試験"}]}""";
    static string Call(string name,string args="{}") => $$"""{"jsonrpc":"2.0","method":"tools/call","id":2,"params":{"name":"{{name}}","arguments":{{args}} } }""";
    static EditSession Open()=>new([new("a",1,2,"secret","a")],AviUtl2TextStyle.Default);
    [Fact] public void Permissions()
    {
        var s=Open();
        var m=new LocalMcp(s,[]);
        Assert.Contains("Initialize",m.Handle(Call("get_project_info")));
        m.Handle(Init);
        Assert.DoesNotContain("secret",m.Handle(Call("get_subtitles")));
        Assert.Contains("PREVIEW_REQUIRED",m.Handle(Call("apply_edit_plan",Args)));
        m.Handle(Call("preview_edit_plan",Args));
        m.Handle(Call("apply_edit_plan",Args));
        Assert.Equal("試験",s.Rows.Single().Text);
        m.Handle(Call("undo_edit"));
        Assert.Equal("a",s.Rows.Single().Text);
        for(int i=0;i<128;i++) m.Handle(Call("get_project_info"));
        Assert.Contains("SESSION_LIMIT",m.Handle(Call("get_project_info")));
    }
    [Fact] public async Task Reconnect()
    {
        using var stop=new CancellationTokenSource(TimeSpan.FromSeconds(25));
        var key=Guid.NewGuid().ToString("N");
        var m=new LocalMcp(Open(),[]);
        var serve=m.Serve(key,_=>{},stop.Token);
        try
        {
            for(int i=0;i<2;i++)
            {
                var worker=Environment.GetEnvironmentVariable("AF_TEST_WORKER") ??
                    Path.GetFullPath("../../../../../src/AviUtl2FAT.Worker/bin/"+new DirectoryInfo(AppContext.BaseDirectory).Parent!.Name+"/net10.0-windows/AviUtl2FAT.Worker.exe",AppContext.BaseDirectory);
                using var p=Process.Start(new ProcessStartInfo(worker,"--mcp "+key){
                    UseShellExecute=false,RedirectStandardInput=true,RedirectStandardOutput=true,CreateNoWindow=true
                })!;
                foreach(var line in new[]{Init,"{\"jsonrpc\":\"2.0\",\"id\":3,\"method\":\"tools/list\"}",Call("get_project_info")})
                {
                    await p.StandardInput.WriteLineAsync(line);
                    var reply=await p.StandardOutput.ReadLineAsync(stop.Token);
                    Assert.Contains("result",reply);
                }
                p.StandardInput.Close();
                await p.WaitForExitAsync(stop.Token);
                Assert.Equal(0,p.ExitCode);
            }
        }
        finally { stop.Cancel(); await Assert.ThrowsAnyAsync<OperationCanceledException>(()=>serve); }
    }
}

