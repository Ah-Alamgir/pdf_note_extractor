# Creates a Windows Desktop shortcut for PDF NoteMaster Studio with the new 3D Glass icon
$WshShell = New-Object -ComObject WScript.Shell
$DesktopPath = [System.Environment]::GetFolderPath([System.Environment+SpecialFolder]::Desktop)
$ShortcutPath = Join-Path -Path $DesktopPath -ChildPath "PDF NoteMaster Studio.lnk"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ExePath = Join-Path -Path $ScriptDir -ChildPath "dist\PDF_NoteMaster.exe"
$TargetPath = if (Test-Path $ExePath) { $ExePath } else { Join-Path -Path $ScriptDir -ChildPath "Launch_PDF_NotePad.bat" }
$IconPath = Join-Path -Path $ScriptDir -ChildPath "assets\app_icon.ico"

$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $TargetPath
$Shortcut.WorkingDirectory = $ScriptDir
$Shortcut.IconLocation = "$IconPath,0"
$Shortcut.Description = "PDF NoteMaster Studio - Spatial Glassmorphism Multilingual Reader & Note Studio"
$Shortcut.Save()

Write-Host "Desktop shortcut created successfully at: $ShortcutPath" -ForegroundColor Green
