# Launch a dedicated CDP-enabled Chrome window for MCP browser automation.
# Keeps your personal Chrome profile separate and avoids remote-debugging prompts.
param(
    [int]$Port = 9223,
    [string]$UserDataDir = "$env:USERPROFILE\.cache\chrome-jobsearch"
)

$ErrorActionPreference = 'Stop'
$url = "http://127.0.0.1:$Port/json/version"

try {
    $null = Invoke-RestMethod -Uri $url -TimeoutSec 2
    Write-Output "Job Search Chrome already running on 127.0.0.1:$Port"
    exit 0
} catch {
}

$chrome = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:LocalAppData\Google\Chrome\Application\chrome.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $chrome) {
    throw "Could not find chrome.exe in standard install folders."
}

$cmd = "`"$chrome`" --remote-debugging-port=$Port --user-data-dir=`"$UserDataDir`""
$res = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd }
if ($res.ReturnValue -ne 0) {
    throw "Failed to launch Chrome via Win32_Process.Create (code $($res.ReturnValue))"
}

for ($i = 0; $i -lt 20; $i++) {
    Start-Sleep -Milliseconds 750
    try {
        $null = Invoke-RestMethod -Uri $url -TimeoutSec 2
        Write-Output "Started Job Search Chrome on 127.0.0.1:$Port (PID $($res.ProcessId))"
        exit 0
    } catch {
    }
}

throw "Timed out waiting for Chrome CDP on 127.0.0.1:$Port"
