#define AppName "AltFactor"
#ifndef AppVersion
  #define AppVersion "2.0.6-RC3"
#endif
#ifndef NumericVersion
#define NumericVersion "2.0.6.0"
#endif
#define AppPublisher "AltFactor Project"
#ifndef SourcePayload
  #define SourcePayload "..\\dist\\AltFactor-2.0.6-RC3-x64\\Plugin\\AviUtl2FAT"
#endif

[Setup]
AppId={{B643E3A4-3B64-4D1E-8C5F-6D908BDBA100}
AppName=AltFactor RC3 Trial
AppVersion=V2.0.6 RC3
AppPublisher={#AppPublisher}
VersionInfoCompany={#AppPublisher}
VersionInfoDescription={#AppName} Installer
VersionInfoProductName={#AppName}
VersionInfoVersion={#NumericVersion}
VersionInfoProductVersion={#NumericVersion}
VersionInfoProductTextVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\AltFactor
DisableProgramGroupPage=yes
OutputDir=..\evidence
OutputBaseFilename=AltFactor-Setup-{#AppVersion}-x64
#ifdef SignToolName
SignTool={#SignToolName}
#endif
Compression=lzma2/fast
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
UninstallFilesDir={code:GetFatPluginDirectory}
UninstallDisplayName={#AppName}
UninstallDisplayIcon={code:GetFatPluginDirectory}\FAT\AviUtl2FAT.App.exe
LicenseFile=..\LICENSE
InfoBeforeFile=..\QUICKSTART.md

[Types]
Name: "custom"; Description: "カスタム"; Flags: iscustom
[Components]
Name: "core"; Description: "AltFactor 本体"; Types: custom; Flags: fixed
Name: "one"; Description: "AviUtl One (x86)"
Name: "two"; Description: "AviUtl2 (x64)"; Types: custom

[Registry]
Root: HKCU; Subkey: "Software\AltFactor\RC3Trial"; ValueType: string; ValueName: "App"; ValueData: "{code:GetFatPluginDirectory}\FAT\AviUtl2FAT.App.exe"; Components: one; Flags: uninsdeletevalue

[Files]
Source: "..\one\AltFactor.auf"; DestDir: "{code:OneFolder}"; Components: one; Flags: ignoreversion
Source: "{#SourcePayload}\AviUtl2FAT.aux2"; DestDir: "{code:GetFatPluginDirectory}"; Components: two; Flags: ignoreversion
Source: "{#SourcePayload}\*"; Excludes: "AviUtl2FAT.aux2"; Components: core; DestDir: "{code:GetFatPluginDirectory}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{app}\links\AltFactor"; Filename: "{code:GetFatPluginDirectory}\FAT\AviUtl2FAT.App.exe"
Name: "{app}\links\AltFactor をアンインストール"; Filename: "{uninstallexe}"
Name: "{app}\desktop\AltFactor"; Filename: "{code:GetFatPluginDirectory}\FAT\AviUtl2FAT.App.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "デスクトップにショートカットを作成する"; Flags: unchecked

[Code]
var
  PluginPage, OnePage: TInputDirWizardPage;

procedure InitializeWizard;
begin
  OnePage := CreateInputDirPage(wpSelectComponents, 'AviUtl One', 'aviutl.exe のあるフォルダーを選択', '対象のインストール先を一つ指定してください。', False, '');
  OnePage.Add('AviUtl One:');
  OnePage.Values[0] := ExpandConstant('{param:OneDir|{userdesktop}\aviutl}');
  PluginPage := CreateInputDirPage(OnePage.ID, 'AviUtl2 Plugin フォルダー', 'AviUtl2のPluginフォルダーを指定してください', 'AltFactorだけをフォルダー内の既存AviUtl2FAT互換サブフォルダーへ配置します。他のプラグインやプロジェクトには変更を加えません。', False, '');
  PluginPage.Add('Plugin フォルダー:');
  if DirExists(ExpandConstant('{commonappdata}\aviutl2\Plugin')) then
    PluginPage.Values[0] := ExpandConstant('{commonappdata}\aviutl2\Plugin')
  else
    PluginPage.Values[0] := ExpandConstant('{userappdata}\aviutl2\Plugin');
end;

function OneFolder(Param: String): String;
begin
  Result := OnePage.Values[0];
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  Result := ((PageID = OnePage.ID) and not WizardIsComponentSelected('one')) or
            ((PageID = PluginPage.ID) and not WizardIsComponentSelected('two'));
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := '';
  if WizardIsComponentSelected('one') and not FileExists(AddBackslash(OneFolder('')) + 'aviutl.exe') then
    Result := 'aviutl.exe が見つかりません。';
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if CurPageID = PluginPage.ID then begin
    if not DirExists(PluginPage.Values[0]) then begin
      MsgBox('存在するAviUtl2 Pluginフォルダーを指定してください。', mbError, MB_OK);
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
begin
  if CurStep = ssPostInstall then begin
    ReplaceLegacyShortcut(ExpandConstant('{app}\links\AviUtl2 AltFactor.lnk'), ExpandConstant('{app}\links\AltFactor.lnk'));
    if WizardIsTaskSelected('desktopicon') then
      ReplaceLegacyShortcut(ExpandConstant('{app}\desktop\AviUtl2 AltFactor.lnk'), ExpandConstant('{app}\desktop\AltFactor.lnk'));
    ReplaceLegacyShortcut(ExpandConstant('{app}\links\AviUtl2 FAT.lnk'),
      ExpandConstant('{app}\links\AltFactor.lnk'));
    if WizardIsTaskSelected('desktopicon') then
      ReplaceLegacyShortcut(ExpandConstant('{app}\desktop\AviUtl2 FAT.lnk'),
        ExpandConstant('{app}\desktop\AltFactor.lnk'));
  end;
end;

