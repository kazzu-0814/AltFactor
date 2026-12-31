using AviUtl2FAT.Core;
using Xunit;
using System.Text.Json;

public class Rc2TimingTests
{
    [Theory]
    [InlineData(60, 1, true, true)]
    [InlineData(60, 0, true, false)]
    [InlineData(60, 1, false, false)]
    [InlineData(29.97002997002997, 1, true, true)]
    public async Task LeadingGap(double fps, double start, bool preserve, bool expectMarker)
    {
        var dir = Directory.CreateTempSubdirectory("RC2-");
        try
        {
            var path = Path.Combine(dir.FullName, "確認.object");
            var exporter = new AviUtl2MultiObjectExporter(AviUtl2ObjectTemplate.CreateStandard());
            var result = await exporter.ExportAsync(path, [new("a",start,start+1,"","確認")], fps,
                new AviUtl2MultiObjectExportOptions(StartLayer:3,ExclusiveEndTime:true,PreserveLeadingGap:preserve), CancellationToken.None);
            Assert.Equal(1,result.Exported);
            var text = await File.ReadAllTextAsync(path);
            Assert.Equal(expectMarker,text.Contains("透明度=100.00"));
            if(expectMarker) Assert.Contains("[0]\r\nlayer=3\r\nframe=0,0",text);
            var index=expectMarker?1:0;
            Assert.Contains($"[{index}]\r\nlayer=3\r\nframe={(int)Math.Round(start*fps)},{(int)Math.Round((start+1)*fps)-1}",text);
            using var manifest=JsonDocument.Parse(await File.ReadAllTextAsync(Path.Combine(dir.FullName,"fat-object-export.json")));
            Assert.Equal(index,manifest.RootElement.GetProperty("captions")[0].GetProperty("object_index").GetInt32());
        }
        finally { dir.Delete(true); }
    }
    [Fact] public void InvalidRate() => Assert.Throws<FatException>(() =>
        new AviUtl2MultiObjectExporter(AviUtl2ObjectTemplate.CreateStandard()).Plan([],double.NaN));
}

