$ErrorActionPreference='Stop'
$env:LIB=""
$env:DOTNET_ROOT=(Resolve-Path ..\SDK10).Path
$env:Path="$env:DOTNET_ROOT;$env:Path"
$env:DOTNET_CLI_UI_LANGUAGE='en'
dotnet --version
dotnet test AviUtl2FAT.sln -c Release *> evidence/test8.log
Get-Content evidence/test8.log -Tail 10
if($LASTEXITCODE){exit 1}
foreach($n in 'App','Worker'){
 dotnet publish src/AviUtl2FAT.$n -c Release -r win-x64 --self-contained false -p:SkipFatWorkerDeployment=true -p:DebugType=None -p:DebugSymbols=false -o work/payload/FAT
 if($LASTEXITCODE){exit 1}
}
dotnet list AviUtl2FAT.sln package --vulnerable --include-transitive *> evidence/nuget8.log

