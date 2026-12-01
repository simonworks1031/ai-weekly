# 카드뉴스 페이지를 카드별 PNG(1080x1350)로 저장합니다. (이 PC에서 미리 확인할 때 사용)
# 사용법: powershell -ExecutionPolicy Bypass -File .\scripts\render.ps1 2026-w49
param([Parameter(Mandatory = $true)][string[]]$IssueId)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)

$chrome = @(
  "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
  "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
  "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $chrome) { throw 'Chrome 또는 Edge를 찾을 수 없습니다.' }
$renderProfile = Join-Path $env:TEMP 'ai-weekly-render-profile'

foreach ($id in $IssueId) {
  $dir = Join-Path $root "site\issues\$id"
  $html = Join-Path $dir 'index.html'
  if (-not (Test-Path $html)) { throw "없음: $html" }
  $count = ([regex]::Matches((Get-Content $html -Raw -Encoding UTF8), '<section class="card[ "]')).Count
  Write-Output "${id}: 카드 ${count}장"
  Get-ChildItem $dir -Filter 'card_*.png' | Remove-Item -Force
  $url = ([System.Uri]$html).AbsoluteUri
  for ($i = 1; $i -le $count; $i++) {
    $png = Join-Path $dir ("card_{0:D2}.png" -f $i)
    $chromeArgs = @(
      '--headless=new', '--disable-gpu', '--hide-scrollbars',
      '--force-device-scale-factor=1', '--window-size=1080,1350',
      '--virtual-time-budget=8000', "--user-data-dir=`"$renderProfile`"",
      "--screenshot=`"$png`"", "`"$url#c$i`""
    )
    Start-Process -FilePath $chrome -ArgumentList $chromeArgs -Wait -WindowStyle Hidden
    if (Test-Path $png) { Write-Output "  saved $png" } else { throw "FAILED card $i" }
  }
}
