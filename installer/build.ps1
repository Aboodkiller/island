# Builds Island-Setup.exe: a private Python (python-build-standalone) + the island's packages + the island's files,
# packed by Inno Setup. Needs Windows, git, and Inno Setup 6 (choco install innosetup).
#   ./installer/build.ps1 -Version 1.2026.1205.1      -> build/out/Island-Setup.exe
param([string]$Version = "0.0.0")
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$root = Split-Path -Parent $PSScriptRoot
$work = Join-Path $root "build"
if (Test-Path $work) { Remove-Item $work -Recurse -Force }
New-Item -ItemType Directory -Force "$work\dl", "$work\app", "$work\out" | Out-Null

Write-Host "== Python"
$hdr = @{ "User-Agent" = "island-build" }
if ($env:GITHUB_TOKEN) { $hdr.Authorization = "Bearer $env:GITHUB_TOKEN" }
$rel = Invoke-RestMethod "https://api.github.com/repos/astral-sh/python-build-standalone/releases/latest" -Headers $hdr
$asset = $null
foreach ($pat in '^cpython-3\.13\.\d+\+\d+-x86_64-pc-windows-msvc-install_only_stripped\.tar\.gz$',
                 '^cpython-3\.13\.\d+\+\d+-x86_64-pc-windows-msvc-install_only\.tar\.gz$') {
    $asset = $rel.assets | Where-Object { $_.name -match $pat } | Select-Object -First 1
    if ($asset) { break }
}
if (-not $asset) { throw "no Python 3.13 Windows build in $($rel.tag_name)" }
Write-Host "   $($asset.name)"
Invoke-WebRequest $asset.browser_download_url -OutFile "$work\dl\python.tar.gz" -Headers @{ "User-Agent" = "island-build" }
tar -xzf "$work\dl\python.tar.gz" -C $work
if ($LASTEXITCODE) { throw "tar failed" }
$py = "$work\python\python.exe"
& $py --version

Write-Host "== Packages"
$env:PIP_DISABLE_PIP_VERSION_CHECK = "1"
& $py -m pip install --no-cache-dir --no-warn-script-location -r "$root\requirements.txt"
if ($LASTEXITCODE) { throw "pip install failed" }
& $py "$root\check_qt.py"
if ($LASTEXITCODE) { throw "Qt WebEngine is incomplete" }
# everything of Qt the island never loads (3D, QML, charts, ffmpeg, designer, debug packs, other languages) and tkinter:
# about 330 MB unpacked, ~60 MB off the download (installer/trim_qt.py works out what's needed from the DLL imports)
& $py -m pip install --no-cache-dir --no-warn-script-location pefile
if ($LASTEXITCODE) { throw "pip install pefile failed" }
& $py "$PSScriptRoot\trim_qt.py" "$work\python"
if ($LASTEXITCODE) { throw "trim_qt failed" }
& $py -m pip uninstall -y pefile
Get-ChildItem "$work\python" -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force
& $py "$root\check_qt.py"
if ($LASTEXITCODE) { throw "trimming broke Qt WebEngine" }

Write-Host "== Island files"
$files = git -C $root ls-files
if ($LASTEXITCODE) { throw "git ls-files failed" }
foreach ($f in $files) {
    if ($f -like "installer/*" -or $f -like ".github/*" -or $f -like "mac/*" -or $f -eq "island_mac.py" -or $f -eq "requirements-mac.txt") { continue }
    $dst = Join-Path "$work\app" $f
    New-Item -ItemType Directory -Force (Split-Path -Parent $dst) | Out-Null
    Copy-Item (Join-Path $root $f) $dst
}
Copy-Item "$PSScriptRoot\island.ico" "$work\app\island.ico"
if (-not (Test-Path "$work\app\SHARED_COPY")) { throw "SHARED_COPY missing (the installed island wouldn't update itself)" }

Write-Host "== Inno Setup"
$iscc = $null
$c = Get-Command iscc.exe -ErrorAction SilentlyContinue
if ($c) { $iscc = $c.Source }
foreach ($p in "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe", "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe") {
    if (-not $iscc -and (Test-Path $p)) { $iscc = $p }
}
if (-not $iscc) { throw "Inno Setup 6 not found (choco install innosetup)" }
# the "How light?" page's features + RAM numbers come from island_feats.FEATURES (installer/features.iss)
& $py -c "import sys; sys.path.insert(0, sys.argv[1]); import island_feats as f; open(sys.argv[2], 'w', newline='\r\n').write(f.iss_code())" $root "$PSScriptRoot\features.iss"
if ($LASTEXITCODE) { throw "could not write features.iss" }
& $iscc "/DAppVersion=$Version" "/DBuildDir=$work" "$PSScriptRoot\island.iss"
if ($LASTEXITCODE) { throw "ISCC failed" }
$exe = Get-Item "$work\out\Island-Setup.exe"
Write-Host ("== Done: {0} ({1:N0} MB)" -f $exe.FullName, ($exe.Length / 1MB))
