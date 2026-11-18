param(
    [ValidateRange(1024, 65525)][int]$Port = 1313,
    [switch]$NoBrowser,
    [switch]$Stop
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent $PSScriptRoot
$publicRoot = Join-Path $repoRoot 'public'
$previewRoot = Join-Path $repoRoot '.preview'
$statePath = Join-Path $previewRoot 'server.json'
$serverScript = Join-Path $PSScriptRoot 'preview_server.py'

function Get-Preview([int]$CandidatePort) {
    try {
        $info = Invoke-RestMethod -Uri "http://127.0.0.1:$CandidatePort/__coin_preview__" -TimeoutSec 2
        if ($info.kind -eq 'coin-publication-preview' -and $info.directory -eq $publicRoot) {
            return $info
        }
    } catch { }
    return $null
}

$existingPort = $Port
if (Test-Path -LiteralPath $statePath) {
    try { $existingPort = [int](Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json).port } catch { }
}
$existing = Get-Preview $existingPort

if ($Stop) {
    if ($null -eq $existing) {
        Write-Host 'The COIN preview is already stopped.'
        exit 0
    }
    $serverProcess = Get-CimInstance Win32_Process -Filter "ProcessId = $($existing.pid)"
    if ($null -eq $serverProcess -or -not $serverProcess.CommandLine.Contains($serverScript)) {
        throw 'The listening process does not match this preview; it was left running.'
    }
    Stop-Process -Id $existing.pid
    Write-Host 'The COIN preview has stopped.'
    exit 0
}

New-Item -ItemType Directory -Path $previewRoot -Force | Out-Null
$python = Get-Command python -ErrorAction SilentlyContinue
if ($null -eq $python) { throw 'Python 3 is required to serve the preview. Install Python and run this launcher again.' }

$toolRoot = Join-Path $previewRoot 'tools'
$hugo = Join-Path $toolRoot 'hugo.exe'
$expectedExecutableHash = '07af3981895ec3b42ccf3de8ae8670919fbcae9989396435456d57ef165d46d5'
if (-not (Test-Path -LiteralPath $hugo)) {
    New-Item -ItemType Directory -Path $toolRoot -Force | Out-Null
    $archive = Join-Path $toolRoot 'hugo-0.166.0.zip'
    Write-Host 'Downloading the pinned Hugo 0.166.0 publication tool...'
    Invoke-WebRequest -UseBasicParsing -Uri 'https://github.com/gohugoio/hugo/releases/download/v0.166.0/hugo_extended_0.166.0_windows-amd64.zip' -OutFile $archive
    $expectedArchiveHash = '51e4512ff343e7a2b9d879028a92177d090031c71e7a6a2a3d7cba8536202e80'
    if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expectedArchiveHash) {
        throw 'The Hugo download did not match its pinned checksum.'
    }
    Expand-Archive -LiteralPath $archive -DestinationPath $toolRoot -Force
}
if ((Get-FileHash -LiteralPath $hugo -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expectedExecutableHash) {
    throw 'The cached Hugo executable does not match the pinned publication tool.'
}

if ($null -ne $existing) {
    $Port = $existingPort
} else {
    while (Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue) {
        $Port++
        if ($Port -gt 65535) { throw 'No local preview port is available.' }
    }
}
$url = "http://127.0.0.1:$Port/"
$env:HUGO_RESOURCEDIR = Join-Path $previewRoot 'resources'
Write-Host 'Building the publication version of the site...'
Push-Location $repoRoot
try {
    & $hugo --minify --environment production --baseURL $url --destination $publicRoot --cacheDir (Join-Path $previewRoot 'cache') --noBuildLock
    if ($LASTEXITCODE -ne 0) { throw 'The Hugo build failed.' }
} finally { Pop-Location }

if ($null -eq $existing) {
    $arguments = '-B "{0}" --directory "{1}" --port {2}' -f $serverScript, $publicRoot, $Port
    $process = Start-Process -FilePath $python.Source -ArgumentList $arguments -WorkingDirectory $repoRoot -WindowStyle Hidden -RedirectStandardOutput (Join-Path $previewRoot 'server-out.log') -RedirectStandardError (Join-Path $previewRoot 'server-error.log') -PassThru
    $ready = $null
    for ($attempt = 0; $attempt -lt 40; $attempt++) {
        $ready = Get-Preview $Port
        if ($null -ne $ready) { break }
        if ($process.HasExited) { throw "The preview server exited. See $previewRoot\server-error.log" }
        Start-Sleep -Milliseconds 150
    }
    if ($null -eq $ready) { throw "The preview did not become ready. See $previewRoot\server-error.log" }
}
@{ port = $Port; url = $url; directory = $publicRoot } | ConvertTo-Json | Set-Content -LiteralPath $statePath -Encoding UTF8
Write-Host "Preview ready: $url"
Write-Host "Generated pages: $publicRoot"
if (-not $NoBrowser) { Start-Process -FilePath $url }
