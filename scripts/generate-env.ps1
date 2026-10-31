# Gera o .env local a partir do .env.example e pede a chave da Anthropic.
# Nunca sobrescreve um .env existente e nunca mostra a chave no terminal.
# Mensagens sem acento: o PowerShell 5.1 le UTF-8 sem BOM de forma incorreta.
$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$envPath = Join-Path $root ".env"
$examplePath = Join-Path $root ".env.example"

if (Test-Path -LiteralPath $envPath) {
    Write-Host ".env ja existe e foi mantido."
    exit 0
}

$prompt = "Cole a ANTHROPIC_API_KEY (ou aperte Enter para deixar vazia)"
$secureKey = Read-Host -Prompt $prompt -AsSecureString
$apiKey = [Net.NetworkCredential]::new("", $secureKey).Password.Trim()

$utf8 = New-Object System.Text.UTF8Encoding($false)
$lines = [IO.File]::ReadAllLines($examplePath, $utf8) | ForEach-Object {
    if ($_ -like "ANTHROPIC_API_KEY=*") { "ANTHROPIC_API_KEY=$apiKey" } else { $_ }
}
[IO.File]::WriteAllText($envPath, (($lines -join "`n") + "`n"), $utf8)

if ($apiKey) {
    Write-Host ".env criado com a chave da Anthropic."
} else {
    Write-Host ".env criado sem a chave da Anthropic. Preencha depois no arquivo."
}
