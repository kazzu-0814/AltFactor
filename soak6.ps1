$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$env:BENCH_MS='28800000'
$exe=(Get-Item evidence/RC6/src/AviUtl2FAT.App/bin/Release/net8.0-windows/AviUtl2FAT.App.exe).FullName
$t=[Diagnostics.Stopwatch]::StartNew()
$p=Start-Process $exe -WindowStyle Hidden -PassThru
do{
 $p.Refresh()
 "$(Get-Date -Format o),$($t.Elapsed.TotalSeconds),$($p.Id),$($p.WorkingSet64),$($p.TotalProcessorTime.TotalSeconds)"|Add-Content evidence/soak.csv
}while(!$p.WaitForExit(30000))
"exit=$($p.ExitCode) elapsed=$($t.Elapsed.TotalSeconds)"|Set-Content evidence/soak-end.txt
