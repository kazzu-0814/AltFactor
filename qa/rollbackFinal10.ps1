$ErrorActionPreference='Stop'
$base=(New-Item 'work/rollbackFinal10' -Type Directory).FullName
$plugin=(New-Item "$base/Plugin" -Type Directory).FullName
$target="$plugin/AviUtl2-AltFactor"
Copy-Item ../RC9-preserved/work/payload $target -Recurse
Set-Content "$target/FAT/test.fatdraft" 'ユーザー設定はテスト用'
function Get-FixtureHash {Get-ChildItem $target -File -Recurse|ForEach-Object {"$($_.FullName) $((Get-FileHash $_).Hash)"}}
$before=Get-FixtureHash
$lock=[IO.File]::Open("$target/FAT/AviUtl2FAT.Worker.exe",'Open','Read','Read')
try{
$exe=(Get-Item dist/*RC10-Offline-x64.exe).FullName
$a="/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /NOCLOSEAPPLICATIONS /LANG=en /Isolated=1 /TYPE=custom /COMPONENTS=core,two,media /DIR=""$base\App"" /PluginDir=""$plugin"" /LOG=""$base\setup.log"""
$p=Start-Process $exe -WindowStyle Hidden -ArgumentList $a -PassThru
if(!$p.WaitForExit(240000)){throw 'timeout'}
"exit $($p.ExitCode)"
}finally{$lock.Dispose()}
$after=Get-FixtureHash
$lost=Compare-Object $before $after | Where-Object SideIndicator -eq '<='
"prior files $($before.Count) changed or missing $(@($lost).Count) after $($after.Count)"
$lost|Select-Object -First 4

