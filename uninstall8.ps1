param([string]$Trial='fresh8')
$d=(Resolve-Path "work/$Trial 日本語/Plugin/AviUtl2-AltFactor").Path
if(!$d.StartsWith("$pwd\work\") -or !(Test-Path "$d/FAT/runtime/python-runtime/.altfactor8")){throw 'wrong test directory'}
$p=Start-Process "$d/unins000.exe" -WindowStyle Hidden -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG=""$pwd\evidence\uninstall-$Trial.log""" -PassThru -Wait
"exit $($p.ExitCode)"
foreach($f in 'runtime/python-runtime','dotnet','AviUtl2FAT.App.exe','runtime/ffmpeg/ffmpeg.exe'){"$f remains $(Test-Path "$d/FAT/$f")"}
