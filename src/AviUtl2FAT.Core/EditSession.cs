using Json.Schema;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Globalization;

namespace AviUtl2FAT.Core;

public sealed class EditSession
{
    public static readonly string SchemaText = ReadSchema();
    private static readonly JsonSchema Schema = JsonSchema.FromText(SchemaText);
    private static string ReadSchema()
    {
        using var reader = new StreamReader(typeof(EditSession).Assembly.GetManifestResourceStream("AviUtl2FAT.Core.edit.schema.json")!);
        return reader.ReadToEnd();
    }

    private sealed record Change(Dictionary<string,FATCaption> Rows, AviUtl2TextStyle Style);
    private readonly Dictionary<string,FATCaption> rows;
    private readonly List<Change> undo = [], redo = [];
    private (string Json, Change Change, string Diff)? cache;
    public int Revision { get; private set; }
    public AviUtl2TextStyle Style { get; private set; }
    public IEnumerable<FATCaption> Rows => rows.Values;
    public bool Effects { get; }
    public int UndoCount => undo.Count;
    public int RedoCount => redo.Count;

    public EditSession(IEnumerable<FATCaption> source, AviUtl2TextStyle style, bool effects = false)
    {
        rows = source.Select(r => r.Validate()).ToDictionary(r => r.Id);
        Style = style;
        Effects = effects;
    }

    public static object Context(FATCaption r) => new { id=r.Id, start=r.StartTime, end=r.EndTime, text=r.Text };
    private static void Require(bool ok, string code)
    {
        if (!ok) throw new InvalidDataException(code);
    }

    public static void CheckKeys(JsonElement e)
    {
        if (e.ValueKind == JsonValueKind.Array)
            foreach (var item in e.EnumerateArray()) CheckKeys(item);
        if (e.ValueKind != JsonValueKind.Object) return;
        var keys = new HashSet<string>();
        foreach (var p in e.EnumerateObject())
        {
            Require(keys.Add(p.Name), "DUPLICATE_KEY");
            CheckKeys(p.Value);
        }
    }

    public string Preview(string json)
    {
        if (cache is { } hit && hit.Json == json) return hit.Diff;
        Require(json.Length <= 65536, "PLAN_SIZE");
        using var doc = JsonDocument.Parse(json, new() { MaxDepth=8 });
        var plan = doc.RootElement;
        Require(plan.ValueKind == JsonValueKind.Object, "INVALID_SCHEMA"); CheckKeys(plan);
        Require(Schema.Evaluate(JsonObject.Create(plan)).IsValid, "INVALID_SCHEMA");
        Require(plan.GetProperty("revision").GetInt32() == Revision, "STALE_REVISION");
        var changes = new Dictionary<string,FATCaption>();
        var style = Style;
        int work = 0;
        foreach (var cmd in plan.GetProperty("commands").EnumerateArray())
        {
            var op = cmd.GetProperty("op").GetString();
            if (op == "style")
            {
                Require(Effects, "BETA_DISABLED");
                string Format(string field) => cmd.GetProperty(field).GetDecimal().ToString("0.###", CultureInfo.InvariantCulture);
                style = style with { X=Format("x"), Y=Format("y"), Scale=Format("scale"), Opacity=Format("transparency") };
                continue;
            }
            foreach (var key in cmd.GetProperty("ids").EnumerateArray())
            {
                var id = key.GetString()!;
                Require(++work <= 256 && rows.ContainsKey(id), "UNKNOWN_ID_OR_LIMIT");
                var r = changes.GetValueOrDefault(id) ?? rows[id];
                if(op=="typeface")
                {
                    var face=cmd.TryGetProperty("preset",out var preset)?Typography.Read(preset.GetString()!):
                        (r.Typeface??new Typography()).Patch(cmd.GetProperty("patch"));
                    face.Installed();
                    r=r with {Typeface=face};
                }
                else if (op == "shift")
                {
                    var delta = cmd.GetProperty("seconds").GetDouble();
                    r = r with { StartTime=Math.Round(r.StartTime+delta,6), EndTime=Math.Round(r.EndTime+delta,6) };
                }
                else
                {
                    var text = cmd.GetProperty("value").GetString()!;
                    if (op == "replace")
                    {
                        var find = cmd.GetProperty("find").GetString()!;
                        Require(r.Text.Length <= 4096, "SOURCE_SIZE");
                        int count = 0;
                        for (int i=0; (i=r.Text.IndexOf(find,i,StringComparison.Ordinal))>=0; i+=find.Length) count++;
                        Require(r.Text.Length + count*(text.Length-find.Length) <= 4096, "TEXT_SIZE");
                        text = r.Text.Replace(find,text,StringComparison.Ordinal);
                    }
                    Require(!string.IsNullOrWhiteSpace(text) && text.Length<=4096 && !text.Any(char.IsControl), "INVALID_TEXT");
                    r = r with { Text=text };
                }
                changes[id] = r.Validate();
            }
        }
        foreach (var id in changes.Keys.ToArray()) if (changes[id]==rows[id]) changes.Remove(id);
        Require(changes.Count>0 || Style!=style, "NO_CHANGE");
        var diff = JsonSerializer.Serialize(new {
            rows=changes.Select(pair => new { before=Context(rows[pair.Key]), after=Context(pair.Value) }),
            formats=changes.Where(x=>x.Value.Typeface!=rows[x.Key].Typeface).GroupBy(x=>new {before=rows[x.Key].Typeface,after=x.Value.Typeface}).Select(g=>new {change=g.Key,ids=g.Select(x=>x.Key)}),
            allCaptions=style==Style ? null : new { before=Style, after=style }
        }, new JsonSerializerOptions { Encoder=System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping, WriteIndented=true });
        Require(diff.Length<=262144,"DIFF_SIZE");
        cache=(json,new(changes,style),diff);
        return diff;
    }

    public void Apply(string json)
    {
        Preview(json);
        Commit(cache!.Value.Change,undo);
        redo.Clear();
    }
    public void History(bool forward)
    {
        var source = forward ? redo : undo;
        Require(source.Count>0,"EMPTY_HISTORY");
        Commit(source[^1],forward ? undo : redo);
        source.RemoveAt(source.Count-1);
    }
    private void Commit(Change next,List<Change> history)
    {
        var inverse = new Change(next.Rows.Keys.ToDictionary(k=>k,k=>rows[k]),Style);
        void Set(Change c)
        {
            foreach (var (id,row) in c.Rows) rows[id]=row;
            Style=c.Style;
        }
        try
        {
            Set(next);
            Require(next.Rows.All(p=>rows[p.Key]==p.Value) && Style==next.Style,"VERIFY_FAILED");
            history.Add(inverse);
            if (history.Count>32) history.RemoveAt(0);
            Revision++;
            cache=null;
        }
        catch { Set(inverse); throw; }
    }
}

