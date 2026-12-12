[CmdletBinding()]
param([switch]$SkipRegister, [string]$EnvironmentDirectory = '.venv', [switch]$Codex)
$ErrorActionPreference = 'Stop'
$arguments = @('--environment', $EnvironmentDirectory)
if ($SkipRegister) { $arguments += '--skip-register' }
elseif ($Codex) { $arguments += @('register','--clients','codex') }
Push-Location -LiteralPath $PSScriptRoot
try {
    & python install.py @arguments
    if ($LASTEXITCODE) { throw 'Klipper MCP setup did not complete' }
} finally {
    Pop-Location
}
