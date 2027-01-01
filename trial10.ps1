param([string]$Trial='offline9',[switch]$Online,[switch]$Upgrade)
$ErrorActionPreference='Stop'
$base="$pwd\work\$Trial 日本語"
if(Test-Path $base){throw 'Use a new isolated trial directory'}
$plugin="$base\Plugin" 
$target="$plugin\AviUtl2-AltFactor"
New-Item -ItemType Directory $plugin -Force|Out-Null
if($Upgrade){Copy-Item ../RC9-preserved/work/payload $target -Recurse}
$file=if($Online){'RC10-x64'}else{'RC10-Offline-x64'}
$exe=(Get-Item "dist/*$file.exe").FullName
$a="/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LANG=en /Isolated=1 /TYPE=custom /COMPONENTS=core,two,media,speech /DIR=""$base\App"" /PluginDir=""$plugin"" /LOG=""$base\setup.log"""
$p=Start-Process $exe -WindowStyle Hidden -ArgumentList $a -Wait -PassThru
"setup $Trial $($p.ExitCode)"|Tee-Object "evidence/$Trial.txt"
if($p.ExitCode){throw 'setup failed'}
& "$target\FAT\dotnet\dotnet.exe" --list-runtimes
& "$target\FAT\runtime\python-runtime\python.exe" -I -c "import av,faster_whisper;print(av.ffmpeg_version_info)"

