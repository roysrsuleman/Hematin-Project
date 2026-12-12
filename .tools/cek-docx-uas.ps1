$ErrorActionPreference = 'Stop'
$src = (Resolve-Path 'laporan\Laporan-UAS-HEMATIN-final.docx').Path
$out = (Join-Path (Get-Location) '.tools\docx-cek-uas.pdf')
New-Item -ItemType Directory -Force -Path (Split-Path $out) | Out-Null
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($src, $false, $true)
  $doc.ExportAsFixedFormat($out, 17)
  $pages = $doc.ComputeStatistics(2)
  Write-Output "halaman: $pages"
  $doc.Close(0)
} finally {
  try { $word.Quit() } catch { }
}
Write-Output "pdf: $out"
