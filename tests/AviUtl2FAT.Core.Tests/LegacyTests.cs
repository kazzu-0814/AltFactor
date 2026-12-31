using System.Text;
using Xunit;
using AviUtl2FAT.Core;

public class LegacyTests
{
    [Theory]
    [InlineData(24000,1001)]
    [InlineData(24,1)]
    [InlineData(25,1)]
    [InlineData(30000,1001)]
    [InlineData(30,1)]
    [InlineData(60000,1001)]
    [InlineData(60,1)]
    public void Boundary(int rate,int scale)
    {
        var adapter=new OneAdapter(new(640,360,rate,scale,1,32,40));
        foreach(var t in new[]{30,60,600,1800,3600,7200})
            Assert.Equal((t*(long)rate*2+scale)/(2*scale),adapter.Frames(Row(t-1,t)).End);
    }
    [Fact]
    public void SafeFile()
    {
        var path=Path.Combine(Path.GetTempPath(),"日本 語"+Guid.NewGuid()+".exo");
        try {
            One.Export(path,[Row(1,2)]);
            var original=File.ReadAllBytes(path);
            Assert.Throws<InvalidDataException>(()=>One.Export(path,[Row(1,2,"<? ?>")]));
            Assert.Equal(original,File.ReadAllBytes(path));
        } finally { File.Delete(path); }
    }
    static readonly OneAdapter One=new(new(1920,1080,30000,1001,2,48,80));
    static FATCaption Row(double a,double b,string text="字幕🌸")=>new("a",a,b,"",text);

    [Fact]
    public void AbsoluteFramesAndSilence()
    {
        Assert.Equal((1,30),One.Frames(Row(0,1.001)));
        Assert.Equal((91,120),One.Frames(Row(3.003,4.004)));
        Assert.Equal((300001,300030),One.Frames(Row(10010,10011.001)));
    }

    [Fact]
    public void JapaneseRoundTripAndRollback()
    {
        var path=Path.GetTempFileName();
        try
        {
            One.Export(path,[Row(0,1),Row(3,4) with {Id="b"}]);
            var content=File.ReadAllText(path,Encoding.GetEncoding(932));
            Assert.Contains("テキスト",content);
            Assert.Contains("start=91\r\nend=120",content);
            var field=content.Split("text=")[1].Split('\r')[0];
            Assert.Equal(4096,field.Length);
            Assert.Equal("字幕🌸",Encoding.Unicode.GetString(Convert.FromHexString(field)).TrimEnd('\0'));
            Assert.Throws<InvalidDataException>(()=>One.Export(path,[Row(0,1,new string('あ',1024))]));
            Assert.Throws<InvalidDataException>(()=>One.Export(path,[Row(0,2),Row(1,3)]));
            Assert.Equal(content,File.ReadAllText(path,Encoding.GetEncoding(932)));
        }
        finally {File.Delete(path);}
    }
}

