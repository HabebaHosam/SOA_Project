$services = @(
    @{ Name = "appointment";     Port = 5001 },
    @{ Name = "doctor_schedule"; Port = 5002 },
    @{ Name = "billing";         Port = 5003 },
    @{ Name = "patient";         Port = 5004 },
    @{ Name = "notification";    Port = 5005 }
)

foreach ($svc in $services) {
    $url = "http://localhost:$($svc.Port)/health"
    try {
        $resp = Invoke-RestMethod -Uri $url -Method Get -TimeoutSec 3
        if ($resp.status -eq "UP") {
            Write-Host ("[{0}] {1,-16} : UP ({2})" -f $svc.Port, $svc.Name, $resp.service) -ForegroundColor Green
        } else {
            Write-Host ("[{0}] {1,-16} : DOWN (unexpected status: {2})" -f $svc.Port, $svc.Name, $resp.status) -ForegroundColor Red
        }
    } catch {
        Write-Host ("[{0}] {1,-16} : DOWN" -f $svc.Port, $svc.Name) -ForegroundColor Red
    }
}
