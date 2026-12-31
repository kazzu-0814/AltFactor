$ErrorActionPreference='Stop'
$files=Get-ChildItem dist -File -Exclude SHA256SUMS.txt
$files | ForEach-Object {"$((Get-FileHash $_).Hash)  $($_.Name)"} | Set-Content dist/SHA256SUMS.txt
foreach($line in Get-Content dist/SHA256SUMS.txt){$h,$name=$line -split '  '; if((Get-FileHash "dist/$name").Hash -ne $h){throw $name}}
Get-AuthenticodeSignature (Get-Item dist/*rc*.exe) | Select-Object Status,Path | Out-File evidence/sign.log
foreach($file in $files){Start-MpScan -ScanType CustomScan -ScanPath $file.FullName; "Completed $file" | Add-Content evidence/scan.log}

