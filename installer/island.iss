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
DisableWelcomePage=no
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
; always dark, like the island itself (dynamic followed Windows: light on light-mode PCs)
WizardStyle=modern dark includetitlebar hidebevels
#else
WizardStyle=modern
#endif
WizardSizePercent=120,130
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
{ ---------------------------------------------------------------- "How light?" page
  Lite / Balanced / Full, then every feature with the RAM it adds (features.iss, made from island_feats.FEATURES).
  Lite only drops the heavy things; the small ones stay on. The choice goes into install_choices.json, which the
  island folds into island_settings.json on its next start. /MODE=lite|balanced|full for silent installs. }
#include "features.iss"

type
  TMemoryStatusEx = record
    dwLength: Cardinal;
    dwMemoryLoad: Cardinal;
    ullTotalPhys: Int64;
    ullAvailPhys: Int64;
    ullTotalPageFile: Int64;
    ullAvailPageFile: Int64;
    ullTotalVirtual: Int64;
    ullAvailVirtual: Int64;
    ullAvailExtendedVirtual: Int64;
  end;

function GlobalMemoryStatusEx(var Buf: TMemoryStatusEx): Boolean;
  external 'GlobalMemoryStatusEx@kernel32.dll stdcall';

var
  EditionPage: TWizardPage;
  RbEverything, RbTery: TNewRadioButton;
  LightPage: TWizardPage;
  RbLite, RbBal, RbFull, RbKeep: TNewRadioButton;
  Feats: TNewCheckListBox;
  LbTotal, LbPc: TNewStaticText;
  PcGB: Integer;

function PcRamGB(): Integer;
var
  M: TMemoryStatusEx;
