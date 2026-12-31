using System.Diagnostics;
using System.IO;
using System.Text.Json;
using System.Windows;
using System.Windows.Controls;

namespace AviUtl2FAT.App;
public sealed partial class FatWindow
{
    readonly ComboBox backend = new();
    readonly ComboBox gpu = new();
    readonly ComboBox computeMode = new() { ItemsSource=new[]{"標準","高速認識モード","高精度認識モード"}, SelectedIndex=0 };
    readonly TextBlock computeStatus = new() {TextWrapping=TextWrapping.Wrap,Text="未検査。自動選択時は認識開始時に測定します。"};
    string Backend => backend.SelectedIndex switch {1=>"cuda",2=>"cpu",_=>"auto"};
    string Mode => computeMode.SelectedIndex switch {1=>"fast",2=>"quality",_=>"standard"};

    void AddCompute(StackPanel panel)
    {
        var group = new StackPanel();
        panel.Children.Add(new Expander {Header="GPU・認識設定",Content=group});
        backend.Items.Add("自動選択（推奨）");
        var cuda = new ComboBoxItem {Content="NVIDIA CUDA（要検査）",IsEnabled=false};
        backend.Items.Add(cuda);
        backend.Items.Add("CPU");
        foreach(var name in new[]{"Vulkan","AMD HIP","Intel OpenVINO","SYCL","DirectML","Qualcomm QNN（NPU）"})
            backend.Items.Add(new ComboBoxItem {Content=name+"（実行モジュールなし）",IsEnabled=false});
        backend.SelectedIndex=0;
        group.Children.Add(backend);
        group.Children.Add(new TextBlock {Text="使用GPU"});
        gpu.Items.Add("全候補から自動選択");
        gpu.SelectedIndex=0;
        group.Children.Add(gpu);
        group.Children.Add(computeMode);
        var check = new Button {Content="GPUを検査"};
        group.Children.Add(check);
        group.Children.Add(computeStatus);
        check.Click+=async (_,_)=>{
            if(_isRecognizing) return;
            check.IsEnabled=false;
            backend.SelectedIndex=0;
            cuda.IsEnabled=false;
            gpu.Items.Clear();
            gpu.Items.Add("全候補から自動選択");
            gpu.SelectedIndex=0;
            try {
                var runtime=FindRuntime(AppContext.BaseDirectory);
                var python=new[]{Path.Combine(runtime,"python-runtime/python.exe"),Path.Combine(runtime,"python-env/Scripts/python.exe")}.FirstOrDefault(File.Exists)
                    ?? Environment.GetEnvironmentVariable("ALTFACTOR_PYTHON") ?? "python";
                var info=new ProcessStartInfo(python){UseShellExecute=false,CreateNoWindow=true,RedirectStandardOutput=true,
                    ArgumentList={Path.Combine(runtime,"python/att_engine/compute.py")}};
                using var proc=Process.Start(info) ?? throw new IOException("Python起動失敗");
                var read=proc.StandardOutput.ReadToEndAsync();
                try { await proc.WaitForExitAsync().WaitAsync(TimeSpan.FromSeconds(15)); }
                catch(TimeoutException){ proc.Kill(true); throw; }
                using var doc=JsonDocument.Parse(await read);
                foreach(var d in doc.RootElement.GetProperty("cuda").EnumerateArray())
                    gpu.Items.Add($"{d.GetProperty("name")} / {d.GetProperty("architecture")}");
                cuda.IsEnabled=gpu.Items.Count>1;
                cuda.Content=cuda.IsEnabled?"NVIDIA CUDA":"NVIDIA CUDA（未検出）";
                computeStatus.Text=string.Join("\n",doc.RootElement.GetProperty("gpu").EnumerateArray().Select(d=>
                    $"{d.GetProperty("name")} 専用 {d.GetProperty("dedicated").GetInt64()/1048576} / 共有 {d.GetProperty("shared").GetInt64()/1048576} MiB").Distinct());
                computeStatus.Text+=cuda.IsEnabled?"\nCUDA検出。認識時に推論を検証します。":"\nCUDA未検出。CPUを使用します。";
            } catch(Exception e){computeStatus.Text="検査失敗 "+e.Message;}
            finally {check.IsEnabled=true;}
        };
    }
}
