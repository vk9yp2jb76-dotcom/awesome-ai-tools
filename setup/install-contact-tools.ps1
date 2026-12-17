# Windows setup for OpenEnrich, Open Hunter and Reacher.
# Review before running. No API keys, customer records, or outbound mail are needed.
# Prerequisites: Node.js/npm, Python 3.10+ with uv (or pipx), Git, Docker Desktop.
# Optional: Codex CLI for the OpenEnrich local MCP connection.
$ErrorActionPreference = 'Stop'
function Available($name) { return [bool](Get-Command $name -ErrorAction SilentlyContinue) }
function Invoke-Step($label, [scriptblock]$action) {
  Write-Host "`n=== $label ==="
  try { & $action; if ($LASTEXITCODE -ne 0) { throw "Exit code $LASTEXITCODE" } }
  catch { Write-Warning "$label failed: $_" }
}
if (Available 'npm.cmd') {
  Invoke-Step 'OpenEnrich and MCP' { npm.cmd install -g openenrich openenrich-mcp }
} else { Write-Warning 'Install Node.js LTS from https://nodejs.org/ and rerun.' }
if (Available 'uv') {
  Invoke-Step 'Open Hunter' { uv tool install 'git+https://github.com/Sebastianrodaaa/open-hunter' }
} elseif (Available 'pipx') {
  Invoke-Step 'Open Hunter' { pipx install 'git+https://github.com/Sebastianrodaaa/open-hunter' }
} else { Write-Warning 'Install uv or pipx with Python 3.10+ and Git, then rerun.' }
if (Available 'open-hunter') {
  Invoke-Step 'Open Hunter public datasets' { open-hunter data update }
  Invoke-Step 'Open Hunter network check' { open-hunter env check }
} else { Write-Host 'If installed, reopen the terminal to refresh PATH before running open-hunter data update.' }
if (Available 'docker') {
  Invoke-Step 'Reacher local HTTP backend' {
    $existing = docker ps -a --filter 'name=^/ai-tools-reacher$' --format '{{.Names}}'
    if ($LASTEXITCODE -ne 0) { throw 'Start Docker Desktop first.' }
    if ($existing -eq 'ai-tools-reacher') {
      Write-Host 'Existing ai-tools-reacher container preserved. Inspect it before restarting.'
    } else {
      docker run -d --name ai-tools-reacher -p 127.0.0.1:8080:8080 reacherhq/backend:latest
    }
  }
} else { Write-Warning 'Install Docker Desktop from https://www.docker.com/products/docker-desktop/ and rerun.' }
if ((Available 'codex') -and (Available 'npx.cmd')) {
  Invoke-Step 'OpenEnrich MCP registration (local Codex)' {
    codex mcp get openenrich 2>$null
    if ($LASTEXITCODE -ne 0) { codex mcp add openenrich -- cmd.exe /d /c npx -y openenrich-mcp }
    else { Write-Host 'Existing openenrich configuration preserved.' }
    codex mcp list
  }
}
Write-Host "`nStart OpenEnrich: npx openenrich"
Write-Host 'Verify Open Hunter: open-hunter --help'
Write-Host 'Reacher status: docker ps --filter name=ai-tools-reacher'
Write-Host 'No paid providers are configured by this script. Check your existing environment for paid API keys before use.'
Write-Host 'SMTP verification may be unknown if TCP port 25 is blocked. Installation does not prove mailbox ownership.'