begin
  Result := 0;
  M.dwLength := 64;                                         { the record's size: 2 x 4 + 7 x 8 bytes }
  if GlobalMemoryStatusEx(M) then
    Result := Round(M.ullTotalPhys / 1073741824.0);
end;

function ModeKey(): String;
begin
  if RbLite.Checked then Result := 'lite'
  else if RbFull.Checked then Result := 'full'
  else Result := 'auto';
end;

function GB1(MB: Integer): String;
begin
  Result := Format('%d.%d', [(MB + 50) div 1000, ((MB + 50) mod 1000) div 100]);
end;

function PresetMB(Base: Integer; Lite, Desk: Boolean): Integer;
var
  I: Integer;
begin
  Result := Base;
  for I := 0 to {#FEAT_N} - 1 do
    if Desk or (I <> {#FEAT_DESK}) then
      Result := Result + FeatMB(I, Lite);
end;

function EstimateMB(): Integer;
var
  I: Integer;
begin
  if RbLite.Checked then Result := {#W_base_lite}
  else if RbFull.Checked then Result := {#W_base_full}
  else Result := {#W_base_auto};
  for I := 0 to {#FEAT_N} - 1 do
    if Feats.Checked[I] then
      Result := Result + FeatMB(I, RbLite.Checked);
end;

procedure UpdateTotal();
var
  MB: Integer;
begin
  Feats.ItemSubItem[{#FEAT_DESK}] := Format('+%d MB', [FeatMB({#FEAT_DESK}, RbLite.Checked)]);
  if RbKeep.Visible and RbKeep.Checked then begin
    LbTotal.Caption := 'Your current Island settings stay as they are.';
    exit;
  end;
  MB := EstimateMB();
  LbTotal.Caption := 'Island will use about ' + GB1(MB) + ' GB of RAM';
  if PcGB > 0 then
    LbTotal.Caption := LbTotal.Caption + Format('  (%d%% of this PC''s %d GB)', [(MB * 100 + PcGB * 512) div (PcGB * 1024), PcGB]);
end;

procedure PresetClick(Sender: TObject);
var
  Keep: Boolean;
begin
  Keep := RbKeep.Visible and RbKeep.Checked;
  Feats.Enabled := not Keep;
  if not Keep then
    Feats.Checked[{#FEAT_DESK}] := not RbLite.Checked;       { Lite: no desktop widgets; the small things stay on }
  UpdateTotal();
end;

procedure FeatClick(Sender: TObject);
begin
  UpdateTotal();
end;

function AddRadio(Caption: String): TNewRadioButton;
begin
  Result := TNewRadioButton.Create(LightPage);
  Result.Parent := LightPage.Surface;
  Result.Caption := Caption;
  Result.Width := LightPage.SurfaceWidth;
  Result.Height := ScaleY(17);
  Result.OnClick := @PresetClick;
end;

procedure Relayout();
var
  Y: Integer;
begin
  Y := ScaleY(20);
  RbKeep.Top := Y;
  if RbKeep.Visible then Y := Y + ScaleY(21);
  RbLite.Top := Y;
  RbBal.Top := Y + ScaleY(21);
  RbFull.Top := Y + ScaleY(42);
  Feats.Top := Y + ScaleY(68);
  Feats.Height := ScaleY(19) * {#FEAT_N} + ScaleY(8);          { just the rows, no empty box under them }
  if Feats.Top + Feats.Height > LightPage.SurfaceHeight - ScaleY(28) then
    Feats.Height := LightPage.SurfaceHeight - ScaleY(28) - Feats.Top;
  LbTotal.Top := Feats.Top + Feats.Height + ScaleY(10);
end;

function EditionRadio(Caption, Sub: String; Top: Integer): TNewRadioButton;
var
  L: TNewStaticText;
begin
  Result := TNewRadioButton.Create(EditionPage);
  Result.Parent := EditionPage.Surface;
  Result.Caption := Caption;
  Result.Font.Style := [fsBold];
  Result.Top := Top;
  Result.Width := EditionPage.SurfaceWidth;
  Result.Height := ScaleY(18);
  L := TNewStaticText.Create(EditionPage);
  L.Parent := EditionPage.Surface;
  L.Caption := Sub;
  L.Top := Top + ScaleY(20);
  L.Left := ScaleX(18);
  L.Width := EditionPage.SurfaceWidth - ScaleX(18);
  L.AutoSize := False;
  L.WordWrap := True;
  L.Height := ScaleY(32);
end;

procedure InitializeWizard();
var
  Mode: String;
begin
  PcGB := PcRamGB();
  { r76: Everything, or Tery (just the player, a clock, timers and the dashboard) }
  EditionPage := CreateCustomPage(wpSelectTasks, 'Which Island?', 'You can switch later in Island Setup (Speed & RAM).');
  RbEverything := EditionRadio('Everything',
    'Your day, classes, study, gym, meals and prayer times, plus the music player, a clock, timers and the dashboard.', ScaleY(8));
  RbTery := EditionRadio('Tery',
    'Just the music player, a big clock, timers and the dashboard. No planner, no reminders.', ScaleY(68));
  if Lowercase(ExpandConstant('{param:EDITION|}')) = 'tery' then RbTery.Checked := True else RbEverything.Checked := True;
  LightPage := CreateCustomPage(EditionPage.ID, 'How light should Island be?',
    'RAM each thing adds (about, after a few hours of use). Untick anything you don''t want; change it any time in Island Setup.');
  LbPc := TNewStaticText.Create(LightPage);
  LbPc.Parent := LightPage.Surface;
  if PcGB > 0 then LbPc.Caption := Format('This PC has %d GB of RAM.', [PcGB]) else LbPc.Caption := '';
  RbKeep := AddRadio('Keep my current settings (Island is already on this PC)');
  RbKeep.Visible := False;
  RbLite := AddRadio(Format('Lite: for 8-16 GB laptops. Lighter engine, no desktop widgets  (about %s GB)', [GB1(PresetMB({#W_base_lite}, True, False))]));
  RbBal := AddRadio(Format('Balanced: everything, sized for this PC  (about %s GB)', [GB1(PresetMB({#W_base_auto}, False, True))]));
  RbFull := AddRadio(Format('Full: everything, and the player kept loaded so it pops out instantly  (about %s GB)', [GB1(PresetMB({#W_base_full}, False, True))]));
  Feats := TNewCheckListBox.Create(LightPage);
  Feats.Parent := LightPage.Surface;
  Feats.Left := 0;
  Feats.Width := LightPage.SurfaceWidth;
  AddFeatures(Feats);
  Feats.OnClickCheck := @FeatClick;
  LbTotal := TNewStaticText.Create(LightPage);
  LbTotal.Parent := LightPage.Surface;
  LbTotal.Font.Style := [fsBold];
  LbTotal.Width := LightPage.SurfaceWidth;
  Relayout();
  Mode := Lowercase(ExpandConstant('{param:MODE|}'));
  if Mode = 'lite' then RbLite.Checked := True
  else if Mode = 'full' then RbFull.Checked := True
  else if Mode = 'balanced' then RbBal.Checked := True
  else if (PcGB > 0) and (PcGB <= 16) then RbLite.Checked := True
  else if PcGB >= 32 then RbFull.Checked := True
  else RbBal.Checked := True;
  PresetClick(nil);
end;

function ShouldSkipPage(PageID: Integer): Boolean;
begin
  { an update: the edition stays as it is (switch it in Island Setup) }
  Result := False;
  if PageID = EditionPage.ID then Result := FileExists(ExpandConstant('{app}\island_settings.json'));
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if (CurPageID = wpFinished) and RbTery.Checked then
    WizardForm.FinishedLabel.Caption := 'Island (Tery) is installed: the music player, a big clock and timers at the top of your screen.' + #13#10#13#10 +
      'Click the island for the player and timers; right-click it for the dashboard.';
  if (CurPageID = LightPage.ID) and FileExists(ExpandConstant('{app}\island_settings.json')) and not RbKeep.Visible then begin
    RbKeep.Visible := True;                                  { an update: keeping what's there is the default }
    RbKeep.Checked := True;
    Relayout();
    PresetClick(nil);
  end;
end;

procedure WriteChoices();
var
  J: String;
  I: Integer;
begin
  J := '{"ram_mode": "' + ModeKey() + '"';
  for I := 0 to {#FEAT_N} - 1 do
    J := J + ', ' + FeatJson(I, Feats.Checked[I]);
  if RbTery.Checked and not ShouldSkipPage(EditionPage.ID) then
    J := J + ', "profile": "tery", ' + TeryJson();
  SaveStringToFile(ExpandConstant('{app}\install_choices.json'), J + '}', False);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then begin
    if RbKeep.Visible and RbKeep.Checked then exit;
    { silent update without /MODE: leave the settings alone }
    if WizardSilent() and (ExpandConstant('{param:MODE|}') = '') and FileExists(ExpandConstant('{app}\island_settings.json')) then exit;
    WriteChoices();
  end;
end;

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
