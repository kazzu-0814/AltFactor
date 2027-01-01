$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
if(Get-ChildItem dist -Filter '*RC10*.exe' -ErrorAction SilentlyContinue){throw 'Build in an empty RC10 staging directory to preserve existing QA packages'}
foreach($dir in 'qa','evidence','dist'){New-Item $dir -Type Directory -Force | Out-Null}
$env:LIB=''
$env:DOTNET_ROOT=(Resolve-Path ../SDK10).Path
$env:Path="$env:DOTNET_ROOT;$env:Path"
New-Item work -Type Directory -Force
foreach($item in 'payload','bundle','core.zip','desktop.zip'){Copy-Item "../RC9-preserved/work/$item" work -Recurse -Force}
foreach($item in 'recognize.py','att_engine/speech_pipeline.py','att_engine/recognizer.py','att_engine/recognition_service.py'){
 Copy-Item "runtime/python/$item" "work/payload/FAT/runtime/python/$item" -Force
}
foreach($n in 'App','Worker'){
 dotnet publish src/AviUtl2FAT.$n -c Release -r win-x64 --self-contained false -p:SkipFatWorkerDeployment=true -p:DebugType=None -p:DebugSymbols=false -o work/payload/FAT *> qa/$n.log
 if($LASTEXITCODE){throw $n}
}
./compile10.ps1

