using AviUtl2FAT.Core;
using Xunit;
using System.Text.Json;

public class SessionStressTests
{
    [Fact] public void BoundedHistory()
    {
        var session=new EditSession([new("a",0,1,"raw","start")],AviUtl2TextStyle.Default);
        var samples=new List<long>();
        for(int i=0;i<10000;i++)
        {
            session.Apply(JsonSerializer.Serialize(new {version="alt.edit.v1",revision=i,
                commands=new[]{new {op="set",ids=new[]{"a"},value="字幕"+i}}}));
            if((i+1)%2000==0) samples.Add(GC.GetTotalMemory(true));
        }
        Assert.Equal(32,session.UndoCount);
        for(int i=0;i<32;i++) session.History(false);
        Assert.Equal("字幕9967",session.Rows.Single().Text);
        Assert.Throws<InvalidDataException>(()=>session.History(false));
        session.History(true);
        Assert.Equal("字幕9968",session.Rows.Single().Text);
        if(Environment.GetEnvironmentVariable("AF_MEMORY_LOG") is string path)
            File.WriteAllText(path,JsonSerializer.Serialize(samples));
    }
}
