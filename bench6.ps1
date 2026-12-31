$ErrorActionPreference='Stop'
python -X utf8 bench6.py
foreach($v in 'RC4','RC5','RC6'){
 $dir="evidence/$v/src/AviUtl2FAT.App"
 dotnet build $dir -c Release *> "evidence/build-$v.log"
 if($LASTEXITCODE){throw "build $v"}
 $exe=(Get-Item "$dir/bin/Release/net8.0-windows/AviUtl2FAT.App.exe").FullName
 $env:BENCH_MS=18000
 $t=[Diagnostics.Stopwatch]::StartNew()
 $p=Start-Process $exe -WindowStyle Hidden -PassThru
 foreach($i in 3..17){
 Start-Sleep -Milliseconds ([Math]::Max(0,$i*1000-$t.ElapsedMilliseconds))
 $p.Refresh();if($p.HasExited){throw 'early exit'}
 "$v,$($t.ElapsedMilliseconds),$($p.WorkingSet64),$($p.TotalProcessorTime.TotalMilliseconds)"|Add-Content evidence/idle.csv
 }
 if(!$p.WaitForExit(10000) -or $p.ExitCode){throw 'close'}
}
$env:BENCH_MS=200
foreach($i in 1..100){
 $p=Start-Process $exe -WindowStyle Hidden -PassThru
 if(!$p.WaitForExit(10000) -or $p.ExitCode){throw "exit $i"}
 "$i,$($p.ExitCode)"|Add-Content evidence/cycles.csv
 $p.Dispose()
}

