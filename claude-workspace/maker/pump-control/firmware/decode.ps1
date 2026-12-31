# Giai ma o "Lỗi gần nhất" tren app thanh file:dong. ELF moi ban do release.ps1 luu o elf\ (chi tren may, khong len git).
#   powershell -ExecutionPolicy Bypass -File decode.ps1 "lan 7 ban 1.5.2 task esp_timer: ... bt 0x400da1e4 0x400dca30"
param([Parameter(Mandatory = $true)][string]$Text, [string]$Version)
if (-not $Version) {
    if ($Text -notmatch 'ban (\d+\.\d+\.\d+)') { Write-Host "Khong thay so phien ban, them -Version x.y.z" -ForegroundColor Red; exit 1 }
    $Version = $Matches[1]
}
$elf = Join-Path $PSScriptRoot "elf\pump_control-$Version.elf"
if (-not (Test-Path $elf)) { Write-Host "Khong co $elf" -ForegroundColor Red; exit 1 }
$tool = Get-ChildItem C:\Espressif\tools\xtensa-esp-elf -Recurse -Filter xtensa-esp32-elf-addr2line.exe | Select-Object -First 1
$pcs = @([regex]::Matches($Text, '0x4[0-9a-fA-F]{7}') | ForEach-Object { $_.Value })   # @(): 1 dia chi van la mang
if (-not $pcs) { Write-Host "Khong thay dia chi 0x4..." -ForegroundColor Red; exit 1 }
& $tool.FullName -pfiaC -e $elf @pcs
