using System.Text;

namespace AviUtl2FAT.Core;

public record ExoSettings(int Width, int Height, int Rate, int Scale, int Layer, int Size, int Bottom);

public sealed class OneAdapter(ExoSettings settings)
{
    public (int Start,int End) Frames(FATCaption caption)
    {
        caption.Validate();
        int Frame(double seconds) => checked((int)Math.Round((decimal)seconds * settings.Rate / settings.Scale, MidpointRounding.AwayFromZero));
        var start = checked(Frame(caption.StartTime)+1);
        var end = Frame(caption.EndTime);
        if (end < start) throw new InvalidDataException($"{caption.Id}: 表示時間が1フレーム未満です");
        return (start,end);
    }

    public int Export(string path, IReadOnlyList<FATCaption> captions)
    {
        var s = settings;
        if (s.Width is <1 or >32768 || s.Height is <1 or >32768 || s.Rate<1 || s.Scale<1 ||
            s.Rate/(double)s.Scale>1000 || s.Layer is <1 or >100 || s.Size is <1 or >256 ||
            s.Bottom<0 || (long)s.Bottom+s.Size>(long)s.Height || s.Bottom>s.Height)
            throw new InvalidDataException("解像度、FPS、レイヤー、文字サイズ、下余白を確認してください");
        int length=0;
        foreach(var c in captions)
        {
            if(!c.Enabled) continue;
            var (start,end)=Frames(c);
            if(start<=length) throw new InvalidDataException($"{c.Id}: 時刻が逆順または同一レイヤーで重複しています");
            length=end;
        }
        if(length==0) throw new InvalidDataException("有効な字幕がありません");
        Encoding.RegisterProvider(CodePagesEncodingProvider.Instance);
        var temp=path+"."+Guid.NewGuid()+".tmp";
        int index=0;
        try
        {
            using(var writer=new StreamWriter(new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None),Encoding.GetEncoding(932,EncoderFallback.ExceptionFallback,DecoderFallback.ExceptionFallback)))
            {
                writer.NewLine="\r\n";
                writer.WriteLine($"[exedit]\r\nwidth={s.Width}\r\nheight={s.Height}\r\nrate={s.Rate}\r\nscale={s.Scale}\r\nlength={length}\r\naudio_rate=48000\r\naudio_ch=2");
                foreach(var c in captions)
                {
                    if(!c.Enabled) continue;
                    var (start,end)=Frames(c);
                    var text=c.Text.ReplaceLineEndings("\r\n");
                    if(text.Contains("<?", StringComparison.Ordinal)) throw new InvalidDataException("スクリプト制御文字を含む字幕は出力できません");
                    if(string.IsNullOrWhiteSpace(text)||text.Contains('\0')||text.Length>1023)
                        throw new InvalidDataException($"{c.Id}: 空文字、NUL、1023文字超の字幕は出力できません");
                    var f=c.Typeface;
                    if(f!=null && writer.Encoding.GetString(writer.Encoding.GetBytes(f.Font))!=f.Font) throw new InvalidDataException("CP932で再現できないフォント名");
                    var hex=Convert.ToHexString(new UnicodeEncoding(false,false,true).GetBytes(text)).PadRight(4096,'0');
                    writer.WriteLine($"[{index}]\r\nstart={start}\r\nend={end}\r\nlayer={s.Layer}\r\noverlay=1\r\ncam=0");
                    writer.WriteLine($"[{index}.0]\r\n_name=テキスト\r\nサイズ={f?.Size??s.Size}\r\n表示速度=0.0\r\n文字毎に個別オブジェクト=0\r\n移動座標上に表示する=0\r\n自動スクロール=0\r\nB={(f?.Bold==true?1:0)}\r\nI={(f?.Italic==true?1:0)}\r\ntype=2\r\nautoadjust=0\r\nsoft=1\r\nmonospace=0\r\nalign=7\r\nspacing_x=0\r\nspacing_y=0\r\nprecision=1\r\ncolor={f?.Color??"ffffff"}\r\ncolor2={f?.Edge??"000000"}\r\nfont={f?.Font??"ＭＳ ゴシック"}\r\ntext={hex}");
                    writer.WriteLine($"[{index}.1]\r\n_name=標準描画\r\nX={f?.X??0}.0\r\nY={f?.Y??(s.Height/2-s.Bottom)}.0\r\nZ=0.0\r\n拡大率=100.00\r\n透明度=0.0\r\n回転=0.00\r\nblend=0");
                    index++;
                }
            }
            File.Move(temp,path,true);
            return index;
        }
        finally
        {
            try { File.Delete(temp); }
            catch(Exception ex) when(ex is IOException or UnauthorizedAccessException) { Typography.Log(ex.GetType()); }
        }
    }
}
