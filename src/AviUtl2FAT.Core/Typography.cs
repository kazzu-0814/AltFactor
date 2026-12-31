using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
namespace AviUtl2FAT.Core;

public sealed record Typography(string Font="Meiryo",int Size=48,string Color="ffffff",bool Bold=false,bool Italic=false,
 string Edge="101010",int Width=2,string Shadow="000000",int Dx=3,int Dy=3,int Tracking=0,int Leading=0,int Align=1,int X=0,int Y=0)
{
    public const string Warning="影・縁の太さ・揃えはプレビュー専用です。出力時はテンプレートの装飾と揃えを使用します。EXOでは字間・行間も固定です。";
    public static Func<string[]> Fonts {get;set;}=()=>[];
    public void Installed()
    {
        if(!Fonts().Contains(Font,StringComparer.OrdinalIgnoreCase))throw new InvalidDataException("未導入のフォントです。候補から代替を選択してください。");
    }
    public Typography Check()
    {
        if(string.IsNullOrWhiteSpace(Font)||Font.Length>64||Font.Any(c=>char.IsControl(c)||"=#,[]".Contains(c))||
           new[]{Color,Edge,Shadow}.Any(c=>c==null||c.Length!=6||!c.All(Uri.IsHexDigit))||
           Size is <1 or >256||Width is <0 or >20||Dx is <-50 or >50||Dy is <-50 or >50||
           Tracking is <-20 or >100||Leading is <-20 or >100||Align is <0 or >2||
           X is <-32768 or >32768||Y is <-32768 or >32768)throw new InvalidDataException("書式の色・フォント名・数値範囲を確認してください。");
        return this;
    }
    public Typography Patch(JsonElement patch)
    {
        if (patch.ValueKind != JsonValueKind.Object) throw new InvalidDataException("INVALID_SCHEMA");
        EditSession.CheckKeys(patch);
        var obj=JsonSerializer.SerializeToNode(this)!.AsObject();
        foreach(var field in patch.EnumerateObject()){
            if(!obj.ContainsKey(field.Name))throw new InvalidDataException("INVALID_FIELD");
            obj[field.Name]=JsonNode.Parse(field.Value.GetRawText());
        }
        return obj.Deserialize<Typography>()!.Check();
    }
    static string FileName(string name)
    {
        if(!Regex.IsMatch(name,@"\A[a-zA-Z0-9_-]{1,32}\z"))throw new InvalidDataException("名前は英数字・ハイフン・下線で32文字以内です。");
        return Path.Combine(ApplicationDataPaths.Current.Directory("typefaces"),"style-"+name+".json");
    }
    public Task Save(string name)=>FatFiles.WriteUtf8AtomicAsync(FileName(name),JsonSerializer.Serialize(Check()),CancellationToken.None);
    public static Typography Read(string name)
    {
        using var stream=File.OpenRead(FileName(name));
        if(stream.Length>8192)throw new InvalidDataException("プリセットが大きすぎます");
        using var document = JsonDocument.Parse(stream);
        EditSession.CheckKeys(document.RootElement);
        return document.RootElement.Deserialize<Typography>(new JsonSerializerOptions{UnmappedMemberHandling=System.Text.Json.Serialization.JsonUnmappedMemberHandling.Disallow})?.Check()??throw new InvalidDataException("空の書式");
    }
    public static void Log(Type error)
    {
        try{
            var dir=ApplicationDataPaths.Current.Directory("diagnostics");
            Directory.CreateDirectory(dir);
            File.AppendAllText(Path.Combine(dir,"rc7.log"),$"{DateTime.UtcNow:O} {error.Name}\n");
        }catch(Exception e)when(e is IOException or UnauthorizedAccessException){System.Diagnostics.Trace.WriteLine("Crash log unavailable");}
    }
}


