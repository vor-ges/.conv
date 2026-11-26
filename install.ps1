# .conv installer (no admin required, HKCU only)
# Right-click -> .conv -> target extension
# Optional: .\install.ps1 -PythonPath "C:\path\to\python.exe"

param([string]$PythonPath = "")

$ErrorActionPreference = "Stop"

function Find-Python {
    param([string]$Hint)
    $found = @()

    if ($Hint -and (Test-Path $Hint)) { $found += $Hint }

    # 1) py launcher
    $pyl = Get-Command py.exe -ErrorAction SilentlyContinue
    if ($pyl) {
        try {
            $p = & $pyl.Source -3 -c "import sys;print(sys.executable)" 2>$null
            if ($p) { $found += $p.Trim() }
        } catch {}
    }

    # 2) registry (PythonCore, per-user and per-machine)
    foreach ($hive in @("HKCU:", "HKLM:", "HKLM:\SOFTWARE\WOW6432Node")) {
        $base = if ($hive -eq "HKLM:\SOFTWARE\WOW6432Node") { "$hive\Python\PythonCore" } else { "$hive\SOFTWARE\Python\PythonCore" }
        if (Test-Path $base) {
            foreach ($ver in Get-ChildItem $base -ErrorAction SilentlyContinue) {
                $ip = Join-Path $ver.PSPath "InstallPath"
                if (Test-Path $ip) {
                    $exe = (Get-ItemProperty $ip -ErrorAction SilentlyContinue).ExecutablePath
                    if (-not $exe) {
                        $dir = (Get-ItemProperty $ip -ErrorAction SilentlyContinue)."(default)"
                        if ($dir) { $exe = Join-Path $dir "python.exe" }
                    }
                    if ($exe) { $found += $exe }
                }
            }
        }
    }

    # 3) common install folders
    $globs = @(
        "$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe",
        "$env:ProgramFiles\Python3*\python.exe",
        "${env:ProgramFiles(x86)}\Python3*\python.exe",
        "C:\Python3*\python.exe"
    )
    foreach ($g in $globs) {
        foreach ($f in Get-ChildItem $g -ErrorAction SilentlyContinue) { $found += $f.FullName }
    }

    # 4) PATH (skip Microsoft Store stubs)
    foreach ($c in Get-Command python.exe -All -ErrorAction SilentlyContinue) {
        if ($c.Source -notlike "*\WindowsApps\*") { $found += $c.Source }
    }

    foreach ($f in $found) {
        if ($f -and (Test-Path $f) -and ($f -notlike "*\WindowsApps\*")) {
            $w = Join-Path (Split-Path $f) "pythonw.exe"
            if (Test-Path $w) { return @{ Python = $f; Pythonw = $w } }
        }
    }
    return $null
}

$py = Find-Python -Hint $PythonPath
if (-not $py) {
    Write-Host "Python not found." -ForegroundColor Red
    Write-Host "If Python is installed, run in PowerShell:"
    Write-Host '  .\install.ps1 -PythonPath "C:\full\path\to\python.exe"'
    Write-Host "(Find the path with:  py -c ""import sys;print(sys.executable)"" )"
    Write-Host "Note: the Microsoft Store 'python' alias is not supported. Install from https://www.python.org/"
    exit 1
}
Write-Host "Using Python: $($py.Python)"

# --- Python packages: Pillow (images), PyMuPDF (svg), imageio-ffmpeg (audio) ---
$pkgs = @("pillow", "pymupdf")
if (-not (Get-Command ffmpeg.exe -ErrorAction SilentlyContinue)) {
    $pkgs += "imageio-ffmpeg"
    Write-Host "ffmpeg not found on PATH: installing bundled ffmpeg (imageio-ffmpeg)."
}
Write-Host "Installing: $($pkgs -join ', ') ..."
& $py.Python -m pip install --quiet --upgrade @pkgs
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install Python packages." -ForegroundColor Red
    exit 1
}

$pyw    = $py.Pythonw
$script = Join-Path $PSScriptRoot "conv.py"

$groups = @(
    @{ Sources = @("jpg", "jpeg", "png", "jfif", "webp", "svg", "tiff", "tif");
       Targets = @("jpg", "png", "webp", "tiff") },
    @{ Sources = @("ogg", "wav", "mp3", "m4a", "aac");
       Targets = @("ogg", "wav", "mp3", "m4a", "aac") }
)

foreach ($g in $groups) {
    foreach ($src in $g.Sources) {
        $root = "HKCU:\Software\Classes\SystemFileAssociations\.$src\shell\conv"
        if (Test-Path $root) { Remove-Item $root -Recurse -Force }
        New-Item -Path $root -Force | Out-Null
        Set-ItemProperty -Path $root -Name "MUIVerb" -Value ".conv"
        Set-ItemProperty -Path $root -Name "SubCommands" -Value ""

        # treat jpeg as jpg and tif as tiff; hide conversion to the same format
        # (jfif is source-only: it is offered jpg = plain rename, png, webp, tiff)
        $self = $src
        if ($src -eq "jpeg") { $self = "jpg" }
        if ($src -eq "tif")  { $self = "tiff" }

        $i = 0
        foreach ($t in $g.Targets) {
            if ($t -eq $self) { continue }
            $i++
            $verb = "{0:00}_{1}" -f $i, $t
            $verbKey = "$root\shell\$verb"
            New-Item -Path "$verbKey\command" -Force | Out-Null
            Set-ItemProperty -Path $verbKey -Name "MUIVerb" -Value ".$t"
            $cmd = "`"$pyw`" `"$script`" `"%1`" $t"
            Set-ItemProperty -Path "$verbKey\command" -Name "(default)" -Value $cmd
        }
    }
}

Write-Host "Installed. Right-click an image/audio file -> .conv" -ForegroundColor Green
Write-Host "Note: on Windows 11 it is under 'Show more options' (Shift+F10)."
Write-Host "Note: if you move this folder, run install again."
