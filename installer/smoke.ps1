# Installs Island-Setup.exe silently into a test folder, checks the island really starts, then uninstalls it.
# Logs go to build/smoke/. Used by .github/workflows/installer.yml.
param([string]$Exe = "build\out\Island-Setup.exe", [string]$Dir = "C:\IslandTest")
$ErrorActionPreference = "Stop"
$logs = Join-Path (Split-Path -Parent $PSScriptRoot) "build\smoke"
New-Item -ItemType Directory -Force $logs | Out-Null

function Stop-Island {
    Get-CimInstance Win32_Process | Where-Object { $_.ExecutablePath -and $_.ExecutablePath.StartsWith($Dir, [StringComparison]::OrdinalIgnoreCase) } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Start-Sleep -Seconds 2
}

Write-Host "== Install"
$p = Start-Process $Exe -ArgumentList "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/DIR=`"$Dir`"", "/MERGETASKS=`"!startup`"", "/LOG=`"$logs\install.log`"" -Wait -PassThru
if ($p.ExitCode) { throw "installer exit code $($p.ExitCode)" }
foreach ($f in "python\python.exe", "python\pythonw.exe", "island2.py", "island_setup.py", "island_setup_page.py", "ui.html",
               "SHARED_COPY", "plans\health.json", "plans\study.json", "fonts\Geist-Variable.woff2", "island.ico", "unins000.exe") {
    if (-not (Test-Path (Join-Path $Dir $f))) { throw "missing after install: $f" }
}
$py = Join-Path $Dir "python\python.exe"
$pyw = Join-Path $Dir "python\pythonw.exe"

Write-Host "== Qt WebEngine"
& $py (Join-Path $Dir "check_qt.py") *> "$logs\check_qt.log"
$rc = $LASTEXITCODE
Get-Content "$logs\check_qt.log"
if ($rc) { throw "check_qt failed" }

Write-Host "== Island Setup self-test (data + the real page)"
& $py (Join-Path $Dir "island_setup.py") --selftest-ui *> "$logs\setup_selftest.log"
$rc = $LASTEXITCODE
Get-Content "$logs\setup_selftest.log" | Select-String -NotMatch "^\[" | Select-Object -Last 15
Stop-Island
if ($rc) { throw "island_setup --selftest-ui failed" }

Write-Host "== The island starts (fresh copy -> opens Island Setup by itself)"
Start-Process $pyw -ArgumentList "`"$(Join-Path $Dir 'island2.py')`"", "--no-watchdog" -WorkingDirectory $Dir | Out-Null
$log = Join-Path $Dir "island.log"
$ready = $false
for ($i = 0; $i -lt 60; $i++) {
    Start-Sleep -Seconds 2
    if ((Test-Path $log) -and (Select-String -Path $log -Pattern "ui ready \(bridge" -Quiet)) { $ready = $true; break }
}
Start-Sleep -Seconds 8
if (Test-Path $log) { Copy-Item $log "$logs\island.log" }
Stop-Island
if (Test-Path "$logs\island.log") { Get-Content "$logs\island.log" | Select-Object -Last 40 }
if (-not $ready) { throw "the island never got to 'ui ready'" }
if (-not (Select-String -Path "$logs\island.log" -Pattern "setup: opened" -Quiet)) { throw "a fresh copy didn't open Island Setup" }
$tb = Select-String -Path "$logs\island.log" -Pattern "Traceback" -SimpleMatch
if ($tb) { Write-Warning "island.log has $($tb.Count) traceback(s), see the log" }

Write-Host "== RAM per feature (installer/measure.py)"
& $py (Join-Path $PSScriptRoot "measure.py") $Dir "$logs\measure.json" *> "$logs\measure.log"
Get-Content "$logs\measure.log" | Select-Object -Last 20
if ($LASTEXITCODE) { Write-Warning "measure.py failed (see measure.log)" }
Stop-Island

Write-Host "== Uninstall (silent: keeps plans)"
Start-Process (Join-Path $Dir "unins000.exe") -ArgumentList "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART" -Wait | Out-Null
for ($i = 0; $i -lt 60 -and (Test-Path (Join-Path $Dir "python")); $i++) { Start-Sleep -Seconds 2 }
if (Test-Path (Join-Path $Dir "python")) { throw "uninstall left the python folder" }
if (Test-Path (Join-Path $Dir "island2.py")) { throw "uninstall left island2.py" }
if (-not (Test-Path (Join-Path $Dir "plans\health.json"))) { throw "uninstall removed the plans" }
Write-Host "== Smoke test passed"
