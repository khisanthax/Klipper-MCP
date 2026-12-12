[CmdletBinding()]
param([switch]$SkipRegister, [string]$EnvironmentDirectory = '.venv')
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (!(Test-Path -LiteralPath "$EnvironmentDirectory\Scripts\python.exe")) {
    python -m venv $EnvironmentDirectory
    if ($LASTEXITCODE) { throw 'Failed to create the virtual environment' }
}
$python = (Resolve-Path "$EnvironmentDirectory\Scripts\python.exe").Path
& $python -m pip install --disable-pip-version-check -r requirements.lock
if ($LASTEXITCODE) { throw 'Dependency installation failed' }
& $python -m pip check
if ($LASTEXITCODE) { throw 'Inconsistent dependencies' }
if ($SkipRegister) { return }
if (!(Test-Path -LiteralPath 'local\printers.json') -and !$env:KLIPPER_PROFILES) {
    New-Item -ItemType Directory -Force -Path 'local' | Out-Null
    Copy-Item -LiteralPath 'printers.example.json' -Destination 'local\printers.json'
    Write-Warning 'Replace the example in local\printers.json with your Moonraker profiles.'
}
$homePath = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $env:USERPROFILE '.codex' }
$cfg = Join-Path $homePath 'config.toml'
if (Test-Path -LiteralPath $cfg) {
    Copy-Item -LiteralPath $cfg -Destination "$cfg.bak-klipper-$(Get-Date -Format yyyyMMddHHmmssfff)"
}
$server = Join-Path $PSScriptRoot 'server.py'
$installed = codex mcp get klipper_fleet --json 2>$null
if ($LASTEXITCODE -eq 0) {
    $registration = $installed | ConvertFrom-Json
    if ($registration.transport.command -ne $python -or $registration.transport.args[-1] -ne $server) {
        throw 'Registration points to a different installation. See the relocation procedure in README.md.'
    }
} else {
    codex mcp add klipper_fleet -- $python -B $server
    if ($LASTEXITCODE) { throw 'Codex MCP registration failed' }
}
& $python scripts\timeouts.py $cfg
if ($LASTEXITCODE) { throw 'Could not verify the Codex configuration' }
codex mcp get klipper_fleet
if ($LASTEXITCODE) { throw 'Codex could not load the registration' }
