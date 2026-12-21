param([Parameter(Mandatory=$true)][string]$Path)
$ErrorActionPreference = 'Stop'
try {
    # Run on the isolated build runner. Never submit samples to cloud services.
    Set-MpPreference -SubmitSamplesConsent NeverSend
    if ((Get-MpPreference).SubmitSamplesConsent -ne 2) { throw 'Sample submission setting could not be confirmed' }
    $mp = Get-ChildItem "$env:ProgramData\Microsoft\Windows Defender\Platform\*\MpCmdRun.exe" | Sort-Object FullName | Select-Object -Last 1
    if (!$mp) { $mp = Get-Item "$env:ProgramFiles\Windows Defender\MpCmdRun.exe" }
    $status = Get-MpComputerStatus
    Write-Output "Defender engine=$($status.AMEngineVersion) signatures=$($status.AntivirusSignatureVersion)"
    & $mp.FullName -Scan -ScanType 3 -File (Resolve-Path $Path).Path -DisableRemediation
    $result = $LASTEXITCODE
    Write-Output "Defender exit code $result"
    if ($result -ne 0) { throw "Defender scan returned $result" }
} catch {
    Write-Error "Defender scan failed or unavailable: $($_.Exception.Message)"
}
