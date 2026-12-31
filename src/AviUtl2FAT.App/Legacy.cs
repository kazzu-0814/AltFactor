using System.Diagnostics;
using System.IO;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Threading;
using AviUtl2FAT.Core;
using Microsoft.Win32;

namespace AviUtl2FAT.App;

public sealed partial class FatWindow
{
    readonly ComboBox targetEditor = new() { ItemsSource = new[]{"AviUtl2","AviUtl One"}, SelectedIndex=0 };
    readonly CheckBox lowMemory = new() { Content="低メモリモード" };
    readonly TextBox exoOptions = new() { Text="1920 1080 30000 1001 1 48 80" };
    string whisperState="省メモリ認識 待機";

    void SetupLegacy(StackPanel panel)
    {
        var targetLabel = new TextBlock { Text="出力先  AviUtl2 (.object)", FontWeight=FontWeights.Bold };
        panel.Children.Add(targetLabel);
        targetEditor.SelectionChanged += (_,_) => targetLabel.Text = targetEditor.SelectedIndex==1
            ? "出力先  AviUtl One (.exo)" : "出力先  AviUtl2 (.object)";
        panel.Children.Add(targetEditor);
        panel.Children.Add(lowMemory); AddCompute(panel);
        var options=new StackPanel();
        options.Children.Add(new TextBlock { Text="幅 高さ rate scale 層 サイズ 下余白",TextWrapping=TextWrapping.Wrap });
        options.Children.Add(exoOptions);
        var exe=new[]{Environment.GetEnvironmentVariable("AVIUTL_HOME"),AppContext.BaseDirectory,
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),"aviutl"),
            Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86)+@"\AviUtl", @"C:\AviUtl",
            @"D:\AviUtl"}.Where(d=>d!=null).Select(d=>Path.Combine(d!,"aviutl.exe")).FirstOrDefault(File.Exists);
        options.Children.Add(new TextBlock { Text=exe??"aviutl.exe 未検出（EXO保存可）", TextWrapping=TextWrapping.Wrap });
        var dir=exe is null ? null : Path.GetDirectoryName(exe);
        var found=dir!=null && new[]{"exedit.auf",@"plugins\exedit.auf",@"plugins\exedit\exedit.auf"}.Any(f=>File.Exists(Path.Combine(dir,f)));
        options.Children.Add(new TextBlock { Text=(found?"拡張編集ファイル検出":"拡張編集未検出")+" ・ EXO専用（直接操作・One MCP非対応）", TextWrapping=TextWrapping.Wrap });
        options.Visibility=Visibility.Collapsed;
        panel.Children.Add(options);
        targetEditor.SelectionChanged+=(_,_)=>options.Visibility=targetEditor.SelectedIndex==1?Visibility.Visible:Visibility.Collapsed;
        lowMemory.Checked+=(_,_)=>{ _previewTimer.Stop(); _previewBackend.Close(); SetPreviewRendering(false); };
        lowMemory.Unchecked+=async (_,_)=>{ if(File.Exists(_input)) await OpenPreviewMediaAsync(_input); };
        var label=new TextBlock { TextWrapping=TextWrapping.Wrap };
        panel.Children.Add(label);
        var timer=new DispatcherTimer { Interval=TimeSpan.FromSeconds(2) };
        timer.Tick+=(_,_)=>label.Text=$"App {Environment.WorkingSet/1048576} MiB / {whisperState}";
        timer.Start();
        Closed+=(_,_)=>{timer.Stop(); _recognitionCancellation?.Cancel();};
    }

    async Task SaveOneAsync()
    {
        try
        {
            var p=exoOptions.Text.Split(' ',StringSplitOptions.RemoveEmptyEntries).Select(int.Parse).ToArray();
            if(p.Length!=7) throw new FormatException("空白区切りで7個の整数を指定してください");
            var adapter=new OneAdapter(new(p[0],p[1],p[2],p[3],p[4],p[5],p[6]));
            var dialog=new SaveFileDialog { Filter="拡張編集 EXO|*.exo",FileName="AltFactor.exo" };
            if(dialog.ShowDialog(this)!=true) return;
            var path=dialog.FileName;
            var rows=_captions.Select(x=>x.ToCaption()).ToArray();
            if(!ConfirmTypography(rows))return;
            var count=await Task.Run(()=>adapter.Export(path,rows));
            _status.Text=$"EXO保存完了 {count} 件";
        }
        catch(Exception e){ Error("ONE_EXO",e.Message); }
    }

    async Task RunLowAsync(string input,string output,string language,CancellationToken token)
    {
        var root=new DirectoryInfo(AppContext.BaseDirectory);
        while(root!=null&&!File.Exists(Path.Combine(root.FullName,"runtime/python/one_worker.py"))) root=root.Parent;
        if(root==null) throw new FileNotFoundException("runtime/python/one_worker.py がありません");
        using var gate=new Semaphore(1,1,@"Local\AltFactorOneLow");
        if(!gate.WaitOne(0)) throw new InvalidOperationException("省メモリ認識は同時に1件のみです");
        try
        {
            whisperState="Whisper 準備中";
            var info=new ProcessStartInfo(Environment.GetEnvironmentVariable("ALTFACTOR_PYTHON")??"python")
            {
                UseShellExecute=false,CreateNoWindow=true,RedirectStandardError=true,RedirectStandardOutput=true,
                StandardOutputEncoding=System.Text.Encoding.UTF8,StandardErrorEncoding=System.Text.Encoding.UTF8,
                ArgumentList={Path.Combine(root.FullName,"runtime/python/one_worker.py"),input,output,language}
            };
            info.Environment["ALTFACTOR_BACKEND"]=Backend; info.Environment["ALTFACTOR_GPU"]=(gpu.SelectedIndex-1).ToString(); info.Environment["ALTFACTOR_MODE"]=Mode;
            using var child=Process.Start(info)??throw new IOException("Python起動失敗");
            using var timeout=CancellationTokenSource.CreateLinkedTokenSource(token);
            timeout.CancelAfter(TimeSpan.FromMinutes(30));
            using var registration=timeout.Token.Register(()=>{try{child.Kill(true);}catch(InvalidOperationException){}});
            var errors=child.StandardError.ReadToEndAsync();
            while(await child.StandardOutput.ReadLineAsync() is string line)
            {
                timeout.CancelAfter(TimeSpan.FromMinutes(30));
                if(line.StartsWith("Whisper")) whisperState=computeStatus.Text=line;
                _status.Text=line;
            }
            await child.WaitForExitAsync();
            token.ThrowIfCancellationRequested();
            await errors;
            if(timeout.IsCancellationRequested)throw new TimeoutException("Whisper 30分応答なし");
            if(child.ExitCode!=0) throw new IOException($"Whisper終了 {child.ExitCode}。素材とモデルを確認してください。");
        }
        finally { gate.Release(); whisperState="省メモリ認識 終了"; }
    }
}





