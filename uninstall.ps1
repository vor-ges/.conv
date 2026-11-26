# .conv uninstaller
foreach ($src in @("jpg", "jpeg", "png", "jfif", "webp", "svg", "tiff", "tif", "ogg", "wav", "mp3", "m4a", "aac")) {
    $root = "HKCU:\Software\Classes\SystemFileAssociations\.$src\shell\conv"
    if (Test-Path $root) { Remove-Item $root -Recurse -Force }
}
Write-Host "Removed." -ForegroundColor Green
