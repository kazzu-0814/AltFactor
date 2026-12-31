using Xunit;
using AviUtl2FAT.Core;
using System.Text.Json;
public class Rc6Tests
{
    [Fact] public void DuplicateStyle()
    {
        using var d=JsonDocument.Parse("""{"Size":12,"Size":64}""");
        Assert.Throws<InvalidDataException>(()=>new Typography().Patch(d.RootElement));
    }
    [Fact] public void NonObjectStyle()
    {
        using var d=JsonDocument.Parse("null");
        Assert.Throws<InvalidDataException>(()=>new Typography().Patch(d.RootElement));
    }
    [Fact] public async Task DuplicateText()
    {
        var file=Path.GetTempFileName();
        try{
            await File.WriteAllTextAsync(file,"[Object]\nframe=10\n[Object.0]\neffect.name=テキスト\nテキスト=A\nテキスト=B");
            await Assert.ThrowsAsync<FatException>(()=>AviUtl2ObjectTemplateParser.LoadAsync(file,default));
        }finally{File.Delete(file);}
    }
    [Fact] public void NullText()
    {
        Assert.Throws<FatException>(()=>AviUtl2ObjectTemplate.CreateStandard().RenderText("A\0B"));
    }
    [Fact] public async Task RoundTrips()
    {
        var file=Path.GetTempFileName();
        var copy=Path.GetTempFileName();
        var rnd=new Random(206);
        try{
            for(int i=0;i<100;i++){
                var text=$"日本語 English 繁體中文 한국어 🌿 ={i}";
                var row=new FATCaption($"{i}",i,i+1,"",text){Typeface=new("ＭＳ ゴシック",rnd.Next(1,257))};
                var rendered=AviUtl2ObjectTemplate.CreateStandard().RenderCaption(row,30,AviUtl2TextStyle.Default);
                await File.WriteAllTextAsync(file,rendered);
                var template=await AviUtl2ObjectTemplateParser.LoadAsync(file,default);
                await AviUtl2ObjectTemplateParser.RoundTripAsync(template,copy,default);
                Assert.Equal(rendered,await File.ReadAllTextAsync(copy));
                Assert.Contains("テキスト="+text,rendered);
                var one=new OneAdapter(new(1920,1080,30,1,1,48,80));
                one.Export(file,[row with{Text=text+"\n行"}]);
                var lines=File.ReadAllLines(file,System.Text.Encoding.GetEncoding(932));
                Assert.Contains($"start={30*i+1}",lines);
                Assert.Contains($"end={30*(i+1)}",lines);
                var bytes=Convert.FromHexString(lines.Single(l=>l.StartsWith("text="))[5..]);
                Assert.Equal(text+"\r\n行",System.Text.Encoding.Unicode.GetString(bytes).TrimEnd('\0'));
            }
        }finally{File.Delete(file);File.Delete(copy);}
    }
    [Fact] public async Task InvalidInputs()
    {
        var rng=new Random(206);
        var file=Path.GetTempFileName();
        try{
            for(int i=0;i<128;i++){
                int size=rng.Next(1,257);
                using var doc=JsonDocument.Parse($"{{\"Size\":{size},\"Size\":{size+1}}}");
                Assert.Throws<InvalidDataException>(()=>new Typography().Patch(doc.RootElement));
                var data=new byte[rng.Next(1,512)];
                rng.NextBytes(data);
                data[rng.Next(data.Length)]=0;
                await File.WriteAllBytesAsync(file,data);
                await Assert.ThrowsAsync<FatException>(()=>AviUtl2ObjectTemplateParser.LoadAsync(file,default));
                var row=new FATCaption("x",0,1,"",new string('文',1024+rng.Next(512)));
                Assert.Throws<InvalidDataException>(()=>new OneAdapter(new(1920,1080,30,1,1,48,80)).Export(file,[row]));
                Assert.Equal(data,await File.ReadAllBytesAsync(file));
            }
        }finally{File.Delete(file);}
    }
}
