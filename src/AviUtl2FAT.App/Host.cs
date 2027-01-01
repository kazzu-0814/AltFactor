using System.IO;
using System.IO.Pipes;
using System.Text;
using System.Windows;
namespace AviUtl2FAT.App;

public sealed partial class FatWindow
{
    static readonly string Channel = $"AltFactor.Host.{System.Diagnostics.Process.GetCurrentProcess().SessionId}";
    static string[] Arguments => Environment.GetCommandLineArgs().Skip(1).ToArray();

    internal static void Forward()
    {
        try {
            using var pipe = new NamedPipeClientStream(".", Channel, PipeDirection.Out, PipeOptions.CurrentUserOnly);
            pipe.Connect(5000);
            pipe.Write(Encoding.UTF8.GetBytes(string.Join('\0', Arguments)));
        } catch(Exception e) { MessageBox.Show(e.Message,"AltFactor"); }
    }

    internal void ConnectHost()
    {
        var stop = new CancellationTokenSource();
        Closed += (_,_) => { stop.Cancel(); stop.Dispose(); };
        Loaded += (sender,ev) => {
            _ = Listen(stop.Token); Receive(Arguments); };
    }

    async Task Listen(CancellationToken cancel)
    {
        var data = new byte[4096];
        while (!cancel.IsCancellationRequested) {
            try {
                using var pipe = new NamedPipeServerStream(Channel,PipeDirection.In,1,PipeTransmissionMode.Byte,
                    PipeOptions.Asynchronous | PipeOptions.CurrentUserOnly);
                await pipe.WaitForConnectionAsync(cancel);
                using var timeout = CancellationTokenSource.CreateLinkedTokenSource(cancel);
                timeout.CancelAfter(3000);

                int n=0, count;
                while(n < 262144 && (count=await pipe.ReadAsync(data.AsMemory(n),timeout.Token))>0) {
                    n+=count;
                    if(n==data.Length && n<262144) Array.Resize(ref data,2*n);
                }
                if(n<data.Length && Encoding.UTF8.GetString(data,0,n).Split('\0') is {} args)
                    _ = Dispatcher.BeginInvoke(new Action(() => Receive(args)));
            } catch(OperationCanceledException) { }

              catch(Exception e) { _status.Text=e.Message; if(!cancel.IsCancellationRequested) await Task.Delay(1000); }
        }
    }

    void Receive(string[] args)
    {
        if(WindowState==WindowState.Minimized) WindowState=WindowState.Normal;
        Show(); Activate();
        if(args.FirstOrDefault()=="--aviutl2") { if(targetEditor.SelectedIndex!=0) targetEditor.SelectedIndex=0; Title="AltFactor V2.0.6 RC10 | AviUtl2"; return; }
        if(args.FirstOrDefault()!="--one") return;
        targetEditor.SelectedIndex=1;
        Title="AltFactor V2.0.6 RC10 | AviUtl One";
        if(args.Length!=11)return;
        var fields=exoOptions.Text.Split(' ',StringSplitOptions.RemoveEmptyEntries);
        if(fields.Length==7 && args.Skip(1).Take(4).All(x=>int.TryParse(x,out var v)&&v>0))
            exoOptions.Text=string.Join(" ",args.Skip(1).Take(4).Concat(fields.Skip(4)));
        _status.Text=$"One  {args[8]}  {args[9]}  フレーム {args[5]}  選択 {args[6]}–{args[7]}";
        if(!File.Exists(args[10])) { ChooseMedia(); return; }
        if(_input!=args[10] && MessageBox.Show(this,$"素材を読み込みますか？\n{args[10]}\n{_status.Text}",Title,MessageBoxButton.YesNo)==MessageBoxResult.Yes) {
            _input=args[10]; _media.Text="素材: "+_input;
            if(lowMemory.IsChecked!=true) _=OpenPreviewMediaAsync(_input);
            ScheduleDraftAutosave();
        }
    }
}


