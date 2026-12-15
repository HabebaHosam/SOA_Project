$defaultPython = "C:\Users\H P\AppData\Local\Programs\Python\Python313\python.exe"
$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (Test-Path $venvPython) {
    $python = $venvPython
} elseif (Test-Path $defaultPython) {
    $python = $defaultPython
} else {
    $python = "python"
}
$servicesRoot = Join-Path $PSScriptRoot "services"

$services = @(
    @{ Name = "appointment";     Port = 5001; Dir = (Join-Path $servicesRoot "appointment") },
    @{ Name = "doctor_schedule"; Port = 5002; Dir = (Join-Path $servicesRoot "doctor_schedule") },
    @{ Name = "billing";         Port = 5003; Dir = (Join-Path $servicesRoot "billing") },
    @{ Name = "patient";         Port = 5004; Dir = (Join-Path $servicesRoot "patient") },
    @{ Name = "notification";    Port = 5005; Dir = (Join-Path $servicesRoot "notification") }
)

foreach ($svc in $services) {
    $alreadyRunning = Get-NetTCPConnection -LocalPort $svc.Port -State Listen -ErrorAction SilentlyContinue
    if ($alreadyRunning) {
        Write-Host "$($svc.Name) (port $($svc.Port)) is already listening — skipping." -ForegroundColor Yellow
        continue
    }

    $cmd = "`$Host.UI.RawUI.WindowTitle = 'MediBook - $($svc.Name) ($($svc.Port))'; & '$python' app.py"
    Start-Process -FilePath "powershell.exe" `
        -ArgumentList "-NoExit", "-Command", $cmd `
        -WorkingDirectory $svc.Dir
    Write-Host "Started $($svc.Name) on port $($svc.Port) from $($svc.Dir)" -ForegroundColor Green
}
