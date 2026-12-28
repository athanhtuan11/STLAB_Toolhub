# Bien dich + chay test_water bang compiler may tinh (gcc neu co, khong thi ziglang: python -m pip install ziglang)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$out = Join-Path $env:TEMP "test_water.exe"
$src = @("test_water.c", "..\main\water.c")
if (Get-Command gcc -ErrorAction SilentlyContinue) {
    gcc -std=c11 -Wall -Wextra -O1 -o $out @src
} else {
    python -m ziglang cc -std=c11 -Wall -Wextra -O1 -o $out @src
}
if ($LASTEXITCODE -ne 0) { Write-Host "BIEN DICH LOI" -ForegroundColor Red; exit 1 }
& $out
exit $LASTEXITCODE
