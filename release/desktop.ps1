param([switch]$Offline)
$env:PSModulePath="$PSHOME\Modules"
$ErrorActionPreference='Stop'
try {
 Add-Type -AssemblyName System.IO.Compression.FileSystem
 $dir="$PSScriptRoot\verified"
 foreach($name in 'core','desktop'){
  $m=Get-Content "$PSScriptRoot\$name.json" -Raw|ConvertFrom-Json
  $file="$PSScriptRoot\$name.zip"
  if(!$Offline){Invoke-WebRequest -TimeoutSec 240 -UseBasicParsing $m.url -OutFile $file}
  if((Get-FileHash $file -Algorithm SHA512).Hash -ne $m.hash){throw "SHA512 mismatch $name"}
  [IO.Compression.ZipFile]::ExtractToDirectory($file,$dir)
 }
 foreach($component in 'host\fxr\10.0.16\hostfxr.dll','shared\Microsoft.NETCore.App\10.0.16\coreclr.dll','shared\Microsoft.WindowsDesktop.App\10.0.16\PresentationFramework.dll'){
  $sig=Get-AuthenticodeSignature "$dir\$component"
  if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'O=Microsoft Corporation,'){throw "Invalid signature $component"}
 }
 exit 0
}catch{$_ | Out-File "$env:TEMP\AltFactor-dotnet.log";exit 1}

