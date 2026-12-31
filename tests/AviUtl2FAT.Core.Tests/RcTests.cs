using Xunit;
using AviUtl2FAT.Core;
public class RcTests {
    LocalMcp Server() {
        var m=new LocalMcp(new EditSession([new("a",0,1,"","前半"),new("b",1,2,"","後半")],AviUtl2TextStyle.Default),[]);
        m.Handle("""{"jsonrpc":"2.0","id":1,"method":"initialize"}""");
        return m;
    }
    string Page(int limit)=>Server().Handle($$$$"""{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_subtitles","arguments":{"limit":{{{{limit}}}}}}}""")!;
    [Fact] public void Partial(){Assert.Contains("前半",Page(1));Assert.DoesNotContain("後半",Page(1));}
    [Theory][InlineData(0)][InlineData(33)] public void Bounds(int count)=>Assert.Contains("LIMIT",Page(count));
    [Fact] public void Id()=>Assert.Contains("Invalid id",Server().Handle("""{"jsonrpc":"2.0","id":{},"method":"ping"}"""));
}

public class RcFrameTests {
    [Theory][InlineData(30)][InlineData(60)]
    public void Duration(int fps) {
        var e=new AviUtl2MultiObjectExporter(AviUtl2ObjectTemplate.CreateStandard());
        var p=e.Plan([new("a",1,2,"","字幕"),new("b",4,5,"","次")],fps,new(ExclusiveEndTime:true));
        Assert.Equal((fps,2*fps-1,4*fps,5*fps-1),(p[0].StartFrame,p[0].EndFrame,p[1].StartFrame,p[1].EndFrame));
    }
}
