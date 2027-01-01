using Xunit;
using AviUtl2FAT.Core;
public class Rc9Fixture
{
    [Fact]
    public async Task ExportPair()
    {
        var target=Environment.GetEnvironmentVariable("AF_QA_DIR");
        var dir=target ?? Directory.CreateTempSubdirectory("RC9-").FullName;
        try
        {
            int[] rates=[24,25,30,50,60];
            for(int i=1;i<=(target==null ? 5 : 100);i++)
            {
                int fps=rates[(i-1)%rates.Length];
                var face=new Typography("ＭＳ ゴシック",30+i%9,"ffcc55",i%2==0,i%3==0,"152233");
                FATCaption[] rows=[new("a",0,1,"",$"第{i}回の前半"){Typeface=face},new("b",2,3,"",$"後半の字幕{i}"){Typeface=face}];
                var one=Path.Combine(dir,$"{i}.exo");
                var two=Path.Combine(dir,$"{i}.object");
                new OneAdapter(new(640,360,30,1,2,32,20)).Export(one,rows);
                await new AviUtl2MultiObjectExporter(AviUtl2ObjectTemplate.CreateStandard()).ExportAsync(two,rows,fps,new AviUtl2MultiObjectExportOptions(StartLayer:2,ExclusiveEndTime:true),default);
                Assert.Contains($"frame={fps*2},{fps*3-1}",await File.ReadAllTextAsync(two));
                Assert.True(new FileInfo(one).Length>0);
            }
        }
        finally { if(target==null)Directory.Delete(dir,true); }
    }
}
