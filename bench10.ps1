$ErrorActionPreference='Stop'
python -X utf8 bench10.py
foreach($v in 'RC10'){
 $dir="evidence/$v/src/AviUtl2FAT.App"
 dotnet build $dir -c Release *> "evidence/build-$v.log"
 if($LASTEXITCODE){throw "build $v"}
 $exe=(Get-Item "$dir/bin/Release/net10.0-windows/AviUtl2FAT.App.exe").FullName
 $env:BENCH_MS=18000
 $t=[Diagnostics.Stopwatch]::StartNew()
 $p=Start-Process $exe -WindowStyle Hidden -PassThru
 foreach($i in 3..17){
 Start-Sleep -Milliseconds ([Math]::Max(0,$i*1000-$t.ElapsedMilliseconds))
 $p.Refresh();if($p.HasExited){throw 'early exit'}
 "$v,$($t.ElapsedMilliseconds),$($p.WorkingSet64),$($p.TotalProcessorTime.TotalMilliseconds)"|Add-Content evidence/idle10.csv
 }
 if(!$p.WaitForExit(10000) -or $p.ExitCode){throw 'close'}
}


