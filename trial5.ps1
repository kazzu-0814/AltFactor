$ErrorActionPreference='Stop'
$iss=Get-Content release/AviUtl2FAT.iss -Raw
$iss=$iss.Substring(0,$iss.IndexOf('function ExpectedApplicationPath'))
$iss=$iss -replace '(?s)\[Icons\].*?\[Code\]','[Code]' -replace '(?s)\[Registry\].*?\[Files\]','[Files]'
$iss=$iss -replace '(?m)^AppId=.*$',"AppId=IsolatedAltFactorRC6Trial`nCreateUninstallRegKey=no`nUsePreviousAppDir=no`nCloseApplications=no"
$iss=$iss.Replace('OutputDir=..\dist','OutputDir=..\evidence').Replace('Compression=lzma2/fast','Compression=none')
$iss=$iss.Substring(0,$iss.IndexOf('function GetFatPluginDirectory(Param'))+@"
function GetFatPluginDirectory(Param: String): String;
begin
 Result := SelectAltFactorPluginDirectory(ExpandConstant('{src}\テスト 導入\Plugin'));
end;
"@
$iss|Set-Content release/Trial5.iss
$iscc= @('C:\Program Files (x86)\Inno Setup 6\ISCC.exe',"$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe")|Where-Object {Test-Path $_}|Select-Object -First 1
& $iscc release/Trial5.iss *> evidence/trial-build.log
if($LASTEXITCODE){throw 'compile'}
.\trial3.ps1
