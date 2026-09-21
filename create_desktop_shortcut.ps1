# Creates a Windows Desktop shortcut for PDF NoteMaster with the custom icon
$WshShell = New-Object -ComObject WScript.Shell
$DesktopPath = [System.Environment]::GetFolderPath([System.Environment+SpecialFolder]::Desktop)
$ShortcutPath = Join-Path -Path $DesktopPath -ChildPath "PDF NoteMaster.lnk"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$TargetBat = Join-Path -Path $ScriptDir -ChildPath "Launch_PDF_NotePad.bat"
$IconPath = Join-Path -Path $ScriptDir -ChildPath "assets\app_icon.ico"

$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $TargetBat
$Shortcut.WorkingDirectory = $ScriptDir
$Shortcut.IconLocation = "$IconPath,0"
$Shortcut.Description = "PDF NoteMaster - Multilingual PDF Reader & Quick NotePad"
$Shortcut.Save()

Write-Host "Desktop shortcut created successfully at: $ShortcutPath" -ForegroundColor Green
