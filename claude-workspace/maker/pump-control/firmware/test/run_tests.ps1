# Bien dich + chay test_water, test_light, test_diag bang compiler may tinh (gcc neu co, khong thi ziglang: python -m pip install ziglang)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$suites = @(
    @{ name = "test_water"; src = @("test_water.c", "..\main\water.c") },
    @{ name = "test_light"; src = @("test_light.c", "..\main\light_auto.c") },
    @{ name = "test_net"; src = @("test_net.c", "..\main\net_text.c") },
    @{ name = "test_diag"; src = @("test_diag.c", "..\main\diag_log.c") }
)
$failed = $false
foreach ($s in $suites) {
    $out = Join-Path $env:TEMP "$($s.name).exe"
    $src = $s.src
    if (Get-Command gcc -ErrorAction SilentlyContinue) {
        gcc -std=c11 -Wall -Wextra -O1 -o $out @src
    } else {
        python -m ziglang cc -std=c11 -Wall -Wextra -O1 -o $out @src
    }
    if ($LASTEXITCODE -ne 0) { Write-Host "BIEN DICH LOI $($s.name)" -ForegroundColor Red; exit 1 }
    & $out
    if ($LASTEXITCODE -ne 0) { $failed = $true }
}
if ($failed) { exit 1 }
exit 0
