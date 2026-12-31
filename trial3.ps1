$ErrorActionPreference='Stop'
$d="$pwd\evidence\テスト 導入"
New-Item -ItemType Directory "$d\Plugin","$d\One" -Force|Out-Null
Copy-Item evidence/aviutl110/aviutl.exe "$d\One"
$exe=(Get-Item evidence/AltFactor-Setup*.exe).FullName
foreach($i in 1,2){
$p=Start-Process $exe -WindowStyle Hidden -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /COMPONENTS=core,one,two /DIR=`"$d\Core`" /OneDir=`"$d\One`" /PluginDir=`"$d\Plugin`" /LOG=`"$pwd\evidence\trial$i.log`"" -Wait -PassThru
"install $i $($p.ExitCode)"
Get-ChildItem $d -Recurse -Include *.auf,*.aux2,*App.exe,unins*.exe | Select-Object -ExpandProperty FullName
if($p.ExitCode){break}
}
$un=(Get-ChildItem $d -Recurse -Filter unins000.exe).FullName
if($un){
$p=Start-Process $un -WindowStyle Hidden -ArgumentList '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -PassThru -Wait
"uninstall $($p.ExitCode)"
Get-ChildItem $d -Recurse -File | Select-Object -First 5 -ExpandProperty FullName
}
