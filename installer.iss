; Inno Setup 6.7 Script for PDF NoteMaster Studio
; Produces a single-file Windows installer: installer\PDF_NoteMaster_Setup.exe

#define MyAppName "PDF NoteMaster Studio"
#define MyAppVersion "3.2.0"
#define MyAppPublisher "PDF NoteMaster Studio"
#define MyAppExeName "PDF_NoteMaster.exe"
#define MyAppId "{{8F3B6D2C-4E19-4A87-9C51-2E7B4D9A310F}"
#define MyAppUserModelId "antigravity.pdfnotemaster.studio.3.2"
#define MyAppSourceDir "dist\PDF_NoteMaster_App"

[Setup]
AppId={#MyAppId}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
DisableProgramGroupPage=auto

; Per-user install by default (no UAC needed), with option for All Users
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog commandline

; 64-bit Windows installation
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

; Output installer settings
OutputDir=installer
OutputBaseFilename=PDF_NoteMaster_Setup
SetupIconFile=assets\app_icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}

; Modern Windows 11 adaptive wizard UI
WizardStyle=modern dynamic
WizardImageFile=installer_assets\wizard_banner.bmp
WizardSmallImageFile=installer_assets\wizard_small.png
WizardImageStretch=yes

; Installer executable Windows Explorer metadata (Properties -> Details)
VersionInfoVersion={#MyAppVersion}.0
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}
VersionInfoDescription={#MyAppName} Installer
VersionInfoCompany={#MyAppPublisher}
VersionInfoCopyright=Copyright (c) 2026 {#MyAppPublisher}

; Solid LZMA2 compression for compact single-file installer
Compression=lzma2/max
SolidCompression=yes
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#MyAppSourceDir}\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#MyAppSourceDir}\*"; DestDir: "{app}"; Excludes: "{#MyAppExeName}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"; AppUserModelID: "{#MyAppUserModelId}"; Comment: "Spatial Glassmorphism Multilingual PDF Reader & Note Studio"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\{#MyAppExeName}"; AppUserModelID: "{#MyAppUserModelId}"; Comment: "Spatial Glassmorphism Multilingual PDF Reader & Note Studio"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
const
  WebView2RegKey = 'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}';
  WebView2DownloadUrl = 'https://go.microsoft.com/fwlink/p/?LinkId=2124703';

function IsWebView2Installed(): Boolean;
var
  Version: string;
begin
  Result := False;
  if RegQueryStringValue(HKLM64, WebView2RegKey, 'pv', Version) and (Version <> '') and (Version <> '0.0.0.0') then
    Result := True
  else if RegQueryStringValue(HKLM32, WebView2RegKey, 'pv', Version) and (Version <> '') and (Version <> '0.0.0.0') then
    Result := True
  else if RegQueryStringValue(HKCU, WebView2RegKey, 'pv', Version) and (Version <> '') and (Version <> '0.0.0.0') then
    Result := True;
end;

function InitializeSetup(): Boolean;
var
  ErrorCode: Integer;
begin
  Result := True;
  if (not IsWebView2Installed()) and (not WizardSilent()) then
  begin
    if MsgBox(
      'Microsoft Edge WebView2 Runtime was not detected on this system.' + #13#10 + #13#10 +
      'PDF NoteMaster Studio requires WebView2 Runtime to render its interface.' + #13#10 +
      'Would you like to open the official Microsoft download page now?',
      mbConfirmation, MB_YESNO) = IDYES then
    begin
      ShellExec('open', WebView2DownloadUrl, '', '', SW_SHOWNORMAL, ewNoWait, ErrorCode);
    end;
  end;
end;
