; Island installer (Inno Setup 6). Built by installer/build.ps1, on GitHub by .github/workflows/installer.yml.
; Per-user install (no admin): %LOCALAPPDATA%\Island, with its own Python inside, so nothing else is needed.
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#ifndef BuildDir
  #define BuildDir "..\build"
#endif

[Setup]
AppId={{6F1B2C9E-4D7A-4E1B-9C8F-2A5D3E7B1C40}
AppName=Island
AppVersion={#AppVersion}
AppVerName=Island
AppPublisher=Island
AppPublisherURL=https://github.com/Aboodkiller/island
AppSupportURL=https://github.com/Aboodkiller/island/issues
AppUpdatesURL=https://github.com/Aboodkiller/island/releases
DefaultDirName={localappdata}\Island
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
OutputDir={#BuildDir}\out
OutputBaseFilename=Island-Setup
SetupIconFile=island.ico
UninstallDisplayIcon={app}\island.ico
UninstallDisplayName=Island
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes
#if Ver >= EncodeVer(6,6,0)
WizardStyle=modern dynamic
#else
WizardStyle=modern
#endif
WizardImageFile=wizard-100.bmp,wizard-150.bmp,wizard-200.bmp,wizard-250.bmp
#if Ver >= EncodeVer(6,5,2)
WizardSmallImageFile=small-100.png,small-150.png,small-200.png,small-250.png
#else
WizardSmallImageFile=small-100.bmp,small-150.bmp,small-200.bmp,small-250.bmp
#endif
CloseApplications=no
RestartApplications=no
ShowLanguageDialog=no
UsePreviousTasks=yes

[Messages]
WelcomeLabel1=Island
WelcomeLabel2=A little island at the top of your screen: your day, music with lyrics, timers, water, gym and study, all in one place.%n%nIt brings its own Python, so there's nothing else to install. When it's done, Island Setup asks a few quick questions to make it yours (no AI needed).
FinishedHeadingLabel=Island is ready
FinishedLabel=Island is installed. The first time it starts it opens Island Setup: your city, your week, meals, gym and study, about three minutes.%n%nChange it any time: right-click the island and pick Set up, or open Island Setup from the Start menu.
FinishedLabelNoIcons=Island is installed. The first time it starts it opens Island Setup: your city, your week, meals, gym and study, about three minutes.

[Tasks]
Name: "startup"; Description: "Start Island with Windows"
Name: "desktopicon"; Description: "Shortcut on the desktop"; Flags: unchecked

[Files]
Source: "{#BuildDir}\app\*"; DestDir: "{app}"; Excludes: "\plans\*,__pycache__,*.pyc"; Flags: ignoreversion recursesubdirs createallsubdirs
; your plans are yours: written only when missing, and never removed by the uninstaller
Source: "{#BuildDir}\app\plans\*"; DestDir: "{app}\plans"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "{#BuildDir}\python\*"; DestDir: "{app}\python"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Island"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\island2.py"""; WorkingDir: "{app}"; IconFilename: "{app}\island.ico"; Comment: "Start Island"
Name: "{autoprograms}\Island Setup"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\island_setup.py"""; WorkingDir: "{app}"; IconFilename: "{app}\island.ico"; Comment: "Your city, week, meals, gym and study"
Name: "{autodesktop}\Island"; Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\island2.py"""; WorkingDir: "{app}"; IconFilename: "{app}\island.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\python\python.exe"; Parameters: """{app}\island2.py"" --install-startup"; WorkingDir: "{app}"; Flags: runhidden waituntilterminated; Tasks: startup; StatusMsg: "Adding Island to Windows startup..."
Filename: "{app}\python\python.exe"; Parameters: """{app}\island2.py"" --remove-startup"; WorkingDir: "{app}"; Flags: runhidden waituntilterminated; Tasks: not startup
Filename: "{app}\python\pythonw.exe"; Parameters: """{app}\island2.py"""; WorkingDir: "{app}"; Description: "Start Island now"; Flags: postinstall nowait skipifsilent

[UninstallRun]
Filename: "{app}\python\python.exe"; Parameters: """{app}\island2.py"" --remove-startup"; WorkingDir: "{app}"; Flags: runhidden waituntilterminated; RunOnceId: "IslandRemoveStartup"

[UninstallDelete]
Type: filesandordirs; Name: "{app}\python"
Type: filesandordirs; Name: "{app}\__pycache__"

[Code]
{ Stops every program running from the Island folder (the island, its watchdog, Island Setup, Qt's web processes),
  so files can be replaced or removed. Nothing outside that folder is touched. }
procedure StopIsland();
var
  Dir, Ps, Cmd: String;
  R: Integer;
begin
  Dir := ExpandConstant('{app}');
  if not DirExists(Dir + '\python') then
    exit;
  StringChangeEx(Dir, '''', '''''', True);
  Ps := ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe');
  Cmd := '-NoProfile -ExecutionPolicy Bypass -Command "$d = ''' + Dir + '\''; ' +
         'Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($d, [StringComparison]::OrdinalIgnoreCase) } | ' +
         'ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }; Start-Sleep -Milliseconds 600"';
  Exec(Ps, Cmd, '', SW_HIDE, ewWaitUntilTerminated, R);
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  StopIsland();
  Result := '';
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Dir: String;
begin
  if CurUninstallStep = usUninstall then
    StopIsland();
  if CurUninstallStep = usPostUninstall then
  begin
    Dir := ExpandConstant('{app}');
    if (not UninstallSilent()) and DirExists(Dir) then
      if MsgBox('Also delete your plans and settings?' + #13#10#13#10 +
                'Your week, meals, gym, study plan and everything Island remembered are still in' + #13#10 + Dir + #13#10#13#10 +
                'Choose No to keep them for next time.', mbConfirmation, MB_YESNO or MB_DEFBUTTON2) = IDYES then
        DelTree(Dir, True, True, True);
  end;
end;
