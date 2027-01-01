using Xunit;
using AviUtl2FAT.Core;

public class Rc9Tests
{
    [Theory]
    [InlineData("1e999","2","0")]
    [InlineData("1","1e999","0")]
    [InlineData("1","2","1e999")]
    [InlineData("2","1","0")]
    public async Task InvalidSegment(string start,string end,string confidence)
    {
        var path=Path.GetTempFileName();
        try
        {
            await File.WriteAllTextAsync(path,$$"""{"segments":[{"start":{{start}},"end":{{end}},"text":"確認","confidence":{{confidence}}}]}""");
            var error=await Assert.ThrowsAsync<FatException>(()=>FatFiles.ReadAttTranscriptAsync(path,default));
            Assert.Equal("FAT_TRANSCRIPT_INVALID",error.Code);
        }
        finally { File.Delete(path); }
    }

    [Fact]
    public void InvalidDraft()
    {
        var d=FatDraft.Create(null,1,30,[]);
        Assert.Throws<FatException>(()=>(d with { FramesPerSecond=double.PositiveInfinity }).Validate());
        Assert.Throws<FatException>(()=>(d with { DurationSeconds=double.NaN }).Validate());
    }

    [Fact]
    public void DuplicateUndo()
    {
        var session=new EditSession([new("a",1,2,"a","a")],AviUtl2TextStyle.Default);
        for(int i=0;i<2;i++)
            session.Apply($$"""{"version":"alt.edit.v1","revision":{{i}},"commands":[{"op":"set","ids":["a"],"value":"編集{{i}}"}]}""");
        var m=new LocalMcp(session,[]);
        m.Handle("""{"jsonrpc":"2.0","id":1,"method":"initialize"}""");
        const string undo="""{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"undo_edit"}}""";
        m.Handle(undo);
        Assert.Contains("DUPLICATE_REQUEST",m.Handle(undo));
        Assert.Equal("編集0",session.Rows.Single().Text);
    }
}
