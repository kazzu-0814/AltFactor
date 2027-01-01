#define AppName "AltFactor"
#ifndef AppVersion
  #define AppVersion "2.0.6-RC10"
#endif
#ifndef NumericVersion
#define NumericVersion "2.0.6.0"
#endif
#define AppPublisher "AltFactor Project"
#ifndef SourcePayload
  #define SourcePayload "..\work\payload"
#endif

[Setup]
AppId={{D63C1F27-3B64-4D1E-8C5F-6D908BDBA100}
AppName={#AppName}
AppVersion=V2.0.6 RC10
AppPublisher={#AppPublisher}
VersionInfoCompany={#AppPublisher}
VersionInfoDescription={#AppName} Installer
VersionInfoProductName={#AppName}
VersionInfoVersion={#NumericVersion}
VersionInfoProductVersion={#NumericVersion}
VersionInfoProductTextVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\AltFactor
DisableProgramGroupPage=yes
OutputDir=..\dist
#ifdef Offline
OutputBaseFilename=AltFactor-Setup-{#AppVersion}-Offline-x64
#else
OutputBaseFilename=AltFactor-Setup-{#AppVersion}-x64
#endif
SetupLogging=yes
CreateUninstallRegKey=NormalInstall
#ifdef SignToolName
SignTool={#SignToolName}
#endif
Compression=lzma2/fast
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest

UninstallFilesDir={code:GetFatPluginDirectory}
UninstallDisplayName={#AppName}
UninstallDisplayIcon={code:GetFatPluginDirectory}\FAT\AviUtl2FAT.App.exe
LicenseFile=..\LICENSE

[Languages]
Name: "ja"; MessagesFile: "compiler:Languages\Japanese.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"
[Types]
Name: "standard"; Description: "標準 / Standard"
Name: "full"; Description: "完全 / Full"
Name: "custom"; Description: "カスタム / Custom"; Flags: iscustom
[Components]
Name: "core"; Description: "AltFactor"; Types: standard full custom; Flags: fixed
Name: "one"; Description: "AviUtl One (x86)"
Name: "two"; Description: "AviUtl2 (x64)"; Types: standard full
Name: "media"; Description: "FFmpeg + FFprobe"; Types: standard full
Name: "speech"; Description: "Whisper (Private Python 3.14 x64)"; Types: standard full; ExtraDiskSpaceRequired: 1000000000
[Registry]
Root: HKCU; Subkey: "Software\AltFactor\One"; ValueType: string; ValueName: "App"; ValueData: "{code:GetFatPluginDirectory}\FAT\AviUtl2FAT.App.exe"; Components: one; Flags: uninsdeletevalue; Check: NormalInstall

[Files]
Source: "desktop.ps1"; Flags: dontcopy
Source: "{tmp}\verified\*"; DestDir: "{code:GetFatPluginDirectory}\FAT\dotnet"; Flags: external recursesubdirs ignoreversion skipifsourcedoesntexist
Source: "core.json"; Flags: dontcopy
Source: "desktop.json"; Flags: dontcopy
#ifdef Offline
Source: "..\work\bundle\*"; DestDir: "{tmp}\speech"; Components: speech; Flags: recursesubdirs deleteafterinstall
Source: "..\work\core.zip"; Flags: dontcopy
Source: "..\work\desktop.zip"; Flags: dontcopy
#endif
Source: "{#SourcePayload}\FAT\runtime\ffmpeg\*"; DestDir: "{code:GetFatPluginDirectory}\FAT\runtime\ffmpeg"; Components: media; Flags: recursesubdirs ignoreversion
Source: "..\one\AltFactor.auf"; DestDir: "{code:OneFolder}"; Components: one; Flags: ignoreversion
Source: "{#SourcePayload}\AviUtl2FAT.aux2"; DestDir: "{code:GetFatPluginDirectory}"; Components: two; Flags: ignoreversion
Source: "{#SourcePayload}\*"; Excludes: "AviUtl2FAT.aux2,\FAT\runtime\ffmpeg\*"; Components: core; DestDir: "{code:GetFatPluginDirectory}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\AltFactor"; Filename: "{code:GetFatPluginDirectory}\FAT\AviUtl2FAT.App.exe"; Check: NormalInstall
Name: "{autoprograms}\AltFactor をアンインストール"; Filename: "{uninstallexe}"; Check: NormalInstall
Name: "{autodesktop}\AltFactor"; Filename: "{code:GetFatPluginDirectory}\FAT\AviUtl2FAT.App.exe"; Tasks: desktopicon; Check: NormalInstall

[Tasks]
Name: "desktopicon"; Description: "デスクトップにショートカットを作成する / Desktop shortcut"; Flags: unchecked

[UninstallDelete]
Type: files; Name: "{code:GetFatPluginDirectory}\FAT\runtime\.speech.lock"
[Code]
var
  PreviousFiles: TStringList;
  SpeechFailed, Committed, PostComplete: Boolean;
  ModelPage: TInputOptionWizardPage;
  PluginPage, OnePage: TInputDirWizardPage;

function NormalInstall: Boolean;
begin
  Result := ExpandConstant('{param:Isolated|0}') <> '1';
end;

procedure CurUninstallStepChanged(Step: TUninstallStep);
var D: String;
begin
  if Step = usUninstall then begin
    D := ExtractFilePath(ExpandConstant('{uninstallexe}'))+'FAT\runtime\python-runtime';
    if FileExists(D+'\.altfactor8') and not DelTree(D,True,True,True) then
      Log('Managed Python in use. Close AltFactor and retry cleanup.');
  end;
end;

function GetRequestedPluginDirectory: String; forward;

procedure InitializeWizard;
begin
  PreviousFiles := TStringList.Create;
  OnePage := CreateInputDirPage(wpSelectComponents, 'AviUtl One', 'aviutl.exe のあるフォルダーを選択 / Select folder with aviutl.exe', '対象のインストール先を一つ指定してください。Choose one location.', False, '');
  OnePage.Add('AviUtl One:');
  OnePage.Values[0] := ExpandConstant('{param:OneDir|{userdesktop}\aviutl}');
  if FileExists(ExpandConstant('{localappdata}\Programs\aviutl\aviutl.exe')) then
    OnePage.Values[0] := ExpandConstant('{param:OneDir|{localappdata}\Programs\aviutl}');
  PluginPage := CreateInputDirPage(OnePage.ID, 'AviUtl2 Plugin フォルダー', 'AviUtl2のPluginフォルダーを指定してください / Select AviUtl2 Plugin folder', 'AltFactorだけをフォルダー内の既存AviUtl2FAT互換サブフォルダーへ配置します。他のプラグインやプロジェクトには変更を加えません。', False, '');
  PluginPage.Add('Plugin フォルダー:');
  if DirExists(ExpandConstant('{commonappdata}\aviutl2\Plugin')) then
    PluginPage.Values[0] := ExpandConstant('{commonappdata}\aviutl2\Plugin')
  else
    PluginPage.Values[0] := ExpandConstant('{userappdata}\aviutl2\Plugin');
  if GetRequestedPluginDirectory <> '' then PluginPage.Values[0] := GetRequestedPluginDirectory;
  ModelPage := CreateInputOptionPage(PluginPage.ID,'Whisper','音声モデル / Model','Download from Hugging Face (optional)',True,False);
  ModelPage.Add('none');
  ModelPage.Add('tiny');
  ModelPage.Add('base');
  ModelPage.Add('small');
  ModelPage.Values[0] := True;
  Log('Wizard ready');
end;

function OneFolder(Param: String): String;
begin
  Result := OnePage.Values[0];
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := ((PageID = ModelPage.ID) and not WizardIsComponentSelected('speech')) or ((PageID = OnePage.ID) and not WizardIsComponentSelected('one')) or
            ((PageID = PluginPage.ID) and not WizardIsComponentSelected('two'));
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if CurPageID = PluginPage.ID then begin
    if (not DirExists(PluginPage.Values[0])) and (not ForceDirectories(PluginPage.Values[0])) then begin
      MsgBox('存在するAviUtl2 Pluginフォルダーを指定してください。Select an existing Plugin folder.', mbError, MB_OK);
      Result := False;
    end;
  end;
end;

function GetRequestedPluginDirectory: String;
begin
  Result := ExpandConstant('{param:PluginDir|}');
  if Result = '' then
    Result := ExpandConstant('{param:PLUGIN_DIR|}');
end;

function SelectAltFactorPluginDirectory(BaseDirectory: String): String;
begin
  { Never move an existing FAT installation. A clean install receives the new name. }
  if DirExists(AddBackslash(BaseDirectory) + 'AviUtl2-AltFactor') then
    Result := AddBackslash(BaseDirectory) + 'AviUtl2-AltFactor'
  else if DirExists(AddBackslash(BaseDirectory) + 'AviUtl2FAT') then
    Result := AddBackslash(BaseDirectory) + 'AviUtl2FAT'
  else
    Result := AddBackslash(BaseDirectory) + 'AviUtl2-AltFactor';
end;

function GetFatPluginDirectory(Param: String): String;
begin
  if (PluginPage <> nil) and not WizardIsComponentSelected('two') then
    Result := WizardDirValue
  else if GetRequestedPluginDirectory <> '' then
    Result := SelectAltFactorPluginDirectory(GetRequestedPluginDirectory)
  else if PluginPage <> nil then
    Result := SelectAltFactorPluginDirectory(PluginPage.Values[0])
  else if DirExists(ExpandConstant('{commonappdata}\aviutl2\Plugin')) then
    Result := SelectAltFactorPluginDirectory(ExpandConstant('{commonappdata}\aviutl2\Plugin'))
  else
    Result := SelectAltFactorPluginDirectory(ExpandConstant('{userappdata}\aviutl2\Plugin'));
end;

procedure RememberFile(Path: String);
var Backup: String;
begin
  if not FileExists(Path) then exit;
  Backup := ExpandConstant('{tmp}\old-')+IntToStr(PreviousFiles.Count);
  if not FileCopy(Path,Backup,True) then RaiseException('Backup failed: '+Path);
  PreviousFiles.Add(Path);
end;

procedure DeinitializeSetup;
var I: Integer;
begin
  if PreviousFiles <> nil then begin
    if not Committed then
      for I := PreviousFiles.Count-1 downto 0 do
        if not FileCopy(ExpandConstant('{tmp}\old-')+IntToStr(I),PreviousFiles[I],False) then
          Log('Restore failed: '+PreviousFiles[I]);
    PreviousFiles.Free;
  end;
end;

function DesktopReady: Boolean;
var D: String; F: TFindRec;
begin
  Log('DesktopReady');
  Result := False;
  D := ExpandConstant('{pf64}\dotnet\shared\Microsoft.WindowsDesktop.App\');
  if FindFirst(D+'10.0.*',F) then try
    repeat
      if (StrToIntDef(Copy(F.Name,6,10),-1)>=16) and (Pos('-',F.Name)=0) and FileExists(D+F.Name+'\PresentationFramework.dll') and
        FileExists(ExpandConstant('{pf64}\dotnet\shared\Microsoft.NETCore.App\')+F.Name+'\coreclr.dll') then begin
        Result := True;
        exit;
      end;
    until not FindNext(F);
  finally
    FindClose(F);
  end;
end;

function BackupSettings(Name: String): Boolean;
var D,B: String; F: TFindRec;
begin
  Log('BackupSettings');
  Result := True;
  D := ExpandConstant('{localappdata}\')+Name+'\';
  B := D+'Backup-RC10-'+GetDateTimeString('yyyymmddhhnnsszzz',#0,#0)+'\';
  if FindFirst(D+'*.json',F) then try
    repeat
      if not ForceDirectories(B) or not FileCopy(D+F.Name,B+F.Name,True) then begin
        Result := False;
        exit;
      end;
    until not FindNext(F);
  finally
    FindClose(F);
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var Code: Integer; Args: String; Free,Total: Cardinal;
begin
  Log('PrepareToInstall');
  Result := '';
  if WizardIsComponentSelected('speech') and not WizardIsComponentSelected('media') then begin
    Result := '音声認識にはFFmpegが必要です / Select FFmpeg for Whisper.'; exit;
  end;
  if WizardIsComponentSelected('one') and not FileExists(AddBackslash(OneFolder(''))+'aviutl.exe') then begin
    Result := 'aviutl.exe が見つかりません / Select AviUtl One folder.'; exit;
  end;
  if GetSpaceOnDisk(ExtractFileDrive(GetFatPluginDirectory(''))+'\',True,Free,Total) and
    ((Free<350) or (WizardIsComponentSelected('speech') and (Free<2500))) then begin
    Result := '容量不足 / Insufficient disk space'; exit;
  end;
  if FileExists(GetFatPluginDirectory('')+'\FAT\AviUtl2FAT.App.exe') then Log('Existing AltFactor detected');
  if NormalInstall and (not BackupSettings('AviUtl2AltFactor') or not BackupSettings('AviUtl2FAT')) then begin
    Result := '設定保存失敗 / Check backup permissions'; exit;
  end;
  if DesktopReady and not DirExists(GetFatPluginDirectory('')+'\FAT\dotnet') then begin Log('Desktop 10 x64 detected'); exit; end;
  ExtractTemporaryFile('desktop.ps1');
  ExtractTemporaryFile('core.json'); ExtractTemporaryFile('desktop.json');
  Args := '-NoProfile -File "'+ExpandConstant('{tmp}\desktop.ps1')+'"';
#ifdef Offline
  ExtractTemporaryFile('core.zip'); ExtractTemporaryFile('desktop.zip');
  Args := Args+' -Offline';
#endif
  if not Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),Args,ExpandConstant('{tmp}'),SW_HIDE,ewWaitUntilTerminated,Code) then Code := -1;
  if (Code<>0) or not FileExists(ExpandConstant('{tmp}\verified\dotnet.exe')) then
    Result := '.NET 10 x64 failed. Check network and %TEMP%\AltFactor-dotnet.log. Retry with offline setup.';
end;

function ExpectedApplicationPath: String;
begin
  Result := ExpandFileName(AddBackslash(GetFatPluginDirectory('')) + 'FAT\AviUtl2FAT.App.exe');
end;

function ShortcutTargetsCurrentApplication(const ShortcutPath: String): Boolean;
var
  Shell, Shortcut: Variant;
  TargetPath: String;
begin
  Result := False;
  if not FileExists(ShortcutPath) then
    exit;
  try
    Shell := CreateOleObject('WScript.Shell');
    Shortcut := Shell.CreateShortcut(ShortcutPath);
    TargetPath := ExpandFileName(Shortcut.TargetPath);
    Result := CompareText(TargetPath, ExpectedApplicationPath) = 0;
  except
    Log('Could not inspect shortcut: ' + ShortcutPath);
  end;
end;

procedure ReplaceLegacyShortcut(const LegacyPath, AltFactorPath: String);
begin
  { Only the canonical old installer shortcut in a standard location is
    considered.  A same-named link is removed only after an AltFactor link is
    present and points to this installation's executable. }
  if not ShortcutTargetsCurrentApplication(LegacyPath) then
    exit;
  if not ShortcutTargetsCurrentApplication(AltFactorPath) then begin
    Log('Keeping legacy shortcut because the new shortcut was not verified: ' + LegacyPath);
    exit;
  end;
  if DeleteFile(LegacyPath) then
    Log('Replaced legacy FAT shortcut: ' + LegacyPath)
  else
    Log('Could not remove legacy FAT shortcut: ' + LegacyPath);
end;

procedure CurStepChanged(CurStep: TSetupStep);
var Code: Integer; Model, BundleArgs: String;
begin
  if CurStep = ssInstall then begin
    if WizardIsComponentSelected('one') then RememberFile(AddBackslash(OneFolder(''))+'AltFactor.auf');
    if WizardIsComponentSelected('two') then RememberFile(GetFatPluginDirectory('')+'\AviUtl2FAT.aux2');
    #include "backup.iss"
  end;
  if CurStep = ssDone then Committed := PostComplete;
  if CurStep = ssPostInstall then begin
    if WizardIsComponentSelected('speech') then begin
      BundleArgs := '';
#ifdef Offline
      BundleArgs := ' -Bundle "'+ExpandConstant('{tmp}\speech')+'"';
#endif
      Model := 'none';
      case ModelPage.SelectedValueIndex of
        1: Model := 'tiny';
        2: Model := 'base';
        3: Model := 'small';
      end;
      if not Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),'-NoProfile -File "'+GetFatPluginDirectory('')+'\FAT\runtime\speech.ps1" -Model '+Model+BundleArgs,ExpandConstant('{sys}'),SW_HIDE,ewWaitUntilTerminated,Code) or (Code<>0) then
      begin
        SpeechFailed := True;
        SuppressibleMsgBox('音声認識は未導入です。Retry setup or run runtime/speech.ps1. Check VC++ x64 and network.',mbError,MB_OK,IDOK);
      end;
    end;
    if NormalInstall then begin
    ReplaceLegacyShortcut(ExpandConstant('{autoprograms}\AviUtl2 AltFactor.lnk'), ExpandConstant('{autoprograms}\AltFactor.lnk'));
    if WizardIsTaskSelected('desktopicon') then
      ReplaceLegacyShortcut(ExpandConstant('{autodesktop}\AviUtl2 AltFactor.lnk'), ExpandConstant('{autodesktop}\AltFactor.lnk'));
    ReplaceLegacyShortcut(ExpandConstant('{autoprograms}\AviUtl2 FAT.lnk'),
      ExpandConstant('{autoprograms}\AltFactor.lnk'));
    if WizardIsTaskSelected('desktopicon') then
      ReplaceLegacyShortcut(ExpandConstant('{autodesktop}\AviUtl2 FAT.lnk'),
        ExpandConstant('{autodesktop}\AltFactor.lnk'));
    end;
    PostComplete := True;
  end;
end;

function GetCustomSetupExitCode: Integer;
begin
  if SpeechFailed then Result := 8 else if PostComplete then Result := 0 else Result := 7;
end;


