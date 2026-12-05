# Runs the real installer on screen (not silent), screenshots every page, the island and Island Setup afterwards,
# then removes it again. Pictures go to build/smoke/ (published with the test logs). Never fails the build.
param([string]$Exe = "build\out\Island-Setup.exe", [string]$Dir = "C:\IslandShot")
$ErrorActionPreference = "Continue"
$out = Join-Path (Split-Path -Parent $PSScriptRoot) "build\smoke"
New-Item -ItemType Directory -Force $out | Out-Null
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$ws = New-Object -ComObject WScript.Shell

function Shot([string]$name) {
    $b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size)
    $bmp.Save((Join-Path $out "$name.png"), [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    Write-Host "shot $name ($($b.Width)x$($b.Height))"
}

function Stop-Shot {
    Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($Dir, [StringComparison]::OrdinalIgnoreCase) } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
}

(New-Object -ComObject Shell.Application).MinimizeAll()    # a clean desktop behind the installer
Start-Sleep -Seconds 2
$p = Start-Process $Exe -ArgumentList "/DIR=`"$Dir`"" -PassThru
Start-Sleep -Seconds 8
$n = 0
for ($i = 0; $i -lt 40 -and -not $p.HasExited; $i++) {
    $null = $ws.AppActivate("Setup - Island")
    Start-Sleep -Milliseconds 700
    $n++
    Shot ("wizard-{0:D2}" -f $n)
    $ws.SendKeys("{ENTER}")              # Next / Install / Finish (does nothing while it installs)
    Start-Sleep -Seconds 4
}
Write-Host "installer closed: $($p.HasExited)"
Start-Sleep -Seconds 25                   # Finish starts the island; a fresh copy opens Island Setup
Shot "after-01-island-and-setup"
$null = $ws.AppActivate("Island Setup")
Start-Sleep -Seconds 2
Shot "after-02-setup"
# a sample student's answers through Setup's own savers, then Setup closes and the island shows the day
$py = Join-Path $Dir "python\python.exe"
& $py (Join-Path $PSScriptRoot "fill_sample.py") $Dir *> (Join-Path $out "fill_sample.log")
Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match "island_setup\.py" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 6
Shot "after-03-island"
& $py (Join-Path $PSScriptRoot "fill_sample.py") $Dir --open *>> (Join-Path $out "fill_sample.log")
Start-Sleep -Seconds 3
Shot "after-04-panel"
Stop-Shot
Start-Sleep -Seconds 3
$u = Join-Path $Dir "unins000.exe"
if (Test-Path $u) { Start-Process $u -ArgumentList "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART" -Wait | Out-Null }
exit 0
