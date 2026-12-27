# Thin wrapper for Windows PowerShell: runs install.py with whichever Python 3 is available.
# Usage: powershell -ExecutionPolicy Bypass -File install\install.ps1 [--dry-run] [verify|uninstall|list]
# NOTE: written but not executed by the author (no Windows host). Report problems in an issue.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$py = $null
foreach ($c in @("python", "py")) {
    if (Get-Command $c -ErrorAction SilentlyContinue) { $py = $c; break }
}
if (-not $py) {
    Write-Error "Python 3.9+ is required. Install it from python.org, then run again."
    exit 1
}
if ($py -eq "py") { & py -3 "$here\install.py" @args } else { & python "$here\install.py" @args }
exit $LASTEXITCODE
