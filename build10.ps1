$ErrorActionPreference='Stop'
$env:DOTNET_ROOT=(Resolve-Path ../SDK10).Path
$env:Path="$env:DOTNET_ROOT;$env:Path"
$env:DOTNET_CLI_UI_LANGUAGE='en'
$env:PYTHONUTF8='1'
$env:LIB=''
'qa/set10' | ForEach-Object {if(!(Test-Path $_)){New-Item $_ -Type Directory | Out-Null}}
$env:AF_QA_DIR=(Resolve-Path qa/set10).Path
foreach($f in 'runtime/python','python'){
Push-Location $f
python -B -m unittest discover -s tests *> "$PSScriptRoot/$(if($f -eq 'python'){'extra10'}else{'runtime10'}).log"
Pop-Location
}
dotnet build AviUtl2FAT.sln -c Release -p:RestorePackagesWithLockFile=true *> qa/build10.log
if($LASTEXITCODE){Get-Content qa/build10.log -Tail 10;exit 1}
dotnet test AviUtl2FAT.sln -c Release --no-build *> qa/test10.log
Get-Content qa/test10.log -Tail 10
dotnet build bridge -c Release *> qa/bridge10.log
dotnet list AviUtl2FAT.sln package --vulnerable --include-transitive *> qa/nuget10.log
