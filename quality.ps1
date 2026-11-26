# .conv quality setting dialog  (this file is UTF-8 with BOM on purpose)
Add-Type -AssemblyName System.Windows.Forms

$ini   = Join-Path $PSScriptRoot "settings.ini"
$title = ".conv 品質設定"

function Read-MaxQuality {
    $result = $true
    if (Test-Path $ini) {
        foreach ($line in Get-Content $ini -ErrorAction SilentlyContinue) {
            $l = $line.Trim()
            if ($l -eq "" -or $l.StartsWith(";") -or $l.StartsWith("#")) { continue }
            $pos = $l.IndexOf("=")
            if ($pos -lt 1) { continue }
            $k = $l.Substring(0, $pos).Trim().ToLower()
            $v = $l.Substring($pos + 1).Trim()
            if ($k -eq "maxquality") { $result = ($v -ne "0") }
        }
    }
    return $result
}

function Write-MaxQuality([bool]$flag) {
    $v = if ($flag) { "1" } else { "0" }
    $lines = @(
        "; .conv settings (edit by hand or run quality.bat)",
        "; MaxQuality=1 : max quality  (jpg q100 / webp lossless / wav 24bit / m4a ALAC / mp3,aac 320k / ogg q10)",
        "; MaxQuality=0 : standard     (jpg q95 / webp q90 / smaller audio files)",
        "MaxQuality=$v"
    )
    [System.IO.File]::WriteAllText($ini, ($lines -join "`r`n") + "`r`n", [System.Text.Encoding]::ASCII)
}

# front-most invisible owner so the dialog does not open behind other windows
$owner = New-Object System.Windows.Forms.Form
$owner.TopMost = $true

function Show-Box([string]$text, $buttons, $icon) {
    return [System.Windows.Forms.MessageBox]::Show($owner, $text, $title, $buttons, $icon)
}
$B = [System.Windows.Forms.MessageBoxButtons]
$I = [System.Windows.Forms.MessageBoxIcon]

try {
    $current = Read-MaxQuality
    $label = if ($current) { "最高品質" } else { "標準品質" }

    $text = "現在の設定: $label`r`n`r`n" +
            "[はい]  最高品質`r`n" +
            "   jpg=品質100 / webp=無劣化 / wav=24bit / m4a=ALAC(無劣化)`r`n" +
            "   mp3,aac=320kbps / ogg=最高品質`r`n`r`n" +
            "[いいえ]  標準品質 (ファイルサイズ小)`r`n" +
            "   jpg=品質95 / webp=品質90 / 音声=192kbps前後`r`n`r`n" +
            "[キャンセル]  変更しない"

    $ans = Show-Box $text $B::YesNoCancel $I::Question

    if ($ans -eq "Yes") {
        Write-MaxQuality $true
        Show-Box "最高品質に設定しました。" $B::OK $I::Information | Out-Null
    }
    elseif ($ans -eq "No") {
        Write-MaxQuality $false
        Show-Box "標準品質に設定しました。" $B::OK $I::Information | Out-Null
    }
}
catch {
    Show-Box ("設定を保存できませんでした。`r`n`r`n" + $_.Exception.Message) $B::OK $I::Error | Out-Null
}
