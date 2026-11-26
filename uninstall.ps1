# ExplorerTools - removes every context menu entry created by install.ps1.
$classes = 'HKCU:\Software\Classes'
foreach ($k in "$classes\*\shell\CopyFileName", "$classes\*\shell\ImageConvert", "$classes\ExplorerTools.ImageConvert") {
    Remove-Item -LiteralPath $k -Recurse -Force -ErrorAction SilentlyContinue
}
Write-Host 'Đã gỡ menu ExplorerTools.'
