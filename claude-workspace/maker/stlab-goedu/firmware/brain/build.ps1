# Build firmware block-coding-brain bang ESP-IDF 5.5.4 (C:\Espressif), mau tu esp32-s3-cam/firmware/cam/build.ps1.
# Goi tu Git Bash ke thua MSYSTEM -> idf.py tu choi chay: xoa bien MSYS + xoa .bin cu truoc khi build.
# Buoc 1: tao main/www/index.html.gz tu app-tablet/dist/index.html.gz (khong chay build.py de khong dong vao app-tablet); app chua co/loi -> nen main/placeholder.html (WARN).
# Chip dich: doi chip chi sua dong nay (+ pins.h + sdkconfig.defaults).
$Chip = "esp32"
$IdfId = "esp-idf-20ee62e792ea89630ac6a777ab3ebc57"
Set-Location $PSScriptRoot
foreach ($v in 'MSYSTEM', 'MSYSTEM_PREFIX', 'MSYSTEM_CHOST', 'MINGW_PREFIX', 'MSYS', 'CHERE_INVOKING') {
    Remove-Item "Env:$v" -ErrorAction SilentlyContinue
}

$py = Join-Path $PSScriptRoot "..\.venv-host\Scripts\python.exe"
if (-not (Test-Path $py)) { $py = "python" }
New-Item -ItemType Directory -Force main\www | Out-Null
$gz = "main\www\index.html.gz"
Remove-Item $gz -ErrorAction SilentlyContinue
$appGz = Join-Path $PSScriptRoot "..\..\app-tablet\dist\index.html.gz"
$appOk = $false
if (Test-Path $appGz) {
    Copy-Item $appGz $gz -Force
    if ((Test-Path $gz) -and (Get-Item $gz).Length -gt 0) { $appOk = $true }
}
if (-not $appOk) {
    Write-Host "WARN: app-tablet\dist\index.html.gz chua co - dung main\placeholder.html thay app"
    Remove-Item $gz -ErrorAction SilentlyContinue
    $code = "import gzip,sys; d=open(r'main\placeholder.html','rb').read(); open(sys.argv[1],'wb').write(gzip.compress(d,9))"
    & $py -c $code $gz
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $gz)) { Write-Host "BUILD LOI: khong tao duoc $gz"; exit 1 }
}

Remove-Item build\block_coding_brain.bin -ErrorAction SilentlyContinue
Remove-Item build\block_coding_brain.elf -ErrorAction SilentlyContinue   # 2026-11-17: xoa ca .elf de ninja lien ket + tao lai .bin (chi xoa .bin -> ninja loi check_size)
. C:\Espressif\Initialize-Idf.ps1 -IdfId $IdfId *> $null
# 2026-11-17: set-target XOA build -> build lai tu dau (vai phut); chi chay khi chua cau hinh
if (-not (Test-Path sdkconfig) -or -not (Test-Path build\CMakeCache.txt)) { idf.py set-target $Chip *> build-target.log }
idf.py build *> build.log
$code = $LASTEXITCODE
Get-Content build.log -Tail 15
if (-not (Test-Path build\block_coding_brain.bin)) { Write-Host "BUILD LOI: khong co build\block_coding_brain.bin"; if (-not $code) { $code = 1 } }
if ($null -eq $code) { $code = 1 }
exit $code
