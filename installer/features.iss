{ made by installer/build.ps1 from island_feats.FEATURES: don't edit by hand }
#define W_base_lite 450
#define W_base_auto 550
#define W_base_full 800
#define FEAT_N 10
#define FEAT_DESK 0

procedure AddFeatures(L: TNewCheckListBox);
begin
  L.AddCheckBox('Desktop widgets: clock, weather and music on your wallpaper', '+250 MB', 0, True, True, False, False, nil);
  L.AddCheckBox('Live music bars: bars that move with your music', '+25 MB', 0, True, True, False, False, nil);
  L.AddCheckBox('Album cover backdrop: the song''s cover, blurred behind the island', '+25 MB', 0, True, True, False, False, nil);
  L.AddCheckBox('Lyrics: synced lyrics for the song that''s playing', '+15 MB', 0, True, True, False, False, nil);
  L.AddCheckBox('Animations and glow: springy motion, rolling numbers, mouse glow', '+10 MB', 0, True, True, False, False, nil);
  L.AddCheckBox('Island buddy: the little orb that reacts to you', '+5 MB', 0, True, True, False, False, nil);
  L.AddCheckBox('Screen time: time per app, per day (never leaves the PC)', '+5 MB', 0, True, True, False, False, nil);
  L.AddCheckBox('Clipboard history: what you copied, searchable', '+5 MB', 0, True, True, False, False, nil);
  L.AddCheckBox('Mouse and keyboard battery: 2.4 GHz dongles', '+5 MB', 0, True, True, False, False, nil);
  L.AddCheckBox('12-week heatmap: your streak, day by day', '+2 MB', 0, True, True, False, False, nil);
end;

function FeatMB(I: Integer; Lite: Boolean): Integer;
begin
  Result := 0;
  case I of
    0: if Lite then Result := 100 else Result := 250;
    1: if Lite then Result := 25 else Result := 25;
    2: if Lite then Result := 25 else Result := 25;
    3: if Lite then Result := 15 else Result := 15;
    4: if Lite then Result := 10 else Result := 10;
    5: if Lite then Result := 5 else Result := 5;
    6: if Lite then Result := 5 else Result := 5;
    7: if Lite then Result := 5 else Result := 5;
    8: if Lite then Result := 5 else Result := 5;
    9: if Lite then Result := 2 else Result := 2;
  end;
end;

function FeatJson(I: Integer; IsOn: Boolean): String;
begin
  Result := '';
  case I of
    0: if IsOn then Result := '"desk": true' else Result := '"desk": false';
    1: if IsOn then Result := '"viz": true' else Result := '"viz": false';
    2: if IsOn then Result := '"artbg": true' else Result := '"artbg": false';
    3: if IsOn then Result := '"lyrics": "pill"' else Result := '"lyrics": "off"';
    4: if IsOn then Result := '"motion": "springy", "glow": true, "digits": true, "rim": true, "squig": true' else Result := '"motion": "calm", "glow": false, "breathe": false, "digits": false, "rim": false, "squig": false';
    5: if IsOn then Result := '"buddy": "orb"' else Result := '"buddy": "off"';
    6: if IsOn then Result := '"screen": true' else Result := '"screen": false';
    7: if IsOn then Result := '"clips": true' else Result := '"clips": false';
    8: if IsOn then Result := '"devbat": true' else Result := '"devbat": false';
    9: if IsOn then Result := '"heatmap": true' else Result := '"heatmap": false';
  end;
end;

function TeryJson(): String;
begin
  Result := '"prayer": false, "adhkar": false, "brief": false, "recap": false, "bedtime": "off", "stretch": false, "checkin": false, "guard": false, "next_nudge": false, "block": false, "heatmap": false, "welcomed": true';
end;
