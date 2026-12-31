param([ValidateSet('none','tiny','base','small','medium','large-v3')]$Model='none',[string]$Bundle='')
$env:PSModulePath="$PSHOME\Modules"
$ErrorActionPreference='Stop'
$root=$PSScriptRoot
$pins=Get-Content "$root\pins.json" -Raw|ConvertFrom-Json
$dest="$root\python-runtime"
$tmp="$root\.speech-$([guid]::NewGuid())"
$backup="$dest.previous"
$zip='python-3.14.11-embed-amd64.zip'
$pip='pip-26.3.1-py3-none-any.whl'
function Assert-Pin($path,$name){
 if((Get-FileHash -LiteralPath $path).Hash -ne $pins.$name){throw "SHA256 mismatch $name"}
}
function Test-SpeechRuntime($dir){
 & "$dir\python.exe" -I -c "import sys,struct,av,faster_whisper,ctranslate2,onnxruntime,att_engine;assert sys.version_info[:3]==(3,14,11) and struct.calcsize('P')==8;print('CUDA devices',ctranslate2.get_cuda_device_count())"
 if($LASTEXITCODE){throw 'Python validation failed. Check VC++ x64 runtime and CUDA or select CPU.'}
 & "$dir\python.exe" -I -m pip check
 if($LASTEXITCODE){throw 'Dependency conflict'}
}
try {
 $lock=[IO.File]::Open("$root\.speech.lock",'OpenOrCreate','ReadWrite','None')
 if((Test-Path $backup) -and !(Test-Path $dest)){Move-Item -LiteralPath $backup -Destination $dest}
 if(Test-Path $backup){throw "Previous backup exists: $backup"}
 if((Test-Path $dest) -and !(Test-Path "$dest\.altfactor8")){throw 'Existing private Python is unmanaged. Back it up before setup.'}
 New-Item -ItemType Directory -Path $tmp|Out-Null
 $args8=@()
 if($Bundle){
  $archive="$Bundle\$zip"
  $args8=@('--no-index','--find-links',"$Bundle\wheels")
 }else{
  $archive="$tmp\$zip"
  Invoke-WebRequest -TimeoutSec 240 -UseBasicParsing "https://www.python.org/ftp/python/3.14.11/$zip" -OutFile $archive
 }
 Assert-Pin $archive $zip
 Assert-Pin "$root\$pip" $pip
 $new="$tmp\python-runtime"
 Expand-Archive -LiteralPath $archive -DestinationPath $new
 $sig=Get-AuthenticodeSignature "$new\python.exe"
 if($sig.Status -ne 'Valid' -or $sig.SignerCertificate.Subject -notmatch 'O=Python Software Foundation,'){throw 'Invalid Python publisher signature'}
 Copy-Item -LiteralPath "$root\$pip" -Destination $new
 @('python314.zip','.','site',$pip) | Set-Content "$new\python314._pth" -Encoding ASCII
 & "$new\python.exe" -I -m pip --isolated install --disable-pip-version-check --no-cache-dir --find-links "$root" --no-compile --target "$new\site" --only-binary=:all: --no-deps --require-hashes -r "$root\locked.txt" @args8
 if($LASTEXITCODE){throw 'Wheel installation failed'}
 @('python314.zip','.','site','..\..\python')|Set-Content "$new\python314._pth" -Encoding ASCII
 Test-SpeechRuntime $new
 Set-Content "$new\.altfactor8" 8
 @('python314.zip','.','site','..\python')|Set-Content "$new\python314._pth" -Encoding ASCII
 if(Test-Path $dest){Move-Item -LiteralPath $dest -Destination $backup}
 try{
  Move-Item -LiteralPath $new -Destination $dest
  Test-SpeechRuntime $dest
 }catch{
  if(Test-Path $dest){Move-Item -LiteralPath $dest -Destination "$tmp\failed"}
  if(Test-Path $backup){Move-Item -LiteralPath $backup -Destination $dest}
  throw
 }
 if(Test-Path $backup){Remove-Item -LiteralPath $backup -Recurse -Force}
 if($Model -ne 'none'){
  & "$dest\python.exe" -I "$root\python\model_manager.py" download --model $Model --model-dir "$root\models"
  if($LASTEXITCODE){throw 'Model incomplete. Retry from AltFactor.'}
 }
}catch{$_ | Out-File "$env:TEMP\AltFactor-speech.log"; Write-Warning $_;exit 1}
finally{
 if($lock){$lock.Dispose()}
 if(Test-Path $tmp){Remove-Item -LiteralPath $tmp -Recurse -Force}
}


