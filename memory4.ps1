$app=Get-Item dist/*RC4*x64/Plugin/AviUtl2FAT/FAT/AviUtl2FAT.App.exe
$t=[Diagnostics.Stopwatch]::StartNew()
$p=Start-Process $app.FullName -WindowStyle Hidden -PassThru
$p.WaitForInputIdle(15000)
foreach($n in 0,6,30,60,300){
if($n -eq 6){Start-Sleep 2;python -X utf8 -c "import sys;exec(open('integrate4.py').read().split('key=r')[0]);dismiss(int(sys.argv[1]))" $p.Id}
Start-Sleep -Milliseconds ([Math]::Max(0.0,$n*1000-$t.Elapsed.TotalMilliseconds))
$p.Refresh()
if($p.HasExited){throw 'exit'}
"$n $($t.Elapsed.TotalSeconds) $($p.WorkingSet64/1MB) $($p.PeakWorkingSet64/1MB) $($p.HandleCount) $($p.MainWindowTitle)" | Add-Content evidence/memory4.txt
}
$p.CloseMainWindow()


