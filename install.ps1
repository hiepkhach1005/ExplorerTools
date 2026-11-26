# ExplorerTools - registers the context menu entries for the current user (HKCU, no admin needed).
# Run again after moving the folder or updating Python; run uninstall.ps1 to remove.
$ErrorActionPreference = 'Stop'

$pyw = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source
if (-not $pyw) { throw 'Không tìm thấy pythonw.exe trong PATH. Hãy cài Python 3.10+ trước.' }
$tools = Join-Path $PSScriptRoot 'tools'
$classes = 'HKCU:\Software\Classes'

function Remove-Key($path) { Remove-Item -LiteralPath $path -Recurse -Force -ErrorAction SilentlyContinue }

# ---------- Copy file name ----------
$cfn = "$classes\*\shell\CopyFileName"
Remove-Key $cfn
New-Item -Path "$cfn\command" -Force | Out-Null
Set-ItemProperty -LiteralPath $cfn -Name '(default)' -Value 'Copy file name'
Set-ItemProperty -LiteralPath $cfn -Name 'Icon' -Value 'imageres.dll,-5302'
Set-ItemProperty -LiteralPath $cfn -Name 'MultiSelectModel' -Value 'Player'
Set-ItemProperty -LiteralPath "$cfn\command" -Name '(default)' -Value "`"$pyw`" `"$tools\copy_file_name.py`" `"%1`""

# ---------- Chuyển đổi định dạng ảnh ----------
$exts = 'jpg','jpeg','jfif','png','webp','avif','bmp','gif','tif','tiff','ico','heic','heif',
        'cr2','cr3','nef','arw','dng','orf','rw2','raf','pef','srw'
$appliesTo = ($exts | ForEach-Object { "System.FileExtension:=.$_" }) -join ' OR '

$ic = "$classes\*\shell\ImageConvert"
$menu = "$classes\ExplorerTools.ImageConvert"
Remove-Key $ic; Remove-Key $menu

New-Item -Path $ic -Force | Out-Null
Set-ItemProperty -LiteralPath $ic -Name 'MUIVerb' -Value 'Chuyển đổi định dạng ảnh'
Set-ItemProperty -LiteralPath $ic -Name 'Icon' -Value 'imageres.dll,-70'
Set-ItemProperty -LiteralPath $ic -Name 'AppliesTo' -Value $appliesTo
Set-ItemProperty -LiteralPath $ic -Name 'ExtendedSubCommandsKey' -Value 'ExplorerTools.ImageConvert'

# key, label, format, quality, separator before
$items = @(
    @('01png',     'PNG',         'png',  100, $false),
    @('02jpg100',  'JPG - 100%',  'jpg',  100, $true),
    @('03jpg90',   'JPG - 90%',   'jpg',   90, $false),
    @('04jpg80',   'JPG - 80%',   'jpg',   80, $false),
    @('05jpg60',   'JPG - 60%',   'jpg',   60, $false),
    @('06webp100', 'WebP - 100%', 'webp', 100, $true),
    @('07webp90',  'WebP - 90%',  'webp',  90, $false),
    @('08webp80',  'WebP - 80%',  'webp',  80, $false),
    @('09webp60',  'WebP - 60%',  'webp',  60, $false),
    @('10avif100', 'AVIF - 100%', 'avif', 100, $true),
    @('11avif80',  'AVIF - 80%',  'avif',  80, $false),
    @('12avif60',  'AVIF - 60%',  'avif',  60, $false),
    @('13bmp',     'BMP',         'bmp',  100, $true),
    @('14tiff',    'TIFF',        'tiff', 100, $false),
    @('15gif',     'GIF',         'gif',  100, $false),
    @('16ico',     'ICO',         'ico',  100, $false)
)
foreach ($i in $items) {
    $k = "$menu\shell\$($i[0])"
    New-Item -Path "$k\command" -Force | Out-Null
    Set-ItemProperty -LiteralPath $k -Name 'MUIVerb' -Value $i[1]
    Set-ItemProperty -LiteralPath $k -Name 'MultiSelectModel' -Value 'Player'
    if ($i[4]) { Set-ItemProperty -LiteralPath $k -Name 'CommandFlags' -Value 0x20 -Type DWord }
    Set-ItemProperty -LiteralPath "$k\command" -Name '(default)' -Value "`"$pyw`" `"$tools\image_convert.py`" $($i[2]) $($i[3]) `"%1`""
}

Write-Host 'Đã cài: "Copy file name" và "Chuyển đổi định dạng ảnh".'
