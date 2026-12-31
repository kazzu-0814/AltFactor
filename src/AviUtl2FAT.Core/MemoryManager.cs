using System.Text.Json;

namespace AviUtl2FAT.Core;

public static class MemoryManager
{
    public static async Task<IReadOnlyList<TranscriptSegment>> ReadAsync(string path,CancellationToken token)
    {
        await using var file=File.OpenRead(path);
        List<TranscriptSegment> rows=[];
        await foreach(var row in JsonSerializer.DeserializeAsyncEnumerable<JsonElement>(file,cancellationToken:token))
        {
            if((rows.Count & 255)==0)
            {
                var memory=GC.GetGCMemoryInfo();
                if(memory.HighMemoryLoadThresholdBytes>0 && memory.MemoryLoadBytes>=memory.HighMemoryLoadThresholdBytes)
                    throw new IOException("メモリ不足のため字幕の読み込みを中断しました");
            }
            var text=row.GetProperty("text").GetString();
            var start=row.GetProperty("start").GetDouble();
            var end=row.GetProperty("end").GetDouble();
            if(string.IsNullOrWhiteSpace(text)||start<0||end<=start||!double.IsFinite(end))
                throw new InvalidDataException("認識結果の本文または時刻が不正です");
            rows.Add(new((rows.Count+1).ToString(),start,end,text,text));
        }
        return rows;
    }
}
