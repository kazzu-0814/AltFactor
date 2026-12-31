using System.IO;
using System.Text.Json;
using System.Windows;
using System.Windows.Controls;
using AviUtl2FAT.Core;

namespace AviUtl2FAT.App;

public sealed partial class FatWindow
{
    private async void ShowEdits()
    {
        try
        {
            if (_transformCancel!=null || _recognitionCancellation!=null || _captions.Count==0)
                throw new InvalidOperationException("字幕処理の完了後に字幕を読み込んでください。");
            var original=CreateDraft();
            var selected=_captionGrid!.SelectedItems.Cast<CaptionRow>().Select(r=>r.Id).ToArray();
            var initial=_captions.Select(r=>r.ToCaption()).ToArray();
            var compatible=new[]{"effect.name=標準描画","X=","Y=","拡大率=","透明度="}.All(k=>
                _objectTemplate.RawText.Split('\n').Count(l=>l.StartsWith(k,StringComparison.Ordinal))==1);
            var w=new Window { Owner=this,Title="AltFactor   /   編集計画",Width=820,Height=640,MinWidth=600,MinHeight=540,WindowStartupLocation=WindowStartupLocation.CenterOwner };
            var root=new DockPanel { Margin=new Thickness(20) };
            w.Content=root;
            var panel=new StackPanel();
            DockPanel.SetDock(panel,Dock.Top);
            root.Children.Add(panel);
            var status=new TextBlock { TextWrapping=TextWrapping.Wrap,Margin=new Thickness(0,0,0,10) };
            panel.Children.Add(status);
            var beta=new CheckBox { Content=compatible?"Effects［Beta］を有効化（全字幕の標準描画）":"Effects［Beta］非対応テンプレート",IsEnabled=compatible };
            panel.Children.Add(beta);
            var controls=new StackPanel();
            panel.Children.Add(controls);
            var entry=new WrapPanel { Margin=new Thickness(0,10,0,0) };
            controls.Children.Add(entry);
            TextBox Field(string label,string value)
            {
                entry.Children.Add(new TextBlock { Text=label, Margin=new Thickness(0,4,5,0) });
                var box=new TextBox { Text=value,Width=104,Margin=new Thickness(0,0,10,8),Padding=new Thickness(3) };
                entry.Children.Add(box);
                return box;
            }
            var find=Field("検索",""); var value=Field("置換後",""); var seconds=Field("移動秒","0.1");
            var buttons=new WrapPanel(); controls.Children.Add(buttons);
            var service=new WrapPanel(); panel.Children.Add(service);
            var command=new TextBox { IsReadOnly=true,TextWrapping=TextWrapping.Wrap,Margin=new Thickness(0,0,0,8) };
            panel.Children.Add(command);
            var view=new TextBox { IsReadOnly=true,VerticalScrollBarVisibility=ScrollBarVisibility.Auto,TextWrapping=TextWrapping.Wrap,Padding=new Thickness(10) };
            root.Children.Add(view);
            var s=new EditSession(initial,_style);
            string? pending=null;
            CancellationTokenSource? server=null;
            string connection="停止";
            string Summary()=> $"JSON Engine v1   •   版 {s.Revision}   •   選択 {selected.Length} 件   •   Undo {s.UndoCount} / Redo {s.RedoCount}   •   MCP {connection}";
            void Refresh()
            {
                pending=null;
                status.Text=Summary();
                beta.IsEnabled=compatible && s.Revision==0 && server==null;
                var changed=s.Rows.Zip(initial).Where(x=>x.First!=x.Second)
                    .Select(x=>$"{x.Second.Id}   {x.Second.StartTime:F3}–{x.Second.EndTime:F3}  {x.Second.Text}\n → {x.First.StartTime:F3}–{x.First.EndTime:F3}  {x.First.Text}"+(x.First.Typeface==x.Second.Typeface?"":$"\n書式 {x.First.Typeface}\n{AviUtl2FAT.Core.Typography.Warning}"));
                view.Text=(s.Style==_style?"":$"全字幕   X {s.Style.X}   Y {s.Style.Y}   拡大率 {s.Style.Scale}%   透明度 {s.Style.Opacity}%\n")+
                    string.Join("\n\n",changed);
                if(view.Text=="") view.Text="変更なし。検索置換と時間移動は一覧で選択した字幕に適用します。";
            }
            beta.Click+=(_,_)=>{s=new(initial,_style,beta.IsChecked==true);Refresh();};
            void ActionButton(string label,Action action)=>AddButton(buttons,label,(_,_)=>{
                try { action(); } catch(Exception ex){pending=null;status.Text=ex.Message;}
            });
            void Preview(object op)
            {
                var json=JsonSerializer.Serialize(new { version="alt.edit.v1", revision=s.Revision, commands=new[]{op} });
                view.Text=s.Preview(json);
                pending=json;
                status.Text="プレビュー中   •   内容を確認して「計画に追加」を押してください。";
            }
            ActionButton("置換を確認",()=>Preview(new { op="replace",ids=selected,find=find.Text,value=value.Text }));
            ActionButton("移動を確認",()=>Preview(new { op="shift",ids=selected,seconds=decimal.Parse(seconds.Text) }));
            ActionButton("中央配置［Beta］",()=>Preview(new { op="style",x=0,y=0,scale=100,transparency=0 }));
            ActionButton("計画に追加",()=>{s.Apply(pending??throw new InvalidOperationException("先にプレビューしてください。"));Refresh();});
            ActionButton("Undo",()=>{s.History(false);Refresh();});
            ActionButton("Redo",()=>{s.History(true);Refresh();});
            ActionButton("差分を表示",Refresh);
            ActionButton("字幕に反映",()=>{
                if(pending!=null || s.UndoCount==0) throw new InvalidOperationException("計画に変更を追加してください。");
                Refresh();
                if(MessageBox.Show(w,"表示された全変更を反映しますか？ 反映前の作業ファイルを自動保存します。","編集の確認",MessageBoxButton.YesNo,MessageBoxImage.Question,MessageBoxResult.No)==MessageBoxResult.Yes) w.DialogResult=true;
            });
            AddButton(service,"MCP 起動 / 停止",async (_,_)=>{
                if(server!=null){server.Cancel();return;}
                if(MessageBox.Show(w,"接続先のAIが全字幕の本文と時刻を取得し、作業コピーを編集できます。外部サービスへの送信を許可する場合のみ接続してください。","共有の確認",MessageBoxButton.OKCancel,MessageBoxImage.Warning,MessageBoxResult.Cancel)!=MessageBoxResult.OK)return;
                using var cancel=server=new CancellationTokenSource(TimeSpan.FromMinutes(20));
                controls.IsEnabled=beta.IsEnabled=false;
                var active=s;
                var key=Guid.NewGuid().ToString("N");
                command.Text=$"\"{Path.Combine(AppContext.BaseDirectory,"AviUtl2FAT.Worker.exe")}\" --mcp {key}";
                var progress=new Progress<string>(v=>{if(server==cancel){connection=v;status.Text="MCP "+v+"   •   停止後に差分を確認できます。";}});
                string? error=null;
                try
                {
                    await Task.Run(()=>new LocalMcp(active,selected).Serve(key,((IProgress<string>)progress).Report,cancel.Token));
                }
                catch(OperationCanceledException){}
                catch(Exception ex){error=ex.Message;}
                finally
                {
                    server=null;connection="停止";command.Clear();controls.IsEnabled=true;Refresh();
                    if(error!=null) status.Text=error;
                }
            });
            w.Closed+=(_,_)=>server?.Cancel();
            Refresh();
            if(w.ShowDialog()!=true)return;
            var backup=Path.Combine(_autosaveDirectory,$"before-edit-{Guid.NewGuid():N}.fatdraft");
            Directory.CreateDirectory(_autosaveDirectory);
            await Task.Run(()=>FatDraftStore.SaveAsync(backup,original,CancellationToken.None));
            if(_input!=original.MediaPath || _style!=original.Style || !initial.SequenceEqual(_captions.Select(r=>r.ToCaption())))
                throw new InvalidOperationException("作業内容が更新されたため、反映を中止しました。");
            var result=s.Rows.OrderBy(r=>r.StartTime).ToArray();
            try
            {
                _style=s.Style;
                Load(result);
                if(!result.SequenceEqual(_captions.Select(r=>r.ToCaption()))) throw new InvalidDataException("字幕の反映に失敗しました。");
                _undo.Push(initial);
                ScheduleDraftAutosave();
                _status.Text="編集を反映しました。バックアップ "+backup;
            }
            catch { _style=original.Style!;Load(initial);throw; }
        }
        catch(Exception ex){Error("EDIT_SESSION",ex.Message);}
    }
}
