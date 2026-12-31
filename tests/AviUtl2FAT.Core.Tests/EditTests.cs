using Xunit;
using AviUtl2FAT.Core;

public class EditTests
{
    static EditSession Open(bool beta=false) => new([new("a",1,2,"abc","abc")],AviUtl2TextStyle.Default,beta);
    const string Plan = """{"version":"alt.edit.v1","revision":0,"commands":[{"op":"replace","ids":["a"],"find":"ab","value":"xy"},{"op":"shift","ids":["a"],"seconds":1}]}""";
    [Fact] public void Transaction()
    {
        var s=Open();
        Assert.Contains("xyc",s.Preview(Plan));
        Assert.Equal(0,s.Revision);
        s.Apply(Plan);
        Assert.Throws<InvalidDataException>(()=>s.Apply(Plan));
        Assert.Equal(2,s.Rows.Single().StartTime);
        s.History(false);
        Assert.Equal("abc",s.Rows.Single().Text);
        s.History(true);
        Assert.Equal("xyc",s.Rows.Single().Text);
    }
    [Theory]
    [InlineData("1}]", "-3}]")]
    [InlineData("shift","shell")]
    [InlineData("v1","v2")]
    [InlineData("1}]","1,\"extra\":1}]")]
    [InlineData("1}]","1,\"seconds\":2}]")]
    [InlineData("shift\",\"ids\":[\"a","shift\",\"ids\":[\"b")]
    public void Reject(string from,string to)
    {
        var s=Open();
        Assert.ThrowsAny<Exception>(()=>s.Apply(Plan.Replace(from,to)));
        Assert.Equal("abc",s.Rows.Single().Text);
        Assert.Equal(0,s.Revision);
    }
}
