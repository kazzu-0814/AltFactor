using System.Windows;
using System.Windows.Controls;
using System.Windows.Media;
using System.Windows.Threading;
using System.IO;
using System.Globalization;
using Face=AviUtl2FAT.Core.Typography;
namespace AviUtl2FAT.App;

public sealed partial class FatWindow
{
    static readonly Lazy<string[]> FontNames=new(()=>Fonts.SystemFontFamilies.SelectMany(f=>f.FamilyNames.Values.Append(f.Source)).Distinct(StringComparer.OrdinalIgnoreCase).Order().ToArray());
    void TypographyWindow()
    {
        if(_captions.Count==0||_recognitionCancellation!=null||_transformCancel!=null){_status.Text="処理完了後に字幕を読み込んでください。";return;}
        var rows=_captions.Select(c=>c.ToCaption()).ToArray();
        var selected=_captionGrid!.SelectedItems.Cast<CaptionRow>().Select(c=>c.Id).ToHashSet();
        var sample=rows.FirstOrDefault(c=>selected.Contains(c.Id))??rows[0];
        var win=new Window{Title="字幕書式   /   RC7",Owner=this,Width=660,Height=730,WindowStartupLocation=WindowStartupLocation.CenterOwner};
        var box=new StackPanel{Margin=new Thickness(18)};
        win.Content=new ScrollViewer{Content=box,VerticalScrollBarVisibility=ScrollBarVisibility.Auto};
        var canvas=new Canvas{Height=170,ClipToBounds=true,Background=Brushes.SlateGray};
        box.Children.Add(canvas);
        var font=new ComboBox{IsEditable=true,IsTextSearchEnabled=true,ItemsSource=FontNames.Value,Margin=new Thickness(0,8,0,8)};
        box.Children.Add(font);
        var grid=new System.Windows.Controls.Primitives.UniformGrid{Columns=4};
        box.Children.Add(grid);
        var fields=new Dictionary<string,TextBox>();
        foreach(var key in new[]{"サイズ","文字色 RGB","縁色 RGB","縁幅","影色 RGB","影 X","影 Y","字間","行間","位置 X","位置 Y","プリセット名"}){
            grid.Children.Add(new TextBlock{Text=key,VerticalAlignment=VerticalAlignment.Center});
            var input=fields[key]=new TextBox{Margin=new Thickness(3),MaxLength=32};
            grid.Children.Add(input);
        }
        var bold=new CheckBox{Content="太字"};
        var italic=new CheckBox{Content="斜体"};
        var align=new ComboBox{ItemsSource=new[]{"左揃え","中央揃え","右揃え"}};
        grid.Children.Add(bold);grid.Children.Add(italic);grid.Children.Add(align);
        var msg=new TextBlock{TextWrapping=TextWrapping.Wrap,Margin=new Thickness(0,8,0,8)};
        box.Children.Add(msg);
        box.Children.Add(new TextBlock{Text=Face.Warning+"  位置は1920×1080換算の概略表示。",TextWrapping=TextWrapping.Wrap});
        var buttons=new WrapPanel{Margin=new Thickness(0,10,0,0)};
        box.Children.Add(buttons);
        var timer=new DispatcherTimer{Interval=TimeSpan.FromMilliseconds(110)};
        void Queue(){timer.Stop();timer.Start();}
        void Set(Face f){
            font.Text=f.Font;bold.IsChecked=f.Bold;italic.IsChecked=f.Italic;align.SelectedIndex=f.Align;
            object[] values=[f.Size,f.Color,f.Edge,f.Width,f.Shadow,f.Dx,f.Dy,f.Tracking,f.Leading,f.X,f.Y];
            foreach(var pair in fields.Values.Zip(values))pair.First.Text=pair.Second.ToString();
            Queue();
        }
        int N(string key)=>int.Parse(fields[key].Text);
        Face Get(){
            var f=new Face(font.Text,N("サイズ"),fields["文字色 RGB"].Text,bold.IsChecked==true,italic.IsChecked==true,fields["縁色 RGB"].Text,N("縁幅"),fields["影色 RGB"].Text,N("影 X"),N("影 Y"),N("字間"),N("行間"),align.SelectedIndex,N("位置 X"),N("位置 Y")).Check();
            f.Installed();return f;
        }
        void Draw(){
            var f=Get();
            var type=new Typeface(new FontFamily(f.Font),f.Italic?FontStyles.Italic:FontStyles.Normal,f.Bold?FontWeights.Bold:FontWeights.Normal,FontStretches.Normal);
            Brush Paint(string hex)=>new SolidColorBrush((Color)ColorConverter.ConvertFromString("#"+hex));
            var group=new GeometryGroup{FillRule=FillRule.Nonzero};
            double y=0;
            foreach(var line in sample.Text.Split('\n').Take(3)){
                var shape=new GeometryGroup{FillRule=FillRule.Nonzero};
                double x=0;
                var chars=StringInfo.GetTextElementEnumerator(line);
                for(int i=0;i<80&&chars.MoveNext();i++){
                    var text=new FormattedText(chars.GetTextElement(),CultureInfo.CurrentCulture,FlowDirection.LeftToRight,type,f.Size,Brushes.White,1);
                    shape.Children.Add(text.BuildGeometry(new Point(x,y)));
                    x+=text.WidthIncludingTrailingWhitespace+f.Tracking;
                }
                shape.Transform=new TranslateTransform(-x*f.Align/2,0);group.Children.Add(shape);y+=Math.Max(1,f.Size*1.3+f.Leading);
            }
            var visual=new DrawingGroup();
            using(var dc=visual.Open()){
                dc.PushTransform(new TranslateTransform(f.Dx,f.Dy));
                dc.DrawGeometry(Paint(f.Shadow),null,group);dc.Pop();
                dc.DrawGeometry(Paint(f.Color),f.Width==0?null:new Pen(Paint(f.Edge),f.Width){LineJoin=PenLineJoin.Round},group);
            }
            var img=new Image{Source=new DrawingImage(visual)};
            Canvas.SetLeft(img,canvas.ActualWidth/2+visual.Bounds.Left+f.X*canvas.ActualWidth/1920);
            Canvas.SetTop(img,85-visual.Bounds.Height/2+f.Y*170.0/1080);
            canvas.Children.Clear();canvas.Children.Add(img);msg.Text="選択 "+selected.Count+" 件 / 全 "+rows.Length+" 件";
        }
        async Task Guard(Func<Task> work){
            try{await work();}
            catch(Exception e)when(e is FormatException or OverflowException or IOException or InvalidDataException or UnauthorizedAccessException or System.Text.Json.JsonException or ArgumentException or AviUtl2FAT.Core.FatException){msg.Text=e.Message;}
        }
        timer.Tick+=async (_,_)=>{timer.Stop();await Guard(()=>{Draw();return Task.CompletedTask;});};
        win.Closed+=(_,_)=>timer.Stop();
        box.AddHandler(System.Windows.Controls.Primitives.TextBoxBase.TextChangedEvent,new TextChangedEventHandler((_,_)=>Queue()),true);
        bold.Click+=(_,_)=>Queue();italic.Click+=(_,_)=>Queue();align.SelectionChanged+=(_,_)=>Queue();
        void Apply(bool all){
            var face=Get();
            if(!all&&selected.Count==0)throw new InvalidDataException("字幕行を選択してください。");
            if(!rows.SequenceEqual(_captions.Select(c=>c.ToCaption())))throw new InvalidDataException("字幕が更新されました。開き直してください。");
            _undo.Push(rows);
            Load(rows.Select(c=>all||selected.Contains(c.Id)?c with{Typeface=face}:c).ToArray());
            win.Close();
        }
        void Act(string name,Action handler)=>AddButton(buttons,name,async (_,_)=>await Guard(()=>{handler();return Task.CompletedTask;}));
        fields["プリセット名"].Text="default";
        Act("初期値",()=>Set(new()));
        Act("読込",()=>Set(Face.Read(fields["プリセット名"].Text)));
        AddButton(buttons,"保存",async (_,_)=>await Guard(async ()=>{await Get().Save(fields["プリセット名"].Text);msg.Text="保存しました";}));
        Act("選択に適用",()=>Apply(false));Act("全字幕に適用",()=>Apply(true));
        Set(sample.Typeface??new Face());win.ShowDialog();
    }
}
