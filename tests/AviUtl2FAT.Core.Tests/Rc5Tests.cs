using Xunit;
using AviUtl2FAT.Core;
using System.Text;
using System.Text.Json;
public class Rc5Tests
{
    static FATCaption Row(int i)=>new(i.ToString(),i,i+0.5,"","日本語"){Typeface=new("ＭＳ ゴシック",Color:"ab01ef",Tracking:3)};
    [Fact] public async Task LargeCheckpoint(){
        var path=Path.Combine(Path.GetTempPath(),Guid.NewGuid()+".fatdraft");
        try{
            var rows=Enumerable.Range(0,10000).Select(Row).ToArray();
            await FatDraftStore.SaveAsync(path,FatDraft.Create(null,10000,30,rows),default);
            var result=await FatDraftStore.LoadAsync(path,default);
            Assert.True(rows.SequenceEqual(result.Captions));
            await Assert.ThrowsAnyAsync<OperationCanceledException>(()=>FatFiles.WriteUtf8AtomicAsync(path,"bad",new CancellationToken(true)));
            Assert.True(rows.SequenceEqual((await FatDraftStore.LoadAsync(path,default)).Captions));
        }finally{File.Delete(path);}
    }
    [Fact] public void Changes(){
        var old=Typography.Fonts;
        Typography.Fonts=()=>["ＭＳ ゴシック"];
        try{
            var s=new EditSession([Row(0),Row(1)],AviUtl2TextStyle.Default);
            string Plan(int i,int size)=>JsonSerializer.Serialize(new {version="alt.edit.v1",revision=i,commands=new[]{new {op="typeface",ids=new[]{"0","1"},patch=new {Size=size}}}});
            for(int i=0;i<1000;i++){
                var plan=Plan(i,i%2+20);
                s.Preview(plan);s.Apply(plan);
                Assert.All(s.Rows,r=>Assert.Equal(i%2+20,r.Typeface!.Size));
            }
            Assert.Throws<InvalidDataException>(()=>s.Apply(Plan(1000,300)));
            Assert.Equal(1000,s.Revision);s.History(false);
            Assert.All(s.Rows,r=>Assert.Equal(20,r.Typeface!.Size));
        }finally{Typography.Fonts=old;}
    }
    [Fact] public void EncodingAndAtomicFailure(){
        var path=Path.Combine(Path.GetTempPath(),Guid.NewGuid()+".exo");
        try{
            var one=new OneAdapter(new(1920,1080,30,1,1,48,80));
            one.Export(path,[Row(0)]);
            var bytes=File.ReadAllBytes(path);
            Assert.Contains("font=ＭＳ ゴシック",Encoding.GetEncoding(932).GetString(bytes));
            Assert.ThrowsAny<Exception>(()=>one.Export(path,[Row(0) with{Typeface=new("🍀")}]));
            Assert.Equal(bytes,File.ReadAllBytes(path));
            var text=AviUtl2ObjectTemplate.CreateStandard().RenderCaption(Row(0) with{Typeface=new("書体Ω",Tracking:3)},30,AviUtl2TextStyle.Default);
            Assert.Contains("フォント=書体Ω",text);Assert.Contains("字間=3",text);
            Assert.Throws<InvalidDataException>(()=>new Typography("X\nB=1").Check());
        }finally{File.Delete(path);}
    }
}
