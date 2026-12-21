$ErrorActionPreference = 'Stop'
$root = Join-Path $env:RUNNER_TEMP 'sc4-audit'
New-Item -ItemType Directory -Force $root | Out-Null
foreach ($label in @('blocked','previous')) { Move-Item (Join-Path (Get-Location) $label) (Join-Path $root $label) }
$report = [ordered]@{ archives = @(); scans = @() }
foreach ($label in @('blocked','previous')) {
    $dir = Join-Path $root $label
    $zip = Get-ChildItem $dir -Recurse -Filter '*.zip' | Select-Object -First 1
    if (!$zip) { throw "Missing $label archive" }
    $record = [ordered]@{ label=$label; name=$zip.Name; sha256=(Get-FileHash $zip.FullName -Algorithm SHA256).Hash; entries=@(); executables=@() }
    $extract = Join-Path $root "$label-extracted"
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $archive = [IO.Compression.ZipFile]::OpenRead($zip.FullName)
    try {
        foreach ($entry in $archive.Entries) {
            if ($entry.FullName -match '(^[/\\]|(^|[/\\])\.\.([/\\]|$)|:)') { throw 'Unsafe archive path' }
            $record.entries += [ordered]@{ path=$entry.FullName; size=$entry.Length; compressed=$entry.CompressedLength }
        }
    } finally { $archive.Dispose() }
    [IO.Compression.ZipFile]::ExtractToDirectory($zip.FullName,$extract)
    foreach ($exe in Get-ChildItem $extract -Recurse -Filter '*.exe') {
        $sig = Get-AuthenticodeSignature $exe.FullName
        $v = $exe.VersionInfo
        $record.executables += [ordered]@{ path=$exe.FullName.Substring($extract.Length+1); sha256=(Get-FileHash $exe.FullName -Algorithm SHA256).Hash; signature=[string]$sig.Status; signer=if($sig.SignerCertificate){$sig.SignerCertificate.Subject}else{$null}; description=$v.FileDescription; product=$v.ProductName; version=$v.FileVersion }
    }
    $main = Get-ChildItem $extract -Recurse -Filter 'SC4 Icon Studio.exe' | Select-Object -First 1
    if (!$main) { throw 'Application executable missing' }
    $vswhere = "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe"
    if (Test-Path $vswhere) {
        $vs = & $vswhere -latest -products '*' -property installationPath
        $dump = Get-ChildItem "$vs\VC\Tools\MSVC\*\bin\Hostx64\x64\dumpbin.exe" -ErrorAction SilentlyContinue | Select-Object -Last 1
        if ($dump) { $record.imports = ((& $dump.FullName /DEPENDENTS $main.FullName 2>&1) -join "`n") }
    }
    $report.archives += $record
    Write-Output ("ARCHIVE " + ($record | ConvertTo-Json -Depth 8 -Compress))
}
try {
    $status = Get-MpComputerStatus
    # Keep the scan local. Do not submit executable samples to cloud services.
    Set-MpPreference -SubmitSamplesConsent NeverSend -ErrorAction Stop
    if ((Get-MpPreference).SubmitSamplesConsent -ne 2) { throw 'Cannot confirm sample submission disabled' }
    $mp = Get-ChildItem "$env:ProgramData\Microsoft\Windows Defender\Platform\*\MpCmdRun.exe" | Select-Object -Last 1
    if (!$mp) { $mp = Get-Item "$env:ProgramFiles\Windows Defender\MpCmdRun.exe" }
    foreach ($target in @('blocked','blocked-extracted','previous','previous-extracted')) {
        $path = Join-Path $root $target
        $out = (& $mp.FullName -Scan -ScanType 3 -File $path -DisableRemediation 2>&1) -join "`n"
        $scan = [ordered]@{ target=$target; exit=$LASTEXITCODE; output=$out; engine=$status.AMEngineVersion; signatures=$status.AntivirusSignatureVersion; updated=$status.AntivirusSignatureLastUpdated }
        $report.scans += $scan
        Write-Output ("SCAN " + ($scan | ConvertTo-Json -Compress))
    }
    Get-MpThreatDetection | Select-Object ThreatID,InitialDetectionTime,Resources,ActionSuccess | ConvertTo-Json -Depth 5 -Compress | ForEach-Object { Write-Output "THREATS $_" }
} catch { Write-Output ("DEFENDER_UNAVAILABLE " + $_.Exception.Message) }
$report | ConvertTo-Json -Depth 12 | Set-Content (Join-Path $root 'audit.json') -Encoding utf8
