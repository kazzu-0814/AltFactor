using AviUtl2FAT.Core;
using Xunit;

public class Rc8PlacementTests
{
    [Theory]
    [InlineData("\r\n")]
    [InlineData("\n")]
    public async Task UnterminatedTemplateDoesNotMergeNextObject(string newline)
    {
        var dir = Directory.CreateTempSubdirectory("AltFactor8-");
        try
        {
            var template = AviUtl2ObjectTemplate.CreateStandard();
            template = template with { RawText = template.RawText.TrimEnd().ReplaceLineEndings(newline) };
            var path = Path.Combine(dir.FullName,"字幕.object");
            await new AviUtl2MultiObjectExporter(template).ExportAsync(path,
                [new("a",0,1,"","前"),new("b",1,2,"","後")],30,
                new AviUtl2MultiObjectExportOptions(StartLayer:2,ExclusiveEndTime:true), CancellationToken.None);
            Assert.Contains("合成モード=通常"+newline+"[1]"+newline+"layer=2"+newline+"frame=30,59",await File.ReadAllTextAsync(path));
        }
        finally { dir.Delete(true); }
    }
}
