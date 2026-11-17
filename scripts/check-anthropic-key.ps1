# Confere se a chave da Anthropic que esta no .env e aceita pela API.
# Le a chave do arquivo para ela nao ficar no historico do terminal.
$ErrorActionPreference = "Stop"

$envPath = Join-Path (Split-Path -Parent $PSScriptRoot) ".env"

if (-not (Test-Path -LiteralPath $envPath)) {
    Write-Host ".env nao encontrado. Rode: make env"
    exit 1
}

$match = Select-String -LiteralPath $envPath -Pattern "^ANTHROPIC_API_KEY=(.+)$"
if (-not $match) {
    Write-Host "ANTHROPIC_API_KEY esta vazia no .env."
    exit 1
}

$key = $match.Matches[0].Groups[1].Value.Trim()
$status = curl.exe -s -m 15 -o NUL -w "%{http_code}" `
    -H "x-api-key: $key" `
    -H "anthropic-version: 2023-06-01" `
    https://api.anthropic.com/v1/models

if ($status -eq "200") {
    Write-Host "Chave valida."
    exit 0
}
if ($status -eq "401") {
    Write-Host "Chave recusada (HTTP 401). Ela esta errada ou foi desativada."
    exit 1
}
Write-Host "Nao foi possivel confirmar a chave (HTTP $status)."
exit 1
