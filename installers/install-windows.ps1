# PartyGrid LAN installer for Windows 10/11 with Windows Package Manager.
# Run from a normal user account. Only Git and Python are installed if missing.
$ErrorActionPreference = 'Stop'
$base = Join-Path $env:LOCALAPPDATA 'PartyGridLAN'
$repo = Join-Path $base 'repo'
$bin = Join-Path $base 'bin'
$command = Join-Path $bin 'partygrid.cmd'
$url = 'https://github.com/Samandar962571/partygrid.git'

function Refresh-Path {
    $machine = [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $user = [Environment]::GetEnvironmentVariable('Path', 'User')
    $env:Path = [Environment]::ExpandEnvironmentVariables("$machine;$user;$env:Path")
}
function Find-Git {
    $candidates = @()
    $found = Get-Command git.exe -ErrorAction SilentlyContinue
    if ($found) { $candidates += $found.Source }
    $candidates += Join-Path $env:ProgramFiles 'Git\cmd\git.exe'
    $candidates += Join-Path $env:LOCALAPPDATA 'Programs\Git\cmd\git.exe'
    foreach ($file in $candidates) {
        if ($file -and (Test-Path $file -PathType Leaf)) { return $file }
    }
    return $null
}
function Find-Python {
    $probe = 'import sys; print(sys.executable if sys.version_info >= (3,10) else "")'
    $py = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($py) {
        try {
            $result = & $py.Source -3 -c $probe 2>$null | Select-Object -Last 1
            if (($LASTEXITCODE -eq 0) -and $result -and (Test-Path $result -PathType Leaf)) { return $result }
        } catch {}
    }
    $candidates = @()
    $found = Get-Command python.exe -ErrorAction SilentlyContinue
    if ($found -and $found.Source -notlike '*\WindowsApps\*') { $candidates += $found.Source }
    $candidates += Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe'
    $candidates += Join-Path $env:ProgramFiles 'Python312\python.exe'
    foreach ($file in $candidates) {
        if (-not $file -or -not (Test-Path $file -PathType Leaf)) { continue }
        try {
            $result = & $file -c $probe 2>$null | Select-Object -Last 1
            if (($LASTEXITCODE -eq 0) -and $result -and (Test-Path $result -PathType Leaf)) { return $result }
        } catch {}
    }
    return $null
}
function Install-Package([string] $id) {
    $winget = Get-Command winget.exe -ErrorAction SilentlyContinue
    if (-not $winget) {
        throw 'WinGet is missing. Install/update Microsoft App Installer, or install Git and Python manually, then rerun.'
    }
    Write-Host "Installing $id using Windows Package Manager..."
    & $winget.Source install --id $id --exact --source winget --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { Write-Warning "WinGet returned $LASTEXITCODE. Checking installed files." }
    Refresh-Path
}

if ((Test-Path $command) -and -not (Select-String -Path $command -SimpleMatch 'PartyGrid LAN managed launcher' -Quiet)) {
    throw 'Another partygrid.cmd already exists at the install location. No changes made.'
}
Refresh-Path
$git = Find-Git
if (-not $git) { Install-Package 'Git.Git'; $git = Find-Git }
if (-not $git) { throw 'Git installation not detected. Open a new CMD and retry.' }
$python = Find-Python
if (-not $python) { Install-Package 'Python.Python.3.12'; $python = Find-Python }
if (-not $python) { throw 'Python 3.10+ not detected. Open a new CMD and retry.' }

New-Item -ItemType Directory -Force -Path $base,$bin | Out-Null
if (-not (Test-Path $repo)) {
    & $git clone --depth 1 --branch main $url $repo
    if ($LASTEXITCODE -ne 0) { throw 'Git clone failed. Check the connection and retry.' }
} else {
    $remote = & $git -C $repo remote get-url origin
    if ($LASTEXITCODE -ne 0 -or $remote -ne $url) { throw 'Unexpected existing repository. No files overwritten.' }
}
if (-not (Test-Path (Join-Path $repo 'installers\launcher.py'))) {
    throw 'Installers not found on main. Merge the installer pull request first.'
}
if (-not (Test-Path (Join-Path $repo 'server.py'))) { throw 'PartyGrid server files missing.' }
Copy-Item (Join-Path $repo 'installers\launcher.py') (Join-Path $base 'launcher.py') -Force
@{git=$git} | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $base 'config.json') -Encoding UTF8
# Keep the user PATH intact; prepend only our user-level bin directory.
$parts = @(([Environment]::GetEnvironmentVariable('Path','User') -split ';') | Where-Object { $_ -and $_.TrimEnd('\') -ne $bin.TrimEnd('\') })
[Environment]::SetEnvironmentVariable('Path', ((@($bin) + $parts) -join ';'), 'User')
# CMD expands LOCALAPPDATA consistently; quote executable and file paths.
$lines = @('@echo off', 'rem PartyGrid LAN managed launcher', ('"{0}" "%LOCALAPPDATA%\PartyGridLAN\launcher.py" %*' -f $python))
$lines | Set-Content -LiteralPath $command -Encoding Default
Write-Host ''
Write-Host 'Setup complete! Close CMD, open a new CMD, and type: partygrid'
Write-Host 'Same command again = stop. Optional: partygrid status / partygrid update'
Write-Host 'If Windows Firewall asks, allow only the trusted Private network, not Public.'
